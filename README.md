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
