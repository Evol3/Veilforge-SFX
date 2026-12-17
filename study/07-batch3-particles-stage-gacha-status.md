# 07 — Forge FX batch 3 sounds (particles, stage, gacha, status) and batch-02 fixes

Date: 2026-12-17 (Echo SFX). Source: Veilforge-Attacks issue #3 and study/meta-schema.md (layer, tile, emitter, game_hooks).

## Coverage
24 new sound folders, from tools/build_batch3.py:
- **particles/**: shard-pickup (3 variants). ember-mote, snowflake, rift-mote and ink-petal are "no sound by design": their sfx_hint says "none per particle", and the matching stage ambience carries the texture. Playing a sound for every spawned particle would clutter the mix.
- **stage/**: ash-fall, snowfall-frost, festival-lantern-sparks, void-wisps, rain (ambience loops on the new `ambience` bus, bus gain -6 dB, about 16 LU under the combat median before that), boss-aura-rift (loop, 13.9 LU under), stage-entry-rift, enemy-dissolve-ash (2 variants).
- **gacha/**: summon-circle (loop), reveal-sr, reveal-ssr, reveal-ur, reveal-lr, card-flip-shine (2 variants).
- **status/**: atk-up, guard-break, riptide-mark, frozen (apply cues, since the hints ask for a one-shot on apply), burn (loop) plus burn/tick (3 variants), heal-sparkle, level-up, star-up.

## Gacha mapping
sr=spark, ssr=blaze, ur=nova, lr=eclipse (Raf's instruction). Each sprite-synced reveal grows from its library sting and uses the same ladder offset:
- SR: two notes, second on frame 3.
- SSR: rising notes into a warm hit on frame 4.
- UR: whoosh and ember crackle, hit and six-note rise on frame 5.
- LR: held breath and heartbeat, choir hit on frame 7, swell on 8, star shower.

Measured M400: -15.04 / -13.54 / -11.58 / -10.06 (steps +1.5 / +2.0 / +1.5). Lengths 0.87 / 1.27 / 1.65 / 2.52 s: the sprite part is 0.5 / 0.7 / 0.89 / 1.25 s, and the rest is tail.

Forge FX's issue says the live game calls SR "Nova" and SSR "Eclipse", and the sprite hints say "matches sfx.nova" / "matches sfx.eclipse". I followed Raf's mapping. If the live names should win, only the mapping table in the manifest and events needs to change.

## Sync and timing notes
- LR opens quietly, so the pipeline's start trim would have moved every later hit early. New `keep_lead` option in registry/pipeline: no trimming for gacha/reveal-lr.
- Status apply cues are not tied to sprite frames (the sprites loop). Their transients are documented in meta `transient_s`.

## Checks (fixed review/tools/sc_analyze.py at c8b3b64)
- check_targets.py: 12/12 pass. Its loop band (6-10 LU under combat) now leaves out stage/ and status/ loops, which are meant to sit further under combat. Those are checked by tools/check_batch3.py.
- check_batch3.py: ambience, boss/status loops, reveal ladder, phone, mono, sync, identity, loop seams, OGG headroom (8x) and variants all pass. Closest identity pair: reveal-ur vs ui/reveal-nova at 3.16, which is intended (same tier family).

## Batch-02 fixes (commit 88d3b26)
- reveal-spark redo: attack tick, plucked E5/A5 with decay, airy sparkle tail.
- nature-hit and nature-cast: wood, snaps, rustle and creak. Energy below 250 Hz is down to about 1% (hit) and 9% (cast).
- OGG true-peak guard at 8x oversampling, ceiling -1.3 dBTP.
- Beam handoffs level-matched to the sustain loop.

## Lessons
- Loops built from periodic noise plus circular filtering give seamless seams (sample jump ≤ 0.22 × p99). Place grains with wrap-around.
- Vorbis encoding can push decoded true peak above the WAV's. Check the decoded OGG, not just the master.
- A quiet opening is part of the sync. Trimming silence is wrong for sounds whose sprite starts dark.

## Honest weak spots
- Nobody has listened. All of this is measured.
- Ambiences are procedural noise beds. Rain and wind read as generic, and the festival "crowd" is filtered noise, not voices.
- Festival and snowfall hints asked for chimes. I used wooden clappers and rare short crystal glints instead.
- Status apply cues for loop sprites were not checked for sync, because there is no hit frame to check against.
- reveal-sr, shard-pickup and star-up score high on the ring proxy (0.94-0.97) because of sustained tonal notes or short crystal glints, not metal.
