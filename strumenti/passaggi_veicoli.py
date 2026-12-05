#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""passaggi_veicoli.py - verifica se, a Kasharaj, i passaggi di veicoli
eccitano il modo intorno a 110 Hz oppure no.

Metodo: spettro a finestre corte (1 s, FFT 16384) sulla registrazione intera,
energia per banda, individuazione dei transiti come picchi nella banda bassa
(20-60 Hz), confronto dell'energia 105-115 Hz dentro e fuori i transiti.

Se il tunnel si comporta da risonatore, l'energia a 110 Hz deve salire
DURANTE i transiti. Se resta piatta, l'osservazione non regge su questo file.
"""

import json
import sys
import wave
from pathlib import Path

import numpy as np

WAV = Path(sys.argv[1] if len(sys.argv) > 1 else "Lago_Kasharaj/20260125125116.WAV")
NFFT = 16384
HOP = 48000          # 1 s
BANDS = {"low20_60": (20, 60), "mid60_95": (60, 95), "t110": (105, 115), "hi120_300": (120, 300)}


def read_mono(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def main() -> int:
    x, sr = read_mono(WAV)
    win = np.hanning(NFFT).astype(np.float32)
    frames, times = [], []
    for start in range(0, len(x) - NFFT, HOP):
        seg = x[start:start + NFFT] * win
        frames.append(np.abs(np.fft.rfft(seg)) ** 2)
        times.append(start / sr)
    P = np.array(frames)
    f = np.fft.rfftfreq(NFFT, 1 / sr)
    bands = {k: (f >= lo) & (f <= hi) for k, (lo, hi) in BANDS.items()}
    E = {k: 10 * np.log10(np.maximum(P[:, m].mean(axis=1), 1e-20)) for k, m in bands.items()}

    base = np.percentile(E["low20_60"], 50)
    thr = base + 6.0
    passes = E["low20_60"] > thr

    out = {
        "file": str(WAV), "sample_rate": sr, "durata_s": round(len(x) / sr, 1),
        "finestre": len(times), "mediana_20_60_hz_dbfs": round(float(base), 2),
        "soglia_transito_dbfs": round(float(thr), 2),
        "transiti_rilevati": int(passes.sum()),
        "secondi_transito": round(float(passes.sum() * (HOP / sr)), 1),
        "medie_dbfs": {},
        "delta_transito_db": {},
    }
    for k in BANDS:
        inside = E[k][passes].mean() if passes.any() else float("nan")
        outside = E[k][~passes].mean() if (~passes).any() else float("nan")
        out["medie_dbfs"][k] = {"dentro": round(float(inside), 2), "fuori": round(float(outside), 2)}
        out["delta_transito_db"][k] = round(float(inside - outside), 2)

    if passes.any():
        out["correlazione_20_60_vs_110"] = round(float(np.corrcoef(E["low20_60"], E["t110"])[0, 1]), 3)

    # 10 transiti più forti, con contesto
    idx = np.argsort(E["low20_60"])[-10:][::-1]
    out["top_transiti"] = [
        {"t_s": round(float(times[i]), 1), "low_dbfs": round(float(E["low20_60"][i]), 2),
         "t110_dbfs": round(float(E["t110"][i]), 2)}
        for i in idx
    ]
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
