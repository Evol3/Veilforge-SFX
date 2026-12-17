"""Check the 12 acceptance targets from review/batch-01.md section (c) against Sound Check's metrics.
Usage: python tools/check_targets.py <metrics dir written by review/tools/sc_analyze.py> [--sfx ROOT]
Read-only: never writes into review/.
"""
import glob, json, os, sys
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = sys.argv[1]
rows = {r["key"]: r for r in json.load(open(os.path.join(d, "metrics.json")))["rows"]}
sim = json.load(open(os.path.join(d, "similarity.json")))
simd = {}
for s in sim:
    simd[(s["a"], s["b"])] = simd[(s["b"], s["a"])] = s["mfcc_dist"]
M = lambda k: rows[k]["lufs_M_max"]
out, fails = [], []


def res(n, ok, msg):
    out.append(("PASS" if ok else "FAIL", n, msg))
    if not ok:
        fails.append(n)


# 1 ladder
basics = ["slashes/sword-slash-arc", "impacts/hit-spark", "projectiles/arrow-hit", "projectiles/arrow-whoosh"]
heavy = ["impacts/heavy-impact-burst", "impacts/critical-hit-flash"]
rel = M("ults/crescent-ultimate/release")
bmax, hmin, hmax = max(M(k) for k in basics), min(M(k) for k in heavy), max(M(k) for k in heavy)
ehits = [k for k in rows if k.startswith("magic/") and (k.endswith("-hit") or k in (
    "magic/fire-burst", "magic/ice-shard-burst", "magic/lightning-strike", "magic/holy-pillar", "magic/void-rift", "magic/nature-thorn-bloom"))]
emax = max(M(k) for k in ehits)
combat = [k for k in rows if k.split("/")[0] in ("slashes", "impacts", "projectiles", "magic") and rows[k]["type"] == "one-shot"]
cmed = float(np.median([M(k) for k in combat]))
loops = [k for k in rows if rows[k]["type"] == "loop" and rows[k].get("role") != "ambience"
         and not k.startswith(("stage/", "status/"))]  # stage ambience beds are meant to sit further under combat (checked in check_batch3.py)
lgap = [cmed - M(k) for k in loops]
res("1 ladder", bmax <= hmin - 4 and hmax <= rel - 2 and emax <= rel and all(6 <= g <= 10 for g in lgap),
    "basics max %.2f, heavy/crit %.2f..%.2f (gap %.2f), release %.2f (gap %.2f), loudest element hit %.2f, loops %.1f-%.1f LU under combat median %.2f"
    % (bmax, hmin, hmax, hmin - bmax, rel, rel - hmax, emax, min(lgap), max(lgap), cmed))
# 2 phone
low_list = ["magic/void-hit", "magic/void-rift", "abilities/debuff-curse", "projectiles/arrow-hit", "impacts/hit-spark",
            "impacts/heavy-impact-burst", "impacts/critical-hit-flash", "magic/fire-hit", "magic/fire-burst", "magic/nature-hit",
            "magic/nature-thorn-bloom", "magic/light-hit", "beams/beam-sustain"]
ph = lambda k: (rows[k]["phone_loudness_drop_lu"], rows[k]["phone_energy_retained_pct"])
bad = []
for k in combat + [k for k in rows if k.startswith("signature/") or k.startswith("abilities/")]:
    dr, kp = ph(k)
    if dr < -6 or kp < 15:
        bad.append("%s %.1f/%.0f%%" % (k, dr, kp))
cb, af = ph("ults/crescent-ultimate/chant-bed"), ph("ults/crescent-ultimate/aftermath")
under5 = [k for k in rows if rows[k]["phone_energy_retained_pct"] < 5]
ok2 = not bad and cb[0] >= -6 and (af[0] >= -6 or (af[0] >= -8 and af[1] >= 15)) and not under5
res("2 phone", ok2, "combat/ability/signature failing: %s; chant-bed %.1f LU/%.0f%%; aftermath %.1f/%.0f%%; <5%% kept: %s; low-heavy list: %s"
    % (bad or "none", cb[0], cb[1], af[0], af[1], under5 or "none", ", ".join("%s %.1f/%.0f%%" % ((k.split("/")[-1],) + ph(k)) for k in low_list if k in rows)))
# 3 chant-bed
b = rows["ults/crescent-ultimate/chant-bed"]["bands_pct"]
res("3 chant-bed", b["centroid_hz"] >= 250 and b["sub"] <= 40, "centroid %s Hz, sub %s%%" % (b["centroid_hz"], b["sub"]))
# 4 double-x dip
x, sr = sf.read(os.path.join(ROOT, "slashes/double-x-slash/sound.wav"), always_2d=True)
m = np.abs(x.mean(axis=1))
hop, win = int(0.002 * sr), int(0.008 * sr)
env = np.array([np.sqrt(np.mean(m[i:i + win] ** 2)) for i in range(0, len(m) - win, hop)])
edb = 20 * np.log10(env + 1e-9)
tt = np.arange(len(edb)) * 0.002
def pk_near(t0):
    w = (tt > t0 - 0.025) & (tt < t0 + 0.025)
    i = np.argmax(np.where(w, edb, -999))
    return tt[i], edb[i]
(t1, p1), (t2, p2) = pk_near(0.05), pk_near(0.10)
dip = min(p1, p2) - edb[(tt > t1) & (tt < t2)].min()
res("4 double-x", dip >= 6 and abs(t1 - 0.05) <= 0.025 and abs(t2 - 0.10) <= 0.025, "peaks %.3f s / %.3f s, dip %.1f dB" % (t1, t2, dip))
# 5 gacha
g = ["ui/reveal-spark", "ui/reveal-blaze", "ui/reveal-nova", "ui/reveal-eclipse"]
du = [rows[k]["dur_s"] for k in g]; mm = [M(k) for k in g]
lo = [rows[k]["bands_pct"]["sub"] + rows[k]["bands_pct"]["low"] for k in g]
ce = [rows[k]["bands_pct"]["centroid_hz"] for k in g]; hi = [rows[k]["share_1k5_9k"] for k in g]
ok5 = all(np.diff(du) > 0) and all(np.diff(mm) >= 1.0) and all(np.diff(lo) >= 0)
res("5 gacha", ok5, "dur %s, max M %s (steps %s), low share %s, centroid %s Hz, 1.5-9k share %s"
    % (du, mm, [round(v, 2) for v in np.diff(mm)], [round(v, 1) for v in lo], ce, hi))
# 6 variation
def nvar(k):
    return len(glob.glob(os.path.join(ROOT, k, "sound*.ogg")))
need = {k: 3 for k in ["slashes/sword-slash-arc", "impacts/hit-spark", "projectiles/arrow-hit", "projectiles/arrow-release"]}
need.update({k: 2 for k in rows if k.startswith("magic/") and (k.endswith("-hit") or k.endswith("-cast"))})
short = {k: nvar(k) for k, n in need.items() if nvar(k) < n}
res("6 variation", not short, "below target: %s" % (short or "none") + "; " + ", ".join("%s=%d" % (k.split("/")[-1], nvar(k)) for k in list(need)[:4]))
# 7 identity
pairs = [("impacts/critical-hit-flash", "impacts/heavy-impact-burst"), ("auras/battle-aura-gold", "auras/aura-flame"),
         ("abilities/charge-up", "beams/beam-charge"), ("magic/fire-burst", "magic/fire-hit"), ("magic/ice-shard-burst", "magic/ice-hit"),
         ("magic/lightning-strike", "magic/lightning-hit"), ("magic/holy-pillar", "magic/light-hit"), ("magic/void-rift", "magic/void-hit"),
         ("magic/nature-thorn-bloom", "magic/nature-hit")]
pv = [(a.split("/")[-1], b.split("/")[-1], simd.get((a, b))) for a, b in pairs]
ok7 = all(v is not None and v >= 3.0 for _, _, v in pv)
dup = [s for s in sim if s["mfcc_dist"] == 0.0]
res("7 identity", ok7 and not dup, "; ".join("%s vs %s %.2f" % p for p in pv) + "; byte-identical pairs: %s" % (len(dup)))
# 8 mono
mono_bad = {k: r.get("mono_fold_loss_db") for k, r in rows.items() if (r.get("mono_fold_loss_db") or 0) < -3}
worst = min(((r.get("mono_fold_loss_db") or 0), k) for k, r in rows.items())
res("8 mono", not mono_bad, "failing %s; worst %s %.2f dB" % (mono_bad or "none", worst[1], worst[0]))
# 9 sync
off = []
for k, r in rows.items():
    for h in (r.get("sync_match") or {}).get("hits", []):
        if abs(h["delta_ms"]) > 25:
            off.append("%s %.0f ms" % (k, h["delta_ms"]))
cur = rows["abilities/debuff-curse"]["env_peak_s"]
vh = json.load(open(os.path.join(ROOT, "magic/void-hit/meta.json"))).get("transient_s")
res("9 sync", not off and abs(cur - 0.3) <= 0.05 and vh is not None, "hits off >25 ms: %s; curse env peak %.3f s; void-hit transient_s %s" % (off or "none", cur, vh))
# 10 metal
ring = sorted(((r.get("ring_tonal_persistence") or 0), k) for k, r in rows.items())[-6:]
res("10 metal (info)", True, "highest ring proxy: " + ", ".join("%s %.2f" % (k, v) for v, k in reversed(ring)))
# 11 headroom
tpb = [k for k, r in rows.items() if r["true_peak_dbtp"] > -1 or (r.get("ogg_true_peak_dbtp") or -99) > -1]
bb = [k for k in basics + ["projectiles/arrow-release"] if rows[k]["true_peak_dbtp"] > -2 or (rows[k].get("ogg_true_peak_dbtp") or -99) > -2]
res("11 headroom", not tpb and not bb, "over -1 dBTP: %s; basics over -2: %s; max wav %.2f, max ogg %.2f" % (
    tpb or "none", bb or "none", max(r["true_peak_dbtp"] for r in rows.values()), max((r.get("ogg_true_peak_dbtp") or -99) for r in rows.values())))
# 12 coverage
sig = sorted(os.path.relpath(os.path.dirname(p), "/workspace/Veilforge-Attacks") for p in glob.glob("/workspace/Veilforge-Attacks/signature/*/*/meta.json"))
missing = [s for s in sig if not os.path.exists(os.path.join(ROOT, s, "sound.wav"))]
tide = all(os.path.exists(os.path.join(ROOT, k, "sound.wav")) for k in ("magic/tide-cast", "magic/tide-hit", "auras/aura-tide"))
noprov = [k for k, r in rows.items() if not r.get("license")]
res("12 coverage", tide and not missing and not noprov, "tide palette %s; signature sounds %d/%d; missing provenance %s" % (tide, len(sig) - len(missing), len(sig), noprov or "none"))
for st, n, msg in out:
    print("%-4s %-16s %s" % (st, n, msg))
print("FAILS:", fails)
