// lesson-factory: progress page + video route.
//
// The queue lives where the truth already lives: the lesson files in the public
// repo are the work, and the published videos in the GitHub release are the
// progress. `missing` is therefore the queue, and a slot picks its share of it.
// No database is needed, so nothing here touches the account's database limits.
//
// Free plan only. This Worker never renders anything and holds no secrets.

const CACHE_TTL = 300;

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "access-control-allow-origin": "*" },
  });

async function releaseAssets(env) {
  const cache = caches.default;
  const key = new Request(`https://lesson-factory.cache/assets/${env.RELEASE_TAG}`);
  const hit = await cache.match(key);
  if (hit) return hit.json();

  const out = { tag: env.RELEASE_TAG, assets: [], fetched_at: new Date().toISOString(), error: null };
  try {
    const r = await fetch(`https://api.github.com/repos/${env.REPO}/releases/tags/${env.RELEASE_TAG}`, {
      headers: { "user-agent": "lesson-factory", accept: "application/vnd.github+json" },
      cf: { cacheTtl: 60, cacheEverything: true },
    });
    if (r.ok) {
      const j = await r.json();
      out.assets = (j.assets || []).map((a) => ({
        name: a.name,
        mb: Math.round((a.size / 1e6) * 10) / 10,
        at: a.updated_at,
        url: a.browser_download_url,
      }));
    } else if (r.status !== 404) {
      out.error = `github ${r.status}`;
    }
  } catch (e) {
    out.error = String(e).slice(0, 120);
  }
  await cache.put(
    key,
    new Response(JSON.stringify(out), {
      headers: { "content-type": "application/json", "cache-control": `max-age=${CACHE_TTL}` },
    })
  );
  return out;
}

function lessonIds(env) {
  const prefix = env.LESSON_PREFIX || "a11";
  const n = Number(env.LESSON_COUNT || 220);
  const ids = [];
  for (let i = 1; i <= n; i++) ids.push(`${prefix}-${String(i).padStart(3, "0")}`);
  return ids;
}

async function state(env) {
  const rel = await releaseAssets(env);
  const done = new Set(rel.assets.map((a) => a.name.replace(/\.mp4$/, "")));
  const ids = lessonIds(env);
  const missing = ids.filter((id) => !done.has(id));
  return {
    total: ids.length,
    done: ids.length - missing.length,
    missing,
    error: rel.error,
    assets: rel.assets,
    fetched_at: rel.fetched_at,
    tag: rel.tag,
  };
}

async function progressPage(env) {
  const s = await state(env);
  const pct = s.total ? Math.round((s.done / s.total) * 100) : 0;
  const rows = s.assets
    .slice()
    .sort((a, b) => a.name.localeCompare(b.name))
    .slice(-14)
    .reverse()
    .map((a) => `<tr><td>${a.name.replace(/\.mp4$/, "")}</td><td>${a.mb} م.ب</td><td><a href="/v/${a.name}">تشغيل</a></td></tr>`)
    .join("");
  const warn = s.error ? `<p style="color:#a33">تعذر تحديث الأرقام من GitHub دلوقتي (${s.error}). الأرقام اللي تحت آخر قراءة ناجحة.</p>` : "";
  return `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${env.SITE_NAME || "مصنع الدروس"}</title>
<style>
:root{--g:#0c3e2f;--gold:#e2a83e;--ink:#1a201e;--muted:#6c7672}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;background:#f4f1e9;color:var(--ink)}
header{background:var(--g);color:#fff;padding:18px 16px;border-bottom:4px solid var(--gold)}
h1{margin:0;font-size:19px}
.wrap{padding:16px;max-width:760px;margin:0 auto}
.big{background:#fff;border-radius:16px;padding:18px;text-align:center;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.big b{display:block;font-size:44px;line-height:1.1;color:var(--g)}
.big span{color:var(--muted);font-size:14px}
.bar{height:14px;background:#e3ded1;border-radius:8px;overflow:hidden;margin:14px 0 6px}
.bar i{display:block;height:100%;background:var(--g);width:${pct}%}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:14px;overflow:hidden;margin-top:14px;font-size:14px}
th,td{padding:10px;text-align:right;border-bottom:1px solid #eee}
th{background:#eef3f0;font-weight:600}
a{color:#0c6b4f}
footer{color:var(--muted);font-size:12px;text-align:center;padding:18px}
</style></head><body>
<header><h1>${env.SITE_NAME || "مصنع الدروس"} · ${env.RELEASE_TAG || ""}</h1></header>
<div class="wrap">
${warn}
<div class="big"><b>${s.done} / ${s.total}</b><span>فيديو جاهز</span></div>
<div class="bar"><i></i></div>
<div style="color:var(--muted);font-size:13px">${pct}% خلص · فاضل ${s.missing.length} فيديو</div>
<table><thead><tr><th>الدرس</th><th>الحجم</th><th>الفيديو</th></tr></thead>
<tbody>${rows || '<tr><td colspan="3">لسه مفيش فيديوهات منشورة</td></tr>'}</tbody></table>
</div>
<footer>آخر تحديث ${s.fetched_at} · الصفحة بتتحدث لوحدها كل دقيقة</footer>
<script>setTimeout(()=>location.reload(),60000)</script>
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


const SUB_BASE = "https://raw.githubusercontent.com/abdelwahab-algridly/lesson-factory/main/subs";
const SUB_LANGS = [
  ["ar", "العربية"], ["en", "English"], ["fr", "Français"], ["it", "Italiano"],
  ["es", "Español"], ["tr", "Türkçe"], ["ru", "Русский"],
];

async function subTrack(lesson, lang) {
  const r = await fetch(`${SUB_BASE}/${lang}/${lesson}.vtt`, {
    headers: { "user-agent": "lesson-factory" },
    cf: { cacheTtl: 300, cacheEverything: true },
  });
  if (!r.ok) return "";
  return await r.text();
}

function watchPage(env, lesson) {
  const opts = SUB_LANGS.map(([c, n]) => `<option value="${c}">${n}</option>`).join("");
  return `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${lesson} · ${env.SITE_NAME || "مصنع الدروس"}</title>
<style>
:root{--g:#0c3e2f;--gold:#e2a83e;--ink:#1a201e;--muted:#6c7672}
*{box-sizing:border-box}
body{margin:0;background:#0b0f0d;color:#fff;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif}
header{background:var(--g);padding:10px 14px;display:flex;align-items:center;gap:10px;border-bottom:3px solid var(--gold)}
header b{font-size:15px;font-weight:600}
header select{margin-left:auto;background:#0a2e23;color:#fff;border:1px solid #2d5a49;border-radius:10px;padding:7px 9px;font-size:14px}
video{width:100%;display:block;background:#000}
.strip{padding:10px 14px 14px;background:#0b0f0d;min-height:86px}
.de{color:#9fb3aa;font-size:14px;line-height:1.35;direction:ltr;text-align:left}
.tr{font-size:20px;line-height:1.4;margin-top:6px;font-weight:600}
.hint{color:var(--muted);font-size:12px;margin-top:8px}
</style></head><body>
<header><b>${lesson}</b><select id="lang" aria-label="subtitle language">${opts}</select></header>
<video id="v" controls playsinline preload="metadata" src="/v/${lesson}.mp4"></video>
<div class="strip"><div class="de" id="de"></div><div class="tr" id="tr" dir="auto"></div></div>
<div class="hint">German stays on the board; the line below follows your language. <span id="cur"></span></div>
<script>
const LANGS = ${JSON.stringify(SUB_LANGS)};
const LESSON = ${JSON.stringify(lesson)};
const sel = document.getElementById("lang");
const elDe = document.getElementById("de"), elTr = document.getElementById("tr");
const v = document.getElementById("v");

function detect(){
  const saved = localStorage.getItem("lf_lang");
  if (saved && LANGS.some(([c]) => c === saved)) return saved;
  const list = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"];
  for (const tag of list) {
    const two = String(tag).toLowerCase().slice(0, 2);
    const hit = LANGS.find(([c]) => c === two);
    if (hit) return hit[0];
  }
  return "en";
}
function parse(vtt){
  const out = [];
  if (!vtt) return out;
  for (const block of vtt.replace(/\\r/g, "").split("\\n\\n")) {
    const lines = block.split("\\n").filter(Boolean);
    const i = lines.findIndex((l) => l.includes("-->"));
    if (i < 0) continue;
    const [a, b] = lines[i].split("-->").map((x) => x.trim());
    const toSec = (t) => { const p = t.split(":").map(Number); return p.length === 3 ? p[0]*3600 + p[1]*60 + p[2] : p[0]*60 + p[1]; };
    out.push({ s: toSec(a), e: toSec(b), text: lines.slice(i + 1).join(" ") });
  }
  return out;
}
async function load(lang){
  const [de, tr] = await Promise.all([
    fetch("/s/de/" + LESSON + ".vtt").then((r) => r.text()).catch(() => ""),
    fetch("/s/" + lang + "/" + LESSON + ".vtt").then((r) => r.text()).catch(() => ""),
  ]);
  return { de: parse(de), tr: parse(tr) };
}
let tracks = { de: [], tr: [] };
function pick(list, t){
  let lo = 0, hi = list.length - 1, hit = null;
  while (lo <= hi) { const m = (lo + hi) >> 1; const c = list[m];
    if (t < c.s) hi = m - 1; else if (t > c.e) lo = m + 1; else { hit = c; break; } }
  return hit;
}
function tick(){
  const t = v.currentTime;
  const d = pick(tracks.de, t), x = pick(tracks.tr, t);
  elDe.textContent = d ? d.text : "";
  elTr.textContent = x ? x.text : "";
}
async function apply(lang){
  sel.value = lang;
  localStorage.setItem("lf_lang", lang);
  document.getElementById("cur").textContent = lang.toUpperCase();
  tracks = await load(lang);
  tick();
}
sel.addEventListener("change", () => apply(sel.value));
v.addEventListener("timeupdate", tick);
v.addEventListener("seeked", tick);
apply(detect());
</script></body></html>`;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const p = url.pathname;
    if (p === "/") {
      return new Response(await progressPage(env), {
        headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" },
      });
    }
    if (p === "/api/status") {
      const s = await state(env);
      return json({ total: s.total, done: s.done, missing: s.missing.length, error: s.error, tag: s.tag });
    }
    if (p === "/api/missing") {
      const s = await state(env);
      return json({ tag: s.tag, total: s.total, done: s.done, missing: s.missing });
    }
    if (p === "/api/assets") {
      const s = await state(env);
      return json({ assets: s.assets });
    }
    if (p.startsWith("/v/")) return serveVideo(p.slice(3), req, env);
    if (p.startsWith("/s/")) {
      const parts = p.slice(3).split("/");
      if (parts.length === 2) {
        const txt = await subTrack(parts[1].replace(/\.vtt$/, ""), parts[0]);
        return new Response(txt, { headers: { "content-type": "text/vtt; charset=utf-8", "access-control-allow-origin": "*", "cache-control": "public, max-age=300" } });
      }
      return json({ error: "bad subtitle path" }, 404);
    }
    if (p.startsWith("/w/")) {
      const lesson = p.slice(3).replace(/[^a-z0-9-]/gi, "");
      return new Response(watchPage(env, lesson), {
        headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" },
      });
    }
    return json({ error: "not found" }, 404);
  },
};
