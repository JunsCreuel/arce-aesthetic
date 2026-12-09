const json = (data, status = 200, extra = {}) => new Response(JSON.stringify(data), {
  status,
  headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...extra },
});
const fail = (status, message) => json({ ok: false, message }, status);

async function sha256(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}

async function salt(env) {
  const row = await env.DB.prepare("SELECT v FROM meta WHERE k = 'salt'").first();
  if (row) return row.v;
  const v = [...crypto.getRandomValues(new Uint8Array(32))].map(b => b.toString(16).padStart(2, '0')).join('');
  await env.DB.prepare("INSERT OR IGNORE INTO meta (k, v) VALUES ('salt', ?)").bind(v).run();
  return (await env.DB.prepare("SELECT v FROM meta WHERE k = 'salt'").first()).v;
}

const COOKIE = 'arce_admin';
const IDLE_SEC = 12 * 3600;
const MAX_SEC = 7 * 24 * 3600;
const FAIL_WINDOW_MIN = 15;
const FAIL_PER_IP = 5;
const FAIL_TOTAL = 50;
const GH = 'https://api.github.com';
const enc = new TextEncoder();
const now = () => Math.floor(Date.now() / 1000);
const hex = buf => [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');

async function same(a, b) {
  const [x, y] = await Promise.all([a, b].map(v => crypto.subtle.digest('SHA-256', enc.encode(String(v ?? '')))));
  return crypto.subtle.timingSafeEqual(x, y);
}

async function ipKey(req, env) {
  const ip = req.headers.get('cf-connecting-ip') || '';
  return ip ? sha256((await salt(env)) + ip) : null;
}

function cookieToken(req) {
  const m = (req.headers.get('cookie') || '').match(/(?:^|;\s*)arce_admin=([a-f0-9]{64})(?:;|$)/);
  return m ? m[1] : '';
}

const sessionCookie = (value, maxAge) => `${COOKIE}=${value}; Path=/admin/api; HttpOnly; Secure; SameSite=Strict; Max-Age=${maxAge}`;

async function session(req, env) {
  const token = cookieToken(req);
  if (!token) return false;
  const id = await sha256(token);
  const row = await env.DB.prepare('SELECT created_at, expires_at FROM sessions WHERE id = ?').bind(id).first();
  const t = now();
  if (!row) return false;
  const limit = row.created_at + MAX_SEC;
  if (row.expires_at <= t || limit <= t) {
    await env.DB.prepare('DELETE FROM sessions WHERE id = ?').bind(id).run();
    return false;
  }
  if (row.expires_at - t < IDLE_SEC - 600) {
    await env.DB.prepare('UPDATE sessions SET expires_at = ? WHERE id = ?').bind(Math.min(t + IDLE_SEC, limit), id).run();
  }
  return true;
}

async function login(req, env) {
  if (!env.ADMIN_ID || !env.ADMIN_PASSWORD || !env.GITHUB_TOKEN) return fail(503, '관리자 계정이 아직 설정되지 않았습니다.');
  const ip = (await ipKey(req, env)) || 'unknown';
  const since = now() - FAIL_WINDOW_MIN * 60;
  const c = await env.DB.prepare('SELECT SUM(CASE WHEN ip_hash = ? THEN 1 ELSE 0 END) AS mine, COUNT(*) AS total FROM login_fails WHERE at > ?').bind(ip, since).first();
  if ((c?.mine || 0) >= FAIL_PER_IP || (c?.total || 0) >= FAIL_TOTAL) {
    return fail(429, `로그인을 여러 번 실패해 잠시 막혔습니다. ${FAIL_WINDOW_MIN}분 뒤 다시 시도해 주세요.`);
  }
  let d;
  try { d = await req.json(); } catch { return fail(400, '잘못된 요청입니다.'); }
  const okId = await same(String(d.id ?? '').trim(), env.ADMIN_ID);
  const okPw = await same(String(d.password ?? ''), env.ADMIN_PASSWORD);
  if (!okId || !okPw) {
    await env.DB.prepare('INSERT INTO login_fails (ip_hash, at) VALUES (?, ?)').bind(ip, now()).run();
    return fail(401, '아이디 또는 비밀번호가 맞지 않습니다.');
  }
  await env.DB.prepare('DELETE FROM login_fails WHERE ip_hash = ?').bind(ip).run();
  const token = hex(crypto.getRandomValues(new Uint8Array(32)));
  const t = now();
  await env.DB.prepare('INSERT INTO sessions (id, created_at, expires_at) VALUES (?, ?, ?)').bind(await sha256(token), t, t + IDLE_SEC).run();
  return json({ ok: true }, 200, { 'set-cookie': sessionCookie(token, MAX_SEC) });
}

async function logout(req, env) {
  const token = cookieToken(req);
  if (token) await env.DB.prepare('DELETE FROM sessions WHERE id = ?').bind(await sha256(token)).run();
  return json({ ok: true }, 200, { 'set-cookie': sessionCookie('', 0) });
}

const PASS_REQ = ['content-type', 'if-none-match', 'if-modified-since', 'x-github-api-version'];
const PASS_RES = ['content-type', 'etag', 'last-modified', 'link', 'x-ratelimit-limit', 'x-ratelimit-remaining', 'x-ratelimit-reset', 'x-github-request-id'];

async function github(req, url, env, rest) {
  let target;
  if (rest === '/api/graphql') {
    if (req.method !== 'POST') return fail(405, '허용되지 않은 요청입니다.');
    target = `${GH}/graphql`;
  } else if (rest.startsWith('/api/v3/')) {
    const p = rest.slice('/api/v3'.length);
    const repo = `/repos/${env.GITHUB_REPO}`.toLowerCase();
    const lp = p.toLowerCase();
    if (!(lp === '/user' || lp === repo || lp.startsWith(`${repo}/`))) return fail(403, '허용되지 않은 요청입니다.');
    target = `${GH}${p}${url.search}`;
  } else {
    return fail(404, '없는 주소입니다.');
  }
  const headers = new Headers({
    authorization: `Bearer ${env.GITHUB_TOKEN}`,
    'user-agent': 'arce-admin',
    accept: req.headers.get('accept') || 'application/vnd.github+json',
  });
  PASS_REQ.forEach(h => { const v = req.headers.get(h); if (v) headers.set(h, v); });
  const hasBody = !['GET', 'HEAD'].includes(req.method);
  const r = await fetch(target, { method: req.method, headers, body: hasBody ? await req.arrayBuffer() : undefined });
  const out = new Headers({ 'cache-control': 'no-store' });
  PASS_RES.forEach(h => { const v = r.headers.get(h); if (v) out.set(h, v); });
  return new Response(r.body, { status: r.status, headers: out });
}

async function admin(req, url, env) {
  const path = url.pathname.replace(/^\/admin\/api/, '');
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    const origin = req.headers.get('origin');
    if (origin !== env.SITE_ORIGIN) return fail(403, '허용되지 않은 요청입니다.');
  }
  if (path === '/login') return req.method === 'POST' ? login(req, env) : fail(405, '허용되지 않은 요청입니다.');
  if (path === '/logout') return req.method === 'POST' ? logout(req, env) : fail(405, '허용되지 않은 요청입니다.');
  if (!(await session(req, env))) return fail(401, '관리자 로그인이 필요합니다.');
  if (path === '/me') return json({ ok: true });
  if (path.startsWith('/gh/')) return github(req, url, env, path.slice(3));
  return fail(404, '없는 주소입니다.');
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    try {
      if (url.pathname.startsWith('/admin/api/')) return await admin(req, url, env);
      return fail(404, '없는 주소입니다.');
    } catch {
      return fail(500, '잠시 후 다시 시도해 주세요.');
    }
  },

  async scheduled(_event, env) {
    await env.DB.batch([
      env.DB.prepare('DELETE FROM sessions WHERE expires_at <= ? OR created_at <= ?').bind(now(), now() - MAX_SEC),
      env.DB.prepare('DELETE FROM login_fails WHERE at <= ?').bind(now() - 86400),
    ]);
  },
};
