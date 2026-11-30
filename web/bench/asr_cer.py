"""CER and WER of the benchmark audio, transcribed by Whisper large-v3-turbo.

Reference and transcript both go through the same Vietnamese normalizer (backend/textnorm_vi.py), then lowercase
with punctuation removed, so "30°C" written by Whisper and "ba mươi độ xê" in the reference are not counted as errors.
CER is on characters without spaces, WER on words. RTF is server time over audio duration.

Run from web/ after run_bench.py:  python bench/asr_cer.py [--out bench/out]
Writes <out>/results_asr.json (per file) and <out>/summary.json (per configuration and per configuration|group).
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEB))
from backend.textnorm_vi import normalize_vi  # noqa: E402

import torch  # noqa: E402
from transformers import pipeline  # noqa: E402


def clean(s: str) -> str:
    s = unicodedata.normalize("NFC", normalize_vi(s)).lower()
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def edits(a, b) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).parent / "out"))
    out = Path(ap.parse_args().out)
    rows = json.loads((out / "results.json").read_text(encoding="utf-8"))

    device = "cuda:0" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device=device,
                   torch_dtype=torch.float32 if device == "cpu" else torch.float16)

    for r in rows:
        r["asr"] = asr(str(out / r["wav"]), generate_kwargs={"language": "vi", "task": "transcribe"})["text"].strip()
        ref, hyp = clean(r["text"]), clean(r["asr"])
        r["char_err"], r["char_len"] = edits(ref.replace(" ", ""), hyp.replace(" ", "")), len(ref.replace(" ", ""))
        r["word_err"], r["word_len"] = edits(ref.split(), hyp.split()), len(ref.split())
        print(r["config"], r["i"], f"CER {r['char_err'] / r['char_len'] * 100:.1f}", "|", r["asr"], flush=True)
    (out / "results_asr.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    agg = defaultdict(lambda: defaultdict(float))
    for r in rows:
        for k in (r["config"], f'{r["config"]}|{r["group"]}'):
            a = agg[k]
            a["ce"] += r["char_err"]; a["cl"] += r["char_len"]; a["we"] += r["word_err"]; a["wl"] += r["word_len"]
            a["el"] += r["elapsed"]; a["du"] += r["duration"]
    summary = {k: {"CER": round(v["ce"] / v["cl"] * 100, 1), "WER": round(v["we"] / v["wl"] * 100, 1),
                   "RTF": round(v["el"] / v["du"], 2), "gen_s": round(v["el"], 1), "audio_s": round(v["du"], 1)}
               for k, v in agg.items()}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in sorted(summary):
        print(k, summary[k])


if __name__ == "__main__":
    main()
