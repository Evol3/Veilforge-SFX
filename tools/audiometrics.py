"""Loudness and translation measurements used by the build and review tools (Echo SFX, study/03-05).

- max400: loudest 400 ms window (EBU momentary loudness, LUFS). Short sounds are zero-padded,
  never tiled/looped, so a 0.3 s hit is measured as what it is.
- integrated: BS.1770 integrated loudness of the zero-padded file (secondary figure).
- phone_loss_db: max400 after a 6th-order 350 Hz high-pass (small phone speaker) minus max400.
- mono_fold_loss_db: max400 of (L+R)/2 vs the stereo max400 (negative = loss when folded to mono).
- transients: onset times from a 5 ms energy envelope.
- tail_s: time from the loudest point until the envelope stays below -30 dB of it.
Mono files are measured as if played on both speakers (duplicated), so mono and stereo files compare fairly.
"""
import numpy as np
from scipy import signal
from scipy.signal import resample_poly

SR = 48000
_B1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
_A1 = [1.0, -1.69065929318241, 0.73248077421585]
_B2 = [1.0, -2.0, 1.0]
_A2 = [1.0, -1.99004745483398, 0.99007225036621]
# phone speaker simulation, same as Sound Check (review/tools/sc_analyze.py): HPF 300 Hz + LPF 8 kHz, 4th order
_PHONE = np.vstack([signal.butter(4, 300, "highpass", fs=SR, output="sos"),
                    signal.butter(4, 8000, "lowpass", fs=SR, output="sos")])


def as_stereo(x):
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    return x


def kweight(x):
    return signal.lfilter(_B2, _A2, signal.lfilter(_B1, _A1, x, axis=0), axis=0)


def _windows_ms(x, win=0.4, hop=0.01):
    x = as_stereo(x)
    pad = np.zeros((int(win * SR), 2))
    y = kweight(np.concatenate([pad, x, pad]))
    p = (y ** 2).sum(axis=1)
    c = np.concatenate([[0.0], np.cumsum(p)])
    w, h = int(win * SR), int(hop * SR)
    starts = np.arange(0, len(p) - w + 1, h)
    return (c[starts + w] - c[starts]) / w


def max400(x):
    ms = _windows_ms(x).max()
    return float(-0.691 + 10 * np.log10(ms + 1e-20))


def integrated(x):
    ms = _windows_ms(x, 0.4, 0.1)
    l = -0.691 + 10 * np.log10(ms + 1e-20)
    g = ms[l > -70]
    if len(g) == 0:
        return -70.0
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = ms[(l > -70) & (l > rel)]
    return float(-0.691 + 10 * np.log10(g2.mean()))


def phone(x):
    return signal.sosfiltfilt(_PHONE, as_stereo(x), axis=0)


def phone_loss_db(x):
    """Loudness drop through the phone sim: integrated if >= 0.4 s, else loudest 400 ms (as Sound Check)."""
    s = as_stereo(x)
    p = phone(s)
    if len(s) >= int(0.4 * SR):
        a, b = integrated(s), integrated(p)
        if a > -69 and b > -69:
            return float(b - a)
    return float(max400(p) - max400(s))


def phone_retained_pct(x):
    s = as_stereo(x)
    m, pm = s.mean(axis=1), phone(s).mean(axis=1)
    return float(100 * np.sum(pm ** 2) / (np.sum(m ** 2) + 1e-20))


def mono_fold_loss_db(x):
    """RMS of (L+R)/2 vs mean channel RMS (as Sound Check). 0 for mono/dual-mono."""
    s = as_stereo(x)
    m = s.mean(axis=1)
    return float(10 * np.log10(np.mean(m ** 2) + 1e-20) - 10 * np.log10(np.mean((s ** 2).mean(axis=1)) + 1e-20))


def true_peak_db(x):
    s = as_stereo(x)
    return float(20 * np.log10(np.max(np.abs(resample_poly(s, 4, 1, axis=0))) + 1e-12))


def envelope_db(x, win=0.005):
    m = as_stereo(x).mean(axis=1)
    n = max(int(win * SR), 1)
    k = len(m) // n
    e = np.sqrt((m[: k * n].reshape(k, n) ** 2).mean(axis=1))
    return 20 * np.log10(e + 1e-9), win


def transients(x, rise_db=9.0, min_gap=0.04, floor_db=-30.0):
    e, w = envelope_db(x)
    top = e.max()
    out, last = [], -1.0
    for i in range(2, len(e)):
        if e[i] > top + floor_db and e[i] - min(e[i - 2], e[i - 1]) >= rise_db / 2 and e[i] - e[max(i - 6, 0):i].min() >= rise_db:
            t = i * w
            if t - last >= min_gap:
                out.append(round(t, 3))
                last = t
    if not out:
        out = [round(int(np.argmax(e)) * w, 3)]
    return out


def tail_s(x):
    e, w = envelope_db(x)
    i = int(np.argmax(e))
    above = np.where(e[i:] > e[i] - 30)[0]
    return round(float((above[-1] if len(above) else 0) * w), 3)


def corr(x):
    s = as_stereo(x)
    if np.allclose(s[:, 0], s[:, 1]):
        return 1.0
    return float(np.corrcoef(s[:, 0], s[:, 1])[0, 1])


def summary(x):
    return {
        "max400_lufs": round(max400(x), 2),
        "integrated_lufs": round(integrated(x), 2),
        "true_peak_dbtp": round(true_peak_db(x), 2),
        "phone_loss_db": round(phone_loss_db(x), 2),
        "phone_retained_pct": round(phone_retained_pct(x), 1),
        "mono_fold_loss_db": round(mono_fold_loss_db(x), 2),
        "transients_s": transients(x),
        "tail_s": tail_s(x),
        "duration_s": round(len(x) / SR, 3),
    }
