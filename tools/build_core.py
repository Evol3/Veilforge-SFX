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
    """Blade edge: short, softer metallic bite blended with an airy swish (toned down after the 'coin' feedback)."""
    d = decay * 0.55
    e = env_exp(dur, d, attack=0.001)
    y = 0.55 * fm(base, 1.414, 1.4 * bright, dur, index_env=env_exp(dur, d * 0.5)) * e
    y += 0.2 * fm(base * 1.5, 2.0, 0.7 * bright, dur, index_env=env_exp(dur, d * 0.4)) * env_exp(dur, d * 0.6)
    y = filt(y, "low", 6500)
    y += 0.9 * noise_burst(dur, rng, 1800, 7500, d * 0.9)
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
    b = b + 0.9 * noise_burst(d, r, 250, 2500, 0.09) + 0.3 * wood_thunk(d, r, 150, 0.05)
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
    c = place(silence(d), b, 0)
    c = place(c, b + 0.6 * noise_burst(0.9, r, 200, 2200, 0.1), 0.0, 0.4)
    c = place(c, crystal_touch(4200, 0.08, decay=0.018), 0.0, 0.18)  # one short glint
    c = place(c, rubble(0.7, r, 16, 150, 1400, 0.04), 0.05, 0.3)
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
    """Flame spell hit (frequent): a tight 'fwump-snap' flare with a bright sizzle spatter, deliberately smaller and
    brighter than the Crimson Nova burst (which owns the big rolling roar)."""
    r = rng_for(302)
    d = 0.85
    c = silence(d)
    c = place(c, impact_body(0.5, r, 170, 70, 0.12, crack=1.0, crack_band=(1200, 6000), drive=2.0), 0, 0.8)
    c = place(c, band(pink(0.35, r), 250, 2200) * env_exp(0.35, 0.07, 0.002), 0, 0.9)
    c = place(c, band(white(0.12, r), 2500, 9000) * env_exp(0.12, 0.02, 0.0005), 0, 0.5)
    c = place(c, sub_drop(110, 60, 0.18, 0.05), 0, 0.3)
    c = place(c, crackle(0.7, r, 160, 2500, 10000) * env_exp(0.7, 0.18), 0.03, 0.55)
    c = place(c, band(white(0.6, r), 3000, 9000) * env_exp(0.6, 0.2, 0.02), 0.05, 0.12)
    return reverb(c, r, decay=0.6, mix=0.15), dict(peak_at=0.0, kind="one-shot")


def ice_cast():
    r = rng_for(303)
    d = 1.0
    c = silence(d)
    # frost crackle and cold air building, with a subtle crystal touch
    for i in range(9):
        c = place(c, ice_crunch(0.12, r, 0.012), 0.05 + i * 0.06 + r.uniform(0, 0.02), 0.12 + 0.03 * i)
    for i, f in enumerate([2093, 2637, 3136]):
        c = place(c, crystal_touch(f, 0.2, decay=0.045), 0.2 + i * 0.12, 0.1)
    frost = band(white(0.8, r), 4000, 12000) * env_swell(0.8, 0.7, 2.0)
    c = place(c, frost, 0.05, 0.3)
    c = place(c, air_shimmer(0.8, r, 2000, 6000, 5) * env_swell(0.8, 0.6), 0.1, 0.12)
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
    # shards: brittle ice crunch scatter (noise), plus a faint crystal touch
    c = place(c, ice_crunch(0.3, r, 0.05), 0.0, 0.6)
    for i in range(20):
        t0 = 0.01 + r.uniform(0, 0.45) ** 1.5
        g = ice_crunch(0.08, r, rng_tau := r.uniform(0.006, 0.018))
        c = place(c, g, t0, r.uniform(0.15, 0.5) * np.exp(-3 * t0))
    for i, f in enumerate([2637, 3520]):
        c = place(c, crystal_touch(f, 0.2, decay=0.04), 0.03 + i * 0.09, 0.08)
    c = place(c, band(pink(0.8, r), 300, 2000) * env_exp(0.8, 0.2), 0.0, 0.3)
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
    c = place(c, air_shimmer(0.9, r, 2500, 7000, 6) * env_swell(0.9, 0.75), 0.1, 0.14)
    riser = band(white(0.8, r), 3000, 12000) * np.linspace(0, 1, n_samples(0.8)) ** 2
    c = place(c, riser, 0.1, 0.15)
    warm = band(pink(0.9, r), 400, 2000) * env_swell(0.9, 0.7)
    c = place(c, warm, 0.0, 0.3)
    lowpad = choir_pad(0.9, [261.6, 392], r, 0.3) * env_swell(0.9, 0.8)
    c = place(c, lowpad, 0.0, 0.25)
    return reverb(c, r, decay=1.2, mix=0.3), dict(peak_at=0.7, kind="one-shot")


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


def nature_cast():
    r = rng_for(311)
    d = 1.0
    leaves = band(white(0.8, r), 2500, 9000)
    flutter = 0.5 + 0.5 * np.sin(2 * np.pi * 11 * t_axis(0.8) + 2 * np.sin(2 * np.pi * 3 * t_axis(0.8)))
    leaves *= flutter * env_swell(0.8, 0.55)
    c = place(silence(d), leaves, 0, 0.9)
    # vine creaks and leaf rustle instead of pitched tones
    for i in range(3):
        c = place(c, creak(0.22, r, 150 + 30 * i, 280 + 40 * i), 0.08 + i * 0.16, 0.25)
    c = place(c, crackle(0.7, r, 80, 2500, 9000) * env_swell(0.7, 0.6), 0.15, 0.4)
    for i in range(4):  # growing leafy rustle grains and twig creaks through the swell (batch-02)
        at = 0.05 + i * 0.17
        c = place(c, cloth_flutter(0.2, r, 26 + 4 * i, 2500, 9000) * env_swell(0.2, 0.8), at, 0.25 + 0.12 * i)
        c = place(c, creak(0.16, r, 320 + 40 * i, 520 + 50 * i), at + 0.07, 0.18 + 0.06 * i)
    low = sum(np.sin(2 * np.pi * f * t_axis(0.8)) for f in (147, 220)) * env_swell(0.8, 0.5)
    c = place(c, low, 0.0, 0.08)
    wind = band(pink(0.8, r), 400, 2000) * env_swell(0.8, 0.5)
    c = place(c, wind, 0.0, 0.3)
    c = filt(c, "high", 120)
    return reverb(c, r, decay=0.7, mix=0.2), dict(peak_at=0.5, kind="one-shot")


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
    # handoff (batch-02): carry the beam body through to the end at the sustain's level instead of a zap + fade
    body = detuned_saw(np.full(n_samples(0.14), 880.0), 0.14, 0.015)
    body = filt(body, "low", 3500) * periodic_env_mod(n_samples(0.14), 2, 0.25)
    c = place(c, body, 1.27, 0.9)
    c = place(c, osc(np.full(n_samples(0.14), 110.0), 0.14), 1.27, 0.5)
    c = place(c, band(white(0.14, r), 2000, 9000), 1.27, 0.15)
    return reverb(c, r, decay=0.6, mix=0.15), dict(peak_at=1.3, kind="one-shot", no_tail_fade=True)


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
    y = 0.8 * core / 3 + 0.1 * sub + 0.18 * hiss + 0.15 * pulse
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
    diss = air_shimmer(0.7, r, 2000, 7000, 9) * env_exp(0.7, 0.2, 0.01)
    c = place(silence(d), pop, 0, 0.2)
    c = place(c, tail, 0, 0.6)
    c = place(c, down, 0, 0.25)
    c = place(c, diss, 0.1, 0.25)
    c = place(c, sub_drop(120, 50, 0.4, 0.1), 0, 0.15)
    # handoff (batch-02): the outro starts from the sustain's body at the sustain's level
    lead = detuned_saw(np.full(n_samples(0.08), 220.0), 0.08, 0.015)
    c = place(c, filt(lead, "low", 3500), 0.0, 0.5)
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
        ticks = place(ticks, warm_tick(0.12, r, 700), tt, 0.25 * (tt / T + 0.3))
        tt += gap
        gap *= 0.86
    c = place(silence(d), rise, 0, 0.55)
    c = place(c, riser, 0, 0.45)
    c = place(c, sub, 0, 0.5)
    c = place(c, ticks, 0, 1.0)
    # end swell into cut
    return reverb(c, r, decay=0.8, mix=0.18), dict(peak_at=T, kind="one-shot")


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
    c = place(silence(d), hit, 0, 1.0)
    c = place(c, stab, 0.0, 0.45)
    c = place(c, air_tail(0.6, r, 1500, 6000, 0.12), 0.0, 0.3)
    c = place(c, sub_drop(120, 40, 0.6, 0.18, 2.5), 0.0, 0.4)
    return reverb(c, r, decay=1.1, mix=0.3), dict(peak_at=0.0, kind="one-shot")


ULT_TIMELINE = [  # (stem, start seconds)
    ("charge", 0.0),
    ("chant-bed", 0.2),
    ("cutin-sting", 2.5),
    ("release", 3.75),
    ("aftermath", 5.55),
]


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
    chord = choir_pad(0.8, [784, 988, 1175, 1568], r, 0.01) * env_exp(0.8, 0.35, attack=0.006)
    c = place(c, chord, T, 0.35)
    for i, f in enumerate([784, 988, 1175]):
        c = place(c, soft_note(f, 0.6, decay=0.22), T + i * 0.06, 0.25)
    c = place(c, air_shimmer(0.8, r, 2500, 7000, 6) * env_exp(0.8, 0.25, 0.01), T, 0.1)
    return reverb(c, r, decay=1.2, mix=0.28), dict(peak_at=T, kind="one-shot")


def _arp(c, freqs, start, step, gain, decay=0.3, length=0.8, bright=0.4):
    for i, f in enumerate(freqs):
        c = place(c, soft_note(f, length, decay=decay), start + i * step, gain)
    return c


# ---------------------------------------------------------------- registry
# ---------------------------------------------------------------- phase-3 recipes (study/03-06)

def light_hit():
    r = rng_for(308)
    d = 1.1
    burst = band(white(0.3, r), 1500, 9000) * env_exp(0.3, 0.04)
    chord = formant_choir(0.9, [261.6, 329.6, 392.0], r, "ah", 0.004) * env_exp(0.9, 0.3, attack=0.003)
    warm = band(pink(0.6, r), 400, 2500) * env_exp(0.6, 0.12, 0.002)
    c = place(silence(d), burst, 0, 0.5)
    c = place(c, chord, 0, 0.9)
    c = place(c, warm, 0, 0.45)
    c = place(c, sub_drop(160, 80, 0.3, 0.06), 0, 0.15)
    c = place(c, air_shimmer(0.8, r, 2500, 7000, 7) * env_exp(0.8, 0.25, 0.01), 0.02, 0.12)
    return reverb(c, r, decay=1.2, mix=0.28), dict(peak_at=0.0, kind="one-shot")


def void_hit():
    """Transient at 0 (fixes the late 0.16 s hit). Tear + boom on the hit, inward suck after it, no stray late peak."""
    r = rng_for(310)
    d = 1.1
    tear = band(white(0.12, r), 500, 3500) * env_exp(0.12, 0.022, 0.0005)
    boom = sub_drop(110, 32, 0.9, 0.28, 3.0) + 0.7 * noise_burst(0.9, r, 150, 1500, 0.09)
    rip = growl(0.55, 75, 46, r, rough=34, formant=(300, 1000)) * env_exp(0.55, 0.14, 0.002)
    suck = reverse(band(white(0.3, r), 300, 2500) * env_exp(0.3, 0.12)) * np.linspace(1, 0.4, n_samples(0.3))
    dark = band(pink(0.9, r), 50, 400) * env_exp(0.9, 0.25)
    c = place(silence(d), tear, 0, 0.8)
    c = place(c, boom, 0, 1.0)
    c = place(c, rip, 0.004, 0.7)
    c = place(c, dark, 0, 0.45)
    c = place(c, suck, 0.12, 0.18)
    return reverb(c, r, decay=1.1, mix=0.25), dict(peak_at=0.0, kind="one-shot")


def nature_hit():
    r = rng_for(312)
    d = 0.8
    knock = wood_thunk(0.4, r, 240, 0.04)
    crack = band(white(0.08, r), 900, 5000) * env_exp(0.08, 0.012, 0.0005)
    leaves = cloth_flutter(0.6, r, 30, 1200, 6500) * env_exp(0.6, 0.18, 0.005)
    earth = sub_drop(130, 60, 0.35, 0.07, 1.4) + 0.6 * noise_burst(0.35, r, 120, 700, 0.05)
    knock = wood_thunk(0.4, r, 420, 0.035) + 0.6 * pad_to(wood_thunk(0.3, r, 680, 0.02), n_samples(0.4))  # woody body 300-800 Hz
    snap = band(white(0.05, r), 1500, 7000) * env_exp(0.05, 0.006, 0.0003)
    leaves = cloth_flutter(0.6, r, 34, 3000, 9000) * env_exp(0.6, 0.16, 0.003)
    c = place(silence(d), knock, 0, 1.0)
    c = place(c, crack, 0, 0.7)
    c = place(c, snap, 0.0, 0.6)
    c = place(c, snap * 0.7, 0.035, 0.5)
    c = place(c, earth, 0, 0.12)
    c = place(c, leaves, 0.01, 0.8)
    c = place(c, rubble(0.3, r, 12, 1500, 6000, 0.012), 0.02, 0.35)  # twig/leaf scatter
    c = place(c, creak(0.3, r, 420, 300) * env_exp(0.3, 0.1), 0.05, 0.3)
    c = filt(c, "high", 110)
    return reverb(c, r, decay=0.7, mix=0.18), dict(peak_at=0.0, kind="one-shot")


def arrow_hit():
    """Arrowhead bites wood/flesh: short tip crack, dull wooden knock, small thud. No pitched shaft ring."""
    r = rng_for(403)
    d = 0.32
    tip = band(white(0.06, r), 1500, 6000) * env_exp(0.06, 0.008, 0.0003)
    knock = band(white(0.2, r), 350, 2200) * env_exp(0.2, 0.03, 0.0005)
    wood = wood_thunk(0.2, r, 300, 0.022)
    thud = sub_drop(170, 90, 0.18, 0.04, 1.3)
    c = place(silence(d), tip, 0, 0.6)
    c = place(c, knock, 0, 0.7)
    c = place(c, wood, 0, 0.5)
    c = place(c, thud, 0, 0.35)
    c = place(c, cloth_flutter(0.12, r, 45, 600, 3000) * env_exp(0.12, 0.04), 0.01, 0.12)  # fletching shiver
    return mix((c, 1)), dict(peak_at=0.0, kind="one-shot")


def tide_cast():
    r = rng_for(314)
    d = 1.0
    surge = wave_surge(0.9, r, 150, 1400, 900, peak=0.85)
    swirl = bubbles(0.85, r, 22, 250, 900, spread=0.8, decay=-1.0)
    low = band(pink(0.9, r), 70, 300) * env_swell(0.9, 0.85)
    c = place(silence(d), surge, 0, 1.0)
    c = place(c, swirl, 0.0, 0.3)
    c = place(c, low, 0, 0.35)
    c = place(c, splash(0.22, r, 0.05), 0.78, 0.35)
    return reverb(c, r, decay=0.8, mix=0.2), dict(peak_at=0.8, kind="one-shot")


def tide_hit():
    r = rng_for(315)
    d = 1.0
    crash = splash(0.9, r, 0.15, 300, 7000)
    thump = sub_drop(130, 55, 0.45, 0.09, 1.8)
    body = band(pink(0.9, r), 150, 1400) * env_exp(0.9, 0.22, 0.003)
    drops = bubbles(0.8, r, 26, 400, 1800, spread=0.6, decay=2.5)
    c = place(silence(d), crash, 0, 1.0)
    c = place(c, thump, 0, 0.45)
    c = place(c, body, 0, 0.6)
    c = place(c, drops, 0.08, 0.3)
    return reverb(c, r, decay=0.8, mix=0.2), dict(peak_at=0.0, kind="one-shot")


def aura_tide():
    r = rng_for(604)
    L = 4.0
    n = loop_len(L)
    t = np.arange(n) / SR
    waves = periodic_noise(n, r, 120, 1400, tilt=0.4) * periodic_env_mod(n, 2, 0.55)
    hiss = periodic_noise(n, r, 1500, 6000, tilt=0.2) * periodic_env_mod(n, 2, 0.6, 0.6)
    low = periodic_noise(n, r, 60, 250, tilt=0.5) * periodic_env_mod(n, 2, 0.4, 0.3)
    bub = np.zeros(n)
    for _ in range(int(12 * L)):
        p = int(r.integers(0, n))
        b = bubble(r.uniform(300, 1100), 0.1, r.uniform(0.008, 0.025), r.uniform(0.3, 0.8)) * r.uniform(0.2, 1)
        bub[(p + np.arange(len(b))) % n] += b
    y = 0.75 * waves + 0.18 * hiss + 0.25 * bub + 0.35 * low
    y = cfilt(y, "high", 40)
    R = rng_for(6041)
    edges = {"intro": (lambda dur: wave_surge(dur, R, 150, 1200, 700, peak=0.9) * 0.8, 0.7),
             "outro": (lambda dur: wave_surge(dur, R, 900, 300, 150, peak=0.12) * 0.5 + 0.2 * bubbles(dur, R, 10, 300, 900, decay=3), 0.8)}
    return mix((y, 1)), dict(kind="loop", loop=(0.0, L), edges=edges)


def aura_holy():
    """Mono-safe holy loop: the warm pad is identical in both channels; only a quiet air layer is decorrelated."""
    r = rng_for(602)
    L = 4.0
    n = loop_len(L)
    t = np.arange(n) / SR
    per = lambda f: round(f * L) / L
    pad = np.zeros(n)
    for f, g in ((220, 1.0), (277.2, 0.6), (329.6, 0.7), (440, 0.45)):
        for h, hg in ((1, 1.0), (2, 0.35), (3, 0.15)):
            pad += g * hg * np.sin(2 * np.pi * per(f * h) * t + f)
    pad *= periodic_env_mod(n, 2, 0.25)
    pad = cfilt(pad, "low", 2500)
    breath = periodic_noise(n, r, 400, 2000, tilt=0.3) * periodic_env_mod(n, 4, 0.5)
    airL = periodic_noise(n, r, 2500, 7000) * periodic_env_mod(n, 3, 0.5)
    airR = periodic_noise(n, r, 2500, 7000) * periodic_env_mod(n, 3, 0.5, 1.5)
    core = 0.6 * pad / 3 + 0.25 * breath
    y = np.stack([core + 0.06 * airL, core + 0.06 * airR], axis=1)
    R = rng_for(6021)
    edges = {"intro": (lambda dur: formant_choir(dur, [220, 329.6], R, "oo", dur * 0.7) * env_swell(dur, 0.95, 1.5) + 0.3 * band(white(dur, R), 1500, 6000) * env_swell(dur, 0.9), 0.8),
             "outro": (lambda dur: band(pink(dur, R), 400, 3000) * env_exp(dur, 0.2, 0.01) * 0.6, 0.8)}
    return y, dict(kind="loop", loop=(0.0, L), edges=edges)


def ult_chant_bed():
    """Mid-range, voice-like choir bed (no voice) so it survives phone speakers; low drone kept small."""
    r = rng_for(702)
    d = 2.6
    T = 2.4
    env = env_swell(T, 0.75, 1.0)
    t = t_axis(T)
    pulse = 0.75 + 0.25 * np.sin(2 * np.pi * 2.0 * t - np.pi / 2)
    choir = formant_choir(T, [220, 261.6, 329.6], r, "ah", 0.5)
    low = formant_choir(T, [110, 164.8], r, "oo", 0.6)
    drone = osc(55, T, "tri") * env
    c = place(silence(d), choir * env * pulse, 0, 1.0)
    c = place(c, low * env, 0, 0.6)
    c = place(c, drone, 0, 0.06)
    for k in range(5):
        c = place(c, drum(0.4, 95, 62, 0.1, r, 0.5), 0.3 + 0.45 * k, 0.12 + 0.03 * k)
    c = place(c, air_shimmer(T, r, 2000, 6000, 4) * env, 0, 0.05)
    return reverb(c, r, decay=1.6, mix=0.3), dict(peak_at=None, kind="one-shot")


def ult_release():
    """Crescent release: descending moon-blade sweep, one blade shing, minor choir stab, deep boom. Identity is the
    choir stab and descending crescent tone, not a fire-like noise body."""
    r = rng_for(704)
    d = 2.3
    hit = 0.34
    sweep = whoosh(0.45, r, 3500, 500, peak=0.85, width=1.6)
    s = shing(0.8, r, 1900, 1.3, 0.3)
    boom = impact_body(1.6, r, 120, 30, 0.45, crack=1.0, crack_band=(900, 5000), drive=3.0)
    stab = formant_choir(1.3, [146.8, 220, 293.7, 349.2], r, "ah", 0.004) * env_exp(1.3, 0.4, 0.003)
    cres = filt(detuned_saw(glide(880, 220, 0.8, 0.5), 0.8), "low", 2500) * env_exp(0.8, 0.25)
    c = place(silence(d), sweep, 0.0, 0.8)
    c = place(c, s, hit - 0.01, 0.55)
    c = place(c, boom, hit, 1.0)
    c = place(c, stab, hit, 1.1)
    c = place(c, cres, hit, 0.3)
    c = place(c, rubble(1.2, r, 22, 200, 1800, 0.05), hit + 0.06, 0.3)
    c = place(c, air_tail(1.0, r, 1500, 6000, 0.25), hit + 0.02, 0.18)
    return reverb(c, r, decay=1.5, mix=0.3), dict(peak_at=hit, kind="one-shot")


def ult_aftermath():
    r = rng_for(705)
    d = 2.6
    rumble = band(pink(2.2, r), 35, 250) * env_exp(2.2, 0.7, 0.05)
    wind = band(pink(2.2, r), 300, 1800) * env_exp(2.2, 0.8, 0.2)
    debris = crackle(2.2, r, 35, 800, 5000) * env_exp(2.2, 0.6)
    hum = formant_choir(2.2, [146.8, 220], r, "oo", 0.3) * env_exp(2.2, 0.7, 0.1)
    c = place(silence(d), rumble, 0, 0.6)
    c = place(c, wind, 0, 0.55)
    c = place(c, debris, 0.05, 0.25)
    c = place(c, hum, 0.0, 0.35)
    c = place(c, rubble(2.0, r, 26, 250, 2200, 0.05, seed_decay=2.0), 0.1, 0.35)
    return reverb(c, r, decay=1.6, mix=0.3), dict(peak_at=0.0, kind="one-shot")


def ult_full_mix():
    """Premix built from the *mastered* stems on disk, so it matches the per-stem balance."""
    from scipy.io import wavfile as _wf
    total = 8.3
    c = np.zeros((n_samples(total), 2))
    for name, st in ULT_TIMELINE:
        sr_, x = _wf.read(os.path.join(ROOT, "ults/crescent-ultimate", name, "sound.wav"))
        x = to_stereo(x.astype(float) / 32768)
        p = n_samples(st)
        m = min(len(x), len(c) - p)
        c[p:p + m] += x[:m]
    a, b = n_samples(3.6), n_samples(3.75)
    c[a:b] *= np.linspace(1, 0.2, b - a)[:, None]
    return c, dict(peak_at=3.75 + 0.34, kind="one-shot", timeline=[{"stem": s, "start_s": t} for s, t in ULT_TIMELINE])


def reveal_spark():
    """Rung 1 (batch-02 redo): a crisp airy attack, two plucked-string notes (E5 then A5) with a quick decay
    instead of a flat sustain, and a light rising airy sparkle tail so it reads as 'something appeared'.
    Kept small: ~1.0 s, clearly below blaze. No bells or metal."""
    r = rng_for(801)
    c = silence(1.0)
    c = place(c, noise_burst(0.04, r, 2500, 10000, 0.008, attack=0.0004), 0.0, 0.45)
    c = place(c, pluck(659.3, 0.6, r, damp=0.996, bright=0.55), 0.0, 0.7)
    c = place(c, noise_burst(0.03, r, 3000, 11000, 0.006, attack=0.0004), 0.12, 0.35)
    c = place(c, pluck(880.0, 0.8, r, damp=0.9965, bright=0.6), 0.12, 0.75)
    c = place(c, pluck(1318.5, 0.5, r, damp=0.995, bright=0.4), 0.12, 0.15)
    rise = air_shimmer(0.7, r, 3500, 11000, 9) * env_swell(0.7, 0.8, 1.4) * np.linspace(1, 0.2, n_samples(0.7))
    c = place(c, rise, 0.2, 0.22)
    for i in range(7):
        c = place(c, noise_burst(0.025, r, 4500, 12000, 0.006, attack=0.0004) * (1 - i / 9), 0.22 + i * 0.07 + r.uniform(0, 0.02), 0.16)
    c = filt(c, "high", 250)
    return reverb(c, r, decay=0.6, mix=0.15), dict(peak_at=0.12, kind="one-shot")


BLAZE_SHIMMER = 0.85
NOVA_SHIMMER = 0.63


def reveal_blaze():
    """Rung 2: 4-note rise, light low thump, warm pad, a little air."""
    r = rng_for(802)
    c = silence(1.5)
    c = _arp(c, [523.3, 659.3, 784.0, 1046.5], 0.0, 0.1, 0.5, decay=0.3, length=0.8)
    c = place(c, sub_drop(130, 75, 0.3, 0.07, 1.2), 0.32, 0.35)
    c = place(c, formant_choir(1.0, [261.6, 392.0], r, "oo", 0.15) * env_swell(1.0, 0.3, 1.2), 0.3, 0.35)
    c = place(c, air_shimmer(0.9, r, 2000, 7000, 6) * env_exp(0.9, 0.3, 0.01), 0.3, 0.3)
    # batch-03 recheck: blaze must not be less sparkly than the bright spark. Rising unpitched airy shimmer
    # (4-11 kHz) into the hit at 0.32, bright air burst on the hit, glitter tail of short airy grains.
    rs = rng_for(812)
    T = 0.34
    rise = band(white(T, rs), 4000, 11000) * np.linspace(0.05, 1.0, n_samples(T)) ** 1.6
    rise *= 0.6 + 0.4 * np.sin(2 * np.pi * 12 * t_axis(T))
    c = place(c, rise, 0.0, BLAZE_SHIMMER)
    c = place(c, air_shimmer(1.1, rs, 4500, 12000, 8) * env_exp(1.1, 0.4, 0.003), 0.32, BLAZE_SHIMMER * 1.1)
    c = place(c, noise_burst(0.06, rs, 4000, 12000, 0.015, attack=0.0005), 0.32, BLAZE_SHIMMER * 0.8)
    for i in range(14):
        c = place(c, noise_burst(0.03, rs, 5000, 13000, 0.007, attack=0.0004) * (1 - i / 17), 0.38 + i * 0.065 + rs.uniform(0, 0.02), BLAZE_SHIMMER * 0.7)
    return reverb(c, r, decay=1.0, mix=0.22), dict(peak_at=0.32, kind="one-shot")


def reveal_nova():
    """Rung 3: whoosh in, a real hit, 6-note rise, choir pad, more air and more low end."""
    r = rng_for(803)
    c = silence(2.2)
    c = place(c, whoosh(0.3, r, 400, 3000, peak=0.9), 0.0, 0.5)
    c = place(c, impact_body(0.5, r, 150, 55, 0.12, crack=0.5, crack_band=(1500, 6000)), 0.3, 0.6)
    c = _arp(c, [587.3, 740.0, 880.0, 1174.7, 1480.0, 1760.0], 0.32, 0.07, 0.4, decay=0.3, length=0.8)
    c = place(c, formant_choir(1.6, [293.7, 440.0, 587.3], r, "ah", 0.05) * env_exp(1.6, 0.6, 0.01), 0.3, 0.5)
    c = place(c, air_shimmer(1.4, r, 2000, 8000, 7) * env_exp(1.4, 0.45, 0.01), 0.3, 0.45)
    # batch-03 recheck: small lift of the air band so nova stays at or above blaze on absolute HF.
    rs = rng_for(813)
    c = place(c, air_shimmer(1.7, rs, 4500, 12000, 7) * env_exp(1.7, 0.6, 0.005), 0.3, NOVA_SHIMMER)
    for i in range(16):
        c = place(c, noise_burst(0.03, rs, 5000, 13000, 0.008, attack=0.0004) * (1 - i / 20), 0.36 + i * 0.08 + rs.uniform(0, 0.02), NOVA_SHIMMER * 0.6)
    return reverb(c, r, decay=1.3, mix=0.28), dict(peak_at=0.3, kind="one-shot")


def reveal_eclipse():
    """Rung 4: dark swell, held breath, then the biggest burst: sub drop, choir chord, rising notes, bright air."""
    r = rng_for(804)
    c = silence(3.5)
    T = 0.95
    t = t_axis(T)
    swell = formant_choir(T, [73.4, 110.0], r, "oo", 0.3) * (t / T) ** 1.5
    c = place(c, swell, 0.0, 0.7)
    c = place(c, reverse(whoosh(T, r, 3000, 300, peak=0.2, colour="pink")), 0.0, 0.5)
    hit = 1.05
    c = place(c, sub_drop(90, 28, 1.6, 0.5, 3.0), hit, 1.0)
    c = place(c, impact_body(0.8, r, 140, 45, 0.2, crack=0.7, crack_band=(1200, 6000)), hit, 0.6)
    c = place(c, formant_choir(2.3, [146.8, 220, 293.7, 440, 587.3], r, "ah", 0.01) * env_exp(2.3, 0.8, 0.003), hit, 0.8)
    c = _arp(c, [587.3, 740.0, 880.0, 1174.7, 1480.0, 1760.0], hit + 0.05, 0.08, 0.3, decay=0.35, length=0.9)
    c = place(c, air_shimmer(2.2, r, 2000, 9000, 7) * env_exp(2.2, 0.7, 0.01), hit, 1.0)
    c = place(c, band(white(0.5, r), 2500, 9000) * env_exp(0.5, 0.12, 0.002), hit, 0.5)
    return reverb(c, r, decay=1.8, mix=0.32), dict(peak_at=hit, kind="one-shot")


# ---------------------------------------------------------------- loop intro/outro layers (phase 3)
_aura_flame_loop = aura_flame


def aura_flame():
    x, info = _aura_flame_loop()
    R = rng_for(6011)
    info["edges"] = {
        "intro": (lambda dur: band(pink(dur, R), 100, 2000) * env_swell(dur, 0.85, 1.5) + 0.5 * osc(glide(55, 80, dur), dur) * env_swell(dur, 0.9), 0.6),
        "outro": (lambda dur: band(pink(dur, R), 80, 1200) * env_exp(dur, 0.15, 0.002) * 0.8 + 0.4 * crackle(dur, R, 30, 1200, 6000) * env_exp(dur, 0.25), 0.7),
    }
    return x, info


_aura_void_loop = aura_void


def aura_void():
    x, info = _aura_void_loop()
    R = rng_for(6031)
    info["edges"] = {
        "intro": (lambda dur: reverse(band(pink(dur, R), 150, 2500) * env_exp(dur, dur * 0.3)) + 0.5 * growl(dur, 40, 55, R, 20, (250, 800)) * env_swell(dur, 0.95), 0.7),
        "outro": (lambda dur: (sub_drop(90, 35, dur, 0.15, 1.5) + 0.6 * growl(dur, 55, 35, R, 20, (250, 800))) * env_exp(dur, 0.2, 0.002), 0.7),
    }
    return x, info


SOUNDS = {
    "magic/fire-cast": (fire_cast, "elemental", "Fire spell cast: ignition, roar and flame whoosh"),
    "magic/fire-hit": (fire_hit, "elemental", "Fire spell hit: explosion boom with crackle"),
    "magic/ice-cast": (ice_cast, "elemental", "Ice spell cast: rising frost hiss with a faint crystal glint"),
    "magic/ice-hit": (ice_hit, "elemental", "Ice spell hit: ice crack, crunch and shattering shards"),
    "magic/lightning-cast": (lightning_cast, "elemental", "Lightning spell cast: crackling electric charge-up"),
    "magic/lightning-hit": (lightning_hit, "elemental", "Lightning spell hit: sharp thunder crack and zap"),
    "magic/light-cast": (light_cast, "elemental", "Light spell cast: warm choir-like pad swell and soft air"),
    "magic/light-hit": (light_hit, "elemental", "Light spell hit: warm radiant burst and voice-like choir chord, light low end"),
    "magic/void-cast": (void_cast, "elemental", "Void spell cast: reversed whoosh into a dark drone"),
    "magic/void-hit": (void_hit, "elemental", "Void spell hit: tearing boom on the transient (t=0), growl body, inward suck after"),
    "magic/nature-cast": (nature_cast, "elemental", "Nature spell cast: leaf rustle, wood creak and earthy low tones"),
    "magic/nature-hit": (nature_hit, "elemental", "Nature spell hit: wooden knock, crack, leaf burst and small earth thud"),
    "magic/tide-cast": (tide_cast, "elemental", "Tide spell cast: water gathers in a rising surge with swirling bubbles"),
    "magic/tide-hit": (tide_hit, "elemental", "Tide spell hit: wave crash, wet thump and droplets"),
    "projectiles/arrow-release": (arrow_release, "projectile", "Bowstring release twang with a short launch whoosh"),
    "projectiles/arrow-whoosh": (arrow_whoosh, "projectile", "Arrow flight whoosh with doppler-like pitch pass"),
    "projectiles/arrow-hit": (arrow_hit, "projectile", "Arrow impact: tip crack, dull wooden knock and small thud (no shaft ring)"),
    "beams/beam-charge": (beam_charge, "beam", "Beam charge-up riser"),
    "beams/beam-sustain": (beam_sustain, "beam", "Seamless looping beam sustain"),
    "beams/beam-end": (beam_end, "beam", "Beam cutoff and dissipation"),
    "auras/aura-flame": (aura_flame, "aura", "Seamless looping flame aura: roar, crackle and low rumble"),
    "auras/aura-holy": (aura_holy, "aura", "Seamless looping holy aura: warm mono-safe pad, breath and soft air"),
    "auras/aura-tide": (aura_tide, "aura", "Seamless looping tide aura: slow waves, bubbles and a low swell"),
    "auras/aura-void": (aura_void, "aura", "Seamless looping void/dark aura: detuned drone and swirl"),
    "ults/crescent-ultimate/charge": (ult_charge, "ultimate", "Ultimate charge-up: rising air and energy with soft warm pulses"),
    "ults/crescent-ultimate/chant-bed": (ult_chant_bed, "ultimate", "Voice-like choir bed with ritual drum pulses under a chanted spell call (no real voice)"),
    "ults/crescent-ultimate/cutin-sting": (ult_cutin_sting, "ultimate", "Cut-in sting: hit, brass-like stab and shimmer"),
    "ults/crescent-ultimate/release": (ult_release, "ultimate", "Ultimate release: descending crescent sweep, blade shing, minor choir stab and deep boom"),
    "ults/crescent-ultimate/aftermath": (ult_aftermath, "ultimate", "Aftermath: rumble, wind, rubble and a fading low choir hum"),
    "ults/crescent-ultimate/full-mix": (ult_full_mix, "ultimate", "Full ultimate sequence mix of all stems"),
    "ui/summon-portal": (ui_summon_portal, "ui", "Gacha summon: swirling portal charge and opening burst"),
    "ui/reveal-spark": (reveal_spark, "ui", "Rarity reveal sting: Spark (rung 1, two soft notes)"),
    "ui/reveal-blaze": (reveal_blaze, "ui", "Rarity reveal sting: Blaze (rung 2, four-note rise and light thump)"),
    "ui/reveal-nova": (reveal_nova, "ui", "Rarity reveal sting: Nova (rung 3, whoosh, hit, six-note rise, choir)"),
    "ui/reveal-eclipse": (reveal_eclipse, "ui", "Rarity reveal sting: Eclipse (rung 4, dark swell, held breath, sub-drop burst and choir)"),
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
    import pipeline
    fn, cat, desc = SOUNDS[key]

    def render():
        x, info = fn()
        info = dict(info)
        if info.get("peak_at") is not None:
            info["peak_at_s"] = info["peak_at"]
            if info.get("kind") != "loop" and not isinstance(info["peak_at"], list):
                info["transient_s"] = [round(float(info["peak_at"]), 3)]
        return x, info

    base = {
        "name": key.split("/")[-1] if not key.startswith("ults/") else "/".join(key.split("/")[1:]),
        "category": cat,
        "description": desc,
        "sprite": None,
        "sprite_note": "Library sound with no matching sprite in Veilforge-Attacks yet; transient_s says where the hit is inside the file.",
        "source": "Procedural synthesis (numpy/scipy) by Echo SFX; no recorded samples",
        "license": "Original procedural work, no third-party material",
        "generator": "tools/build_core.py::" + fn.__name__,
    }
    k, m, nv = pipeline.render_event(key, render, base)
    return k, m["duration_s"], m["max400_lufs"], m["true_peak_dbtp"], m["phone_loss_db"], nv


if __name__ == "__main__":
    keys = sys.argv[1:] or list(SOUNDS)
    for k in keys:
        if k.endswith("/"):
            ks = [s for s in SOUNDS if s.startswith(k)]
        else:
            ks = [k]
        for kk in ks:
            print("%-40s dur=%.2fs max400=%.1f tp=%.1f phone=%.1f variants=%d" % build(kk))
