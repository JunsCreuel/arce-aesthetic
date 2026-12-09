const json = (data, status = 200, extra = {}) => new Response(JSON.stringify(data), {
  status,
  headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...extra },
});
const fail = (status, message) => json({ ok: false, message }, status);

const SLUG = /^[a-z0-9-]{1,80}$/;
const WINDOW_MIN = 10;
const LIMIT_PER_WINDOW = 3;
const KEEP_DAYS = 30;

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

let postsCache = { at: 0, list: [] };
async function posts(env) {
  if (Date.now() - postsCache.at < 60_000) return postsCache.list;
  const r = await fetch(`${env.SITE_ORIGIN}/news-index.json`, { cf: { cacheTtl: 60 } });
  const list = r.ok ? await r.json() : [];
  postsCache = { at: Date.now(), list };
  return list;
}

const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').replace(/\r\n?/g, '\n').trim().slice(0, max);

async function listPublic(url, env) {
  const post = url.searchParams.get('post') || '';
  if (!SLUG.test(post)) return fail(400, '잘못된 요청입니다.');
  const { results } = await env.DB.prepare(
    "SELECT id, name, body, reply, reply_at, created_at FROM comments WHERE post = ? AND status = 'approved' ORDER BY created_at ASC, id ASC LIMIT 300",
  ).bind(post).all();
  return json({ ok: true, comments: results });
}

async function create(req, env) {
  if (Number(req.headers.get('content-length') || 0) > 8000) return fail(413, '내용이 너무 깁니다.');
  let d;
  try { d = await req.json(); } catch { return fail(400, '잘못된 요청입니다.'); }
  const post = String(d.post || '');
  const name = clean(d.name, 20);
  const body = clean(d.body, 1000);
  if (!SLUG.test(post)) return fail(400, '잘못된 요청입니다.');
  if (!name || !body) return fail(400, '닉네임과 댓글을 입력해 주세요.');
  if (d.website || Number(d.elapsed) < 3000) return json({ ok: true, status: 'pending' });
  const target = (await posts(env)).find(p => p.slug === post);
  if (!target || target.comments === false) return fail(404, '댓글을 받지 않는 게시글입니다.');

  const ip = req.headers.get('cf-connecting-ip') || '';
  const ipHash = ip ? await sha256((await salt(env)) + ip) : null;
  if (ipHash) {
    const row = await env.DB.prepare(
      `SELECT COUNT(*) AS n FROM comments WHERE ip_hash = ? AND created_at > strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-${WINDOW_MIN} minutes')`,
    ).bind(ipHash).first();
    if (row && row.n >= LIMIT_PER_WINDOW) return fail(429, '잠시 후 다시 남겨 주세요.');
  }
  await env.DB.prepare('INSERT INTO comments (post, name, body, ip_hash) VALUES (?, ?, ?, ?)').bind(post, name, body, ipHash).run();
  return json({ ok: true, status: 'pending' });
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
  if (path === '/comments' && req.method === 'GET') {
    const status = url.searchParams.get('status') || 'pending';
    const where = ['pending', 'approved', 'hidden'].includes(status) ? 'WHERE status = ?' : '';
    const stmt = env.DB.prepare(`SELECT id, post, name, body, status, reply, reply_at, created_at FROM comments ${where} ORDER BY created_at DESC, id DESC LIMIT 500`);
    const { results } = await (where ? stmt.bind(status) : stmt).all();
    const counts = await env.DB.prepare('SELECT status, COUNT(*) AS n FROM comments GROUP BY status').all();
    return json({ ok: true, comments: results, counts: Object.fromEntries(counts.results.map(r => [r.status, r.n])) });
  }
  const m = path.match(/^\/comments\/(\d+)$/);
  if (!m) return fail(404, '없는 주소입니다.');
  const id = Number(m[1]);
  if (req.method === 'DELETE') {
    await env.DB.prepare('DELETE FROM comments WHERE id = ?').bind(id).run();
    return json({ ok: true });
  }
  if (req.method === 'POST') {
    let d;
    try { d = await req.json(); } catch { return fail(400, '잘못된 요청입니다.'); }
    if (d.action === 'approve' || d.action === 'hide' || d.action === 'pending') {
      const status = { approve: 'approved', hide: 'hidden', pending: 'pending' }[d.action];
      await env.DB.prepare('UPDATE comments SET status = ? WHERE id = ?').bind(status, id).run();
      return json({ ok: true });
    }
    if (d.action === 'reply') {
      const reply = clean(d.reply, 1000);
      await env.DB.prepare("UPDATE comments SET reply = ?, reply_at = CASE WHEN ? = '' THEN NULL ELSE strftime('%Y-%m-%dT%H:%M:%SZ', 'now') END WHERE id = ?")
        .bind(reply || null, reply, id).run();
      return json({ ok: true });
    }
    return fail(400, '잘못된 요청입니다.');
  }
  return fail(405, '허용되지 않은 요청입니다.');
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    try {
      if (url.pathname === '/api/comments') {
        if (req.method === 'GET') return await listPublic(url, env);
        if (req.method === 'POST') return await create(req, env);
        return fail(405, '허용되지 않은 요청입니다.');
      }
      if (url.pathname.startsWith('/admin/api/')) return await admin(req, url, env);
      return fail(404, '없는 주소입니다.');
    } catch {
      return fail(500, '잠시 후 다시 시도해 주세요.');
    }
  },

  async scheduled(_event, env) {
    await env.DB.batch([
      env.DB.prepare(`DELETE FROM comments WHERE status != 'approved' AND created_at < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-${KEEP_DAYS} days')`),
      env.DB.prepare(`UPDATE comments SET ip_hash = NULL WHERE ip_hash IS NOT NULL AND created_at < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-${KEEP_DAYS} days')`),
      env.DB.prepare('DELETE FROM sessions WHERE expires_at <= ? OR created_at <= ?').bind(now(), now() - MAX_SEC),
      env.DB.prepare('DELETE FROM login_fails WHERE at <= ?').bind(now() - 86400),
    ]);
  },
};
