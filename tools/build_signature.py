"""Character signature sounds, mirrored from Veilforge-Attacks signature/<character>/<effect>/ (study/06).
Each recipe reads the sprite's meta.json (frames, fps, sync) and puts transients on sync.hits / sync.peak.
Each character has a recognisable motif inside the shared element palettes (study/03 s3):
  Nyxara = descending 'oo' moon choir + deep boom          Homura = synthetic dragon growl + fire
  Beniko = stylised phoenix cry + wing-flap whoomphs        Emiri = wind whistle cyclone + leaves
  Garan = wooden prayer beads + slow orbiting earth hum     Hotaru = rain patter + soft warm firefly notes
  Jin = constant rain + iaido draws + steam hiss            Kohaku = ribbon flutters + wooden two-note
  Kuroha = sound drains to silence, one dry cut             Mao = rising triple cut on taiko-like drum hits
  Mio = water drop, wave surge and crash with leaf rustle   Mizuki = three cuts with water flicks, then the tide
  Renka = spinning blade whirr + lotus bloom chord          Seraphine = ink drip, quill scratch, page-closing thump
  Shiden = rifle crack + electric line + ash hiss           Shirase = blade draw, two heavy cuts, minor 'requiem' choir
  Vorr = real chain rattle/clang (metal is correct) + thunder
Usage: python tools/build_signature.py [signature/<character>/<effect> ...]
"""
import glob, json, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from sfxsynth import *  # noqa
import build_core as bc
import build_sprites as bs
import pipeline

ATT = bs.ATT
ROOT = bc.ROOT
fit = bs.fit
GAME_EL = {"fire": "flame", "water": "tide", "lightning": "storm", "nature": "bloom", "void": "void", "light": "light", "neutral": "neutral"}


def smeta(path):
    with open(os.path.join(ATT, path, "meta.json")) as f:
        return json.load(f)


def game_element(m):
    mm = re.search(r"data\.ts:\s*(\w+)", m.get("element_source") or "")
    return mm.group(1) if mm else GAME_EL.get(m.get("element"), "neutral")


def C(total):
    return np.zeros(n_samples(total))


def cut(c, r, t, base=2800, lead=0.05, wg=0.55, sg=0.8, decay=0.06, heavy=False):
    """Blade cut landing exactly on t: short whoosh lead-in, a short blade shing, a crisp edge tick."""
    a = max(t - lead, 0.0)
    L = max(t - a, 0.01) + 0.008
    c = place(c, fit(bc.whoosh(L, r, 600, 3400, peak=0.85), L, 0.006), a, wg)
    c = place(c, bc.shing(0.4 if heavy else 0.25, r, base, 1.0, decay), t, sg)
    c = place(c, noise_burst(0.05, r, 1500, 7000, 0.006, attack=0.0003), t, 0.4)
    if heavy:
        c = place(c, sub_drop(150, 60, 0.25, 0.05), t, 0.5)
        c = place(c, band(pink(0.15, r), 200, 1200) * env_exp(0.15, 0.03, 0.001), t, 0.5)
    return c


def moon_motif(dur, r, f0, f1):
    """Nyxara's motif: an 'oo' choir chord gliding (descending = falling moon)."""
    t = t_axis(dur)
    src = np.zeros(len(t))
    for ratio in (1.0, 1.5, 2.0):
        for det in (-0.006, 0.0, 0.007):
            f = glide(f0 * ratio, f1 * ratio, dur, 0.7) * (1 + det)
            ph = np.cumsum(f) / SR
            src += 2 * (ph % 1.0) - 1
    y = band(src, 260, 400, 2) + 0.45 * band(src, 650, 950, 2) + 0.12 * band(src, 2000, 2600, 2)
    return y / 9


def puff(dur, r, lo=150, hi=2500, tau=0.1):
    return band(pink(dur, r), lo, hi) * env_exp(dur, tau, 0.003)


def grains(c, r, t0, t1, count, lo=600, hi=3500, gain=0.2):
    for _ in range(count):
        t = r.uniform(t0, t1)
        c = place(c, band(white(0.05, r), lo, hi) * env_exp(0.05, 0.008, 0.0005), t, gain * np.exp(-2 * (t - t0)))
    return c


# ------------------------------------------------------------------ Nyxara Mikazuki (LR, void)
def moonhunt_eclipse_charge(m, ft, s):
    r = rng_for(2101)
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.7
    c = C(total)
    t = t_axis(pk)
    c = place(c, filt(osc(glide(45, 90, pk), pk, "saw"), "low", 400) * (t / pk), 0.0, 0.35)
    c = place(c, formant_choir(pk, [110, 164.8, 220], r, "oo", pk * 0.8) * (t / pk) ** 1.5, 0.0, 0.9)
    c = place(c, reverse(band(white(pk, r), 1500, 6000) * env_exp(pk, pk * 0.3)), 0.0, 0.3)
    c = place(c, puff(0.5, r, 200, 3000, 0.1), pk, 0.7)
    c = place(c, formant_choir(0.9, [220, 277.2, 329.6, 440], r, "ah", 0.004) * env_exp(0.9, 0.3, 0.003), pk, 0.9)
    c = place(c, sub_drop(100, 45, 0.5, 0.12), pk, 0.5)
    c = place(c, moon_motif(0.5, r, 330, 220) * env_exp(0.5, 0.2, 0.01), pk + 0.08, 0.6)
    c = place(c, band(white(0.6, r), 800, 4000) * env_exp(0.6, 0.25, 0.01), pk + 0.05, 0.12)
    return reverb(c, r, decay=1.4, mix=0.28), {"design": "Hint asked for a glassy chime on the corona flash; a warm 'ah' choir stab is used instead (metal/glass only for metal, study/02)."}


def moonfall(m, ft, s):
    r = rng_for(2102)
    h = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 1.5
    c = C(total)
    c = place(c, formant_choir(0.25, [110, 164.8], r, "oo", 0.2) * env_swell(0.25, 0.9), 0.0, 0.5)
    dive = 2 * ft
    dl = h[0] - dive + 0.02
    c = place(c, sweep_band(white(dl, r), 4000, 500, 1.2) * env_swell(dl, 0.9), dive, 0.6)
    c = place(c, moon_motif(dl + 0.05, r, 440, 220) * env_swell(dl + 0.05, 0.8), dive, 0.5)
    c = place(c, rubble(0.2, r, 10, 300, 2500, 0.02) + pad_to(band(white(0.06, r), 800, 4000) * env_exp(0.06, 0.01, 0.0005), n_samples(0.2)), h[0], 0.7)
    c = place(c, sub_drop(140, 70, 0.2, 0.04), h[0], 0.4)
    for hh, g in ((h[0], 0.6), (h[1], 0.7), (h[2], 0.6)):  # sharp onsets so hits read on frames 3, 4 and 5, not ~25 ms late
        c = place(c, noise_burst(0.03, r, 1200, 7000, 0.005, attack=0.0002), hh, g)
    c = place(c, bc.impact_body(1.6, r, 120, 28, 0.5, crack=1.0, crack_band=(900, 5000), drive=3.0), h[1], 1.0)
    c = place(c, formant_choir(1.5, [146.8, 220, 293.7, 349.2], r, "ah", 0.003) * env_exp(1.5, 0.45, 0.003), h[1], 1.0)
    c = place(c, band(white(0.4, r), 1500, 8000) * env_exp(0.4, 0.06, 0.001), h[1], 0.5)
    c = place(c, sub_drop(80, 30, 1.2, 0.4, 2.5) + pad_to(growl(0.8, 55, 38, r, 22, (250, 800)) * env_exp(0.8, 0.3, 0.004), n_samples(1.2)), h[2], 0.7)
    c = place(c, formant_choir(1.2, [73.4, 110, 146.8], r, "oo", 0.02) * env_exp(1.2, 0.5, 0.01), 6 * ft, 0.5)
    c = grains(c, r, 7 * ft, 9 * ft, 10, 700, 4000, 0.25)
    c = place(c, band(pink(1.6, r), 35, 300) * env_exp(1.6, 0.7, 0.1), 9 * ft, 0.5)
    c = place(c, band(white(1.2, r), 1000, 5000) * env_exp(1.2, 0.4, 0.05), 9 * ft, 0.08)
    return reverb(c, r, decay=1.8, mix=0.3), {"design": "Retimed sprite v2 (12 f @ 12 fps, hits 3/4/5). 'Ringing eclipse tone' is a low 'oo' choir hum, not a bell; crystal shards are dull brittle grains. The f4 choir stab is the same 'ah' minor stab as ults/crescent-ultimate/release, so the generic ultimate and Moonfall share a family."}


# ------------------------------------------------------------------ flame
def dragonwake(m, ft, s):
    r = rng_for(2201)
    h1, h2 = [x * ft for x in s["hits"]]
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.9
    c = C(total)
    t = t_axis(h1)
    c = place(c, band(pink(h1, r), 40, 300) * (t / h1), 0.0, 0.5)
    c = place(c, crackle(h1, r, 60, 1000, 5000) * (t / h1), 0.0, 0.25)
    c = place(c, bc.whoosh(0.3, r, 300, 2000, peak=0.6, colour="pink"), max(h1 - 0.07, 0), 0.5)
    c = place(c, growl(0.7, 95, 68, r, rough=30, formant=(350, 1200)) * env_swell(0.7, 0.2, 1.3), h1 - 0.03, 1.0)
    c = place(c, noise_burst(0.1, r, 300, 3000, 0.02), h1, 0.6)
    c = place(c, puff(0.5, r, 120, 2000, 0.1), pk, 0.6)
    c = place(c, bc.impact_body(1.0, r, 120, 35, 0.3, crack=0.8, crack_band=(500, 3500), drive=3.0), h2, 1.0)
    c = place(c, noise_burst(1.0, r, 300, 3000, 0.12), h2, 0.6)
    c = place(c, crackle(0.9, r, 70, 1500, 6000) * env_exp(0.9, 0.35), h2 + 0.03, 0.3)
    c = place(c, band(white(0.8, r), 3000, 8000) * env_exp(0.8, 0.3, 0.01), h2 + 0.03, 0.08)
    return reverb(c, r, decay=1.0, mix=0.22), {"design": "Dragon roar is a synthetic saw growl with formant sweep (no animal recording)."}


def crimson_phoenix_ascension(m, ft, s):
    r = rng_for(2202)
    h1, h2 = [x * ft for x in s["hits"]]
    pk = s["peak"] * ft
    total = m["frames"] * ft + 0.8
    c = C(total)
    c = place(c, bc.whoosh(h1 + 0.02, r, 300, 2500, peak=0.85, colour="pink"), 0.0, 0.5)
    c = place(c, puff(0.12, r, 150, 1500, 0.03), h1, 0.9)
    c = place(c, puff(0.12, r, 150, 1500, 0.03), h1 + 0.045, 0.6)
    c = place(c, soar_cry(0.6, 800, 1250, 700, r), pk - 0.03, 0.5)
    c = place(c, puff(0.5, r, 200, 3000, 0.1), pk, 0.7)
    c = place(c, sub_drop(130, 50, 0.5, 0.12, 2.0), h2, 0.7)
    c = place(c, band(white(0.25, r), 300, 2000) * env_exp(0.25, 0.04, 0.001), h2, 0.6)
    c = place(c, crackle(0.8, r, 90, 1500, 6500) * env_exp(0.8, 0.3), h2 - 0.03, 0.35)
    return reverb(c, r, decay=1.1, mix=0.25), {"design": "Phoenix cry is a stylised gliding synth voice band-limited to 0.6-3.5 kHz; the 'shockwave ring' is a thump, not a metallic ring."}


def rain_cut(m, ft, s):
    r = rng_for(2203)
    h1, h2 = [x * ft for x in s["hits"]]
    fl = 3 * ft
    total = m["frames"] * ft + 0.9
    c = C(total)
    rain = rain_patter(total, r, 200) * np.concatenate([np.ones(n_samples(total - 0.5)), np.linspace(1, 0, n_samples(total) - n_samples(total - 0.5))])
    c = place(c, rain, 0.0, 0.22)
    c = cut(c, r, h1, 3000, 0.045, decay=0.045)
    c = cut(c, r, h2, 3300, 0.03, sg=0.85, decay=0.05)
    c = place(c, puff(0.5, r, 150, 2500, 0.09), fl, 0.8)
    c = place(c, band(white(0.8, r), 2500, 8000) * env_exp(0.8, 0.25, 0.01), fl, 0.3)
    c = place(c, sub_drop(130, 55, 0.4, 0.1), fl, 0.4)
    return reverb(c, r, decay=0.8, mix=0.18), {"design": "Rain bed runs through every frame (his rain never stops); steam hiss where the flare meets the rain."}


# ------------------------------------------------------------------ bloom
def jade_tempest_cleave(m, ft, s):
    r = rng_for(2301)
    h1, h2 = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 0.7
    c = C(total)
    c = place(c, cloth_flutter(0.1, r, 30, 1500, 7000), 0.0, 0.3)
    c = cut(c, r, h1, 2600, 0.05, decay=0.05)
    c = place(c, wind_whistle(0.5, r, 700, 1500, 0.3) * env_swell(0.5, 0.35), h1 + 0.01, 0.5)
    c = place(c, band(pink(0.5, r), 200, 1500) * env_swell(0.5, 0.35), h1 + 0.01, 0.5)
    c = place(c, puff(0.4, r, 200, 3000, 0.08), h2, 0.8)
    c = place(c, sub_drop(150, 70, 0.3, 0.06), h2, 0.35)
    c = place(c, bc.shing(0.2, r, 3000, 1.0, 0.04), h2, 0.4)
    c = place(c, cloth_flutter(0.6, r, 26, 1500, 7000) * env_exp(0.6, 0.2), h2 + 0.02, 0.4)
    return reverb(c, r, decay=0.8, mix=0.2), {}


def planet_bead(m, ft, s):
    r = rng_for(2302)
    h1, h2 = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 0.9
    hum = formant_choir(total, [98, 147], r, "oh", 0.25) * env_swell(total, 0.35, 1.2)
    t = t_axis(total)
    st = pan(hum, 0.6 * np.sin(2 * np.pi * 1.2 * t))
    c = C(total)
    for i, tt in enumerate([0.03, 0.09, 0.15, 0.2]):
        c = place(c, wood_thunk(0.08, r, 520 + 60 * i, 0.012), tt, 0.3)
    c = place(c, formant_choir(0.8, [196, 246.9, 293.7], r, "oh", 0.01) * env_exp(0.8, 0.3, 0.003), h1, 0.8)
    c = place(c, sub_drop(110, 60, 0.3, 0.08) + band(pink(0.3, r), 100, 600) * env_exp(0.3, 0.05, 0.002), h1, 0.5)
    c = place(c, wood_thunk(0.15, r, 300, 0.03), h1, 0.4)
    c = place(c, band(white(0.7, r), 800, 5000) * env_swell(0.7, 0.2), h2, 0.25)
    c = place(c, soft_note(587.3, 0.8, decay=0.35), h2, 0.2)
    c = place(c, wood_thunk(0.1, r, 700, 0.02), h2, 0.35)  # bead click so the light column lands on its frame
    out = mix((c, 1), (st, 0.5))
    return reverb(out, r, decay=1.3, mix=0.28), {"design": "Heal: calm, quieter than attack signatures. Beads are wooden (prayer beads), no metal; one gentle tonal accent on the light column."}


def ribbon_theft(m, ft, s):
    r = rng_for(2303)
    hit = s["hits"][0] * ft
    total = m["frames"] * ft + 0.6
    c = C(total)
    for i, tt in enumerate([0.0, 0.08, 0.16]):
        c = place(c, cloth_flutter(0.12, r, 30 + 6 * i, 600, 4500) * env_swell(0.12, 0.6), tt, 0.5)
    c = place(c, band(white(0.05, r), 800, 6000) * env_exp(0.05, 0.006, 0.0003), hit, 0.9)
    c = place(c, sub_drop(180, 90, 0.2, 0.04), hit, 0.4)
    c = place(c, band(pink(0.2, r), 200, 1200) * env_exp(0.2, 0.03, 0.001), hit, 0.5)
    h4 = 4 * ft
    c = place(c, soft_note(523.3, 0.4, decay=0.15) + 0.3 * wood_thunk(0.4, r, 523.3, 0.02), h4, 0.35)
    c = place(c, soft_note(659.3, 0.4, decay=0.15) + 0.3 * wood_thunk(0.4, r, 659.3, 0.02), h4 + 0.07, 0.35)
    return reverb(c, r, decay=0.7, mix=0.18), {"design": "Frame 4 two-note wooden rise marks the stolen heal orbs."}


def unwritten_end(m, ft, s):
    r = rng_for(2304)
    hit = s["hits"][0] * ft
    total = m["frames"] * ft + 0.8
    c = C(total)
    c = place(c, bubble(420, 0.12, 0.03, 0.4), 0.0, 0.5)
    c = place(c, scratch(0.08, r, 40) * env_swell(0.08, 0.4), ft, 0.5)
    c = place(c, scratch(0.07, r, 50) * env_swell(0.07, 0.4), 2 * ft, 0.4)
    c = place(c, fit(bc.whoosh(0.1, r, 800, 4000, peak=0.85), 0.1, 0.006), hit - 0.09, 0.5)
    c = place(c, band(white(0.08, r), 1500, 7000) * env_exp(0.08, 0.015, 0.0005), hit, 0.8)
    c = place(c, sub_drop(120, 50, 0.4, 0.1) + band(pink(0.4, r), 150, 900) * env_exp(0.4, 0.04, 0.001), hit, 0.8)
    c = place(c, formant_choir(1.0, [146.8, 220, 261.6], r, "oh", 0.01) * env_exp(1.0, 0.35, 0.003), hit, 0.5)
    c = place(c, cloth_flutter(0.6, r, 22, 1500, 6000) * env_exp(0.6, 0.2), hit + 0.05, 0.3)
    return reverb(c, r, decay=1.1, mix=0.25), {"design": "Hint asked for a bell chime on the cross-out; a solemn low choir chord and a page-closing thump are used instead (not metal)."}


# ------------------------------------------------------------------ light
def firefly_rain(m, ft, s):
    r = rng_for(2401)
    hit = s["hits"][0] * ft
    total = m["frames"] * ft + 0.9
    c = C(total)
    t = t_axis(total)
    c = place(c, rain_patter(total, r, 160) * np.minimum(1, t / 0.2) * np.exp(-t / 0.9), 0.0, 0.25)
    for _ in range(4):
        c = place(c, soft_note(r.choice([523.3, 587.3, 659.3, 784.0]), 0.4, decay=0.15), r.uniform(0.0, hit - 0.05), 0.1)
    c = place(c, bc.whoosh(hit - 0.03, r, 400, 2500, peak=0.85), 0.03, 0.55)
    c = place(c, formant_choir(0.6, [261.6, 392], r, "ah", 0.004) * env_exp(0.6, 0.2, 0.003), hit, 0.7)
    c = place(c, band(white(0.3, r), 1500, 6000) * env_exp(0.3, 0.05, 0.001), hit, 0.4)
    c = place(c, sub_drop(150, 80, 0.25, 0.05), hit, 0.2)
    for _ in range(5):
        c = place(c, soft_note(r.choice([523.3, 587.3, 659.3, 784.0, 880.0]), 0.4, decay=0.15), r.uniform(hit + 0.05, hit + 0.6), 0.08)
    return reverb(c, r, decay=1.2, mix=0.3), {"design": "Fireflies are a few quiet warm sine notes (no FM/bell), under a light rain patter."}


# ------------------------------------------------------------------ void
def mute_hook(m, ft, s):
    r = rng_for(2501)
    hit = s["hits"][0] * ft
    total = m["frames"] * ft + 0.6
    c = C(total)
    d = 2 * ft + 0.04
    c = place(c, reverse(band(pink(d, r), 200, 4000) * env_exp(d, 0.05)), 0.0, 0.5)
    c = place(c, bc.shing(0.15, r, 3200, 1.0, 0.04), hit, 0.9)
    c = place(c, band(white(0.04, r), 1500, 7000) * env_exp(0.04, 0.004, 0.0002), hit, 0.6)
    sd = 0.3
    c = place(c, reverse(band(pink(sd, r), 60, 400) * env_exp(sd, 0.08)) + 0.4 * growl(sd, 50, 40, r, 20, (250, 700)) * env_swell(sd, 0.9), hit + 0.04, 0.5)
    dry = mix((c, 1))
    tail = reverb(mix((place(C(total), band(white(0.6, r), 1500, 5000) * env_exp(0.6, 0.2, 0.05), hit + 0.1, 0.04), 1)), r, decay=0.6, mix=0.5)
    out = dry + pad_to_2(tail, len(dry))
    return out, {"design": "Contrast is the design: sound drains away before the hit, the cut is dry (no reverb), the tail is near silent."}


def pad_to_2(x, n):
    x = np.asarray(x)
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros((n - len(x), x.shape[1]))])


# ------------------------------------------------------------------ neutral blades
def enka_ranbu(m, ft, s):
    r = rng_for(2601)
    hs = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 0.8
    c = C(total)
    for i, h in enumerate(hs):
        c = cut(c, r, h, 2600 + 400 * i, 0.04, sg=0.65 + 0.1 * i, decay=0.04)
        c = place(c, drum(0.3, 115, 62, 0.08, r, 0.5), h, 0.4 + 0.15 * i)
    c = place(c, puff(0.5, r, 150, 2500, 0.1), hs[-1], 0.8)
    c = place(c, crackle(0.8, r, 80, 1500, 6000) * env_exp(0.8, 0.3), hs[-1] + 0.03, 0.3)
    return reverb(c, r, decay=0.8, mix=0.2), {"design": "Taiko-like drum (skin/wood) under each of the three cuts gives the dance rhythm."}


def ruby_lotus_severance(m, ft, s):
    r = rng_for(2602)
    h1, h2, h3 = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 0.8
    c = C(total)
    t = t_axis(h1)
    whirr = band(white(h1, r), 500, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(glide(10, 28, h1)) / SR)) * (t / h1)
    c = place(c, whirr, 0.0, 0.6)
    c = place(c, filt(osc(glide(80, 140, h1), h1, "saw"), "low", 600) * (t / h1), 0.0, 0.25)
    c = cut(c, r, h1, 2800, 0.03, decay=0.07)
    c = place(c, puff(0.6, r, 150, 2500, 0.12), h2, 0.9)
    c = place(c, sub_drop(120, 45, 0.6, 0.18, 2.4), h2, 0.7)
    c = place(c, formant_choir(0.8, [220, 329.6, 440], r, "oh", 0.004) * env_exp(0.8, 0.25, 0.003), h2, 0.5)
    c = place(c, noise_burst(0.04, r, 2500, 8000, 0.006, attack=0.0003), h3, 0.45)  # petal-storm onset on its frame
    for i in range(6):
        c = place(c, band(white(0.06, r), 2000, 7000) * env_swell(0.06, 0.5), h3 + i * 0.03, 0.25)
    for i in range(2):
        c = place(c, bc.shing(0.1, r, 3600 + 300 * i, 0.8, 0.02), h3 + 0.02 + i * 0.05, 0.2)
    return reverb(c, r, decay=1.0, mix=0.22), {"design": "Hint asked for a gem chime on the bloom; a warm 'oh' bloom chord is used instead. Petal-blades get two tiny blade ticks (they are blades)."}


def crimson_requiem(m, ft, s):
    r = rng_for(2603)
    h1, h2, h3 = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 1.0
    c = C(total)
    c = place(c, bc.shing(0.2, r, 3200, 1.0, 0.05), 0.0, 0.45)
    c = cut(c, r, h1, 2000, 0.04, decay=0.07, heavy=True)
    c = cut(c, r, h2, 2300, 0.04, sg=0.85, decay=0.07, heavy=True)
    c = place(c, bc.impact_body(1.0, r, 110, 35, 0.3, crack=0.7, crack_band=(800, 4000), drive=2.8), h3, 1.0)
    c = place(c, formant_choir(1.2, [110, 130.8, 164.8, 220], r, "ah", 0.003) * env_exp(1.2, 0.4, 0.003), h3, 0.9)
    c = grains(c, r, h3 + 0.08, h3 + 0.5, 8, 600, 3500, 0.2)
    return reverb(c, r, decay=1.2, mix=0.26), {"design": "'Shard tinkle' replaced by dull grains; blade ring kept short (blade = metal)."}


# ------------------------------------------------------------------ tide
def verdant_tide(m, ft, s):
    r = rng_for(2701)
    h2, h3 = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 0.8
    c = C(total)
    c = place(c, bubble(700, 0.15, 0.02, 0.6), 0.0, 0.5)
    c = cut(c, r, ft, 2800, 0.04, wg=0.5, sg=0.55, decay=0.05)
    c = place(c, splash(0.2, r, 0.04, 800, 6000), ft, 0.3)
    c = place(c, cloth_flutter(0.2, r, 30, 1500, 7000) * env_exp(0.2, 0.06), ft, 0.2)
    c = place(c, wave_surge(h2 + 0.02 - 0.05, r, 200, 1500, 800, peak=0.85), 0.05, 0.6)
    c = place(c, splash(0.2, r, 0.05), h2, 0.5)
    c = place(c, splash(0.9, r, 0.16, 300, 7000), h3, 1.0)
    c = place(c, sub_drop(130, 55, 0.45, 0.1), h3, 0.5)
    c = place(c, band(pink(0.7, r), 150, 1400) * env_exp(0.7, 0.2, 0.003), h3, 0.6)
    c = place(c, bubbles(0.7, r, 24, 500, 2000, spread=0.5), h3 + 0.04, 0.3)
    c = place(c, band(white(0.7, r), 3000, 9000) * env_exp(0.7, 0.2, 0.01), h3 + 0.03, 0.15)
    return reverb(c, r, decay=0.9, mix=0.22), {"design": "Water drop plink is a bubble (water), not a bell."}


def third_tide(m, ft, s):
    r = rng_for(2702)
    hs = [x * ft for x in s["hits"]]
    pk = s["peak"] * ft
    total = m["frames"] * ft + 1.1
    c = C(total)
    for i, h in enumerate(hs):
        c = cut(c, r, h, 2700 + 300 * i, 0.04, sg=0.6 + 0.08 * i, decay=0.045)
        c = place(c, splash(0.15, r, 0.03, 1000, 7000), h, 0.3 + 0.1 * i)
    c = place(c, wave_surge(0.15, r, 300, 1500, 1200, peak=0.95), pk - 0.13, 0.5)
    c = place(c, splash(1.2, r, 0.22, 250, 7000), pk, 1.0)
    c = place(c, sub_drop(110, 40, 0.8, 0.25, 2.5), pk, 0.8)
    c = place(c, band(pink(1.0, r), 80, 800) * env_exp(1.0, 0.4, 0.004), pk, 0.6)
    c = place(c, bubbles(0.9, r, 30, 400, 1800, spread=0.7), pk + 0.05, 0.3)
    return reverb(c, r, decay=1.3, mix=0.28), {}


# ------------------------------------------------------------------ storm
def ash_line(m, ft, s):
    r = rng_for(2801)
    hit = s["hits"][0] * ft
    total = m["frames"] * ft + 0.7
    c = C(total)
    c = place(c, metal_hit([2200, 3300], 0.03, r, decay=0.005), 0.0, 0.25)
    t = t_axis(hit)
    c = place(c, bc.zap(hit, r, 110, 1.0) * (t / hit), 0.0, 0.3)
    c = place(c, band(white(0.05, r), 800, 9000) * env_exp(0.05, 0.004, 0.0002), hit, 1.0)
    c = place(c, sub_drop(180, 70, 0.25, 0.05, 2.5), hit, 0.7)
    c = place(c, band(pink(0.15, r), 300, 2000) * env_exp(0.15, 0.02, 0.0005), hit, 0.6)
    tt = t_axis(0.3)
    c = place(c, band(white(0.3, r), 2500, 8000) * env_exp(0.3, 0.1) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 60 * tt))), hit, 0.35)
    c = place(c, noise_burst(0.12, r, 1000, 6000, 0.015), 3 * ft, 0.6)
    c = place(c, sub_drop(120, 60, 0.2, 0.05), 3 * ft, 0.3)
    c = place(c, band(pink(0.8, r), 1500, 6000) * env_exp(0.8, 0.3, 0.02), 3 * ft, 0.2)
    return reverb(c, r, decay=0.9, mix=0.2), {"design": "Tiny bolt click before the shot is metal (rifle mechanism), so a metallic tick is correct there."}


def star_chain(m, ft, s):
    r = rng_for(2802)
    h1, h2 = [x * ft for x in s["hits"]]
    total = m["frames"] * ft + 0.8
    c = C(total)
    c = place(c, chain_rattle(0.22, r, 22), 0.0, 0.5)
    t = t_axis(h1)
    c = place(c, crackle(h1, r, 90, 2000, 8000) * (t / h1), 0.0, 0.35)
    c = place(c, bc.whoosh(0.1, r, 300, 1500, peak=0.8, colour="pink"), 2 * ft - 0.05, 0.7)
    c = place(c, chain_rattle(0.08, r, 8), 2 * ft, 0.3)
    c = place(c, noise_burst(0.3, r, 500, 8000, 0.03, attack=0.0003), h1, 1.0)
    c = place(c, sub_drop(120, 35, 0.8, 0.25, 3.0), h1, 0.8)
    c = place(c, filt(metal_hit([420, 610, 890, 1240], 0.35, r, decay=0.08), "low", 3000), h1, 0.35)
    c = place(c, crackle(0.4, r, 150, 2000, 8000) * env_exp(0.4, 0.15), h2, 0.5)
    c = place(c, bc.zap(0.25, r, 90, 1.0) * env_exp(0.25, 0.08), h2, 0.3)
    c = place(c, band(pink(0.9, r), 50, 500) * env_exp(0.9, 0.35, 0.01), h2 + 0.02, 0.5)
    return reverb(c, r, decay=1.0, mix=0.22), {"design": "Chains are metal, so chain rattle and one low clang are correct here (study/03 palette table)."}


# path -> (recipe, role extras, description)
SIG = {
    "signature/nyxara-mikazuki/moonhunt-eclipse-charge": (moonhunt_eclipse_charge, dict(role="signature", offset=-2.0), "Nyxara wind-up: void hum and rising 'oo' choir into a warm corona flash, falling moon motif"),
    "signature/nyxara-mikazuki/moonfall": (moonfall, dict(role="ultimate", offset=0.0, hitstop=True), "Moonfall: choir hum, descending dive, ground crunch, white-out boom with minor choir stab, violet rumble, low eclipse hum, long rumble"),
    "signature/homura-infernum/dragonwake": (dragonwake, dict(role="signature", offset=0.5), "Dragonwake: ground rumble and crackle, synthetic dragon roar, eruption, big explosion thump, embers"),
    "signature/beniko-ran/crimson-phoenix-ascension": (crimson_phoenix_ascension, dict(role="signature"), "Crimson Phoenix Ascension: rising fire whoosh, wing-flap whoomphs, stylised phoenix cry, shockwave thump, crackling feathers"),
    "signature/jin-kurogane/rain-cut": (rain_cut, dict(role="signature"), "Rain Cut: constant rain, two iaido draws, fire flare with steam hiss"),
    "signature/emiri-hisui/jade-tempest-cleave": (jade_tempest_cleave, dict(role="signature"), "Jade Tempest Cleave: leaf rustle, wide wind slash, whistling cyclone, gust burst, leaves scattering"),
    "signature/garan/planet-bead": (planet_bead, dict(role="signature", offset=-2.0, hitstop=False), "Planet Bead (heal): wooden prayer beads, slow orbiting earth hum, warm heal swell, soft light column"),
    "signature/kohaku/ribbon-theft": (ribbon_theft, dict(role="signature", offset=-0.5), "Ribbon Theft: ribbon flutters, cloth-snap cinch, two-note wooden rise as the heal orbs are taken"),
    "signature/seraphine-shion/unwritten-end": (unwritten_end, dict(role="signature", offset=0.5), "Unwritten End: ink drip, quill scratches, pen-slash with page-closing thump and solemn choir, paper flutter"),
    "signature/hotaru-ame/firefly-rain": (firefly_rain, dict(role="signature"), "Firefly Rain: light rain patter, soft warm firefly notes, golden slash swell"),
    "signature/kuroha/mute-hook": (mute_hook, dict(role="signature"), "Mute Hook: sound drains away, one dry cut, low void suck, near-silent tail"),
    "signature/mao-enka/enka-ranbu": (enka_ranbu, dict(role="signature"), "Enka Ranbu: three rising cuts on taiko-like drum hits, flame-flower whoomph, petal embers"),
    "signature/renka-kuro/ruby-lotus-severance": (ruby_lotus_severance, dict(role="signature", offset=0.5), "Ruby Lotus Severance: spinning blade whirr, slash, lotus bloom burst and chord, petal-blade scatter"),
    "signature/shirase-kuren/crimson-requiem": (crimson_requiem, dict(role="signature", offset=0.5), "Crimson Requiem: blade draw, two heavy cuts, crimson boom with minor 'requiem' choir"),
    "signature/mio-aoba/verdant-tide": (verdant_tide, dict(role="signature"), "Verdant Tide Breaker: water drop, slash with water trail and leaves, surging wave, crash, spray"),
    "signature/mizuki/third-tide": (third_tide, dict(role="ultimate", offset=-1.0, hitstop=True), "Third Tide (ult): three cuts with water flicks, then the tide breaks"),
    "signature/shiden/ash-line": (ash_line, dict(role="signature"), "Ash Line: bolt click, electric charge, rifle crack with electric line sizzle, target pop, ash hiss"),
    "signature/vorr/star-chain": (star_chain, dict(role="signature", offset=0.5), "Star Chain: chain rattle, building crackle, heavy chain whoosh, thunderclap with chain clang, lightning skitter"),
}


def build(path):
    fn, extra, desc = SIG[path]
    m = smeta(path)
    ft = 1.0 / m["fps"]
    s = m.get("sync", {})
    hits = [round(h * ft, 4) for h in s.get("hits", [])]
    extra = dict(extra)
    extra["element"] = game_element(m)

    def render():
        x, info = fn(m, ft, s)
        info = dict(info)
        info["transient_s"] = hits if hits else [round(s["peak"] * ft, 4)]
        return x, info

    base = {
        "name": path.split("/")[-1],
        "category": "signature",
        "character": m.get("character"),
        "character_id": m.get("character_id"),
        "rarity": m.get("rarity"),
        "description": desc,
        "sfx_hint": m.get("sfx_hint") or None,
        "sprite": bs.sprite_block(path, m),
        "voice_slot": {"text": m.get("chant"), "start_s": 0.0, "file": None,
                       "note": "Chant/callout slot. Needs an original or licensed voice; never imitate a real voice actor. Not generated."},
        "playback": "Start sound at sprite frame 0; transients are placed on the sprite's hit/peak frames.",
        "source": "Procedural synthesis (numpy/scipy) by Echo SFX; no recorded samples",
        "license": "Original procedural work, no third-party material",
        "generator": "tools/build_signature.py::" + fn.__name__,
    }
    k, mm, nv = pipeline.render_event(path, render, base, extra_spec=extra, sprite=True)
    return k, mm["duration_s"], mm["max400_lufs"], mm["true_peak_dbtp"], mm["phone_loss_db"], nv


if __name__ == "__main__":
    for p in (sys.argv[1:] or list(SIG)):
        print("%-55s dur=%.2fs max400=%.1f tp=%.1f phone=%.1f variants=%d" % build(p))
