# Batch 03 review: particles, stage, gacha, status (Sound Check)

**Reviewed state:** commit **a250a590e0f153cc3f93b14bdacfd355b71669e4** (a250a59). Batch 3 is in 56acff2, 6b555e5 and a250a59. Analysed in a separate worktree at a250a59. The main clone was clean and already at a250a59, so no pull was needed and none of Echo's files were touched. Sprite hints and sync blocks come from Veilforge-Attacks 5e2f44b.

## Verdict: NOT APPROVED. 29 PASS / 1 FIX / 0 REDO (30 audio files, 24 sound folders, plus 4 silent particle sprites)

All 12 library targets pass at a250a59. Every decoded OGG in the library is at or below -1.33 dBTP (8x). Manifest and sfx_events.json are consistent. The one failure is **gacha/reveal-sr**. It was grown from the *old* ui/reveal-spark, the version batch 02 rejected as a REDO, so it has neither the transient nor the brightness of the fixed spark.

## Per-file verdicts
| File | M400 | OGG TP (8x) | Phone kept | Mono | Ring | Verdict | Note |
|---|---|---|---|---|---|---|---|
| particles/shard-pickup | -18.04 | -9.62 | 99% | -0.34 | 0.94 | PASS | Crystal glint melody, 2.6-5.3 kHz, decays ~160 ms; not a coin |
| particles/shard-pickup/sound_02 | -18.04 | -9.80 | 99% | -0.32 | 0.96 | PASS | Clearly different from the base (waveform corr 0.07) |
| particles/shard-pickup/sound_03 | -18.05 | -10.54 | 99% | -0.85 | 0.96 | PASS | Distinct variant |
| particles: ember-mote, snowflake, rift-mote, ink-petal | - | - | - | - | - | Justified silent | Every hint says "none per particle"; they spawn 3-10 per second, so a sound per particle would be a constant rattle |
| stage/ash-fall | -31.11 | -20.15 | 31% | -2.83 | 0.00 | PASS | Low, dry ash bed (centroid 357 Hz). Mostly lost on a phone, which is acceptable for ambience |
| stage/snowfall-frost | -31.08 | -21.35 | 80% | -2.96 | 0.11 | PASS | Mid bed plus short single-partial glints at 2.8-4 kHz that decay in ~200 ms. Crystal, not bells |
| stage/festival-lantern-sparks | -31.06 | -20.58 | 88% | -2.97 | 0.00 | PASS (note) | Low-mid crowd murmur. The clapper stand-ins are ~30 ms ticks at 1.5 kHz, so not metal. Weakest character of the five (see notes) |
| stage/void-wisps | -31.05 | -20.58 | 20% | -0.74 | 0.00 | PASS | Sub drone (37% at 20-60 Hz) with shimmer swells every ~1.6 s. Seam continuous |
| stage/rain | -31.05 | -23.70 | 85% | -2.23 | 0.00 | PASS (note) | Bright hiss (centroid 2953 Hz, 53% above 2 kHz). Very steady (envelope std 0.69 dB): it reads as rain, but with no drops or gusts |
| stage/boss-aura-rift | -29.06 | -17.23 | 25% | -2.60 | 0.00 | PASS | Deep rumble with a heartbeat swell; seam continuous |
| stage/stage-entry-rift | -11.70 | -2.19 | 21% | -1.99 | 0.00 | PASS | Rising tear into a boom on the frame-7 flash (+8.5 ms). Airy sparkle tail instead of glass ring |
| stage/enemy-dissolve-ash | -15.05 | -5.99 | 66% | -0.64 | 0.00 | PASS | Whump on frame 0 (+24 ms, within 25), then a crumbling hiss that rises and fades |
| stage/enemy-dissolve-ash/sound_02 | -15.07 | -7.92 | 72% | -0.67 | 0.00 | PASS | Variant |
| gacha/summon-circle | -24.54 | -11.22 | 20% | -0.75 | 0.00 | PASS | Low choir hum with a heartbeat pulse at frame 0. The apparent seam step is that pulse, not a click (see loops) |
| gacha/reveal-sr | -15.04 | -6.18 | 100% | -0.87 | 0.97 | **FIX** | The old spark: 0.1% of energy above 2 kHz, no tick, no sparkle |
| gacha/reveal-ssr | -13.54 | -5.14 | 97% | -1.46 | 0.32 | PASS | Rising shimmer into a hit on frame 4 (+5 ms), glitter tail |
| gacha/reveal-ur | -11.58 | -3.98 | 74% | -1.11 | 0.51 | PASS | Tear into a boom on frame 5 (-6 ms), ember tail |
| gacha/reveal-lr | -10.06 | -1.77 | 20% | -2.43 | 0.10 | PASS | Quiet opening with heartbeats, hit on frame 7 (+18 ms), second swell on 8, long star-shower tail. Big but coherent |
| gacha/card-flip-shine | -18.04 | -6.61 | 89% | -0.39 | 0.00 | PASS | Swish into a shine accent on frame 4 (+13 ms). Bright and airy, no ring |
| gacha/card-flip-shine/sound_02 | -18.04 | -6.80 | 90% | -0.40 | 0.00 | PASS | Variant |
| status/atk-up | -17.05 | -6.17 | 61% | -0.95 | 0.09 | PASS | Rising warm swell into an accent at 0.3 s |
| status/guard-break | -16.54 | -3.62 | 49% | -1.17 | 0.00 | PASS | Sharp crack (crest 20 dB), 30% below 250 Hz plus a 300-800 Hz body. Sits between basics (-18.6) and skills (-15.1) in level |
| status/riptide-mark | -18.04 | -5.90 | 98% | -0.66 | 0.00 | PASS | Short watery mark, 0.77 s |
| status/frozen | -17.54 | -5.31 | 64% | -0.80 | 0.11 | PASS | Brittle broadband ice crack, 0.81 s |
| status/burn (loop) | -27.10 | -18.08 | 73% | -2.97 | 0.00 | PASS | Soft flame crackle; seam within the interior range |
| status/burn/tick | -20.04 | -5.82 | 83% | 0.00 | 0.00 | PASS | 0.23 s crackle |
| status/burn/tick/sound_02 | -20.04 | -4.25 | 83% | 0.00 | 0.00 | PASS | Variant |
| status/burn/tick/sound_03 | -20.04 | -6.03 | 81% | 0.00 | 0.00 | PASS | Variant |
| status/heal-sparkle | -17.04 | -6.52 | 95% | -1.14 | 0.34 | PASS | Plucked rising glissando, not coin-like |
| status/level-up | -16.04 | -7.13 | 99% | -2.09 | 0.80 | PASS | Harmonic chord tones (659/1046/1318/1567 Hz), musical, not metal |
| status/star-up | -16.54 | -9.09 | 97% | -1.04 | 0.94 | PASS | Harmonic chord (879/1318/1761 Hz) decaying over ~0.7 s, musical, not coin-like |

## Non-PASS: reasons and fixes
### gacha/reveal-sr: FIX
- **Evidence:** energy above 2 kHz is 0.1% (above 3 kHz 0.1%). Each 10 ms window of the first 0.4 s has 0% above 2 kHz, the same as the old ui/reveal-spark at 3704ad2. The fixed ui/reveal-spark has 31% above 2 kHz, a bright attack tick (53-81% above 2 kHz in the first 0.1 s) and a sparkle tail. Centroid 829 Hz vs 2350 Hz. The envelope also matches the old spark: the first note is softer (-2 dB), the second note at 0.16 s is the loudest, and it decays slowly and evenly. Ring 0.97 is sustained tonal notes, not metal, but it is the flat-tone character we rejected.
- **Cause:** the meta says "Grown from ui/reveal-spark (two soft notes)". It was built in 56acff2 from the pre-fix spark, and the 88d3b26 spark fix was never carried across.
- **Effect on the ladder:** sr is duller than ssr (ssr has 1.5% above 2 kHz) and far duller than the fixed library spark. The bottom rung of the rarity ladder now sounds like the sound we rejected.
- **Fix:** rebuild gacha/reveal-sr from the fixed ui/reveal-spark (crisp airy tick, plucked decaying E5 to A5, sparkle tail). Keep the second note on the peak frame 3 (+7 ms today, so re-check sync), keep M400 at -15.04 so it stays 1.5 LU under ssr, and keep the ~0.87 s sprite length.

## Focus checks
### Ambience loops (stage/, ambience bus -6 dB)
- **Level:** file M400 is about -31 for all five, which is 12.5 LU under the basics (-18.6). With the -6 dB bus that is about 18.5 LU under, so they stay in the background.
- **Masking:** in the 2-5 kHz presence band, the loudest ambience (rain) is about -44.5 dB at file level, about -50.5 after the bus. Combat basics sit at -22.6 to -27.8 dB there. That is more than 20 dB of separation, so the ambiences do not fight combat.
- **Seams:** I compared the seam against adjacent interior windows. ash-fall, snowfall, festival, rain and boss-aura all sit within the interior range. void-wisps is slightly above the interior median (100 ms spectral distance 9.3 vs 6.1 dB), but its envelope runs smoothly through the wrap; that is its shimmer modulation.
- **Mono:** worst -2.97 dB (festival), all within 3 dB.
- **Phone:** snowfall, festival and rain keep 80-88%. ash-fall keeps 31% and void-wisps 20%, because both are low-heavy. Above the 15% floor, but on a phone these two beds will mostly disappear.
- **Character:** the beds are spectrally distinct (pairwise mel-shape distance 7-23 dB), and each biome is identifiable by band: ash low and dry, snowfall mid with glints, festival low-mid murmur with clappers, void-wisps sub drone with shimmer, rain bright hiss. **Note, no fix required:** Echo admits the beds are procedural noise, and I agree that festival "crowd" and rain are the most generic. If Raf wants more place, festival needs sparse, irregular crowd or chatter-like movement and rain needs occasional distinct drops or gust swells. This is a suggestion, not a blocker.

### gacha/summon-circle loop
The 50 ms head/tail RMS difference of 5.1 dB comes from the heartbeat pulse sitting at frame 0, which is where the hint wants it. Across three loops the pulse repeats every 2 s with the same shape, and the waveform is continuous at the wrap. It is not a seam click.

### Gacha rarity ladder
| | sr | ssr | ur | lr |
|---|---|---|---|---|
| M400 | -15.04 | -13.54 | -11.58 | -10.06 |
| Duration (s) | 0.87 | 1.27 | 1.65 | 2.52 |
| Energy above 2 kHz | **0.1%** | 1.5% | 10.7% | 11.0% |
| Sub+low | 0% | 2.2% | 23.8% | 77.1% |
| Onsets | 2 | 2 | 6 | 18 |

- Loudness, duration, density and weight all rise sr < ssr < ur < lr. Brightness fails at sr only.
- **Two ladders?** gacha/reveal-* uses the same loudness steps as ui/reveal spark/blaze/nova/eclipse (-15.04/-13.54/-11.54/-10.23), with shorter, sprite-timed lengths (ui: 1.02/1.52/2.21/3.50 s). sfx_events.json switch sw.ui.gacha-reveal maps sr=spark, ssr=blaze, ur=nova, lr=eclipse, and says to play the gacha/reveal sounds in the rarity phase and keep the ui stings as longer library versions. As long as the game wires it that way, these are parallel versions of one ladder, not two competing ladders. Similarity confirms the family: ur vs nova 3.16, ssr vs blaze 4.67, lr vs eclipse 5.04. sr vs the fixed spark is 23.3, which is further evidence that sr is the old spark.
- **Naming clash (not audio):** the sprite hints say SR "matches sfx.nova triad" and SSR "matches sfx.eclipse", and Forge FX says the live game calls SR "Nova" and SSR "Eclipse". The sounds follow Echo's sr=spark mapping. Raf should confirm which naming the game uses before wiring.
- **lr:** big but coherent. It opens quietly with heartbeat pulses from ~75 ms, hits on frame 7, swells on 8 and ends in a long tail. 51% sub is a lot, but above 300 Hz the body holds around -10 to -12 dB relative, so the hit keeps a mid body on phones. The hinted "bell" was left out under the metal rule; choir plus sub carry the hit, and that is acceptable.

### Ring and chimes
- reveal-sr (0.97): harmonic E5/A5 partials. Tonal, not metal, but see the FIX above.
- shard-pickup (0.94-0.96): partials at 2.6-5.3 kHz in musical ratios (1, 1.19, 1.33, 1.5, 1.78, 2), decaying 20 dB in ~160 ms. Reads as crystal glints, not a coin.
- star-up (0.94) and level-up (0.80): harmonic chord tones. Musical, not metal.
- Snowfall glints: single partials at 2.8-4 kHz, decaying in 200-230 ms. Short crystal glints, acceptable.
- Festival stand-ins: ~30 ms ticks at 1.5-1.6 kHz. Wooden clappers, not chimes.
- No batch-3 sound rings like metal where there is no metal.

### Status sounds
- Cues are 0.77-1.5 s, readable and short.
- They are distinct from each other and from the hits by MFCC. The closest cue to a library sound is frozen vs magic/ice-shard-burst at 6.48, which is a related ice family but not a duplicate. Dissolve vs sword-slash is 6.08.
- Burn ticks: 3 variants, 0.23 s, M400 -20.04 (quiet under combat), decaying to -40 dB by 200 ms. The variants share a spectrum (0.68) but differ in waveform (corr 0.11), which is enough with runtime pitch randomisation to avoid a machine-gun effect. Recommend round-robin with the documented randomisation.
- guard-break weight: sharp crack with low-mid body. It is a status cue, so sitting between basics and skills is right. It would be too light for an impact, but not for this role. The shield is metal, so a short clank would be allowed, but none is needed.

### Sync, peaks, consistency
- Hits and peaks are within 25 ms: card-flip +13/+16, sr +7, ssr +5, ur -6, lr +18/-12, shard -16/-13/-21, dissolve +24/+22, stage-entry +8.5, heal +4.7, level-up +14, star-up +3. lr's anticipation is +35 ms, but lr opens quietly by design.
- Status apply cues sit on looping sprites, so the pulse-frame comparison is not meaningful.
- True peak: the highest new-file decoded OGG is reveal-lr at -1.76 dBTP; all are under -1.3.
- sfx_events.json: 96 events, no duplicate ids, 150 referenced files = 150 OGGs on disk, none missing or unreferenced. Timelines and switches resolve. The ambience bus is -6 dB with max_voices 1. The manifest lists 63 sprites: 59 with sound, 4 "no sound by design", 0 missing.

## Disagreements with Echo (study/07)
- Echo says 12/12 targets pass and the batch is ready. I agree on the targets, but **gacha/reveal-sr is not a pass**: it carries the old, rejected spark design.
- Echo says the 0.94-0.97 ring scores come from tonal notes or crystal glints, not metal. I agree.
- Echo calls the ambiences procedural noise beds with generic rain, wind and crowd. I agree they are generic, but they are distinct enough to tell the biomes apart, so I pass them with a note.


## Batch-03 recheck (2026-12-17): gacha/reveal-sr fix at b70ed18. Batch 3 is still NOT APPROVED: gacha/reveal-ssr is FIX on brightness

**Reviewed state:** commit **b70ed18117bc17024bb2115f4a0e6b408a379ced** (b70ed18), on top of dcab1fa. The main clone was clean and already at b70ed18. Analysed in a worktree at b70ed18 with the fixed review/tools/sc_analyze.py; output is in review/sc-b03r/.

### Scope of b70ed18
- Changed files: NOTES.md, gacha/reveal-sr/meta.json, gacha/reveal-sr/sound.wav, gacha/reveal-sr/sound.ogg, tools/build_batch3.py, and Echo's review/analysis.json and review/batch3_2.png.
- **Audio:** comparing blob hashes of every .wav/.ogg between dcab1fa and b70ed18, only gacha/reveal-sr/sound.wav and .ogg changed. No other sound changed.
- The build_batch3.py diff only rewrites reveal_sr(): an airy noise tick and a plucked E5 at 0, a tick and a plucked A5 plus an E6 partial at the peak, then an air shimmer and 7 short sparkle bursts in the tail. sfx_events.json, the manifest and study/ are untouched.

### Echo's claims for the rebuilt gacha/reveal-sr
| Claim | Measured | Result |
|---|---|---|
| M400 -15.04, 1.5 LU under SSR -13.54 | -15.04 vs -13.54, a 1.50 LU gap | True |
| Second note +4 ms from frame 3 | Peak/hit frame 3 = 0.150 s; nearest onset 0.154 s, +4.0 ms | True |
| Decoded OGG true peak -3.32 dBTP | OGG -3.32 (tool); WAV -2.07 | True |
| 91% kept on phone | 91.3% kept, -0.47 LU | True |
| Ring 0.59 | 0.588. Partials are harmonic plucked tones plus noise sparkle, not metal | True |
| Closest match ui/reveal-spark, MFCC 4.8 | 4.799; next closest is status/frozen at 15.0. Not a duplicate: chroma distance 0.017 means the same notes, as intended for the family | True |
| 39.8% of energy above 2 kHz | Depends on method: 39.8-40.5% on an STFT power sum, 32.1% on sc_analyze's band shares (presence 22.5 + air 9.6), 32.3% on a Welch PSD of the mono sum, and 52.2% / 22.2% per channel. All of these were about 0.1% before | Approximately true; the method should be stated. Brightness is clearly fixed either way |

Other checks on the new SR: length 0.874 s, centroid 2240 Hz, mono fold -0.95 dB, and a bright attack tick with a sparkle tail (above 3 kHz: 60% in the first 50 ms, 34-87% from 0.45 s). All 12 library targets still pass at b70ed18, and the highest decoded OGG is still -1.33 dBTP.

**gacha/reveal-sr: FIX -> PASS.** It now has the transient, decay and sparkle the batch-03 review asked for.

### Brightness ladder: ruling
**Ruling: a bright SR is fine, but a higher rarity that is audibly less sparkly than SR breaks the escalation a player hears. gacha/reveal-ssr (and ui/reveal-blaze) must gain sparkle. SR must not be dulled. This is a blocker, so batch 3 is still NOT APPROVED.**

Measures per rung. Energy shares are sc_analyze presence + air. Absolute HF is the loudest 400 ms of the signal high-passed at 2 kHz, which measures how much sparkle is actually there, not its share.

| Rung | M400 | Duration | <250 Hz | >2 kHz share | Air 5-20 kHz | Absolute HF (>2 kHz) M400 | Phone M400 | Width (side/mid) |
|---|---|---|---|---|---|---|---|---|
| gacha SR | -15.04 | 0.87 s | 0% | 32.1% | 9.6% | **-18.5** | -16.3 | -6.1 dB |
| gacha SSR | -13.54 | 1.27 s | 1.9% | 1.5% | 0.5% | **-30.1** | -15.1 | -4.0 dB |
| gacha UR | -11.58 | 1.65 s | 24.5% | 10.7% | 2.1% | -19.4 | -13.7 | -5.4 dB |
| gacha LR | -10.06 | 2.52 s | 77.5% | 11.0% | 4.9% | -17.3 | -16.9 | -1.3 dB |
| ui spark | -15.04 | 1.02 s | 0% | 35.3% | 12.2% | -18.5 | -15.8 | -9.6 dB |
| ui blaze | -13.54 | 1.52 s | 3.2% | 2.1% | 0.5% | -27.8 | -14.4 | -6.1 dB |
| ui nova | -11.54 | 2.21 s | 18.2% | 10.1% | 2.6% | -20.5 | -13.9 | -2.0 dB |
| ui eclipse | -10.23 | 3.50 s | 64.8% | 12.5% | 4.8% | -16.8 | -15.3 | -3.0 dB |

Reasoning:
1. **Share is the wrong measure for size.** A share falls automatically when a rung adds sub and body, which higher rarities should do. LR is 77.5% below 250 Hz, so its 11% share above 2 kHz still means more total sparkle than SR. On absolute HF, LR (-17.3) is 1.2 dB above SR, and its tail from about 1.8 s is 40-68% above 3 kHz. UR (-19.4) is within 1 dB of SR. So UR and LR are not really less sparkly than SR; they carry the sparkle on top of more weight.
2. **SSR is less sparkly in absolute terms, not just as a share.** Its absolute HF is -30.1, which is **11.6 dB below SR** and 10.7 dB below UR. Above 3 kHz it stays at 0-3% for its whole length, and the spectrogram shows almost nothing above about 3 kHz. The SSR sprite hint asks for a "rising shimmer ... glitter tail", so the sprite brief itself expects sparkle here. Going from SR to SSR, a player hears a step up in loudness (+1.5 LU) and length (+0.4 s), but loses the sparkle and glitter that signal a better pull. On a phone speaker, where treble carries most of the "shiny" impression, that loss is more obvious.
3. **Common practice** is that rarer pulls get more shimmer, glitter and air, not less. A duller second rung goes against that.
4. **Raf's escalation rule** covers perceived size. Loudness, weight, density and length do rise at every step, but a clearly audible drop in sparkle at rung 2 undoes part of that rise.
5. **Why the same ladder was approved before:** in batch 02 the bottom rung was dull too (ui/reveal-spark had 0% above 2 kHz), so the brightness never dropped between rungs. The batch-02 fix made spark bright, as asked, and that exposed the dull second rung. The approval of blaze did not consider this comparison.

Options weighed:
- **Tame SR's top end:** rejected. It would undo the approved batch-02 spark fix and bring back the plain, dull sting that was rejected as a REDO.
- **Add sparkle or shimmer to the higher rungs:** chosen. It keeps SR as approved and makes the top end climb with rarity, which matches common practice and the SSR sprite hint.

### Fix (concrete)
- **gacha/reveal-ssr: FIX.** Add a non-metallic airy shimmer and glitter layer: filtered noise shimmer at 4-11 kHz, short airy sparkle grains, no ringing partials. Put a rising shimmer in the 0-3 anticipation and a glitter tail after the frame-4 hit, as the sprite hint asks.
  - Target: absolute HF (>2 kHz) M400 at least -19.5, i.e. no more than 1 dB below SR's -18.5. SSR is at -30.1 now.
  - Energy above 2 kHz should be at least about 15%, and the air band (5-20 kHz) at least SR's 9.6%.
  - Keep M400 -13.54, length about 1.27 s, the hit on frame 4, the decoded OGG at or below -1.3 dBTP, and mono fold within 3 dB.
- **gacha/reveal-ur and gacha/reveal-lr: PASS, optional polish.** Their absolute HF is within 1 dB of SR or above it. Once SSR is lifted, UR should reach at least SSR's absolute HF, and its air band (2.1%) could rise toward SR's. LR already has a sparkly tail and is fine.
- **Ladder rule going forward:** each rung's absolute HF (>2 kHz) level should be at least that of the rung below, within 1 dB. Its air-band share should not fall below the rung below by more than a small margin. Share above 2 kHz may fall when low end is added, as long as the absolute HF level holds. I will add this to review/criteria.md section 10 in a later review commit if agreed.
- **Approved ui ladder: yes, this applies.** ui/reveal-blaze has absolute HF -27.8, which is 9.3 dB below ui/reveal-spark's -18.5, with 0.5% air. It has the same problem. ui/reveal-nova (-20.5) is 2 dB under spark, so it needs a small lift or should at least match the new blaze. ui/reveal-eclipse (-16.8) is fine. I am not reopening the batch-02 approval on my own; this is a follow-up FIX for ui/reveal-blaze (and a check on nova) that Raf or the parent can schedule with the SSR fix.

### Batch 3 status after recheck
**Still NOT APPROVED: 29 PASS / 1 FIX / 0 REDO.** gacha/reveal-sr moves to PASS. gacha/reveal-ssr moves from PASS to FIX (brightness drop against SR). All other batch-3 verdicts are unchanged.

Note: LR's phone M400 (-16.9) is below UR's (-13.7) because 77.5% of LR is below 250 Hz. On a phone, LR may not sound louder than UR. Full-band loudness and weight still escalate, and 20.2% phone retention is above the 15% floor, so this is a note, not a FIX. Worth a listen on a phone.


## Batch-03 recheck 2 (2026-12-17): brightening pass at 9abf2cb. Batch 3 is APPROVED (29 PASS files + gacha/reveal-ssr now PASS; 30 PASS / 0 FIX / 0 REDO). Follow-up outside batch 3: ui/reveal-nova FIX on the HF ladder rule

**Reviewed state:** commit **9abf2cba4fa9b59053f1e916490e210a3d4f86e0** (9abf2cb), on top of 4803b37. Analysed in a worktree at 9abf2cb with the fixed review/tools/sc_analyze.py; output is in review/sc-b03b/. HF-abs uses my method: the loudest 400 ms (K-weighted, 50 ms hop) of the mono sum, zero-phase high-passed at 2 kHz (4th-order Butterworth). This is the same method as the previous recheck.

### Scope
- Changed files: NOTES.md; gacha/reveal-ssr, gacha/reveal-ur and gacha/reveal-lr (meta.json, .wav, .ogg); ui/reveal-blaze and ui/reveal-nova (meta.json, .wav, .ogg); tools/build_batch3.py, tools/build_core.py, tools/check_batch3.py; Echo's review/analysis.json and review/batch3_2.png.
- **Audio:** comparing blob hashes of all 150 WAVs and their OGGs against b70ed18, only those five sounds changed (wav and ogg). No other audio changed.

### Both ladders (my method)
| Rung | M400 | Duration | HF-abs | Step vs rung below | >2 kHz share | Air 5-20 kHz | <250 Hz | Phone M400 | Phone kept | OGG TP (8x) | Mono | Ring |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gacha SR | -15.04 | 0.874 s | -18.55 | - | 32.1% | 9.6% | 0.0% | -16.30 | 91.3% | -3.32 | -0.95 | 0.59 |
| gacha SSR | -13.55 | 1.274 s | -18.61 | -0.06 | 22.1% | 19.4% | 1.5% | -15.85 | 85.5% | -4.80 | -1.27 | 0.03 |
| gacha UR | -11.58 | 1.650 s | -18.76 | -0.15 | 12.8% | 4.3% | 24.0% | -13.82 | 73.0% | -3.13 | -1.10 | 0.48 |
| gacha LR | -10.06 | 2.524 s | -17.16 | +1.60 | 10.6% | 4.6% | 73.6% | -16.58 | 24.2% | -1.46 | -2.41 | 0.09 |
| ui spark | -15.04 | 1.024 s | -18.55 | - | 35.3% | 12.2% | 0.0% | -15.80 | 94.1% | -4.02 | -0.45 | 0.65 |
| ui blaze | -13.56 | 1.524 s | -17.35 | +1.20 | 25.9% | 22.2% | 2.4% | -15.63 | 83.3% | -3.72 | -0.87 | 0.05 |
| ui nova | -11.54 | 2.213 s | -19.19 | **-1.84** | 13.8% | 6.3% | 17.4% | -13.98 | 79.1% | -3.68 | -2.08 | 0.13 |
| ui eclipse | -10.23 | 3.496 s | -16.85 | +2.34 | 12.5% | 5.0% | 64.8% | -15.28 | 33.6% | -1.45 | -1.75 | 0.19 |

Before this pass (b70ed18), HF-abs was: SSR -30.13, UR -19.44, LR -17.27, blaze -27.85, nova -20.48.

**Ladder rule (each rung's HF-abs at least the rung below, within 1 dB):**
- **Gacha ladder: passes.** Steps are -0.06, -0.15 and +1.60 dB.
- **UI ladder: fails.** Nova is **1.84 dB under blaze**. Echo reports nova 0.94 dB under blaze, and Echo's check_batch3 passes it. Echo's HF-abs does not just read 0.6-1 dB higher than mine: the offset varies by file, from +0.45 dB (spark) to +1.65 dB (eclipse), and it is +1.49 dB on nova but only +0.55 dB on blaze. That uneven offset shrinks the blaze-to-nova gap below 1 dB. Measured the same way on every file, the gap is 1.84 dB, so the rule fails.

### Target checks
- **gacha/reveal-ssr: PASS.**
  - HF-abs -18.61 (target >= -19.5); share above 2 kHz 22.1% (target about 15%); air 19.4% (target >= 9.6%).
  - M400 -13.55 (was -13.54); length 1.274 s.
  - Frame-4 hit at +13 ms, within 25 ms.
  - Decoded OGG -4.80 dBTP; mono -1.27 dB.
  - Ring 0.03. The new layer is unpitched noise: 4-12 kHz flatness 0.74, and the spectrogram shows a rising air band plus scattered grains, with no sustained partials. Nothing rings like metal.
- **ui/reveal-blaze: PASS** on the same checks. HF-abs -17.35; above 2 kHz 25.9%; air 22.2%; M400 -13.56; length 1.524 s; OGG -3.72 dBTP; mono -0.87 dB; ring 0.05; 4-12 kHz flatness 0.77, so noise, not metal.
- **ui/reveal-nova: FIX (follow-up, outside batch 3).** HF-abs -19.19 is 1.84 dB under blaze, which breaks the ladder rule. Everything else is fine: air 6.3%, M400 -11.54, length 2.213 s, OGG -3.68 dBTP, mono -2.08 dB, ring 0.13.
  - Fix: raise nova's air shimmer and glitter by about 2 dB, so HF-abs reaches at least -18.35 (within 1 dB of blaze) and ideally matches or beats blaze's -17.35. Keep M400 -11.54, the length, and the low end that gives nova its weight. Do not dull blaze.
- **gacha/reveal-ur (polish): PASS, no regression.** Air 2.1% -> 4.3% as Echo says; HF-abs -19.44 -> -18.76; M400 unchanged at -11.58; sync unchanged (-5.8 ms); OGG -3.13 dBTP.
- **gacha/reveal-lr (polish): PASS, no regression.** The 500 Hz-3 kHz lift raised phone retention from 20.2% to 24.2% and phone M400 from -16.87 to -16.58 (+0.29 LU). M400 is unchanged at -10.06; below 250 Hz is 73.6% (was 77.5%); decoded OGG -1.46 dBTP as Echo says; sync unchanged (+18.5 / -12 ms). The gain on phones is modest, as Echo admits.

### Escalation
- **Loudness (M400):** gacha -15.04 < -13.55 < -11.58 < -10.06; ui -15.04 < -13.56 < -11.54 < -10.23. Both escalate.
- **Weight (<250 Hz):** gacha 0 / 1.5 / 24.0 / 73.6%; ui 0 / 2.4 / 17.4 / 64.8%. Both escalate. Duration and onset density also rise.
- **Phone loudness:** gacha -16.30 / -15.85 / -13.82 / **-16.58**; ui -15.80 / -15.63 / -13.98 / **-15.28**. The top rung drops on a phone in both ladders, because LR and eclipse are mostly below 250 Hz. This was already true before this pass and before approval, and it is not a regression. It is still worth a listen on a phone. If LR should also win on a phone, it needs more 500 Hz-3 kHz body than this lift added.
- **Blaze brighter than nova:** nova still reads bigger. It is 2.0 LU louder (M400), 0.69 s longer, and has 17.4% below 250 Hz against blaze's 2.4%. On a phone it is 1.65 LU louder (-13.98 vs -15.63). Its MFCC distance from blaze is 16.4, so the gestures differ. The only reversal is HF-abs, at 1.84 dB, which is what the rule flags. Lifting nova fixes that without changing its weight.

### Do the shimmer layers make the rungs too alike?
No. MFCC distances between neighbouring rungs, b70ed18 -> 9abf2cb:
- SR-SSR 27.1 -> 16.5; SSR-UR 13.4 -> 18.3; UR-LR 7.9 -> 9.4.
- spark-blaze 25.7 -> 14.5; blaze-nova 12.8 -> 16.4; nova-eclipse 6.7 -> 11.3.

SR and SSR (and spark and blaze) moved closer because both now sparkle, but 14-16 is still far apart. The gestures differ: SR is two plucked notes with a tick, SSR is a four-note rise into a warm hit. Every neighbouring pair is now at 9.4 or more. Against the rest of the library, each rung's closest match is still its mapped partner in the other ladder: SSR-blaze 4.52, UR-nova 3.95, LR-eclipse 6.14, SR-spark 4.80. That is intended. The next closest library sounds are 6.4 or further away (UR vs ice-shard-burst 6.43).

### Library targets
All 12 pass at 9abf2cb. The ui gacha ladder inside target 5 still passes (M400 -15.04 / -13.56 / -11.54 / -10.23). Highest decoded OGG is -1.33 dBTP; worst mono is -2.97 dB.

### Verdict
- **Batch 3: APPROVED.** 30 PASS / 0 FIX / 0 REDO across the 30 batch-3 files. gacha/reveal-ssr moves from FIX to PASS, and the gacha ladder passes the HF-abs rule.
- **Outside batch 3:** ui/reveal-nova is FIX, because it sits 1.84 dB under blaze on HF-abs. The ui ladder changed after the batch-02 approval. It is re-verified here, and it does not fully pass yet.
- Still open from before: the SR/SSR naming clash (Nova/Eclipse in the live game vs sr=spark, ssr=blaze) needs Raf's decision. LR and eclipse are quieter than the rung below on a phone.
