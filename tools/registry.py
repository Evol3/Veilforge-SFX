"""Implementation metadata per sound: role, element, bus, priority, voices, variants, randomisation.
Rules come from study/03 (ladder, priorities, variation) and study/04 (events, buses, schema).

Loudness: every file is mastered so its loudest 400 ms window (max400, LUFS) sits at
REFERENCE_MAX400 + role offset. The offset is baked into the file ("role_offset_db");
"gain_db" in the handoff is an extra runtime trim and starts at 0.
"""
SCHEMA_VERSION = 2
REFERENCE_MAX400 = -12.0  # medium hit (a skill-level elemental hit) = 0 dB on the ladder

# role -> (offset dB vs reference, true-peak ceiling dBTP, priority 1-7, max_voices, cooldown_ms)
ROLES = {
    "basic":      (-3.5, -2.5, 3, 3, 40),
    "cast":       (-4.0, -2.5, 5, 2, 80),
    "flight":     (-6.0, -3.0, 5, 2, 60),
    "skill":      (0.0, -2.0, 3, 2, 60),
    "status":     (-1.0, -2.0, 4, 2, 120),
    "heavy":      (1.5, -1.5, 3, 2, 60),
    "crit":       (2.0, -1.5, 3, 2, 60),
    "signature":  (2.0, -1.5, 3, 1, 120),
    "ultimate":   (4.5, -1.8, 2, 1, 0),
    "ult_stem":   (0.0, -1.8, 2, 1, 0),
    "loop":       (-11.5, -3.0, 6, 1, 0),
    "loop_edge":  (-8.0, -3.0, 6, 1, 0),
    "ui":         (-5.0, -3.0, 7, 2, 50),
    "gacha":      (0.0, -1.5, 2, 1, 100),
    # batch 3
    "gacha_reveal": (0.0, -1.5, 2, 1, 100),   # sprite-synced reveal bursts (sr..lr), offsets per tier
    "ambience":   (-19.0, -6.0, 7, 1, 0),     # stage biome beds, far under combat
    "status_loop": (-15.0, -4.0, 6, 2, 0),    # status / boss-aura loops on sprites
    "status_cue": (-5.0, -3.0, 5, 2, 80),     # short status cues (apply / tick)
    "stage_event": (-1.0, -2.0, 4, 2, 100),   # stage-entry rift, enemy dissolve
    "ui_cue":     (-6.0, -3.0, 6, 3, 40),     # small UI cues: card flip, shard pickup, level/star up
}

BUS_TREE = {
    "music": {"parent": "master", "gain_db": 0},
    "sfx": {"parent": "master", "gain_db": 0},
    "sfx_combat": {"parent": "sfx", "gain_db": 0, "max_voices": 8},
    "sfx_magic": {"parent": "sfx", "gain_db": 0, "max_voices": 6},
    "sfx_signature": {"parent": "sfx", "gain_db": 0, "max_voices": 2},
    "sfx_ultimate": {"parent": "sfx", "gain_db": 0, "max_voices": 3},
    "sfx_loops": {"parent": "sfx", "gain_db": 0, "max_voices": 4},
    "voice": {"parent": "master", "gain_db": 0, "max_voices": 2},
    "ui": {"parent": "master", "gain_db": 0},
    "ui_general": {"parent": "ui", "gain_db": 0, "max_voices": 3},
    "ui_gacha": {"parent": "ui", "gain_db": 0, "max_voices": 2},
    "ambience": {"parent": "sfx", "gain_db": -6, "max_voices": 1},
    "sfx_status": {"parent": "sfx", "gain_db": 0, "max_voices": 4},
}
DUCKING = [
    {"trigger_bus": "sfx_ultimate", "target_bus": "music", "amount_db": -8, "attack_ms": 50, "release_ms": 600},
    {"trigger_bus": "sfx_ultimate", "target_bus": "sfx_loops", "amount_db": -6, "attack_ms": 50, "release_ms": 600},
    {"trigger_bus": "ui_gacha", "target_bus": "music", "amount_db": -10, "attack_ms": 30, "release_ms": 800},
    {"trigger_bus": "voice", "target_bus": "sfx", "amount_db": -4, "attack_ms": 20, "release_ms": 400},
]

ELEMENT_FROM_WORD = [("tide", "tide"), ("water", "tide"), ("fire", "flame"), ("flame", "flame"), ("ice", "ice"),
                     ("lightning", "storm"), ("storm", "storm"), ("holy", "light"), ("light", "light"), ("radiant", "light"),
                     ("void", "void"), ("curse", "void"), ("nature", "bloom"), ("bloom", "bloom"), ("gold", "flame")]

RAND = {
    "basic": {"pitch_pct": [-4, 4], "gain_db": [-1.5, 1.5], "no_repeat": True},
    "hit": {"pitch_pct": [-3, 3], "gain_db": [-1.0, 1.0], "no_repeat": True},
    "heavy": {"pitch_pct": [-2, 2], "gain_db": [-0.5, 0.5], "no_repeat": True},
    "none": None,
}

# key -> overrides. Anything not given falls back to defaults() below.
E = {
    # slashes (frequent): mono, variants, small pitch/gain randomisation
    "slashes/sword-slash-arc": dict(role="basic", variants=4, random="basic", mono=True),
    "slashes/heavy-crescent-slash": dict(role="skill", variants=3, random="hit", mono=True, offset=0.5),
    "slashes/double-x-slash": dict(role="skill", variants=3, random="hit", mono=True),
    "impacts/hit-spark": dict(role="basic", variants=4, random="basic", mono=True),
    "impacts/heavy-impact-burst": dict(role="heavy", variants=2, random="heavy", phone_fix=True, hitstop=True),
    "impacts/critical-hit-flash": dict(role="crit", variants=2, random="heavy", phone_fix=True, hitstop=True),
    # library element casts/hits: frequent, mono, variants
    "magic/fire-cast": dict(role="cast", variants=2, random="hit", mono=True),
    "magic/fire-hit": dict(role="skill", variants=3, random="hit", mono=True, phone_fix=True),
    "magic/ice-cast": dict(role="cast", variants=2, random="hit", mono=True),
    "magic/ice-hit": dict(role="skill", variants=3, random="hit", mono=True),
    "magic/lightning-cast": dict(role="cast", variants=2, random="hit", mono=True),
    "magic/lightning-hit": dict(role="skill", variants=3, random="hit", mono=True),
    "magic/light-cast": dict(role="cast", variants=2, random="hit", mono=True),
    "magic/light-hit": dict(role="skill", variants=3, random="hit", mono=True, phone_fix=True),
    "magic/void-cast": dict(role="cast", variants=2, random="hit", mono=True, phone_fix=True),
    "magic/void-hit": dict(role="skill", variants=3, random="hit", mono=True, phone_fix=True),
    "magic/nature-cast": dict(role="cast", variants=2, random="hit", mono=True),
    "magic/nature-hit": dict(role="skill", variants=3, random="hit", mono=True, phone_fix=True),
    "magic/tide-cast": dict(role="cast", variants=2, random="hit", mono=True),
    "magic/tide-hit": dict(role="skill", variants=3, random="hit", mono=True, phone_fix=True),
    # sprite-synced named spells: one designed sound each, stereo
    "magic/fire-burst": dict(role="skill", offset=1.0, phone_fix=True),
    "magic/ice-shard-burst": dict(role="skill", offset=1.0),
    "magic/lightning-strike": dict(role="skill", offset=1.0),
    "magic/holy-pillar": dict(role="skill", offset=1.0, phone_fix=True),
    "magic/void-rift": dict(role="skill", offset=1.0, phone_fix=True),
    "magic/nature-thorn-bloom": dict(role="skill", offset=1.0, phone_fix=True),
    # projectiles
    "projectiles/arrow-release": dict(role="basic", offset=-4.5, variants=3, random="basic", mono=True, priority=5),
    "projectiles/arrow-whoosh": dict(role="flight", variants=2, random="basic", mono=True),
    "projectiles/arrow-hit": dict(role="basic", variants=4, random="basic", mono=True, phone_fix=True),
    "projectiles/spirit-arrow": dict(role="loop", offset=3.5, mono=True,
                                     loop_intro="projectiles/arrow-release", loop_outro="projectiles/arrow-hit"),
    # beams
    "beams/beam-charge": dict(role="cast", offset=1.0),
    "beams/beam-sustain": dict(role="loop", offset=0.0, loop_intro="beams/beam-charge", loop_outro="beams/beam-end"),
    "beams/beam-end": dict(role="skill", offset=-10.5),  # starts at the sustain loop level (batch-02 handoff)
    "beams/radiant-beam": dict(role="skill", offset=1.0, phone_fix=True),
    # auras (loops get their own intro/outro files built from the loop)
    "auras/aura-flame": dict(role="loop", edges=True),
    "auras/aura-holy": dict(role="loop", edges=True),
    "auras/aura-void": dict(role="loop", edges=True, phone_fix=True),
    "auras/aura-tide": dict(role="loop", edges=True),
    "auras/battle-aura-gold": dict(role="loop", edges=True),
    # abilities
    "abilities/charge-up": dict(role="status", element="neutral"),
    "abilities/buff-power-up": dict(role="status", element="light"),
    "abilities/debuff-curse": dict(role="status", offset=1.0, phone_fix=True),
    # ultimate stems (role ult_stem, offsets per stem)
    "ults/crescent-ultimate/charge": dict(role="ult_stem", offset=-1.0, element="neutral"),
    "ults/crescent-ultimate/chant-bed": dict(role="ult_stem", offset=-5.0, element="neutral", phone_fix=True),
    "ults/crescent-ultimate/cutin-sting": dict(role="ult_stem", offset=2.0, element="neutral"),
    "ults/crescent-ultimate/release": dict(role="ultimate", element="neutral", phone_fix=True, hitstop=True),
    "ults/crescent-ultimate/aftermath": dict(role="ult_stem", offset=-2.0, element="neutral", phone_fix=True),
    "ults/crescent-ultimate/full-mix": dict(role="ultimate", element="neutral"),
    # gacha ladder spark < blaze < nova < eclipse
    "ui/summon-portal": dict(role="gacha", offset=-2.0, element="neutral"),
    "ui/reveal-spark": dict(role="gacha", offset=-3.0, element="neutral"),
    "ui/reveal-blaze": dict(role="gacha", offset=-1.5, element="neutral"),
    "ui/reveal-nova": dict(role="gacha", offset=0.5, element="neutral"),
    "ui/reveal-eclipse": dict(role="gacha", offset=2.0, element="neutral"),
}


# batch 3 (Forge FX): sr=spark, ssr=blaze, ur=nova, lr=eclipse (Raf's mapping)
E.update({
    "gacha/reveal-sr": dict(role="gacha_reveal", offset=-3.0, element="light"),
    "gacha/reveal-ssr": dict(role="gacha_reveal", offset=-1.5, element="light"),
    "gacha/reveal-ur": dict(role="gacha_reveal", offset=0.5, element="flame"),
    "gacha/reveal-lr": dict(role="gacha_reveal", offset=2.0, element="void", keep_lead=True),
    "gacha/card-flip-shine": dict(role="ui_cue", element="light", variants=2, random="hit"),
    "gacha/summon-circle": dict(role="loop", offset=-1.0, element="light", bus="ui_gacha"),
    "particles/shard-pickup": dict(role="ui_cue", element="void", variants=3, random="basic"),
    "stage/ash-fall": dict(role="ambience", element="flame"),
    "stage/snowfall-frost": dict(role="ambience", element="ice"),
    "stage/festival-lantern-sparks": dict(role="ambience", element="light"),
    "stage/void-wisps": dict(role="ambience", element="void", phone_fix=True),
    "stage/rain": dict(role="ambience", element="tide"),
    "stage/boss-aura-rift": dict(role="status_loop", offset=-2.0, element="void", phone_fix=True),
    "stage/stage-entry-rift": dict(role="stage_event", offset=1.5, element="void", phone_fix=True),
    "stage/enemy-dissolve-ash": dict(role="stage_event", offset=-2.0, element="neutral", variants=2, random="hit"),
    "status/atk-up": dict(role="status_cue", offset=0.0, element="flame"),
    "status/guard-break": dict(role="status_cue", offset=0.5, element="neutral"),
    "status/riptide-mark": dict(role="status_cue", offset=-1.0, element="tide"),
    "status/frozen": dict(role="status_cue", offset=-0.5, element="ice"),
    "status/burn": dict(role="status_loop", element="flame"),
    "status/burn/tick": dict(role="status_cue", offset=-3.0, element="flame", variants=3, random="basic"),
    "status/heal-sparkle": dict(role="ui_cue", offset=1.0, element="bloom"),
    "status/level-up": dict(role="ui_cue", offset=2.0, element="light"),
    "status/star-up": dict(role="ui_cue", offset=1.5, element="light"),
})

# byte-identical reuse: alias -> real sound (no audio files in the alias folder)
ALIASES = {"beams/radiant-beam/sustain-loop": "beams/beam-sustain"}


def element_of(key):
    k = key.split("/")[-1] if not key.startswith("signature/") else key
    for w, e in ELEMENT_FROM_WORD:
        if w in k:
            return e
    return "neutral"


def bus_of(key, role):
    if role == "ambience":
        return "ambience"
    if key.startswith("gacha/"):
        return "ui_gacha"
    if key.startswith("status/") or key.startswith("particles/"):
        return "ui_general" if key.startswith("particles/") or key in ("status/level-up", "status/star-up") else "sfx_status"
    if key.startswith("ui/"):
        return "ui_gacha" if role == "gacha" else "ui_general"
    if role in ("loop", "loop_edge"):
        return "sfx_loops"
    if key.startswith("ults/") or role == "ultimate":
        return "sfx_ultimate"
    if key.startswith("signature/"):
        return "sfx_signature"
    if key.split("/")[0] in ("slashes", "impacts", "projectiles"):
        return "sfx_combat"
    return "sfx_magic"


def spec(key, extra=None):
    d = dict(E.get(key, {}))
    if extra:
        d.update(extra)
    role = d.get("role", "skill")
    off, tp, prio, voices, cd = ROLES[role]
    off = off + d.get("offset", 0.0)
    rnd = RAND[d.get("random", "none")]
    return {
        "role": role,
        "element": d.get("element") or element_of(key),
        "bus": d.get("bus") or bus_of(key, role),
        "priority": d.get("priority", prio),
        "max_voices": d.get("max_voices", voices),
        "cooldown_ms": d.get("cooldown_ms", cd),
        "role_offset_db": round(off, 2),
        "target_max400_lufs": round(REFERENCE_MAX400 + off, 2),
        "tp_ceiling_dbtp": d.get("tp", tp),
        "variants": d.get("variants", 1),
        "random": rnd,
        "mono": d.get("mono", False),
        "phone_fix": d.get("phone_fix", role not in ("ui", "gacha", "loop_edge")),
        "hitstop_worthy": d.get("hitstop", role in ("heavy", "crit", "ultimate")),
        "edges": d.get("edges", False),
        "keep_lead": d.get("keep_lead", False),
        "loop_intro": d.get("loop_intro"),
        "loop_outro": d.get("loop_outro"),
    }
