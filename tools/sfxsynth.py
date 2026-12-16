"""Procedural anime-style SFX synthesis toolkit for Veilforge (Echo SFX).
Everything here is generated from math (numpy/scipy): oscillators, filtered noise,
FM/ring-mod, modal resonators, Karplus-Strong plucks, granular sparkles and a
synthetic reverb. No recorded samples are used, so there is no third-party licence.
"""
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000


VARIANT_SALT = 0  # set by tools/pipeline.py when rendering variants


def rng_for(seed):
    return np.random.default_rng(seed + 7919 * VARIANT_SALT)


def n_samples(dur):
    return int(round(dur * SR))


def t_axis(dur):
    return np.arange(n_samples(dur)) / SR


def env_adsr(dur, attack=0.005, decay=0.1, sustain=0.0, release=0.1, hold=0.0):
    n = n_samples(dur)
    t = np.arange(n) / SR
    e = np.zeros(n)
    a = max(attack, 1e-5)
    e = np.where(t < a, t / a, np.exp(-(t - a) / max(decay, 1e-5)) * (1 - sustain) + sustain)
    # release at end
    r = min(release, dur)
    tail = t > dur - r
    e[tail] *= np.clip((dur - t[tail]) / r, 0, 1)
    return e


def env_swell(dur, peak=0.8, curve=2.0):
    """Rise to a peak (fraction of dur) then fall."""
    t = np.linspace(0, 1, n_samples(dur))
    up = np.clip(t / max(peak, 1e-3), 0, 1) ** curve
    down = np.clip((1 - t) / max(1 - peak, 1e-3), 0, 1) ** 1.5
    return np.minimum(up, down)


def env_exp(dur, tau, attack=0.002):
    t = t_axis(dur)
    e = np.exp(-t / tau)
    a = max(n_samples(attack), 1)
    e[:a] *= np.linspace(0, 1, a)
    return e


def white(dur, rng):
    return rng.standard_normal(n_samples(dur))


def pink(dur, rng):
    x = white(dur, rng)
    # Voss-ish: 1/sqrt(f) shaping via FFT
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    f[0] = f[1] if len(f) > 1 else 1
    X /= np.sqrt(f)
    y = np.fft.irfft(X, len(x))
    return y / (np.std(y) + 1e-9)


def periodic_noise(n, rng, lo=20, hi=20000, tilt=0.0):
    """Noise that is exactly periodic over n samples (for seamless loops)."""
    spec = np.zeros(n // 2 + 1, dtype=complex)
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = (f >= lo) & (f <= hi)
    ph = rng.uniform(0, 2 * np.pi, mask.sum())
    mag = np.ones(mask.sum())
    if tilt:
        mag = (np.maximum(f[mask], 1) / 1000.0) ** (-tilt)
    spec[mask] = mag * np.exp(1j * ph)
    y = np.fft.irfft(spec, n)
    return y / (np.std(y) + 1e-9)


def _sos(kind, freq, order=4):
    freq = np.clip(freq, 10, SR * 0.47)
    if kind in ("band", "bandstop"):
        return signal.butter(order, freq, btype=kind, fs=SR, output="sos")
    return signal.butter(order, freq, btype=kind, fs=SR, output="sos")


def filt(x, kind, freq, order=4):
    return signal.sosfilt(_sos(kind, freq, order), x)


def band(x, lo, hi, order=4):
    return filt(x, "band", [lo, hi], order)


def sweep_band(x, f_start, f_end, width_oct=1.0, blocks=64, curve=1.0, order=2):
    """Time-varying bandpass: centre moves f_start -> f_end, crossfaded blocks."""
    n = len(x)
    out = np.zeros(n)
    edges = np.linspace(0, n, blocks + 1).astype(int)
    hop = max(edges[1] - edges[0], 1)
    for b in range(blocks):
        s, e = edges[b], edges[b + 1]
        frac = ((b + 0.5) / blocks) ** curve
        fc = f_start * (f_end / f_start) ** frac
        lo, hi = fc / 2 ** (width_oct / 2), fc * 2 ** (width_oct / 2)
        # process with a bit of overlap on each side and window
        a = max(s - hop, 0)
        z = min(e + hop, n)
        seg = band(x[a:z], lo, hi, order)
        w = np.ones(z - a)
        left = s - a
        right = z - e
        if left:
            w[:left] = np.linspace(0, 1, left)
        if right:
            w[-right:] = np.linspace(1, 0, right)
        out[a:z] += seg * w
    return out


def osc(freq, dur, shape="sine", phase=0.0):
    t = t_axis(dur)
    if np.isscalar(freq):
        ph = 2 * np.pi * freq * t + phase
    else:
        f = np.asarray(freq)
        if len(f) != len(t):
            f = np.interp(np.linspace(0, 1, len(t)), np.linspace(0, 1, len(f)), f)
        ph = 2 * np.pi * np.cumsum(f) / SR + phase
    if shape == "sine":
        return np.sin(ph)
    if shape == "saw":
        return signal.sawtooth(ph)
    if shape == "square":
        return signal.square(ph)
    if shape == "tri":
        return signal.sawtooth(ph, 0.5)
    raise ValueError(shape)


def glide(f0, f1, dur, curve=1.0):
    t = np.linspace(0, 1, n_samples(dur)) ** curve
    return f0 * (f1 / f0) ** t


def fm(carrier, ratio, index, dur, index_env=None, mod_env=None):
    t = t_axis(dur)
    c = carrier if not np.isscalar(carrier) else np.full(len(t), carrier)
    if len(c) != len(t):
        c = np.interp(np.linspace(0, 1, len(t)), np.linspace(0, 1, len(c)), c)
    idx = np.full(len(t), index) if np.isscalar(index) else np.asarray(index)
    if index_env is not None:
        idx = idx * index_env
    mod = np.sin(2 * np.pi * np.cumsum(c * ratio) / SR)
    ph = 2 * np.pi * np.cumsum(c) / SR
    y = np.sin(ph + idx * mod)
    if mod_env is not None:
        y *= mod_env
    return y


def metal_hit(freqs, dur, rng, decay=0.4, inharm=1.0, amp_tilt=1.0):
    """Modal metallic/crystalline ring: sum of decaying inharmonic partials."""
    t = t_axis(dur)
    y = np.zeros(len(t))
    for i, f in enumerate(freqs):
        d = decay / (1 + 0.6 * i)
        a = 1.0 / (1 + i) ** amp_tilt
        ph = rng.uniform(0, 2 * np.pi)
        y += a * np.sin(2 * np.pi * f * inharm * t + ph) * np.exp(-t / d)
    return y / (np.max(np.abs(y)) + 1e-9)


def bell(f, dur, rng=None, decay=None, bright=1.0):
    """FM bell / chime."""
    decay = decay or dur * 0.35
    e_mod = env_exp(dur, decay * 0.5)
    e = env_exp(dur, decay, attack=0.001)
    y = fm(f, 3.51, 2.2 * bright, dur, index_env=e_mod) * e
    y += 0.4 * fm(f * 2.01, 1.41, 0.8 * bright, dur, index_env=e_mod) * env_exp(dur, decay * 0.6)
    return y


def pluck(f, dur, rng, damp=0.996, bright=0.5):
    """Karplus-Strong plucked string (bowstring, harp)."""
    n = n_samples(dur)
    period = max(int(SR / f), 2)
    buf = rng.uniform(-1, 1, period)
    buf = bright * buf + (1 - bright) * np.convolve(buf, np.ones(3) / 3, mode="same")
    y = np.zeros(n)
    idx = 0
    prev = 0.0
    for i in range(n):
        cur = buf[idx]
        y[i] = cur
        buf[idx] = damp * 0.5 * (cur + prev)
        prev = cur
        idx = (idx + 1) % period
    return y


def sub_drop(f0, f1, dur, tau, drive=1.5):
    f = glide(f0, f1, dur, curve=0.5)
    y = np.tanh(drive * osc(f, dur)) * env_exp(dur, tau, attack=0.001)
    return y


def noise_burst(dur, rng, lo, hi, tau, attack=0.001):
    return band(white(dur, rng), lo, hi) * env_exp(dur, tau, attack)


def crackle(dur, rng, density=60, lo=1500, hi=9000, decay_shape=None):
    """Sparse impulsive crackle (fire, electricity)."""
    n = n_samples(dur)
    y = np.zeros(n)
    k = int(density * dur)
    pos = rng.integers(0, n, k)
    amps = rng.uniform(0.2, 1.0, k) ** 2
    if decay_shape is not None:
        amps *= decay_shape[pos]
    y[pos] = amps * rng.choice([-1, 1], k)
    y = band(y, lo, hi)
    return y / (np.max(np.abs(y)) + 1e-9)


def sparkle(dur, rng, count=30, f_lo=2500, f_hi=9000, grain=0.08, start=0.0, spread=None, decay=2.0):
    """Granular magical sparkle: little bell grains scattered in time."""
    n = n_samples(dur)
    y = np.zeros(n)
    spread = spread if spread is not None else dur - start
    for i in range(count):
        u = rng.uniform(0, 1)
        pos = start + spread * u
        g = bell(rng.uniform(f_lo, f_hi), grain, decay=grain * 0.35, bright=0.4)
        a = rng.uniform(0.3, 1.0) * np.exp(-decay * u)
        p = n_samples(pos)
        m = min(len(g), n - p)
        if m > 0:
            y[p:p + m] += a * g[:m]
    return y / (np.max(np.abs(y)) + 1e-9)


def shimmer(dur, rng, base=1200, partials=6, rate=6.0):
    t = t_axis(dur)
    y = np.zeros(len(t))
    for i in range(partials):
        f = base * (1 + i * rng.uniform(0.45, 0.6))
        y += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * (0.6 + 0.4 * np.sin(2 * np.pi * rate * (1 + 0.3 * i) * t + i)) / (1 + i)
    return y


def reverse(x):
    return x[::-1].copy()


def pad_to(x, n):
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros(n - len(x))])


def place(canvas, x, at, gain=1.0):
    p = n_samples(at)
    if p >= len(canvas):
        return canvas
    m = min(len(x), len(canvas) - p)
    canvas[p:p + m] += gain * x[:m]
    return canvas


def silence(dur):
    return np.zeros(n_samples(dur))


def reverb(x, rng, decay=1.2, mix=0.25, predelay=0.012, damp=6000, stereo_spread=True):
    """Synthetic stereo reverb: exponentially decaying, damped noise IR."""
    n_ir = n_samples(decay * 1.3)
    t = np.arange(n_ir) / SR
    outs = []
    mono = x if x.ndim == 1 else x.mean(axis=1)
    for ch in range(2):
        ir = rng.standard_normal(n_ir) * np.exp(-6.91 * t / decay)
        ir = filt(ir, "low", damp, 2)
        ir[: n_samples(0.004)] = 0
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
        wet = signal.fftconvolve(mono, ir)[: len(mono) + n_samples(predelay)]
        wet = np.concatenate([np.zeros(n_samples(predelay)), wet])
        dry = x if x.ndim == 1 else x[:, ch]
        L = max(len(wet), len(dry))
        outs.append((1 - mix) * pad_to(dry, L) + mix * pad_to(wet, L) * 2.0)
    return np.stack(outs, axis=1)


def to_stereo(x, width=0.0, rng=None):
    if x.ndim == 2:
        return x
    if width <= 0:
        return np.stack([x, x], axis=1)
    d = int(width * 0.0006 * SR)
    r = np.concatenate([np.zeros(d), x[: len(x) - d]]) if d else x
    return np.stack([x, r], axis=1)


def norm_peak(x, peak=0.9):
    return x * peak / (np.max(np.abs(x)) + 1e-9)


def soft_clip(x, drive=1.0):
    return np.tanh(drive * x) / np.tanh(drive)


def mix(*layers):
    """layers: (signal, gain) tuples, mono or stereo; returns stereo."""
    L = 0
    st = []
    for x, g in layers:
        x = to_stereo(np.asarray(x)) * g
        st.append(x)
        L = max(L, len(x))
    out = np.zeros((L, 2))
    for x in st:
        out[: len(x)] += x
    return out


# ---------------------------------------------------------------- non-metallic body layers (added in the de-clink pass)
def air_tail(dur, rng, lo=1500, hi=7000, tau=0.08):
    """Soft airy swish tail (no pitched ring)."""
    return band(white(dur, rng), lo, hi) * env_exp(dur, tau, attack=0.003)


def rubble(dur, rng, count=14, lo=150, hi=1600, tau=0.05, spread=None, seed_decay=3.0):
    """Dull dirt/rubble scatter: short low-mid noise puffs, no pitched partials."""
    n = n_samples(dur)
    y = np.zeros(n)
    spread = spread if spread is not None else dur * 0.8
    for i in range(count):
        u = rng.uniform(0, 1) ** 1.3
        p = n_samples(spread * u)
        g = noise_burst(0.06, rng, lo * rng.uniform(0.8, 1.2), hi * rng.uniform(0.7, 1.1), tau * rng.uniform(0.5, 1.2))
        a = rng.uniform(0.3, 1.0) * np.exp(-seed_decay * u)
        m = min(len(g), n - p)
        if m > 0:
            y[p:p + m] += a * g[:m]
    return y / (np.max(np.abs(y)) + 1e-9)


def wood_thunk(dur, rng, f=190, tau=0.05):
    """Wooden knock: low damped body (harmonic-ish, fast decay) plus a dull noise knock."""
    t = t_axis(dur)
    body = (np.sin(2 * np.pi * f * t) * np.exp(-t / tau)
            + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / (tau * 0.5))
            + 0.12 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t / (tau * 0.3)))
    knock = band(white(dur, rng), 200, 1500) * env_exp(dur, 0.012, attack=0.0005)
    return body + 0.6 * knock


def creak(dur, rng, f0=160, f1=300):
    """Wood/vine creak: stepped, rough low tone."""
    t = t_axis(dur)
    f = glide(f0, f1, dur, 0.7) * (1 + 0.03 * np.sin(2 * np.pi * 9 * t))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR)
    y = y * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 23 * t))) * np.linspace(0.3, 1, len(t))
    y += 0.3 * band(white(dur, rng), 300, 2000) * (0.5 + 0.5 * np.sin(2 * np.pi * 17 * t))
    return band(y, 120, 1800)


def ice_crunch(dur, rng, tau=0.03):
    """Icy crack/crunch: crisp high noise crack with a short brittle body, no ringing."""
    crack = band(white(dur, rng), 1800, 11000) * env_exp(dur, tau, attack=0.0004)
    body = band(white(dur, rng), 500, 2500) * env_exp(dur, tau * 2.5, attack=0.001)
    return crack + 0.5 * body


def crystal_touch(f, dur, decay=0.05):
    """Very subtle, short glassy tone for ice only."""
    t = t_axis(dur)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / decay)
    a = max(n_samples(0.002), 1)
    y[:a] *= np.linspace(0, 1, a)
    return y


def soft_note(f, dur, decay=0.25, attack=0.012):
    """Warm mallet/pad-like note for UI: sine + soft octave, gentle attack, no FM clang."""
    t = t_axis(dur)
    y = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / (decay * 0.6))
    y += 0.06 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / (decay * 0.3))
    e = np.exp(-t / decay)
    a = max(n_samples(attack), 1)
    e[:a] *= np.linspace(0, 1, a) ** 1.5
    r = min(n_samples(0.03), len(y))
    e[-r:] *= np.linspace(1, 0, r)
    return y * e


def warm_tick(dur, rng, f=900):
    """Soft low pulse tick (energy pulse), replaces bell ticks."""
    t = t_axis(dur)
    y = np.sin(2 * np.pi * f * t) * env_exp(dur, 0.025, attack=0.003)
    y += 0.5 * band(white(dur, rng), 300, 1800) * env_exp(dur, 0.015, attack=0.002)
    return y


def air_shimmer(dur, rng, lo=2500, hi=8000, rate=7.0):
    """Breathy shimmer: amplitude-modulated air noise, unpitched."""
    t = t_axis(dur)
    n = band(white(dur, rng), lo, hi)
    return n * (0.55 + 0.45 * np.sin(2 * np.pi * rate * t + 1.3 * np.sin(2 * np.pi * 1.7 * t)))



# ---------------------------------------------------------------- phase-3 palette helpers (water, voice-like pads, textures)
def bubble(f, dur, tau=0.02, rise=0.6):
    """Single water bubble (Minnaert-style): sine whose pitch rises as it decays. Water, not metal."""
    t = t_axis(dur)
    ff = f * (1 + rise * (1 - np.exp(-t / (tau * 2))))
    y = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / tau)
    a = max(n_samples(0.001), 1)
    y[:a] *= np.linspace(0, 1, a)
    return y


def bubbles(dur, rng, count=20, f_lo=300, f_hi=1400, tau=(0.008, 0.03), spread=None, decay=2.0):
    n = n_samples(dur)
    y = np.zeros(n)
    spread = dur if spread is None else spread
    for _ in range(count):
        u = rng.uniform(0, 1)
        p = n_samples(spread * u)
        b = bubble(rng.uniform(f_lo, f_hi), 0.12, rng.uniform(*tau), rng.uniform(0.3, 0.9))
        m = min(len(b), n - p)
        if m > 0:
            y[p:p + m] += rng.uniform(0.3, 1.0) * np.exp(-decay * u) * b[:m]
    return y


def splash(dur, rng, tau=0.12, lo=350, hi=7000):
    """Water splash: fast broadband wash with a wet low-mid body and droplet bubbles."""
    wash = band(white(dur, rng), lo, hi) * env_exp(dur, tau, attack=0.002)
    body = band(pink(dur, rng), 150, 1500) * env_exp(dur, tau * 1.4, attack=0.004)
    drops = bubbles(dur, rng, int(30 * dur) + 6, 500, 2200, spread=dur * 0.7, decay=2.5)
    return wash + 0.8 * body + 0.35 * drops


def wave_surge(dur, rng, f0=200, f1=1800, f2=500, peak=0.7):
    """Moving water: pink noise through a band that rises then falls, with a slow swell."""
    src = pink(dur, rng)
    a = sweep_band(src, f0, f1, 1.6)
    b = sweep_band(src, f1, f2, 1.6)
    t = np.linspace(0, 1, len(src))
    y = a * (1 - t) + b * t
    return y * env_swell(dur, peak, 1.4)


def formant_choir(dur, freqs, rng, vowel="ah", attack=0.2, bright=1.0):
    """Voice-like choir pad (no real voice): detuned saws through vowel formant band-passes.
    Puts body in 300 Hz-3 kHz, where phones play it."""
    F = {"ah": [(700, 1.0), (1150, 0.6), (2600, 0.25)], "oo": [(320, 1.0), (800, 0.45), (2300, 0.12)],
         "oh": [(500, 1.0), (900, 0.55), (2500, 0.18)], "ee": [(300, 0.8), (2200, 0.5), (3000, 0.3)]}[vowel]
    t = t_axis(dur)
    src = np.zeros(len(t))
    for f in freqs:
        for det in (-0.007, 0.0, 0.006):
            vib = 1 + 0.005 * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.uniform(0, 6))
            ph = np.cumsum(f * (1 + det) * vib) / SR
            src += 2 * (ph % 1.0) - 1
    y = np.zeros(len(t))
    for fc, g in F:
        y += g * band(src, fc / 1.25, fc * 1.25, 2)
    y += 0.15 * filt(src, "low", 400)
    a = np.clip(t / max(attack, 1e-3), 0, 1)
    return y * a / (len(freqs) * 3) * bright


def growl(dur, f0, f1, rng, rough=28.0, formant=(400, 1100)):
    """Low animal-like growl/roar made from a saw (no recording): pitch glide, roughness AM, formant band."""
    t = t_axis(dur)
    f = glide(f0, f1, dur, 0.8) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t))
    ph = np.cumsum(f) / SR
    s = 2 * (ph % 1.0) - 1
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * rough * t + rng.uniform(0, 6)))
    y = band(s * am, formant[0], formant[1], 2) + 0.5 * filt(s * am, "low", 300)
    return y


def cloth_flutter(dur, rng, rate=24.0, lo=500, hi=4000):
    """Fabric/ribbon/paper flutter: band noise with fast irregular AM."""
    t = t_axis(dur)
    am = np.abs(np.sin(2 * np.pi * rate * t * (1 + 0.2 * np.sin(2 * np.pi * 3 * t)))) ** 2
    return band(white(dur, rng), lo, hi) * am


def rain_patter(dur, rng, density=180, lo=1200, hi=7000):
    """Light rain: dense tiny droplet ticks (noise grains) plus a soft hiss bed."""
    n = n_samples(dur)
    y = np.zeros(n)
    k = int(density * dur)
    pos = rng.integers(0, n, k)
    for p in pos:
        ln = int(rng.integers(40, 160))
        g = rng.uniform(0.1, 1.0) ** 2
        m = min(ln, n - p)
        y[p:p + m] += g * rng.standard_normal(m) * np.exp(-np.arange(m) / (ln / 5))
    return band(y, lo, hi) + 0.25 * band(white(dur, rng), 2000, 9000)


def scratch(dur, rng, rate=40.0, lo=1800, hi=7000):
    """Pen/quill on paper: jittery friction noise."""
    t = t_axis(dur)
    jit = (rng.uniform(0, 1, len(t)) > 0.5).astype(float)
    jit = filt(jit, "low", rate * 3, 2)
    am = 0.3 + 0.7 * np.clip(jit, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * rate * t))
    return band(white(dur, rng), lo, hi) * am


def drum(dur, f0=120, f1=55, tau=0.18, rng=None, skin=0.4):
    """Taiko-like membrane hit (skin and wood, not metal)."""
    t = t_axis(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.03)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau)
    if rng is not None:
        y += skin * band(white(dur, rng), 150, 1200) * np.exp(-t / 0.02)
    return y


def chain_rattle(dur, rng, count=26, spread=None):
    """Real chain links (metal is correct here): short, low-mid, quickly damped clinks."""
    n = n_samples(dur)
    y = np.zeros(n)
    spread = dur if spread is None else spread
    for _ in range(count):
        p = n_samples(rng.uniform(0, spread))
        f = rng.uniform(900, 2600)
        g = metal_hit([f, f * 1.47, f * 2.11], 0.06, rng, decay=0.012)
        g = g + 0.6 * band(white(0.06, rng), 800, 5000) * env_exp(0.06, 0.006)
        m = min(len(g), n - p)
        if m > 0:
            y[p:p + m] += rng.uniform(0.3, 1.0) * g[:m]
    return band(y, 400, 7000)


def soar_cry(dur, f0, f_peak, f_end, rng):
    """Stylised phoenix cry: a gliding, vibrato'd synth voice band-limited to 600 Hz-3.5 kHz (no animal recording)."""
    t = t_axis(dur)
    half = len(t) // 3
    f = np.concatenate([np.linspace(f0, f_peak, half), np.linspace(f_peak, f_end, len(t) - half)])
    f = f * (1 + 0.025 * np.sin(2 * np.pi * 7 * t))
    ph = np.cumsum(f) / SR
    s = 0.6 * np.sin(2 * np.pi * ph) + 0.3 * (2 * (ph % 1.0) - 1)
    s = band(s, 600, 3500, 2)
    return s * env_swell(dur, 0.25, 1.3)


def wind_whistle(dur, rng, f0=900, f1=1600, q_oct=0.25):
    """Wind/cyclone whistle: narrow resonant band of noise whose centre wanders (air, not a tone generator)."""
    return sweep_band(white(dur, rng), f0, f1, q_oct, blocks=96, order=2) * 3.0


def pan(x, pos):
    """Equal-power pan of a mono signal; pos -1..1 (array or scalar). Returns stereo."""
    pos = np.clip(pos, -1, 1)
    a = (pos + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1)
