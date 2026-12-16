"""Write sfx_manifest.json: every sprite in Veilforge-Attacks -> its sound(s), plus library sounds without a sprite yet."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_sprites as bs

ROOT = bs.ROOT
ATT = bs.ATT

# extra sounds that belong with a sprite
EXTRAS = {
    "beams/radiant-beam": ["beams/radiant-beam/sustain-loop"],
    "projectiles/spirit-arrow": ["projectiles/arrow-release", "projectiles/arrow-hit"],
}


def load(p):
    with open(p) as f:
        return json.load(f)


sprites = sorted(os.path.dirname(os.path.relpath(p, ATT)) for p in glob.glob(os.path.join(ATT, "*", "*", "meta.json")))
sounds = sorted(os.path.dirname(os.path.relpath(p, ROOT)) for p in glob.glob(os.path.join(ROOT, "*", "**", "sound.wav"), recursive=True)
                if not os.path.relpath(p, ROOT).startswith(("review/", "study/", "tools/")))

entries = []
mapped = set()
for sp in sprites:
    m = load(os.path.join(ATT, sp, "meta.json"))
    e = {
        "sprite": sp,
        "skill_name": m.get("skill_name"),
        "chant": m.get("chant"),
        "frames": m["frames"], "fps": m["fps"], "duration_ms": m.get("duration_ms"), "loop": m.get("loop"),
        "sync": m.get("sync"),
        "sfx_hint": m.get("sfx_hint"),
    }
    if os.path.exists(os.path.join(ROOT, sp, "sound.wav")):
        sm = load(os.path.join(ROOT, sp, "meta.json"))
        e["sound"] = sp + "/sound.ogg"
        e["master"] = sp + "/sound.wav"
        e["sound_duration_s"] = sm["duration_s"]
        e["status"] = "sprite-synced"
        mapped.add(sp)
    else:
        e["sound"] = None
        e["status"] = "missing"
    ex = [x for x in EXTRAS.get(sp, []) if x in sounds]
    if ex:
        e["extra_sounds"] = [x + "/sound.ogg" for x in ex]
        mapped.update(ex)
    entries.append(e)

library = []
for s in sounds:
    if s in mapped:
        continue
    sm = load(os.path.join(ROOT, s, "meta.json"))
    library.append({"sound": s + "/sound.ogg", "category": sm["category"], "type": sm["type"],
                    "duration_s": sm["duration_s"], "sprite": None, "status": "library (no sprite yet)"})

manifest = {
    "generated_by": "tools/make_manifest.py",
    "naming": "Sprite-matched sounds use the same <category>/<effect-id> path as Veilforge-Attacks (kebab-case). Library sounds with no sprite yet use kebab-case category/effect names.",
    "playback": "Sprite-synced sounds start at sprite frame 0; their transients sit on sync.hits / sync.peak.",
    "counts": {"sprites": len(sprites), "sprites_with_sound": sum(1 for e in entries if e["sound"]),
               "sounds_total": len(sounds), "library_sounds_without_sprite": len(library)},
    "sprites": entries,
    "library": library,
}
with open(os.path.join(ROOT, "sfx_manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
    f.write("\n")
print(json.dumps(manifest["counts"]))
