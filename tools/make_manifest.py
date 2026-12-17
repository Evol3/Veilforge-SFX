"""Write sfx_manifest.json (sprite -> sound coverage, schema v2) and sfx_events.json (runtime handoff for Claude).

Both are generated from the meta.json files on disk plus tools/registry.py. Re-run after any rebuild:
    /workspace/sfx-venv/bin/python tools/make_manifest.py
"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import registry as reg
import build_core as bc
import build_batch3 as b3

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ATT = os.path.abspath(os.path.join(ROOT, "..", "Veilforge-Attacks"))
SKIP = ("review/", "study/", "tools/")

# extra sounds that belong with a sprite (played by the same effect)
EXTRAS = {
    "beams/radiant-beam": ["beams/beam-charge", "beams/radiant-beam/sustain-loop", "beams/beam-end"],
    "projectiles/spirit-arrow": ["projectiles/arrow-release", "projectiles/arrow-hit"],
}
# gacha: sprite rarities (Forge FX batch 3) -> reveal tiers (Raf's mapping)
GACHA_RARITY_MAP = {"sr": "spark", "ssr": "blaze", "ur": "nova", "lr": "eclipse"}
GACHA_TIERS = ["spark", "blaze", "nova", "eclipse"]


def load(p):
    with open(p) as f:
        return json.load(f)


def rel(p):
    return os.path.relpath(p, ROOT)


sprites = sorted(os.path.dirname(os.path.relpath(p, ATT)) for p in glob.glob(os.path.join(ATT, "**", "meta.json"), recursive=True)
                 if "/.git/" not in p)
metas = {}
for p in glob.glob(os.path.join(ROOT, "**", "meta.json"), recursive=True):
    k = os.path.dirname(rel(p))
    if k.startswith(SKIP) or k.endswith(("/intro", "/outro")):
        continue
    metas[k] = load(p)
sounds = sorted(k for k, m in metas.items() if os.path.exists(os.path.join(ROOT, k, "sound.ogg")) or m.get("alias_of"))


def files_of(k, m):
    if m.get("alias_of"):
        return [{"file": m["file"], "weight": 1}]
    return [{"file": k + "/" + v["file"], "weight": v.get("weight", 1)} for v in (m.get("variants") or [{"file": "sound.ogg"}])]


def summary(k):
    m = metas[k]
    e = {"sound": k, "event_id": m.get("event_id"), "role": m.get("role"), "element": m.get("element"), "type": m.get("type"),
         "duration_s": m.get("duration_s"), "variants": len(files_of(k, m))}
    if m.get("alias_of"):
        e["alias_of"] = m["alias_of"]
    return e


entries, mapped, missing = [], set(), []
for sp in sprites:
    m = load(os.path.join(ATT, sp, "meta.json"))
    e = {"sprite": sp, "skill_name": m.get("skill_name"), "chant": m.get("chant"), "element": m.get("element"),
         "frames": m.get("frames"), "fps": m.get("fps"), "duration_ms": m.get("duration_ms"), "loop": m.get("loop"),
         "sync": m.get("sync"), "sfx_hint": m.get("sfx_hint")}
    if sp in metas:
        e.update(status="sprite-synced", **{"sound_" + a: b for a, b in summary(sp).items() if a != "sound"}, sound=sp)
        mapped.add(sp)
    elif sp in b3.NO_SOUND:
        e.update(status="no sound by design", sound=None, reason=b3.NO_SOUND[sp])
    else:
        e.update(status="missing", sound=None)
        missing.append(sp)
    ex = [x for x in EXTRAS.get(sp, []) if x in metas]
    if ex:
        e["extra_sounds"] = [summary(x) for x in ex]
        mapped.update(ex)
    entries.append(e)
library = [dict(summary(k), status="library (no sprite yet)") for k in sounds if k not in mapped]

rarities = sorted(os.path.basename(s)[len("reveal-"):] for s in sprites if s.startswith("gacha/reveal-"))
manifest = {
    "generated_by": "tools/make_manifest.py",
    "schema_version": reg.SCHEMA_VERSION,
    "naming": "Sprite-matched sounds use the same path as Veilforge-Attacks (category/effect, signature/character/effect). "
              "Library sounds without a sprite use kebab-case category/effect names. Variants are sound.ogg, sound_02.ogg, ...",
    "playback": "Sprite-synced sounds start at sprite frame 0; transients sit on sync.hits / sync.peak. Runtime rules are in sfx_events.json.",
    "elements": "element uses game ids flame/tide/storm/void/bloom (+ light/ice/neutral); folder names are unchanged (fire-*, lightning-*, nature-*).",
    "counts": {"sprites": len(sprites), "sprites_with_sound": sum(1 for e in entries if e["sound"]), "sprites_missing_sound": len(missing),
               "sounds_total": len(sounds), "library_sounds_without_sprite": len(library)},
    "sprites_missing_sound": missing,
    "gacha_rarity_mapping": {"sprite_rarities": rarities, "sound_tiers_low_to_high": GACHA_TIERS, "mapping": GACHA_RARITY_MAP,
                             "sprite_sounds": {r: "gacha/reveal-" + r + "/sound.ogg" for r in GACHA_RARITY_MAP},
                             "note": "sr=spark, ssr=blaze, ur=nova, lr=eclipse. The sprite-synced gacha/reveal-<rarity> sounds grow from the "
                                     "ui/reveal-<tier> stings and share their ladder offsets. Forge FX notes the live game calls SR 'Nova' and SSR 'Eclipse'; "
                                     "the mapping here follows Raf's instruction, not those sprite skill names."},
    "sprites_without_sound_by_design": b3.NO_SOUND,
    "sprites": entries,
    "library": library,
}

# ------------------------------------------------------------------ events
events = []
for k in sounds:
    m = metas[k]
    ev = {"event_id": m.get("event_id"), "path": k, "kind": "random" if len(files_of(k, m)) > 1 else "single",
          "files": files_of(k, m), "bus": m.get("bus"), "role": m.get("role"), "element": m.get("element"),
          "priority": m.get("priority"), "max_voices": m.get("max_voices"), "cooldown_ms": m.get("cooldown_ms"),
          "gain_db": m.get("gain_db", 0), "random": m.get("random"), "start_offset_s": m.get("start_offset_s", 0.0),
          "hitstop_worthy": m.get("hitstop_worthy")}
    if m.get("alias_of"):
        ev["alias_of"] = m["alias_of"]
        for a in ("bus", "role", "priority", "max_voices", "cooldown_ms", "random"):
            ev[a] = ev[a] if ev[a] is not None else metas.get(m["alias_of"], {}).get(a)
    if m.get("type") == "loop":
        ev["kind"] = "loop"
        ev["loop"] = m.get("loop")
    if m.get("voice_slot"):
        ev["voice_slot"] = m["voice_slot"]
    if os.path.exists(os.path.join(ATT, k, "meta.json")):
        ev["sprite"] = k
    events.append({a: b for a, b in ev.items() if b is not None})

ult_tl = [{"event_id": "sfx.ults.crescent-ultimate." + s, "start_s": t} for s, t in bc.ULT_TIMELINE]
timelines = [
    {"event_id": "tl.ults.crescent-ultimate", "kind": "timeline", "bus": "sfx_ultimate",
     "steps": ult_tl, "premix": "ults/crescent-ultimate/full-mix/sound.ogg",
     "note": "Generic ultimate. Play the stems on these offsets (or the premix). The cut-in sting should land on the cut-in art's first frame."},
    {"event_id": "tl.signature.nyxara-mikazuki.ultimate", "kind": "timeline", "bus": "sfx_ultimate",
     "steps": [{"event_id": "sfx.signature.nyxara-mikazuki.moonhunt-eclipse-charge", "start_s": 0.0},
               {"event_id": "sfx.ults.crescent-ultimate.chant-bed", "start_s": 1.0, "note": "under the chant voice slot"},
               {"event_id": "sfx.ults.crescent-ultimate.cutin-sting", "start_s": 3.4},
               {"event_id": "sfx.signature.nyxara-mikazuki.moonfall", "start_s": 4.6, "note": "start together with the Moonfall sprite frame 0"}],
     "note": "Suggested order only; align the offsets to the real cut-in animation when it is wired. Moonfall and the crescent release share the 'ah' minor choir stab."},
]
switches = [
    {"event_id": "sw.ui.gacha-reveal", "kind": "switch", "bus": "ui_gacha", "switch_on": "rarity",
     "cases": {r: "sfx.gacha.reveal-" + r for r in GACHA_RARITY_MAP},
     "library_stings": {t: "sfx.ui.reveal-" + t for t in GACHA_TIERS},
     "rarity_mapping": GACHA_RARITY_MAP,
     "rarity_mapping_note": "sr=spark, ssr=blaze, ur=nova, lr=eclipse. Use the sprite-synced gacha/reveal-<rarity> sound in the rarity phase; the ui/reveal-<tier> stings are the longer library versions.",
     "multi_pull_rule": "On a 10-pull play gacha/summon-circle (loop) during the anticipation; each card plays gacha/card-flip-shine on the flip, and only the highest rarity's reveal plays its reveal burst.",
     "anticipation": {"loop": "sfx.gacha.summon-circle", "duration_ms": 800}},
]

for ev in events:
    p = ev["path"]
    if p in ("status/atk-up", "status/guard-break", "status/riptide-mark", "status/frozen"):
        ev["trigger"] = "status applied (one-shot cue); the sprite itself loops visually, no loop sound"
    if p == "status/burn":
        ev["trigger"] = "while burning (loop)"
    if p == "status/burn/tick":
        ev["trigger"] = "each burn damage tick"
    if p.startswith("stage/") and ev.get("kind") == "loop":
        ev["trigger"] = "stage ambience bed" if ev.get("bus") == "ambience" else "while a boss is on stage"
    if p in b3.B3 and ev.get("sprite"):
        ev["batch"] = 3

handoff = {
    "generated_by": "tools/make_manifest.py",
    "schema_version": reg.SCHEMA_VERSION,
    "for": "Claude (game wiring). Echo SFX does not edit game code.",
    "loudness": "Role ladder is baked into the files; gain_db is a runtime trim (0 everywhere). Reference: basic attack is about 4-9 LU under heavy/crit, ultimate release on top, loops 6-10 LU under combat.",
    "randomisation": "For kind=random pick a file by weight, avoid repeating the last file, then apply random.pitch_pct and random.gain_db ranges.",
    "loops": "kind=loop: play intro (one-shot) then loop file between loop.loop_start_sample and loop.loop_end_sample; play outro when the effect ends.",
    "voice": "voice_slot entries are empty placeholders; no voice audio is shipped.",
    "buses": reg.BUS_TREE,
    "ducking": reg.DUCKING,
    "events": events,
    "timelines": timelines,
    "switches": switches,
}

for name, obj in (("sfx_manifest.json", manifest), ("sfx_events.json", handoff)):
    with open(os.path.join(ROOT, name), "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")
print(json.dumps(manifest["counts"]), len(events), "events")
print("missing:", missing)
