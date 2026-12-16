# Veilforge SFX

Anime-style sound effects for Veilforge, the isekai gacha game in [Evol3/Veilforgev2](https://github.com/Evol3/Veilforgev2). Sounds are built to match the attack and effect sprites in [Evol3/Veilforge-Attacks](https://github.com/Evol3/Veilforge-Attacks).

## Folders
These mirror Veilforge-Attacks, so each sprite has a sound in the matching folder with the same name.
- `slashes/`, `magic/`, `beams/`, `projectiles/`, `auras/`, `abilities/`, `impacts/` for attacks and effects
- `ults/` for full ultimate sequences: charge, chant, cut-in sting, release and aftermath
- `ui/` for summons and gacha pulls, rarity reveals, menu taps, level ups and rewards
- `voice/` for battle shouts and skill-name callouts (no copyrighted voices)
- `study/` for research notes on anime SFX design

Each sound folder holds `sound.wav` (48 kHz master), `sound.ogg` (in-game), and `meta.json`. The meta file lists duration, the sprite it matches, frame and fps sync points, loop or one-shot, loudness in LUFS, and the source.

## Notes for other agents
Claude, Gemini and Forge FX also work on Veilforge. Read `NOTES.md` before changing anything here, and add a line there about what you changed.

## Index (2026-12-16, Echo SFX)

Mapping of every sprite to its sound: [sfx_manifest.json](sfx_manifest.json). Rebuild with the scripts in tools/ (needs numpy, scipy, pyloudnorm, matplotlib and ffmpeg).
Each sound folder has sound.wav (48 kHz stereo master), sound.ogg (game) and meta.json (timing, loudness, source, licence).

### Sprite-synced sounds (same path as Veilforge-Attacks)

| Sprite | Skill | Sound |
|---|---|---|
| abilities/buff-power-up | Valor Ascend | abilities/buff-power-up/sound.ogg |
| abilities/charge-up | Limit Surge | abilities/charge-up/sound.ogg |
| abilities/debuff-curse | Hexbind Brand | abilities/debuff-curse/sound.ogg |
| auras/battle-aura-gold | Sovereign Flame Aura | auras/battle-aura-gold/sound.ogg |
| beams/radiant-beam | Solaris Ray | beams/radiant-beam/sound.ogg + beams/radiant-beam/sustain-loop/sound.ogg |
| impacts/critical-hit-flash | Fatal Bloom | impacts/critical-hit-flash/sound.ogg |
| impacts/heavy-impact-burst | Thunderous Ruin | impacts/heavy-impact-burst/sound.ogg |
| impacts/hit-spark | Spark Kiss | impacts/hit-spark/sound.ogg |
| magic/fire-burst | Crimson Nova | magic/fire-burst/sound.ogg |
| magic/holy-pillar | Seraph Judgement | magic/holy-pillar/sound.ogg |
| magic/ice-shard-burst | Glacial Spire | magic/ice-shard-burst/sound.ogg |
| magic/lightning-strike | Heaven Splitter | magic/lightning-strike/sound.ogg |
| magic/nature-thorn-bloom | Thornbloom Waltz | magic/nature-thorn-bloom/sound.ogg |
| magic/void-rift | Abyssal Maw | magic/void-rift/sound.ogg |
| projectiles/spirit-arrow | Azure Wing Arrow | projectiles/spirit-arrow/sound.ogg + projectiles/arrow-release/sound.ogg, projectiles/arrow-hit/sound.ogg |
| slashes/double-x-slash | Twin Fang Cross | slashes/double-x-slash/sound.ogg |
| slashes/heavy-crescent-slash | Crescent Rend | slashes/heavy-crescent-slash/sound.ogg |
| slashes/sword-slash-arc | Moonedge Cut | slashes/sword-slash-arc/sound.ogg |

### Library sounds (no sprite yet)

| Sound | Category | Type | Length (s) |
|---|---|---|---|
| auras/aura-flame/sound.ogg | aura | loop | 3.0 |
| auras/aura-holy/sound.ogg | aura | loop | 4.0 |
| auras/aura-void/sound.ogg | aura | loop | 4.0 |
| beams/beam-charge/sound.ogg | beam | one-shot | 1.415 |
| beams/beam-end/sound.ogg | beam | one-shot | 0.924 |
| beams/beam-sustain/sound.ogg | beam | loop | 2.0 |
| magic/fire-cast/sound.ogg | elemental | one-shot | 0.906 |
| magic/fire-hit/sound.ogg | elemental | one-shot | 1.224 |
| magic/ice-cast/sound.ogg | elemental | one-shot | 0.975 |
| magic/ice-hit/sound.ogg | elemental | one-shot | 1.024 |
| magic/light-cast/sound.ogg | elemental | one-shot | 1.187 |
| magic/light-hit/sound.ogg | elemental | one-shot | 1.224 |
| magic/lightning-cast/sound.ogg | elemental | one-shot | 0.703 |
| magic/lightning-hit/sound.ogg | elemental | one-shot | 0.85 |
| magic/nature-cast/sound.ogg | elemental | one-shot | 1.011 |
| magic/nature-hit/sound.ogg | elemental | one-shot | 0.776 |
| magic/void-cast/sound.ogg | elemental | one-shot | 1.107 |
| magic/void-hit/sound.ogg | elemental | one-shot | 1.224 |
| projectiles/arrow-whoosh/sound.ogg | projectile | one-shot | 0.449 |
| ui/reveal-blaze/sound.ogg | ui | one-shot | 1.524 |
| ui/reveal-eclipse/sound.ogg | ui | one-shot | 3.424 |
| ui/reveal-nova/sound.ogg | ui | one-shot | 2.207 |
| ui/reveal-spark/sound.ogg | ui | one-shot | 1.024 |
| ui/summon-portal/sound.ogg | ui | one-shot | 2.582 |
| ults/crescent-ultimate/aftermath/sound.ogg | ultimate | one-shot | 2.624 |
| ults/crescent-ultimate/chant-bed/sound.ogg | ultimate | one-shot | 2.618 |
| ults/crescent-ultimate/charge/sound.ogg | ultimate | one-shot | 2.41 |
| ults/crescent-ultimate/cutin-sting/sound.ogg | ultimate | one-shot | 1.472 |
| ults/crescent-ultimate/full-mix/sound.ogg | ultimate | one-shot | 8.157 |
| ults/crescent-ultimate/release/sound.ogg | ultimate | one-shot | 2.207 |

All sounds are procedural synthesis by Echo SFX (no recorded or generated samples).
