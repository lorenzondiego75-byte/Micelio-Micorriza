#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sismografo.py — stampa un WAV come un sismografo su carta.

Legge una registrazione, ne estrae l'inviluppo (o la forma d'onda) e la disegna
come una traccia continua: carta color avorio, righe al secondo, tacche al
minuto, penna rossa. Produce un PNG lunghissimo e/o un PDF a pagine continue.

Uso:
  python3 sismografo.py file.wav --out respiro --band 20 400 --sec-page 60
  python3 sismografo.py file.wav --out forma --mode wave --sec-page 30

Modalita':
  envelope  (default) energia nella banda scelta, in dB — mostra il "respiro"
  wave               ampiezza del segnale, come un sismografo classico
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spectral_scan import read_wav_mono  # noqa: E402


def decimate(x: np.ndarray, q: int) -> np.ndarray:
    if q <= 1:
        return x
    n = (len(x) // q) * q
    return x[:n].reshape(-1, q).mean(axis=1)


def band_envelope(x: np.ndarray, sr: int, lo: float, hi: float) -> tuple[np.ndarray, float]:
    """Inviliuppo nella banda [lo, hi] con passo 10 ms, a frequenza ridotta."""
    target = max(4 * hi, 2000.0)
    q = max(1, int(sr // target))
    fs = sr / q
    y = decimate(x, q)
    # passa-alto (rimozione deriva) + passa-basso per anti-alias della banda
    k = int(fs / max(lo, 1.0))
    if k > 1:
        kernel = np.ones(k) / k
        y = y - np.convolve(y, kernel, mode="same")
    n = 257
    fc = min(hi, fs / 2 * 0.9)
    t = np.arange(n) - (n - 1) / 2
    h = np.sinc(2 * fc / fs * t) * np.hamming(n)
    h /= h.sum()
    y = np.convolve(y, h, mode="same")
    env = np.abs(y)
    # media mobile 50 ms
    w = max(1, int(fs * 0.05))
    env = np.convolve(env, np.ones(w) / w, mode="same")
    step = max(1, int(round(fs * 0.01)))
    env = env[::step]
    return 20 * np.log10(np.maximum(env, 1e-9)), 1 / (fs / step)


def wave_trace(x: np.ndarray, sr: int, pps: float) -> tuple[np.ndarray, float]:
    """Picchi per colonna di carta (max |x|), a 'pps' colonne al secondo."""
    per = max(1, int(round(sr / pps)))
    n = (len(x) // per) * per
    y = np.abs(x[:n]).reshape(-1, per).max(axis=1)
    return 20 * np.log10(np.maximum(y, 1e-9)), per / sr


def draw_page(ax, t0: float, t1: float, env: np.ndarray, dt: float, *, mode: str,
              ylim: tuple[float, float], title: str, subtitle: str, minute_marks: bool):
    i0, i1 = int(t0 / dt), int(t1 / dt)
    seg = env[i0:i1]
    tt = t0 + np.arange(len(seg)) * dt
    ax.set_facecolor("#f4efe1")
    ax.set_xlim(t0, t1)
    ax.set_ylim(*ylim)
    # righe al secondo (sottili) e al minuto (più marcate)
    for s in range(int(np.floor(t0)), int(np.ceil(t1)) + 1):
        if s % 60 == 0:
            ax.axvline(s, color="#c9bfa5", lw=0.8, zorder=0)
        else:
            ax.axvline(s, color="#e3dbc8", lw=0.35, zorder=0)
    for y in np.arange(ylim[0], ylim[1] + 1e-9, 10):
        ax.axhline(y, color="#e3dbc8", lw=0.3, zorder=0)
    ax.plot(tt, seg, color="#8c1c13", lw=0.8, zorder=3)
    ax.fill_between(tt, ylim[0], seg, color="#8c1c13", alpha=0.12, zorder=2)
    ax.set_ylabel("dB" if mode == "envelope" else "dBFS")
    ax.set_xlabel("tempo (s)")
    ax.set_title(title, fontsize=10, loc="left")
    ax.text(0.995, 1.02, subtitle, transform=ax.transAxes, ha="right", va="bottom",
            fontsize=7, color="#6b6250")
    if minute_marks:
        for s in range(int(np.ceil(t0 / 60) * 60), int(t1) + 1, 60):
            ax.annotate(f"{s//60}′", (s, ylim[1]), xytext=(2, -10),
                        textcoords="offset points", fontsize=6, color="#6b6250")
    ax.tick_params(labelsize=7)
    for sp in ax.spines.values():
        sp.set_color("#b8ad93")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("wav", type=Path)
    ap.add_argument("--out", type=Path, required=True, help="prefisso dei file di uscita")
    ap.add_argument("--mode", choices=["envelope", "wave"], default="envelope")
    ap.add_argument("--band", nargs=2, type=float, default=[20, 400])
    ap.add_argument("--sec-page", type=float, default=60, help="secondi per pagina PDF")
    ap.add_argument("--pps", type=float, default=20, help="colonne di carta al secondo (PNG)")
    ap.add_argument("--png", action="store_true", help="genera anche il PNG continuo")
    ap.add_argument("--stack", type=float, default=0,
                    help="se >0, genera un PNG a righe impilate (elicografo) con questo passo in secondi")
    a = ap.parse_args()

    x, sr = read_wav_mono(a.wav)
    dur = len(x) / sr
    if a.mode == "envelope":
        env, dt = band_envelope(x, sr, a.band[0], a.band[1])
        mode_label = f"inviluppo {a.band[0]:.0f}-{a.band[1]:.0f} Hz"
    else:
        env, dt = wave_trace(x, sr, a.pps)
        mode_label = "forma d'onda (picchi)"

    lo = float(np.percentile(env, 1)); hi = float(np.percentile(env, 99.7))
    pad = max(2.0, (hi - lo) * 0.08)
    ylim = (lo - pad, hi + pad)
    head = f"{a.wav.name} · {mode_label} · {dur:.0f} s"

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    pdf_path = a.out.with_suffix(".pdf")
    with PdfPages(pdf_path) as pdf:
        t = 0.0
        while t < dur:
            t1 = min(t + a.sec_page, dur)
            fig, ax = plt.subplots(figsize=(11.7, 3.2), dpi=150)
            draw_page(ax, t, t1, env, dt, mode=a.mode, ylim=ylim, title=head,
                      subtitle=f"pagina {int(t/a.sec_page)+1} · carta continua", minute_marks=True)
            fig.tight_layout()
            pdf.savefig(fig)
            plt.close(fig)
            t = t1
    print("PDF:", pdf_path)

    if a.png:
        width_in = max(12.0, dur * a.pps / 100.0)
        fig, ax = plt.subplots(figsize=(width_in, 3.4), dpi=100)
        draw_page(ax, 0, dur, env, dt, mode=a.mode, ylim=ylim, title=head,
                  subtitle="traccia continua", minute_marks=True)
        fig.tight_layout()
        png_path = a.out.with_suffix(".png")
        fig.savefig(png_path, facecolor="#efe8d6")
        plt.close(fig)
        print("PNG:", png_path)

    if a.stack and a.stack > 0:
        rows = int(np.ceil(dur / a.stack))
        fig, axes = plt.subplots(rows, 1, figsize=(10, 0.55 * rows + 1.2), dpi=140, sharex=False)
        if rows == 1:
            axes = [axes]
        for i, ax in enumerate(axes):
            t0 = i * a.stack
            t1 = min(t0 + a.stack, dur)
            draw_page(ax, t0, t1, env, dt, mode=a.mode, ylim=ylim,
                      title=(head if i == 0 else ""), subtitle=f"{int(t0//60):02d}:{int(t0%60):02d}",
                      minute_marks=False)
            ax.set_xlabel("")
            ax.tick_params(labelsize=6)
        axes[-1].set_xlabel("tempo nella riga (s)")
        fig.suptitle(f"{a.wav.name} — elicografo, righe da {a.stack:.0f} s · {mode_label}",
                     fontsize=9, x=0.01, ha="left")
        fig.tight_layout(rect=[0, 0, 1, 0.97])
        sp = a.out.with_name(a.out.name + "_elicografo.png")
        fig.savefig(sp, facecolor="#efe8d6")
        plt.close(fig)
        print("PNG elicografo:", sp)

    print(f"durata {dur:.1f} s · passi {dt*1000:.0f} ms · scala {ylim[0]:.0f}..{ylim[1]:.0f} dB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
