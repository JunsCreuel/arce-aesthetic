const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status,
  headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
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

let certCache = { at: 0, keys: [] };
const b64u = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(s.length / 4) * 4, '=')), c => c.charCodeAt(0));

async function verifyAccess(req, env) {
  const team = (env.ACCESS_TEAM_DOMAIN || '').replace(/\/+$/, '');
  if (!team || !env.ACCESS_AUD) return null;
  const token = req.headers.get('cf-access-jwt-assertion');
  if (!token) return null;
  const [h, p, sig] = token.split('.');
  if (!h || !p || !sig) return null;
  let header, payload;
  try {
    header = JSON.parse(new TextDecoder().decode(b64u(h)));
    payload = JSON.parse(new TextDecoder().decode(b64u(p)));
  } catch { return null; }
  if (header.alg !== 'RS256') return null;
  if (Date.now() - certCache.at > 600_000 || !certCache.keys.some(k => k.kid === header.kid)) {
    const r = await fetch(`${team}/cdn-cgi/access/certs`);
    if (!r.ok) return null;
    certCache = { at: Date.now(), keys: (await r.json()).keys || [] };
  }
  const jwk = certCache.keys.find(k => k.kid === header.kid);
  if (!jwk) return null;
  const key = await crypto.subtle.importKey('jwk', jwk, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
  const ok = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64u(sig), new TextEncoder().encode(`${h}.${p}`));
  if (!ok) return null;
  const now = Date.now() / 1000;
  const aud = Array.isArray(payload.aud) ? payload.aud : [payload.aud];
  if (!aud.includes(env.ACCESS_AUD) || payload.iss !== team || !(payload.exp > now) || (payload.nbf && payload.nbf > now + 60)) return null;
  const allow = (env.ADMIN_EMAILS || '').split(',').map(s => s.trim().toLowerCase()).filter(Boolean);
  const email = String(payload.email || '').toLowerCase();
  if (allow.length && !allow.includes(email)) return null;
  return email || 'admin';
}

async function admin(req, url, env) {
  const path = url.pathname.replace(/^\/admin\/api/, '');
  if (req.method !== 'GET') {
    const origin = req.headers.get('origin');
    if (origin !== env.SITE_ORIGIN) return fail(403, '허용되지 않은 요청입니다.');
  }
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
      if (url.pathname.startsWith('/admin/api/')) {
        if (!(await verifyAccess(req, env))) return fail(401, '관리자 로그인이 필요합니다.');
        return await admin(req, url, env);
      }
      return fail(404, '없는 주소입니다.');
    } catch {
      return fail(500, '잠시 후 다시 시도해 주세요.');
    }
  },

  async scheduled(_event, env) {
    await env.DB.batch([
      env.DB.prepare(`DELETE FROM comments WHERE status != 'approved' AND created_at < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-${KEEP_DAYS} days')`),
      env.DB.prepare(`UPDATE comments SET ip_hash = NULL WHERE ip_hash IS NOT NULL AND created_at < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-${KEEP_DAYS} days')`),
    ]);
  },
};
