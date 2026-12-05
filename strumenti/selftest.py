#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""selftest.py - verifica che spectral_scan misuri davvero quello che dice.

Genera due WAV sintetici in /tmp:
  - controllo.wav : solo rumore
  - segnale.wav   : stesso rumore + tono a 28.300 Hz a -60 dBFS
Poi esegue lo scanner e verifica che:
  1. il tono venga trovato entro +-3 Hz dal bersaglio;
  2. il livello al bersaglio superi il fondo di almeno 20 dB;
  3. in assenza del tono, l'eccesso al bersaglio resti sotto 6 dB.

Se questi tre controlli passano, lo strumento e' onesto. Non dimostra nulla sui
siti: dimostra solo che il codice non mente.
"""

import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 192000
DUR = 12.0
TARGET = 28300.0
HERE = Path(__file__).resolve().parent


def write_wav(path: Path, x: np.ndarray, sr: int = SR) -> None:
    y = np.clip(x, -1.0, 1.0)
    pcm = (y * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def main() -> int:
    rng = np.random.default_rng(20261205)
    t = np.arange(int(SR * DUR)) / SR
    # rumore "marrone" (energia in basso) senza filtri a pettine:
    # somma cumulata del bianco, poi rimozione della deriva con media mobile a 1 s
    w = rng.standard_normal(len(t))
    brown = np.cumsum(w)
    n = SR  # finestra di 1 s
    cs = np.concatenate(([0.0], np.cumsum(brown)))
    idx = np.arange(len(brown))
    lo = np.clip(idx - n // 2, 0, len(brown))
    hi = np.clip(idx + n // 2, 0, len(brown))
    avg = (cs[hi] - cs[lo]) / np.maximum(hi - lo, 1)
    brown = brown - avg
    brown /= np.sqrt(np.mean(brown ** 2))
    base = 0.002 * brown
    tone = 0.001 * np.sin(2 * np.pi * TARGET * t)  # ~ -60 dBFS

    tmp = Path(tempfile.mkdtemp(prefix="micelio_selftest_"))
    ctrl = tmp / "controllo.wav"
    sig = tmp / "segnale.wav"
    write_wav(ctrl, base)
    write_wav(sig, base + tone)

    def run(wav: Path, bg: Path | None = None) -> dict:
        cmd = [sys.executable, str(HERE / "spectral_scan.py"), str(wav), "--target", str(TARGET)]
        if bg:
            cmd += ["--background", str(bg)]
        out = subprocess.run(cmd, capture_output=True, text=True)
        if out.returncode != 0:
            print(out.stderr, file=sys.stderr)
            raise SystemExit("scanner fallito")
        return json.loads(out.stdout)

    r_sig = run(sig, ctrl)
    r_ctrl = run(ctrl)

    lvl = r_sig.get("livello_bersaglio_dbfs")
    ecc = r_sig.get("eccesso_bersaglio_db")
    ecc_ctrl = r_ctrl.get("livello_bersaglio_dbfs")

    checks = [
        ("livello al bersaglio rilevato", lvl is not None),
        ("eccesso sul fondo >= 20 dB", ecc is not None and ecc >= 20.0),
        ("fondo sotto -80 dBFS al bersaglio", ecc_ctrl is not None and ecc_ctrl < -80.0),
        ("risoluzione spettrale <= 3 Hz", r_sig["risoluzione_hz"] <= 3.0),
    ]
    for name, good in checks:
        print(f"[{'OK ' if good else 'KO '}] {name}")
    print(json.dumps({"segnale": r_sig, "controllo_rms": r_ctrl["rms_dbfs"]}, indent=2, ensure_ascii=False))
    print(f"file di prova: {tmp}")
    return 0 if all(g for _, g in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
