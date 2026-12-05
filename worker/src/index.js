// lesson-factory queue: D1 jobs table, a mobile RTL progress page, and a video route.
// Free plan only: no paid features, no R2, no ffmpeg here.

const JSON_HEADERS = {
  "content-type": "application/json; charset=utf-8",
  "cache-control": "no-store",
  "access-control-allow-origin": "*",
};

const json = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: JSON_HEADERS });
const now = () => new Date().toISOString();
const LEASE_MIN = 40;
const MAX_ATTEMPTS = 3;

function authed(req, env, which) {
  const want = which === "admin" ? env.ADMIN_TOKEN : env.WORKER_TOKEN;
  const got = req.headers.get("authorization") || "";
  return want && got === `Bearer ${want}`;
}

async function counts(env) {
  const rows = await env.DB.prepare("SELECT status, count(*) AS n FROM jobs GROUP BY status").all();
  const out = { queued: 0, running: 0, done: 0, failed: 0, total: 0 };
  for (const r of rows.results || []) {
    out[r.status] = r.n;
    out.total += r.n;
  }
  return out;
}

async function claim(env, worker) {
  const ts = now();
  const lease = new Date(Date.now() + LEASE_MIN * 60000).toISOString();
  const pick = await env.DB.prepare(
    "SELECT id FROM jobs WHERE status='queued' OR (status='running' AND lease_until < ?) ORDER BY id LIMIT 1"
  ).bind(ts).first();
  if (!pick) return { job: null };
  const upd = await env.DB.prepare(
    "UPDATE jobs SET status='running', worker_name=?, lease_until=?, attempts=attempts+1, updated_at=? " +
    "WHERE id=? AND (status='queued' OR lease_until < ?)"
  ).bind(worker, lease, ts, pick.id, ts).run();
  if (!upd.meta || !upd.meta.changes) return { job: null };
  const job = await env.DB.prepare("SELECT * FROM jobs WHERE id=?").bind(pick.id).first();
  return { job };
}

async function progressPage(env) {
  const c = await counts(env);
  const recent = await env.DB.prepare(
    "SELECT lesson_id, status, duration_sec, video_url, attempts, updated_at FROM jobs " +
    "WHERE status IN ('done','running','failed') ORDER BY updated_at DESC LIMIT 12"
  ).all();
  const pct = c.total ? Math.round((c.done / c.total) * 100) : 0;
  const rows = (recent.results || []).map((r) => {
    const label = { done: "تم", running: "شغال", failed: "فشل" }[r.status] || r.status;
    const link = r.video_url ? `<a href="/v/${r.lesson_id}.mp4">تشغيل</a>` : "—";
    const dur = r.duration_sec ? `${Math.round(r.duration_sec / 60)} د` : "—";
    return `<tr><td>${r.lesson_id}</td><td>${label}</td><td>${dur}</td><td>${link}</td></tr>`;
  }).join("");
  return `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${env.SITE_NAME || "مصنع الدروس"}</title>
<style>
:root{--g:#0c3e2f;--gold:#e2a83e;--ink:#1a201e;--muted:#6c7672}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;background:#f4f1e9;color:var(--ink)}
header{background:var(--g);color:#fff;padding:18px 16px;border-bottom:4px solid var(--gold)}
h1{margin:0;font-size:20px}
.wrap{padding:16px;max-width:760px;margin:0 auto}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.card{background:#fff;border-radius:14px;padding:14px;text-align:center;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.card b{display:block;font-size:30px;line-height:1.1}
.card span{color:var(--muted);font-size:13px}
.bar{height:14px;background:#e3ded1;border-radius:8px;overflow:hidden;margin:16px 0 6px}
.bar i{display:block;height:100%;background:var(--g);width:${pct}%}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:14px;overflow:hidden;margin-top:14px;font-size:14px}
th,td{padding:10px;text-align:right;border-bottom:1px solid #eee}
th{background:#eef3f0;font-weight:600}
a{color:#0c6b4f}
footer{color:var(--muted);font-size:12px;text-align:center;padding:18px}
</style></head><body>
<header><h1>${env.SITE_NAME || "مصنع الدروس"} · ${env.RELEASE_TAG || ""}</h1></header>
<div class="wrap">
<div class="grid">
<div class="card"><b>${c.done}</b><span>تم</span></div>
<div class="card"><b>${c.running}</b><span>شغال</span></div>
<div class="card"><b>${c.queued}</b><span>مستني</span></div>
<div class="card"><b>${c.failed}</b><span>فشل</span></div>
</div>
<div class="bar"><i></i></div>
<div style="color:var(--muted);font-size:13px">${pct}% من ${c.total} فيديو</div>
<table><thead><tr><th>الدرس</th><th>الحالة</th><th>المدة</th><th>الفيديو</th></tr></thead>
<tbody>${rows || '<tr><td colspan="4">لسه مفيش حاجة</td></tr>'}</tbody></table>
</div>
<footer>الصفحة بتتحدث لوحدها كل 15 ثانية · ${now()}</footer>
<script>setTimeout(()=>location.reload(),15000)</script>
</body></html>`;
}

async function serveVideo(name, req, env) {
  const upstream = `https://github.com/${env.REPO}/releases/download/${env.RELEASE_TAG}/${name}`;
  const headers = { "user-agent": "lesson-factory" };
  const range = req.headers.get("range");
  if (range) headers.range = range;
  const r = await fetch(upstream, { headers, redirect: "follow", cf: { cacheEverything: true, cacheTtl: 86400 } });
  const h = new Headers();
  for (const k of ["content-type", "content-length", "content-range", "etag", "last-modified"]) {
    const v = r.headers.get(k);
    if (v) h.set(k, v);
  }
  h.set("accept-ranges", "bytes");
  h.set("cache-control", "public, max-age=86400");
  h.set("access-control-allow-origin", "*");
  return new Response(r.body, { status: r.status, headers: h });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const p = url.pathname;

    if (req.method === "OPTIONS") {
      return new Response(null, { headers: { "access-control-allow-origin": "*", "access-control-allow-headers": "authorization,content-type", "access-control-allow-methods": "GET,POST" } });
    }

    if (p === "/" || p === "/index.html") {
      return new Response(await progressPage(env), { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
    }

    if (p === "/api/status") return json(await counts(env));

    if (p.startsWith("/v/")) return serveVideo(p.slice(3), req, env);

    if (p === "/api/jobs") {
      const rows = await env.DB.prepare("SELECT * FROM jobs ORDER BY updated_at DESC LIMIT 50").all();
      return json({ jobs: rows.results || [] });
    }

    if (req.method !== "POST") return json({ error: "not found" }, 404);
    const body = await req.json().catch(() => ({}));

    if (p === "/api/claim") {
      if (!authed(req, env, "worker")) return json({ error: "unauthorized" }, 401);
      return json(await claim(env, body.worker || "worker"));
    }

    if (p === "/api/heartbeat") {
      if (!authed(req, env, "worker")) return json({ error: "unauthorized" }, 401);
      const lease = new Date(Date.now() + LEASE_MIN * 60000).toISOString();
      await env.DB.prepare("UPDATE jobs SET lease_until=?, updated_at=? WHERE id=? AND status='running'")
        .bind(lease, now(), body.job_id).run();
      return json({ ok: true, lease_until: lease });
    }

    if (p === "/api/done") {
      if (!authed(req, env, "worker")) return json({ error: "unauthorized" }, 401);
      await env.DB.prepare("UPDATE jobs SET status='done', video_url=?, duration_sec=?, error=NULL, lease_until=NULL, updated_at=? WHERE id=?")
        .bind(body.video_url || "", body.duration_sec || 0, now(), body.job_id).run();
      return json({ ok: true });
    }

    if (p === "/api/fail") {
      if (!authed(req, env, "worker")) return json({ error: "unauthorized" }, 401);
      const job = await env.DB.prepare("SELECT attempts FROM jobs WHERE id=?").bind(body.job_id).first();
      const attempts = job ? job.attempts : MAX_ATTEMPTS;
      const status = attempts >= MAX_ATTEMPTS ? "failed" : "queued";
      await env.DB.prepare("UPDATE jobs SET status=?, error=?, lease_until=NULL, updated_at=? WHERE id=?")
        .bind(status, String(body.error || "").slice(0, 500), now(), body.job_id).run();
      return json({ ok: true, status });
    }

    if (p === "/api/enqueue") {
      if (!authed(req, env, "admin")) return json({ error: "unauthorized" }, 401);
      const lang = body.lang || "de";
      const level = body.level || "A1.1";
      const from = body.from || 1;
      const to = body.to || 220;
      const prefix = body.prefix || "a11";
      const stmt = env.DB.prepare(
        "INSERT OR IGNORE INTO jobs (lang, level, lesson_id, status, attempts, created_at, updated_at) VALUES (?,?,?,'queued',0,?,?)"
      );
      const batch = [];
      for (let i = from; i <= to; i++) {
        batch.push(stmt.bind(lang, level, `${prefix}-${String(i).padStart(3, "0")}`, now(), now()));
      }
      await env.DB.batch(batch);
      return json({ ok: true, enqueued: batch.length, ...(await counts(env)) });
    }

    if (p === "/api/retry-failed") {
      if (!authed(req, env, "admin")) return json({ error: "unauthorized" }, 401);
      const r = await env.DB.prepare("UPDATE jobs SET status='queued', attempts=0, error=NULL, lease_until=NULL, updated_at=? WHERE status='failed'").bind(now()).run();
      return json({ ok: true, requeued: (r.meta && r.meta.changes) || 0 });
    }

    return json({ error: "not found" }, 404);
  },
};
