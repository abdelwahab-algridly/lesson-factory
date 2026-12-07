"""A first pass over the spoken words: does the TTS clip behave like the IPA says?

Measures the length of each rendered word against the syllable count the IPA
gives, compared with the other words of the same vowel-length class. A long
vowel that comes out short shows up as a clip far shorter than its class.
Does not measure stress position, schwa quality or a final -er.
"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "render"))
import build as B
from tts import cache_key, synth_many

VOWELS = "aɪʊɛœøɔæɐəɜiyeuɵɒʌ"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache", "audio")


def syllables(ipa):
    core = ipa.strip("[]").replace("ˈ", "").replace("ˌ", "")
    return max(1, sum(1 for ch in core if ch in VOWELS))


def main(path, voice):
    data = json.load(open(path, encoding="utf-8"))
    rows, items = [], []
    for w in data["audio_check"]:
        text = w["word"] + "."
        p = os.path.join(CACHE, "chk-%s.mp3" % cache_key(text, voice, "-12%"))
        items.append({"text": text, "voice": voice, "rate": "-12%", "path": p})
        rows.append(dict(w, clip=p, text=text))
    synth_many(items, concurrency=6)
    for r in rows:
        r["dur"] = B.probe_duration(r["clip"])
        r["syll"] = syllables(r["ipa"]) if r["ipa"] else None
        r["per_syll"] = (r["dur"] / r["syll"]) if r["syll"] else None
    classes = {}
    for r in rows:
        if r["per_syll"]:
            classes.setdefault(r["expected_vowel_length"], []).append(r["per_syll"])
    med = {k: sorted(v)[len(v) // 2] for k, v in classes.items() if v}
    passed, flagged, uncheckable = [], [], []
    for r in rows:
        if not r["ipa"]:
            uncheckable.append(r["word"])
            continue
        m = med.get(r["expected_vowel_length"])
        ratio = (r["per_syll"] / m) if m else 1.0
        r["ratio"] = round(ratio, 2)
        (flagged if (ratio < 0.7 or ratio > 1.4) else passed).append(r["word"])
    print(json.dumps({"checked": len(rows), "pass": len(passed), "flagged": flagged,
                      "uncheckable_no_ipa": uncheckable,
                      "median_s_per_syllable": {k: round(v, 3) for k, v in med.items()}},
                     ensure_ascii=False, indent=1))
    json.dump(rows, open("/tmp/audio_check.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
