# 04 - Game audio implementation (Echo SFX, 2026-12-16)

How sound effects get from files into a running game, and what we should hand to Claude, who wires sounds into Veilforge. **We do not touch game code.** Companion notes: [03 fundamentals](03-game-audio-design-fundamentals.md), [05 audit](05-library-audit-checklist.md).

## 0. What Veilforge actually runs on

Veilforgev2 is a web app (React + TanStack Start + Vite). Its current src/game/sfx.ts makes simple oscillator beeps with the browser **Web Audio API** (AudioContext, OscillatorNode, GainNode). So the implementation target is Web Audio in mobile and desktop browsers, not Unity, Wwise or FMOD. The middleware concepts below still apply; they just have to be built in code by Claude (or with a Web Audio helper library).

Web Audio facts that matter for delivery:
- Files are decoded into memory with decodeAudioData ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/BaseAudioContext/decodeAudioData)). Decoded audio is uncompressed float PCM, so memory = seconds x sample rate x channels x 4 bytes. A 2 s stereo 48 kHz sound is about 0.77 MB decoded.
- Loops can use loopStart / loopEnd on AudioBufferSourceNode ([MDN loopStart](https://developer.mozilla.org/en-US/docs/Web/API/AudioBufferSourceNode/loopStart), [MDN loopEnd](https://developer.mozilla.org/en-US/docs/Web/API/AudioBufferSourceNode/loopEnd)). Because the file is fully decoded, OGG encoder padding does not cause loop gaps the way streaming playback can.
- Browsers only allow audio after a user gesture; the game already has unlockAudio() for that.
- Mobile browsers can add noticeable output latency; UI confirms should feel fine even when sound arrives late (Android's compatibility definition allows up to ~300 ms tap-to-tone on handhelds, ~80 ms on higher media-performance devices, as quoted in [Game Design Lab](https://teemo.dev/game-design/concepts/gacha-games/systems/audio-design/)).

## 1. Events, not files

Middleware (Wwise, FMOD) and well-built custom engines play **events**: named actions like "play slash light" that the game triggers. An event decides which file(s) to play, with what variation, on which bus, at what priority. The game code never names a .ogg directly. This lets us change files, add variants or retune levels without code changes.

Wwise groups sounds in containers: **random** (pick one child, optionally shuffle/no-repeat), **sequence** (play children in order), **switch** (pick by a game state such as surface or element), **blend** (layer children by a parameter such as intensity), and continuous/looping playback ([Wwise, Types of containers](https://www.audiokinetic.com/en/library/edge/?id=grouping_sound_and_motion_objects_to_create_actor_mixer_hierarchy_types_of_containers)). FMOD Studio events contain instruments on a timeline, including multi/random instruments, and **loop regions / sustain points** that hold playback inside a loop until the game releases it ([FMOD, Authoring Events](https://www.fmod.com/docs/2.04/studio/authoring-events.html)).

For Veilforge, an event can be described in JSON and played by a small Web Audio player. Proposed event types:

| Type | Behaviour | Examples |
|---|---|---|
| one-shot | play one file | ui confirm, crit |
| random | pick one of N variants, no immediate repeat, optional pitch/gain random | basic slash, light hit |
| sequence | play files in order, optionally timed to sprite frames | arrow release -> flight -> hit |
| layered | play several files together with offsets/gains | slash whoosh + elemental body |
| loop (intro/loop/outro) | play intro, loop the loop region until stop, then play outro | aura, beam sustain, charge hold |
| timeline | play stems at set times; can be skipped | ultimate sequence |
| switch | choose by parameter (element, rarity, hit weight) | gacha reveal by rarity; hit by light/heavy/crit |

## 2. Loops: intro / loop / outro

A loop that starts abruptly sounds like a switch. Better: **intro** (the onset, e.g. aura igniting) -> **loop** (seamless body) -> **outro** (the end, e.g. aura fading, beam fizzle). The loop region can start after the intro inside one file (loopStart > 0) or be a separate file.

Delivery per loop:
- loop_start_s, loop_end_s (in seconds, and also in samples for exactness)
- optional intro file and outro file, or intro_end_s / outro_start_s inside one file
- seam check result (already measured by tools/analyze.py)

Current state: all our loops have loop_start_s = 0 and no intro or outro. Beams have separate charge/sustain/end files, which is the right idea; auras and spirit-arrow do not have intro/outro.

## 3. Voice limiting, priority, ducking

- **Voice limit / max voices**: cap how many instances of one sound (or one bus) can play at once. When the cap is hit, drop or steal the oldest/quietest. Stops machine-gun stacking of the same hit in multi-hit or auto-battle.
- **Priority**: when the total voice budget is full, lower-priority sounds are dropped first. See the priority order in 03 section 4.
- **Cooldown / retrigger guard**: ignore retriggers of the same sound within e.g. 30-60 ms to avoid flams and phase build-up.
- **Ducking / sidechain**: automatically lower one bus while another plays. Typical uses: music ducks under an ultimate or a skill callout; music and battle SFX duck under a gacha reveal; battle SFX duck slightly under voice. Duck amounts of about -6 to -12 dB with fast attack and 300-800 ms release are common starting points (the gacha article suggests -12 dB under reveals, [Game Design Lab](https://teemo.dev/game-design/concepts/gacha-games/systems/audio-design/)).
- **Snapshots / mix states**: named mixes for game states (menu, battle, ultimate cut-in, summon, paused). A snapshot sets bus levels and ducking; the game crossfades between snapshots.

## 4. Buses

Proposed bus tree for Veilforge:

~~~
master
 ├─ music
 ├─ sfx
 │   ├─ sfx_combat      (slashes, impacts, projectiles)
 │   ├─ sfx_magic       (elemental casts/hits, beams)
 │   ├─ sfx_ultimate    (ult stems)
 │   └─ sfx_loops       (auras, sustains, flight loops)
 ├─ voice               (chants, skill-name callouts, shouts)
 └─ ui
     ├─ ui_general      (taps, confirms)
     └─ ui_gacha        (summon, reveals)
~~~

Each bus gets a default gain, a voice cap and ducking rules. Players get volume sliders per top-level bus.

## 5. 2D vs 3D

Veilforge is a 2D side-view style battle on phones. Almost everything should be **2D** (no distance attenuation, no positional audio). Light stereo placement (player side slightly left, enemy side slightly right) is optional and must stay subtle. Keep frequent combat sounds mono or narrow; wide stereo is saved for ultimates and reveals. Check that wide sounds survive a mono fold-down.

## 6. File formats, sample rates, compression (mobile web)

- **Masters**: 48 kHz WAV, as now. Keep them for re-exports.
- **Game files**: OGG Vorbis (already exported, ~192 kbps stereo). OGG Vorbis plays in current Chrome, Firefox, Edge and Safari (Safari since 17 / iOS 17). For older iPhones, an AAC (.m4a) fallback may be needed; Claude should check the supported-browser list.
- **Sample rate**: 48 kHz is fine. 44.1 kHz is also fine; don't mix rates without reason.
- **Channels**: deliver frequent, short combat sounds (hits, slashes, arrows) as **mono** to halve decode memory and avoid stereo phase issues on phone speakers; keep stereo for ultimates, reveals and wide magic. Mobile guidance favours more mono assets ([Oliver Smith](https://www.oliversmithsound.com/blog/how-to-make-your-mobile-game-sound-better)).
- **Bitrate**: 96-128 kbps mono / 128-160 kbps stereo Vorbis is usually transparent for SFX; our ~192 kbps is safe but larger than needed.
- **Memory**: decode only sounds needed for the current screen; the whole library decoded at once is the risk, not file size on disk.
- **Loops**: export loops with exact sample counts; store loop points in metadata.

## 7. Naming conventions

- Keep mirroring Veilforge-Attacks: <category>/<effect-id>/, kebab-case, ids stable (Veilforge-Attacks study/meta-schema.md says never rename).
- Variants: <effect-id>/sound_01.ogg, sound_02.ogg ... (two-digit), with sound.ogg kept as variant 01 for backward compatibility. General SFX naming practice: lowercase, category first, two-digit variations, _loop suffix for loops ([SFX L'Builder, How to name your sound effect files](https://sfxlbuilder.com/guides/name-sound-effect-files/)). We use kebab-case folders already; keep that and only add the _NN suffix.
- Event ids: sfx.<category>.<effect-id>, e.g. sfx.slashes.sword-slash-arc, sfx.ui.reveal-eclipse.
- Stems: <effect-id>/<stem>/sound.ogg as now for ults.

## 8. Metadata each sound should carry

Currently meta.json has: name, category, description, sprite (frames, fps, sync), playback, duration_s, sample_rate, channels, type, peak_at_s, loudness_lufs, true_peak_dbtp, source, license, generator, loop_start_s/loop_end_s.

Recommended additions:

| Field | Type | Meaning |
|---|---|---|
| event_id | string | e.g. "sfx.impacts.hit-spark" |
| element | string | flame, tide, storm, void, bloom, light, ice, neutral (game ids where possible) |
| role | string | basic, skill, heavy, crit, ultimate, loop, ui, gacha, voice |
| bus | string | one of the buses in section 4 |
| priority | int 1-7 | 1 = highest (see 03 section 4) |
| max_voices | int | per-sound instance cap |
| cooldown_ms | int | retrigger guard |
| gain_db | number | mix offset relative to medium hit reference |
| loudness_short_lufs | number | max 400 ms (short-term) loudness, for short sounds |
| variants | list | [{file, weight}] |
| random | object | {pitch_pct: [min,max], gain_db: [min,max], no_repeat: true} |
| loop | object | {loop_start_s, loop_end_s, loop_start_sample, loop_end_sample, intro, outro} |
| transient_s | number or list | time(s) of the main transient(s) inside the file |
| start_offset_s | number | where to start playback relative to sprite frame 0 (usually 0) |
| hitstop_worthy | bool | suggestion for heavy/crit/ult hits |
| tail_s | number | time from transient to -30 dB |
| phone_loss_db | number | loudness lost through a 350 Hz high-pass simulation |
| mono_ok | bool | checked mono fold-down |
| version | int | bump when the audio changes, so Claude can cache-bust |

## 9. Handoff spec for Claude

One file, sfx_events.json (generated from meta.json files), listing **events** rather than files. Example:

~~~json
{
  "schema_version": 1,
  "generated_by": "Echo SFX",
  "audio_root": "assets/sfx/",
  "reference": {"medium_hit_short_lufs": -11.0, "note": "gain_db is relative to this"},
  "buses": {
    "sfx_combat": {"parent": "sfx", "gain_db": 0, "max_voices": 8},
    "sfx_loops":  {"parent": "sfx", "gain_db": -8, "max_voices": 4},
    "voice":      {"parent": "master", "gain_db": 0, "max_voices": 2},
    "ui_gacha":   {"parent": "ui", "gain_db": -2, "max_voices": 3}
  },
  "ducking": [
    {"trigger_bus": "sfx_ultimate", "target_bus": "music", "amount_db": -8, "attack_ms": 50, "release_ms": 600},
    {"trigger_bus": "ui_gacha", "target_bus": "music", "amount_db": -10, "attack_ms": 30, "release_ms": 800},
    {"trigger_bus": "voice", "target_bus": "sfx", "amount_db": -4, "attack_ms": 20, "release_ms": 400}
  ],
  "events": [
    {
      "event_id": "sfx.impacts.hit-spark",
      "type": "random",
      "sprite": "impacts/hit-spark",
      "trigger": {"at": "sprite_frame", "frame": "sync.hits[0]", "start_sound_at": "sprite_frame_0"},
      "files": ["impacts/hit-spark/sound.ogg"],
      "variants_planned": 4,
      "random": {"pitch_pct": [-4, 4], "gain_db": [-1.5, 1.5], "no_repeat": true},
      "bus": "sfx_combat", "priority": 3, "max_voices": 3, "cooldown_ms": 40,
      "gain_db": -3, "role": "basic", "hitstop_worthy": false
    },
    {
      "event_id": "sfx.beams.radiant-beam",
      "type": "loop",
      "sprite": "beams/radiant-beam",
      "intro": "beams/beam-charge/sound.ogg",
      "loop": {"file": "beams/radiant-beam/sustain-loop/sound.ogg", "loop_start_s": 0.0, "loop_end_s": 2.0},
      "outro": "beams/beam-end/sound.ogg",
      "fire_oneshot": "beams/radiant-beam/sound.ogg",
      "bus": "sfx_magic", "priority": 5, "max_voices": 1, "gain_db": 0
    },
    {
      "event_id": "sfx.ui.reveal",
      "type": "switch",
      "switch_on": "rarity",
      "cases": {
        "spark": "ui/reveal-spark/sound.ogg",
        "blaze": "ui/reveal-blaze/sound.ogg",
        "nova": "ui/reveal-nova/sound.ogg",
        "eclipse": "ui/reveal-eclipse/sound.ogg"
      },
      "multi_pull_rule": "play only the highest rarity in the batch",
      "bus": "ui_gacha", "priority": 2, "max_voices": 1
    },
    {
      "event_id": "sfx.ults.crescent-ultimate",
      "type": "timeline",
      "stems": [
        {"stem": "charge", "file": "ults/crescent-ultimate/charge/sound.ogg", "start_s": 0.0},
        {"stem": "chant-bed", "file": "ults/crescent-ultimate/chant-bed/sound.ogg", "start_s": 0.2},
        {"stem": "chant-voice", "file": null, "start_s": 0.3, "note": "slot for licensed chant voice"},
        {"stem": "cutin-sting", "file": "ults/crescent-ultimate/cutin-sting/sound.ogg", "start_s": 2.5},
        {"stem": "release", "file": "ults/crescent-ultimate/release/sound.ogg", "start_s": 3.75},
        {"stem": "aftermath", "file": "ults/crescent-ultimate/aftermath/sound.ogg", "start_s": 5.55}
      ],
      "premix": "ults/crescent-ultimate/full-mix/sound.ogg",
      "ducks_music": true, "bus": "sfx_ultimate", "priority": 2, "max_voices": 1
    }
  ]
}
~~~

Rules for the handoff:
- Sprite-synced events start at sprite frame 0 unless start_offset_s says otherwise; transients are already placed on hit frames.
- Library hits/casts (e.g. magic/fire-hit) have their transient at file start (or at peak_at_s for void-hit, 0.16 s). The event must say whether to trigger at the hit frame or earlier by transient offset.
- Claude decides engine details; we only describe intent.

## 10. Recommended changes to sfx_manifest.json

Keep the current sprite -> sound mapping, and add:
1. event_id, bus, priority, max_voices, gain_db, role per sound.
2. variants list (empty until variants exist) and planned variant count.
3. loop object with intro/outro.
4. element using game ids (flame, tide, storm, void, bloom) plus light/ice/neutral.
5. A "missing" list: sprites without sounds (the 18 signature effects) and elements without sounds (tide/water).
6. schema_version so changes are trackable.

These are recommendations only; tools/ and the manifest were not edited in this study.
