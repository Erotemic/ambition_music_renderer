# Game music principles

How Jon wants game cues written. Read this before composing; `agent_composition_workflow.md` is the
process, this is the taste. Each rule gives where it came from.

## A level cue

- **It loops invisibly.** No cold start, no true ending: the last bar hands into bar 1 at the same tempo,
  texture and energy (Broken Transmitter, 2026-07-02). Check the seam with `dev/measure_loop_join.py`. A
  tempo flourish is welcome if it returns to the opening tempo before the seam.
- **The hook comes first and is memorable.** A tune a player can hum after one loop, in the first bars,
  and back with variation (A A' B A''). Jon rated the old Support Theme 6.5: "not iconic" (2026-10-12).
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
- **Growlybass is "only good in very very specific songs"** (2026-12-18). Prefer a clean electric bass
  (`bass.fashion`), the upright or the pizzicato double bass.
- **Audition the sound first.** For a new lead, render the same bars on a few candidates, matched in
  loudness, and let Jon choose (Mary-O, 2026-12-17).

## Per game

- **Mary-O** (2026-12-18): in the family of Embedded Theme, Sparse Theme and Castle Crash Override.
  Salamander piano leads; the Emily guitar supports; straight time, no swing or shuffle ("I don't think I
  like the swing either"); no big band. The band is `dev/mary_o_band.py`. The Support Theme's hook is
  Hopscotch (C mixolydian, a 3+3+2 of eighths, the tune off the beat with rests), chosen from three
  candidates; the old arpeggio motto is retired, and the stingers are built from the new hook.
