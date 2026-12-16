# 01 - Audit and first procedural SFX library (Echo SFX, 2026-12-16)

## Audit at start
- Veilforge-SFX: only the empty category folders, README and NOTES. No sounds, no tooling.
- Veilforge-Attacks: empty at first. During this session Forge FX added 18 sprites (slashes and impacts committed; magic, beams, projectiles, auras and abilities present locally). Each meta.json holds frames, fps, duration_ms, loop, a sync object (0-based anticipation, peak, end, hits[]; loops have loop_start and pulse) and an sfx_hint. Folder ids are kebab-case and declared stable.
- Game (Veilforgev2, read only): elements are flame, tide, storm, void, bloom. Gacha rarities are spark, blaze, nova, eclipse (not 3/4/5-star), so the reveal stings use those names. The current in-game src/game/sfx.ts is simple oscillator beeps; Claude wires real sounds in.

## Tools on the box
- ffmpeg 7.1 (loudnorm, ebur128 true peak, showspectrumpic, rubberband), Python 3.13 with numpy. sox is not installed (no root).
- Installed into a local venv (/workspace/sfx-venv, not committed): scipy, soundfile, pyloudnorm, matplotlib.
- Paid option: Runway connector generateSoundEffect. The sound-effects model costs 1 credit per second of requested duration; Mirelo mirelo-sfx-2.1 / mirelo-sfx-2 cost 2 credits per second. Runway generateSpeech (for chant callouts) costs about 1 credit per 50 characters (eleven_v3) down to about 1 credit per 1000 characters (gemini flash-lite). Nothing paid was used.
- Free option used: procedural synthesis only. No recorded samples, so no third-party licences to track.

## Anime SFX traits applied
- Slashes: airy whoosh (band-swept noise) into a bright FM shing, with a lower body layer for weight on heavy slashes.
- Impacts: pitch-dropped sub sine + noise crack + debris; crits add a metallic ring, shing and glass-like shards.
- Elements: fire = ignition whoomp, roar, crackle; ice = rising chimes, crystal crack, shard scatter; lightning = gated buzz/crackle and sharp cracks; light/holy = choir-like pad, bells, sparkle; void = reversed swell, dissonant cluster, implosion sub; nature = leaf flutter, creak, wooden pentatonic tones.
- Beams: rising charge, steady modulated hum for sustain, downward fizzle for the end.
- Ultimates: charge riser with accelerating ticks, chant bed (music only, no voice), cut-in sting, a short dip before release, big release, rumbling aftermath.
- Gacha: portal swirl into an opening burst; reveal stings escalate by rarity (spark = two chimes, eclipse = dark swell, drop, radiant burst and choir).

## Synthesis and mastering notes
- Layers are built in tools/sfxsynth.py; recipes in tools/build_core.py (library) and tools/build_sprites.py (sprite-synced).
- Mastering: trim, 30 Hz high-pass (28 Hz for loops), 5 ms fade-in / 40 ms fade-out, loudness -14 LUFS one-shots, -16 LUFS loops, -18 LUFS UI, true peak <= -1 dBTP checked with 4x oversampling. Output 48 kHz stereo WAV + OGG (libvorbis q6).
- Loops are built to be periodic: oscillator frequencies snapped to whole cycles per loop, periodic FFT noise, and circular filtering (filter a tiled copy and keep the middle). A normal high-pass on a loop broke the beam-sustain seam; fixed.
- Two equal detuned copies of a pad cancel periodically and made aura-holy dip about 15 dB twice per loop; changed to one steady voice plus a quiet detuned voice.
- Review: tools/analyze.py (band balance, seam checks) and tools/review_sprites.py (waveform/spectrogram with sprite frame lines, hits in green, peak in yellow). tools/sync_preview.py muxes sounds with the sprite preview GIFs into review/sync/ (not committed).

## Timing rule used
Sprite-synced sounds start at sprite frame 0. Hit transients are placed at sync.hits[i] / fps seconds, accents at sync.peak / fps. Tails run past the sprite end. The sfx_hint text from Forge FX was followed where it added detail (ice shatter on frames 4-5, glass shatter on crits, crystalline tail on heavy crescent, sinking drone on the curse, vine creak on nature, whoomp on fire).

## Honest weak spots
- All sounds are synthetic. Procedural fire, lightning and explosions lack the organic detail of recorded or generated layers; they read correctly but can sound synthy.
- Nature and void are the least convincing procedurally (vine creaks and void drones are hard to fake).
- The chant bed has no voice. A chanted callout needs a licensed synthetic voice (paid TTS) or a recorded voice with rights; not done.
- Nobody has listened yet in this session: review was by waveform, spectrogram, loudness and seam measurements only. A listening pass by Raf is needed.
