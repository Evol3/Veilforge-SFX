"""Build the Veilforge core SFX set procedurally. Usage: python tools/build_core.py [name ...]
Writes <category>/<effect>/sound.wav (48 kHz stereo master), sound.ogg and meta.json.
"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import resample_poly
import pyloudnorm as pyln
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(__file__))
from sfxsynth import *  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS_DEFAULT = 12  # planned until Forge FX sprites exist


# ---------------------------------------------------------------- helpers
def whoosh(dur, rng, f0, f1, f2=None, peak=0.55, width=1.4, colour="white"):
    src = white(dur, rng) if colour == "white" else pink(dur, rng)
    if f2 is None:
        y = sweep_band(src, f0, f1, width)
    else:
        a = sweep_band(src, f0, f1, width)
        b = sweep_band(src, f1, f2, width)
        t = np.linspace(0, 1, len(src))
        y = a * (1 - t) + b * t
    return y * env_swell(dur, peak, 1.6)


def shing(dur, rng, base=2400, bright=1.0, decay=0.12):
    """Metallic anime 'shing': FM with inharmonic ratio + bright noise edge."""
    e = env_exp(dur, decay, attack=0.001)
    y = fm(base, 1.414, 3.0 * bright, dur, index_env=env_exp(dur, decay * 0.6)) * e
    y += 0.6 * fm(base * 1.5, 2.71, 1.8 * bright, dur, index_env=env_exp(dur, decay * 0.4)) * env_exp(dur, decay * 0.7)
    y += 0.5 * noise_burst(dur, rng, 4000, 12000, decay * 0.35)
    return y


def impact_body(dur, rng, f0, f1, tau, crack=0.6, crack_band=(1200, 6000), drive=2.0):
    sub = sub_drop(f0, f1, dur, tau, drive)
    thump = noise_burst(dur, rng, 80, 500, tau * 0.6)
    cr = noise_burst(dur, rng, crack_band[0], crack_band[1], 0.025, attack=0.0005)
    return sub + 0.5 * thump + crack * cr


def detuned_saw(freqs_env, dur, detune=0.012, voices=3):
    y = 0
    for v in range(voices):
        d = 1 + detune * (v - (voices - 1) / 2)
        f = np.asarray(freqs_env) * d
        y = y + osc(f, dur, "saw", phase=v * 1.7)
    return y / voices


def cfilt(x, kind, freq, order=4):
    """Circular (periodic) filter for loops, so filtering never breaks the seam."""
    n = len(x)
    return filt(np.tile(x, 3), kind, freq, order)[n:2 * n]


def loop_len(seconds):
    return n_samples(seconds)


def periodic_env_mod(n, cycles, depth, phase=0.0):
    t = np.arange(n) / n
    return 1 - depth + depth * 0.5 * (1 + np.sin(2 * np.pi * cycles * t + phase))


# ---------------------------------------------------------------- slashes
def sword_light():
    r = rng_for(101)
    d = 0.42
    w = whoosh(0.30, r, 700, 3200, 1400, peak=0.5)
    s = shing(0.34, r, 3100, 1.0, 0.09)
    body = place(silence(d), w, 0.0)
    body = place(body, s, 0.10, 0.8)
    air = place(silence(d), noise_burst(0.2, r, 2500, 8000, 0.05), 0.10, 0.35)
    bodyw = place(silence(d), whoosh(0.28, r, 250, 900, 450, peak=0.5, width=1.6, colour="pink"), 0.0, 0.55)
    return mix((body, 1), (air, 1), (bodyw, 1)), dict(peak_at=0.10, kind="one-shot")


def sword_heavy():
    r = rng_for(102)
    d = 0.75
    w = whoosh(0.5, r, 250, 1800, 600, peak=0.6, width=1.8, colour="pink")
    s = shing(0.55, r, 1700, 1.3, 0.18)
    low = place(silence(d), sub_drop(140, 60, 0.4, 0.12, 1.2), 0.26, 0.5)
    c = place(silence(d), w, 0.0, 1.0)
    c = place(c, s, 0.26, 0.9)
    return mix((c, 1), (low, 1)), dict(peak_at=0.26, kind="one-shot")


def sword_combo():
    r = rng_for(103)
    d = 1.25
    c = silence(d)
    times = [0.0, 0.26, 0.52]
    for i, t0 in enumerate(times):
        w = whoosh(0.24, r, 800 + 200 * i, 3400, 1500, peak=0.5)
        s = shing(0.25, r, 2800 + 350 * i, 1.0, 0.07)
        c = place(c, w, t0, 0.8)
        c = place(c, s, t0 + 0.08, 0.7)
    # finisher: heavier downward slash
    w = whoosh(0.42, r, 300, 2200, 700, peak=0.6, width=1.7, colour="pink")
    s = shing(0.6, r, 1900, 1.4, 0.22)
    c = place(c, w, 0.72, 1.0)
    c = place(c, s, 0.95, 1.0)
    c = place(c, sub_drop(150, 55, 0.3, 0.1), 0.95, 0.45)
    c = place(c, sparkle(0.3, r, 10, 3500, 9000, 0.08), 0.97, 0.25)
    return mix((c, 1)), dict(peak_at=[0.08, 0.34, 0.60, 0.95], kind="one-shot")


# ---------------------------------------------------------------- impacts
def hit_light():
    r = rng_for(201)
    d = 0.30
    b = impact_body(d, r, 220, 110, 0.05, crack=0.8, crack_band=(2000, 8000))
    tick = noise_burst(d, r, 3000, 10000, 0.012)
    return mix((b, 1), (tick, 0.5)), dict(peak_at=0.0, kind="one-shot")


def hit_heavy():
    r = rng_for(202)
    d = 0.85
    b = impact_body(d, r, 160, 42, 0.22, crack=0.9, crack_band=(900, 5000), drive=2.5)
    b = b + 0.9 * noise_burst(d, r, 250, 2500, 0.09) + 0.35 * metal_hit([520, 830, 1290], d, r, decay=0.08)
    debris = crackle(0.5, r, 40, 1500, 7000)
    debris *= env_exp(0.5, 0.15)
    c = place(silence(d), b, 0)
    c = place(c, debris, 0.05, 0.25)
    y = reverb(c, r, decay=0.6, mix=0.18)
    return y, dict(peak_at=0.0, kind="one-shot")


def hit_crit():
    r = rng_for(203)
    d = 1.1
    b = impact_body(0.9, r, 190, 40, 0.25, crack=1.0, crack_band=(1500, 7000), drive=3.0)
    s = shing(0.6, r, 2600, 1.2, 0.2)
    sp = sparkle(0.8, r, 26, 3000, 10000, 0.1)
    ring = metal_hit([1870, 2790, 4210, 5630], 0.8, r, decay=0.35)
    c = place(silence(d), b, 0)
    c = place(c, s, 0.0, 0.6)
    c = place(c, ring, 0.005, 0.35)
    c = place(c, sp, 0.04, 0.35)
    y = reverb(c, r, decay=0.8, mix=0.22)
    return y, dict(peak_at=0.0, kind="one-shot")


# ---------------------------------------------------------------- magic
def fire_cast():
    r = rng_for(301)
    d = 0.95
    ignite = noise_burst(0.25, r, 300, 2500, 0.06, attack=0.004)
    roar = band(pink(0.8, r), 120, 1400) * env_swell(0.8, 0.45, 1.5)
    fl = crackle(0.8, r, 70, 1200, 7000)
    fl *= env_swell(0.8, 0.5)
    who = whoosh(0.6, r, 400, 2200, peak=0.7, colour="pink")
    c = place(silence(d), ignite, 0)
    c = place(c, roar, 0.05, 0.9)
    c = place(c, fl, 0.05, 0.5)
    c = place(c, who, 0.3, 0.6)
    return mix((c, 1)), dict(peak_at=0.62, kind="one-shot")


def fire_hit():
    r = rng_for(302)
    d = 1.2
    b = impact_body(1.0, r, 130, 38, 0.3, crack=0.8, crack_band=(500, 3500), drive=2.5)
    b = b + 1.0 * noise_burst(1.0, r, 300, 3000, 0.12) + 0.5 * band(white(1.0, r), 1500, 7000) * env_exp(1.0, 0.05)
    boom = band(pink(1.0, r), 60, 600) * env_exp(1.0, 0.3)
    fl = crackle(0.9, r, 90, 900, 6000) * env_exp(0.9, 0.3)
    c = place(silence(d), b, 0)
    c = place(c, boom, 0, 0.8)
    c = place(c, fl, 0.08, 0.45)
    return reverb(c, r, decay=0.9, mix=0.2), dict(peak_at=0.0, kind="one-shot")


def ice_cast():
    r = rng_for(303)
    d = 1.0
    c = silence(d)
    # rising crystalline arpeggio of chimes
    for i, f in enumerate([1568, 2093, 2637, 3136, 3520]):
        c = place(c, bell(f, 0.5, decay=0.18, bright=0.6), 0.05 + i * 0.08, 0.5 - 0.04 * i)
    frost = band(white(0.8, r), 4000, 12000) * env_swell(0.8, 0.7, 2.0)
    shimmer_ = shimmer(0.8, r, 2200, 5, 7) * env_swell(0.8, 0.6)
    c = place(c, frost, 0.05, 0.25)
    c = place(c, shimmer_, 0.1, 0.25)
    cold = band(pink(0.8, r), 500, 2500) * env_swell(0.8, 0.6, 1.5)
    c = place(c, cold, 0.05, 0.45)
    low = sum(np.sin(2 * np.pi * f * t_axis(0.8)) for f in (523, 784)) * env_swell(0.8, 0.6)
    c = place(c, low, 0.05, 0.12)
    return reverb(c, r, decay=0.8, mix=0.25), dict(peak_at=0.4, kind="one-shot")


def ice_hit():
    r = rng_for(304)
    d = 1.0
    c = silence(d)
    crack = noise_burst(0.2, r, 1500, 9000, 0.02)
    c = place(c, crack, 0, 0.9)
    c = place(c, sub_drop(180, 70, 0.4, 0.08), 0, 0.6)
    # shards: many tiny high modal rings at random times
    for i in range(22):
        t0 = 0.01 + r.uniform(0, 0.45) ** 1.5
        f = r.uniform(2500, 9000)
        g = metal_hit([f, f * 1.52, f * 2.31], 0.25, r, decay=0.05)
        c = place(c, g, t0, r.uniform(0.15, 0.5) * np.exp(-3 * t0))
    tinkle = sparkle(0.8, r, 18, 4000, 11000, 0.12)
    c = place(c, tinkle, 0.1, 0.25)
    return reverb(c, r, decay=0.8, mix=0.22), dict(peak_at=0.0, kind="one-shot")


def zap(dur, rng, f=90, density=1.0):
    t = t_axis(dur)
    buzz = signal.square(2 * np.pi * f * t + 4 * np.sin(2 * np.pi * 37 * t)) * 0.5
    buzz = band(buzz, 300, 6000)
    nz = band(white(dur, rng), 1500, 10000)
    gate = (rng.uniform(0, 1, len(t)) < 0.02 * density).astype(float)
    gate = np.convolve(gate, np.exp(-np.arange(400) / 60), mode="same")
    return (buzz * 0.6 + nz) * np.clip(gate, 0, 1.5)


def lightning_cast():
    r = rng_for(305)
    d = 0.9
    z = zap(0.7, r, 110, 1.2) * env_swell(0.7, 0.75, 1.5)
    rise = osc(glide(300, 2400, 0.7, 1.5), 0.7, "saw")
    rise = band(rise, 500, 5000) * env_swell(0.7, 0.8, 2) ** 1.2
    cr = crackle(0.7, r, 80, 2500, 12000) * env_swell(0.7, 0.75)
    c = place(silence(d), z, 0, 1.0)
    c = place(c, rise, 0, 0.25)
    c = place(c, cr, 0, 0.6)
    return mix((c, 1)), dict(peak_at=0.55, kind="one-shot")


def lightning_hit():
    r = rng_for(306)
    d = 0.9
    crack = noise_burst(0.3, r, 800, 12000, 0.03, attack=0.0003)
    snap = band(white(0.3, r), 2000, 14000) * env_exp(0.3, 0.008)
    z = zap(0.6, r, 80, 1.6) * env_exp(0.6, 0.15)
    th = sub_drop(160, 50, 0.5, 0.1, 2)
    c = place(silence(d), crack, 0, 1.0)
    c = place(c, snap, 0, 0.8)
    c = place(c, z, 0.01, 0.7)
    c = place(c, th, 0, 0.7)
    return reverb(c, r, decay=0.6, mix=0.18), dict(peak_at=0.0, kind="one-shot")


def choir_pad(dur, freqs, rng, attack=0.3):
    t = t_axis(dur)
    y = np.zeros(len(t))
    for f in freqs:
        for det in (-0.006, 0.0, 0.007):
            vib = 1 + 0.004 * np.sin(2 * np.pi * rng.uniform(4.5, 6) * t + rng.uniform(0, 6))
            ph = 2 * np.pi * np.cumsum(f * det * vib) / SR
            y += np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    y = band(y, 200, 6000)
    a = np.clip(t / attack, 0, 1)
    return y * a


def light_cast():
    r = rng_for(307)
    d = 1.2
    pad = choir_pad(0.9, [523, 659, 784, 1046], r, 0.35) * env_swell(0.9, 0.8, 1.2)
    c = place(silence(d), pad, 0, 0.5)
    for i, f in enumerate([2093, 2637, 3136, 4186]):
        c = place(c, bell(f, 0.6, decay=0.25, bright=0.3), 0.25 + i * 0.1, 0.3)
    c = place(c, sparkle(0.9, r, 24, 3500, 10000, 0.12, decay=0.5), 0.2, 0.3)
    riser = band(white(0.8, r), 3000, 12000) * np.linspace(0, 1, n_samples(0.8)) ** 2
    c = place(c, riser, 0.1, 0.15)
    warm = band(pink(0.9, r), 400, 2000) * env_swell(0.9, 0.7)
    c = place(c, warm, 0.0, 0.3)
    lowpad = choir_pad(0.9, [261.6, 392], r, 0.3) * env_swell(0.9, 0.8)
    c = place(c, lowpad, 0.0, 0.25)
    return reverb(c, r, decay=1.2, mix=0.3), dict(peak_at=0.7, kind="one-shot")


def light_hit():
    r = rng_for(308)
    d = 1.2
    burst = band(white(0.3, r), 2000, 12000) * env_exp(0.3, 0.05)
    chord = choir_pad(1.0, [1046, 1318, 1568, 2093], r, 0.01) * env_exp(1.0, 0.35, attack=0.003)
    c = place(silence(d), burst, 0, 0.6)
    c = place(c, chord, 0, 0.35)
    c = place(c, sub_drop(150, 60, 0.5, 0.1), 0, 0.5)
    for i, f in enumerate([2637, 3136, 3951, 4186, 5274]):
        c = place(c, bell(f, 0.8, decay=0.3, bright=0.3), 0.02 + i * 0.05, 0.28)
    c = place(c, sparkle(1.0, r, 30, 4000, 11000), 0.03, 0.3)
    return reverb(c, r, decay=1.3, mix=0.3), dict(peak_at=0.0, kind="one-shot")


def void_cast():
    r = rng_for(309)
    d = 1.1
    # reversed whoosh: swells in then cuts (implosion feel)
    w = reverse(whoosh(0.8, r, 3000, 500, 150, peak=0.15, width=1.6, colour="pink"))
    drone = osc(glide(70, 45, 0.9), 0.9, "saw")
    drone = filt(drone, "low", 300) * env_swell(0.9, 0.8)
    cluster = sum(osc(f * (1 + 0.01 * np.sin(2 * np.pi * 5 * t_axis(0.9))), 0.9) for f in (233, 247, 466)) * env_swell(0.9, 0.8)
    c = place(silence(d), w, 0, 1.0)
    c = place(c, drone, 0.05, 0.6)
    c = place(c, cluster, 0.05, 0.12)
    return reverb(c, r, decay=1.0, mix=0.3), dict(peak_at=0.8, kind="one-shot")


def void_hit():
    r = rng_for(310)
    d = 1.2
    suck = reverse(noise_burst(0.18, r, 200, 4000, 0.06))
    boom = sub_drop(110, 28, 1.0, 0.35, 3.0)
    boom = boom + 0.8 * noise_burst(1.0, r, 150, 1800, 0.12)
    dark = band(pink(0.9, r), 40, 400) * env_exp(0.9, 0.3)
    ring = fm(glide(420, 180, 0.8), 1.41, 4.0, 0.8, index_env=env_exp(0.8, 0.2)) * env_exp(0.8, 0.3)
    tail = reverse(band(white(0.6, r), 300, 3000) * env_exp(0.6, 0.2))
    c = place(silence(d), suck, 0.0, 0.5)
    c = place(c, boom, 0.16, 1.0)
    c = place(c, dark, 0.16, 0.7)
    c = place(c, ring, 0.16, 0.35)
    c = place(c, tail, 0.2, 0.15)
    return reverb(c, r, decay=1.2, mix=0.28), dict(peak_at=0.16, kind="one-shot")


def nature_cast():
    r = rng_for(311)
    d = 1.0
    leaves = band(white(0.8, r), 2500, 9000)
    flutter = 0.5 + 0.5 * np.sin(2 * np.pi * 11 * t_axis(0.8) + 2 * np.sin(2 * np.pi * 3 * t_axis(0.8)))
    leaves *= flutter * env_swell(0.8, 0.55)
    c = place(silence(d), leaves, 0, 0.5)
    # wooden/marimba-like tones: pentatonic
    for i, f in enumerate([587, 659, 880, 988, 1175]):
        tone = (np.sin(2 * np.pi * f * t_axis(0.4)) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t_axis(0.4)) * env_exp(0.4, 0.03)) * env_exp(0.4, 0.12, 0.002)
        c = place(c, tone, 0.08 + i * 0.09, 0.4)
    c = place(c, sparkle(0.7, r, 14, 2500, 7000, 0.1, decay=0.8), 0.2, 0.2)
    low = sum(np.sin(2 * np.pi * f * t_axis(0.8)) for f in (147, 220)) * env_swell(0.8, 0.5)
    c = place(c, low, 0.0, 0.25)
    wind = band(pink(0.8, r), 300, 1500) * env_swell(0.8, 0.5)
    c = place(c, wind, 0.0, 0.35)
    return reverb(c, r, decay=0.7, mix=0.2), dict(peak_at=0.5, kind="one-shot")


def nature_hit():
    r = rng_for(312)
    d = 0.9
    thud = sub_drop(170, 70, 0.5, 0.1, 1.8)
    wood = metal_hit([310, 740, 1230], 0.3, r, decay=0.06)
    burst = band(white(0.5, r), 1500, 8000) * env_exp(0.5, 0.12)
    rustle = crackle(0.6, r, 120, 2000, 9000) * env_exp(0.6, 0.18)
    c = place(silence(d), thud, 0, 0.9)
    c = place(c, wood, 0, 0.5)
    c = place(c, burst, 0, 0.4)
    c = place(c, rustle, 0.03, 0.35)
    for i, f in enumerate([880, 1175, 1318]):
        c = place(c, bell(f, 0.4, decay=0.12, bright=0.3), 0.05 + i * 0.06, 0.18)
    return reverb(c, r, decay=0.6, mix=0.18), dict(peak_at=0.0, kind="one-shot")


# ---------------------------------------------------------------- projectiles
def arrow_release():
    r = rng_for(401)
    d = 0.4
    string = pluck(196, 0.35, r, damp=0.995, bright=0.6)
    string2 = pluck(392, 0.35, r, damp=0.99, bright=0.8)
    twang = band(string + 0.4 * string2, 120, 5000)
    creak = noise_burst(0.05, r, 800, 3000, 0.01)
    c = place(silence(d), twang, 0.005, 1.0)
    c = place(c, creak, 0, 0.3)
    c = place(c, whoosh(0.25, r, 1500, 4000, peak=0.4), 0.02, 0.35)
    return mix((c, 1)), dict(peak_at=0.005, kind="one-shot")


def arrow_whoosh():
    r = rng_for(402)
    d = 0.5
    # doppler-like: pitch rises then falls as it passes
    w = whoosh(0.45, r, 1800, 4500, 2200, peak=0.5, width=1.0)
    whistle = osc(np.concatenate([glide(2400, 3300, 0.22), glide(3300, 2300, 0.23)]), 0.45) * env_swell(0.45, 0.5)
    c = place(silence(d), w, 0, 1.0)
    c = place(c, whistle, 0, 0.12)
    return mix((c, 1)), dict(peak_at=0.22, kind="one-shot")


def arrow_hit():
    r = rng_for(403)
    d = 0.45
    thunk = sub_drop(190, 80, 0.35, 0.06, 1.6)
    wood = metal_hit([420, 910, 1560, 2300], 0.3, r, decay=0.05)
    tip = noise_burst(0.1, r, 2500, 9000, 0.01)
    shaft = pluck(140, 0.3, r, damp=0.985, bright=0.3)
    c = place(silence(d), thunk, 0, 1.0)
    c = place(c, wood, 0, 0.6)
    c = place(c, tip, 0, 0.4)
    c = place(c, shaft, 0.01, 0.25)
    return mix((c, 1)), dict(peak_at=0.0, kind="one-shot")


# ---------------------------------------------------------------- beam
def beam_charge():
    r = rng_for(501)
    d = 1.4
    t = t_axis(1.3)
    rise = detuned_saw(glide(110, 880, 1.3, 1.8), 1.3, 0.015)
    rise = filt(rise, "low", 4000) * (t / 1.3) ** 1.5
    shimmer_r = osc(glide(800, 5000, 1.3, 2), 1.3) * (t / 1.3) ** 2
    air = sweep_band(white(1.3, r), 400, 6000, 1.5) * (t / 1.3) ** 2
    hum = osc(glide(55, 110, 1.3), 1.3) * (t / 1.3)
    c = place(silence(d), rise, 0, 0.6)
    c = place(c, shimmer_r, 0, 0.2)
    c = place(c, air, 0, 0.35)
    c = place(c, hum, 0, 0.5)
    zap_ = noise_burst(0.3, r, 1500, 9000, 0.06)
    c = place(c, zap_, 1.28, 0.5)
    return reverb(c, r, decay=0.6, mix=0.15), dict(peak_at=1.3, kind="one-shot")


def beam_sustain():
    r = rng_for(502)
    L = 2.0
    n = loop_len(L)
    t = np.arange(n) / SR
    def per(f):  # snap to loop-periodic frequency
        return round(f * L) / L
    core = np.zeros(n)
    for det in (-1, 0, 1):
        core += signal.sawtooth(2 * np.pi * (per(220) + det / L * 2) * t)
        core += 0.5 * signal.sawtooth(2 * np.pi * (per(330) + det / L) * t)
    core = cfilt(core, "low", 3500)
    core *= periodic_env_mod(n, 14, 0.25)
    sub = np.sin(2 * np.pi * per(55) * t)
    hiss = periodic_noise(n, r, 2000, 10000) * periodic_env_mod(n, 9, 0.4, 1.0)
    pulse = np.sin(2 * np.pi * per(660) * t + 2 * np.sin(2 * np.pi * per(11) * t)) * periodic_env_mod(n, 6, 0.5)
    y = 0.55 * core / 3 + 0.5 * sub + 0.18 * hiss + 0.15 * pulse
    # circular filtering keeps the loop seamless: filter twice around
    y = np.tile(y, 3)
    y = filt(y, "high", 35)
    y = y[n:2 * n]
    return mix((y, 1)), dict(kind="loop", loop=(0.0, L))


def beam_end():
    r = rng_for(503)
    d = 0.9
    t = t_axis(0.6)
    tail = detuned_saw(glide(440, 90, 0.6, 0.7), 0.6) 
    tail = filt(tail, "low", 3000) * env_exp(0.6, 0.18, 0.004)
    pop = noise_burst(0.2, r, 1000, 8000, 0.03)
    down = osc(glide(3000, 600, 0.5, 0.6), 0.5) * env_exp(0.5, 0.15, 0.004)
    diss = sparkle(0.7, r, 16, 2500, 8000, 0.1)
    c = place(silence(d), pop, 0, 0.5)
    c = place(c, tail, 0, 0.6)
    c = place(c, down, 0, 0.25)
    c = place(c, diss, 0.1, 0.25)
    c = place(c, sub_drop(120, 50, 0.4, 0.1), 0, 0.4)
    return reverb(c, r, decay=0.7, mix=0.2), dict(peak_at=0.0, kind="one-shot")


# ---------------------------------------------------------------- auras
def aura_flame():
    r = rng_for(601)
    L = 3.0
    n = loop_len(L)
    t = np.arange(n) / SR
    roar = periodic_noise(n, r, 60, 900, tilt=0.5) * periodic_env_mod(n, 3, 0.35)
    mid = periodic_noise(n, r, 300, 2500, tilt=0.3) * periodic_env_mod(n, 5, 0.4, 2)
    # crackle: periodic impulse train-ish via wrapped placement
    imp = np.zeros(n)
    for _ in range(int(60 * L)):
        p = r.integers(0, n)
        g = r.uniform(0.2, 1) ** 2
        ln = r.integers(60, 400)
        idx = (p + np.arange(ln)) % n
        imp[idx] += g * np.exp(-np.arange(ln) / (ln / 4)) * r.choice([-1, 1])
    cr = band(np.tile(imp, 3), 1200, 8000)[n:2 * n]
    low = np.sin(2 * np.pi * round(48 * L) / L * t) * periodic_env_mod(n, 2, 0.3)
    y = 0.8 * roar + 0.35 * mid + 0.45 * cr + 0.35 * low
    y = np.tile(y, 3)
    y = filt(y, "high", 35)[n:2 * n]
    return mix((y, 1)), dict(kind="loop", loop=(0.0, L))


def aura_holy():
    r = rng_for(602)
    L = 4.0
    n = loop_len(L)
    t = np.arange(n) / SR
    def per(f):
        return round(f * L) / L
    pad = np.zeros(n)
    chans = []
    for side in (0, 1):
        pad = np.zeros(n)
        for j, (f, cyc) in enumerate(zip([261.6, 329.6, 392.0, 523.3, 784.0], [1, 2, 1, 3, 2])):
            # gentle chorus: one steady voice + one quiet detuned voice (no deep cancellation dips)
            ph = side * (0.8 + 0.5 * j)
            pad += np.sin(2 * np.pi * per(f) * t + ph) * periodic_env_mod(n, cyc, 0.15, side) / 5
            pad += 0.35 * np.sin(2 * np.pi * (per(f) + 1 / L) * t + 1.3 * ph + j) * periodic_env_mod(n, cyc, 0.15, side + 1) / 5
        chans.append(pad)
    shimmer_ = np.zeros(n)
    for f, cyc in zip([2093, 2637, 3136, 4186], [3, 5, 4, 7]):
        shimmer_ += np.sin(2 * np.pi * per(f) * t) * periodic_env_mod(n, cyc, 0.9) ** 3 / 4
    air = periodic_noise(n, r, 5000, 12000) * periodic_env_mod(n, 2, 0.5) * 0.05
    bells = np.zeros(n)
    for i in range(10):
        p = r.integers(0, n)
        f = r.choice([2093, 2637, 3136, 3520, 4186])
        g = bell(f, 0.9, decay=0.3, bright=0.3) * 0.25
        idx = (p + np.arange(len(g))) % n
        np.add.at(bells, idx, g)
    out = []
    for side in (0, 1):
        sh = shimmer_ if side == 0 else np.roll(shimmer_, n // 7)
        y = 0.6 * chans[side] + 0.25 * sh + air + (bells if side == 0 else np.roll(bells, n // 11))
        y = cfilt(y, "high", 40)
        out.append(y)
    return np.stack(out, axis=1), dict(kind="loop", loop=(0.0, L))


def aura_void():
    r = rng_for(603)
    L = 4.0
    n = loop_len(L)
    t = np.arange(n) / SR
    def per(f):
        return round(f * L) / L
    drone = np.zeros(n)
    for f in (55, 82.5, 110, 116.5):
        drone += signal.sawtooth(2 * np.pi * per(f) * t) * 0.25
    drone = cfilt(drone, "low", 700)
    drone *= periodic_env_mod(n, 2, 0.3)
    swirl = periodic_noise(n, r, 200, 3000, tilt=0.4) * periodic_env_mod(n, 3, 0.6, 1.3) ** 2
    rev = periodic_noise(n, r, 1500, 7000) * periodic_env_mod(n, 5, 0.8) ** 4 * 0.15
    sub = np.sin(2 * np.pi * per(36) * t) * 0.4
    y = 0.7 * drone + 0.3 * swirl + rev + sub
    y = np.tile(y, 3)
    y = filt(y, "high", 28)[n:2 * n]
    return mix((y, 1)), dict(kind="loop", loop=(0.0, L))


# ---------------------------------------------------------------- ultimate (Moonfall-style crescent ult, generic)
def ult_charge():
    r = rng_for(701)
    d = 2.4
    T = 2.2
    t = t_axis(T)
    rise = detuned_saw(glide(80, 640, T, 2.0), T, 0.012) 
    rise = filt(rise, "low", 3500) * (t / T) ** 1.6
    riser = sweep_band(white(T, r), 300, 7000, 1.5) * (t / T) ** 2.2
    sub = osc(glide(40, 70, T), T) * (t / T)
    # accelerating pulse ticks
    ticks = silence(T)
    tt = 0.1
    gap = 0.32
    while tt < T - 0.05:
        ticks = place(ticks, bell(1760, 0.15, decay=0.04, bright=0.5), tt, 0.25 * (tt / T + 0.3))
        tt += gap
        gap *= 0.86
    c = place(silence(d), rise, 0, 0.55)
    c = place(c, riser, 0, 0.45)
    c = place(c, sub, 0, 0.5)
    c = place(c, ticks, 0, 1.0)
    # end swell into cut
    return reverb(c, r, decay=0.8, mix=0.18), dict(peak_at=T, kind="one-shot")


def ult_chant_bed():
    r = rng_for(702)
    d = 2.6
    T = 2.4
    # mystic harmonic bed under a future chant: choir-like pad, ritual pulse, shimmer. No voice.
    pad = choir_pad(T, [220, 261.6, 329.6, 440], r, 0.4)
    pad2 = choir_pad(T, [110, 164.8], r, 0.6)
    env = env_swell(T, 0.75, 1.0)
    t = t_axis(T)
    pulse = (0.7 + 0.3 * np.sin(2 * np.pi * 2.0 * t - np.pi / 2))
    drone = osc(55, T, "tri") * env
    bells = silence(T)
    for i, f in enumerate([1318, 1568, 1760, 2093, 1568, 2349]):
        bells = place(bells, bell(f, 0.8, decay=0.3, bright=0.3), 0.2 + i * 0.34, 0.18)
    c = place(silence(d), pad * env * pulse, 0, 0.35)
    c = place(c, pad2 * env, 0, 0.3)
    c = place(c, drone, 0, 0.35)
    c = place(c, bells, 0, 1.0)
    c = place(c, sparkle(T, r, 20, 3000, 8000, 0.15, decay=0.3), 0, 0.15)
    return reverb(c, r, decay=1.6, mix=0.35), dict(peak_at=None, kind="one-shot")


def ult_cutin_sting():
    r = rng_for(703)
    d = 1.6
    # sharp hit + brass-like stab chord + shimmer, reverb tail (short silence feel before release)
    hit = impact_body(0.6, r, 150, 45, 0.15, crack=0.8, crack_band=(1500, 8000), drive=2.5)
    stab = np.zeros(n_samples(1.0))
    for f in (220, 277.2, 329.6, 440, 554.4):
        s = osc(f, 1.0, "saw") + 0.5 * osc(f * 1.006, 1.0, "saw")
        stab += s
    stab = filt(stab, "low", 3000) * env_exp(1.0, 0.25, 0.004)
    sh = shing(0.8, r, 2800, 1.2, 0.25)
    c = place(silence(d), hit, 0, 1.0)
    c = place(c, stab, 0.0, 0.35)
    c = place(c, sh, 0.0, 0.5)
    c = place(c, sparkle(1.0, r, 16, 3500, 9000), 0.05, 0.25)
    return reverb(c, r, decay=1.1, mix=0.3), dict(peak_at=0.0, kind="one-shot")


def ult_release():
    r = rng_for(704)
    d = 2.2
    w = whoosh(0.6, r, 250, 3000, 900, peak=0.7, width=1.8, colour="pink")
    s = shing(1.0, r, 1900, 1.5, 0.35)
    boom = impact_body(1.6, r, 140, 32, 0.45, crack=1.0, crack_band=(700, 5000), drive=3.0)
    beamy = detuned_saw(glide(600, 120, 1.0, 0.6), 1.0) 
    beamy = filt(beamy, "low", 2500) * env_exp(1.0, 0.3)
    crescent = metal_hit([1320, 1980, 2970, 4455, 5940], 1.4, r, decay=0.6)
    c = place(silence(d), w, 0.0, 0.9)
    c = place(c, s, 0.32, 0.9)
    c = place(c, boom, 0.34, 1.0)
    c = place(c, beamy, 0.34, 0.35)
    c = place(c, crescent, 0.35, 0.3)
    c = place(c, sparkle(1.4, r, 40, 3000, 10000), 0.36, 0.3)
    return reverb(c, r, decay=1.4, mix=0.28), dict(peak_at=0.34, kind="one-shot")


def ult_aftermath():
    r = rng_for(705)
    d = 2.6
    rumble = band(pink(2.2, r), 30, 250) * env_exp(2.2, 0.7, 0.05)
    debris = crackle(2.2, r, 35, 800, 6000) * env_exp(2.2, 0.6)
    ring = metal_hit([1760, 2640, 3520], 2.0, r, decay=0.9) * 0.3
    wind = band(pink(2.2, r), 300, 1500) * env_exp(2.2, 0.8, 0.2)
    c = place(silence(d), rumble, 0, 0.8)
    c = place(c, debris, 0.05, 0.3)
    c = place(c, ring, 0, 0.3)
    c = place(c, wind, 0, 0.3)
    c = place(c, sparkle(2.2, r, 22, 3000, 9000, 0.15, decay=1.5), 0.1, 0.2)
    return reverb(c, r, decay=1.6, mix=0.3), dict(peak_at=0.0, kind="one-shot")


ULT_TIMELINE = [  # (stem, start seconds)
    ("charge", 0.0),
    ("chant-bed", 0.2),
    ("cutin-sting", 2.5),
    ("release", 3.75),
    ("aftermath", 5.55),
]


def ult_full_mix():
    stems = {"charge": ult_charge()[0], "chant-bed": ult_chant_bed()[0], "cutin-sting": ult_cutin_sting()[0],
             "release": ult_release()[0], "aftermath": ult_aftermath()[0]}
    gains = {"charge": 0.8, "chant-bed": 0.55, "cutin-sting": 0.9, "release": 1.0, "aftermath": 0.75}
    total = 8.2
    c = np.zeros((n_samples(total), 2))
    for name, st in ULT_TIMELINE:
        x = to_stereo(stems[name])
        p = n_samples(st)
        m = min(len(x), len(c) - p)
        c[p:p + m] += gains[name] * x[:m]
    # short dip/silence before release for the anime "held breath"
    a, b = n_samples(3.6), n_samples(3.75)
    c[a:b] *= np.linspace(1, 0.25, b - a)[:, None]
    return c, dict(peak_at=3.75 + 0.34, kind="one-shot")


# ---------------------------------------------------------------- UI / gacha
def ui_summon_portal():
    r = rng_for(801)
    d = 2.6
    T = 1.8
    t = t_axis(T)
    swirl = sweep_band(pink(T, r), 200, 3500, 1.6) * (t / T) ** 1.5
    rise = osc(glide(220, 1320, T, 1.6), T) * (t / T) ** 1.5
    pad = choir_pad(T, [330, 415, 494], r, 0.6) * (t / T)
    c = place(silence(d), swirl, 0, 0.7)
    c = place(c, rise, 0, 0.2)
    c = place(c, pad, 0, 0.25)
    # portal open burst
    c = place(c, noise_burst(0.5, r, 800, 8000, 0.12), T, 0.5)
    c = place(c, sub_drop(120, 50, 0.6, 0.15), T, 0.5)
    for i, f in enumerate([1568, 2093, 2637, 3136]):
        c = place(c, bell(f, 0.7, decay=0.3, bright=0.4), T + i * 0.05, 0.3)
    c = place(c, sparkle(0.8, r, 24, 3000, 10000), T, 0.3)
    return reverb(c, r, decay=1.2, mix=0.28), dict(peak_at=T, kind="one-shot")


def _arp(c, freqs, start, step, gain, decay=0.3, length=0.8, bright=0.4):
    for i, f in enumerate(freqs):
        c = place(c, bell(f, length, decay=decay, bright=bright), start + i * step, gain)
    return c


def reveal_spark():
    r = rng_for(802)
    d = 1.0
    c = silence(d)
    c = place(c, noise_burst(0.1, r, 3000, 9000, 0.02), 0, 0.3)
    c = _arp(c, [1318, 1760], 0.0, 0.09, 0.6, decay=0.2, length=0.6)
    return reverb(c, r, decay=0.6, mix=0.2), dict(peak_at=0.0, kind="one-shot")


def reveal_blaze():
    r = rng_for(803)
    d = 1.5
    c = silence(d)
    c = place(c, noise_burst(0.15, r, 2000, 9000, 0.03), 0, 0.35)
    c = place(c, sub_drop(160, 80, 0.3, 0.08), 0, 0.35)
    c = _arp(c, [1046, 1318, 1568, 2093], 0.0, 0.08, 0.55, decay=0.3, length=0.9)
    c = place(c, sparkle(1.0, r, 14, 3000, 9000), 0.1, 0.25)
    return reverb(c, r, decay=0.9, mix=0.25), dict(peak_at=0.0, kind="one-shot")


def reveal_nova():
    r = rng_for(804)
    d = 2.2
    c = silence(d)
    c = place(c, whoosh(0.35, r, 500, 4000, peak=0.8), 0.0, 0.4)
    c = place(c, impact_body(0.6, r, 150, 60, 0.12, crack=0.6), 0.3, 0.6)
    c = _arp(c, [784, 988, 1175, 1568, 1976, 2349], 0.3, 0.07, 0.5, decay=0.45, length=1.2)
    chord = choir_pad(1.6, [784, 988, 1175, 1568], r, 0.02) * env_exp(1.6, 0.6, 0.01)
    c = place(c, chord, 0.32, 0.18)
    c = place(c, sparkle(1.6, r, 30, 3000, 11000), 0.35, 0.3)
    return reverb(c, r, decay=1.3, mix=0.3), dict(peak_at=0.3, kind="one-shot")


def reveal_eclipse():
    r = rng_for(805)
    d = 3.4
    c = silence(d)
    # dark swell, drop to silence-ish, then radiant burst + choir + bells
    dark = choir_pad(0.9, [110, 116.5, 220], r, 0.5) * env_swell(0.9, 0.85)
    c = place(c, dark, 0, 0.3)
    c = place(c, reverse(band(white(0.9, r), 300, 5000) * env_exp(0.9, 0.3)), 0.0, 0.35)
    T = 0.95
    c = place(c, impact_body(1.2, r, 130, 35, 0.35, crack=0.9, crack_band=(800, 6000), drive=3), T, 0.9)
    c = place(c, shing(1.0, r, 2400, 1.2, 0.4), T, 0.5)
    chord = choir_pad(2.2, [220, 261.6, 329.6, 440, 523.3, 659.3], r, 0.03) * env_exp(2.2, 0.9, 0.01)
    c = place(c, chord, T, 0.3)
    c = _arp(c, [1046, 1318, 1568, 2093, 2637, 3136, 4186], T + 0.05, 0.06, 0.4, decay=0.6, length=1.6, bright=0.3)
    c = place(c, sparkle(2.2, r, 50, 3000, 12000, decay=1.2), T + 0.05, 0.35)
    return reverb(c, r, decay=2.0, mix=0.35), dict(peak_at=T, kind="one-shot")


# ---------------------------------------------------------------- registry
SOUNDS = {
    "magic/fire-cast": (fire_cast, "elemental", "Fire spell cast: ignition, roar and flame whoosh"),
    "magic/fire-hit": (fire_hit, "elemental", "Fire spell hit: explosion boom with crackle"),
    "magic/ice-cast": (ice_cast, "elemental", "Ice spell cast: rising crystalline chimes and frost hiss"),
    "magic/ice-hit": (ice_hit, "elemental", "Ice spell hit: crack and shattering shards"),
    "magic/lightning-cast": (lightning_cast, "elemental", "Lightning spell cast: crackling electric charge-up"),
    "magic/lightning-hit": (lightning_hit, "elemental", "Lightning spell hit: sharp thunder crack and zap"),
    "magic/light-cast": (light_cast, "elemental", "Light spell cast: choir-like swell, chimes and sparkle"),
    "magic/light-hit": (light_hit, "elemental", "Light spell hit: bright burst, radiant chord and chimes"),
    "magic/void-cast": (void_cast, "elemental", "Void spell cast: reversed whoosh into a dark drone"),
    "magic/void-hit": (void_hit, "elemental", "Void spell hit: inward suck then deep implosion boom"),
    "magic/nature-cast": (nature_cast, "elemental", "Nature spell cast: leaf flutter and wooden pentatonic tones"),
    "magic/nature-hit": (nature_hit, "elemental", "Nature spell hit: woody thud, leaf burst and chimes"),
    "projectiles/arrow-release": (arrow_release, "projectile", "Bowstring release twang with a short launch whoosh"),
    "projectiles/arrow-whoosh": (arrow_whoosh, "projectile", "Arrow flight whoosh with doppler-like pitch pass"),
    "projectiles/arrow-hit": (arrow_hit, "projectile", "Arrow impact thunk into the target"),
    "beams/beam-charge": (beam_charge, "beam", "Beam charge-up riser"),
    "beams/beam-sustain": (beam_sustain, "beam", "Seamless looping beam sustain"),
    "beams/beam-end": (beam_end, "beam", "Beam cutoff and dissipation"),
    "auras/aura-flame": (aura_flame, "aura", "Seamless looping flame aura: roar, crackle and low rumble"),
    "auras/aura-holy": (aura_holy, "aura", "Seamless looping holy/buff aura: warm pad, shimmer and bells"),
    "auras/aura-void": (aura_void, "aura", "Seamless looping void/dark aura: detuned drone and swirl"),
    "ults/crescent-ultimate/charge": (ult_charge, "ultimate", "Ultimate charge-up with accelerating ticks"),
    "ults/crescent-ultimate/chant-bed": (ult_chant_bed, "ultimate", "Musical bed under a chanted spell call (no voice)"),
    "ults/crescent-ultimate/cutin-sting": (ult_cutin_sting, "ultimate", "Cut-in sting: hit, brass-like stab and shimmer"),
    "ults/crescent-ultimate/release": (ult_release, "ultimate", "Ultimate release: huge crescent slash and boom"),
    "ults/crescent-ultimate/aftermath": (ult_aftermath, "ultimate", "Aftermath rumble, debris and fading ring"),
    "ults/crescent-ultimate/full-mix": (ult_full_mix, "ultimate", "Full ultimate sequence mix of all stems"),
    "ui/summon-portal": (ui_summon_portal, "ui", "Gacha summon: swirling portal charge and opening burst"),
    "ui/reveal-spark": (reveal_spark, "ui", "Rarity reveal sting: Spark (lowest)"),
    "ui/reveal-blaze": (reveal_blaze, "ui", "Rarity reveal sting: Blaze"),
    "ui/reveal-nova": (reveal_nova, "ui", "Rarity reveal sting: Nova"),
    "ui/reveal-eclipse": (reveal_eclipse, "ui", "Rarity reveal sting: Eclipse (highest)"),
}


# ---------------------------------------------------------------- mastering
def trim(x, thresh_db=-60, keep_pre=0.002):
    mono = np.abs(x).max(axis=1)
    pk = mono.max()
    idx = np.where(mono > pk * 10 ** (thresh_db / 20))[0]
    if len(idx) == 0:
        return x
    s = max(idx[0] - n_samples(keep_pre), 0)
    e = min(idx[-1] + n_samples(0.01), len(x))
    return x[s:e]


def fades(x, fin=0.005, fout=0.04):
    x = x.copy()
    a, b = min(n_samples(fin), len(x)), min(n_samples(fout), len(x))
    x[:a] *= np.linspace(0, 1, a)[:, None]
    x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x


def true_peak_db(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    tp = None
    for line in out.splitlines():
        if "Peak:" in line:
            try:
                tp = float(line.split("Peak:")[1].split("dBFS")[0])
            except ValueError:
                pass
    return tp


def true_peak_lin(x):
    return float(np.max(np.abs(resample_poly(x, 4, 1, axis=0))))


def loudness(x, meter):
    src = x if len(x) >= n_samples(0.45) else np.tile(x, (int(np.ceil(n_samples(0.6) / len(x))), 1))
    return float(meter.integrated_loudness(src))


def master(x, loop, target_lufs):
    x = to_stereo(np.asarray(x, dtype=float))
    if loop:
        n = len(x)
        xx = np.concatenate([x, x, x])  # circular filtering keeps the loop seam continuous
        x = np.stack([filt(xx[:, c], "high", 28) for c in range(2)], axis=1)[n:2 * n]
    else:
        x = trim(x)
        x = filt(x, "high", 30)
        x = fades(x)
    meter = pyln.Meter(SR)
    limit = 10 ** (-1.2 / 20)
    # 1) bring true peak under the ceiling with gentle peak-only saturation if the crest factor demands it
    for _ in range(6):
        x = x * 10 ** ((target_lufs - loudness(x, meter)) / 20)
        tp = true_peak_lin(x)
        if tp <= limit:
            break
        drive = tp / limit
        x = np.tanh(x * drive ** 0.5 / limit) * limit / np.tanh(drive ** 0.5) if drive < 4 else x / drive * limit
        tp = true_peak_lin(x)
        if tp > limit:
            x *= limit / tp
    x = x * 10 ** ((target_lufs - loudness(x, meter)) / 20)
    tp = true_peak_lin(x)
    if tp > limit:
        x *= limit / tp
    return x



def write_sound(path, x):
    os.makedirs(path, exist_ok=True)
    wav = os.path.join(path, "sound.wav")
    wavfile.write(wav, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "6", os.path.join(path, "sound.ogg")], check=True)
    return wav


def build(key):
    fn, cat, desc = SOUNDS[key]
    x, info = fn()
    loop = info.get("kind") == "loop"
    target = -18.0 if cat == "ui" else (-16.0 if loop else -14.0)
    x = master(x, loop, target)
    folder = os.path.join(ROOT, key)
    wav = write_sound(folder, x)
    meter = pyln.Meter(SR)
    src = x if len(x) >= n_samples(0.45) else np.tile(x, (int(np.ceil(n_samples(0.6) / len(x))), 1))
    lufs = float(meter.integrated_loudness(src))
    dur = len(x) / SR
    tp = true_peak_db(wav)
    meta = {
        "name": key.split("/")[-1] if not key.startswith("ults/") else "/".join(key.split("/")[1:]),
        "category": cat,
        "description": desc,
        "sprite": None,
        "sprite_note": "Library sound with no matching sprite in Veilforge-Attacks yet; timing is free and will be resynced if a sprite is added.",
        "duration_s": round(dur, 3),
        "sample_rate": SR,
        "channels": 2,
        "type": "loop" if loop else "one-shot",
        "peak_at_s": info.get("peak_at"),
        "loudness_lufs": round(lufs, 2),
        "true_peak_dbtp": tp,
        "source": "Procedural synthesis (numpy/scipy) by Echo SFX; no recorded samples",
        "license": "Original procedural work, no third-party material",
        "generator": "tools/build_core.py::" + fn.__name__,
    }
    if loop:
        meta["loop_start_s"], meta["loop_end_s"] = info["loop"]
    if key.endswith("full-mix"):
        meta["timeline"] = [{"stem": s, "start_s": t} for s, t in ULT_TIMELINE]
    with open(os.path.join(folder, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    return key, dur, lufs, tp


if __name__ == "__main__":
    keys = sys.argv[1:] or list(SOUNDS)
    for k in keys:
        if k.endswith("/"):
            ks = [s for s in SOUNDS if s.startswith(k)]
        else:
            ks = [k]
        for kk in ks:
            print("%-40s dur=%.2fs lufs=%.1f tp=%s" % build(kk))
