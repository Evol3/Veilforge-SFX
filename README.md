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

## Index (2026-12-17, Echo SFX, schema v2)

Coverage and mapping: [sfx_manifest.json](sfx_manifest.json). Runtime handoff for Claude (events, variants, randomisation, loops, buses, ducking, timelines, gacha switch): [sfx_events.json](sfx_events.json). Rebuild: tools/build_core.py, tools/build_sprites.py, tools/build_signature.py, tools/build_batch3.py, then tools/make_manifest.py (needs numpy, scipy, pyloudnorm, soundfile, matplotlib, ffmpeg).
Each sound folder has sound.wav (48 kHz master), sound.ogg (game; mono for frequent combat sounds), extra variants sound_02.ogg ... and meta.json (role, bus, element, loudness, phone and mono checks, timing, variants, randomisation, loop points, licence). Loops also have intro/ and outro/ where useful.
Loudness is set by role and baked into the files. Gacha rarity mapping: sr=spark, ssr=blaze, ur=nova, lr=eclipse.

### Sprite-synced sounds (same path as Veilforge-Attacks)

| Sprite | Skill | Element | Role | Variants | Extra sounds |
|---|---|---|---|---|---|
| abilities/buff-power-up | Valor Ascend | light | status | 1 |  |
| abilities/charge-up | Limit Surge | neutral | status | 1 |  |
| abilities/debuff-curse | Hexbind Brand | void | status | 1 |  |
| auras/battle-aura-gold | Sovereign Flame Aura | flame | loop | 1 |  |
| beams/radiant-beam | Solaris Ray | light | skill | 1 | beams/beam-charge, beams/radiant-beam/sustain-loop, beams/beam-end |
| gacha/card-flip-shine | Fortune Gleam | light | ui_cue | 2 |  |
| gacha/reveal-lr | Moonhunt Eclipse Apotheosis | void | gacha_reveal | 1 |  |
| gacha/reveal-sr | Nova Flare | light | gacha_reveal | 1 |  |
| gacha/reveal-ssr | Eclipse Crown Burst | light | gacha_reveal | 1 |  |
| gacha/reveal-ur | Crimson Rift Ascension | flame | gacha_reveal | 1 |  |
| gacha/summon-circle | Altar of Binding | light | loop | 1 |  |
| impacts/critical-hit-flash | Fatal Bloom | neutral | crit | 2 |  |
| impacts/heavy-impact-burst | Thunderous Ruin | neutral | heavy | 2 |  |
| impacts/hit-spark | Spark Kiss | neutral | basic | 4 |  |
| magic/fire-burst | Crimson Nova | flame | skill | 1 |  |
| magic/holy-pillar | Seraph Judgement | light | skill | 1 |  |
| magic/ice-shard-burst | Glacial Spire | ice | skill | 1 |  |
| magic/lightning-strike | Heaven Splitter | storm | skill | 1 |  |
| magic/nature-thorn-bloom | Thornbloom Waltz | bloom | skill | 1 |  |
| magic/void-rift | Abyssal Maw | void | skill | 1 |  |
| particles/shard-pickup | Rift Shard Get | void | ui_cue | 3 |  |
| projectiles/spirit-arrow | Azure Wing Arrow | neutral | loop | 1 | projectiles/arrow-release, projectiles/arrow-hit |
| signature/beniko-ran/crimson-phoenix-ascension | Crimson Phoenix Ascension | flame | signature | 1 |  |
| signature/emiri-hisui/jade-tempest-cleave | Jade Tempest Cleave | bloom | signature | 1 |  |
| signature/garan/planet-bead | Planet Bead | bloom | signature | 1 |  |
| signature/homura-infernum/dragonwake | Dragonwake | flame | signature | 1 |  |
| signature/hotaru-ame/firefly-rain | Hotaru Ame: Firefly Rain | light | signature | 1 |  |
| signature/jin-kurogane/rain-cut | Rain Cut | flame | signature | 1 |  |
| signature/kohaku/ribbon-theft | Ribbon Theft | bloom | signature | 1 |  |
| signature/kuroha/mute-hook | Mute Hook | void | signature | 1 |  |
| signature/mao-enka/enka-ranbu | Enka Ranbu: Flame-Flower Wild Dance | neutral | signature | 1 |  |
| signature/mio-aoba/verdant-tide | Verdant Tide Breaker | tide | signature | 1 |  |
| signature/mizuki/third-tide | Third Tide | tide | ultimate | 1 |  |
| signature/nyxara-mikazuki/moonfall | Moonfall | void | ultimate | 1 |  |
| signature/nyxara-mikazuki/moonhunt-eclipse-charge | Moonhunt Eclipse | void | signature | 1 |  |
| signature/renka-kuro/ruby-lotus-severance | Ruby Lotus Severance | neutral | signature | 1 |  |
| signature/seraphine-shion/unwritten-end | Unwritten End | bloom | signature | 1 |  |
| signature/shiden/ash-line | Ash Line | storm | signature | 1 |  |
| signature/shirase-kuren/crimson-requiem | Crimson Requiem | neutral | signature | 1 |  |
| signature/vorr/star-chain | Star Chain | storm | signature | 1 |  |
| slashes/double-x-slash | Twin Fang Cross | neutral | skill | 3 |  |
| slashes/heavy-crescent-slash | Crescent Rend | neutral | skill | 3 |  |
| slashes/sword-slash-arc | Moonedge Cut | neutral | basic | 4 |  |
| stage/ash-fall | Ashfall Veil | flame | ambience | 1 |  |
| stage/boss-aura-rift | Riftborn Dread | void | status_loop | 1 |  |
| stage/enemy-dissolve-ash | Ashen Unbinding | neutral | stage_event | 2 |  |
| stage/festival-lantern-sparks | Lantern Festival Sparks | light | ambience | 1 |  |
| stage/rain | Weeping Sky Rain | tide | ambience | 1 |  |
| stage/snowfall-frost | Hoarfrost Drift | ice | ambience | 1 |  |
| stage/stage-entry-rift | Veil Tear | void | stage_event | 1 |  |
| stage/void-wisps | Hollow Rift Wisps | void | ambience | 1 |  |
| status/atk-up | Valor Surge | flame | status_cue | 1 |  |
| status/burn | Cinder Brand | flame | status_loop | 1 | status/burn/tick |
| status/frozen | Glacial Shackle | ice | status_cue | 1 |  |
| status/guard-break | Sundered Guard | neutral | status_cue | 1 |  |
| status/heal-sparkle | Verdant Mend | bloom | ui_cue | 1 |  |
| status/level-up | Ascension Pillar | light | ui_cue | 1 |  |
| status/riptide-mark | Riptide Mark | tide | status_cue | 1 |  |
| status/star-up | Pact Star Awakening | light | ui_cue | 1 |  |

### Library sounds (no sprite yet)

| Sound | Element | Role | Type | Variants | Length (s) |
|---|---|---|---|---|---|
| auras/aura-flame | flame | loop | loop | 1 | 3.0 |
| auras/aura-holy | light | loop | loop | 1 | 4.0 |
| auras/aura-tide | tide | loop | loop | 1 | 4.0 |
| auras/aura-void | void | loop | loop | 1 | 4.0 |
| beams/beam-sustain | neutral | loop | loop | 1 | 2.0 |
| magic/fire-cast | flame | cast | one-shot | 2 | 0.906 |
| magic/fire-hit | flame | skill | one-shot | 3 | 0.79 |
| magic/ice-cast | ice | cast | one-shot | 2 | 0.975 |
| magic/ice-hit | ice | skill | one-shot | 3 | 1.024 |
| magic/light-cast | light | cast | one-shot | 2 | 1.187 |
| magic/light-hit | light | skill | one-shot | 3 | 1.124 |
| magic/lightning-cast | storm | cast | one-shot | 2 | 0.703 |
| magic/lightning-hit | storm | skill | one-shot | 3 | 0.85 |
| magic/nature-cast | bloom | cast | one-shot | 2 | 1.007 |
| magic/nature-hit | bloom | skill | one-shot | 3 | 0.824 |
| magic/tide-cast | tide | cast | one-shot | 2 | 1.022 |
| magic/tide-hit | tide | skill | one-shot | 3 | 1.024 |
| magic/void-cast | void | cast | one-shot | 2 | 1.107 |
| magic/void-hit | void | skill | one-shot | 3 | 1.124 |
| projectiles/arrow-whoosh | neutral | flight | one-shot | 2 | 0.449 |
| ui/reveal-blaze | neutral | gacha | one-shot | 1 | 1.524 |
| ui/reveal-eclipse | neutral | gacha | one-shot | 1 | 3.496 |
| ui/reveal-nova | neutral | gacha | one-shot | 1 | 2.214 |
| ui/reveal-spark | neutral | gacha | one-shot | 1 | 1.024 |
| ui/summon-portal | neutral | gacha | one-shot | 1 | 2.582 |
| ults/crescent-ultimate/aftermath | neutral | ult_stem | one-shot | 1 | 2.624 |
| ults/crescent-ultimate/chant-bed | neutral | ult_stem | one-shot | 1 | 2.611 |
| ults/crescent-ultimate/charge | neutral | ult_stem | one-shot | 1 | 2.41 |
| ults/crescent-ultimate/cutin-sting | neutral | ult_stem | one-shot | 1 | 1.472 |
| ults/crescent-ultimate/full-mix | neutral | ultimate | one-shot | 1 | 8.157 |
| ults/crescent-ultimate/release | neutral | ultimate | one-shot | 1 | 2.316 |

### Sprites without a sound (by design)

particles/ember-mote (sfx_hint: none per particle (ambient crackle comes from the stage loop)), particles/snowflake (sfx_hint: none per particle), particles/rift-mote (sfx_hint: none per particle), particles/ink-petal (sfx_hint: none per particle (soft paper flutter if anything))

