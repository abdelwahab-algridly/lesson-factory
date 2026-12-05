# lesson-factory

Free video factory for the A1.1 lesson videos (220 per level, one platform per language).

- **Voice**: edge-tts (free, no key). Several clips per lesson in parallel.
- **Cards + teacher**: Pillow, drawn in code. No photos, no real voices.
- **Render**: ffmpeg, 1280x720, per block, then concatenated to one 540-660 s mp4.
- **Where it runs**: GitHub Actions on this public repo (free minutes, 20 parallel jobs, 6 h per job).
- **Storage**: a public GitHub Release per language (`videos-de`). Nothing is ever deleted.
- **Queue + progress page**: Cloudflare Worker + D1 (`worker/`).

## Layout

```
languages.json                 one entry per language (voices, names, prefix)
lessons/<lang>/A1.1/*.json     one lesson per file (see schema below)
render/build.py                lesson JSON -> mp4 (+ .meta.json with timings)
render/tts.py                  edge-tts in parallel, cached by text hash
render/cards.py                every card type + the teacher character
scripts/make_pilot_lessons.py  the three pilot lessons, hand written
worker/                        queue API, progress page, video route
```

## Lesson JSON

```json
{
  "id": "a11-001", "lang": "de", "level": "A1.1",
  "title": "...", "teacher": "teacher_f1",
  "voice": {"narration": "ar-EG-SalmaNeural", "target": "de-DE-KatjaNeural"},
  "duration_target_sec": 600,
  "blocks": [
    {"n": 1, "speaker": "narration", "text": "الكلام بالعامية", "onscreen": "اللي على السبورة", "card": "board"}
  ]
}
```

`speaker` is `narration` (Egyptian Arabic) or `target` (the language being taught).
`card` is `title`, `board`, `letter`, `wordlist` or `quiz`.
Optional per block: `heading`, `sub`, `big`, `rows`, `options`, `pause_sec`, `extra_pause`, `rate`.

## Run one lesson locally

```
pip install -r requirements.txt
python render/build.py --lesson lessons/de/A1.1/a11-001.json --out out/a11-001.mp4
```

## Run on GitHub Actions

Actions -> render-lessons -> Run workflow, `lessons=a11-001,a11-002,a11-003`.
Each lesson is its own job; the finished mp4 goes to the `videos-de` release and the
timings are kept as an artifact and in the job summary.
