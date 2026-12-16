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
    c = place(c, bc.shing(0.6, r, 1700, 1.1, 0.2), hit, 0.8)
    c = place(c, sub_drop(140, 55, 0.45, 0.13, 1.4), hit, 0.55)
    c = place(c, air_tail(0.5, r, 1200, 5500, 0.14), hit + 0.02, 0.35)
    c = place(c, rubble(0.5, r, 8, 150, 1200, 0.04), hit + 0.06, 0.15)
    return reverb(c, r, decay=0.6, mix=0.15), {}


# ------------------------------------------------------------------ impacts
def heavy_impact_burst(m, ft):
    r = rng_for(1202)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    b = bc.impact_body(0.9, r, 160, 42, 0.22, crack=0.9, crack_band=(900, 5000), drive=2.5)
    b = b + 0.9 * noise_burst(0.9, r, 250, 2500, 0.09) + 0.3 * wood_thunk(0.9, r, 150, 0.05)
    c = place(c, b, hit, 1.0)
    deb = rubble(0.6, r, 18, 120, 1400, 0.05)
    c = place(c, deb, hit + 0.05, 0.25)
    # small flash at frame 0
    c = place(c, noise_burst(0.08, r, 2000, 8000, 0.02), 0.0, 0.15)
    return reverb(c, r, decay=0.7, mix=0.18), {}


# ------------------------------------------------------------------ magic
def fire_burst(m, ft):
    r = rng_for(1301)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.7
    c = canvas(total)
    # frame 0 sparkle ignition
    c = place(c, noise_burst(0.12, r, 2000, 8000, 0.03), 0.0, 0.35)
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
    # frost crackle as shards grow, with a subtle crystal touch
    c = place(c, ice_crunch(0.1, r, 0.012), 0.0, 0.25)
    for i in range(5):
        c = place(c, ice_crunch(0.1, r, 0.012), i * hit / 5 + 0.01, 0.12 + 0.04 * i)
    for i, f in enumerate([2093, 2637]):
        c = place(c, crystal_touch(f, 0.18, decay=0.04), hit * (0.4 + 0.3 * i), 0.09)
    grow = band(white(hit + 0.05, r), 3500, 11000) * np.linspace(0, 1, n_samples(hit + 0.05)) ** 1.5
    c = place(c, grow, 0.0, 0.3)
    # shards lock at hit frame: crystalline crack
    c = place(c, noise_burst(0.2, r, 1500, 9000, 0.02), hit, 0.8)
    c = place(c, sub_drop(180, 70, 0.4, 0.08), hit, 0.55)
    c = place(c, ice_crunch(0.3, r, 0.05), hit, 0.5)
    c = place(c, band(pink(0.5, r), 250, 1500) * env_exp(0.5, 0.12), hit, 0.35)
    # peak: shatter into shards
    sh = 4 * ft  # sfx_hint: icy shatter on frames 4-5
    c = place(c, noise_burst(0.25, r, 2000, 10000, 0.04), sh, 0.5)
    for i in range(20):
        t0 = sh + r.uniform(0, 0.4) ** 1.5
        g = ice_crunch(0.08, r, r.uniform(0.006, 0.018))
        c = place(c, g, t0, r.uniform(0.15, 0.5) * np.exp(-3 * (t0 - sh)))
    c = place(c, crystal_touch(3520, 0.2, decay=0.04), sh + 0.02, 0.07)
    c = place(c, rubble(0.5, r, 10, 300, 2000, 0.04), sh, 0.2)
    return reverb(c, r, decay=0.8, mix=0.22), {}


def lightning_strike(m, ft):
    r = rng_for(1303)
    h1, h2 = [h * ft for h in m["sync"]["hits"]]
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    c = place(c, bc.zap(max(h1, 0.05), r, 120, 1.0) * np.linspace(0.2, 1, n_samples(max(h1, 0.05))), 0.0, 0.35)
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
    c = place(c, air_shimmer(hit, r, 2000, 6000, 6) * np.linspace(0.2, 1, n_samples(hit)), 0.0, 0.15)
    c = place(c, bc.choir_pad(hit + 0.1, [262, 330, 392], r, hit * 0.8), 0.0, 0.25)
    rise = osc(glide(400, 1600, hit + 0.05, 1.5), hit + 0.05) * np.linspace(0, 1, n_samples(hit + 0.05)) ** 2
    c = place(c, rise, 0.0, 0.15)
    # pillar erupts
    burst = band(white(0.3, r), 2000, 12000) * env_exp(0.3, 0.05)
    c = place(c, burst, hit, 0.6)
    c = place(c, sub_drop(150, 60, 0.5, 0.1), hit, 0.5)
    chord = bc.choir_pad(1.1, [262, 330, 392, 523, 659, 784], r, 0.01) * env_exp(1.1, 0.45, attack=0.004)
    c = place(c, chord, hit, 0.55)
    beam = band(pink(0.6, r), 800, 5000) * env_exp(0.6, 0.25, 0.01)
    c = place(c, beam, hit, 0.25)
    # cross flash at peak: warm swell of air, not chimes
    c = place(c, air_shimmer(1.0, r, 2500, 7000, 6) * env_exp(1.0, 0.3, 0.02), pk, 0.18)
    c = place(c, bc.choir_pad(0.9, [523, 659, 784], r, 0.03) * env_exp(0.9, 0.35, 0.02), pk, 0.25)
    return reverb(c, r, decay=1.3, mix=0.3), {}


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
        c = place(c, noise_burst(0.12, r, 2000, 6000, 0.03), h, 0.12)
    # end
    c = place(c, osc(glide(3000, 700, 0.4, 0.6), 0.4) * env_exp(0.4, 0.12, 0.004), off, 0.2)
    c = place(c, air_shimmer(0.6, r, 2000, 7000, 9) * env_exp(0.6, 0.18, 0.01), off, 0.18)
    return reverb(c, r, decay=0.8, mix=0.2), {"sustain_frames": [m["sync"]["hits"][0], m["sync"]["hits"][-1]]}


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
# ------------------------------------------------------------------ abilities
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
    chord = bc.choir_pad(0.8, [196, 247, 294, 392, 494], r, 0.01) * env_exp(0.8, 0.3, 0.005)
    c = place(c, chord, pk, 0.4)
    c = place(c, air_shimmer(0.7, r, 2000, 6000, 6) * env_exp(0.7, 0.22, 0.02), pk, 0.14)
    return reverb(c, r, decay=0.8, mix=0.22), {}


# ---------------------------------------------------------------- phase-3 recipes (study/06)

def double_x_slash(m, ft):
    """Two separate cuts (>= 6 dB dip between them), second one higher and sharper, then the cross flash."""
    r = rng_for(1103)
    h1, h2 = [h * ft for h in m["sync"]["hits"]]
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.4
    c = canvas(total)
    w1 = fit(bc.whoosh(h1 + 0.012, r, 900, 3400, peak=0.85), h1 + 0.012, 0.008)
    c = place(c, w1, 0.0, 0.7)
    c = place(c, bc.shing(0.12, r, 2700, 0.9, 0.035) * env_exp(0.12, 0.018, 0.0005), h1, 0.75)
    c = place(c, noise_burst(0.05, r, 1500, 6000, 0.008), h1, 0.4)
    w2 = fit(bc.whoosh(0.03, r, 1500, 4200, peak=0.85), 0.03, 0.004)
    c = place(c, w2, h2 - 0.028, 0.45)
    c = place(c, bc.shing(0.25, r, 3400, 1.1, 0.06), h2, 0.9)
    c = place(c, noise_burst(0.06, r, 2000, 8000, 0.006, attack=0.0003), h2, 0.6)
    c = place(c, bc.shing(0.45, r, 2300, 1.1, 0.15), pk, 0.55)
    c = place(c, sub_drop(170, 80, 0.3, 0.07), pk, 0.4)
    c = place(c, band(white(0.2, r), 500, 2500) * env_exp(0.2, 0.04, 0.001), pk, 0.3)
    c = place(c, air_tail(0.4, r, 1800, 6500, 0.1), pk + 0.02, 0.25)
    return reverb(c, r, decay=0.5, mix=0.1), {}


def hit_spark(m, ft):
    """Light hit: mid 'thwack' carries it (phones), small low body, second crisp snap on the peak frame."""
    r = rng_for(1201)
    hit = m["sync"]["hits"][0] * ft
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.2
    c = canvas(total)
    c = place(c, noise_burst(hit, r, 3000, 9000, 0.02), 0.0, 0.05)
    thwack = band(white(0.2, r), 350, 2800) * env_exp(0.2, 0.028, 0.0005)
    c = place(c, thwack, hit, 1.0)
    c = place(c, noise_burst(0.12, r, 2000, 7000, 0.01, attack=0.0003), hit, 0.5)
    c = place(c, sub_drop(260, 140, 0.15, 0.03, 1.2), hit, 0.35)
    c = place(c, noise_burst(0.12, r, 1200, 6500, 0.012, attack=0.0003), pk, 0.75)
    c = place(c, band(white(0.12, r), 500, 2500) * env_exp(0.12, 0.02, 0.0005), pk, 0.5)
    return mix((c, 1)), {}


def critical_hit_flash(m, ft):
    """Crit identity (vs heavy): inhale into a whip-crack, heavy body, a second 'double-tap' thump, a fast air
    streak and one short glint. Heavy-impact-burst stays a single deep boom with debris."""
    r = rng_for(1203)
    hit = m["sync"]["hits"][0] * ft
    total = m["frames"] * ft + 0.7
    c = canvas(total)
    inh = reverse(band(white(hit, r), 1500, 6000) * env_exp(hit, hit * 0.35)) if hit > 0.02 else silence(0.01)
    c = place(c, inh, 0.0, 0.25)
    c = place(c, noise_burst(0.04, r, 1500, 9000, 0.004, attack=0.0002), hit, 0.9)
    b = bc.impact_body(0.8, r, 210, 48, 0.18, crack=0.6, crack_band=(1200, 6000), drive=3.0)
    c = place(c, b, hit, 0.9)
    tap = sub_drop(170, 55, 0.5, 0.1, 2.2) + 0.8 * band(white(0.5, r), 300, 2000) * env_exp(0.5, 0.03, 0.001)
    c = place(c, tap, hit + 0.045, 0.75)
    c = place(c, bc.whoosh(0.12, r, 5000, 1500, peak=0.15), hit, 0.35)
    c = place(c, crystal_touch(4200, 0.08, decay=0.018), hit, 0.15)
    c = place(c, rubble(0.5, r, 12, 300, 2200, 0.04), hit + 0.06, 0.22)
    return reverb(c, r, decay=0.7, mix=0.18), {}


def charge_up(m, ft):
    """Limit Surge: breath-like inhale, accelerating heartbeat thumps and a rising wind vortex into a whoomph.
    (Beam-charge keeps the tonal saw riser; this one has no saw so the two stay distinct.)"""
    r = rng_for(1701)
    hit = m["sync"].get("hits", [m["sync"]["peak"]])[0] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    T = hit
    t = t_axis(T)
    vortex = wind_whistle(T, r, 400, 1700, 0.35) * (t / T) ** 1.3 * (0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(glide(4, 16, T)) / SR))
    c = place(c, vortex, 0.0, 0.35)
    c = place(c, band(white(T, r), 600, 4000) * (t / T) ** 2, 0.0, 0.35)
    tt, gap = 0.0, 0.16
    while tt < T - 0.04:
        c = place(c, drum(0.18, 85, 50, 0.06, r, 0.6), tt, 0.35 + 0.4 * tt / T)
        tt += gap
        gap = max(gap * 0.72, 0.045)
    whoomph = band(pink(0.6, r), 150, 2500) * env_exp(0.6, 0.12, 0.003)
    c = place(c, whoomph, hit, 0.9)
    c = place(c, sub_drop(140, 50, 0.5, 0.12, 2.0), hit, 0.55)
    c = place(c, formant_choir(0.6, [196, 293.7, 392], r, "ah", 0.004) * env_exp(0.6, 0.18, 0.003), hit, 0.5)
    return reverb(c, r, decay=0.7, mix=0.18), {}


def debuff_curse(m, ft):
    """Hexbind Brand: mid dissonant drone and whispery hiss gather, the brand slams ON the peak frame (sizzle +
    skin thud), then a quieter sinking cluster. Main envelope peak is the slam."""
    r = rng_for(1703)
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    t = t_axis(pk)
    cl = sum(osc(f * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t + f)), pk, "saw") for f in (277.2, 293.7, 392.0))
    cl = filt(cl, "low", 1500) * (t / t[-1]) ** 1.4
    c = place(c, cl, 0.0, 0.18)
    whisper = band(white(pk, r), 1000, 3200) * (0.5 + 0.5 * np.sin(2 * np.pi * 6.5 * t)) * (t / t[-1]) ** 1.2
    c = place(c, whisper, 0.0, 0.22)
    c = place(c, filt(osc(glide(70, 55, pk), pk, "saw"), "low", 300) * (t / t[-1]) ** 1.3, 0.0, 0.25)
    c = place(c, drum(0.45, 150, 70, 0.07, r, 0.8), pk, 1.2)
    c = place(c, noise_burst(0.08, r, 400, 4000, 0.02, attack=0.0003), pk, 0.8)  # brand-strike crack: envelope peak = slam
    c = place(c, band(white(0.5, r), 2000, 6500) * env_exp(0.5, 0.08, 0.001), pk, 0.5)
    c = place(c, sub_drop(110, 40, 0.35, 0.07, 2.0), pk, 0.3)
    sd = total - pk - 0.05
    st = t_axis(sd)
    sink = sum(osc(glide(f, f * 0.7, sd), sd, "saw") for f in (277.2, 392.0))
    sink = filt(sink, "low", 1200) * env_exp(sd, 0.3, 0.06)
    c = place(c, sink, pk + 0.05, 0.12)
    return reverb(c, r, decay=0.9, mix=0.22), {}


def battle_aura_gold(m, ft):
    """Sovereign Flame Aura: golden harmonic hum swelling on the pulse frame, warm air whooshes, only a little
    flame crackle (aura-flame is the roar+crackle loop; this one is tonal and warm)."""
    r = rng_for(1601)
    cyc = m["frames"] * ft
    L = 2 * cyc
    n = n_samples(L)
    t = np.arange(n) / SR
    per = lambda f: round(f * L) / L
    pulse_t = m["sync"].get("pulse", 4) * ft
    pulse = 0.5 + 0.5 * np.cos(2 * np.pi * (t - pulse_t) / cyc)
    hum = np.zeros(n)
    for h, g in ((1, 1.0), (2, 0.6), (3, 0.45), (4, 0.3), (5, 0.2), (6, 0.12)):
        hum += g * np.sin(2 * np.pi * per(110 * h) * t + h)
        hum += 0.5 * g * np.sin(2 * np.pi * per(110 * h * 1.004) * t + 2 * h)
    hum = bc.cfilt(hum, "low", 1800) * (0.55 + 0.45 * pulse)
    air = periodic_noise(n, r, 500, 3000, tilt=0.3) * (0.3 + 0.7 * pulse ** 2)
    roar = periodic_noise(n, r, 80, 600, tilt=0.5) * 0.5
    imp = np.zeros(n)
    for _ in range(int(12 * L)):
        p = r.integers(0, n)
        ln = r.integers(60, 300)
        idx = (p + np.arange(ln)) % n
        imp[idx] += r.uniform(0.2, 1) ** 2 * np.exp(-np.arange(ln) / (ln / 4)) * r.choice([-1, 1])
    cr = bc.cfilt(imp, "band", [1200, 6000])
    y = 0.5 * hum / 3 + 0.45 * air + 0.35 * roar + 0.15 * cr
    y = bc.cfilt(y, "high", 40)
    R = rng_for(16011)
    edges = {"intro": (lambda dur: band(pink(dur, R), 150, 2500) * env_swell(dur, 0.9, 1.5) + 0.4 * osc(glide(110, 220, dur), dur) * env_swell(dur, 0.9), 0.6),
             "outro": (lambda dur: band(pink(dur, R), 120, 2000) * env_exp(dur, 0.18, 0.002), 0.7)}
    return mix((y, 1)), {"loop": True, "kind": "loop", "edges": edges,
                         "pulse_times_s": [round(pulse_t, 3), round(pulse_t + cyc, 3)]}


def void_rift(m, ft):
    """Abyssal Maw: tearing swell, the maw opens with a growl (identity vs magic/void-hit), burst on hit 2."""
    r = rng_for(1305)
    h1, h2 = [h * ft for h in m["sync"]["hits"]]
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.8
    c = canvas(total)
    c = place(c, reverse(band(white(h1, r), 300, 4000) * env_exp(h1, 0.08)), 0.0, 0.4)
    c = place(c, filt(osc(glide(90, 60, h1), h1, "saw"), "low", 300) * np.linspace(0.2, 1, n_samples(h1)), 0.0, 0.3)
    c = place(c, band(white(0.12, r), 600, 3500) * env_exp(0.12, 0.02, 0.0005), h1, 0.6)
    c = place(c, sub_drop(110, 30, 0.9, 0.3, 3.0), h1, 0.8)
    maw = growl(0.9, 62, 40, r, rough=22, formant=(250, 900)) * env_exp(0.9, 0.3, 0.004)
    c = place(c, maw, h1, 1.0)
    for i in range(6):
        c = place(c, band(white(0.05, r), 400, 2500) * env_exp(0.05, 0.01), h1 + 0.03 + i * 0.035, 0.25)
    c = place(c, noise_burst(0.4, r, 150, 2500, 0.08), h2, 0.6)
    c = place(c, sub_drop(90, 30, 0.6, 0.2, 2.5), pk, 0.4)
    c = place(c, sum(osc(f, 0.7) for f in (233, 247, 466)) * env_exp(0.7, 0.25), h2, 0.1)
    return reverb(c, r, decay=1.2, mix=0.26), {}


def nature_thorn_bloom(m, ft):
    """Thornbloom Waltz: sprout rustle and vine creak, thorn stabs (wood knocks) on the hit, leaf burst accent on the peak."""
    r = rng_for(1306)
    hit = m["sync"]["hits"][0] * ft
    pk = m["sync"]["peak"] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    tt = t_axis(hit + 0.05)
    leaves = band(white(hit + 0.05, r), 2500, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * tt)) * np.linspace(0.2, 1, len(tt))
    c = place(c, leaves, 0.0, 0.35)
    c = place(c, creak(hit, r, 180, 320), 0.0, 0.25)
    for i in range(3):
        c = place(c, wood_thunk(0.2, r, 220 + 40 * i, 0.03), hit + 0.025 * i, 0.6)
    c = place(c, band(white(0.1, r), 800, 4500) * env_exp(0.1, 0.012, 0.0005), hit, 0.6)
    c = place(c, sub_drop(150, 70, 0.4, 0.08, 1.6), hit, 0.35)
    c = place(c, cloth_flutter(0.5, r, 28, 1200, 7000) * env_exp(0.5, 0.15, 0.002), pk, 0.7)
    c = place(c, band(white(0.08, r), 600, 3500) * env_exp(0.08, 0.015, 0.0005), pk, 0.55)
    c = place(c, crackle(0.6, r, 80, 1200, 5000) * env_exp(0.6, 0.2), pk + 0.02, 0.2)
    return reverb(c, r, decay=0.7, mix=0.18), {}


# ---------------------------------------------------------------- identity layers for named spells (phase 3)
_fire_burst_base = fire_burst


def fire_burst(m, ft):
    """Crimson Nova = library fire hit body + an inhale into the hit, a second whoomph and a rolling roar tail."""
    x, info = _fire_burst_base(m, ft)
    r = rng_for(13011)
    hit = m["sync"]["hits"][0] * ft
    add = canvas(len(x) / SR)
    if hit > 0.03:
        add = place(add, reverse(band(pink(hit, r), 200, 2000) * env_exp(hit, hit * 0.4)), 0.0, 0.5)
    add = place(add, band(pink(0.5, r), 120, 1500) * env_exp(0.5, 0.1, 0.003), hit + 0.09, 0.8)
    rt = t_axis(0.9)
    roll = band(pink(0.9, r), 150, 1200) * env_exp(0.9, 0.35, 0.05) * (0.6 + 0.4 * np.sin(2 * np.pi * 12 * rt))
    add = place(add, roll, hit + 0.15, 0.6)
    return x + mix((pad_to(add, len(x)), 1)), info


_ice_base = ice_shard_burst


def ice_shard_burst(m, ft):
    """Glacial Spire = growth crunches + a low ice groan on the hit and a sharp shatter accent on the peak frame."""
    x, info = _ice_base(m, ft)
    r = rng_for(13021)
    hit = m["sync"]["hits"][0] * ft
    pk = m["sync"]["peak"] * ft
    add = canvas(len(x) / SR)
    add = place(add, creak(0.35, r, 320, 150) * env_exp(0.35, 0.12), hit, 0.35)
    add = place(add, ice_crunch(0.25, r, 0.03), pk, 1.0)
    add = place(add, band(white(0.1, r), 700, 3500) * env_exp(0.1, 0.015, 0.0005), pk, 0.6)
    return x + mix((pad_to(add, len(x)), 1)), info


_lightning_base = lightning_strike


def lightning_strike(m, ft):
    """Heaven Splitter = two cracks + a long rolling thunder tail (the library hit has a short tail)."""
    x, info = _lightning_base(m, ft)
    r = rng_for(13031)
    h2 = m["sync"]["hits"][-1] * ft
    d = max(len(x) / SR - h2 - 0.05, 0.3)
    t = t_axis(d)
    rumble = band(pink(d, r), 50, 600) * env_exp(d, d * 0.4, 0.08)
    am = np.clip(filt(r.standard_normal(len(t)), "low", 6, 2) * 8, 0.2, 1.5)
    add = canvas(len(x) / SR)
    add = place(add, rumble * am, h2 + 0.06, 0.6)
    return x + mix((pad_to(add, len(x)), 1)), info


SPRITES = {
    "slashes/sword-slash-arc": (sword_slash_arc, "slash", "Light crescent slash: whoosh into a bright shing on the hit frame"),
    "slashes/heavy-crescent-slash": (heavy_crescent_slash, "slash", "Heavy crescent slash: low whoosh, weighty shing and thud on the hit frame"),
    "slashes/double-x-slash": (double_x_slash, "slash", "Two separate crossing cuts (second higher and sharper), then the cross flash"),
    "impacts/hit-spark": (hit_spark, "impact", "Light hit: mid thwack on the hit frame, second crisp snap on the peak frame"),
    "impacts/heavy-impact-burst": (heavy_impact_burst, "impact", "Heavy impact burst: sub boom, crack, debris"),
    "impacts/critical-hit-flash": (critical_hit_flash, "impact", "Critical hit: inhale, whip-crack, heavy body, double-tap thump, air streak and one short glint"),
    "magic/fire-burst": (fire_burst, "elemental", "Crimson Nova: inhale, explosion boom, second whoomph, crackle and rolling flame roar"),
    "magic/ice-shard-burst": (ice_shard_burst, "elemental", "Glacial Spire: shards grow with frost crunches, ice groan on the hit, sharp shatter accent on the peak"),
    "magic/lightning-strike": (lightning_strike, "elemental", "Heaven Splitter: crackle, two thunder cracks on the strike frames, long rolling thunder"),
    "magic/holy-pillar": (holy_pillar, "elemental", "Holy pillar: soft magic-circle air, warm radiant pillar burst, airy cross flash"),
    "magic/void-rift": (void_rift, "elemental", "Abyssal Maw: tearing swell, maw opens with a growl and shreds, burst on hit 2"),
    "magic/nature-thorn-bloom": (nature_thorn_bloom, "elemental", "Thornbloom Waltz: rustle and vine creak, thorn stabs on the hit, leaf burst accent on the peak"),
    "beams/radiant-beam": (radiant_beam, "beam", "Radiant beam: short charge, beam fires on hit frame, sustain, dissipation"),
    "projectiles/spirit-arrow": (spirit_arrow, "projectile", "Seamless spirit arrow flight loop (pair with release and hit-spark)"),
    "auras/battle-aura-gold": (battle_aura_gold, "aura", "Seamless golden aura loop: warm harmonic hum and air swell on the pulse frame, light crackle"),
    "abilities/charge-up": (charge_up, "ability", "Limit Surge: inhale, accelerating heartbeat thumps and wind vortex into a whoomph"),
    "abilities/buff-power-up": (buff_power_up, "ability", "Power buff: rising flames and ascending tones into a surge"),
    "abilities/debuff-curse": (debuff_curse, "ability", "Hexbind Brand: dissonant drone and whispers gather, sizzling brand slam on the peak frame, sinking cluster"),
}


def build(path):
    import pipeline
    fn, cat, desc = SPRITES[path]
    m = sprite_meta(path)
    ft = 1.0 / m["fps"]
    sync = m.get("sync", {})
    to_s = lambda f: round(f * ft, 4)
    hits = [to_s(h) for h in sync.get("hits", [])]

    def render():
        x, info = fn(m, ft)
        info = dict(info)
        if info.get("loop"):
            info["kind"] = "loop"
        if hits:
            info["transient_s"] = hits
        elif "peak" in sync and not info.get("loop"):
            info["transient_s"] = [to_s(sync["peak"])]
        return x, info

    base = {
        "name": path.split("/")[-1],
        "category": cat,
        "description": desc,
        "sprite": sprite_block(path, m),
        "playback": "Start sound at sprite frame 0; transients are placed on the sprite's hit/peak frames.",
        "source": "Procedural synthesis (numpy/scipy) by Echo SFX; no recorded samples",
        "license": "Original procedural work, no third-party material",
        "generator": "tools/build_sprites.py::" + fn.__name__,
    }
    k, mm, nv = pipeline.render_event(path, render, base, sprite=True)
    return k, mm["duration_s"], mm["max400_lufs"], mm["true_peak_dbtp"], mm["phone_loss_db"], nv


def sprite_block(path, m, repo="Evol3/Veilforge-Attacks"):
    ft = 1.0 / m["fps"]
    sync = m.get("sync", {})
    to_s = lambda f: round(f * ft, 4)
    return {
        "repo": repo,
        "path": path,
        "skill_name": m.get("skill_name"),
        "chant": m.get("chant"),
        "frames": m["frames"],
        "fps": m["fps"],
        "frame_ms": round(ft * 1000, 2),
        "sprite_duration_ms": m.get("duration_ms"),
        "loop": m.get("loop"),
        "sync_frames": sync,
        "sync_seconds": {k: ([to_s(v) for v in val] if isinstance(val, list) else to_s(val)) for k, val in sync.items()},
        "sprite_version": m.get("version"),
    }


def write_aliases():
    """Byte-identical reuse is not stored twice: the alias folder keeps only a meta.json pointing at the real sound."""
    import registry as reg
    for alias, real in reg.ALIASES.items():
        folder = os.path.join(ROOT, alias)
        os.makedirs(folder, exist_ok=True)
        for fn in os.listdir(folder):
            if fn.startswith("sound") and (fn.endswith(".wav") or fn.endswith(".ogg")):
                os.remove(os.path.join(folder, fn))
        with open(os.path.join(ROOT, real, "meta.json")) as f:
            rm = json.load(f)
        meta = {"schema_version": reg.SCHEMA_VERSION, "name": alias.split("/")[-1], "alias_of": real,
                "event_id": "sfx." + alias.replace("/", "."), "file": real + "/sound.ogg", "type": rm.get("type"),
                "loop": rm.get("loop"), "role": rm.get("role"), "bus": rm.get("bus"), "element": "light",
                "description": "Sustain loop for holding beams/radiant-beam (ping-pong frames 03-04). Same audio as " + real + "; no duplicate file is stored.",
                "license": rm.get("license"), "source": rm.get("source")}
        with open(os.path.join(folder, "meta.json"), "w") as f:
            json.dump(meta, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    for p in (sys.argv[1:] or list(SPRITES)):
        print("%-40s dur=%.2fs max400=%.1f tp=%.1f phone=%.1f variants=%d" % build(p))
    write_aliases()
