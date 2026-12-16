# Sound Check review criteria (Veilforge SFX)

Owner: Sound Check (independent reviewer). First written 2026-12-16 against SFX commit 6c9161f.
These are measurable gates for PASS / FIX / REDO verdicts. Numbers are analysis proxies, not a substitute for Raf's ears; every batch still needs a human listen on headphones and a phone speaker before it ships.

## Verdict meanings
- **PASS**: meets every hard gate below and reads as the intended material/element. Minor notes allowed.
- **FIX**: the sound is the right idea but fails one or more gates that can be fixed by editing/remixing layers, levels or timing.
- **REDO**: the concept, material or structure is wrong (wrong material, inaudible on the target device, wrong sync role), or it fails several gates at once, so rebuilding is cheaper than patching.

## Raf's standing rules (hard gates)
1. **Epic but coherent.** Big moments must make sense for the scene and fit the rest of the game's sound. Reject anything that is over the top for its own sake (generic sweeteners, ringing layers that do not belong to a material on screen).
2. **Escalation ladder.** Basic attacks < skills < heavy/crit < ultimates, in level, weight (low end + body), length and width. Basics stay short and quiet so they can repeat.
3. **Metallic ring only for actual metal.** Blade shing only on slashes and blade ultimates; a subtle crystal touch only on ice; one short glint allowed on critical hit. Everything else uses element-appropriate material sounds (air, fire crackle, frost crunch, debris, leaves, wood, choir pad).
4. **Provenance.** Only CC0 or properly licensed sources, or original procedural/generated work with its tool and terms recorded. Never ripped game or anime audio, never imitations of a real voice actor. Every sound's meta.json must state source and licence; sampled material needs a manifest entry (file, URL, author, licence). Missing provenance = FIX (documentation) and the sound is held until cleared.

## 1. Format and technical
| Check | PASS | FIX |
|---|---|---|
| Master | 48 kHz WAV, no clipping (0 samples at full scale) | otherwise |
| True peak (WAV and OGG) | <= -1.0 dBTP; frequent basics ideally <= -2 dBTP | > -1.0 dBTP |
| DC offset | < 0.001 | >= 0.001 |
| Edges | starts and ends near silence (fade in >= 3 ms, out >= 20 ms) unless a loop | clicks at edges |
| Mono fold-down | mono sum loss <= 3 dB vs stereo RMS (phone speakers and many browsers are mono) | > 3 dB loss |
| Silence / length | no leading silence > 20 ms on hit sounds unless documented as an offset | undocumented offset |

## 2. Loudness and the escalation ladder
Integrated LUFS is unreliable for sounds shorter than ~1 s and meaningless under 400 ms, so roles are compared on **max momentary loudness (loudest 400 ms window, K-weighted)**. Targets are relative; absolute playback gain belongs to the game mix.

| Role | Target max-400 ms (relative) |
|---|---|
| Basic attacks / light hits / arrow flight | reference, quietest combat sounds |
| Skills (sprite spells, slashes with weight) | +2 to +4 LU over basics |
| Heavy impact / critical | +4 to +6 LU over basics; crit >= heavy |
| Ultimate release / ult full mix peak | loudest combat moment, >= +2 LU over heavy/crit |
| Loops and auras | 6 to 10 LU under the one-shots they sit beneath |
| UI / gacha | consistent within UI; reveal ladder below |

- Same role: within +/-2 LU of each other.
- Gates: basics must not be within 2 LU of heavy/crit or of the ultimate; element library hits must not exceed the ultimate release.
- Platform context: full-game mixes are commonly mastered around -23/-24 LUFS (console, Sony ASWG-R001) and around -16 to -18 LUFS (mobile/handheld); per-file -14 LUFS is a library normalisation convention used by this project, not a delivery standard. Keep >= 1 dBTP headroom so stacked voices do not clip. [S1][S2][S3]

## 3. Layering, transient and weight
- Hits need a transient (contact), a body (material/weight) and a tail (decay/debris), aligned on the same frame. [S4][S5]
- Hit sounds: envelope reaches its peak within 30 ms of the hit onset (sharp contact). Swells, casts and charges are exempt.
- Crest factor 10-20 dB for impacts: below ~10 dB suggests a squashed or sustained sound with no punch; above ~22 dB suggests a spike with little body.
- Heavy > light: a heavy hit must have more energy below 250 Hz than the light hit of the same family, but must still carry a 300 Hz-2 kHz body so the weight survives on phones.

## 4. Frequency slotting and element identity
- Each element/category keeps a recognisable home band and material: fire = roar/crackle (mid + irregular HF crackle), ice = brittle broadband crack + short glassy shards, lightning = sharp HF crack + buzz, light/holy = bright airy burst + warm choir, void = reverse suck + tearing + implosion with audible mid tearing, nature/bloom = leaf rustle (2-8 kHz irregular noise), wood creak, wood/earth thunk, water/tide = splashes/bubbles (missing in this library). [S6]
- Low-mid mud: 250-500 Hz share above ~30% on a one-shot is flagged for listening (pads/auras excepted).
- Near-duplicates: flag pairs from different roles/categories with MFCC distance < 3.0 (review/tools) or byte-identical files; named sprite skills should not be near-copies of generic library hits (target MFCC distance >= 3.0).

## 5. Phone-speaker translation
Simulation: 4th-order high-pass at 300 Hz + 4th-order low-pass at 8 kHz (small phone speaker; real phone speakers roll off below ~600-800 Hz, so this is lenient). [S7][S8]
| Measure | PASS | FIX | REDO |
|---|---|---|---|
| Phone loudness drop (LU) | >= -6 | -6 to -12 | < -12 (effectively lost) |
| Phone energy retained | >= 15% | 5-15% | < 5% |
Fix by adding mid body: saturation/harmonics of the sub, a 300 Hz-2 kHz body layer of the right material. Do not fix by adding metallic ringing.

## 6. Sync with sprites
- Sound starts at sprite frame 0. The transient/onset of each hit lands within +/-1 frame, and no more than 25 ms, of the meta.json hit frame. Peak frame should carry the loudest moment or a clear accent (level within 3 dB of the sound's peak) unless the sprite notes say the peak is visual only.
- Multi-hit sounds: consecutive hits must be separable. Envelope dip between consecutive hit peaks >= 6 dB; otherwise the hits blur into one.
- Library sounds: transient offset (time from file start to hit transient) documented in meta.json.

## 7. Loops
- Seam: sample jump at the wrap <= 1x the 99th percentile sample difference; 50 ms head/tail RMS difference <= 2 dB; spectral flux at the seam <= 2x the median frame flux.
- Loop length should be a whole number of sprite loop cycles where the sprite loops.
- Intro/outro or documented loop points for implementation.

## 8. Variation
- Repeated sounds (basic slash, light hit, arrow hit): 3-4 variants. Elemental hits/casts: 2-3 variants. Plus runtime pitch/gain randomisation metadata. One file per repeated event = FIX. [S9]

## 9. Metallic ring check
- Proxy: share of 1.5-9 kHz energy in narrow spectral peaks that persist >= 120 ms (ring_tonal_persistence), read together with the 1.5-9 kHz share and the spectrogram. Tonal musical notes and pads also score high, so a high score is a prompt to inspect, not proof of metal.
- Non-metal, non-slash sounds: inspect any score > 0.2 where the 1.5-9 kHz share > 0.05. Sustained inharmonic high partials on non-metal material = FIX/REDO.

## 10. Gacha rarity reveals (spark < blaze < nova < eclipse)
- Duration strictly increasing.
- Max-400 ms loudness non-decreasing, each rung >= +1 LU over the previous.
- Low-end (< 250 Hz) share and spectral density/flux non-decreasing; top rarity gets the biggest low end and the richest tail.
- Rungs differ in timbre/gesture, not only level; the top tier may use a short pre-drop silence. [S10][S11]

## 11. Anime conventions
Whoosh into shing on blades, cut-in sting for ultimates, held-breath dip before a big release, rising charge resolving into a hit, reverb/decay tail on stingers. Use them where the picture supports them, not as decoration. [S12]

## 12. Reference material
For material checks (does this read as wood, stone, metal?), compare against CC0 recordings of real impacts, e.g. freesound.org CC0 wood/stone/metal hits. Not downloaded for batch 01; add to review/reference/ only if clearly CC0 and licence noted.

## Sources
- [S1] Audiokinetic, "Mastering a Game with Wwise, Part 1": https://www.audiokinetic.com/en/community/blog/mastering-a-game-with-wwise-part1/
- [S2] Sony ASWG-R001, average loudness and peak levels on PlayStation platforms (-24 LUFS, -1 dBTP): https://gameaudiopodcast.com/ASWG-R001.pdf
- [S3] Tvashta Studio, "LUFS for Game Audio: Loudness Targets": https://tvashtastudio.com/blog/lufs-loudness-for-game-audio
- [S4] Cotorano Audio, "Impactful Hit Sounds: Sharp Transient, Solid Body, Hit-Stop Pairing": https://bgm.cotorano.com/blog/impactful-hit-sound-effects/
- [S5] SfxMaker, "How to Layer Game Sound Effects Without Creating Muddy Mixes": https://sfxmaker.org/blog/how-to-layer-game-sound-effects-without-creating-muddy-mixes.html
- [S6] Audiokinetic, "Route, Prioritize, Adapt - Wwise Tactics for Combat Audio Mixing": https://www.audiokinetic.com/en/community/blog/enotria-the-last-song/
- [S7] Oliver Smith, "How to make your Mobile Game's Audio Sound Better": https://www.oliversmithsound.com/blog/how-to-make-your-mobile-game-sound-better
- [S8] Game Developer, "Making Good-sounding Audio for Mobile Games": https://www.gamedeveloper.com/audio/making-good-sounding-audio-for-mobile-games
- [S9] SfxMaker, "How to Create a Sound Variation System to Avoid Repetition": https://sfxmaker.org/blog/how-to-create-sound-variation-system-to-avoid-repetition.html
- [S10] Game Design Lab, "Audio Design: Gacha mechanics systems": https://teemo.dev/game-design/concepts/gacha-games/systems/audio-design/
- [S11] Japan Gacha Lab, "The Hidden Sound Engineering Behind Every Gacha Summon": https://japangachagachalab1965.com/gacha-audio-design-summon-sound-engineering/
- [S12] Pro Sound Effects blog, "Anime Sound Effects: Recreating Recognizable Sounds of an Iconic Genre": https://blog.prosoundeffects.com/anime-sound-effects-recreating-recognizable-sounds-of-an-iconic-genre
