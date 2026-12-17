# Batch 01 review (Sound Check)

**Reviewed state:** sound files as of commit **6c9161f** ("Redo pass: remove coin-like metallic/bell layers"). HEAD is c4a9841, which only adds study/ and a NOTES line; \`git diff 6c9161f HEAD -- '*.wav' '*.ogg' '*/meta.json'\` is empty, so the audio is identical.
**Scope:** all **51** sound.wav files (the brief said 49; the manifest and README also say 51 = 18 sprite-synced + radiant-beam/sustain-loop + 32 others). 18 sprites in Veilforge-Attacks are matched; 18 signature sprites have no sounds yet.
**Method:** review/tools/sc_analyze.py (metrics in review/sc-batch-01/, spectrograms in review/spectrograms/, full vs phone-sim), plus envelope, partial and timeline checks. Nobody has listened; this is analysis only. Criteria: review/criteria.md.

## Result: NOT APPROVED
**0 PASS / 46 FIX / 5 REDO.** The library is technically clean (48 kHz, no clipping, all true peaks <= -1 dBTP on WAV; loop seams fine; most sprite hits land within 12 ms of the hit frame; provenance stated on every meta.json: original procedural work, no third-party material). But it fails the ladder, phone translation, variation and identity checks.

Short-window loudness below is **max momentary (loudest 400 ms, K-weighted)**. "Phone" = loudness drop through the phone simulation (HPF 300 Hz, LPF 8 kHz) and energy retained.

## Verdict table
| # | Sound | Verdict | Key numbers | One-line reason |
|---|---|---|---|---|
| 1 | abilities/buff-power-up | FIX | M400 -9.3, phone -2.0 LU / 44% | peak synced (+4 ms); single variant; sits in the flat -14 ladder |
| 2 | abilities/charge-up | FIX | TP -1.5, phone 28% | near-duplicate role of beams/beam-charge and ult charge; peak frame -27 ms; no variants |
| 3 | abilities/debuff-curse | REDO | centroid 132 Hz, phone -9.7 LU / **4.1%**, M400 -6.0 | almost all low end, barely audible on a phone; envelope peak 0.474 s vs sprite peak 0.300 s; spectrally a low boom like void |
| 4 | auras/aura-flame | FIX | loop -16, phone 42% | no variants issue, but loop sits only ~2-5 LU under one-shots; seam flux 2.55x median (borderline) |
| 5 | auras/aura-holy | FIX | mono fold **-3.75 dB**, corr -0.16, low-mid 82% | phasey stereo cancels in mono; muddy low-mid pad, reads as generic hum not holy |
| 6 | auras/aura-void | FIX | sub 49%, phone 27% | half the energy below 60 Hz; loop level too close to one-shots |
| 7 | auras/battle-aura-gold | FIX | MFCC dist 2.46 vs aura-flame | effectively the flame aura; gold identity missing; loop 1.6 s = 2 sprite cycles (ok) |
| 8 | beams/beam-charge | FIX | phone 34% | overlaps charge-up / ult charge in role and timbre |
| 9 | beams/beam-end | FIX | phone 38% | fine on its own; not linked to charge/sustain as one beam event |
| 10 | beams/beam-sustain | FIX | sub **64%**, phone -4.1 LU / 19% | beam body is mostly sub; byte-identical to radiant-beam/sustain-loop |
| 11 | beams/radiant-beam | FIX | sub 43%, phone 27% | hits synced (+1 to +8 ms) but body dominated by sub; identity weak on phones |
| 12 | beams/radiant-beam/sustain-loop | FIX | identical md5 to beam-sustain | duplicate; manifest lists it as a separate sound |
| 13 | impacts/critical-hit-flash | FIX | phone -8.1 LU / **6.6%**, low 86% | loses its weight on phones; MFCC-close to heavy impact and ult release; crit not distinct |
| 14 | impacts/heavy-impact-burst | FIX | phone -8.9 LU / **7.5%**, low 88% | heavy boom with almost no 300 Hz-2 kHz body; weak on phones |
| 15 | impacts/hit-spark | FIX | low 83%, phone **-9.0 LU** / 12.5% | basic light hit is a low thump; loses as much on phones as the heavy hits; no variants |
| 16 | magic/fire-burst | FIX | phone -8.1 LU / 9.1%, low 83% | phone-weak; MFCC dist 1.86 from fire-hit (near copy) |
| 17 | magic/fire-cast | FIX | phone 72% | sound itself OK; single variant, flat ladder |
| 18 | magic/fire-hit | FIX | phone -7.2 LU / 9.5%, M400 -5.3 | phone-weak; louder (M400) than ult release (-5.7) |
| 19 | magic/holy-pillar | FIX | crest 20.1, pres+air 29%, mono -2.9 dB | not actually gentle (see below); but mono loss, and ladder/variants |
| 20 | magic/ice-cast | FIX | phone 84% | OK technically; single variant |
| 21 | magic/ice-hit | FIX | TP -1.6, phone 43% | OK technically; single variant |
| 22 | magic/ice-shard-burst | FIX | phone 48% | hit synced (+5 ms); sprite peak frame at -7 dB; near copy of ice-hit |
| 23 | magic/light-cast | FIX | phone 89% | slow swell suits a cast; single variant |
| 24 | magic/light-hit | FIX | low 80%, phone -5.6 LU / 16% | light hit is mostly low thump; weak holy identity |
| 25 | magic/lightning-cast | FIX | phone 68% | OK technically; single variant |
| 26 | magic/lightning-hit | FIX | TP -1.5, phone 41% | OK technically; single variant |
| 27 | magic/lightning-strike | FIX | phone 46% | both strikes synced (+5/+10 ms); near copy of lightning-hit (MFCC 2.20) |
| 28 | magic/nature-cast | FIX | phone 32%, 4-8 kHz ~10% | some rustle, but dominated by low end; wood/leaf identity unclear |
| 29 | magic/nature-hit | FIX | low 89%, phone -7.0 LU / **9.0%** | reads as a low thud; leaf/wood cues tiny |
| 30 | magic/nature-thorn-bloom | FIX | low 82%, phone 14% | low-heavy; sprite peak frame at -8 dB; near copy of nature-hit (MFCC 3.04) |
| 31 | magic/void-cast | FIX | phone 69% | cast translates OK; single variant |
| 32 | magic/void-hit | REDO | centroid 135 Hz, phone -10.3 LU / **4.9%** | sub/low boom; nearly gone on phones; peak at 0.27 s with no documented offset |
| 33 | magic/void-rift | REDO | centroid 113 Hz, phone -11.6 LU / **3.0%** | same problem; the maw/tearing does not survive a phone speaker |
| 34 | projectiles/arrow-hit | REDO | low 92%, phone **-12.0 LU** / 6.3%, ring proxy 0.58 | low tonal thunk, drops 12 LU on phones; ringing body needs a material check |
| 35 | projectiles/arrow-release | FIX | phone 90% | OK technically; no variants |
| 36 | projectiles/arrow-whoosh | FIX | phone 98% | OK technically; no variants |
| 37 | projectiles/spirit-arrow | FIX | loop, phone 95% | seam OK; no intro/outro |
| 38 | slashes/double-x-slash | FIX | dip between hits **2.8 dB** (4.1 dB >2 kHz) | two hits 50 ms apart blur into one swish (see below) |
| 39 | slashes/heavy-crescent-slash | FIX | phone 74% | synced (+1 ms), translates well; single variant, ladder |
| 40 | slashes/sword-slash-arc | FIX | phone 94% | synced (+4 ms), clean basic; but not quieter than skills; no variants |
| 41 | ui/reveal-blaze | FIX | M400 **-12.3** (spark -11.4) | quieter than spark; tonal pad chord, plain |
| 42 | ui/reveal-eclipse | FIX | M400 -9.0, phone -4.2 LU | top rung works (longest, loudest, most low end) but loses level on phones |
| 43 | ui/reveal-nova | FIX | M400 **-12.0** (spark -11.4) | quieter than spark; middle of ladder dips |
| 44 | ui/reveal-spark | FIX | M400 -11.4, two sustained tones | plain two-note pad; loudest of the lower three rungs |
| 45 | ui/summon-portal | FIX | phone 91% | translates well; level relative to reveals not defined |
| 46 | ults/crescent-ultimate/aftermath | FIX | centroid 180 Hz, phone -7.9 LU / 10.5% | low rumble, thin on phones |
| 47 | ults/crescent-ultimate/chant-bed | REDO | centroid **66 Hz**, sub 94%, phone **-17.0 LU / 0.3%** | inaudible on a phone; a chant bed needs mid-range musical content |
| 48 | ults/crescent-ultimate/charge | FIX | phone 41% | OK; close to beam-charge in timbre (MFCC 3.81) |
| 49 | ults/crescent-ultimate/cutin-sting | FIX | phone 49% | OK; mono fold -2.1 dB |
| 50 | ults/crescent-ultimate/full-mix | FIX | phone: aftermath ~-15 dB vs full | structure is good (dips before cut-in and release) but chant/aftermath sections drop out on phones |
| 51 | ults/crescent-ultimate/release | FIX | M400 -5.7, phone 18% | not louder than ordinary fire hits (M400 -5.3); close to crit/heavy in timbre |

## (a) Issues study/05 missed
1. **The basic light hit is also phone-weak.** impacts/hit-spark: 83% of energy in 60-250 Hz, phone drop -9.0 LU, retained 12.5%. study/05 lists hit-spark phone loss as -5.8 and leaves it out of the low-heavy list. On a phone the light hit loses about as much as heavy (-8.9) and crit (-8.1), so the weight contrast is not the only problem: the most repeated combat sound gets thin.
2. **More low-heavy sounds:** magic/light-hit (low 80%, phone -5.6 LU / 15.6%), magic/nature-hit (89%, -7.0 / 9.0%), magic/nature-thorn-bloom (82%, -4.7 / 13.8%).
3. **Beam body is sub.** beams/beam-sustain and radiant-beam/sustain-loop have **64%** of energy below 60 Hz (radiant-beam one-shot 43%), retained 19%. study/05 does not flag the beam body.
4. **aura-holy cancels in mono:** L/R correlation -0.16, mono fold-down loss **-3.75 dB**. study/05 says wide sounds "should be checked in mono"; checked: it fails the 3 dB gate. holy-pillar -2.9 dB (borderline).
5. **aura-flame loop seam** spectral flux is 2.55x the median frame flux (other loops 1.0-1.4x). Sample jump is fine; listen for a timbre step at the wrap.
6. **debuff-curse timing:** its envelope peak is at 0.474 s, 174 ms after the sprite peak frame (0.300 s). At 0.300 s the level is -3.8 dB and rising, so the "brand slam" lands late.
7. **Sprite peak frames carry no accent** on ice-shard-burst (peak frame level -7.7 dB), nature-thorn-bloom (-8.3 dB) and hit-spark (-5.9 dB). Hit frames are synced, so this is minor, but named skills lose their visual climax.
8. **Full-mix phone profile:** in the ult full mix the aftermath section (5.6-8 s) sits around -12 to -25 dB rel. peak in full band but around -17 to -34 dB in phone-sim, i.e. ~5-10 dB further down. The chant/charge build survives better on phones than the chant-bed stem alone suggests, because the charge stem has HF content.
9. **Double-x-slash hits blur** (Echo suspected; study/05 does not cover it). Hits are at 0.050 s and 0.100 s. Envelope peaks: first hit 50 ms (-2.0 dB), dip at 72 ms (-4.8 dB), second hit 104 ms (0.0 dB). **Dip only 2.8 dB** full band, 4.1 dB above 2 kHz. Target >= 6 dB. Fix: shorten the first swish decay so it drops >= 6 dB before 100 ms, and give the second hit a distinct transient/pitch.
10. **OGG true peaks** are close to the ceiling on light-hit (-1.17), void-hit (-1.15), ice-hit (-1.35) and debuff-curse (-1.43): still <= -1, but little room for stacking.

## (b) Where study/05 is wrong or misleading
1. **Holy "too gentle" is not supported.** magic/holy-pillar has the highest crest in the library (20.1 dB), attack to peak 54 ms, and 29% of energy in 2 kHz+ (lightning-strike 58%, ice-shard 53%, but crit 2.7%, fire-burst 2.7%). Its hit is on the hit frame (+4 ms). The spectrogram shows a sharp bright burst at 0.17 s with an airy tail. The real holy/light problems are light-hit being a low thump (low 80%) and aura-holy being a muddy, mono-cancelling pad. Don't "fix" holy-pillar by adding bright ringing layers; that risks bringing back the coin problem.
2. **Gacha "depends on length and layers" understates the dip.** Max momentary: spark **-11.4**, blaze **-12.3**, nova **-12.0**, eclipse -9.0. Spark is the loudest of the first three rungs, and spark/blaze are >97% mid-band tonal pads (ring proxy high because of sustained musical tones, not metal). Brightness does not escalate either: centroid spark 783, blaze 764, nova 806, eclipse 316 Hz.
3. **Max400 values differ from mine** (e.g. heavy -10.9 in study/05 vs -6.5 here; fire-hit -9.7 vs -5.3; chant-bed -10.7 vs -3.9). Rankings mostly agree, but absolute values should not be mixed between the two methods. Use one method for the fix-pass check: review/tools/sc_analyze.py.
4. **Phone figures differ by method** (study/05: 6th-order HPF 350 Hz; mine: 4th-order HPF 300 Hz + LPF 8 kHz). Same worst offenders, different ordering in the middle (hit-spark).

## (c) Acceptance targets for Echo's fix pass
Checked with review/tools/sc_analyze.py on the next commit.
1. **Ladder (max momentary LUFS):** basics (sword-slash-arc, hit-spark, arrow-hit, arrow-whoosh) at least 4 LU below heavy-impact and crit; heavy/crit at least 2 LU below ult release max momentary; no element hit louder than ult release; loops/auras 6-10 LU below combat one-shots.
2. **Phone:** every combat one-shot phone drop >= -6 LU and retained >= 15%; chant-bed and aftermath drop >= -6 LU (>= -8 LU acceptable for aftermath only if retained >= 15%); nothing below 5% retained. Low-heavy list to fix: void-hit, void-rift, debuff-curse, chant-bed, aftermath, arrow-hit, hit-spark, heavy, crit, fire-hit, fire-burst, nature-hit, nature-thorn-bloom, light-hit, beam sustains.
3. **Chant-bed:** centroid >= 250 Hz, sub (<60 Hz) share <= 40%.
4. **Double-x-slash:** envelope dip between the two hit peaks >= 6 dB; each hit peak within 25 ms of 0.050 / 0.100 s.
5. **Gacha:** duration spark < blaze < nova < eclipse; max momentary non-decreasing with each step >= +1 LU; low-end share non-decreasing; each rung distinct in gesture.
6. **Variation:** >= 3 variants for sword-slash-arc, hit-spark, arrow-hit, arrow-release; >= 2 for each element hit/cast.
7. **Identity:** MFCC distance >= 3.0 for crit vs heavy, gold aura vs flame aura, charge-up vs beam-charge, and each sprite spell vs its library hit; no byte-identical files unless the manifest marks the reuse.
8. **Mono:** mono fold-down loss <= 3 dB on every sound (aura-holy now -3.75).
9. **Sync:** hit transients within +/-25 ms of hit frames; debuff-curse main peak within 50 ms of 0.300 s; library sounds document transient offset (void-hit).
10. **Metal:** no new sustained ringing partials on non-metal sounds; blade shing only on slashes/blade ult release.
11. **Headroom:** true peak <= -1 dBTP on WAV and OGG; frequent basics <= -2 dBTP.
12. **Coverage:** tide/water palette, signature sprites, provenance on every new file.

## Metallic ring check
No coin-like sustained high ringing found on non-metal sounds. Slash shings are short (sword-slash-arc ~3 kHz partial decays within ~150 ms). High ring-proxy scores on reveal-spark (0.95), reveal-blaze (0.86) and reveal-nova (0.21) come from sustained musical pad tones at 500-1000 Hz, not metal. arrow-hit (0.58) has a ringing tonal body at 560-2100 Hz decaying over ~250 ms; check it reads as wood, not metal. critical-hit glint is short and low level (partials -28 dB).


## Erratum (batch-02, 2026-12-17): loudness-axis bug in sc_analyze.py

Echo SFX reported (study/06) that `momentary_max` in review/tools/sc_analyze.py applied the K-weighting filters across channels instead of along time. **The bug was real.** `f.apply_filter(y)` calls `scipy.signal.lfilter`, which filters the last axis. My loader returns (samples, channels), so for every file in this batch (all stereo) the filter ran across the two channels. The fixed tool filters with `axis=0`, per channel.

Checked against reference sines (-20 and -30 dBFS, 50 Hz to 5 kHz):

| signal | buggy | fixed | pyloudnorm | ffmpeg ebur128 |
|---|---|---|---|---|
| 1 kHz, mono (samples,1) | -20.02 | -23.05 | -23.05 | -23.0 |
| 1 kHz, stereo | -17.33 | -20.03 | -20.03 | -20.0 |
| 50 Hz, stereo | -17.33 | -24.65 | -24.65 | -24.6 |
| 100 Hz, stereo | -17.33 | -21.86 | -21.86 | -21.8 |
| 5 kHz, stereo | -17.33 | -16.72 | -16.72 | -16.7 |

One correction to Echo's description: on the (samples,1) arrays the tool actually loads, mono files read about 3 dB **loud**, not quiet. The buggy filter gave no bass roll-off and no treble shelf either, so the error depended on the spectrum: from +0.4 LU (bright sounds) to -6.8 LU (chant-bed).

**Re-measured 6c9161f audio with the fixed tool** (the snapshot is byte-identical to 6c9161f):
- Max momentary LUFS moved by -6.75 to +0.36 LU (median -3.1). Examples: heavy -6.54 -> -10.85, crit -6.98 -> -11.08, ult release -5.68 -> -9.63, fire-hit -5.32 -> -9.69, chant-bed -3.92 -> -10.67. The per-sound table above still shows the old values.
- Ladder, corrected: basics sword -13.89 / hit-spark -14.08 / arrow-hit -14.71; heavy -10.85 and crit -11.08 are only about 3 LU above the basics; elemental hits (-9.7) are as loud as the release (-9.63). The ladder still fails.
- Gacha, corrected: spark -14.45, blaze -15.48, nova -15.31, eclipse -13.61. Blaze and nova are still quieter than spark, so the dip stands.
- Loops, corrected: aura loops sit about 2-4 LU under the one-shot median (-11.33). Still too close.
- Phone drop changed only for the three short sounds measured on a momentary basis: hit-spark -9.04 -> **-6.41** LU, arrow-hit -12.02 -> -9.89, arrow-release -0.47 -> -0.26. Retained % is unchanged. Section (a)1 overstated hit-spark's phone drop (-9.0 LU). It still fails on 12.5% retained (target >= 15%).
- Section (b)3 was **wrong**. study/05's max400 values (heavy -10.9, chant-bed -10.7, gacha -14.4/-15.5/-15.3/-13.6) match the corrected tool. The difference came from my bug, not from Echo's method. I withdraw that point.
- **Verdicts unchanged: 0 PASS / 46 FIX / 5 REDO, NOT APPROVED.** Every finding rested on rankings, phone retention, timing, similarity or spectra, or on loudness gaps that survive the correction.
