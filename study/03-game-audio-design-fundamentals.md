# 03 - Game audio design fundamentals (Echo SFX, 2026-12-16)

Why this note exists: Raf asked "You sure you studied game audio theory and understand how it all works and how to implement it?" after hearing the coin-like clink on almost every sound. Honest answer: study/01 only covered procedural synthesis and sprite timing, and study/02 fixed the clink. Neither covered how professional game audio is designed as a *system*: palettes, frequency space, mix priority, variation, loudness and escalation. This note collects that. Implementation (events, buses, handoff to Claude) is in [04](04-game-audio-implementation.md); the audit of our library is in [05](05-library-audit-checklist.md).

Standing rule from Raf: **epic but coherent**. Big moments must make sense and fit the scene and the rest of the game's sound, not be over the top for its own sake. Everything below is read through that rule.

Scope: techniques and conventions only. No audio from any game or anime was copied or referenced as a source.

---

## 1. Layering: transient, body, tail, sweetener

A game sound is built in layers, each with one job. Common splits:

- **Transient (attack / "click" / "mech")**: the first 5-50 ms. It grabs attention, gives definition and tells the ear *what touched what* (blade edge, crack, snap).
- **Body**: the main character and the mid-range weight. If you kept only one layer, it would be this one.
- **Punch / sub**: low-frequency weight (thump, boom, sub drop). It carries size.
- **Tail**: decay, debris, room, reverb. It tells you the space and how big the event was.
- **Sweetener**: a small extra layer for something missing (bite, air, a texture). It should be quiet and material-correct.

Sources: Chuck Russom describes gun sounds as **Mech + Body + Punch**, plus optional sweeteners, and says "less is always more" ([Designing Sound, Chuck Russom Special: Gun Sound Design](https://designingsound.org/2010/04/29/chuck-russom-special-gun-sound-design/)). Gearbox's GDC 2022 talk on Tiny Tina's Wonderlands describes modular weapon audio built from **transients, bodies and tails** assigned to components "to ensure sonic clarity and prevent frequency clashing", and a **concept audio library sorted by elemental type** to set the sonic identity of magic early ([GDC 2022, From Weapons to Wizards](https://gameindustrylibrary.com/documents/from-weapons-to-wizards-transforming-aesthetic-and-modularity-in-tiny-tina-s-wonderlands)). A short overview of attack/body/tail and the high-click / mid-body / low-thump split: [Wayline, The anatomy of a good SFX](https://www.wayline.io/learn/game-audio/1).

Practical rules for us:
1. Every layer must answer **"what material or force is making this?"** The coin clink happened because one sweetener (metal/bell ring) was added to sounds whose materials were fire, wood, leaves, void and UI.
2. Give each layer its own frequency slot (section 2) and its own time slot (transient first, body just after, tail last). Two layers fighting for the same band at the same moment turn into mush.
3. Fewer, better layers. Three well-chosen layers beat seven.
4. Keep layers as separate stems when a sound will be reused (for example a slash whoosh + shing that later gets an elemental body). That makes variants and escalations cheap.

## 2. Frequency slotting and spectral space per category

Think of the spectrum as seats. In busy combat many sounds play together, so each category needs a "home" band where it is loudest, and should stay out of bands owned by others.

| Band | Typical job | Who should own it |
|---|---|---|
| 20-60 Hz (sub) | size, weight, "boom" | heavy impacts, ultimates, eclipse reveal. Phone speakers can't play it, so never rely on it alone |
| 60-250 Hz (bass) | body of impacts, fire roar, void drones | impacts, fire, void |
| 250 Hz-1 kHz (low-mid) | warmth, wood, body of whooshes, musical pads | nature/wood, slashes' body, holy/light pads, UI notes |
| 1-4 kHz (mid) | presence, clarity, the "hear it on a phone" range | the identity of most sounds; where voices and skill callouts live |
| 2-5 kHz | harshness zone; very exposed on phone speakers | keep transients here short |
| 4-8 kHz | air, crackle, sizzle, blade edge, ice shatter | lightning, ice, slash edge |
| 8 kHz+ | sparkle, frost hiss, air | detail only; falls off on many phones |

Mobile note: phone speakers typically drop off below roughly 800 Hz, 4-5 kHz can be emphasised and fatiguing, and highs often fall off from about 10 kHz ([Oliver Smith, How to make your Mobile Game's Audio Sound Better](https://www.oliversmithsound.com/blog/how-to-make-your-mobile-game-sound-better)). So every important sound needs a readable component in roughly 300 Hz-4 kHz, and low-end weight must be *implied* by harmonics (saturation adds upper harmonics of the sub) so it survives small speakers.

Slotting rules:
- **Impacts own the low end.** A light hit should not have a big sub; otherwise the heavy hit has nothing left to add.
- **Auras and loops sit low and quiet**, under everything, with little energy in 1-4 kHz where hits and voices need room.
- **Casts are softer and higher than hits.** The hit is the payoff; the cast only announces it.
- **UI stays in the mids, short, and out of the low end**, except for deliberate big reveals.
- Check crowding by comparing long-term spectra of sounds that play together (for example slash + hit + aura + music). See the audit in 05.

## 3. Sound families and palettes per element

A palette is the list of materials and gestures an element is *allowed* to use. Palettes keep a game coherent: the player learns "crackle = fire" and every fire sound confirms it. Gearbox built exactly this kind of element-sorted concept library for its magic ([GDC 2022](https://gameindustrylibrary.com/documents/from-weapons-to-wizards-transforming-aesthetic-and-modularity-in-tiny-tina-s-wonderlands)). Forge FX's visual ramps are in Veilforge-Attacks study/element-palettes.md; the audio palettes below mirror them.

Game element ids (Veilforgev2 src/game/types.ts): **flame, tide, storm, void, bloom**. Our folders use fire, ice, lightning, light/holy, void, nature. Mapping to agree with Claude: flame = fire, storm = lightning, bloom = nature, void = void, **tide = water (no water sounds exist yet)**. Ice and light are extra palettes for visuals/skills, not game elements.

| Palette | Belongs | Use sparingly | Avoid |
|---|---|---|---|
| **Steel / slash** (neutral) | air whoosh/swish, blade **shing** (the one place for a metallic ring), cloth flick | small impact tick when the blade connects | bells, coins, long ringing tails |
| **Fire / flame** | ignition whoomph, roar, crackle, ember pops, low boom on burst | air rush | metallic rings, glassy sparkle |
| **Ice** | frost crunch, brittle shatter, shard scatter, cold hiss | very short crystal glints (quiet, <50 ms) | bell/chime clusters (reads as coins/glassware) |
| **Water / tide** (missing) | splash, surge, wave crash, bubbles, droplets, whoosh of moving water | none needed | ice crunch (unless frozen), metal |
| **Lightning / storm** | sharp crack, electric buzz/zap, sizzle, short thunder tail, sub thump | static hiss | long ringing tones |
| **Light / holy** | warm choir-like pad, radiant air swell, soft burst, gentle shimmer (unpitched air) | one soft bell only if the visual is literally a bell | bell clusters, coin sparkle |
| **Void** | reversed swells, suction/implosion, tearing low drone, dissonant cluster, sub drop | low distorted growl | bright sparkle, bells |
| **Nature / bloom** | leaves, rustle, vine creak, wood thunk, earth/soil burst, petals | soft wooden tones | metal, glass |
| **Gold / buff / aura** | rising air, warm pulses, flame-like roar for flame auras, soft tonal swell | one gentle tonal accent | bells, chimes |
| **UI / gacha** | soft tonal notes (marimba/music-box-like but warm), air swells, pads, sub drop for top rarity | sparkle only as air/noise shimmer | coin/cash-register sounds |
| **Chains / metal props** (e.g. Vorr's chains) | real chain rattle, metal clang | | this *is* metal, so metal is correct here |

Rule (from study/02, kept): **metallic transients only for metal.** Blade shing on slashes; chain/clang where chains are shown; a subtle crystal touch on ice; at most one short glint on a crit.

## 4. Readability and priority in busy combat

A mix is built around the question "what does the player need to hear right now?" Less important sounds are turned down or culled, and an **anchor** sound (the core action of the genre) is the reference everything else is balanced against ([Game Audio Learning, How To Mix & QA Test Your Game](https://www.gameaudiolearning.com/knowledgebase/how-to-mix-and-qa-test-your-game)). Priority systems exist because the ear cannot separate hundreds of simultaneous sounds; low-priority voices are limited or dropped. The same idea is covered in Horowitz & Looney, *The Essential Guide to Game Audio* (Focal Press, 2014), chapter material on priorities and voice limits.

For a turn-based / auto-battle anime gacha, a sensible priority order (highest first):

1. Skill-name callouts / chants and important voice lines
2. Ultimate cut-in sting and ultimate release
3. Player's own hits, crits, elemental bursts (the result of the action)
4. Enemy hits on the player, status effects (buff/debuff confirms)
5. Swings, casts, projectile flight
6. Aura loops, beam sustains, ambience
7. UI clicks

Readability rules:
- One clear transient per hit. Multi-hit skills should have distinct transients per hit frame, not a wash.
- Keep basic attacks short (under ~0.5 s including tail) so combos and auto-attacks don't pile up.
- Tails of frequent sounds must be short; long tails muddy fast action ([Wayline](https://www.wayline.io/learn/game-audio/1)).
- Element must be identifiable within the first ~150 ms of the hit.

## 5. Hit feel and weight

Impact anatomy: **sharp transient + solid body + (for heavier hits) sub + debris tail**. Weight comes from the body getting deeper and the tail getting longer, and from extra layers, not just from turning the volume up. Light, medium and heavy hits should be *different sounds*, not one sound at different levels ([Cotorano Audio, Impactful Hit Sounds](https://bgm.cotorano.com/blog/impactful-hit-sound-effects/)).

**Hitstop (hit pause):** many action games freeze the animation for a few frames on contact, and the hit sound plays at the start of that freeze; the sound plus the stop reads as weight. Keep it short (a few frames), and it can be paired with a flash or camera shake ([same source](https://bgm.cotorano.com/blog/impactful-hit-sound-effects/)). For us: the sound transient must sit exactly on the sprite's hit frame (sync.hits). Whether Veilforge has hitstop is Claude's call; our handoff should mark which hits are "hitstop-worthy" (heavy, crit, ultimate) so he can decide.

Weight ladder for hits: light hit = transient-dominant, little low end, tail < 0.25 s. Heavy hit = transient + deep body + sub + debris, tail ~0.6-0.9 s. Crit = heavy + one extra "signature" accent (a short glint or slash) and slightly longer tail. Ultimate impact = the biggest sub, widest stereo, longest tail (1-2 s), but only there.

## 6. Variation and repetition fatigue

The same sample at the same pitch, heard dozens of times, sounds like a loop. Fixes:

- **Round-robin / random without immediate repeat**: 3-5 variants per frequently repeated sound (basic slash, light hit, footsteps-like UI taps) ([Cotorano Audio, Pitch, Volume and Round-Robin](https://bgm.cotorano.com/blog/sfx-variations-pitch-round-robin-ai/); [Impactful Hit Sounds](https://bgm.cotorano.com/blog/impactful-hit-sound-effects/)).
- **Pitch/volume randomisation** on top. Suggested ranges from the same source: impacts about 0.9-1.1x pitch and 2-3 dB volume; UI clicks about 0.97-1.03x and 0-1 dB; pickups often none, because pitch can carry meaning. Pitch also changes length, so keep swings small.
- Rare sounds (ultimates, reveals) need fewer or no variants; they are heard seldom and should stay consistent and recognisable.
- Variants must be *the same sound with natural differences*, not different designs; otherwise the player can't learn the sound.

How many variants (proposal for Veilforge):

| Sound type | Variants | Runtime randomisation |
|---|---|---|
| Basic slash / light hit / arrow hit | 3-4 | ±3-5 % pitch, ±1.5 dB |
| Element hit / cast | 2-3 | ±3 % pitch, ±1 dB |
| Heavy / crit | 2 | ±2 % |
| Skill / signature / ultimate | 1 (maybe 2) | none |
| UI tap | 2-3 | ±1-2 % |
| Loops | 1 (seamless) | none |
| Gacha reveals | 1 per rarity | none |

## 7. Loudness standards, headroom, and short-sound measurement

- **Platform targets** (Sony ASWG-R001, restated by Audiokinetic in 2024): average loudness of the whole game **-24 LUFS ±2 for console/home**, **-18 LUFS ±2 for portable/mobile**, **max true peak -1 dBTP**, loudness range up to 20 LU ([ASWG-R001 PDF](http://gameaudiopodcast.com/ASWG-R001.pdf), [Audiokinetic, Mastering a Game with Wwise Part 1](https://www.audiokinetic.com/en/community/blog/mastering-a-game-with-wwise-part1/)). These are targets for the *whole mix measured over long play*, not for each file. Individual assets are balanced relative to each other; the master bus and the player's volume set the final level.
- Our current per-file targets (-14 LUFS one-shots, -16 loops, -18 UI) are an internal consistency choice, not a standard. That is fine as long as the **relative** levels are right and the game applies category gains.
- **Integrated LUFS is unreliable for very short sounds** (under ~0.4-1 s), because gating and averaging don't behave like the ear for clicks. Our build tiles short sounds to measure them, which makes a 0.37 s hit read at the same -14 LUFS as a 1.2 s boom, while its loudest 400 ms is actually quieter. Use **short-term/momentary max (400 ms window)** or a fixed-window loudness for one-shots, and keep integrated LUFS only as a secondary figure.
- Keep **true peak <= -1 dBTP** on every asset, and leave headroom for the sum: several sounds plus music will play at once. Peaks of single assets near -1 dBTP leave little room; -3 dBTP or lower on frequent sounds is safer.
- **Category offsets** (starting point, relative to a "medium hit" reference): basic slash/light hit -3 to -4 dB, medium hit 0, heavy hit +1 to +2, crit +2 to +3, ultimate release +3 to +4, loops -8 to -12, casts -3 to -5, UI -4 to -6, gacha reveals around 0 to +2.

## 8. Dynamic range and the escalation ladder

If everything is loud, nothing is epic. Escalation is built from **contrast**: quiet before loud, small before big, few layers before many. If every moment is a climax, the loud moments stop standing out and the player gets tired of them.

Escalation ladder (proposal):

| Rung | Example | Length | Layers | Low end | Stereo | Loudness vs medium hit |
|---|---|---|---|---|---|---|
| 1 Basic attack | sword-slash-arc, hit-spark | 0.3-0.5 s | 2-3 | little | mono/narrow | -3 to -4 dB |
| 2 Skill | elemental burst, heavy slash | 0.8-1.3 s | 3-4 | medium | medium | 0 to +1 dB |
| 3 Heavy skill / crit | heavy impact, crit, signature skill | 1.0-1.6 s | 4-5 | strong | wide | +2 dB |
| 4 Ultimate | charge > chant > cut-in > (short silence) > release > aftermath | 5-9 s total | many, staged | biggest | widest | +3 to +4 dB at release |

Ways to escalate besides loudness: add a low-end layer, add width, lengthen the tail, add a pre-roll (charge/riser), add a **short silence or dip right before the payoff**, add the named-skill callout. Escalating only by adding bright ringing layers is what caused the coin problem.

## 9. UI and gacha audio conventions

- UI sounds are short, consistent, and confirm an action within ~100 ms of the tap.
- Gacha: audio is the fastest readout of the result. Genre convention is an escalating ladder: a commit sound, a pre-roll that hints at the best rarity in the batch (neutral for common, rising for mid, long swell with choir/brass and sub drop for top), then a rarity-matched reveal stinger. Only the **highest rarity in a multi-pull** should play its full stinger, and card flips get variants and voice caps so a 10-pull doesn't turn into mush; the banner music ducks under the reveal rather than stopping ([Game Design Lab, Audio Design: Gacha mechanics](https://teemo.dev/game-design/concepts/gacha-games/systems/audio-design/)). That page says its timings are illustrative, not measured from shipped games.
- Rarity must be readable **by ear alone**: each rung differs in length, pitch direction, low end and number of layers, not just volume.
- Veilforge rarities: **spark < blaze < nova < eclipse**. Proposed escalation: spark = 2 soft notes, ~1 s, no low end; blaze = 4-note rise + light low thump, ~1.5 s; nova = whoosh + hit + 6-note rise + pad, ~2 s; eclipse = dark swell, dip, big burst + sub + choir, ~3.5 s.

## 10. Anime-specific conventions

From a library maker's research into anime sound history (Fizz Sound Creation and successors; Evangelion, Gundam, Dragon Ball, etc.): anime sound effects favour **abstraction over literal recordings**, **synthesised and modulated** sounds, **often limited high end with low-pass filtering to avoid harshness**, heavy use of **frequency shifting, ring modulation, delay and reverb**, and **distortion** on explosions and impacts; older anime has a tape-saturated character ([Rogue Waves, Making an Anime Sound Effects Library](https://roguewaveslibrary.com/blogs/rogue-waves-blog/how-to-make-an-anime-sound-effects-library)). Note the "limited high end" point: anime brightness comes from stylised tones, not from stacking high ringing layers.

Conventions we use, with coherence limits:
- **Whoosh + shing** on sword swings: whoosh leads into the hit frame, shing on the hit. Shing short and not piercing.
- **Charge-up risers** that resolve into a burst on the hit frame.
- **Cut-in sting** for ultimates: a sharp accent plus a musical stab, announcing the named skill.
- **Short silence / held breath** right before an ultimate release.
- **Kiai / battle shouts and chanted skill names**: voice layer on top of skills and ultimates. Needs a licensed synthetic voice or a recorded voice with rights; never imitate a real voice actor. Leave a slot in the timeline for it.
- **Named skills**: the sound should match the name's imagery (a "moon" skill: cool, airy, descending; a "flame" skill: roar and crackle).

## 11. Takeaways that change how we work

1. Design palettes first, then sounds. Ask "what material?" for every layer.
2. Give each category a home band; keep auras and loops out of the 1-4 kHz hit/voice range.
3. Normalise consistently, but balance by *role* with offsets; measure short sounds with a short window.
4. Make variants for anything that repeats.
5. Build escalation from contrast, low end, width, tail and timing, not from extra bright layers.
6. Deliver sounds as events with metadata (variants, loops, priority, bus), not just files. See 04.
7. Check translation on phone speakers and in mono.
8. Listen. Metrics and spectrograms cannot tell us whether something sounds like coins.
