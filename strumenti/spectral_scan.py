#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""spectral_scan.py - analisi spettrale riproducibile di registrazioni di campo.

Nato per il nodo Visoko / Zavidovici (Progetto Micelio), ma generico.

Uso:
    python3 spectral_scan.py segnale.wav --target 28300 --json out.json --png out.png
    python3 spectral_scan.py segnale.wav --background rumore.wav --target 28300

Cosa fa, senza magie:
  1. legge un WAV PCM (16/24/32 bit), somma i canali a mono;
  2. calcola lo spettro MEDIO a segmenti (Welch, finestra di Hann, 50% overlap);
  3. riporta i picchi locali in dBFS con frequenza e banda;
  4. se riceve un fondo (background), sottrae lo spettro di fondo e riporta
     l'eccesso in dB alla frequenza bersaglio: e' questo che distingue un tono
     del sito da un tono dello strumento.

Limite dichiarato: il modulo `wave` della stdlib non legge WAV float o compressi.
Se il file non e' PCM, il programma lo dice e si ferma, non indovina.
"""

from __future__ import annotations

import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np


def read_wav_mono(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as w:
        ch, width, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if width == 1:
        x = np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0
        x /= 128.0
    elif width == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif width == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        v = np.where(v >= 1 << 23, v - (1 << 24), v)
        x = v.astype(np.float64) / float(1 << 23)
    elif width == 4:
        x = np.frombuffer(raw, dtype="<i4").astype(np.float64) / float(1 << 31)
    else:
        raise SystemExit(f"larghezza campione non gestita: {width*8} bit")
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def highpass(x: np.ndarray, sr: int, fc: float) -> np.ndarray:
    """Taglio netto delle frequenze sotto fc con maschera FFT (zero-phase)."""
    if fc <= 0:
        return x
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / sr)
    X[f < fc] = 0
    return np.fft.irfft(X, n=n)


def mean_spectrum(x: np.ndarray, sr: int, nfft: int = 1 << 16) -> tuple[np.ndarray, np.ndarray]:
    if len(x) < nfft:
        nfft = 1 << int(np.floor(np.log2(len(x))))
        if nfft < 1024:
            raise SystemExit("segnale troppo corto per una FFT utile")
    win = np.hanning(nfft)
    step = nfft // 2
    acc = np.zeros(nfft // 2 + 1)
    k = 0
    for start in range(0, len(x) - nfft + 1, step):
        seg = x[start:start + nfft] * win
        acc += np.abs(np.fft.rfft(seg)) ** 2
        k += 1
    psd = acc / max(k, 1)
    # spettro di ampiezza calibrato: una sinusoide a fondo scala legge 0 dBFS
    amp = 2.0 * np.sqrt(np.maximum(psd, 1e-24)) / np.sum(win)
    freqs = np.fft.rfftfreq(nfft, d=1.0 / sr)
    return freqs, 20.0 * np.log10(np.maximum(amp, 1e-12))


def band_level(freqs: np.ndarray, spec: np.ndarray, f0: float, half: float) -> float:
    m = (freqs >= f0 - half) & (freqs <= f0 + half)
    if not np.any(m):
        return float("nan")
    return float(spec[m].max())


def find_peaks(freqs: np.ndarray, spec: np.ndarray, n: int = 8, min_delta_db: float = 6.0) -> list[dict]:
    out = []
    median = np.median(spec)
    for i in range(2, len(spec) - 2):
        if spec[i] > spec[i - 1] and spec[i] >= spec[i + 1] and spec[i] - median > min_delta_db:
            out.append({"hz": round(float(freqs[i]), 2), "dbfs": round(float(spec[i]), 2)})
    out.sort(key=lambda d: d["dbfs"], reverse=True)
    return out[:n]


def scan(path: Path, target: float | None, nfft: int, hpf: float = 0.0) -> dict:
    x, sr = read_wav_mono(path)
    if hpf:
        x = highpass(x, sr, hpf)
    freqs, spec = mean_spectrum(x, sr, nfft)
    res = {
        "file": str(path),
        "sample_rate": sr,
        "durata_s": round(len(x) / sr, 3),
        "rms_dbfs": round(float(20 * np.log10(max(np.sqrt(np.mean(x ** 2)), 1e-12))), 2),
        "nfft": nfft,
        "hpf_hz": hpf,
        "risoluzione_hz": round(sr / nfft, 3),
        "picchi": find_peaks(freqs, spec),
    }
    if target is not None:
        lvl = band_level(freqs, spec, target, max(sr / nfft, 5.0))
        res["bersaglio_hz"] = target
        res["livello_bersaglio_dbfs"] = round(lvl, 2) if lvl == lvl else None
    return res, freqs, spec


def main() -> int:
    ap = argparse.ArgumentParser(description="Spettro medio di un WAV di campo (stile Welch).")
    ap.add_argument("wav", type=Path)
    ap.add_argument("--background", type=Path, default=None, help="WAV di fondo, stesso strumento, luogo di controllo")
    ap.add_argument("--target", type=float, default=None, help="frequenza bersaglio in Hz (es. 28300)")
    ap.add_argument("--nfft", type=int, default=1 << 16)
    ap.add_argument("--hpf", type=float, default=0.0, help="taglia le frequenze sotto questo valore (Hz)")
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--png", type=Path, default=None)
    a = ap.parse_args()

    res, freqs, spec = scan(a.wav, a.target, a.nfft, a.hpf)

    if a.background is not None:
        bres, bfreqs, bspec = scan(a.background, a.target, a.nfft, a.hpf)
        if bres["sample_rate"] != res["sample_rate"]:
            print("ATTENZIONE: fondo e segnale hanno sample rate diverso: confronto non valido", file=sys.stderr)
        diff = spec - bspec
        res["fondo"] = {"file": str(a.background), "rms_dbfs": bres["rms_dbfs"], "picchi": bres["picchi"]}
        res["eccesso_max_db"] = round(float(np.max(diff)), 2)
        res["eccesso_hz"] = round(float(freqs[int(np.argmax(diff))]), 2)
        if a.target is not None:
            half = max(res["risoluzione_hz"], 5.0)
            res["eccesso_bersaglio_db"] = round(
                float(band_level(freqs, diff, a.target, half)), 2)

    if a.png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(11, 4.5), dpi=140)
        ax.semilogx(freqs[1:], spec[1:], lw=0.7, color="#2b6cb0", label="segnale")
        if a.background is not None:
            ax.semilogx(bfreqs[1:], bspec[1:], lw=0.6, color="#a0aec0", alpha=0.85, label="fondo")
        if a.target:
            ax.axvline(a.target, color="#c53030", ls="--", lw=0.9)
            ax.annotate(f"{a.target/1000:.3f} kHz", (a.target, ax.get_ylim()[0]),
                        rotation=90, fontsize=7, va="bottom", ha="right", color="#c53030")
        ax.set_xlabel("Hz"); ax.set_ylabel("dBFS"); ax.set_title(a.wav.name)
        ax.grid(True, which="both", alpha=0.25); ax.legend(fontsize=8)
        fig.tight_layout(); fig.savefig(a.png)

    print(json.dumps(res, indent=2, ensure_ascii=False))
    if a.json:
        a.json.write_text(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
