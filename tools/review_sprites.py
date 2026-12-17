"""Waveform + spectrogram per sprite-synced sound, with the sprite's sync frames marked."""
import json, os, sys
import numpy as np
from scipy.io import wavfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
import build_sprites as bs
import build_signature as bsig

ROOT = bs.ROOT
import build_batch3 as bb3
groups = [("sprites", list(bs.SPRITES)), ("signature", list(bsig.SIG)), ("batch3", list(bb3.B3))]
per = 7
for prefix, keys in groups:
  for page in range(0, len(keys), per):
      chunk = keys[page:page + per]
      fig, axes = plt.subplots(len(chunk), 2, figsize=(14, 2.2 * len(chunk)), gridspec_kw={"width_ratios": [1, 2]})
      for key, ax in zip(chunk, np.atleast_2d(axes)):
          sr, x = wavfile.read(os.path.join(ROOT, key, "sound.wav"))
          x = x if x.ndim == 2 else x[:, None]
          mm = x.astype(float).mean(1) / 32768
          meta = json.load(open(os.path.join(ROOT, key, "meta.json")))
          tt = np.arange(len(mm)) / sr
          ax[0].plot(tt, mm, lw=0.3, color="#5b3fa0")
          ax[0].set_ylim(-1, 1); ax[0].set_title(key, fontsize=9, loc="left")
          ax[1].specgram(mm, NFFT=1024, Fs=sr, noverlap=768, cmap="magma", vmin=-120, vmax=-30)
          ax[1].set_yscale("symlog", linthresh=200); ax[1].set_ylim(30, 20000)
          sp = meta["sprite"]; ft = 1 / sp["fps"]
          for f in range(sp["frames"] + 1):
              for a in ax:
                  a.axvline(f * ft, color="white", lw=0.3, alpha=0.35)
          sy = sp["sync_seconds"]
          for h in sy.get("hits", []):
              for a in ax:
                  a.axvline(h, color="#00ff88", lw=1.0, alpha=0.9)
          if "peak" in sy:
              for a in ax:
                  a.axvline(sy["peak"], color="#ffdd00", lw=0.8, ls="--", alpha=0.9)
          if "pulse" in sy:
              for a in ax:
                  a.axvline(sy["pulse"], color="#ff8800", lw=0.8, ls=":", alpha=0.9)
      plt.tight_layout()
      out = os.path.join(ROOT, "review", f"{prefix}_{page//per+1}.png")
      plt.savefig(out, dpi=70); plt.close()
      print(out)
