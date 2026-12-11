#!/usr/bin/env python3
"""sfx_tools.py: house sound for wyz-edit-kit, built on the CC0 library next to this folder.

  python3 sfx_tools.py pad --dur 30 --out music.wav [--peak -20]
      Slow airy pad music bed: low warm drone + high glassy shimmer + air. No drums, no plucks,
      nothing in the 300-2000 Hz voice range, so it sits under a voice.
  python3 sfx_tools.py place --cues cues.json --dur 30 --out sfx.wav [--db -17]
      Places each sound so its loudest instant lands exactly on the cue time.
      cues.json: [{"t": 1.25, "file": "ui_pack_07.wav", "fx": "card pops in"}, ...]
      Optional per cue: "db" (peak level, default --db), "maxlen" (seconds to keep).
      File names are looked up in ../sfx_openverse/hits/ unless a full path is given.
      Writes sfx.wav plus sfx_log.json (what landed where, for QA).

House rules (see the sound skill): one whoosh per video at most, the rest clean cuts; varied real sounds
matched to each graphic; peaks about -17 dB. Mono, 48 kHz, 16-bit WAV in and out.
"""
from __future__ import annotations

import argparse
import json
import os
import wave

import numpy as np

SR = 48000
HITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx_openverse", "hits")
ROOTS = [41, 45, 43, 38]  # F2 A2 G2 D2, one every SEGMENT seconds
SEGMENT = 8.0
FADE_IN, FADE_OUT = 1.5, 2.5


def read_wav(path: str) -> np.ndarray:
    with wave.open(path) as w:
        if w.getsampwidth() != 2 or w.getframerate() != SR:
            raise SystemExit(f"{path}: needs 16-bit {SR} Hz WAV (got {w.getsampwidth() * 8}-bit {w.getframerate()} Hz)")
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
        return x.reshape(-1, w.getnchannels()).mean(axis=1)


def write_wav(path: str, x: np.ndarray) -> None:
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def peak_db(x: np.ndarray, db: float) -> np.ndarray:
    return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)


def lowpass(x: np.ndarray, fc: float) -> np.ndarray:
    s, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(s / (1 + (f / fc) ** 4), len(x))


def highpass(x: np.ndarray, fc: float) -> np.ndarray:
    s, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(s * (f / fc) ** 4 / (1 + (f / fc) ** 4), len(x))


def hz(midi: int) -> float:
    return 440 * 2 ** ((midi - 69) / 12)


def pad(dur: float, peak: float) -> np.ndarray:
    n = int(dur * SR)
    bass, shim = np.zeros(n), np.zeros(n)
    for i in range(int(dur / SEGMENT) + 2):
        a = int(i * SEGMENT * SR)
        if a >= n:
            break
        length = int((SEGMENT + 3) * SR)
        b = min(a + length, n)
        tt = np.arange(b - a) / SR
        env = np.minimum(1, tt / 2.5) * np.minimum(1, (length - np.arange(b - a)) / SR / 3)
        f = hz(ROOTS[i % 4])
        for d in (-0.1, 0.1):
            bass[a:b] += env * (np.sin(2 * np.pi * f * (1 + d / 100) * tt) + 0.6 * np.sin(4 * np.pi * f * tt)
                                + 0.3 * np.sin(6 * np.pi * f * tt))
        for m in (ROOTS[i % 4] + 48, ROOTS[i % 4] + 55):
            shim[a:b] += env * np.sin(2 * np.pi * hz(m) * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 5 + m))
    t = np.arange(n) / SR
    air = highpass(lowpass(np.random.default_rng(5).standard_normal(n), 9000), 3500) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 11))
    mus = lowpass(bass, 320) * 0.35 + highpass(shim, 2200) * 0.5 + air * 0.25
    fi, fo = min(int(FADE_IN * SR), n // 3), min(int(FADE_OUT * SR), n // 3)
    mus[:fi] *= np.linspace(0, 1, fi)
    mus[-fo:] *= np.linspace(1, 0, fo)
    return peak_db(mus, peak)


def onset(x: np.ndarray) -> int:
    k = int(0.002 * SR)
    return int(np.argmax(np.convolve(np.abs(x), np.ones(k) / k, "same")))


def place(cues: list[dict], dur: float, default_db: float) -> tuple[np.ndarray, list[dict]]:
    n = int(dur * SR)
    track, log = np.zeros(n), []
    whooshes = [c for c in cues if "whoosh" in os.path.basename(c["file"])]
    if len(whooshes) > 1:
        raise SystemExit(f"house rule: at most one whoosh per video (got {len(whooshes)})")
    for c in cues:
        path = c["file"] if os.path.isabs(c["file"]) else os.path.join(HITS, c["file"])
        s = read_wav(path)
        if c.get("maxlen"):
            s = s[: int(float(c["maxlen"]) * SR)]
        s = peak_db(s, float(c.get("db", default_db)))
        tail = min(int(0.06 * SR), len(s))
        s[-tail:] *= np.linspace(1, 0, tail)
        start = int(round(float(c["t"]) * SR)) - onset(s)
        a, b = max(start, 0), min(start + len(s), n)
        if a < b:
            track[a:b] += s[a - start: b - start]
        log.append({"t": c["t"], "file": c["file"], "db": c.get("db", default_db), "fx": c.get("fx", "")})
    return track, log


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pad")
    p.add_argument("--dur", type=float, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--peak", type=float, default=-20)
    q = sub.add_parser("place")
    q.add_argument("--cues", required=True)
    q.add_argument("--dur", type=float, required=True)
    q.add_argument("--out", required=True)
    q.add_argument("--db", type=float, default=-17)
    args = ap.parse_args()
    if args.cmd == "pad":
        write_wav(args.out, pad(args.dur, args.peak))
        print(f"pad: {args.dur}s -> {args.out}")
        return
    with open(args.cues, encoding="utf-8") as fh:
        track, log = place(json.load(fh), args.dur, args.db)
    write_wav(args.out, track)
    with open(os.path.splitext(args.out)[0] + "_log.json", "w") as fh:
        json.dump(log, fh, indent=1)
    print(f"place: {len(log)} sounds, peak {20 * np.log10(np.abs(track).max() + 1e-9):.1f} dB -> {args.out}")


if __name__ == "__main__":
    main()
