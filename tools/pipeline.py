"""Shared mastering, variants, phone translation, loop intro/outro and meta.json writing (schema v2).

Every builder (build_core, build_sprites, build_signature) renders raw audio and hands it here.
"""
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

import sfxsynth
from sfxsynth import SR, filt, band, n_samples
import audiometrics as am
import registry as reg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PITCH_STEPS = [1.0, 0.97, 1.03, 0.985, 1.015]  # variant pitch offsets baked into variant files
SPRITE_PITCH_STEPS = [1.0, 0.985, 1.015, 0.99, 1.01]
VERSION = 2
OGG_TP_CEILING = -1.3  # decoded OGG true peak ceiling, leaves margin under the -1.0 dBTP limit


def stereo(x):
    x = np.asarray(x, dtype=float)
    return np.stack([x, x], axis=1) if x.ndim == 1 else x


def _filt_any(x, kind, f, loop, order=4):
    if loop:
        n = len(x)
        return np.stack([filt(np.tile(x[:, c], 3), kind, f, order)[n:2 * n] for c in range(x.shape[1])], axis=1)
    return np.stack([filt(x[:, c], kind, f, order) for c in range(x.shape[1])], axis=1)


def trim(x, thresh_db=-60, keep_pre=0.002):
    mono = np.abs(x).max(axis=1)
    pk = mono.max()
    idx = np.where(mono > pk * 10 ** (thresh_db / 20))[0]
    if len(idx) == 0:
        return x
    s = max(idx[0] - n_samples(keep_pre), 0)
    e = min(idx[-1] + n_samples(0.01), len(x))
    return x[s:e]


def fades(x, fin=0.004, fout=0.04):
    x = x.copy()
    a, b = min(n_samples(fin), len(x)), min(n_samples(fout), len(x))
    x[:a] *= np.linspace(0, 1, a)[:, None]
    x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x


def phone_ok(x, target, keep):
    return am.phone_loss_db(x) >= target and am.phone_retained_pct(x) >= keep


def phone_fix(x, loop=False, target=-4.5, keep=20.0):
    """Implied bass: saturate the lows and add the resulting 280 Hz-2.5 kHz harmonics, so a sound whose
    weight lives below ~250 Hz still reads on a phone speaker (study/03 s2). No metallic material is added."""
    before = am.phone_loss_db(x)
    if phone_ok(x, target, keep):
        return x, 0.0, before
    from scipy.ndimage import uniform_filter1d, maximum_filter1d
    lo = _filt_any(x, "low", 250, loop)
    mode = "wrap" if loop else "nearest"
    env = uniform_filter1d(maximum_filter1d(np.abs(lo), n_samples(0.012), axis=0, mode=mode), n_samples(0.012), axis=0, mode=mode)
    env = env + 1e-4 * (np.abs(lo).max() + 1e-9)
    z = 8.0 * lo / env
    h = (np.tanh(z) + 0.3 * np.abs(np.tanh(z))) * env  # harmonics of the low end that follow its envelope
    h = h - uniform_filter1d(h, n_samples(0.02), axis=0, mode=mode)
    mid = _filt_any(_filt_any(h, "high", 320, loop), "low", 3000, loop)
    sub = _filt_any(x, "low", 90, loop)
    global LAST_SHELF_DB
    g_used, y = 0.0, x
    for shelf in (0.0,):  # (a sub shelf was tried; it made the phone drop worse, so it is off)
        xs = x - (1 - 10 ** (shelf / 20)) * sub
        for g in np.linspace(0.1, 3.0, 30):
            y = xs + g * mid
            g_used = g
            LAST_SHELF_DB = shelf
            if phone_ok(y, target, keep):
                return y, float(g_used), before
    return y, float(g_used), before


LAST_SHELF_DB = 0.0


def limit_to(x, ceiling_db, loop=False, max_gr_db=6.0):
    """Transparent look-ahead peak limiter (gain envelope = moving average of a running minimum of the needed
    gain, so it never boosts quiet parts and has no clipping). Gain reduction is capped at max_gr_db; anything
    still over the ceiling is turned down as a whole (quieter, not squashed)."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    lim = 10 ** (ceiling_db / 20)
    mode = "wrap" if loop else "nearest"
    for _ in range(4):
        tp = 10 ** (am.true_peak_db(x) / 20)
        if tp <= lim:
            return x
        a = np.abs(x).max(axis=1) * (tp / (np.abs(x).max() + 1e-12))  # scale sample peaks up to the true-peak estimate
        need = np.minimum(1.0, (lim * 0.98) / (a + 1e-12))
        need = np.maximum(need, 10 ** (-max_gr_db / 20))
        w = n_samples(0.002)
        g = minimum_filter1d(need, 2 * w + 1, mode=mode)
        g = uniform_filter1d(g, w, mode=mode)
        g = minimum_filter1d(g, 3, mode=mode)
        x = x * g[:, None]
    tp = 10 ** (am.true_peak_db(x) / 20)
    return x * (lim / tp) if tp > lim else x


def master(x, sp, loop):
    x = stereo(x)
    if loop:
        x = _filt_any(x, "high", 28, True)
    elif sp.get("no_tail_fade"):
        # sounds that hand straight into a loop (beam-charge -> beam-sustain): keep the end at full level
        x = trim(x)
        x = _filt_any(x, "high", 30, False)
        x = fades(x, 0.004, 0.002)
    elif sp.get("keep_lead"):
        # sprite-synced one-shots whose sprite opens quietly (e.g. LR reveal): never trim the start,
        # or every later sync point moves early.
        x = _filt_any(x, "high", 30, False)
        x = fades(x, 0.001, 0.04)
    else:
        x = trim(x)
        x = _filt_any(x, "high", 30, False)
        x = fades(x)
    gain_phone = 0.0
    phone_before = None
    if sp["phone_fix"]:
        global LAST_SHELF_DB
        LAST_SHELF_DB = 0.0
        x, gain_phone, phone_before = phone_fix(x, loop)
    if sp["mono"]:
        m = x.mean(axis=1)
        x = np.stack([m, m], axis=1)
    target = sp["target_max400_lufs"]
    for _ in range(5):
        x = x * 10 ** ((target - am.max400(x)) / 20)
        x = limit_to(x, sp["tp_ceiling_dbtp"], loop)
        if abs(am.max400(x) - target) < 0.15:
            break
    return x, gain_phone, phone_before


def write_audio(folder, x, base, mono):
    os.makedirs(folder, exist_ok=True)
    wav = os.path.join(folder, base + ".wav")
    data = x[:, 0] if mono else x
    wavfile.write(wav, SR, (np.clip(data, -1, 1) * 32767).astype(np.int16))
    q = "4" if mono else "5"
    ogg = os.path.join(folder, base + ".ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", q, ogg], check=True)
    # Vorbis can overshoot the WAV true peak on decode. Keep the decoded OGG (8x oversampled) at or below
    # OGG_TP_CEILING; if it is over, lower the WAV master by the overshoot and encode again (batch-02 fix).
    import soundfile as sf
    from scipy.signal import resample_poly
    for _ in range(4):
        d, _sr = sf.read(ogg, always_2d=True)
        tp = 20 * np.log10(np.abs(resample_poly(d, 8, 1, axis=0)).max() + 1e-12)
        if tp <= OGG_TP_CEILING:
            break
        w, sr_ = sf.read(wav, always_2d=True, dtype="int16")
        g = 10 ** ((OGG_TP_CEILING - 0.05 - tp) / 20)
        wavfile.write(wav, sr_, (w.astype(float) * g).astype(np.int16))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", q, ogg], check=True)
    for old in ("sound.ogg", "sound.wav"):
        pass
    return wav


def _vary(x, k, sprite):
    steps = SPRITE_PITCH_STEPS if sprite else PITCH_STEPS
    f = steps[k % len(steps)]
    if f == 1.0:
        return x
    up, down = int(round(1000 / f)), 1000
    g = np.gcd(up, down)
    return resample_poly(np.asarray(x, dtype=float), up // g, down // g, axis=0)


def clean_old_variants(folder):
    if not os.path.isdir(folder):
        return
    for fn in os.listdir(folder):
        if fn.startswith("sound_") and (fn.endswith(".ogg") or fn.endswith(".wav")):
            os.remove(os.path.join(folder, fn))


def render_event(key, render, base_meta, extra_spec=None, sprite=False):
    """render() -> (x, info). Writes sound.(wav|ogg) (+ sound_NN for variants), meta.json, intro/outro for loops."""
    sp = reg.spec(key, extra_spec)
    folder = os.path.join(ROOT, key)
    clean_old_variants(folder)
    files, metrics, info0, phone_info = [], [], None, None
    master_gain_loop = None
    for v in range(sp["variants"]):
        sfxsynth.VARIANT_SALT = v
        x, info = render()
        sfxsynth.VARIANT_SALT = 0
        loop = info.get("kind") == "loop" or bool(info.get("loop") is True)
        if v:
            x = _vary(x, v, sprite)
        raw_peak = None
        spv = dict(sp, no_tail_fade=bool(info.get("no_tail_fade")))
        y, gph, pb = master(x, spv, loop)
        base = "sound" if v == 0 else "sound_%02d" % (v + 1)
        write_audio(folder, y, base, sp["mono"])
        files.append(base + ".ogg")
        # measure what was actually written (the OGG true-peak guard may have lowered the master)
        import soundfile as _sf
        yw, _ = _sf.read(os.path.join(folder, base + ".wav"), always_2d=True, dtype="float64")
        metrics.append(am.summary(yw[:, 0] if sp["mono"] else yw))
        if v == 0:
            info0, phone_info, y0, loop0 = info, (gph, pb), yw, loop
    m0 = metrics[0]
    meta = dict(base_meta)
    meta.update({
        "schema_version": reg.SCHEMA_VERSION,
        "version": VERSION,
        "event_id": "sfx." + key.replace("/", "."),
        "element": sp["element"],
        "role": sp["role"],
        "bus": sp["bus"],
        "priority": sp["priority"],
        "max_voices": sp["max_voices"],
        "cooldown_ms": sp["cooldown_ms"],
        "role_offset_db": sp["role_offset_db"],
        "gain_db": 0.0,
        "loudness": {
            "max400_lufs": m0["max400_lufs"],
            "integrated_lufs": m0["integrated_lufs"],
            "target_max400_lufs": sp["target_max400_lufs"],
            "reference_max400_lufs": reg.REFERENCE_MAX400,
            "note": "max400 = loudest 400 ms window, short sounds zero-padded (never looped). Role offset is baked in.",
        },
        "true_peak_dbtp": m0["true_peak_dbtp"],
        "phone_loss_db": m0["phone_loss_db"],
        "phone_retained_pct": m0["phone_retained_pct"],
        "phone_fix": {"applied": bool(phone_info[0]), "implied_bass_gain": round(phone_info[0], 2), "sub_shelf_db": LAST_SHELF_DB if phone_info[0] else 0.0,
                      "phone_loss_before_db": None if phone_info[1] is None else round(phone_info[1], 2)} if sp["phone_fix"] else None,
        "mono_fold_loss_db": m0["mono_fold_loss_db"],
        "mono_ok": m0["mono_fold_loss_db"] >= -3.0,
        "channels": 1 if sp["mono"] else 2,
        "sample_rate": SR,
        "duration_s": m0["duration_s"],
        "type": "loop" if loop0 else "one-shot",
        "transient_s": info0.get("transient_s", m0["transients_s"]),
        "tail_s": m0["tail_s"],
        "start_offset_s": 0.0,
        "hitstop_worthy": sp["hitstop_worthy"],
        "variants": [{"file": f, "weight": 1} for f in files],
        "random": sp["random"],
        "variant_metrics": [{"file": f, "max400_lufs": mm["max400_lufs"], "true_peak_dbtp": mm["true_peak_dbtp"]}
                            for f, mm in zip(files, metrics)] if len(files) > 1 else None,
    })
    for k in ("peak_at_s", "pulse_times_s", "sustain_frames", "timeline", "sync_note", "design"):
        if k in info0:
            meta[k] = info0[k]
    if loop0:
        n = len(y0)
        lp = {"loop_start_s": 0.0, "loop_end_s": round(n / SR, 6), "loop_start_sample": 0, "loop_end_sample": n,
              "intro": None, "outro": None}
        if sp["edges"] and info0.get("edges"):
            lp["intro"], lp["outro"] = write_edges(key, y0, info0["edges"], sp)
        if sp["loop_intro"]:
            lp["intro"] = sp["loop_intro"] + "/sound.ogg"
        if sp["loop_outro"]:
            lp["outro"] = sp["loop_outro"] + "/sound.ogg"
        meta["loop"] = lp
    for drop in ("loudness_lufs", "loop_start_s", "loop_end_s"):
        meta.pop(drop, None)
    with open(os.path.join(folder, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    return key, m0, len(files)


def write_edges(key, loop_audio, edges, sp):
    """Intro = the loop's own last segment under a rising envelope plus an onset layer, so it flows straight
    into loop sample 0. Outro = the loop's first segment under a falling envelope plus a release layer, so it
    follows the loop end seamlessly. Same gain as the mastered loop (no re-normalisation)."""
    out = []
    lev = np.abs(loop_audio).max()
    for name in ("intro", "outro"):
        fn, dur = edges[name]
        L = n_samples(dur)
        seg = loop_audio[-L:] if name == "intro" else loop_audio[:L]
        t = np.linspace(0, 1, L)[:, None]
        env = (t ** 1.6) if name == "intro" else (1 - t) ** 1.4
        layer = stereo(fn(dur))[:L]
        layer = layer / (np.abs(layer).max() + 1e-9) * lev
        y = seg * env + layer
        if name == "outro":
            y = fades(y, 0.0005, 0.08)
        else:
            y[: n_samples(0.004)] *= np.linspace(0, 1, n_samples(0.004))[:, None]
        y = limit_to(y, sp["tp_ceiling_dbtp"])
        folder = os.path.join(ROOT, key, name)
        write_audio(folder, y, "sound", sp["mono"])
        mm = am.summary(y[:, 0] if sp["mono"] else y)
        meta = {
            "schema_version": reg.SCHEMA_VERSION, "version": VERSION,
            "event_id": "sfx." + key.replace("/", ".") + "." + name,
            "name": name, "parent_loop": key, "role": "loop_edge", "bus": sp["bus"], "element": sp["element"],
            "description": ("Onset that flows into loop sample 0" if name == "intro" else "Release that follows the loop end") + " of " + key,
            "duration_s": mm["duration_s"], "channels": 1 if sp["mono"] else 2, "sample_rate": SR,
            "loudness": {"max400_lufs": mm["max400_lufs"], "note": "same gain as the mastered loop"},
            "true_peak_dbtp": mm["true_peak_dbtp"], "phone_loss_db": mm["phone_loss_db"],
            "type": "one-shot", "source": "Procedural synthesis (numpy/scipy) by Echo SFX; no recorded samples",
            "license": "Original procedural work, no third-party material",
        }
        with open(os.path.join(folder, "meta.json"), "w") as f:
            json.dump(meta, f, indent=2)
            f.write("\n")
        out.append(key + "/" + name + "/sound.ogg")
    return out
