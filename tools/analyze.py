"""Analyse rendered sounds (lufs column = max400, see tools/audiometrics.py): levels, band balance, clicks, loop seams; write spectrogram sheets to review/."""
import glob, json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy import signal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(f for f in glob.glob(os.path.join(ROOT, "*", "**", "sound.wav"), recursive=True) if "/tools/" not in f and "/review/" not in f and "/study/" not in f)
rows = []
imgs = []
for f in files:
    key = os.path.relpath(os.path.dirname(f), ROOT)
    sr, x = wavfile.read(f)
    x = x.astype(float) / 32768
    m = x.mean(axis=1) if x.ndim == 2 else x
    meta = json.load(open(os.path.join(os.path.dirname(f), "meta.json")))
    fr, t, S = signal.spectrogram(m, sr, nperseg=1024, noverlap=768)
    P = S.mean(axis=1) + 1e-20
    tot = P.sum()
    b = lambda lo, hi: 10 * np.log10(P[(fr >= lo) & (fr < hi)].sum() / tot)
    centroid = float((fr * P).sum() / tot)
    # clicks: largest sample jump relative to local RMS
    d = np.abs(np.diff(m))
    click = float(d.max() / (np.sqrt(np.mean(m ** 2)) + 1e-9))
    seam = None
    if meta["type"] == "loop":
        jump = abs(m[0] - m[-1])
        typ = np.median(np.abs(np.diff(m)))
        seam = float(jump / (typ + 1e-9))
        # also compare looped copies spectra: fine if periodic
    dc = float(np.mean(m))
    rows.append(dict(key=key, dur=round(len(m)/sr, 2), lufs=(meta.get("loudness") or {}).get("max400_lufs", meta.get("loudness_lufs")), tp=meta.get("true_peak_dbtp"),
                     low=round(b(20, 150), 1), mid=round(b(150, 2000), 1), hi=round(b(2000, 5000), 1), top=round(b(5000, 24000), 1),
                     centroid=int(centroid), click=round(click, 2), seam=None if seam is None else round(seam, 2), dc=round(dc, 5),
                     start=round(float(np.abs(m[:4]).max()), 4), enddb=round(20*np.log10(np.sqrt(np.mean(m[-480:]**2))+1e-9), 1)))
    imgs.append((key, m, sr))

print("%-38s %5s %6s %5s | %6s %6s %6s %6s %6s | %5s %5s" % ("sound", "dur", "lufs", "tp", "low", "mid", "2-5k", ">5k", "centr", "click", "seam"))
for r in rows:
    print("%-38s %5.2f %6.1f %5s | %6.1f %6.1f %6.1f %6.1f %6d | %5.2f %5s" % (r["key"], r["dur"], r["lufs"], r["tp"], r["low"], r["mid"], r["hi"], r["top"], r["centroid"], r["click"], r["seam"]))

os.makedirs(os.path.join(ROOT, "review"), exist_ok=True)
per = 10
for page in range(0, len(imgs), per):
    chunk = imgs[page:page + per]
    fig, axes = plt.subplots(len(chunk), 2, figsize=(14, 2.1 * len(chunk)), gridspec_kw={"width_ratios": [1, 2]})
    for (key, m, sr), ax in zip(chunk, np.atleast_2d(axes)):
        tt = np.arange(len(m)) / sr
        ax[0].plot(tt, m, lw=0.3, color="#5b3fa0")
        ax[0].set_ylim(-1, 1); ax[0].set_title(key, fontsize=9, loc="left")
        ax[1].specgram(m, NFFT=1024, Fs=sr, noverlap=768, cmap="magma", vmin=-120, vmax=-30)
        ax[1].set_yscale("symlog", linthresh=200); ax[1].set_ylim(30, 20000)
    plt.tight_layout()
    plt.savefig(os.path.join(ROOT, "review", f"sheet_{page//per+1}.png"), dpi=70)
    plt.close()
json.dump(rows, open(os.path.join(ROOT, "review", "analysis.json"), "w"), indent=1)
