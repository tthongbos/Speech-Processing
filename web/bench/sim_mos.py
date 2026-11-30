"""Speaker similarity (SIM) and predicted MOS of the benchmark audio.

SIM: cosine between speaker embeddings of each generated file and of the prompt, with SpeechBrain ECAPA-TDNN
(speechbrain/spkrec-ecapa-voxceleb), 16 kHz. To read the numbers, it also prints anchors: the prompt against
every other preset voice (different real speakers) and the two halves of the prompt against each other.
MOS: torchaudio SQUIM_SUBJECTIVE, a model that predicts MOS (1-5) given a clean non-matching reference;
averaged over two references (presets other than the prompt). This is a prediction, not a listening test.

Run from web/ after run_bench.py:  python bench/sim_mos.py [--out bench/out]
Writes <out>/results_sim_mos.json (per file) and <out>/summary_sim_mos.json.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
import torchaudio.functional as AF
import torchaudio.pipelines as P
from speechbrain.inference.speaker import EncoderClassifier

WEB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEB))
from backend.audio import read_wav  # noqa: E402

PRESETS = WEB / "backend" / "presets"
PROMPT = "nu-vua"                    # Nữ, giọng vừa: the OmniVoice prompt in run_bench.py
MOS_REFS = ["nam-tram", "nu-cao"]    # Nam, giọng trầm; Nữ, giọng cao


def load16(path) -> torch.Tensor:
    a, sr = read_wav(path)
    t = torch.from_numpy(np.asarray(a, dtype=np.float32))
    return AF.resample(t, sr, 16000) if sr != 16000 else t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).parent / "out"))
    out = Path(ap.parse_args().out)

    enc = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb",
                                         savedir=str(out / "ecapa"), run_opts={"device": "cpu"})
    squim = P.SQUIM_SUBJECTIVE.get_model().eval()
    refs = [load16(PRESETS / f"{s}.wav") for s in MOS_REFS]

    @torch.no_grad()
    def emb(t):
        return torch.nn.functional.normalize(enc.encode_batch(t[None]).squeeze(), dim=-1)

    @torch.no_grad()
    def mos(t):
        return float(np.mean([squim(t[None], r[None]).item() for r in refs]))

    prompt = load16(PRESETS / f"{PROMPT}.wav")
    ep = emb(prompt)
    half = len(prompt) // 2
    names = {v["slug"]: v["name"] for v in json.loads((PRESETS / "presets.json").read_text(encoding="utf-8"))["voices"]}
    anchors = {
        "sim_prompt_halves": round(float(emb(prompt[:half]) @ emb(prompt[half:])), 3),
        "sim_prompt_vs_other_presets": {names[p.stem]: round(float(ep @ emb(load16(p))), 3)
                                        for p in sorted(PRESETS.glob("*.wav")) if p.stem != PROMPT},
        "mos_prompt": round(mos(prompt), 2),
    }
    print("anchors", json.dumps(anchors, ensure_ascii=False), flush=True)

    rows = json.loads((out / "results.json").read_text(encoding="utf-8"))
    agg = defaultdict(lambda: {"sim": [], "mos": []})
    for r in rows:
        t = load16(out / r["wav"])
        r["sim"], r["mos_pred"] = float(ep @ emb(t)), mos(t)
        agg[r["config"]]["sim"].append(r["sim"])
        agg[r["config"]]["mos"].append(r["mos_pred"])
        print(r["config"], r["i"], f"SIM {r['sim']:.3f}", f"MOS {r['mos_pred']:.2f}", flush=True)

    summary = {k: {"SIM": round(float(np.mean(v["sim"])), 3), "SIM_sd": round(float(np.std(v["sim"])), 3),
                   "MOS_pred": round(float(np.mean(v["mos"])), 2), "MOS_sd": round(float(np.std(v["mos"])), 2)}
               for k, v in agg.items()}
    summary["_anchors"] = anchors
    (out / "results_sim_mos.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "summary_sim_mos.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in sorted(summary):
        print(k, summary[k])


if __name__ == "__main__":
    main()
