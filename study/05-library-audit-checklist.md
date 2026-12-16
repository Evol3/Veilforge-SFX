# 05 - Library audit checklist and results (Echo SFX, 2026-12-16)

Derived from [03 fundamentals](03-game-audio-design-fundamentals.md) and [04 implementation](04-game-audio-implementation.md), then applied to the library.

**Audited state:** commit 6c9161f "Redo pass: remove coin-like metallic/bell layers, keep metal only for blade shing" (the clink redo, committed 19:43 GMT). I took a snapshot of the working tree at 19:42 GMT while the redo was still uncommitted; after it was committed I compared the two, and every sound.wav is identical (only OGG re-encodes, description text and docs changed). So the numbers below describe the committed redo.

**Method:** analysis only. Nobody has listened to these sounds in this study, including me. I used review/analysis.json, the review/sheet_*.png spectrograms, the build recipes in tools/build_core.py and tools/build_sprites.py (read only), and a separate analysis script kept outside the repo. Extra measures: max 400 ms loudness, stereo correlation, band shares, a phone-speaker simulation (6th-order high-pass at 350 Hz, then loudness loss), long-term spectrum similarity between sounds, and 100 ms loudness envelopes. The clink itself is out of scope here; see study/02.

## A. Checklist

| # | Check | Pass condition |
|---|---|---|
| 1 | Palette | every layer belongs to the element's material list (03 section 3); metal only for metal |
| 2 | Identity | sounds of different elements/categories are distinguishable; no near-duplicates across categories |
| 3 | Layers | transient + body + tail present as the role needs; no more than ~5 layers |
| 4 | Frequency slot | category sits in its home band; loops/auras leave 1-4 kHz for hits and voice |
| 5 | Phone translation | important sounds keep a readable part in 300 Hz-4 kHz; phone-sim loss not extreme |
| 6 | Escalation | basic < skill < heavy/crit < ultimate in loudness, low end, length, width; basics quiet and short |
| 7 | Loudness consistency | same role = similar perceived loudness; short sounds measured with a short window |
| 8 | Headroom | true peak <= -1 dBTP, ideally <= -3 on frequent sounds |
| 9 | Variation | 3-4 variants for repeated sounds, 2-3 for elemental, with runtime randomisation metadata |
| 10 | Sync | transient on sprite hit frame; library sounds document their transient offset |
| 11 | Tails | frequent sounds short; tails don't overlap the next action |
| 12 | Loops | seamless, with intro/outro or documented loop points |
| 13 | Metadata for implementation | event id, bus, priority, max voices, gain, variants, loop points |
| 14 | Coverage | every sprite has a sound; every game element has a palette |
| 15 | Listening | a human listened on headphones and on a phone speaker |

## B. Measurements (key columns)

Loudness figures: "LUFS" is the stored integrated value; "max400" is the loudest 400 ms window; "phone" is loudness loss in the phone simulation.

| Sound | Type | Dur s | LUFS | max400 | TP dBTP | Phone loss dB | Stereo corr |
|---|---|---|---|---|---|---|---|
| slashes/sword-slash-arc | one-shot | 0.41 | -14.0 | -13.9 | -2.9 | -0.1 | 1.00 |
| slashes/double-x-slash | one-shot | 0.82 | -14.0 | -11.3 | -3.2 | -0.4 | 0.61 |
| slashes/heavy-crescent-slash | one-shot | 0.83 | -14.0 | -11.7 | -2.6 | -0.8 | 0.59 |
| impacts/hit-spark | one-shot | 0.37 | -14.0 | -14.1 | -1.9 | -5.8 | 1.00 |
| impacts/heavy-impact-burst | one-shot | 1.12 | -14.0 | -10.9 | -2.5 | -9.0 | 0.54 |
| impacts/critical-hit-flash | one-shot | 1.17 | -14.0 | -11.1 | -2.8 | -8.0 | 0.53 |
| magic/fire-cast | one-shot | 0.91 | -14.0 | -12.5 | -4.3 | -1.3 | 1.00 |
| magic/fire-hit | one-shot | 1.22 | -14.0 | -9.7 | -2.4 | -7.2 | 0.57 |
| magic/fire-burst | one-shot | 1.30 | -14.0 | -10.6 | -2.7 | -8.1 | 0.65 |
| magic/ice-hit | one-shot | 1.02 | -14.0 | -9.8 | -1.6 | -1.5 | 0.37 |
| magic/lightning-hit | one-shot | 0.85 | -14.0 | -9.7 | -1.5 | -0.8 | 0.70 |
| magic/light-hit | one-shot | 1.22 | -14.0 | -9.8 | -2.6 | -4.7 | 0.35 |
| magic/nature-hit | one-shot | 0.78 | -14.0 | -10.3 | -1.9 | -6.5 | 0.45 |
| magic/void-hit | one-shot | 1.22 | -14.0 | -11.1 | -1.4 | -10.6 | 0.42 |
| magic/void-rift | one-shot | 1.49 | -14.0 | -11.5 | -1.6 | -11.7 | 0.45 |
| abilities/debuff-curse | one-shot | 1.52 | -14.0 | -10.9 | -1.3 | -9.9 | 0.47 |
| abilities/charge-up | one-shot | 1.20 | -14.0 | -11.7 | -1.5 | -1.9 | 0.51 |
| beams/beam-charge | one-shot | 1.42 | -14.0 | -10.2 | -2.4 | -1.1 | 0.71 |
| auras/aura-flame | loop | 3.00 | -16.0 | -14.8 | -5.7 | -3.0 | 1.00 |
| auras/battle-aura-gold | loop | 1.60 | -16.0 | -15.1 | -4.8 | -2.9 | 1.00 |
| auras/aura-holy | loop | 4.00 | -16.0 | -15.5 | -7.4 | -1.7 | -0.16 |
| projectiles/arrow-hit | one-shot | 0.36 | -14.0 | -12.5 | -2.4 | -9.7 | 1.00 |
| ui/reveal-spark | one-shot | 1.02 | -18.0 | -14.4 | -6.3 | 0.0 | 0.88 |
| ui/reveal-blaze | one-shot | 1.52 | -18.0 | -15.5 | -8.2 | 0.0 | 0.43 |
| ui/reveal-nova | one-shot | 2.21 | -18.0 | -15.3 | -7.4 | -0.5 | 0.25 |
| ui/reveal-eclipse | one-shot | 3.42 | -18.0 | -13.6 | -3.3 | -4.2 | 0.18 |
| ui/summon-portal | one-shot | 2.58 | -18.0 | -13.9 | -6.6 | +0.1 | 0.35 |
| ults/crescent-ultimate/charge | one-shot | 2.41 | -14.0 | -9.5 | -2.9 | +0.1 | 0.51 |
| ults/crescent-ultimate/chant-bed | one-shot | 2.62 | -14.0 | -10.7 | -3.9 | -16.9 | 0.72 |
| ults/crescent-ultimate/cutin-sting | one-shot | 1.47 | -14.0 | -9.8 | -2.5 | -2.4 | 0.24 |
| ults/crescent-ultimate/release | one-shot | 2.21 | -14.0 | -9.6 | -2.4 | -3.3 | 0.28 |
| ults/crescent-ultimate/aftermath | one-shot | 2.62 | -14.0 | -10.2 | -2.3 | -8.1 | 0.25 |
| ults/crescent-ultimate/full-mix | one-shot | 8.16 | -14.0 | -6.5 | -2.1 | -2.4 | 0.31 |

All 51 sounds meet true peak <= -1 dBTP. Frequent sounds with peaks above -2 dBTP: hit-spark -1.9, nature-cast -1.7, ice-cast -1.8, charge-up -1.5, ice-hit -1.6, lightning-hit -1.5, void-hit -1.4, debuff-curse -1.3, void-rift -1.6. Little headroom is left for stacking.

## C. Issues, prioritised

### P1 - fix before wiring into the game

1. **No escalation ladder in level.** Every one-shot is normalised to the same -14 LUFS integrated, so a basic slash is not quieter than a heavy skill. By max 400 ms: sword-slash-arc -13.9 and hit-spark -14.1, heavy-impact -10.9, crit -11.1, elemental hits about -9.7 to -10.6, ultimate release -9.6. The basic sounds are only ~3-4 dB below the heavy ones, and ordinary elemental *library hits* are as loud as or louder than the ultimate release. The ult full-mix reaches -6.5 max400 because stems overlap, which is the one place the ladder works. Fix: role-based offsets (03 section 7), either baked in or as gain_db in metadata for Claude.
2. **Short-sound loudness measurement is misleading.** The build tiles sounds shorter than 0.45 s before measuring LUFS, so hit-spark, arrow-hit, arrow-release and sword-slash-arc report -14.0 while their loudest 400 ms is -12.5 to -14.1 and they are short. Store a short-window loudness too.
3. **No variants anywhere.** 51 sounds, one file each. Basic slash, light hit, arrow hit and elemental hits will repeat constantly in auto-battle. Need 3-4 variants for basics, 2-3 for elementals, plus pitch/gain randomisation metadata.
4. **Low-end-dependent sounds disappear on phone speakers.** Phone-sim loss: ult chant-bed -16.9 dB, void-rift -11.7, void-hit -10.6, debuff-curse -9.9, arrow-hit -9.7, heavy-impact -9.0, fire-burst -8.1, aftermath -8.1, crit -8.0, fire-hit -7.2. study/02 already warned that removing bright layers made void, curse, chant-bed and aftermath darker. On a phone the heavy impact, void hits and the chant bed may become weak or nearly silent. Fix: give low-heavy sounds a mid-range body (saturation harmonics of the sub, a 300 Hz-2 kHz body layer), without bringing back metallic ringing.
5. **Coverage gaps.** 18 signature sprites in Veilforge-Attacks/signature/ (Nyxara moonfall, Homura dragonwake, Mizuki third-tide, etc.) have no sounds. The game element **tide (water)** has no palette or sounds at all (mio-aoba verdant-tide and mizuki third-tide need it). voice/ is empty, so no chants or skill callouts. ults/crescent-ultimate is a generic sequence not mapped to a sprite; Nyxara's moonfall is the natural match.

### P2 - coherence and identity

6. **Near-duplicates across categories (long-term spectrum similarity):**
   - beams/beam-sustain and beams/radiant-beam/sustain-loop are **byte-identical** (same md5). Fine as a reuse, but the manifest should say so rather than list them as two sounds.
   - auras/aura-flame vs auras/battle-aura-gold: similarity 1.00. "Sovereign Flame Aura" is a gold flame aura, so sharing fire is defensible, but the gold layer is tiny (4-8 kHz band -47.5 dB vs -44.5 dB), so the gold aura is effectively the flame aura.
   - impacts/critical-hit-flash vs impacts/heavy-impact-burst: 0.972. Crit is not clearly distinct from heavy.
   - abilities/charge-up vs beams/beam-charge: 0.970. Same riser recipe.
   - abilities/debuff-curse vs fire-hit 0.977 / void-hit 0.950: curse is spectrally a low boom, close to fire and void hits.
   - ult release vs fire-hit 0.973, fire-burst 0.966, heavy-impact 0.926: the ultimate release sits in the same spectral space as ordinary fire and heavy hits; it gets its size mostly from length and width, not identity.
   - Sprite spells vs library hits: fire-burst/fire-hit 0.992, void-rift/void-hit 0.965, lightning-strike/lightning-hit 0.963, ice-shard-burst/ice-hit 0.954, nature-thorn-bloom/nature-hit 0.941. Expected, because the sprite versions reuse the library hit bodies, but named skills should sound more individual than generic hits.
7. **Heavy and crit are darker than the light hit.** Low band (20-150 Hz) share: hit-spark -11.7 dB but with bass 60-250 Hz at -0.9; heavy -0.7 and crit -0.8 low. That part is right. But phone loss is -5.8 dB for the light hit vs -9.0/-8.0 for heavy/crit, so on a phone the weight difference shrinks. Check by ear on a phone.
8. **Gacha rarity ladder is weak in the middle.** max400: spark -14.4, blaze -15.5, nova -15.3, eclipse -13.6. Blaze and nova are *quieter* than spark; escalation relies on length (1.0, 1.5, 2.2, 3.4 s) and layers. Length escalation is good, but each rung should also grow in level and low end. Low band share: spark -52.8, blaze -41.4, nova -33.4, eclipse -8.3 dB: good low-end growth only at eclipse. study/02 notes spark and blaze may sound plain.
9. **Element naming mismatch.** Folders use fire/ice/lightning/light/nature; game ids are flame/tide/storm/void/bloom. Needs a mapping field so Claude can switch by element.

### P3 - polish and implementation readiness

10. **No implementation metadata.** meta.json and sfx_manifest.json have no event id, bus, priority, max voices, gain offset, variants, or intro/outro. See 04 sections 8-10.
11. **Loops have no intro/outro.** auras (4), beam sustains (2), spirit-arrow flight: loop_start 0, no onset or ending sounds. Beam has separate charge/end files but nothing links them as one event.
12. **Library sound transient offsets are undocumented for triggering.** magic/void-hit reaches half its peak energy only at ~0.17 s (peak_at_s 0.16, because of the reverse suck before the boom). If Claude triggers it on the hit frame it will sound late. Other library hits start within ~10 ms.
13. **Tails of frequent sounds.** hit-spark tail ~0.19 s and sword-slash-arc ~0.15 s: good. double-x-slash 0.82 s for a 0.40 s sprite, heavy-crescent 0.83 s for 0.50 s: acceptable. Elemental hits ~1.0-1.2 s: fine for skills, too long if reused for rapid basic elemental attacks.
14. **Stereo.** Many short sounds are dual mono (corr 1.00: hit-spark, sword-slash-arc, arrow sounds, fire-cast, lightning-cast, auras except holy). That is fine for mobile. Wide sounds (aura-holy corr -0.16, holy-pillar 0.02, eclipse 0.18) should be checked in mono for cancellation.
15. **Ultimate structure.** The full-mix envelope shows the intended shape: build from -44 to -16 dB over the charge, a dip to -29 dB just before the cut-in, cut-in around -12, dip to -23, release peak around -9, aftermath decay. The held-breath dips are there. Weak points: chant-bed is almost all below 150 Hz (centroid 66 Hz), so on phones the chant section will be mostly empty until a voice exists; aftermath is also low-heavy (phone loss -8.1).
16. **Not listened to.** Checklist item 15 fails for the whole library.

## D. Per-category summary

| Category | Main structural issues |
|---|---|
| Slashes | no variants; basic slash not quieter than skills; sword-slash-arc dual mono (fine) |
| Impacts | no variants; crit too close to heavy (0.972); heavy/crit lose 8-9 dB on phone; peaks near -2 dBTP |
| Magic | sprite spells nearly equal to library hits; void very low-heavy; tide/water missing; no variants |
| Beams | sustain duplicated byte-for-byte; charge close to abilities/charge-up; no linked intro/loop/outro event |
| Projectiles | arrow-hit low-heavy (phone -9.7); no variants; spirit-arrow loop has no intro/outro |
| Auras | gold ≈ flame; loops at -16 LUFS are only ~2-4 dB under one-shots by max400, should sit lower under combat |
| Abilities | charge-up ≈ beam-charge; curse ≈ low boom of fire/void, phone -9.9 |
| Ultimates | release spectrally close to fire/heavy hits; chant-bed vanishes on phone; not mapped to moonfall; no voice slot in metadata |
| UI / gacha | blaze/nova quieter than spark; no multi-pull rule documented; no UI taps/confirms/level-up sounds yet |

## E. Recommended next steps (not done here)

1. Add role-based gain offsets and short-window loudness to metadata; rebalance basics down and ultimate up.
2. Generate variants for basics and element hits.
3. Add mid-range body to low-heavy sounds (void, curse, heavy impact, crit, arrow-hit, chant-bed, aftermath) and re-check phone simulation.
4. Build the water/tide palette; start signature sounds with Nyxara moonfall mapped to the crescent ultimate.
5. Differentiate crit from heavy, charge-up from beam-charge, gold aura from flame aura.
6. Extend metadata/manifest as in 04, and write sfx_events.json for Claude.
7. Listening pass by Raf on headphones and phone speaker.
