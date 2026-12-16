# 06 — Fix pass (Part A) and signature sounds (Part B): what changed and what I learned

Date: 2026-12-16 (Echo SFX). Applies study/03-05 and Sound Check's review/batch-01.md (sounds at 6c9161f).

## Result against Sound Check's 12 targets (review/batch-01.md section c)
Scored with Sound Check's own tool (review/tools/sc_analyze.py, unmodified) plus tools/check_targets.py: **12/12 pass**.

| # | Target | Before (batch-01 / my baseline) | After |
|---|---|---|---|
| 1 | Loudness ladder | every one-shot at -14 LUFS, no escalation | basics max -15.4, heavy/crit -6.4..-6.3 (9.0 LU gap), ult release -3.7 (2.6 over heavy), loops 6.4-9.5 LU under combat median |
| 2 | Phone (300 Hz-8 kHz) | void/curse/heavy/crit/arrow-hit -8 to -17 LU | every combat/ability/signature sound ≥ -6 LU and ≥15% kept; worst fire-hit -5.5/19%, void-hit -4.8/24% |
| 3 | Chant-bed | sub-heavy drone | centroid 285 Hz, sub 18.7% |
| 4 | Double-X dip | under 6 dB | 14.6 dB between the two cuts |
| 5 | Gacha ladder | blaze/nova quieter than spark | -12.0 / -10.5 / -9.2 / -6.0 (steps 1.5/1.3/3.2 LU), 1.5-9 kHz share 0.5/2.5/16/17% |
| 6 | Variants | none | 4 slash-arc, 4 hit-spark, 4 arrow-hit, 3 arrow-release, 2-3 element casts/hits |
| 7 | Identity (MFCC ≥3) | near-duplicates | crit/heavy 6.0, gold/flame aura 18.3, charge/beam-charge 14.2, fire-burst/fire-hit 20.1, void-rift/void-hit 4.5 (lowest); no byte-identical pairs |
| 8 | Mono fold | aura-holy -3.75 | worst holy-pillar -2.83 dB |
| 9 | Sync | curse peak late, void-hit transient late | all sprite/signature hits within 25 ms; curse envelope peak 0.338 s (target 0.300 ±0.05); void-hit transient 0.0 s |
| 11 | Headroom | — | max WAV -1.51 dBTP, max OGG -1.00 dBTP (right on the limit) |
| 12 | Coverage | no tide, 0/18 signature | tide palette, 18/18 signature |

## A measurement bug in sc_analyze.py (reported, not fixed: it is Sound Check's file)
`momentary_max` applies the pyloudnorm K-weighting filters along axis -1, which on a (samples, channels) array runs across channels, not time. So its "LUFS M max" is not frequency-weighted: a 1 kHz sine reads -3.35 in stereo but -6.04 mono, and a 100 Hz sine reads like 1 kHz. Mono files read about 3 dB low, stereo files about 3 dB high. I re-ran a local copy with `axis=0` (not committed): all 12 targets still pass (ladder: basics -18.6, heavy/crit -10.5..-10.0, release -8.0; gacha steps 1.5/2.0/1.3 LU). Sound Check should fix line 47 when they next touch the tool.

## What I learned / changed in method
- **A limiter in a normalise loop is a compressor.** The first pipeline normalised, tanh-clipped, re-normalised five times. Each pass raised quiet material about 2x, so every signature came out as a flat block. Spectrograms looked fine, and only the waveform sheets showed it. Now: look-ahead gain envelope (min-filter + moving average), never boosts, capped at 6 dB gain reduction, and whatever is left is turned down as a whole. Always look at waveforms, not just numbers.
- **Implied bass must follow the envelope.** Saturating the sub with a fixed drive gives a constant-level buzz. Normalising the low band by its own envelope, saturating, and multiplying the envelope back gives harmonics that rise and fall with the boom. A sub low-shelf made the phone drop worse and was removed.
- **Onset detectors want sharp edges.** Hits that "land" on a swelling layer were found 25-40 ms late. A 0.2-0.3 ms-attack noise tick on the hit frame fixes sync without changing the character.
- **Distinct means different recipes, not different gain.** fire-burst reused fire-hit's body (MFCC 2.7). Rewriting fire-hit as a smaller, brighter flare + sizzle gave 20.1.

## Signature sounds (Part B)
18 sounds in signature/<character>/<effect>/, built by tools/build_signature.py. They are timed to each sprite's sync block (Moonfall uses the retimed 12 frames @ 12 fps, hits 3/4/5, end 11). Each uses its element palette and gets a per-character motif. Where sfx_hint asked for glassy chimes, bells, gem chimes or tinkles, I used non-metal replacements and say so in that meta.json's `design`. Moonfall shares the minor 'ah' choir stab with the generic crescent ultimate release. Voice/chant slots are declared but empty.

## Honest weak spots
- Nobody has listened yet. Every number here is measured, not heard.
- All synthesis is procedural. Choirs are formant approximations, and water and wind are noise models. They read as "game-y" rather than recorded.
- ui/reveal-spark has the highest ring proxy (0.96, two soft sine notes). It isn't metal, but it is very tonal. Sound Check may flag it.
- OGG true peak sits exactly at -1.00 dBTP on the loudest ultimates.
- 27 batch-3 sprites (gacha/particles/stage/status) have no sounds yet, by instruction. The sr/ssr/ur/lr ↔ spark/blaze/nova/eclipse mapping is left open in sfx_manifest.json and sfx_events.json.
