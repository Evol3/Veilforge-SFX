#!/usr/bin/env python3
"""Sound Check independent analysis for Veilforge SFX (read-only on sound files).

Usage: python sc_analyze.py --sfx /workspace/Veilforge-SFX --attacks /workspace/Veilforge-Attacks --out review/sc-batch-01
Writes metrics.json, metrics.csv, similarity.json, spectrograms/*.png and overview sheets.
Green dashed lines on spectrograms = sprite sync frames (hit/peak/pulse); cyan dotted = detected onsets.
"""
import argparse, csv, glob, json, os, subprocess
import numpy as np
import soundfile as sf
from scipy import signal
import pyloudnorm as pyln
import librosa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BANDS = [("sub", 20, 60), ("low", 60, 250), ("lowmid_mud", 250, 500), ("mid", 500, 2000),
         ("presence", 2000, 5000), ("air", 5000, 20000)]


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-12))


def load(path):
    x, sr = sf.read(path, always_2d=True)
    return x.astype(np.float64), sr


def lufs(x, sr):
    meter = pyln.Meter(sr)
    if len(x) < int(0.4 * sr):
        return None
    try:
        v = meter.integrated_loudness(x)
        return None if not np.isfinite(v) else round(float(v), 2)
    except Exception:
        return None


def momentary_max(x, sr, win=0.4, hop=0.05):
    """Max K-weighted loudness over 400 ms windows (momentary), handles short files."""
    meter = pyln.Meter(sr)
    y = np.array(x, dtype=np.float64, copy=True)
    if y.ndim == 1:
        y = y[:, None]
    # K-weighting must run along time, per channel (scipy lfilter defaults to the last axis,
    # which for (samples, channels) data is the channel axis). Fixed in batch-02.
    for f in meter._filters.values():
        y = f.passband_gain * signal.lfilter(f.b, f.a, y, axis=0)
    w, h = int(win * sr), int(hop * sr)
    if len(y) < w:
        y = np.pad(y, ((0, w - len(y)), (0, 0)))
    best = -np.inf
    for s in range(0, len(y) - w + 1, h):
        seg = y[s:s + w]
        z = np.sum(np.mean(seg ** 2, axis=0))
        best = max(best, -0.691 + 10 * np.log10(z + 1e-20))
    return round(float(best), 2)


def true_peak(x, sr):
    up = signal.resample_poly(x, 4, 1, axis=0)
    return round(float(db(np.abs(up).max())), 2)


def psd(m, sr):
    n = min(4096, len(m))
    f, P = signal.welch(m, sr, nperseg=n, noverlap=n // 2)
    return f, P


def band_shares(m, sr):
    f, P = psd(m, sr)
    tot = P[f >= 20].sum() + 1e-20
    out = {}
    for name, lo, hi in BANDS:
        out[name] = round(float(100 * P[(f >= lo) & (f < hi)].sum() / tot), 1)
    out["centroid_hz"] = int((f * P).sum() / (P.sum() + 1e-20))
    cum = np.cumsum(P) / (P.sum() + 1e-20)
    out["rolloff85_hz"] = int(f[np.searchsorted(cum, 0.85)])
    return out


def phone_sim(x, sr):
    """Small phone speaker: 4th-order HPF 300 Hz + 4th-order LPF 8 kHz."""
    sos = np.vstack([signal.butter(4, 300, "highpass", fs=sr, output="sos"),
                     signal.butter(4, 8000, "lowpass", fs=sr, output="sos")])
    return signal.sosfiltfilt(sos, x, axis=0)


def envelope(m, sr, hop_ms=2.0, win_ms=8.0):
    hop, win = int(sr * hop_ms / 1000), int(sr * win_ms / 1000)
    n = max(1, (len(m) - win) // hop + 1)
    e = np.array([np.sqrt(np.mean(m[i * hop:i * hop + win] ** 2)) for i in range(n)])
    t = (np.arange(n) * hop + win / 2) / sr
    return t, e


def onsets(m, sr):
    o = librosa.onset.onset_detect(y=m.astype(np.float32), sr=sr, units="time", hop_length=128,
                                   backtrack=False, pre_max=3, post_max=3, pre_avg=6, post_avg=6, delta=0.07)
    return [round(float(v), 3) for v in o]


def envelope_peaks(m, sr, prom_db=4.0, min_dist_ms=25):
    t, e = envelope(m, sr)
    edb = db(e / (e.max() + 1e-12))
    pk, props = signal.find_peaks(edb, prominence=prom_db, distance=max(1, int(min_dist_ms / 2)))
    return [(round(float(t[i]), 3), round(float(edb[i]), 1), round(float(p), 1)) for i, p in zip(pk, props["prominences"])]


def attack(m, sr):
    t, e = envelope(m, sr)
    if e.max() <= 0:
        return None, None, None, None
    en = e / e.max()
    ipk = int(np.argmax(en))
    above = np.where(en >= 0.1)[0]
    start = int(above[0]) if len(above) else 0
    act = np.where(en >= 0.01)[0]
    return (round(float(t[start]), 3), round(float(t[ipk] - t[start]), 3), round(float(t[ipk]), 3),
            round(float(t[act[-1]] - t[act[0]]), 3) if len(act) else None)


def tonal_ring(m, sr):
    """Metallic-ring proxy: share of 1.5-9 kHz energy in narrow spectral peaks that persist >=120 ms.
    Tonal pads/musical notes also raise it, so read together with the 1.5-9 kHz share and the spectrogram."""
    nfft, hop = 2048, 256
    f, t, Z = signal.stft(m, sr, nperseg=nfft, noverlap=nfft - hop)
    S = np.abs(Z)
    band = (f >= 1500) & (f <= 9000)
    Sb = S[band]
    if Sb.size == 0 or Sb.max() <= 0:
        return 0.0, 0.0
    thr = S.max() * 10 ** (-45 / 20)
    active = S.sum(axis=0) > S.sum(axis=0).max() * 0.02
    persist = max(1, int(0.12 * sr / hop))
    tot_e = 0.0
    mask = np.zeros_like(Sb, dtype=bool)
    for j in range(Sb.shape[1]):
        if not active[j]:
            continue
        col = Sb[:, j]
        tot_e += (col ** 2).sum()
        for i in range(2, len(col) - 2):
            if col[i] >= col[i - 1] and col[i] >= col[i + 1] and col[i] > thr:
                lo, hi = max(0, i - 12), min(len(col), i + 13)
                nb = np.median(col[lo:hi])
                if col[i] > 4.0 * nb:
                    mask[max(0, i - 1):i + 2, j] = True
    keep = np.zeros_like(mask)
    for i in range(mask.shape[0]):
        row = mask[max(0, i - 1):i + 2].any(axis=0)
        run = 0
        for j in range(len(row) + 1):
            if j < len(row) and row[j]:
                run += 1
            else:
                if run >= persist:
                    keep[i, j - run:j] = True
                run = 0
    tonal_e = (Sb[keep] ** 2).sum()
    f2, P = psd(m, sr)
    share = float(P[(f2 >= 1500) & (f2 <= 9000)].sum() / (P[f2 >= 20].sum() + 1e-20))
    return round(float(tonal_e / (tot_e + 1e-20)), 3), round(share, 3)


def loop_seam(x, sr):
    m = x.mean(axis=1)
    d = np.abs(np.diff(m))
    jump = abs(m[0] - m[-1])
    ratio = jump / (np.percentile(d, 99) + 1e-12)
    w = int(0.05 * sr)
    head = np.sqrt(np.mean(m[:w] ** 2)); tail = np.sqrt(np.mean(m[-w:] ** 2))
    half = min(sr // 2, len(m) // 2)
    f, t, Z = signal.stft(np.concatenate([m[-half:], m[:half]]), sr, nperseg=1024, noverlap=512)
    S = np.log(np.abs(Z) + 1e-9)
    flux = np.sqrt(((np.diff(S, axis=1)) ** 2).mean(axis=0))
    seam_idx = int(np.argmin(np.abs(t[1:] - half / sr)))
    flux_ratio = flux[seam_idx] / (np.median(flux) + 1e-12)
    return dict(sample_jump_vs_p99_diff=round(float(ratio), 2),
                head_tail_rms_diff_db=round(float(db(head) - db(tail)), 2),
                seam_spectral_flux_vs_median=round(float(flux_ratio), 2))


def feature_vec(m, sr):
    y = m.astype(np.float32)
    mf = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20, hop_length=512)
    v = np.concatenate([mf[1:].mean(axis=1), mf[1:].std(axis=1)])
    mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=40, hop_length=512)
    meldb = librosa.power_to_db(mel)
    shape = meldb.mean(axis=1); shape -= shape.mean()
    ch = librosa.feature.chroma_stft(y=y, sr=sr, hop_length=512).mean(axis=1)
    return v, shape, ch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sfx", default="/workspace/Veilforge-SFX")
    ap.add_argument("--attacks", default="/workspace/Veilforge-Attacks")
    ap.add_argument("--out", default="review/sc-batch-01")
    ap.add_argument("--specdir", default="review/spectrograms")
    a = ap.parse_args()
    root = a.sfx
    outdir = os.path.join(root, a.out); os.makedirs(outdir, exist_ok=True)
    specdir = os.path.join(root, a.specdir); os.makedirs(specdir, exist_ok=True)
    files = sorted(f for f in glob.glob(os.path.join(root, "*", "**", "*.wav"), recursive=True)
                   if "/review/" not in f and "/tools/" not in f and "/study/" not in f)

    def key_of(fp):
        d = os.path.relpath(os.path.dirname(fp), root)
        b = os.path.splitext(os.path.basename(fp))[0]
        return d if b == "sound" else d + "/" + b

    def meta_for(fp):
        """Folder meta.json; variants (sound_NN.wav) inherit the folder meta."""
        mp = os.path.join(os.path.dirname(fp), "meta.json")
        return json.load(open(mp)) if os.path.exists(mp) else {}
    rows, feats, waves = [], {}, []
    for fp in files:
        key = key_of(fp)
        x, sr = load(fp)
        m = x.mean(axis=1)
        meta = meta_for(fp)
        info = sf.info(fp)
        dur = len(x) / sr
        rms = float(np.sqrt(np.mean(m ** 2)))
        peak = float(np.abs(x).max())
        r = dict(key=key, sr=sr, channels=x.shape[1], subtype=info.subtype, dur_s=round(dur, 3),
                 type=meta.get("type"), category=meta.get("category"),
                 meta_lufs=meta.get("loudness_lufs"), meta_tp=meta.get("true_peak_dbtp"),
                 lufs_I=lufs(x, sr), lufs_M_max=momentary_max(x, sr),
                 true_peak_dbtp=true_peak(x, sr), rms_dbfs=round(float(db(rms)), 2),
                 crest_db=round(float(db(peak) - db(rms)), 2),
                 dc=round(float(np.mean(m)), 5),
                 clipped_samples=int((np.abs(x) >= 0.999).sum()))
        st, atk, tpk, act = attack(m, sr)
        r.update(audible_start_s=st, attack_to_peak_s=atk, env_peak_s=tpk, active_dur_s=act)
        r["bands_pct"] = band_shares(m, sr)
        if x.shape[1] == 2:
            c = np.corrcoef(x[:, 0], x[:, 1])[0, 1] if x.std() > 0 else 1.0
            mm = x.mean(axis=1)
            r["stereo_corr"] = round(float(c), 3)
            r["mono_fold_loss_db"] = round(float(db(np.sqrt(np.mean(mm ** 2))) - db(np.sqrt(np.mean((x ** 2).mean(axis=1))))), 2)
        p = phone_sim(x, sr)
        pm = p.mean(axis=1)
        r["phone_energy_retained_pct"] = round(float(100 * np.sum(pm ** 2) / (np.sum(m ** 2) + 1e-20)), 1)
        li, lp = lufs(x, sr), lufs(p, sr)
        if li is None or lp is None:
            li, lp = momentary_max(x, sr), momentary_max(p, sr)
            r["phone_loudness_basis"] = "momentary"
        else:
            r["phone_loudness_basis"] = "integrated"
        r["phone_loudness_drop_lu"] = round(float(lp - li), 2)
        r["onsets_s"] = onsets(m, sr)
        r["env_peaks"] = envelope_peaks(m, sr)
        tr, sh = tonal_ring(m, sr)
        r["ring_tonal_persistence"] = tr
        r["share_1k5_9k"] = sh
        if meta.get("type") == "loop":
            r["loop_seam"] = loop_seam(x, sr)
        ogg = fp[:-4] + ".ogg"
        if os.path.exists(ogg):
            xo, sro = load(ogg)
            r["ogg_dur_s"] = round(len(xo) / sro, 3)
            r["ogg_true_peak_dbtp"] = true_peak(xo, sro)
            r["ogg_lufs_I"] = lufs(xo, sro)
        dd = np.abs(np.diff(m))
        r["max_jump_over_rms"] = round(float(dd.max() / (rms + 1e-12)), 2)
        r["start_peak"] = round(float(np.abs(m[:8]).max()), 4)
        r["end_rms_db"] = round(float(db(np.sqrt(np.mean(m[-int(0.01 * sr):] ** 2)))), 1)
        spr = meta.get("sprite")
        if spr and spr.get("path"):
            sp = os.path.join(a.attacks, spr["path"], "meta.json")
            if os.path.exists(sp):
                sm = json.load(open(sp))
                fps = sm["fps"]; sync = sm.get("sync", {})
                targets = {}
                for k in ("anticipation", "peak", "hits", "pulse"):
                    if k in sync:
                        v = sync[k]
                        targets[k] = v if isinstance(v, list) else [v]
                sy = {k: [round(fr / fps, 4) for fr in v] for k, v in targets.items()}
                r["sprite"] = dict(path=spr["path"], fps=fps, frames=sm["frames"], sync_frames=sync,
                                   sync_s=sy, sprite_dur_s=round(sm["frames"] / fps, 3),
                                   sfx_hint=sm.get("sfx_hint"), element=sm.get("element"), loop=sm.get("loop"))
                cands = sorted(set(r["onsets_s"]) | set(pp[0] for pp in r["env_peaks"]))
                match = {}
                for k, ts in sy.items():
                    match[k] = [dict(target_s=tt, nearest_event_s=(min(cands, key=lambda c: abs(c - tt)) if cands else None),
                                     delta_ms=(round(1000 * (min(cands, key=lambda c: abs(c - tt)) - tt), 1) if cands else None))
                                for tt in ts]
                r["sync_match"] = match
        r["license"] = meta.get("license"); r["source"] = meta.get("source")
        r["role"] = meta.get("role"); r["element"] = meta.get("element"); r["file"] = os.path.relpath(fp, root)
        r["is_variant"] = os.path.basename(fp) != "sound.wav"
        rows.append(r)
        feats[key] = feature_vec(m, sr)
        waves.append((key, m, pm, sr, r))

    keys = [w[0] for w in waves]
    n = len(keys)
    sim = []
    for i in range(n):
        for j in range(i + 1, n):
            vi, si, ci = feats[keys[i]]; vj, sj, cj = feats[keys[j]]
            dm = float(np.linalg.norm(vi - vj) / np.sqrt(len(vi)))
            ds = float(np.linalg.norm(si - sj) / np.sqrt(len(si)))
            dc = float(1 - np.dot(ci, cj) / (np.linalg.norm(ci) * np.linalg.norm(cj) + 1e-12))
            sim.append(dict(a=keys[i], b=keys[j], mfcc_dist=round(dm, 3), mel_shape_dist_db=round(ds, 2), chroma_dist=round(dc, 3)))
    sim.sort(key=lambda d: d["mfcc_dist"])
    commit = subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    json.dump(dict(reviewed_commit=commit, count=len(rows), rows=rows), open(os.path.join(outdir, "metrics.json"), "w"), indent=1)
    json.dump(sim, open(os.path.join(outdir, "similarity.json"), "w"), indent=1)

    with open(os.path.join(outdir, "metrics.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        hdr = ["key", "type", "dur_s", "lufs_I", "lufs_M_max", "true_peak_dbtp", "crest_db", "attack_to_peak_s", "env_peak_s",
               "centroid_hz", "sub", "low", "lowmid_mud", "mid", "presence", "air", "phone_energy_retained_pct",
               "phone_loudness_drop_lu", "ring_tonal_persistence", "share_1k5_9k", "onsets_s"]
        w.writerow(hdr)
        for r in rows:
            b = r["bands_pct"]
            w.writerow([r["key"], r["type"], r["dur_s"], r["lufs_I"], r["lufs_M_max"], r["true_peak_dbtp"], r["crest_db"],
                        r["attack_to_peak_s"], r["env_peak_s"], b["centroid_hz"], b["sub"], b["low"], b["lowmid_mud"], b["mid"],
                        b["presence"], b["air"], r["phone_energy_retained_pct"], r["phone_loudness_drop_lu"],
                        r["ring_tonal_persistence"], r["share_1k5_9k"], " ".join(map(str, r["onsets_s"]))])

    for key, m, pm, sr, r in waves:
        fig, ax = plt.subplots(3, 1, figsize=(10, 7), sharex=True, gridspec_kw={"height_ratios": [1, 2.2, 2.2]})
        t = np.arange(len(m)) / sr
        ax[0].plot(t, m, lw=0.4, color="#333"); ax[0].set_ylim(-1, 1); ax[0].set_ylabel("amp")
        te, e = envelope(m, sr); _, ep = envelope(pm, sr)
        ax[0].plot(te, e / (e.max() + 1e-12), color="tab:blue", lw=0.8, label="env")
        ax[0].plot(te, ep / (e.max() + 1e-12), color="tab:red", lw=0.8, label="phone env (rel)")
        ax[0].legend(fontsize=6, loc="upper right")
        for k, mm_, ttl in ((1, m, "full"), (2, pm, "phone sim (HPF 300 Hz, LPF 8 kHz)")):
            f, tt, Z = signal.spectrogram(mm_, sr, nperseg=1024, noverlap=896)
            ax[k].pcolormesh(tt, f, 10 * np.log10(Z + 1e-14), cmap="magma", vmin=-120, vmax=-40, shading="auto")
            ax[k].set_yscale("symlog", linthresh=100); ax[k].set_ylim(30, 20000); ax[k].set_ylabel("Hz " + ttl, fontsize=7)
        marks = []
        if "sprite" in r:
            for k2, ts in r["sprite"]["sync_s"].items():
                for tt2 in ts:
                    marks.append((tt2, k2))
        for aa in ax:
            for o in r["onsets_s"]:
                aa.axvline(o, color="cyan", lw=0.5, ls=":")
            for tt2, k2 in marks:
                aa.axvline(tt2, color="lime", lw=0.9, ls="--")
                aa.text(tt2, 15000 if aa is not ax[0] else 0.8, k2, color="lime", fontsize=6)
        ax[0].set_title("%s  dur %ss  LUFS %s  TP %s  phone keep %s%%" % (key, r["dur_s"], r["lufs_I"], r["true_peak_dbtp"], r["phone_energy_retained_pct"]),
                        fontsize=9, loc="left")
        ax[2].set_xlabel("s")
        plt.tight_layout()
        plt.savefig(os.path.join(specdir, key.replace("/", "__") + ".png"), dpi=80)
        plt.close()

    per = 9
    for pg in range(0, len(waves), per):
        chunk = waves[pg:pg + per]
        fig, axes = plt.subplots(len(chunk), 2, figsize=(14, 1.9 * len(chunk)))
        for (key, m, pm, sr, r), axs in zip(chunk, np.atleast_2d(axes)):
            for aa, mm_, lab in zip(axs, (m, pm), ("full", "phone")):
                aa.specgram(mm_, NFFT=1024, Fs=sr, noverlap=896, cmap="magma", vmin=-120, vmax=-40)
                aa.set_yscale("symlog", linthresh=100); aa.set_ylim(30, 20000)
                aa.set_title("%s [%s] phone keep %s%%" % (key, lab, r["phone_energy_retained_pct"]), fontsize=8, loc="left")
        plt.tight_layout()
        plt.savefig(os.path.join(outdir, "overview_%d.png" % (pg // per + 1)), dpi=70)
        plt.close()
    print("analysed %d sounds -> %s (commit %s)" % (len(rows), outdir, commit))


if __name__ == "__main__":
    main()
