# Batch 02 review (Sound Check)

## Verdict: NOT APPROVED. 113 PASS / 6 FIX / 1 REDO (120 audio files)

**Reviewed state:** commit **3704ad27837572b55651aa5d35d0ab897a5333e8** (3704ad2, "Review: refresh library analysis.json..."), checked out in a separate `git worktree`. That commit holds Echo's fix pass (180bf07, 9b17726) and the 18 signature sounds (bfd6c52), plus the handoff and sheets (12c0360, 33470bd, 3704ad2). When I reviewed, local HEAD and origin/main were both 3704ad2, so no batch-3 commit had been pushed. Echo's uncommitted batch-3 work (gacha/, particles/, stage/, status/, tools edits, review/batch3_*.png) was not reviewed and is not touched.
**Scope:** 120 WAV/OGG files: 51 batch-01 sounds (minus the deleted radiant-beam/sustain-loop copy), their variants, 10 loop intro/outro files, 3 tide sounds, and 18 signature sounds.
**Method:** the fixed review/tools/sc_analyze.py (metrics in review/sc-batch-02/, spectrograms in review/spectrograms-b02/), plus 8x-oversampled true peak on decoded OGGs, envelope and spectrum profiles around every sprite hit/peak frame, partial tracking, and checks of sfx_events.json and sfx_manifest.json. Nobody has listened; this is analysis only.

The fix pass is a big improvement. The ladder, phone translation, variation, identity, mono, sync and loop edges are all fixed, and all 12 batch-01 targets pass with the corrected tool. What holds approval back: reveal-spark is still a plain two-note test tone, the nature library still reads as a low thud rather than wood or leaves, and one OGG sits a hair over the true-peak ceiling.

## Echo's 12 targets, checked independently (fixed tool, 3704ad2)
| # | Target | Result |
|---|---|---|
| 1 | Ladder | PASS. Basics max -18.55; heavy/crit -10.55..-10.04 (gap 8.0 LU); release -7.97 (2.1 over heavy); loudest element skill -11.06; loops 7.9-8.4 LU under the combat median |
| 2 | Phone | PASS. No combat/ability/signature sound is below -6 LU or under 15% retained. Worst: fire-hit -5.5/19%, void-hit -4.8/24% |
| 3 | Chant-bed | PASS. Centroid 285 Hz, sub 18.7% |
| 4 | Double-X dip | PASS. Peaks at 0.048/0.100 s, dip 14.6 dB |
| 5 | Gacha ladder | PASS on numbers. Duration 1.02/1.52/2.21/3.50 s; M400 -15.07/-13.54/-11.54/-10.23 (steps +1.5/+2.0/+1.3); low share 0/3/19/64% |
| 6 | Variation | PASS. sword-slash-arc 4, hit-spark 4, arrow-hit 4, arrow-release 3; element hits/casts 2-3 |
| 7 | Identity | PASS. Lowest pair is void-rift vs void-hit at 4.50; crit vs heavy 6.03; no byte-identical pairs |
| 8 | Mono | PASS. Worst is holy-pillar at -2.83 dB; aura-holy now -0.06 dB |
| 9 | Sync | PASS. No hit is more than 25 ms off; curse envelope peak 0.338 s; void-hit transient at 0.0 s |
| 10 | Metal | See the metal section below. Highest ring proxy: reveal-spark 0.96 |
| 11 | Headroom | **FAIL by 0.01 dB.** unwritten-end OGG is -0.99 dBTP at 8x oversampling (the tool rounds it to -1.00). WAV max -1.51 |
| 12 | Coverage | PASS. Tide palette present, 18/18 signature sounds, provenance on every file |

## Specific checks
- **reveal-spark tonality:** Echo is right that it is tonal but not metal. It is two pure harmonic notes, E5 (656 Hz) and then A5 (879 Hz), each with only its octave. Partials decay together like an organ or pad, with no inharmonic bell partials and nothing above 3 kHz except octaves. But the batch-01 complaint was that it is **plain**, and that still holds. The spectrogram is bare horizontal lines: no attack transient, no sparkle, no noise, no gesture beyond the step to the second note. Rung 1 should be small, but it should still sound like a reveal. **REDO** the sound design (keep the level and length).
- **True peak on decoded OGGs** (8x oversampled): highest is signature/seraphine-shion/unwritten-end at **-0.99 dBTP**, over the <= -1.0 ceiling. Next are firefly-rain -1.05, ash-line -1.13 and crit -1.16. Among basics, arrow-hit/sound_04 is -1.81, inside the -1 limit but above the "ideally <= -2" guide.
- **Chime/bell substitutes vs sprite hints:**
  - The substitutes are formant/choir tones at 160-700 Hz, with no bell or glass partials. So no non-metal sound rings like metal, and the metal rule is kept.
  - But Echo's stated reason, "metal/glass only for metal", is stricter than Raf's rule, which is about *metallic* ring. Glass, crystal and gem are not metal, and a glassy chime is a normal anime magic cue.
  - Moonhunt eclipse charge: the hint asks for a "bright glassy chime on the corona flash (f4)". The substitute has some 0.7-1.3 kHz partials and reads as a choir stab. Acceptable.
  - Ruby Lotus Severance ("gem chime" on the bloom) and Unwritten End ("bell chime on the cross-out"): the bloom and cross-out are low choir chords. Acceptable, but the hint's bright accent is lost.
  - Moonfall: the "ringing eclipse tone" is a low choir hum, and the crystal shards are dull grains. Fine.
  - Metal that is actually metal is kept correctly: Vorr's chain rattle and clang, Shiden's bolt click, and Crimson Requiem's short blade ring.
  - No verdict depends on this. It is a note for Raf: if he wants the hinted chimes, glassy or crystalline non-metallic tones are allowed.
- **Signature timing against each sync block:** every hit, peak and anticipation match is within +/-25 ms.
  - Mio's audible start is 64 ms after frame 0, but the file has a water-drop plink at t=0 at -11 dB, so the onset detector is late, not the sound.
  - Level at the hit frames: every signature delivers its hit within about 6 dB of its peak inside the +40 ms window, except the multi-hit flurries below.
  - Kuroha: the cut at f3 jumps from -60 dB to -6 dB, which is a strong contrast. The low void suck after it (0.55 s) is the loudest point, which fits "low void suck".
  - Dragonwake: f2 (head erupts) sits at -13 dB and the energy builds to the f4 explosion. That fits the hint's f2-f3 eruption.
  - Third Tide and Enka Ranbu: the three early hit accents are 5-14 dB under the main peak and arrive 11-25 ms early. They are still visible as separate accents in the spectrogram. Watch item, not a fix.
- **Escalation:** basics -18.6; skills -15.1; sprite spells -11.1; heavy/crit -10.3; SSR signatures -10.6..-10.1; UR signatures -9.7..-9.6; SSR ultimate Third Tide -8.7; LR ultimate Moonfall -8.2; generic release -8.0. This is coherent and not over the top. Garan's heal (-12.1) and the Moonhunt charge (-12.1) sit correctly below the attack signatures.
- **Near-duplicates:** the closest signature pair is dragonwake vs crimson-requiem (MFCC 4.02), and the closest signature-to-library pair is verdant-tide vs tide-hit (2.42). The latter share a water family but differ in waveform (xcorr 0.09) and level (5 LU). Variants within a family are spectrally close (MFCC 1-2) but not copies (xcorr <= 0.5; slash-arc 0.14), and pitch/gain randomisation is declared. Acceptable.
- **Phone and mono on signatures:** all pass. The lowest retention is star-chain 20.8%, crimson-requiem 21.0% and moonfall 21.1%. The worst mono fold is third-tide at -2.16 dB.
- **Regressions:** none found. aura-holy mono is fixed; chant-bed and aftermath translate; double-x is separated; no new ringing on non-metal sounds. Every file is 48 kHz with no clipped samples, and every meta declares original procedural work.
- **sfx_events.json:** consistent. 72 events reference all 120 OGGs, with no missing files, no unreferenced OGGs, no duplicate ids, and event_id/bus/role/priority/max_voices/variants matching each meta.json. Timeline and switch references resolve, and loop points match the file lengths. Loop joins: beam-charge ends about 12.7 dB below the beam-sustain start, and beam-end starts about 12.8 dB above the loop end. Sample jumps at the joins are small, but the level step is audible. Not a verdict item; crossfade or level-match at wiring, or trim the edges.

## Per-sound verdicts
Variants share their parent's verdict unless listed.

| Sound | Verdict | Key data (M400 LUFS / OGG TP / phone drop, kept) | Note |
|---|---|---|---|
| abilities/buff-power-up | PASS | -13.09 / -2.94 / -2.0, 45% | peak on frame +6 ms |
| abilities/charge-up | PASS | -13.07 / -2.54 / -3.1, 28% | hit +9 ms |
| abilities/debuff-curse | PASS | -12.17 / -1.67 / -4.5, 23% | slam on peak frame; the early tonal cluster is a dissonant drone, not a bell |
| auras/aura-flame + intro/outro | PASS | loop -23.56 | seam flux 2.37x, borderline but improved |
| auras/aura-holy + intro/outro | PASS | mono -0.06 dB | mono cancellation fixed |
| auras/aura-tide + intro/outro (new) | PASS | -23.57 / kept 54% | tide palette |
| auras/aura-void + intro/outro | PASS | loop kept 27% | outro keeps 13%, a quiet fade-out, OK |
| auras/battle-aura-gold + intro/outro | PASS | MFCC 18.3 vs flame | identity fixed |
| beams/beam-charge, beam-sustain, beam-end | PASS | -15.06 / -23.56 / -14.04 | see loop-join note |
| beams/radiant-beam | PASS | -11.07 / kept 27% | hits +1/-6/+2 ms |
| impacts/critical-hit-flash (+_02) | PASS | -10.04 / -1.16 / -5.2, 21% | |
| impacts/heavy-impact-burst (+_02) | PASS | -10.54 / -1.42 / -4.9, 21% | |
| impacts/hit-spark (+_02.._04) | PASS | -18.68 / -2.39 / -0.7, 76% | now a crisp tick |
| magic/fire-burst | PASS | -11.12 / kept 22% | distinct from fire-hit (20.1) |
| magic/fire-cast (+_02), fire-hit (+_02,_03) | PASS | fire-hit kept 19-23% | |
| magic/holy-pillar | PASS | -11.16 / mono -2.83 | |
| magic/ice-* (cast, hit, shard-burst + variants) | PASS | | |
| magic/light-cast, light-hit (+ variants) | PASS | light-hit kept 85-87% | low thump fixed |
| magic/lightning-* (+ variants) | PASS | | |
| magic/nature-cast (+_02) | **FIX** | -19.06 / kept 32-37% | low swell, 55% below 250 Hz, no rustle or creak; does not read as wood/leaves |
| magic/nature-hit (+_02,_03) | **FIX** | -15.16 / kept 25-31% | 51-72% below 250 Hz, about 10% above 1 kHz; still a low thud |
| magic/nature-thorn-bloom | PASS | kept 36% | has rustle/crackle above 3 kHz |
| magic/tide-cast, tide-hit (+ variants, new) | PASS | kept 66-92% | |
| magic/void-cast, void-hit (+ variants), void-rift | PASS | void-hit kept 20-25% | REDOs fixed |
| projectiles/arrow-hit (+_02.._04) | PASS | kept about 30% | pluck ring gone; _04 OGG -1.81 |
| projectiles/arrow-release (+_02,_03), arrow-whoosh (+_02), spirit-arrow | PASS | | |
| slashes/double-x-slash (+_02,_03) | PASS | dip 14.6 dB | |
| slashes/heavy-crescent-slash (+_02,_03) | PASS | | blade shing, metal OK |
| slashes/sword-slash-arc (+_02.._04) | PASS | -18.6 | |
| ui/reveal-spark | **REDO** | -15.07 / -8.26 / ring 0.96 | plain two-note sine pad (see above) |
| ui/reveal-blaze | PASS | -13.54 | stepped notes + shimmer |
| ui/reveal-nova | PASS | -11.54 | rising partials |
| ui/reveal-eclipse | PASS | -10.23 / kept 34% | build + drop, low end |
| ui/summon-portal | PASS | -14.04 | |
| ults/crescent-ultimate/charge, chant-bed, cutin-sting, release, aftermath, full-mix | PASS | chant-bed -17.04 / kept 28% | chant-bed REDO fixed |
| signature/beniko-ran/crimson-phoenix-ascension | PASS | -10.12 | hits +3/-8 ms |
| signature/emiri-hisui/jade-tempest-cleave | PASS | kept 82% | reads as wind/leaves |
| signature/garan/planet-bead | PASS | -12.11 | heal, correctly quieter |
| signature/homura-infernum/dragonwake | PASS | -9.63 | f2 eruption builds into f4 |
| signature/hotaru-ame/firefly-rain | PASS | OGG -1.05 | |
| signature/jin-kurogane/rain-cut | PASS | | |
| signature/kohaku/ribbon-theft | PASS | | |
| signature/kuroha/mute-hook | PASS | | drain gap before the cut works |
| signature/mao-enka/enka-ranbu | PASS | | three cuts separated |
| signature/mio-aoba/verdant-tide | PASS | | bubble plink, not a bell |
| signature/mizuki/third-tide | PASS | -8.67 | ultimate level |
| signature/nyxara-mikazuki/moonfall | PASS | -8.19 / kept 21% | LR showpiece, main hit on f4 |
| signature/nyxara-mikazuki/moonhunt-eclipse-charge | PASS | -12.14 | choir substitute, see above |
| signature/renka-kuro/ruby-lotus-severance | PASS | -9.73 | |
| signature/seraphine-shion/unwritten-end | **FIX** | -9.65 / **OGG -0.99** | over the true-peak ceiling |
| signature/shiden/ash-line | PASS | | bolt click is metal, OK |
| signature/shirase-kuren/crimson-requiem | PASS | -9.62 | |
| signature/vorr/star-chain | PASS | kept 21% | chain metal, OK |

## Non-PASS items: reasons and fixes
1. **ui/reveal-spark: REDO.** Two sustained sine notes (E5 then A5) with only octave partials, no transient, no sparkle, nothing above 3 kHz but octaves. Tonal, not metal, but still the plain test-tone sting from batch-01. The ladder numbers pass only because it is quieter. Fix: keep M400 about -15 and length about 1.0 s. Add a short bright attack (noise tick or airy shimmer, non-metallic), give the two notes a soft mallet or plucked-string-like decay instead of a flat sustain, and add a light rising tail so it reads as "something appeared". Keep it clearly smaller than blaze.
2. **magic/nature-hit, sound_02, sound_03: FIX.** Still 51-72% of energy below 250 Hz and only about 10% above 1 kHz. It passes the phone numbers (25-31% kept) but reads as a low thud, not wood or leaves. Fix: add a woody knock (short resonant body at 300-800 Hz with fast decay) and a leaf-rustle burst at 3-8 kHz on the hit, and bring the low body down so the 1 kHz+ share is at least 20%.
3. **magic/nature-cast, sound_02: FIX.** A low swell (55% below 250 Hz) with little texture. Fix: add growing rustle/creak grains through the swell, so the cast sets up the nature hit.
4. **signature/seraphine-shion/unwritten-end: FIX.** Decoded OGG true peak is -0.99 dBTP (8x), over the <= -1.0 dBTP ceiling. The WAV is -1.57. Fix: lower it by 0.3-0.5 dB, or limit the OGG to -1.5 dBTP so encoding overshoot cannot cross the line. Also give firefly-rain (OGG -1.05) the same margin while at it.

## Disagreements with Echo (study/06)
1. **"12/12 pass" is not quite right.** Target 11 fails by 0.01 dB on the decoded unwritten-end OGG at 8x oversampling. Echo's own note says the OGG peak sits "exactly at -1.00".
2. **The mono direction of the bug report is off.** On the (samples,1) arrays the tool loads, the buggy momentary loudness read mono about 3 dB *loud*, not quiet. Stereo was about 3 dB loud at 1 kHz, and the error depended on the spectrum (up to 6.8 LU on bass). The bug itself was real, and Echo's corrected ladder numbers match mine.
3. **"All sprite/signature hits within 25 ms" is technically true, but** Third Tide's and Enka Ranbu's early accents land 11-25 ms early and sit 5-14 dB under the main peak. Acceptable, but worth a listen.
4. **The chime substitutes** follow a stricter rule than Raf's ("metallic ring only for actual metal"). Glass, gem and bell-chime hints could use non-metallic glassy tones. Not a verdict issue.
5. Echo flags reveal-spark's tonality as a possible issue. I agree it is not metal, but I disagree that it is acceptable: it is still plain, so REDO.

## Metal check
No sustained metallic ringing on non-metal sounds. Blade shings on slashes, Vorr's chains, Shiden's bolt click and Requiem's short blade ring are real metal. reveal-spark (0.96) and reveal-blaze (0.41) score high on the ring proxy because of sustained musical tones, not metal.


## Batch-02 recheck (2026-12-17): APPROVED

**Reviewed state:** commit **a250a590e0f153cc3f93b14bdacfd355b71669e4** (a250a59). The batch-02 fixes are in 88d3b26. `git diff 88d3b26 a250a59 -- '*.wav' '*.ogg'` shows only the new batch-3 files, so the fixed audio is identical at a250a59. The repo was already pulled and clean at a250a59. Measured with the fixed review/tools/sc_analyze.py (metrics in review/sc-batch-03/).

**Result: batch 02 is APPROVED.** All 7 non-PASS items from batch 02 are fixed, all 12 targets pass across the whole library, and there are no regressions. The fixes only touch the files they were meant to.

### Echo's claims, checked
| Claim | Measured | Verdict |
|---|---|---|
| reveal-spark: crisp airy tick, plucked decaying E5 to A5, sparkle tail | Yes. The first 5 ms is 50% energy above 3 kHz (old: 0-1%), so there is a real attack transient. The second note at 0.12 s starts with 71% above 3 kHz. Both notes decay about 12-14 dB within 180 ms instead of holding flat. From about 0.4 s the sparkle tail is 60-94% above 3 kHz. Partials are still harmonic (662, 882, 1324, 1986, 2648 Hz), so it is not metal. Centroid 848 -> 2350 Hz; 2 kHz+ share 0% -> 35%. | Fixed |
| reveal-spark sits 1.5 LU under blaze | M400 spark -15.04, blaze -13.54: 1.50 LU | True |
| nature-hit (+2 variants) and nature-cast (+1): woody knocks, snaps, creaks, leafy rustle; below 250 Hz 1-9% | Below 250 Hz: hits 1.1/0.7/1.0%, casts 9.6/8.9%. 2-6 kHz: hits 24-26% (was 6-12%), casts about 32% (was 10-13%). 6-12 kHz: hits 15-20%, casts 22%. Hits attack in 4 ms, with body partials at 410-434 / 668-691 / 820-867 Hz (wood modes) that fall 20 dB by about 150-200 ms. The 250 Hz-1 kHz band is down 20 dB by about 200 ms. The >2 kHz rustle decays over about 320-370 ms, which is noise texture, not ringing. Spectral flatness 1-8 kHz is 0.69-0.85 (noise-like). Phone retention is now 83-84% (hits) and 71% (casts). | Fixed, reads as wood and leaves |
| Every decoded OGG <= -1.3 dBTP at 8x; highest -1.33 | 150 decoded OGGs checked at 8x: highest -1.33 (crit, holy-pillar). None above -1.3. unwritten-end is now -1.65. | True |
| Beam handoffs smoothed | 50 ms windows: charge end -23.2 -> sustain start -23.5 dB (step -0.3; was +12.7). Sustain end -25.7 -> beam-end start -23.8 (step +1.9; was +12.8). Echo's "-24/-23" and "-26/-24" are within 1 dB of these. No sample jump at either join. | True |

### Side effects of the OGG guard
The guard lowered the masters slightly, not only the OGGs: crit -0.19 dB, heavy_02 -0.10, firefly-rain -0.30, mute-hook -0.14, verdant-tide -0.36, unwritten-end -0.36, ash-line -0.22, crimson-requiem -0.18. Each is a uniform gain change (residual < 0.001), so the sound itself is unchanged. The ladder still holds: crit -10.23, heavy_02 -10.65, release -7.97.

beam-end is now about 9-10 dB quieter overall (M400 -14.04 -> -22.54). That is correct: it is the outro of the beam-sustain loop (sfx_events.json), so it should sit at the loop's level.

### All 12 targets at a250a59
All pass: ladder (basics -18.55, heavy/crit -10.65..-10.23, release -7.97); phone (no failures); chant-bed (centroid 285 Hz); double-x dip 14.6 dB; gacha ladder (spark -15.04 < blaze -13.54 < nova -11.54 < eclipse -10.23, durations rising, still escalating); variants; identity (lowest 4.50); mono (worst -2.97, a new ambience); sync; headroom (max OGG -1.33); coverage.

check_targets.py now leaves stage/ and status/ loops out of the target-1 loop band. That is reasonable, because ambience is meant to sit further under combat, but it is a change to the scoring. I checked those loops separately in batch 03.

### Metal
Nothing new rings like metal. The nature wood modes decay within about 200 ms, and reveal-spark's partials are harmonic.


## Note (2026-12-17): ui ladder changed after approval
After the batch-02 approval, commit 9abf2cb changed ui/reveal-blaze and ui/reveal-nova, adding airy shimmer and glitter so they are not less sparkly than the bright ui/reveal-spark. I re-verified the ui ladder at 9abf2cb; details are in the "Batch-03 recheck 2" section of review/batch-03.md.
- HF-abs (my method): spark -18.55, blaze -17.35, nova -19.19, eclipse -16.85.
- Blaze is fixed: it is now 1.2 dB above spark.
- **Nova is 1.84 dB under blaze, so the ui ladder fails the HF rule (within 1 dB).** ui/reveal-nova is a follow-up FIX: lift its air shimmer by about 2 dB.
- Loudness, weight and duration still escalate, and all 12 library targets pass.


## Recheck (2026-12-17): ui/reveal-nova fix at 0bdb755. Batch 02 stays APPROVED; the ui ladder now passes the HF-abs rule

**Reviewed state:** commit **0bdb75576db072b3c181636a75c298dc0865d79a** (0bdb755), in a worktree.

### Scope
- Changed files: NOTES.md; ui/reveal-nova/meta.json, sound.wav and sound.ogg; tools/build_core.py; tools/check_batch3.py; Echo's review/analysis.json and review/sheet_10.png.
- **Audio:** comparing blob hashes of all 150 WAVs and OGGs against 9abf2cb, only ui/reveal-nova/sound.wav and .ogg changed.
- **Not only check_batch3.py:** tools/build_core.py also changed, but only the constant NOVA_SHIMMER (0.35 -> 0.63). That is the nova change itself.
- **check_batch3.py method:** it now computes HF-abs as sc_analyze's momentary_max of the mono sum (L+R)/sqrt2, zero-phase 4th-order high-passed at 2 kHz, using sc_analyze's own load() and momentary_max() when they can be imported, with a copy otherwise.
  - My published HF-abs values come from the same momentary loudness of the mean mono sum (L+R)/2, measured as a duplicated stereo pair. The two differ by exactly 3.01 dB in level on every file, so the ladder steps are identical.
  - Running Echo's script gives ui -18.55 / -17.35 / -17.19 / -16.85 and gacha -18.55 / -18.61 / -18.76 / -17.16, the same as my values. **The alignment matches.**

### ui/reveal-nova: FIX -> PASS
| Check | Echo | Measured | Result |
|---|---|---|---|
| HF-abs | -17.19 | -17.19 | True. >= -18.35, and 0.16 dB above blaze (-17.35) |
| M400 | -11.57 | -11.57 (was -11.54) | True |
| Decoded OGG true peak (8x) | -3.73 | -3.73 dBTP | True |
| Mono fold | -1.99 | -1.99 dB | True |
| Ring | 0.11 | 0.105 | True |
| Below 250 Hz | 16.7% | 16.7% (was 17.4%) | True |
| Air 5-20 kHz | 13.7% | 13.7% (was 6.3%) | True |

Length is unchanged at 2.213 s. The added layer is unpitched noise (4-12 kHz flatness 0.74), and the spectrogram shows no sustained partials, so nothing rings like metal.

### UI ladder at 0bdb755
| Rung | M400 | Duration | HF-abs | <250 Hz | Air | Phone M400 |
|---|---|---|---|---|---|---|
| spark | -15.04 | 1.02 s | -18.55 | 0.0% | 12.2% | -15.80 |
| blaze | -13.56 | 1.52 s | -17.35 | 2.5% | 22.2% | -15.63 |
| nova | -11.57 | 2.21 s | -17.19 | 16.7% | 13.7% | -14.22 |
| eclipse | -10.23 | 3.50 s | -16.85 | 64.0% | 5.0% | -15.28 |

- HF-abs steps: +1.20, +0.16, +0.34 dB. **Passes.**
- Loudness, weight and duration escalate at every step.
- Phone loudness still drops at eclipse (-15.28 vs nova -14.22), as noted before. It is not a regression.

**Distinctness:** nova vs blaze MFCC 14.5 (16.4 at 9abf2cb) and nova vs eclipse 13.8 (11.3). Both are well apart. Nova's closest library match is gacha/reveal-ur at 6.4, its intended partner.

### Library targets
- Against Veilforge-Attacks 5e2f44b, the sprite commit used for the earlier reviews, all 12 pass.
- Against the current Veilforge-Attacks HEAD (41f9f18, 08:40 London), target 12 coverage fails: signature sounds 18/51. Forge FX has added new signature sprites since 5e2f44b, and they have no sounds yet. This is new sprite work, not an audio regression.

**Verdict: batch 02 remains APPROVED at 0bdb755, and the ui/reveal-nova follow-up FIX is closed.**
