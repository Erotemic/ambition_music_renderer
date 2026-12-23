# Game music principles

How Jon wants game cues written. Read this before composing; `agent_composition_workflow.md` is the
process, this is the taste. Each rule gives where it came from.

## A level cue

- **It loops invisibly.** No cold start, no true ending: the last bar hands into bar 1 at the same tempo,
  texture and energy (Broken Transmitter, 2026-07-02). Check the seam with `dev/measure_loop_join.py`. A
  tempo flourish is welcome if it returns to the opening tempo before the seam.
- **The hook comes first and is memorable.** A tune a player can hum after one loop, in the first bars,
  and back with variation (see Form, below). Jon rated the old Support Theme 6.5: "not iconic" (2026-10-12).
  An arpeggio pattern is not a hook: a hook has a rhythm of its own and rests.
- **It does not tire after ten loops.** About 45-90 s a loop; steady energy that matches the play
  (History dimension, 2026-11-04).
- **No schmaltz.** A groove and a hook, not a slow wash of pads (2026-11-04).
- **Room for sound effects.** The lead sits in the middle register; nothing piercing from 2 to 5 kHz; no
  square-wave lead above A5 (Jon hears high lead lines as piercing, 2026-10-12, and again 2026-12-17);
  crashes only where sections start; moderate dynamics.
- **No figure that reads as a game event.** No short line going down in a silence ("feels like you have
  died", 2026-10-11) and no chip arpeggio going up (a pickup).
- **Dissonance in moderation.** Grinding material keeps to its own section; climaxes lock to the harmony
  (2026-07-02).

## Form: a cycle, not a song

From a conversation Jon had on 2026-12-05 about my cues (his ChatGPT export "Game Music Looping
Practice", 2026-12-18), which noticed that my cues nearly always have a bridge or change-up and a return.

- **Write a cycle, not a shortened song.** No default verse-chorus-bridge, obligatory breakdown, key
  change or climactic return. A contrasting section is fine when it serves the piece, but it must not
  imply a game event that has not happened, or sound like a different song.
- **A conspicuous event makes the repetition obvious** (Winifred Phillips). Too little variation is
  monotonous; too much conspicuous variation exposes the loop. Make variation feel natural.
- **Vary inside the cycle**: countermelodies, ornament and rhythmic variation, passing the tune between
  instruments, reharmonising the motif, changing the accompaniment, call and response, bass and drum
  variation, phrases of differing lengths, adding and removing instruments.
- **Keep the feel steady.** A change of feel (half time, a breakdown) reads as a change of tempo. Jon,
  2026-12-18, on a half-time bridge: "it feels like it changes tempo too much".
- **The start and end of the loop are adjacent material**, not a beginning and a conclusion. Intros,
  outros and gameplay-triggered transitions are separate one-shots.
- **Vary the form across a soundtrack**: some cues groove-based, some with several themes, some slowly
  evolving. Suggested defaults: town 45-120 s, AA'BB'; overworld 60-150 s, AA'BCC'; dungeon 60-180 s,
  evolving motifs; regular combat 30-90 s, a persistent groove with contrasting phrases; boss 60-150 s;
  a cutscene or character theme may be a linear song. Classic loops run from about 0:26 (Super Mario
  Bros. 3 overworld) to about 1:30.
- **The test**: listen to it loop for ten minutes while doing something else. Anticipating the bridge, or
  relief when a section ends, means the form is too conspicuous; boredom means it develops too little.

## Stings

- **A sting cuts in.** A death or course-clear one-shot stops the music it replaces at once and opens on
  a short, loud chord, so the player knows something happened (Jon, 2026-12-18: "the current music just
  breaks and the death music plays, with a Staccato ... an impact like 'oh no'"). A clear cuts a little
  softer. The game does the cut: a one-shot track in a music registry cuts in (`STING_CUT_SECONDS` in
  `crates/ambition_platformer2d_audio/src/music/intent.rs`); the score puts its hit on the first beat.

## A game's cues

- **One family.** A game's level cues share a band, a mix and a feel, and its stingers (death, clear,
  power-up) are one-shots in that band and key family; a power-up loop is the theme driven harder
  (2026-12-17). Jon, 2026-12-18: the cues should "feel cohesive".
- **Lengths the game depends on are written in the composer script**, with the data file that holds them
  (for example Mary-O's death cue and `replay_level_after_death_s`).

## Instruments

- **Measure the stems, then set the gains.** Source levels differ by tens of dB.
- **Guitar leads from samples tend to sound "bendy, off-key"**: no attack scoop, or put a sustained
  instrument in front with the guitar doubling it (2026-07-02).
- **⛔ Do not use Growlybass in a new song.** Jon, 2026-12-23: "I DO NOT WANT growly bass used in new
  songs", and 2026-12-18: "only good in very very specific songs". Use it only when Jon asks for it in
  that song. `bass.growly` and `bass.electric` both give Growlybass. Many older scores use it: do not
  copy the bass line of an older score's `instruments:` block.
  - Use one of these: `bass.swag`, `bass.fashion`, the warm Baby Blue
    (`sfz_glob: '**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz'`), `bass.upright`,
    `bass.meatbass_pizz`, or the General MIDI `picked_bass` with no `instrument_backend`.
- **Swagbass clean is the first choice for a rock song.** It is the bass of the maintainer's highest
  reviews (*Carry the One* and *Standing on Shoulders v2*, 9.9 each). `dev/quine_band.py` has its chain
  and a tuning curve fitted to a render. Baby Blue warm has almost no sound above 300 Hz (measured 2026-12-23): use it for a
  soft low part, not for a bass tune.
- **The choir is overused in our tracks** (the maintainer's review of *To Be Superluminal*). Keep voices for a
  hook or a bridge, and write some songs with none.
- **Audition the sound first.** For a new lead, render the same bars on a few candidates, matched in
  loudness, and let Jon choose (Mary-O, 2026-12-17).

## Per game

- **Mary-O** (2026-12-18): in the family of Embedded Theme, Sparse Theme and Castle Crash Override.
  Salamander piano leads; the Emily guitar supports; straight time, no swing or shuffle ("I don't think I
  like the swing either"); no big band. The band is `dev/mary_o_band.py`. The Support Theme's hook is
  Hopscotch (C mixolydian, a 3+3+2 of eighths, the tune off the beat with rests), chosen from three
  candidates; the old arpeggio motto is retired, and the stingers are built from the new hook.
