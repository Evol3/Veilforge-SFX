"""Forge FX batch 3: particles, stage, gacha and status sounds (Veilforge-Attacks issue #3).
One sound folder per sprite at the same path. Sprite-synced one-shots start at frame 0 with transients on
sync.hits / sync.peak. Loops are built from periodic (circular) material so the seam is sample-continuous.
Cue-only sprites (status loops whose hint asks for a one-shot on apply) get the apply cue in the sprite folder
and an optional faint loop in <sprite>/loop/. Particles whose hint says "none per particle" get no sound.
Usage: python tools/build_batch3.py [path ...]
"""
import json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from sfxsynth import *  # noqa
import build_core as bc
import build_sprites as bs
import pipeline

ATT = bs.ATT
ROOT = bc.ROOT
canvas = bs.canvas
fit = bs.fit
GAME_EL = {"fire": "flame", "water": "tide", "lightning": "storm", "nature": "bloom", "void": "void",
           "light": "light", "ice": "ice", "neutral": "neutral"}


def smeta(path):
    with open(os.path.join(ATT, path, "meta.json")) as f:
        return json.load(f)


# ------------------------------------------------------------------ loop helpers (circular)
def L_(seconds):
    return n_samples(seconds)


def tt(n):
    return np.arange(n) / SR


def per(f, seconds):
    """Nearest frequency that completes whole cycles in the loop (keeps tones seamless)."""
    return round(f * seconds) / seconds


def cplace(c, x, at):
    """Place x into a loop canvas, wrapping past the end back to the start."""
    n = len(c)
    p = int(round(at * SR)) % n
    x = np.asarray(x)
    idx = (p + np.arange(len(x))) % n
    np.add.at(c, idx, x)
    return c


def cpan(x, pos):
    x = np.asarray(x)
    if x.ndim == 2:
        x = x.mean(axis=1)
    a = (np.clip(pos, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1)


def stereo_loop(a, b):
    return np.stack([a, b], axis=1)


def loop_grains(n, r, count, fn, gain=(0.2, 1.0), pan=0.6):
    c = np.zeros((n, 2))
    dur = n / SR
    for i in range(count):
        g = fn(r)
        c = cplace(c, cpan(g, r.uniform(-pan, pan)), r.uniform(0, dur))
        c *= 1.0
    return c


def pnoise(n, r, lo, hi, tilt=0.0):
    return periodic_noise(n, r, lo, hi, tilt)


def cband(x, lo, hi):
    return bc.cfilt(bc.cfilt(x, "high", lo), "low", hi)


def pmod(n, cycles, depth, phase=0.0):
    return bc.periodic_env_mod(n, cycles, depth, phase)


def loop_out(y, extra=None):
    y = np.asarray(y)
    y = y if y.ndim == 2 else stereo_loop(y, y)
    info = dict(kind="loop")
    if extra:
        info.update(extra)
    return y, info


def tone(f, dur, decay, attack=0.004, partials=((1, 1.0), (2, 0.2), (3, 0.05))):
    t = t_axis(dur)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (decay / (1 + 0.6 * (k - 1)))) for k, a in partials)
    a = max(n_samples(attack), 1)
    y[:a] *= np.linspace(0, 1, a)
    return y


def tick(dur, r, lo=1500, hi=7000, tau=0.004):
    return noise_burst(dur, r, lo, hi, tau, attack=0.0003)


# ================================================================== particles
def shard_pickup(m, ft, s):
    """Rift Shard Get: shard pops up, a bright crystal glint on frame 4, soft airy sparkle tail as it bursts."""
    r = rng_for(3001)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.35
    c = canvas(total)
    c = place(c, band(white(pk, r), 1500, 6000) * env_swell(pk, 0.9) ** 1.5, 0.0, 0.25)
    c = place(c, crystal_touch(2637, 0.35, decay=0.07), pk, 0.8)
    c = place(c, crystal_touch(3520, 0.3, decay=0.05), pk + 0.004, 0.45)
    c = place(c, tick(0.02, r, 3000, 11000, 0.003), pk, 0.5)
    for i, f in enumerate([3136, 3951, 4699, 5274]):
        c = place(c, crystal_touch(f, 0.18, decay=0.035), pk + 0.1 + i * 0.045 + r.uniform(0, 0.01), 0.16)
    c = place(c, air_shimmer(0.4, r, 4000, 10000, 11) * env_exp(0.4, 0.12, 0.01), pk + 0.12, 0.12)
    return reverb(c, r, decay=0.5, mix=0.15), {"design": "Hint asked for a crystalline ping and chime tail: the shard is a crystal, so short crystal_touch glints (fast decay < 80 ms) are used, not bells or coins."}


# ================================================================== stage ambiences (quiet beds)
def ash_fall(m, ft, s):
    r = rng_for(3101)
    D = 6.4
    n = L_(D)
    wind = cband(pnoise(n, r, 60, 900, 0.6), 70, 700) * pmod(n, 2, 0.45)
    low = np.sin(2 * np.pi * per(58, D) * tt(n)) * 0.25 * pmod(n, 1, 0.5)
    crack = np.zeros(n)
    for i in range(46):
        g = tick(0.03, r, 1800, 8000, r.uniform(0.002, 0.006)) * r.uniform(0.2, 1.0)
        crack = cplace(crack, g, r.uniform(0, D))
    ash = cband(pnoise(n, r, 3000, 9000), 3500, 9000) * pmod(n, 3, 0.6) ** 2 * 0.12
    y = stereo_loop(wind + low + 0.35 * crack + ash, np.roll(wind, 700) + low + 0.3 * np.roll(crack, 1500) + ash)
    return loop_out(y * 0.9)


def snowfall_frost(m, ft, s):
    r = rng_for(3102)
    D = 6.4
    n = L_(D)
    wind = cband(pnoise(n, r, 150, 2500, 0.4), 180, 2200) * pmod(n, 2, 0.5, 0.7)
    breath = cband(pnoise(n, r, 2500, 8000), 2500, 7500) * pmod(n, 3, 0.7) ** 2 * 0.18
    y = stereo_loop(wind + breath, np.roll(wind, 1100) + np.roll(breath, 400))
    for i, f in enumerate([3136, 3520, 3951, 2794]):  # rare, tiny frost glints (ice crystal, subtle)
        at = 0.9 + i * 1.55 + r.uniform(-0.3, 0.3)
        y = cplace(y, cpan(crystal_touch(f, 0.35, decay=0.09), r.uniform(-0.6, 0.6)), at) * 1.0
        y[np.arange(len(y))] += 0  # keep shape
    gl = np.zeros(n)
    return loop_out(y)


def festival_lantern_sparks(m, ft, s):
    r = rng_for(3103)
    D = 6.4
    n = L_(D)
    t = tt(n)
    crowd = cband(pnoise(n, r, 200, 1400, 0.3), 250, 1300) * pmod(n, 3, 0.4)
    murmur = formant_like = cband(pnoise(n, r, 400, 1100), 450, 1000) * pmod(n, 5, 0.5, 1.1) * 0.6
    air = cband(pnoise(n, r, 2000, 6000), 2000, 6000) * pmod(n, 4, 0.6) * 0.08
    y = stereo_loop(crowd + murmur + air, np.roll(crowd, 900) + np.roll(murmur, 300) + air)
    # wooden festival clappers: two soft wood knocks now and then (wood, not metal)
    for at in (0.7, 2.35, 4.1, 5.6):
        k = wood_thunk(0.12, r, r.uniform(700, 900), 0.02)
        y = cplace(y, cpan(k, r.uniform(-0.7, 0.7)), at + r.uniform(-0.15, 0.15)) * 1.0
    for i in range(10):  # lantern spark crackles
        y = cplace(y, cpan(tick(0.02, r, 3000, 9000, 0.003) * 0.25, r.uniform(-0.8, 0.8)), r.uniform(0, D))
    return loop_out(y, {"design": "Hint asked for faint wind chimes; chimes are metal, so occasional soft wooden clappers and tiny spark crackles stand in for the festival."})


def void_wisps(m, ft, s):
    r = rng_for(3104)
    D = 6.4
    n = L_(D)
    t = tt(n)
    drone = sum(np.sin(2 * np.pi * per(f, D) * t + p) for f, p in ((55, 0), (82.4, 1.0), (110, 2.0), (116.5, 0.5))) * 0.25
    drone = cband(drone, 40, 600) * pmod(n, 2, 0.35)
    whisper = cband(pnoise(n, r, 900, 3500), 900, 3400) * pmod(n, 5, 0.8) ** 3 * 0.5
    shimmer = cband(pnoise(n, r, 3000, 8000), 3000, 8000) * pmod(n, 7, 0.9) ** 4 * 0.15
    sub = np.sin(2 * np.pi * per(36.7, D) * t) * 0.3
    y = stereo_loop(drone + sub + whisper, drone + sub + np.roll(whisper, 1600)) + stereo_loop(shimmer, np.roll(shimmer, 800))
    return loop_out(y)


def rain(m, ft, s):
    r = rng_for(3105)
    D = 4.0
    n = L_(D)
    hiss = cband(pnoise(n, r, 800, 9000, 0.2), 900, 8500)
    body = cband(pnoise(n, r, 200, 900), 200, 900) * 0.5
    drops = np.zeros(n)
    for i in range(int(260 * D)):
        ln = int(r.integers(40, 160))
        g = r.uniform(0.1, 1.0) ** 2 * r.standard_normal(ln) * np.exp(-np.arange(ln) / (ln / 5))
        drops = cplace(drops, g, r.uniform(0, D))
    drops = cband(drops, 1500, 8000)
    drops2 = np.roll(drops, 3333)
    swell = pmod(n, 2, 0.15)
    y = stereo_loop((hiss + body + 0.8 * drops) * swell, (np.roll(hiss, 500) + body + 0.8 * drops2) * swell)
    return loop_out(y, {"design": "Steady rain, no thunder (hint)."})


def boss_aura_rift(m, ft, s):
    r = rng_for(3106)
    D = 3.2  # 4 sprite loops (0.8 s each); heartbeat swell once per sprite loop
    n = L_(D)
    t = tt(n)
    rumble = cband(pnoise(n, r, 30, 300, 0.5), 32, 260) * 0.9
    drone = cband(sum(np.sin(2 * np.pi * per(f, D) * t + p) for f, p in ((41.2, 0), (61.7, 1.2), (87.3, 2.2))), 30, 400) * 0.4
    heart = np.zeros(n)
    for k in range(4):
        at = k * 0.8
        heart = cplace(heart, drum(0.35, 80, 38, 0.11, r, 0.5), at)
        heart = cplace(heart, drum(0.3, 72, 36, 0.1, r, 0.5) * 0.7, at + 0.22)
    growl_ = cband(pnoise(n, r, 200, 900), 220, 850) * pmod(n, 4, 0.7, -1.0) ** 2 * 0.35
    y = stereo_loop(rumble + drone + heart + growl_, np.roll(rumble, 600) + drone + heart + np.roll(growl_, 900))
    return loop_out(y, {"pulse_times_s": [round(k * 0.8, 3) for k in range(4)]})


# ================================================================== stage one-shots
def stage_entry_rift(m, ft, s):
    """Veil Tear: rising tearing shriek over frames 0-6, bright boom on the flash (frame 7), airy sparkle tail."""
    r = rng_for(3107)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.9
    c = canvas(total)
    t = t_axis(pk)
    tear = sweep_band(white(pk, r), 600, 5000, 0.9) * (t / pk) ** 1.6
    tear *= 0.7 + 0.3 * np.sign(np.sin(2 * np.pi * np.cumsum(glide(18, 60, pk)) / SR))
    c = place(c, tear, 0.0, 0.8)
    c = place(c, reverse(band(pink(pk, r), 150, 1500) * env_exp(pk, pk * 0.3)), 0.0, 0.5)
    c = place(c, impact_body_(1.0, r), pk, 1.0)
    c = place(c, sub_drop(120, 35, 1.0, 0.35, 2.5), pk, 0.8)
    c = place(c, band(white(0.25, r), 2000, 9000) * env_exp(0.25, 0.05, 0.0005), pk, 0.6)
    c = place(c, formant_choir(1.0, [146.8, 220, 293.7], r, "ah", 0.005) * env_exp(1.0, 0.3, 0.003), pk, 0.35)
    for i in range(12):
        c = place(c, tick(0.03, r, 3500, 10000, 0.006) * r.uniform(0.2, 0.6), pk + 0.08 + i * 0.06 + r.uniform(0, 0.02), 0.25 * (1 - i / 14))
    c = place(c, air_shimmer(1.0, r, 3000, 9000, 9) * env_exp(1.0, 0.3, 0.02), pk + 0.05, 0.15)
    return reverb(c, r, decay=1.2, mix=0.25), {"design": "Hint asked for a glassy sparkle tail; used unpitched airy sparkle ticks and shimmer instead (metal rule)."}


def impact_body_(dur, r):
    return bc.impact_body(dur, r, 140, 40, 0.25, crack=0.9, crack_band=(1000, 6000), drive=2.5)


def enemy_dissolve_ash(m, ft, s):
    """Ashen Unbinding: soft whump on frame 0, dry crumbling hiss rising with the ember front and fading."""
    r = rng_for(3108)
    sd = m["frames"] * ft
    total = sd + 0.4
    c = canvas(total)
    c = place(c, band(pink(0.3, r), 80, 700) * env_exp(0.3, 0.07, 0.002), 0.0, 0.9)
    c = place(c, sub_drop(110, 60, 0.3, 0.08), 0.0, 0.4)
    c = place(c, tick(0.03, r, 600, 3000, 0.006), 0.0, 0.3)
    t = t_axis(sd)
    u = t / sd
    hiss = band(white(sd, r), 1500, 7000) * np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** 1.2
    crumb = rubble(sd, r, 70, 600, 4000, 0.012, spread=sd * 0.95, seed_decay=0.6) * np.sin(np.pi * np.clip(u * 1.05, 0, 1))
    ember = crackle(sd, r, 70, 1200, 6000) * np.sin(np.pi * np.clip(u, 0, 1))
    c = place(c, hiss, 0.02, 0.45)
    c = place(c, crumb, 0.02, 0.55)
    c = place(c, ember, 0.05, 0.35)
    c = place(c, band(white(0.3, r), 2500, 8000) * env_exp(0.3, 0.08, 0.02), sd - 0.05, 0.15)
    return reverb(c, r, decay=0.6, mix=0.15), {}


# ================================================================== gacha
def summon_circle(m, ft, s):
    r = rng_for(3201)
    D = 2.0  # two sprite loops; heartbeat pulse on each sprite frame 0
    n = L_(D)
    t = tt(n)
    choir = bc.cfilt(formant_choir(D + 0.0, [110, 164.8, 220], r, "oo", 0.01), "low", 3000)
    choir = choir[:n] if len(choir) >= n else pad_to(choir, n)
    choir = choir * pmod(n, 2, 0.25)
    hum = np.sin(2 * np.pi * per(55, D) * t) * 0.25
    swirl = cband(pnoise(n, r, 1500, 6000), 1500, 6000) * pmod(n, 4, 0.7) * 0.08
    heart = np.zeros(n)
    for k in range(2):
        heart = cplace(heart, drum(0.3, 90, 45, 0.09, r, 0.4), k * 1.0)
        heart = cplace(heart, drum(0.25, 80, 42, 0.08, r, 0.4) * 0.6, k * 1.0 + 0.2)
    y = stereo_loop(choir + hum + swirl + 0.6 * heart, np.roll(choir, 800) + hum + np.roll(swirl, 500) + 0.6 * heart)
    return loop_out(y, {"pulse_times_s": [0.0, 1.0]})


def reveal_sr(m, ft, s):
    """SR = Spark, rebuilt from the fixed ui/reveal-spark (batch-03 fix): crisp airy attack tick, plucked E5 then
    plucked A5 landing on the peak (frame 3), both decaying quickly, and a light airy sparkle tail."""
    r = rng_for(3202)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.35
    c = canvas(total)
    c = place(c, noise_burst(0.04, r, 2500, 10000, 0.008, attack=0.0004), 0.0, 0.45)
    c = place(c, pluck(659.3, min(0.6, total), r, damp=0.996, bright=0.55), 0.0, 0.7)
    c = place(c, noise_burst(0.03, r, 3000, 11000, 0.006, attack=0.0004), pk, 0.35)
    c = place(c, pluck(880.0, total - pk, r, damp=0.9965, bright=0.6), pk, 0.75)
    c = place(c, pluck(1318.5, total - pk, r, damp=0.995, bright=0.4), pk, 0.15)
    tail = total - pk - 0.08
    rise = air_shimmer(tail, r, 3500, 11000, 9) * env_swell(tail, 0.8, 1.4) * np.linspace(1, 0.2, n_samples(tail))
    c = place(c, rise, pk + 0.08, 0.22)
    for i in range(7):
        c = place(c, noise_burst(0.025, r, 4500, 12000, 0.006, attack=0.0004) * (1 - i / 9), pk + 0.1 + i * 0.07 + r.uniform(0, 0.02), 0.16)
    c = filt(c, "high", 250)
    return reverb(c, r, decay=0.6, mix=0.15), {"design": "Batch-03 fix: rebuilt from the fixed ui/reveal-spark (the earlier version came from the old, rejected spark). Mapping sr=spark held until Raf decides."}


SSR_SHIMMER = 0.85  # airy shimmer/glitter gain for gacha SSR


def reveal_ssr(m, ft, s):
    """SSR = Blaze: four-note rise over frames 0-3 into a warm hit on the peak (frame 4), light thump, air tail."""
    r = rng_for(3203)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.55
    c = canvas(total)
    step = pk / 4
    c = bc._arp(c, [523.3, 659.3, 784.0], 0.0, step, 0.45, decay=0.18, length=0.45)
    c = place(c, soft_note(1046.5, 0.7, decay=0.28), pk, 0.6)
    c = place(c, sub_drop(130, 75, 0.3, 0.07, 1.2), pk, 0.35)
    c = place(c, tick(0.03, r, 1500, 6000, 0.006), pk, 0.3)
    c = place(c, formant_choir(0.8, [261.6, 392.0], r, "oo", 0.02) * env_exp(0.8, 0.28, 0.01), pk, 0.35)
    c = place(c, air_shimmer(0.7, r, 2000, 7000, 6) * env_exp(0.7, 0.22, 0.01), pk, 0.3)
    # batch-03 recheck: SSR must not be less sparkly than SR. Rising airy shimmer (4-11 kHz, unpitched) into the
    # frame-4 hit, a bright air burst on the hit, and a glitter tail of short airy grains. No ringing partials.
    rs = rng_for(3213)
    rise = band(white(pk + 0.02, rs), 4000, 11000) * np.linspace(0.05, 1.0, n_samples(pk + 0.02)) ** 1.6
    rise *= 0.6 + 0.4 * np.sin(2 * np.pi * 14 * t_axis(pk + 0.02))
    c = place(c, rise, 0.0, SSR_SHIMMER)
    c = place(c, air_shimmer(0.9, rs, 4500, 12000, 8) * env_exp(0.9, 0.3, 0.003), pk, SSR_SHIMMER * 1.1)
    c = place(c, noise_burst(0.06, rs, 4000, 12000, 0.015, attack=0.0005), pk, SSR_SHIMMER * 0.8)
    for i in range(12):
        at = pk + 0.06 + i * 0.055 + rs.uniform(0, 0.02)
        if at < total - 0.05:
            c = place(c, noise_burst(0.03, rs, 5000, 13000, 0.007, attack=0.0004) * (1 - i / 15), at, SSR_SHIMMER * 0.7)
    return reverb(c, r, decay=0.8, mix=0.2), {"design": "Grown from ui/reveal-blaze. Hint said 'matches sfx.eclipse'; agreed mapping is ssr=blaze."}


UR_AIR = 0.3


def reveal_ur(m, ft, s):
    """UR = Nova: rising whoosh / tearing crack over frames 0-4, a real hit with a 6-note rise on the peak (frame 5), choir and ember crackle tail."""
    r = rng_for(3204)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.75
    c = canvas(total)
    c = place(c, bc.whoosh(pk + 0.03, r, 400, 3000, peak=0.95), 0.0, 0.5)
    c = place(c, crackle(pk, r, 50, 1500, 7000) * np.linspace(0.2, 1, n_samples(pk)), 0.0, 0.3)
    c = place(c, bc.impact_body(0.5, r, 150, 55, 0.12, crack=0.5, crack_band=(1500, 6000)), pk, 0.6)
    c = place(c, sub_drop(120, 50, 0.5, 0.15, 2.0), pk, 0.45)
    c = bc._arp(c, [587.3, 740.0, 880.0, 1174.7, 1480.0, 1760.0], pk + 0.01, 0.055, 0.38, decay=0.25, length=0.6)
    c = place(c, formant_choir(1.1, [293.7, 440.0, 587.3], r, "ah", 0.01) * env_exp(1.1, 0.4, 0.01), pk, 0.5)
    c = place(c, air_shimmer(1.0, r, 2000, 8000, 7) * env_exp(1.0, 0.35, 0.01), pk, 0.45)
    c = place(c, crackle(0.9, r, 60, 1500, 8000) * env_exp(0.9, 0.3), pk + 0.05, 0.25)
    # optional polish (batch-03 recheck): gentle lift of the air band with unpitched ember-glitter grains
    rs = rng_for(3214)
    c = place(c, air_shimmer(1.2, rs, 5000, 12000, 8) * env_exp(1.2, 0.45, 0.005), pk, UR_AIR)
    for i in range(12):
        c = place(c, noise_burst(0.03, rs, 5000, 12000, 0.008, attack=0.0004) * (1 - i / 15), pk + 0.08 + i * 0.075 + rs.uniform(0, 0.02), UR_AIR * 0.6)
    return reverb(c, r, decay=1.0, mix=0.26), {"design": "Grown from ui/reveal-nova, with ember crackle for the crimson rift."}


LR_PRESENCE = 0.6


def reveal_lr(m, ft, s):
    """LR = Eclipse: quiet held breath and a deep heartbeat while the eclipse forms (0-6), rising shimmer on the diamond-ring
    bead, colossal choir hit on frame 7, second swell on 8, long star-shower tail."""
    r = rng_for(3205)
    h1, h2 = [h * ft for h in s["hits"]]
    total = m["frames"] * ft + 1.25
    c = canvas(total)
    t = t_axis(h1)
    c = place(c, formant_choir(h1, [73.4, 110.0], r, "oo", 0.15) * (t / h1) ** 1.5, 0.0, 0.6)
    c = place(c, reverse(bc.whoosh(h1, r, 3000, 300, peak=0.2, colour="pink")), 0.0, 0.45)
    c = place(c, drum(0.3, 70, 38, 0.1, r, 0.3), 0.08, 0.35)
    c = place(c, drum(0.3, 70, 38, 0.1, r, 0.3), 0.26, 0.45)
    c = place(c, air_shimmer(0.2, r, 2500, 9000, 12) * env_swell(0.2, 0.9), h1 - 0.2, 0.3)
    c = place(c, sub_drop(90, 28, 1.4, 0.45, 3.0), h1, 1.0)
    c = place(c, bc.impact_body(0.8, r, 140, 45, 0.2, crack=0.7, crack_band=(1200, 6000)), h1, 0.6)
    c = place(c, formant_choir(1.8, [146.8, 220, 293.7, 440, 587.3], r, "ah", 0.01) * env_exp(1.8, 0.7, 0.003), h1, 0.8)
    c = place(c, band(white(0.4, r), 2500, 9000) * env_exp(0.4, 0.1, 0.002), h1, 0.5)
    c = place(c, sub_drop(80, 35, 0.8, 0.3, 2.0), h2, 0.45)
    c = place(c, formant_choir(1.4, [220, 329.6, 440, 659.3], r, "oh", 0.03) * env_exp(1.4, 0.5, 0.01), h2, 0.45)
    c = bc._arp(c, [587.3, 740.0, 880.0, 1174.7, 1480.0, 1760.0], h2 + 0.03, 0.07, 0.28, decay=0.3, length=0.8)
    c = place(c, air_shimmer(1.8, r, 2000, 9000, 7) * env_exp(1.8, 0.6, 0.01), h1, 0.9)
    for i in range(22):  # star shower
        at = h2 + 0.15 + i * 0.06 + r.uniform(0, 0.03)
        c = place(c, tick(0.03, r, 4000, 11000, 0.008) * (1 - i / 26), at, 0.22)
    # optional polish (batch-03 recheck): LR is 77% below 250 Hz, so on a phone it read quieter than UR.
    # A subtle 500 Hz-3 kHz presence lift of the hit and tail (same signal, band-passed) keeps the weight but
    # gives phones a mid body. Level is re-set by the mastering stage, so M400 is unchanged.
    pres = band(band(c, 500, 3000), 500, 3000)
    c = c + LR_PRESENCE * pres
    return reverb(c, r, decay=1.6, mix=0.3), {"design": "Grown from ui/reveal-eclipse. Hint asked for a choir-and-bell hit; the bell is left out (metal rule), choir + sub burst carry it. Subtle mid presence added for phone playback."}


def card_flip_shine(m, ft, s):
    """Fortune Gleam: card flick, quick airy swish across frames 1-7, bright shine accent on the peak (frame 4), tiny tick on the corner sparkle (frame 7)."""
    r = rng_for(3206)
    pk = s["peak"] * ft
    c7 = 7 * ft
    total = m["frames"] * ft + 0.2
    c = canvas(total)
    c = place(c, cloth_flutter(0.06, r, 30, 800, 5000) * env_exp(0.06, 0.02, 0.001), 0.0, 0.5)
    c = place(c, bc.whoosh(c7, r, 1500, 6000, 2500, peak=pk / c7), ft, 0.45)
    c = place(c, air_shimmer(0.25, r, 3000, 10000, 10) * env_exp(0.25, 0.07, 0.0008), pk, 0.5)
    c = place(c, tick(0.03, r, 2500, 11000, 0.005), pk, 0.6)
    c = place(c, tick(0.02, r, 3500, 11000, 0.004), pk, 0.3)
    c = place(c, tick(0.015, r, 5000, 12000, 0.003), c7, 0.3)
    c = place(c, crystal_touch(5274, 0.1, decay=0.02), c7, 0.12)
    return reverb(c, r, decay=0.4, mix=0.12), {"design": "Hint asked for a tiny ting; a very short (<25 ms) glassy tick stands in, no ringing."}


# ================================================================== status
def atk_up(m, ft, s):
    """Valor Surge (apply cue): rising warm brass-like swell into a firm accent, ember crackle."""
    r = rng_for(3301)
    total = 0.8
    c = canvas(total + 0.2)
    T = 0.3
    t = t_axis(T)
    brass = sum(sweep_band(osc(f * (1 + 0.004 * np.sin(2 * np.pi * 5 * t)), T, "saw"), 300, 1800, 2.0) for f in (196.0, 246.9, 293.7))
    brass = brass + 0.6 * sum(filt(osc(f, T, "saw"), "low", 700) for f in (196.0, 246.9, 293.7))
    c = place(c, brass * (t / T) ** 1.3, 0.0, 0.25)
    c = place(c, bc.whoosh(T, r, 300, 1800, peak=0.95, colour="pink"), 0.0, 0.35)
    for i, f in enumerate([392.0, 493.9, 587.3]):
        c = place(c, filt(osc(f, 0.6, "saw"), "low", 2200) * env_exp(0.6, 0.22, 0.004), T, 0.22)
    c = place(c, drum(0.3, 130, 70, 0.07, r, 0.6), T, 0.6)
    c = place(c, tick(0.03, r, 1200, 5000, 0.006), T, 0.35)
    c = place(c, crackle(0.5, r, 60, 1500, 7000) * env_exp(0.5, 0.15), T + 0.02, 0.25)
    return reverb(c, r, decay=0.6, mix=0.18), {"transient_s": [T], "design": "Apply one-shot (hint: rising brass swell). Sprite loops visually; no loop sound made (hint: loop none or very faint)."}


def guard_break(m, ft, s):
    """Sundered Guard (apply cue): shield cracks - a hard crack, a short dull metal clank (armour is metal), falling tone."""
    r = rng_for(3302)
    total = 0.9
    c = canvas(total)
    c = place(c, tick(0.05, r, 800, 7000, 0.008), 0.0, 0.8)
    c = place(c, ice_crunch(0.12, r, 0.02), 0.0, 0.5)
    # short damped plate modes (fast decay, no long ring)
    t = t_axis(0.5)
    plate = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((410, 1.0, 0.09), (793, 0.6, 0.06), (1290, 0.4, 0.04), (1870, 0.25, 0.025)))
    c = place(c, plate, 0.012, 0.5)
    c = place(c, drum(0.3, 150, 80, 0.06, r, 0.5), 0.0, 0.5)
    for i in range(5):  # falling shards
        c = place(c, tick(0.03, r, 1500, 6000, 0.005) * 0.5, 0.12 + i * 0.07 + r.uniform(0, 0.02), 0.3 * (1 - i / 6))
    c = place(c, tone(220, 0.5, 0.18) * 1.0, 0.05, 0.0)
    dn = t_axis(0.5)
    c = place(c, np.sin(2 * np.pi * np.cumsum(glide(330, 180, 0.5)) / SR) * env_exp(0.5, 0.15, 0.01), 0.08, 0.25)
    return reverb(c, r, decay=0.6, mix=0.18), {"transient_s": [0.0], "design": "Apply one-shot (hint: metallic crack + clank). Short, damped plate tone: guard/shield is metal, so a brief metal clank is appropriate; decays in < 150 ms."}


def riptide_mark(m, ft, s):
    """Riptide Mark (apply cue): water droplet ping and a click-lock as the reticle snaps on."""
    r = rng_for(3303)
    total = 0.75
    c = canvas(total)
    c = place(c, bubble(900, 0.18, tau=0.05, rise=0.5), 0.0, 0.7)
    c = place(c, bubble(1350, 0.14, tau=0.04, rise=0.6), 0.07, 0.45)
    c = place(c, splash(0.25, r, 0.05, 800, 6000), 0.0, 0.25)
    lk = 0.2  # reticle lock
    c = place(c, wood_thunk(0.06, r, 1200, 0.01), lk, 0.45)
    c = place(c, tick(0.015, r, 2000, 6000, 0.003), lk, 0.35)
    c = place(c, bubbles(0.35, r, 8, 600, 1800), lk + 0.03, 0.2)
    return reverb(c, r, decay=0.5, mix=0.15), {"transient_s": [0.0, lk], "design": "Apply one-shot (hint: watery ping + click-lock). Loop: none."}


def frozen(m, ft, s):
    """Glacial Shackle (apply cue): crackling ice-lock, frost crunch closing, subtle short crystal touch."""
    r = rng_for(3304)
    total = 0.85
    c = canvas(total)
    for i in range(6):
        c = place(c, ice_crunch(0.08, r, 0.012), i * 0.025 + r.uniform(0, 0.008), 0.3 + 0.1 * i)
    lk = 0.15
    c = place(c, ice_crunch(0.2, r, 0.03), lk, 0.9)
    c = place(c, wood_thunk(0.12, r, 260, 0.025), lk, 0.4)
    c = place(c, crystal_touch(3136, 0.3, decay=0.06), lk, 0.3)
    c = place(c, band(white(0.5, r), 4000, 12000) * env_exp(0.5, 0.15, 0.01), lk, 0.15)
    return reverb(c, r, decay=0.6, mix=0.18), {"transient_s": [0.0, lk], "design": "Apply one-shot (hint: crackling ice-lock). Hint's faint glassy loop tinkle not made: status loops should not compete with combat."}


def burn(m, ft, s):
    """Cinder Brand: soft looping flame crackle while burning."""
    r = rng_for(3305)
    D = 2.667  # 4 sprite loops
    n = L_(D)
    bed = cband(pnoise(n, r, 150, 1500, 0.4), 150, 1400) * pmod(n, 3, 0.35)
    cr = np.zeros(n)
    for i in range(int(45 * D)):
        cr = cplace(cr, tick(0.025, r, 1200, 8000, r.uniform(0.002, 0.006)) * r.uniform(0.2, 1.0) ** 1.5, r.uniform(0, D))
    hiss = cband(pnoise(n, r, 3000, 9000), 3000, 9000) * pmod(n, 5, 0.6) * 0.12
    cr2 = 0.6 * cr + 0.4 * np.roll(cr, 2100)  # narrower stereo: keep the mono fold within 3 dB
    y = stereo_loop(0.6 * bed + cr + hiss, 0.6 * np.roll(bed, 400) + cr2 + hiss)
    return loop_out(y)


def burn_tick(m, ft, s):
    r = rng_for(3306)
    c = canvas(0.3)
    c = place(c, band(white(0.22, r), 1500, 8000) * env_exp(0.22, 0.05, 0.001), 0.0, 0.8)
    c = place(c, crackle(0.2, r, 120, 2000, 9000) * env_exp(0.2, 0.05), 0.0, 0.5)
    c = place(c, band(pink(0.15, r), 200, 1200) * env_exp(0.15, 0.04, 0.001), 0.0, 0.4)
    return c, {"transient_s": [0.0]}


def heal_sparkle(m, ft, s):
    """Verdant Mend: soft breathy rise, warm plucked harp-like glissando brightest on frame 3, leaf shimmer. No bells."""
    r = rng_for(3307)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.45
    c = canvas(total)
    c = place(c, reverse(band(pink(pk, r), 400, 3000) * env_exp(pk, pk * 0.4)), 0.0, 0.3)
    notes = [523.3, 659.3, 784.0, 1046.5, 1318.5]
    step = pk / 4
    for i, f in enumerate(notes):
        g = 0.35 + 0.12 * i
        c = place(c, pluck(f, 0.55, r, damp=0.995, bright=0.35), i * step, g)
    c = place(c, formant_choir(0.7, [261.6, 329.6, 392.0], r, "oh", 0.05) * env_exp(0.7, 0.3, 0.02), pk, 0.3)
    c = place(c, pluck(1568.0, 0.5, r, damp=0.995, bright=0.3), pk + 0.1, 0.25)
    c = place(c, cloth_flutter(0.5, r, 18, 2500, 7000) * env_exp(0.5, 0.18, 0.02), pk + 0.05, 0.12)
    return reverb(c, r, decay=0.9, mix=0.22), {"design": "Hint asked for a harp/chime glissando; harp is kept (plucked string, damped), chime left out. Not coin-like: no metallic partials."}


def level_up(m, ft, s):
    """Ascension Pillar: rising arpeggio that lands on a bright warm accent on frame 4, airy sparkle, rising pillar whoosh."""
    r = rng_for(3308)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.6
    c = canvas(total)
    notes = [392.0, 523.3, 659.3, 784.0]
    step = pk / 4
    for i, f in enumerate(notes):
        c = place(c, soft_note(f, 0.4, decay=0.14), i * step, 0.45)
    c = place(c, bc.whoosh(pk + 0.02, r, 400, 2500, peak=0.95, colour="pink"), 0.0, 0.3)
    for f in (1046.5, 1318.5, 1568.0):
        c = place(c, soft_note(f, 0.9, decay=0.35), pk, 0.4)
    c = place(c, tick(0.03, r, 2500, 9000, 0.005), pk, 0.3)
    c = place(c, formant_choir(0.9, [261.6, 392.0, 523.3], r, "ah", 0.01) * env_exp(0.9, 0.35, 0.01), pk, 0.3)
    c = place(c, air_shimmer(0.8, r, 3000, 9000, 8) * env_exp(0.8, 0.25, 0.01), pk, 0.25)
    return reverb(c, r, decay=0.9, mix=0.22), {}


def star_up(m, ft, s):
    """Pact Star Awakening: rising airy shimmer into a bright star accent on frame 4, five small twinkles as the mini-stars fly out (8-10)."""
    r = rng_for(3309)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.5
    c = canvas(total)
    c = place(c, air_shimmer(pk, r, 2500, 9000, 12) * env_swell(pk, 0.95) ** 1.5, 0.0, 0.5)
    c = place(c, reverse(band(white(pk, r), 1500, 6000) * env_exp(pk, pk * 0.3)), 0.0, 0.25)
    for f in (880.0, 1318.5, 1760.0):
        c = place(c, soft_note(f, 0.8, decay=0.3), pk, 0.4)
    c = place(c, tick(0.03, r, 3000, 10000, 0.005), pk, 0.35)
    c = place(c, drum(0.2, 160, 90, 0.05, r, 0.4), pk, 0.25)
    for i in range(5):
        at = (8 + i * 0.5) * ft
        c = place(c, tick(0.02, r, 4000 + 600 * i, 12000, 0.005), at, 0.3)
        c = place(c, soft_note(2093 * (1 + 0.12 * i), 0.2, decay=0.06), at, 0.18)
    return reverb(c, r, decay=0.7, mix=0.2), {"design": "Hint asked for a glassy shimmer and star-ping; used airy shimmer and warm soft notes (no ringing glass)."}


# path -> (fn, category, description, sprite path for meta, loop?)
B3 = {
    "particles/shard-pickup": (shard_pickup, "particle", "Rift Shard Get: crystal glint on frame 4, soft sparkle tail", "particles/shard-pickup"),
    "stage/ash-fall": (ash_fall, "stage", "Ashfall ambience loop: low wind, faint crackle", "stage/ash-fall"),
    "stage/snowfall-frost": (snowfall_frost, "stage", "Hoarfrost ambience loop: soft cold wind, rare tiny frost glints", "stage/snowfall-frost"),
    "stage/festival-lantern-sparks": (festival_lantern_sparks, "stage", "Lantern festival ambience loop: distant crowd murmur, occasional wooden clappers, spark crackles", "stage/festival-lantern-sparks"),
    "stage/void-wisps": (void_wisps, "stage", "Hollow rift ambience loop: low eerie drone, whispery shimmers", "stage/void-wisps"),
    "stage/rain": (rain, "stage", "Rain ambience loop: steady rain hiss and droplets, no thunder", "stage/rain"),
    "stage/boss-aura-rift": (boss_aura_rift, "stage", "Riftborn Dread loop: deep rumble with a heartbeat swell every 0.8 s sprite loop", "stage/boss-aura-rift"),
    "stage/stage-entry-rift": (stage_entry_rift, "stage", "Veil Tear: rising tearing shriek, bright boom on the frame 7 flash, airy sparkle tail", "stage/stage-entry-rift"),
    "stage/enemy-dissolve-ash": (enemy_dissolve_ash, "stage", "Ashen Unbinding: soft whump on frame 0, dry crumbling hiss rising and fading", "stage/enemy-dissolve-ash"),
    "gacha/summon-circle": (summon_circle, "gacha", "Altar of Binding loop: low choir hum with a soft heartbeat pulse each sprite loop", "gacha/summon-circle"),
    "gacha/reveal-sr": (reveal_sr, "gacha", "SR reveal (Spark tier): two soft notes, second on the peak frame 3", "gacha/reveal-sr"),
    "gacha/reveal-ssr": (reveal_ssr, "gacha", "SSR reveal (Blaze tier): rising notes into a warm hit on frame 4, air tail", "gacha/reveal-ssr"),
    "gacha/reveal-ur": (reveal_ur, "gacha", "UR reveal (Nova tier): whoosh and ember crackle, hit and six-note rise on frame 5, choir tail", "gacha/reveal-ur"),
    "gacha/reveal-lr": (reveal_lr, "gacha", "LR reveal (Eclipse tier): held breath and heartbeat, colossal choir hit on frame 7, swell on 8, star-shower tail", "gacha/reveal-lr"),
    "gacha/card-flip-shine": (card_flip_shine, "gacha", "Fortune Gleam: card flick, airy swish, shine accent on frame 4, tiny tick on frame 7", "gacha/card-flip-shine"),
    "status/atk-up": (atk_up, "status", "Valor Surge apply cue: rising warm brass swell into an accent", "status/atk-up"),
    "status/guard-break": (guard_break, "status", "Sundered Guard apply cue: crack and short damped metal clank", "status/guard-break"),
    "status/riptide-mark": (riptide_mark, "status", "Riptide Mark apply cue: water droplet ping and click-lock", "status/riptide-mark"),
    "status/frozen": (frozen, "status", "Glacial Shackle apply cue: crackling ice-lock", "status/frozen"),
    "status/burn": (burn, "status", "Cinder Brand loop: soft flame crackle", "status/burn"),
    "status/burn/tick": (burn_tick, "status", "Burn damage tick: short sizzle", "status/burn"),
    "status/heal-sparkle": (heal_sparkle, "status", "Verdant Mend: warm plucked glissando, brightest on frame 3", "status/heal-sparkle"),
    "status/level-up": (level_up, "status", "Ascension Pillar: rising arpeggio into a bright accent on frame 4", "status/level-up"),
    "status/star-up": (star_up, "status", "Pact Star Awakening: rising shimmer, star accent on frame 4, five twinkles", "status/star-up"),
}
NO_SOUND = {
    "particles/ember-mote": "sfx_hint: none per particle (ambient crackle comes from the stage loop)",
    "particles/snowflake": "sfx_hint: none per particle",
    "particles/rift-mote": "sfx_hint: none per particle",
    "particles/ink-petal": "sfx_hint: none per particle (soft paper flutter if anything)",
}


def build(path):
    fn, cat, desc, sp_path = B3[path]
    m = smeta(sp_path)
    ft = 1.0 / m["fps"]
    s = m.get("sync", {})

    def render():
        x, info = fn(m, ft, s)
        info = dict(info)
        if info.get("kind") != "loop" and "transient_s" not in info and not path.endswith("/tick"):
            hits = [round(h * ft, 4) for h in s.get("hits", [])]
            if hits:
                info["transient_s"] = hits
            elif "peak" in s:
                info["transient_s"] = [round(s["peak"] * ft, 4)]
        return x, info

    base = {
        "name": path.split("/")[-1],
        "category": cat,
        "description": desc,
        "sfx_hint": m.get("sfx_hint"),
        "sprite": bs.sprite_block(sp_path, m),
        "playback": "Start sound at sprite frame 0; transients are placed on the sprite's hit/peak frames."
                    if not path.endswith("/tick") else "Play on each burn damage tick (game timing).",
        "source": "Procedural synthesis (numpy/scipy) by Echo SFX; no recorded samples",
        "license": "Original procedural work, no third-party material",
        "generator": "tools/build_batch3.py::" + fn.__name__,
    }
    if path.endswith("/tick"):
        base["sprite_note"] = "Extra cue for status/burn damage ticks; not tied to a sprite frame."
    k, mm, nv = pipeline.render_event(path, render, base, sprite=True)
    return k, mm["duration_s"], mm["max400_lufs"], mm["true_peak_dbtp"], mm["phone_loss_db"], nv


if __name__ == "__main__":
    for p in (sys.argv[1:] or list(B3)):
        print("%-40s dur=%.2fs max400=%.1f tp=%.1f phone=%.1f variants=%d" % build(p))
