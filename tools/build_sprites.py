"""Sprite-synced sounds: one sound folder per Veilforge-Attacks sprite, same path and name.
Reads each sprite's meta.json (frames, fps, sync) and places transients on its hit/peak frames.
Usage: python tools/build_sprites.py [sprite-path ...]
"""
import json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from sfxsynth import *  # noqa
import build_core as bc

ROOT = bc.ROOT
ATT = os.environ.get("VEILFORGE_ATTACKS", "/workspace/Veilforge-Attacks")


def sprite_meta(path):
    with open(os.path.join(ATT, path, "meta.json")) as f:
        return json.load(f)


def canvas(dur):
    return np.zeros(n_samples(dur))


def fade_edges(x, fin=0.003, fout=0.05):
    x = x.copy()
    a, b = max(n_samples(fin), 1), max(n_samples(fout), 1)
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)
    return x


def fit(x, dur, fout=0.05):
    """Cut/pad a layer to dur seconds with a fade out."""
    return fade_edges(pad_to(np.asarray(x), n_samples(dur))[: n_samples(dur)], 0.003, fout)


# ------------------------------------------------------------------ slashes
def sword_slash_arc(m, ft):
    r = rng_for(1101)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.25
    c = canvas(total)
    w = bc.whoosh(hit + 0.10, r, 700, 3200, 1500, peak=hit / (hit + 0.10))
    c = place(c, w, 0.0, 1.0)
    c = place(c, bc.whoosh(hit + 0.10, r, 250, 900, 450, peak=0.8, colour="pink"), 0.0, 0.5)
    c = place(c, bc.shing(0.32, r, 3100, 1.0, 0.09), hit, 0.85)
    c = place(c, noise_burst(0.2, r, 2500, 8000, 0.05), hit, 0.35)
    return mix((c, 1)), {}


def heavy_crescent_slash(m, ft):
    r = rng_for(1102)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.45
    c = canvas(total)
    w = bc.whoosh(hit + 0.14, r, 220, 1800, 600, peak=hit / (hit + 0.14), width=1.8, colour="pink")
    c = place(c, w, 0.0, 1.0)
    c = place(c, bc.shing(0.6, r, 1700, 1.3, 0.2), hit, 0.9)
    c = place(c, sub_drop(140, 55, 0.45, 0.13, 1.4), hit, 0.55)
    c = place(c, sparkle(0.6, r, 16, 3000, 9000, 0.1), hit + 0.03, 0.25)
    for i in range(8):
        t0 = hit + 0.08 + r.uniform(0, 0.35)
        f = r.uniform(2800, 7000)
        c = place(c, metal_hit([f, f * 1.52, f * 2.31], 0.25, r, decay=0.06), t0, r.uniform(0.08, 0.22))
    return reverb(c, r, decay=0.6, mix=0.15), {}


def double_x_slash(m, ft):
    r = rng_for(1103)
    h1, h2 = [h * ft for h in m["sync"]["hits"]]
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.4
    c = canvas(total)
    c = place(c, bc.whoosh(h1 + 0.08, r, 800, 3400, 1600, peak=h1 / (h1 + 0.08)), 0.0, 0.8)
    c = place(c, bc.shing(0.25, r, 2900, 1.0, 0.07), h1, 0.8)
    c = place(c, bc.whoosh(0.12, r, 1200, 3600, 1800, peak=0.5), max(h2 - 0.06, 0), 0.8)
    c = place(c, bc.shing(0.25, r, 3300, 1.0, 0.07), h2, 0.85)
    # cross flash at peak
    c = place(c, shing_flash := bc.shing(0.5, r, 2400, 1.3, 0.18), pk, 0.7)
    c = place(c, sub_drop(170, 70, 0.35, 0.09), pk, 0.45)
    c = place(c, sparkle(0.6, r, 24, 3500, 11000, 0.08), pk + 0.02, 0.35)
    return reverb(c, r, decay=0.6, mix=0.18), {}


# ------------------------------------------------------------------ impacts
def hit_spark(m, ft):
    r = rng_for(1201)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.2
    c = canvas(total)
    # frame 0 is only a tiny dot, so keep it silent: the spark lands on the hit frame
    c = place(c, noise_burst(hit, r, 3000, 9000, 0.02), 0.0, 0.06)
    b = bc.impact_body(0.35, r, 240, 120, 0.05, crack=0.8, crack_band=(2000, 8000))
    c = place(c, b, hit, 1.0)
    c = place(c, noise_burst(0.2, r, 3000, 10000, 0.012), hit, 0.5)
    c = place(c, sparkle(0.3, r, 8, 4000, 10000, 0.06), hit + 0.02, 0.2)
    return mix((c, 1)), {}


def heavy_impact_burst(m, ft):
    r = rng_for(1202)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    b = bc.impact_body(0.9, r, 160, 42, 0.22, crack=0.9, crack_band=(900, 5000), drive=2.5)
    b = b + 0.9 * noise_burst(0.9, r, 250, 2500, 0.09) + 0.35 * metal_hit([520, 830, 1290], 0.9, r, decay=0.08)
    c = place(c, b, hit, 1.0)
    deb = crackle(0.5, r, 40, 1500, 7000) * env_exp(0.5, 0.15)
    c = place(c, deb, hit + 0.05, 0.25)
    # small flash at frame 0
    c = place(c, noise_burst(0.08, r, 2000, 8000, 0.02), 0.0, 0.15)
    return reverb(c, r, decay=0.7, mix=0.18), {}


def critical_hit_flash(m, ft):
    r = rng_for(1203)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.7
    c = canvas(total)
    # tiny anticipation glint on frame 0
    c = place(c, bell(5200, 0.12, decay=0.04, bright=0.4), 0.0, 0.2)
    b = bc.impact_body(0.9, r, 190, 40, 0.25, crack=1.0, crack_band=(1500, 7000), drive=3.0)
    c = place(c, b, hit, 1.0)
    c = place(c, bc.shing(0.6, r, 2600, 1.2, 0.2), hit, 0.6)
    c = place(c, metal_hit([1870, 2790, 4210, 5630], 0.8, r, decay=0.35), hit + 0.005, 0.35)
    c = place(c, sparkle(0.8, r, 26, 3000, 10000, 0.1), hit + 0.04, 0.35)
    c = place(c, noise_burst(0.2, r, 3000, 12000, 0.03), hit, 0.35)
    for i in range(14):
        t0 = hit + 0.02 + r.uniform(0, 0.35) ** 1.4
        f = r.uniform(3500, 9500)
        c = place(c, metal_hit([f, f * 1.47, f * 2.2], 0.2, r, decay=0.04), t0, r.uniform(0.1, 0.3) * np.exp(-4 * (t0 - hit)))
    return reverb(c, r, decay=0.8, mix=0.22), {}


# ------------------------------------------------------------------ magic
def fire_burst(m, ft):
    r = rng_for(1301)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.7
    c = canvas(total)
    # frame 0 sparkle ignition
    c = place(c, noise_burst(0.12, r, 2000, 8000, 0.03), 0.0, 0.35)
    c = place(c, bell(3000, 0.15, decay=0.05, bright=0.5), 0.0, 0.15)
    c = place(c, bc.whoosh(hit + 0.05, r, 300, 1500, peak=0.9, colour="pink"), 0.0, 0.4)
    c = place(c, sub_drop(120, 60, hit + 0.05, 0.05, 1.5), 0.0, 0.35)
    b = bc.impact_body(1.0, r, 130, 38, 0.3, crack=0.8, crack_band=(500, 3500), drive=2.5)
    b = b + 1.0 * noise_burst(1.0, r, 300, 3000, 0.12) + 0.5 * band(white(1.0, r), 1500, 7000) * env_exp(1.0, 0.05)
    c = place(c, b, hit, 1.0)
    c = place(c, band(pink(1.0, r), 60, 600) * env_exp(1.0, 0.3), hit, 0.8)
    fl = crackle(0.9, r, 90, 900, 6000) * env_exp(0.9, 0.3)
    c = place(c, fl, hit + 0.08, 0.45)
    return reverb(c, r, decay=0.9, mix=0.2), {}


def ice_shard_burst(m, ft):
    r = rng_for(1302)
    hit = m["sync"]["hits"][0] * ft
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    # crystal glint, rising chimes as shards grow
    c = place(c, bell(4200, 0.2, decay=0.06, bright=0.5), 0.0, 0.25)
    for i, f in enumerate([1568, 2093, 2637, 3136]):
        c = place(c, bell(f, 0.35, decay=0.12, bright=0.6), i * hit / 4, 0.3)
    grow = band(white(hit + 0.05, r), 3500, 11000) * np.linspace(0, 1, n_samples(hit + 0.05)) ** 1.5
    c = place(c, grow, 0.0, 0.3)
    # shards lock at hit frame: crystalline crack
    c = place(c, noise_burst(0.2, r, 1500, 9000, 0.02), hit, 0.8)
    c = place(c, sub_drop(180, 70, 0.4, 0.08), hit, 0.55)
    c = place(c, metal_hit([2637, 3951, 5274], 0.6, r, decay=0.25), hit, 0.35)
    # peak: shatter into shards
    sh = 4 * ft  # sfx_hint: icy shatter on frames 4-5
    c = place(c, noise_burst(0.25, r, 2000, 10000, 0.04), sh, 0.5)
    for i in range(22):
        t0 = sh + r.uniform(0, 0.4) ** 1.5
        f = r.uniform(2500, 9000)
        g = metal_hit([f, f * 1.52, f * 2.31], 0.25, r, decay=0.05)
        c = place(c, g, t0, r.uniform(0.15, 0.5) * np.exp(-3 * (t0 - pk)))
    c = place(c, sparkle(0.7, r, 18, 4000, 11000, 0.12), sh, 0.25)
    return reverb(c, r, decay=0.8, mix=0.22), {}


def lightning_strike(m, ft):
    r = rng_for(1303)
    h1, h2 = [h * ft for h in m["sync"]["hits"]]
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    c = place(c, bc.zap(max(h1, 0.05), r, 120, 1.0) * np.linspace(0.2, 1, n_samples(max(h1, 0.05))), 0.0, 0.35)
    c = place(c, bell(6000, 0.08, decay=0.03), 0.0, 0.15)
    for k, h in enumerate((h1, h2)):
        g = 1.0 if k == 0 else 0.8
        c = place(c, noise_burst(0.3, r, 800, 12000, 0.03, attack=0.0003), h, 1.0 * g)
        c = place(c, band(white(0.3, r), 2000, 14000) * env_exp(0.3, 0.008), h, 0.8 * g)
        c = place(c, bc.zap(0.5, r, 80, 1.6) * env_exp(0.5, 0.13), h + 0.005, 0.7 * g)
        c = place(c, sub_drop(160, 50, 0.5, 0.1, 2), h, 0.7 * g)
    return reverb(c, r, decay=0.7, mix=0.18), {}


def holy_pillar(m, ft):
    r = rng_for(1304)
    hit = m["sync"]["hits"][0] * ft
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.9
    c = canvas(total)
    # magic circle appears
    c = place(c, shimmer(hit, r, 1800, 4, 8) * np.linspace(0.2, 1, n_samples(hit)), 0.0, 0.2)
    for i, f in enumerate([2093, 2637]):
        c = place(c, bell(f, 0.4, decay=0.15, bright=0.3), i * 0.06, 0.2)
    rise = osc(glide(400, 1600, hit + 0.05, 1.5), hit + 0.05) * np.linspace(0, 1, n_samples(hit + 0.05)) ** 2
    c = place(c, rise, 0.0, 0.15)
    # pillar erupts
    burst = band(white(0.3, r), 2000, 12000) * env_exp(0.3, 0.05)
    c = place(c, burst, hit, 0.6)
    c = place(c, sub_drop(150, 60, 0.5, 0.1), hit, 0.5)
    chord = bc.choir_pad(1.1, [523, 659, 784, 1046, 1318], r, 0.01) * env_exp(1.1, 0.4, attack=0.004)
    c = place(c, chord, hit, 0.35)
    beam = band(pink(0.6, r), 800, 5000) * env_exp(0.6, 0.25, 0.01)
    c = place(c, beam, hit, 0.25)
    # cross flash at peak
    for i, f in enumerate([2637, 3136, 3951, 4186, 5274]):
        c = place(c, bell(f, 0.8, decay=0.3, bright=0.3), pk + i * 0.04, 0.28)
    c = place(c, sparkle(1.0, r, 30, 4000, 11000), pk, 0.3)
    return reverb(c, r, decay=1.3, mix=0.3), {}


def void_rift(m, ft):
    r = rng_for(1305)
    h1, h2 = [h * ft for h in m["sync"]["hits"]]
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.8
    c = canvas(total)
    # rift tears open: reversed swell
    op = reverse(band(white(h1, r), 300, 4000) * env_exp(h1, 0.08))
    c = place(c, op, 0.0, 0.45)
    c = place(c, osc(glide(90, 60, h1), h1, "saw") * 0 + filt(osc(glide(90, 60, h1), h1, "saw"), "low", 300) * np.linspace(0.2, 1, n_samples(h1)), 0.0, 0.4)
    # maw opens (hit 1)
    suck = reverse(noise_burst(0.15, r, 200, 4000, 0.05))
    c = place(c, suck, max(h1 - 0.15, 0), 0.5)
    boom = sub_drop(110, 28, 1.0, 0.35, 3.0) + 0.8 * noise_burst(1.0, r, 150, 1800, 0.12)
    c = place(c, boom, h1, 1.0)
    c = place(c, band(pink(0.9, r), 40, 400) * env_exp(0.9, 0.3), h1, 0.7)
    ring = fm(glide(420, 180, 0.8), 1.41, 4.0, 0.8, index_env=env_exp(0.8, 0.2)) * env_exp(0.8, 0.3)
    c = place(c, ring, h1, 0.35)
    # burst (hit 2 / peak)
    c = place(c, noise_burst(0.4, r, 100, 2500, 0.1), h2, 0.6)
    c = place(c, sub_drop(90, 30, 0.7, 0.25, 2.5), pk, 0.5)
    cluster = sum(osc(f, 0.7) for f in (233, 247, 466)) * env_exp(0.7, 0.25)
    c = place(c, cluster, h2, 0.12)
    return reverb(c, r, decay=1.2, mix=0.28), {}


def nature_thorn_bloom(m, ft):
    r = rng_for(1306)
    hit = m["sync"]["hits"][0] * ft
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    # sprout
    leaves = band(white(hit + 0.05, r), 2500, 9000)
    tt = t_axis(hit + 0.05)
    leaves *= (0.5 + 0.5 * np.sin(2 * np.pi * 11 * tt)) * np.linspace(0.2, 1, len(tt))
    c = place(c, leaves, 0.0, 0.45)
    creak_t = t_axis(hit)
    creak = np.sin(2 * np.pi * np.cumsum(glide(180, 320, hit, 0.7) * (1 + 0.03 * np.sin(2 * np.pi * 9 * creak_t))) / SR)
    creak = creak * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 23 * creak_t))) * np.linspace(0.3, 1, len(creak_t))
    c = place(c, band(creak, 150, 1800), 0.0, 0.12)
    for i, f in enumerate([587, 659, 880]):
        tone = (np.sin(2 * np.pi * f * t_axis(0.3)) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t_axis(0.3)) * env_exp(0.3, 0.03)) * env_exp(0.3, 0.1, 0.002)
        c = place(c, tone, 0.02 + i * hit / 3.5, 0.3)
    c = place(c, sum(np.sin(2 * np.pi * f * t_axis(hit)) for f in (147, 220)) * np.linspace(0, 1, n_samples(hit)), 0.0, 0.2)
    # bloom burst
    c = place(c, sub_drop(170, 70, 0.5, 0.1, 1.8), hit, 0.8)
    c = place(c, metal_hit([310, 740, 1230], 0.3, r, decay=0.06), hit, 0.45)
    c = place(c, band(white(0.5, r), 1500, 8000) * env_exp(0.5, 0.12), hit, 0.4)
    c = place(c, crackle(0.6, r, 120, 2000, 9000) * env_exp(0.6, 0.18), hit + 0.03, 0.35)
    for i, f in enumerate([880, 1175, 1318, 1568]):
        c = place(c, bell(f, 0.45, decay=0.14, bright=0.3), pk + i * 0.05, 0.2)
    c = place(c, sparkle(0.6, r, 14, 2500, 7000, 0.1), pk, 0.2)
    return reverb(c, r, decay=0.7, mix=0.2), {}


# ------------------------------------------------------------------ beam
def radiant_beam(m, ft):
    r = rng_for(1401)
    hits = [h * ft for h in m["sync"]["hits"]]
    on = hits[0]
    off = (m["sync"]["hits"][-1] + 1) * ft  # sustain pair ends after last hit frame
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    # thin charge line
    ch = osc(glide(600, 1800, on, 1.5), on) * np.linspace(0, 1, n_samples(on)) ** 1.5
    c = place(c, ch, 0.0, 0.2)
    c = place(c, sweep_band(white(on, r), 800, 5000, 1.2) * np.linspace(0, 1, n_samples(on)) ** 2, 0.0, 0.3)
    # beam fires
    c = place(c, noise_burst(0.3, r, 1200, 9000, 0.05), on, 0.6)
    c = place(c, sub_drop(150, 60, 0.4, 0.1), on, 0.45)
    sus_len = max(off - on, 0.1) + 0.08
    t = t_axis(sus_len)
    sus = bc.detuned_saw(np.full(len(t), 220.0), sus_len, 0.012)
    sus = filt(sus, "low", 3500) * (0.8 + 0.2 * np.sin(2 * np.pi * 14 * t))
    sus += 0.6 * np.sin(2 * np.pi * 55 * t)
    sus += 0.25 * band(white(sus_len, r), 2000, 10000)
    env = np.ones(len(t))
    a = n_samples(0.01)
    env[:a] = np.linspace(0, 1, a)
    rel = n_samples(0.12)
    env[-rel:] *= np.linspace(1, 0, rel)
    c = place(c, sus * env, on, 0.55)
    # shimmer pulses on sustain frames
    for h in hits[1:]:
        c = place(c, bell(3520, 0.2, decay=0.06, bright=0.3), h, 0.12)
    # end
    c = place(c, osc(glide(3000, 700, 0.4, 0.6), 0.4) * env_exp(0.4, 0.12, 0.004), off, 0.2)
    c = place(c, sparkle(0.6, r, 14, 3000, 9000, 0.1), off, 0.22)
    return reverb(c, r, decay=0.8, mix=0.2), {"sustain_frames": [m["sync"]["hits"][0], m["sync"]["hits"][-1]]}


def radiant_beam_sustain(m, ft):
    """Loopable beam body for holding frames 03-04 (ping-pong) longer."""
    x, info = bc.beam_sustain()
    return x, {"loop": True}


# ------------------------------------------------------------------ projectile
def spirit_arrow(m, ft):
    """Seamless flight loop matching the 8-frame arrow loop."""
    r = rng_for(1501)
    L = m["frames"] * ft
    n = n_samples(L)
    t = np.arange(n) / SR
    per = lambda f: round(f * L) / L
    air = periodic_noise(n, r, 1200, 7000, tilt=0.2) * bc.periodic_env_mod(n, 2, 0.35)
    whistle = np.sin(2 * np.pi * per(2400) * t + 1.5 * np.sin(2 * np.pi * per(3) * t)) * bc.periodic_env_mod(n, 1, 0.4)
    shimmer_ = np.sin(2 * np.pi * per(4800) * t) * bc.periodic_env_mod(n, 4, 0.8) ** 2
    low = periodic_noise(n, r, 200, 900, tilt=0.5) * 0.5
    y = 0.8 * air + 0.12 * whistle + 0.08 * shimmer_ + 0.25 * low
    y = bc.cfilt(y, "high", 120)
    return mix((y, 1)), {"loop": True}


# ------------------------------------------------------------------ auras
def battle_aura_gold(m, ft):
    """Seamless loop, length = 2 sprite loops, with a swell on each pulse frame (frame 4)."""
    r = rng_for(1601)
    cyc = m["frames"] * ft
    L = 2 * cyc
    n = n_samples(L)
    t = np.arange(n) / SR
    per = lambda f: round(f * L) / L
    pulse_t = m["sync"].get("pulse", 4) * ft
    # pulse envelope: peaks at pulse_t and pulse_t + cyc
    ph = 2 * np.pi * (t - pulse_t) / cyc
    pulse = 0.5 + 0.5 * np.cos(ph)
    roar = periodic_noise(n, r, 60, 900, tilt=0.5) * (0.65 + 0.35 * pulse)
    mid = periodic_noise(n, r, 300, 2500, tilt=0.3) * (0.6 + 0.4 * pulse)
    imp = np.zeros(n)
    for _ in range(int(50 * L)):
        p = r.integers(0, n)
        g = r.uniform(0.2, 1) ** 2
        ln = r.integers(60, 400)
        idx = (p + np.arange(ln)) % n
        imp[idx] += g * np.exp(-np.arange(ln) / (ln / 4)) * r.choice([-1, 1])
    cr = bc.cfilt(imp, "band", [1200, 8000]) * (0.6 + 0.4 * pulse)
    low = np.sin(2 * np.pi * per(48) * t) * (0.7 + 0.3 * pulse)
    gold = np.zeros(n)
    for f, k in zip([1046, 1318, 1568, 2093], [3, 5, 4, 6]):
        gold += np.sin(2 * np.pi * per(f) * t) * bc.periodic_env_mod(n, k, 0.8) ** 2 / 4
    gold *= 0.5 + 0.5 * pulse
    y = 0.8 * roar + 0.35 * mid + 0.4 * cr + 0.35 * low + 0.18 * gold
    y = bc.cfilt(y, "high", 35)
    return mix((y, 1)), {"loop": True, "pulse_times_s": [round(pulse_t, 3), round(pulse_t + cyc, 3)]}


# ------------------------------------------------------------------ abilities
def charge_up(m, ft):
    r = rng_for(1701)
    pk = m["sync"]["peak"] * ft
    hit = m["sync"].get("hits", [m["sync"]["peak"]])[0] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    T = hit
    t = t_axis(T)
    rise = bc.detuned_saw(glide(110, 880, T, 1.8), T, 0.012)
    rise = filt(rise, "low", 4000) * (t / T) ** 1.5
    c = place(c, rise, 0.0, 0.55)
    c = place(c, sweep_band(white(T, r), 400, 6000, 1.5) * (t / T) ** 2, 0.0, 0.4)
    c = place(c, osc(glide(55, 110, T), T) * (t / T), 0.0, 0.45)
    tt, gap = 0.04, 0.12
    while tt < T - 0.03:
        c = place(c, bell(1760, 0.1, decay=0.03, bright=0.5), tt, 0.18 * (tt / T + 0.4))
        tt += gap
        gap *= 0.82
    # burst at the hit frame
    c = place(c, noise_burst(0.3, r, 1500, 9000, 0.05), hit, 0.6)
    c = place(c, sub_drop(150, 55, 0.5, 0.12, 2), hit, 0.6)
    c = place(c, bc.choir_pad(0.7, [784, 988, 1175], r, 0.01) * env_exp(0.7, 0.25, 0.005), hit, 0.25)
    c = place(c, sparkle(0.7, r, 20, 3000, 10000), hit + 0.02, 0.3)
    return reverb(c, r, decay=0.8, mix=0.2), {}


def buff_power_up(m, ft):
    r = rng_for(1702)
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    # ring on the ground, flames rise to the peak
    t = t_axis(pk + 0.05)
    c = place(c, sweep_band(pink(pk + 0.05, r), 200, 1800, 1.6) * (t / t[-1]) ** 1.5, 0.0, 0.7)
    steps = [196, 247, 294, 392]
    for i, f in enumerate(steps):
        d = 0.35
        tone = (osc(f, d, "tri") + 0.3 * osc(2 * f, d)) * env_exp(d, 0.12, 0.004)
        c = place(c, tone, i * pk / 4, 0.3)
    c = place(c, crackle(pk + 0.1, r, 60, 1200, 7000) * np.linspace(0.2, 1, n_samples(pk + 0.1)), 0.0, 0.3)
    # peak: power surge
    c = place(c, sub_drop(140, 60, 0.45, 0.12, 1.8), pk, 0.55)
    c = place(c, noise_burst(0.3, r, 800, 6000, 0.06), pk, 0.4)
    chord = bc.choir_pad(0.8, [392, 494, 587, 784], r, 0.01) * env_exp(0.8, 0.3, 0.005)
    c = place(c, chord, pk, 0.3)
    for i, f in enumerate([1568, 1976, 2349]):
        c = place(c, bell(f, 0.6, decay=0.22, bright=0.4), pk + 0.02 + i * 0.06, 0.25)
    c = place(c, sparkle(0.7, r, 16, 3000, 9000), pk, 0.22)
    return reverb(c, r, decay=0.8, mix=0.22), {}


def debuff_curse(m, ft):
    r = rng_for(1703)
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.7
    c = canvas(total)
    # skull + chains gathering
    t = t_axis(pk)
    cl = sum(osc(f * (1 + 0.008 * np.sin(2 * np.pi * 5.5 * t)), pk) for f in (220, 233, 311)) * (t / t[-1]) ** 1.2
    c = place(c, cl, 0.0, 0.12)
    chain = np.zeros(n_samples(pk))
    for i in range(7):
        g = metal_hit([1800 + 300 * i, 2700 + 200 * i, 4100], 0.12, r, decay=0.03)
        chain = place(chain, g, i * pk / 8, 0.12 + 0.03 * i)
    c = place(c, chain, 0.0, 0.6)
    c = place(c, reverse(band(white(pk, r), 200, 2500) * env_exp(pk, 0.1)), 0.0, 0.35)
    # brand slams down
    c = place(c, sub_drop(120, 35, 0.8, 0.25, 2.5), pk, 0.9)
    c = place(c, noise_burst(0.4, r, 150, 2500, 0.08), pk, 0.6)
    c = place(c, fm(glide(300, 140, 0.7), 1.41, 3.5, 0.7, index_env=env_exp(0.7, 0.2)) * env_exp(0.7, 0.25), pk, 0.35)
    c = place(c, metal_hit([620, 930, 1410], 0.6, r, decay=0.2), pk + 0.01, 0.25)
    sink_d = total - pk - 0.05
    sink = filt(osc(glide(110, 45, sink_d, 0.8), sink_d, "saw"), "low", 400) * env_exp(sink_d, 0.45, 0.03)
    c = place(c, sink, pk, 0.35)
    c = place(c, bell(330, 0.6, decay=0.25, bright=0.2), 0.0, 0.2)
    return reverb(c, r, decay=1.0, mix=0.28), {}


SPRITES = {
    "slashes/sword-slash-arc": (sword_slash_arc, "slash", "Light crescent slash: whoosh into a bright shing on the hit frame"),
    "slashes/heavy-crescent-slash": (heavy_crescent_slash, "slash", "Heavy crescent slash: low whoosh, weighty shing and thud on the hit frame"),
    "slashes/double-x-slash": (double_x_slash, "slash", "Two crossing slashes then a cross flash with sparkle"),
    "impacts/hit-spark": (hit_spark, "impact", "Light hit spark: crisp smack and sparkle"),
    "impacts/heavy-impact-burst": (heavy_impact_burst, "impact", "Heavy impact burst: sub boom, crack, debris"),
    "impacts/critical-hit-flash": (critical_hit_flash, "impact", "Critical hit flash: glint, heavy boom, shing and sparkle"),
    "magic/fire-burst": (fire_burst, "elemental", "Fire burst: ignition spark, explosion boom, flame crackle"),
    "magic/ice-shard-burst": (ice_shard_burst, "elemental", "Ice shards rise with chimes, lock with a crack, shatter"),
    "magic/lightning-strike": (lightning_strike, "elemental", "Lightning strike: crackle, two thunder cracks on the two strike frames"),
    "magic/holy-pillar": (holy_pillar, "elemental", "Holy pillar: magic-circle shimmer, radiant pillar burst, chime cross flash"),
    "magic/void-rift": (void_rift, "elemental", "Void rift: tearing swell, maw opens with implosion, burst"),
    "magic/nature-thorn-bloom": (nature_thorn_bloom, "elemental", "Nature bloom: sprout rustle, bloom burst, petal chimes"),
    "beams/radiant-beam": (radiant_beam, "beam", "Radiant beam: short charge, beam fires on hit frame, sustain, dissipation"),
    "beams/radiant-beam/sustain-loop": (radiant_beam_sustain, "beam", "Loopable beam body for holding the sustain frames longer"),
    "projectiles/spirit-arrow": (spirit_arrow, "projectile", "Seamless spirit arrow flight loop (pair with release and hit-spark)"),
    "auras/battle-aura-gold": (battle_aura_gold, "aura", "Seamless golden flame aura loop with swell on the pulse frame"),
    "abilities/charge-up": (charge_up, "ability", "Charge-up: accelerating riser and ticks into a burst"),
    "abilities/buff-power-up": (buff_power_up, "ability", "Power buff: rising flames and ascending tones into a surge"),
    "abilities/debuff-curse": (debuff_curse, "ability", "Curse debuff: dissonant swell and chains, brand slam"),
}


def build(path):
    fn, cat, desc = SPRITES[path]
    sprite_path = "beams/radiant-beam" if path.endswith("sustain-loop") else path
    m = sprite_meta(sprite_path)
    ft = 1.0 / m["fps"]
    x, info = fn(m, ft)
    loop = bool(info.get("loop"))
    target = -16.0 if loop else -14.0
    x = bc.master(x, loop, target)
    folder = os.path.join(ROOT, path)
    wav = bc.write_sound(folder, x)
    dur = len(x) / SR
    lufs = bc.loudness(x, __import__("pyloudnorm").Meter(SR))
    tp = bc.true_peak_db(wav)
    sync = m.get("sync", {})
    to_s = lambda f: round(f * ft, 4)
    meta = {
        "name": path.split("/")[-1],
        "category": cat,
        "description": desc,
        "sprite": {
            "repo": "Evol3/Veilforge-Attacks",
            "path": sprite_path,
            "skill_name": m.get("skill_name"),
            "chant": m.get("chant"),
            "frames": m["frames"],
            "fps": m["fps"],
            "frame_ms": round(ft * 1000, 2),
            "sprite_duration_ms": m.get("duration_ms"),
            "loop": m.get("loop"),
            "sync_frames": sync,
            "sync_seconds": {k: ([to_s(v) for v in val] if isinstance(val, list) else to_s(val)) for k, val in sync.items()},
        },
        "playback": "Start sound at sprite frame 0; transients are placed on the sprite's hit/peak frames.",
        "duration_s": round(dur, 3),
        "sample_rate": SR,
        "channels": 2,
        "type": "loop" if loop else "one-shot",
        "loudness_lufs": round(lufs, 2),
        "true_peak_dbtp": tp,
        "source": "Procedural synthesis (numpy/scipy) by Echo SFX; no recorded samples",
        "license": "Original procedural work, no third-party material",
        "generator": "tools/build_sprites.py::" + fn.__name__,
    }
    if loop:
        meta["loop_start_s"], meta["loop_end_s"] = 0.0, round(dur, 3)
    for k in ("sustain_frames", "pulse_times_s"):
        if k in info:
            meta[k] = info[k]
    with open(os.path.join(folder, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    return path, dur, lufs, tp


if __name__ == "__main__":
    for p in (sys.argv[1:] or list(SPRITES)):
        print("%-40s dur=%.2fs lufs=%.1f tp=%s" % build(p))
