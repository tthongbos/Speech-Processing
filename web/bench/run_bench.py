"""Generate the benchmark audio through a running Vọng server.

Same sentences for every configuration, one preset voice ("Nữ, giọng vừa") as the OmniVoice prompt, seed 42,
and every job is a fresh generation (the result and sentence caches are bypassed by checking the flags it returns).
Writes <out>/results.json and one WAV per (configuration, sentence) into <out>/wav/.

Run from web/ while the server is up:  python bench/run_bench.py [--base http://localhost:8000] [--out bench/out]
"""
import argparse
import json
import time
import urllib.request
from pathlib import Path

SENTENCES = [
    ("thường", "Sáng nay trời mát, mẹ em đi chợ mua rau và cá về nấu canh."),
    ("thường", "Thư viện trường mở cửa từ sáng đến tối, sinh viên có thể mượn sách miễn phí."),
    ("số", "Ngày 23/11/2026, giá vé là 1.250.000 đồng."),
    ("số", "Lúc 7:30 sáng, nhiệt độ ngoài trời là 30°C, độ ẩm 80%."),
    ("tiếng Anh", "Chiều nay team mình có meeting để chốt deadline cho project."),
    ("tiếng Anh", "Bạn nhớ gửi email và cập nhật file Excel trước thứ sáu nhé."),
    ("dài", "Khi mùa mưa đến, những con đường ở thành phố thường ngập nước, khiến người đi làm phải dậy sớm hơn, "
            "chọn lối đi khác và mang theo áo mưa để kịp giờ vào công ty."),
    ("dài", "Nhóm chúng em đã thử nhiều cách để giọng đọc tự nhiên hơn, từ việc chỉnh tốc độ, thay giọng mẫu "
            "cho đến chuẩn hoá các con số trước khi đưa vào mô hình."),
    ("thanh điệu", "Bà ba bán bánh bèo, bà bảy bán bánh bò, bà bốn bán bánh bột."),
    ("thanh điệu", "Ma, má, mà, mả, mã, mạ là sáu tiếng khác nhau chỉ vì dấu thanh."),
]

PROMPT_FILE = "nu-vua.wav"  # preset "Nữ, giọng vừa" (FLEURS), see backend/presets/presets.json
SEED = 42

# name, engine, params. *_raw turn the Vietnamese normalizer off to measure its effect.
CONFIGS = [
    ("mms", "model2", {"normalize_vi": True}),
    ("mms_raw", "model2", {"normalize_vi": False}),
    ("omni16", "omnivoice", {"num_step": 16, "normalize_vi": True}),
    ("omni16_raw", "omnivoice", {"num_step": 16, "normalize_vi": False}),
    ("omni8", "omnivoice", {"num_step": 8, "normalize_vi": True}),
    ("omni32", "omnivoice", {"num_step": 32, "normalize_vi": True}),
]


class Api:
    def __init__(self, base: str):
        self.base = base.rstrip("/")

    def call(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read())

    def download(self, url: str, dst: Path):
        with urllib.request.urlopen(self.base + url, timeout=600) as r:
            dst.write_bytes(r.read())

    def wait_ready(self):
        while True:
            try:
                s = self.call("GET", "/api/status")
                if all(e["state"] in ("ready", "error") for e in s["engines"].values()):
                    return s
            except OSError:
                pass
            time.sleep(3)

    def run(self, engine, voice_id, text, ref_text, params):
        job = self.call("POST", "/api/jobs", {"engine": engine, "voice_id": voice_id if engine == "omnivoice" else "",
                                              "text": text, "ref_text": ref_text, "params": params})
        while job["status"] not in ("done", "error", "cancelled"):
            time.sleep(0.2)
            job = self.call("GET", f"/api/jobs/{job['id']}")
        if job["status"] != "done":
            raise RuntimeError(job.get("error"))
        return job["result"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8000")
    ap.add_argument("--out", default=str(Path(__file__).parent / "out"))
    args = ap.parse_args()
    out = Path(args.out)
    (out / "wav").mkdir(parents=True, exist_ok=True)
    api = Api(args.base)

    status = api.wait_ready()
    if status.get("mock"):
        raise SystemExit("server runs with --mock; start it with the real models")
    print("engines", {k: (v["state"], v["device"]) for k, v in status["engines"].items()}, flush=True)
    voice = next(v for v in api.call("GET", "/api/voices")["voices"] if v.get("original") == PROMPT_FILE)
    ref_text = voice["transcript"]

    # warm-up: puts the voice prompt into the cache so encoding it is not counted in RTF
    api.run("omnivoice", voice["id"], "Xin chào các bạn.", ref_text, {"num_step": 8, "seed": 1})
    api.run("model2", "", "Xin chào các bạn.", "", {"seed": 1})

    rows = []
    for name, engine, params in CONFIGS:
        for i, (group, text) in enumerate(SENTENCES):
            r = api.run(engine, voice["id"], text, ref_text, {**params, "seed": SEED})
            if r["result_cached"] or r["segments_cached"]:
                raise SystemExit(f"{name} #{i} came from the cache; clear it (POST /api/cache/clear) and rerun")
            wav = Path("wav") / f"{name}_{i:02d}.wav"
            api.download(r["url"], out / wav)
            rows.append({"config": name, "engine": engine, "params": params, "i": i, "group": group, "text": text,
                         "duration": r["duration"], "elapsed": r["elapsed"], "rtf": r["rtf"],
                         "text_used": r["text_used"], "wav": wav.as_posix()})
            print(name, i, f"{r['duration']:.2f}s audio, {r['elapsed']:.2f}s", flush=True)
    (out / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
