"""
add_noise.py - make the v1.1 hard-split voicemail conditions from clean recordings.

    python cases/tools/add_noise.py                      # process every case in CONFIG
    python cases/tools/add_noise.py --cut V30=18.4       # V30: keep only the first 18.4 seconds

Input (put the files here, any of .mp3 .wav .m4a .aac):
    cases/hard_split_drafts/recordings/clean/V21.mp3 ... V30.mp3
    cases/hard_split_drafts/recordings/noise/street.*, restaurant.*, tv.*    (optional noise clips)
Output:
    cases/hard_split_drafts/recordings/processed/V21.wav ... V30.wav
    cases/hard_split_drafts/recordings/processed/conditions.json   (what was done to each file)

Noise is mixed at a fixed signal-to-noise ratio (SNR, in dB; lower = noisier), computed from the RMS
of the whole recording, so every condition is reproducible and can be reported exactly. If a noise clip
is missing, synthetic noise is generated instead (brown noise for "street", pink noise otherwise) and
this is recorded in conditions.json. A fixed random seed chooses where each noise clip starts.
Phone-line audio = 300-3400 Hz band-pass and 8 kHz sample rate, like a telephone voicemail.
Requires ffmpeg and numpy. The clean recordings are never modified.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "hard_split_drafts", "recordings")
CLEAN, NOISE, OUT = (os.path.join(BASE, d) for d in ("clean", "noise", "processed"))
SR = 44100
SEED = 20261126

# Conditions per case (edit here, then re-run). snr: dB. phone: telephone band. cut: seconds to keep.
CONFIG = {
    "V21": {},
    "V22": {},
    "V23": {"phone": True},
    "V24": {"phone": True},
    "V25": {"noise": "tv", "snr": 15},                     # mild
    "V26": {"noise": "street", "snr": 5},                  # strong
    "V27": {"noise": "restaurant", "snr": 5},              # strong
    "V28": {"noise": "street", "snr": 3},                  # strong
    "V29": {"noise": "tv", "snr": 10, "phone": True},      # moderate noise, then phone line
    "V30": {},                                             # recording already ends mid-number; use --cut V30=<s> to trim
}
EXTS = (".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg")


def find(folder, stem):
    for e in EXTS:
        p = os.path.join(folder, stem + e)
        if os.path.exists(p):
            return p
    return None


def decode(path):
    """Any audio file -> mono float32 array at SR."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def synth_noise(kind, n, rng):
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    spec /= f if kind == "brown" else np.sqrt(f)          # brown: 1/f^2 power, pink: 1/f power
    x = np.fft.irfft(spec, n)
    return (x / np.max(np.abs(x))).astype(np.float32)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) or 1e-12


def encode(x, path, phone):
    af = ["-af", "highpass=f=300,lowpass=f=3400", "-ar", "8000"] if phone else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-"]
                   + af + ["-c:a", "pcm_s16le", path], input=x.astype(np.float32).tobytes(), check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cut", action="append", default=[], help="CASE=SECONDS, e.g. V30=18.4")
    ap.add_argument("--cases", default="", help="comma-separated subset, e.g. V25,V26")
    a = ap.parse_args()
    for c in a.cut:
        cid, sec = c.split("=")
        CONFIG.setdefault(cid, {})["cut"] = float(sec)

    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(SEED)
    log_path = os.path.join(OUT, "conditions.json")
    log = json.load(open(log_path)) if os.path.exists(log_path) else {}
    todo = a.cases.split(",") if a.cases else list(CONFIG)
    for cid in todo:
        cfg = CONFIG[cid]
        src = find(CLEAN, cid)
        if not src:
            print(f"{cid}: no clean recording in {os.path.relpath(CLEAN)} - skipped")
            continue
        x = decode(src)
        entry = {"source": os.path.basename(src), "clean_seconds": round(len(x) / SR, 2)}
        if cfg.get("cut") is not None:
            x = x[: int(cfg["cut"] * SR)]
            entry["cut_at_seconds"] = cfg["cut"]
        elif "cut" in cfg:
            print(f"{cid}: needs a cut point, e.g. --cut {cid}=18.4 (listen and find the second after 'zero-one')")
        if cfg.get("noise"):
            kind = cfg["noise"]
            npath = find(NOISE, kind)
            if npath:
                n = decode(npath)
                reps = int(np.ceil((len(x) + SR) / len(n))) + 1
                n = np.tile(n, reps)
                start = int(rng.integers(0, len(n) - len(x)))
                n = n[start:start + len(x)]
                entry["noise"] = {"file": os.path.basename(npath), "start_seconds": round(start / SR, 2)}
            else:
                n = synth_noise("brown" if kind == "street" else "pink", len(x), rng)
                entry["noise"] = {"synthetic": "brown" if kind == "street" else "pink", "requested": kind}
            gain = rms(x) / (rms(n) * 10 ** (cfg["snr"] / 20))
            x = x + gain * n
            entry["snr_db"] = cfg["snr"]
        peak = float(np.max(np.abs(x))) if len(x) else 0
        if peak > 0.98:
            x = x * (0.98 / peak)
            entry["peak_normalized"] = True
        out = os.path.join(OUT, f"{cid}.wav")
        encode(x, out, cfg.get("phone", False))
        if cfg.get("phone"):
            entry["phone_line"] = "300-3400 Hz band-pass, 8 kHz"
        entry["output"] = os.path.basename(out)
        log[cid] = entry
        print(f"{cid}: {json.dumps({k: v for k, v in entry.items() if k != 'source'})}")
    with open(log_path, "w") as fh:
        json.dump(log, fh, indent=2)
    print(f"conditions written to {os.path.relpath(log_path)}")


if __name__ == "__main__":
    sys.exit(main())
