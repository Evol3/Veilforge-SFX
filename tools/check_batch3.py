"""Batch 3 checks against Sound Check's metrics (review/batch-01.md section c, applied where relevant).
Usage: python tools/check_batch3.py <metrics dir from review/tools/sc_analyze.py>
Read-only."""
import glob, json, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = sys.argv[1]
rows = {r["key"]: r for r in json.load(open(os.path.join(d, "metrics.json")))["rows"]}
sim = json.load(open(os.path.join(d, "similarity.json")))
sd = {}
for s in sim:
    sd[(s["a"], s["b"])] = sd[(s["b"], s["a"])] = s["mfcc_dist"]
M = lambda k: rows[k]["lufs_M_max"]
B3 = [k for k in rows if k.split("/")[0] in ("particles", "stage", "gacha", "status")]
out = []


def res(name, ok, msg):
    out.append("%-4s %-22s %s" % ("PASS" if ok else "FAIL", name, msg))


combat = [k for k in rows if k.split("/")[0] in ("slashes", "impacts", "projectiles", "magic") and rows[k]["type"] == "one-shot"]
cmed = float(np.median([M(k) for k in combat]))
amb = [k for k in B3 if k.startswith("stage/") and rows[k]["type"] == "loop" and k != "stage/boss-aura-rift"]
gaps = {k: round(cmed - M(k), 1) for k in amb}
res("ambience under combat", all(g >= 10 for g in gaps.values()), "combat median %.2f; LU under: %s" % (cmed, gaps))
boss = cmed - M("stage/boss-aura-rift")
burn = cmed - M("status/burn")
res("status/boss loops", boss >= 10 and burn >= 10, "boss-aura-rift %.1f LU, burn loop %.1f LU under combat median" % (boss, burn))

rev = ["gacha/reveal-sr", "gacha/reveal-ssr", "gacha/reveal-ur", "gacha/reveal-lr"]
lv = [M(k) for k in rev]
durs = [rows[k]["duration_s"] if "duration_s" in rows[k] else None for k in rev]
durs = [round(sf.info(os.path.join(ROOT, k, "sound.wav")).duration, 2) for k in rev]
steps = [round(b - a, 2) for a, b in zip(lv, lv[1:])]
lib = [M("ui/reveal-" + t) for t in ("spark", "blaze", "nova", "eclipse")]
res("reveal ladder", all(s >= 1.0 for s in steps) and all(b > a for a, b in zip(durs, durs[1:])),
    "M %s steps %s; durations %s; library stings %s" % ([round(v, 2) for v in lv], steps, durs, [round(v, 2) for v in lib]))

bad = []
for k in B3:
    dr, kp = rows[k]["phone_loudness_drop_lu"], rows[k]["phone_energy_retained_pct"]
    if (dr < -6 and not (k.startswith("stage/") and rows[k]["type"] == "loop")) or kp < 15:
        bad.append("%s %.1f/%.0f%%" % (k, dr, kp))
res("phone", not bad, "failing: %s; lowest kept: %s" % (bad or "none", sorted((rows[k]["phone_energy_retained_pct"], k) for k in B3)[:3]))

mono = {k: rows[k].get("mono_fold_loss_db") for k in B3 if (rows[k].get("mono_fold_loss_db") or 0) < -3}
res("mono", not mono, "failing %s; worst %s" % (mono or "none", min(((rows[k].get("mono_fold_loss_db") or 0), k) for k in B3)))

off = []
for k in B3:
    for h in (rows[k].get("sync_match") or {}).get("hits", []):
        if abs(h["delta_ms"]) > 25:
            off.append("%s %.0f ms" % (k, h["delta_ms"]))
res("sync", not off, "hits off >25 ms: %s" % (off or "none"))

near = {}
for k in B3:
    if "/sound_" in k:
        continue
    c = [(v, a if b == k else b) for (a, b), v in sd.items() if k in (a, b) and (a if b == k else b).split("/sound_")[0] != k]
    if c:
        near[k] = min(c)
low = {k: (round(v, 2), o) for k, (v, o) in near.items() if v < 3.0}
res("identity", not low, "below 3.0: %s; closest: %s" % (low or "none", sorted((round(v, 2), k, o) for k, (v, o) in near.items())[:4]))

seam = {k: rows[k].get("loop_seam") for k in B3 if rows[k]["type"] == "loop"}
badseam = {k: v for k, v in seam.items() if v and (v.get("sample_jump_vs_p99_diff", 0) > 1.0 or v.get("seam_spectral_flux_vs_median", 0) > 2.5)}
res("loop seams", not badseam, "; ".join("%s jump %.2f flux %.2f" % (k.split("/")[-1], v["sample_jump_vs_p99_diff"], v["seam_spectral_flux_vs_median"]) for k, v in seam.items() if v))

tp = []
for f in glob.glob(os.path.join(ROOT, "*", "**", "*.ogg"), recursive=True):
    kk = os.path.relpath(f, ROOT)
    if kk.split("/")[0] not in ("particles", "stage", "gacha", "status"):
        continue
    x, sr = sf.read(f, always_2d=True)
    t = 20 * np.log10(np.abs(resample_poly(x, 8, 1, axis=0)).max() + 1e-12)
    tp.append((round(float(t), 2), kk))
res("headroom (OGG 8x)", max(tp)[0] <= -1.0, "highest decoded OGG true peak: %s" % sorted(tp)[-3:])
novar = [k for k in ("particles/shard-pickup", "status/burn/tick") if len(glob.glob(os.path.join(ROOT, k, "sound*.ogg"))) < 3]
res("variants", not novar, "shard-pickup %d, burn/tick %d, card-flip %d, dissolve %d" % tuple(
    len(glob.glob(os.path.join(ROOT, k, "sound*.ogg"))) for k in ("particles/shard-pickup", "status/burn/tick", "gacha/card-flip-shine", "stage/enemy-dissolve-ash")))
print("\n".join(out))

# HF-abs ladder (Sound Check batch-03 recheck): loudest 400 ms (K-weighted, 50 ms hop) of the mono sum
# ((L+R)/sqrt2), zero-phase high-passed at 2 kHz (4th-order Butterworth). Each rung >= the rung below within 1 dB.
# Uses review/tools/sc_analyze.py's own load() and momentary_max() when importable (run with
# /workspace/soundcheck-venv/bin/python); otherwise an exact copy of momentary_max (sfx-venv lacks librosa).
# Verified against Sound Check's published HF-abs values in review/batch-03.md (recheck 2).
from scipy import signal
sys.path.insert(0, os.path.join(ROOT, "review", "tools"))
try:
    import sc_analyze as _sc
except Exception:
    _sc = None
import pyloudnorm as pyln


def _sc_load(path):
    if _sc is not None:
        return _sc.load(path)
    x, sr = sf.read(path, always_2d=True)
    return x.astype(np.float64), sr


def _sc_momentary_max(x, sr, win=0.4, hop=0.05):
    if _sc is not None:
        return _sc.momentary_max(x, sr, win, hop)
    meter = pyln.Meter(sr)
    y = np.array(x, dtype=np.float64, copy=True)
    if y.ndim == 1:
        y = y[:, None]
    for f in meter._filters.values():
        y = f.passband_gain * signal.lfilter(f.b, f.a, y, axis=0)
    w, h = int(win * sr), int(hop * sr)
    if len(y) < w:
        y = np.pad(y, ((0, w - len(y)), (0, 0)))
    best = -np.inf
    for s0 in range(0, len(y) - w + 1, h):
        seg = y[s0:s0 + w]
        z = np.sum(np.mean(seg ** 2, axis=0))
        best = max(best, -0.691 + 10 * np.log10(z + 1e-20))
    return round(float(best), 2)


def hf_abs(k):
    x, sr = _sc_load(os.path.join(ROOT, k, "sound.wav"))
    m = x.sum(axis=1) / np.sqrt(x.shape[1])
    hp = signal.sosfiltfilt(signal.butter(4, 2000, "highpass", fs=sr, output="sos"), m)
    return _sc_momentary_max(hp, sr)


def air_share(k):
    x, sr = sf.read(os.path.join(ROOT, k, "sound.wav"), always_2d=True)
    m = x.mean(axis=1)
    X = np.abs(np.fft.rfft(m)) ** 2
    f = np.fft.rfftfreq(len(m), 1 / sr)
    return 100 * X[(f >= 5000) & (f < 20000)].sum() / X.sum()


for name, ladder in (("gacha", ["gacha/reveal-sr", "gacha/reveal-ssr", "gacha/reveal-ur", "gacha/reveal-lr"]),
                     ("ui", ["ui/reveal-spark", "ui/reveal-blaze", "ui/reveal-nova", "ui/reveal-eclipse"])):
    hf = [hf_abs(k) for k in ladder]
    drops = [round(b - a, 2) for a, b in zip(hf, hf[1:])]
    res("HF-abs ladder " + name, all(d >= -1.0 for d in drops),
        "HF-abs (sc_analyze method%s) %s (steps %s); air 5-20 kHz %s" % ("" if _sc is not None else ", fallback copy", [round(v, 2) for v in hf], drops, [round(air_share(k), 1) for k in ladder]))

print("\n".join(o for o in out if o.startswith(("PASS HF", "FAIL HF"))))
