# 02 - Why everything sounded like coins, and the rule going forward

Date: 2026-12-16 (Echo SFX). Trigger: Raf listened to the first library and asked "Why so much coin smash sounds?"

## What happened

The first build (commits up to 98e0980) used metallic synthesis as a generic "sweetener" on almost every sound:

- `metal_hit` (inharmonic modal partials) was used for impacts, wood, nature and arrows, not just metal.
- `bell` (FM) and `sparkle` (dozens of short high bell grains, 2.5-9 kHz) were layered onto holy, light, ice, buffs, auras, the ultimate stems and the gacha stings.
- The blade `shing` was long and bright, and FM rings were added to void and ultimate releases.

Each of these layers is a cluster of inharmonic high partials with a ringing decay. That is exactly what coins, keys and small bells sound like. Stacked across the library, the sounds lost their element identity and all read as the same "coin smash". It was over the top for its own sake, which breaks Raf's standing rule: **epic but coherent; big moments must make sense for the scene and fit the rest of the game's sound.**

A second cause: nobody could listen during the build. Review relied on waveforms, spectrograms and sync checks, which show timing and levels but not "does this sound like metal".

## Measuring it (rough guide only)

`clink` metric: share of 2-9 kHz energy sitting in narrow, slowly decaying tonal peaks. It is relative, not a listening test. It also flags pitched musical notes, so read it together with the band share (how much energy is in 2-9 kHz at all).

| Sound | before | after |
|---|---|---|
| magic/light-cast | 0.910 | 0.001 |
| magic/light-hit | 0.916 | 0.022 |
| magic/holy-pillar | 0.887 | 0.004 |
| auras/aura-holy | 0.887 | 0.085 |
| magic/ice-cast | 0.862 | 0.047 |
| magic/ice-shard-burst | 0.689 | 0.010 |
| abilities/buff-power-up | 0.650 | 0.024 |
| impacts/critical-hit-flash | 0.630 | 0.022 |
| slashes/heavy-crescent-slash | 0.841 | 0.065 |
| slashes/sword-slash-arc | 0.570 | 0.086 |
| slashes/double-x-slash | 0.715 | 0.272 (kept blade shing, toned down) |
| ults/crescent-ultimate/chant-bed | 0.976 | 0.007 |
| ults/crescent-ultimate/aftermath | 0.897 | 0.002 |
| ults/crescent-ultimate/full-mix | 0.531 | 0.040 |
| ui/reveal-eclipse | 0.944 | 0.017 |
| ui/summon-portal | 0.230 | 0.004 |
| projectiles/arrow-hit | 0.626 | 0.619 |

arrow-hit still scores high, but the peaks are the low 140 Hz wooden shaft pluck and its harmonics (mostly below 1 kHz; its 2-9 kHz band share is 0.025). It is a wood thunk, not a ping. ui/reveal-spark (0.534) and ui/reveal-blaze (0.833) are now low warm soft-note melodies; their 2-9 kHz band share is 0.001 and 0.004, so the metric is flagging pitched notes.

## What replaced the metal

- New non-metallic helpers in tools/sfxsynth.py: `air_tail`, `rubble` (dull dirt/debris scatter), `wood_thunk`, `creak`, `ice_crunch`, `crystal_touch` (very short glassy tone, ice only), `soft_note` (warm UI note, no FM clang), `warm_tick`, `air_shimmer` (breathing air noise, unpitched).
- Impacts: thump/body, low boom, rubble, sub drop.
- Fire: roar, crackle, whoomph.
- Lightning: crack, sizzle, thunder tail (unchanged, it had no metal).
- Holy/light: warm choir-like pad swell and soft air.
- Void: deep tearing, reversed swells, low rumble, implosion.
- Nature: creak, leaf rustle, earth/wood thunk.
- Arrows: wooden thunk and low thud.
- Curse: dark low drone, no chain jingle.
- Buff/charge: rising air and energy, soft warm pulses.
- Aura loops: pad and breathy air, no bell grains.
- Gacha: pad-based, warmer, fewer and lower grains; eclipse is a grand low swell.
- Slashes: blade shing kept but shorter decay (x0.55), lower FM index, lowpassed around 6.5 kHz, more air/swish.
- Critical hit: one very short glint (18 ms decay), no ring.

## Rule going forward

1. **Metallic transients are reserved for metal.** Blade shing only on slashes (and the crescent ultimate release, which is a crescent blade). A subtle crystal touch only on ice. The critical hit may have one short glint.
2. Every other "sparkle" must be element-appropriate: air, fire crackle, frost crunch, debris, leaves, choir pad. Ask "what material is making this sound?" before adding a layer.
3. Epic but coherent: add size with low end, body, width and tail, not with more high ringing layers.
4. Before calling a batch done, run the clink metric across all sounds and look at any non-slash sound above ~0.2; then have a human listen. Metrics do not replace ears.

## Still weak / unchecked

- Nobody has listened to the redo yet. Raf's ears are the real test.
- Removing the bright layers made some sounds darker: chant-bed, aftermath, void-hit/void-rift and debuff-curse now sit mostly in the low end and may feel dull or muddy on phone speakers.
- Holy/light are now soft pads; they may read as too gentle for "Seraph Judgement".
- The gacha reveals are warm and simple; spark and blaze may sound plain.
- Nature sounds are synthesised creaks and rustles; they may not read clearly as wood/leaves.
- 13+ signature sprites in Veilforge-Attacks/signature/ still have no sounds.
