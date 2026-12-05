"""One queue slot: claim a job from the Worker, render it, publish it, mark it done.

Run by .github/workflows/queue-runner.yml, 20 slots in parallel. Each slot keeps
claiming until the queue is empty or the time budget runs out.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def api(env, path, payload=None, timeout=60):
    url = env["WORKER_URL"].rstrip("/") + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("authorization", "Bearer " + env["WORKER_TOKEN"])
    req.add_header("content-type", "application/json")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def run(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout)[-2000:])
    return p


def render(lesson_path, out_path, workers):
    t0 = time.time()
    run([sys.executable, os.path.join(HERE, "render", "build.py"),
         "--lesson", lesson_path, "--out", out_path, "--workers", str(workers)])
    return time.time() - t0


def publish(env, path, tag):
    repo = env["REPO"]
    env2 = dict(os.environ, GH_TOKEN=env["GH_TOKEN"])
    subprocess.run(["gh", "release", "view", tag], env=env2, capture_output=True)
    subprocess.run(["gh", "release", "create", tag, "--title", "Lesson videos",
                    "--notes", "Published by the render queue. Nothing here is ever deleted."],
                   env=env2, capture_output=True)
    run(["gh", "release", "upload", tag, path, "--clobber"], env=env2)
    return "https://github.com/%s/releases/download/%s/%s" % (repo, tag, os.path.basename(path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", type=int, default=1)
    ap.add_argument("--lang", default="de")
    ap.add_argument("--level", default="A1.1")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-hours", type=float, default=5.5)
    args = ap.parse_args()

    env = {k: os.environ.get(k, "") for k in ("WORKER_URL", "WORKER_TOKEN", "GH_TOKEN", "REPO")}
    tag = os.environ.get("RELEASE_TAG") or "videos-%s" % args.lang
    deadline = time.time() + args.max_hours * 3600
    worker = "slot-%02d" % args.slot
    done = 0

    while time.time() < deadline:
        try:
            claimed = api(env, "/api/claim", {"worker": worker})
        except urllib.error.URLError as exc:
            print("claim failed:", exc, flush=True)
            time.sleep(30)
            continue
        job = claimed.get("job")
        if not job:
            print("%s: queue empty" % worker, flush=True)
            return
        lid = job["lesson_id"]
        print("%s: got %s (attempt %s)" % (worker, lid, job.get("attempts")), flush=True)
        lesson_path = os.path.join(HERE, "lessons", args.lang, args.level, lid + ".json")
        out_path = os.path.join(HERE, "out", lid + ".mp4")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        try:
            if not os.path.exists(lesson_path):
                raise RuntimeError("lesson file missing: %s" % lesson_path)
            took = render(lesson_path, out_path, args.workers)
            meta = json.load(open(os.path.splitext(out_path)[0] + ".meta.json", encoding="utf-8"))
            url = publish(env, out_path, tag)
            api(env, "/api/done", {"job_id": job["id"], "video_url": url,
                                   "duration_sec": meta["duration_sec"]})
            done += 1
            print("%s: done %s in %.0fs (%ss video)" % (worker, lid, took, meta["duration_sec"]), flush=True)
        except Exception as exc:  # noqa: BLE001
            print("%s: FAILED %s: %s" % (worker, lid, exc), flush=True)
            try:
                api(env, "/api/fail", {"job_id": job["id"], "error": str(exc)[:400]})
            except Exception:  # noqa: BLE001
                pass
    print("%s: time budget reached, %d done" % (worker, done), flush=True)


if __name__ == "__main__":
    main()
