"""Support Theme: Mary-O's level music. Writes its MusicIR v3 score:

    python3 dev/compose_support_theme.py scores/active/support_theme.music.yaml

Fourth version, a new composition. The first three (scores/archive/support_theme_v1.music.yaml, the
swing band now its own radio cue support_theme_swing, and scores/archive/support_theme_motto_piano.music.yaml)
all kept the first version's motto, an arpeggio pattern with the same eight-note rhythm every bar, so
every rewrite "still sounds like it". Jon, 2026-12-18: he wants Mary-O's music cohesive with Castle
Crash Override, Embedded Theme and Sparse Theme, and Support Theme "has always been less cohesive ...
maybe the composition itself needs to be revisited". Those three are built on a riff with rests and a
rhythm of its own; this one is too. Of three candidate hooks he picked Hopscotch ("I think I like
a_hopscotch"; untracked/maryo_hook_candidates/).

The hook: C mixolydian (the B flat), everything on a 3+3+2 of eighths (hits on one, the "and" of two,
and four). The tune starts off the beat and leaves the end of most bars open. The band
(dev/mary_o_band.py) is the Salamander piano on every tune, in octaves, and an Emily guitar on the
chords, over Fashionbass, the Naked kit and a quiet organ. Straight eighths: no swing.

Written as game music:

- It loops invisibly: bar 34 is the G every hook ends on, with a snare fill, and bar 1 is the riff.
- The hook comes in at bar 3 (under four seconds) and is heard three times, dressed differently: over the
  guitar's stabs; with a closed ending, the guitar answering in its gaps and the ride; and with the piano's
  left hand added, the guitar doubling its second half an octave down. Variation is in the arrangement;
  the energy stays level, with no build or climactic return (docs/game_music_principles.md).
- The bridge is a second tune over the same groove, not a change of feel: the hook's shape moved onto F,
  B flat, A minor and G, a step higher, with the Emily guitar holding a slow countermelody under it and
  the ride on the cymbal. Jon, 2026-12-18, on a first bridge in half time: "it feels like it changes
  tempo too much". The groove never stops, so no part of the loop sounds like an event.
- The tune's top note is A5 in the hook, C6 in the bridge; crashes only start sections; no figure runs
  up or down in a gap.

132 BPM, 4/4, straight. C mixolydian. 34 bars, about 62 s; the whole file loops.
  intro   1-2   C Bb: the riff, the guitar answering
  a       3-10  C Bb C F C Bb F G: the hook
  a2     11-18  the hook, closing on C; the guitar answers in its gaps; the ride
  bridge 19-26  F F Bb Bb Am Dm G G: a second tune, the guitar's countermelody, the ride
  a3     27-34  the hook, full band; a fill into the loop
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import HAT, RIDE, Band, T, midi, score_text
from score_record import write_score

BPM = 132
OUT = Path(sys.argv[1])
band = Band(random.Random(2026121811))

FORM = [("intro", 1, 3), ("a", 3, 11), ("a2", 11, 19), ("bridge", 19, 27), ("a3", 27, 35)]
END_BAR = 35
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
HOOK_CHORDS = ["C", "Bb", "C", "F", "C", "Bb", "F", "G"]
HARMONY = {"intro": ["C", "Bb"], "a": HOOK_CHORDS, "a2": HOOK_CHORDS[:7] + ["C"],
           "bridge": ["F", "F", "Bb", "Bb", "Am", "Dm", "G", "G"], "a3": HOOK_CHORDS}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
H = F(1, 2)

#: The hook: one row per bar of (beat, length, note); the piano plays it in octaves.
HOOK = [
    [(H, H, "G4"), (1, H, "C5"), (F(3, 2), 1, "E5"), (F(5, 2), H, "D5"), (3, H, "C5")],
    [(0, H, "D5"), (1, H, "Bb4"), (F(3, 2), F(3, 2), "C5")],
    [(H, H, "G4"), (1, H, "C5"), (F(3, 2), 1, "E5"), (F(5, 2), H, "G5"), (3, H, "A5"), (F(7, 2), H, "G5")],
    [(0, F(3, 2), "F5"), (F(5, 2), H, "G5"), (3, 1, "C5")],
    [(H, H, "G4"), (1, H, "C5"), (F(3, 2), 1, "E5"), (F(5, 2), H, "D5"), (3, H, "C5")],
    [(0, H, "F5"), (H, H, "D5"), (1, H, "Bb4"), (F(3, 2), 1, "D5"), (F(5, 2), H, "F5"), (3, 1, "G5")],
    [(0, F(3, 2), "A5"), (F(3, 2), H, "G5"), (2, H, "F5"), (F(5, 2), H, "E5"), (3, 1, "D5")],
    [(0, F(3, 2), "D5"), (F(3, 2), H, "B4"), (2, 1, "G4")],
]
#: a2's last bar closes on C instead.
HOOK_CLOSED = HOOK[:7] + [[(0, F(3, 2), "E5"), (F(3, 2), H, "D5"), (2, 2, "C5")]]
#: The bridge: the hook's shape (up a fourth, a third, down a step) moved onto each chord, a step higher.
BRIDGE = [
    [(H, H, "C5"), (1, H, "F5"), (F(3, 2), 1, "A5"), (F(5, 2), H, "G5"), (3, H, "F5")],
    [(0, H, "G5"), (1, H, "C5"), (F(3, 2), F(3, 2), "F5")],
    [(H, H, "D5"), (1, H, "F5"), (F(3, 2), 1, "Bb5"), (F(5, 2), H, "A5"), (3, H, "F5"), (F(7, 2), H, "D5")],
    [(0, F(3, 2), "F5"), (F(5, 2), H, "D5"), (3, 1, "F5")],
    [(H, H, "E5"), (1, H, "A5"), (F(3, 2), 1, "C6"), (F(5, 2), H, "B5"), (3, H, "A5")],
    [(0, H, "F5"), (1, H, "D5"), (F(3, 2), F(3, 2), "A5")],
    [(0, F(3, 2), "B5"), (F(3, 2), H, "A5"), (2, H, "G5"), (F(5, 2), H, "F5"), (3, 1, "D5")],
    [(0, F(3, 2), "D5"), (F(3, 2), H, "B4"), (2, 1, "G4")],
]
#: The guitar's countermelody under it: (bar in the bridge, beat, length, note), long chord tones.
COUNTER = [(0, 0, 4, "A3"), (1, 0, 2, "C4"), (1, 2, 2, "A3"), (2, 0, 4, "Bb3"), (3, 0, 2, "D4"), (3, 2, 2, "F4"),
           (4, 0, 4, "E4"), (5, 0, 4, "F4"), (6, 0, 4, "D4"), (7, 0, 2, "B3"), (7, 2, 2, "D4")]
#: a2's answers, in the hook's gaps: (bar in the hook, beat, dyad), each played twice in eighths.
ANSWERS = [(1, 3, ["D4", "F4"]), (3, F(3, 2), ["F4", "A4"]), (5, 3, None)]

# ---- The tunes: all on the piano --------------------------------------------------------------------
band.melody(START["a"], HOOK, 82)
band.melody(START["a2"], HOOK_CLOSED, 84)
band.melody(START["a3"], HOOK, 84)
band.melody(START["a3"] + 4, HOOK[4:], 70, octave=-12, doubled=False, clip=band.lead_guitar)
band.melody(START["bridge"], BRIDGE, 80)
for k, beat, length, note in COUNTER:
    band.lead_guitar.note(T(START["bridge"] + k) + beat, F(length) - F(1, 8), midi(note), 66)
# The intro: the riff alone, the guitar answering its own stabs.
for n, dyad in ((1, ["E4", "G4"]), (2, ["D4", "F4"])):
    band.lead_guitar.note(T(n) + F(5, 2), H, [midi(x) for x in dyad], 80)
for k, beat, dyad in ANSWERS:
    if dyad:
        for j in range(2):
            band.lead_guitar.note(T(START["a2"] + k) + beat + H * j, H * F(9, 10), [midi(x) for x in dyad], 78 - 4 * j)

# ---- The band ----------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    at, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    last_of_section = any(b == n + 1 for _, _, b in FORM)
    vel = {"intro": 72, "a": 74, "a2": 74, "bridge": 72, "a3": 76}[section]
    band.stabs(at, chord, vel=vel + 2)
    if section == "a3":
        band.stabs(at, chord, vel=vel - 10, clip=band.piano_low, low="E3", high="D4")
    band.bassline(at, chord, vel=88 if section == "a3" else 86)
    band.drums(at, vel, open_last=k % 2 == 1 and not last_of_section, crash=k == 0 and section != "intro",
               cymbal=RIDE if section in ("a2", "bridge") else HAT)
    if last_of_section and section != "intro":
        band.fill(at, vel)
    # The organ: a held chord in every other bar of a; under all of a2, the bridge and a3.
    if (section == "a" and k in (2, 6)) or (section in ("a2", "a3", "bridge") and k % 2 == 0):
        band.pad(at, chord, 46 if section == "a" else 50, bars=2 if PROG[n] == chord else 1)
    elif section in ("a2", "a3") and k % 2 == 1 and PROG[n - 2] != chord:
        band.pad(at, chord, 50)

band.trim(T(END_BAR))

ENERGY = {"intro": 0.65, "a": 0.72, "a2": 0.74, "bridge": 0.72, "a3": 0.78}
NOTES = [
    "Form: intro 1-2, a 3-10, a2 11-18, bridge 19-26, a3 27-34; the whole file loops (G into the C riff).",
    "A new composition (2026-12-18): the hook Hopscotch, picked by Jon from three candidates; the first "
    "version's motto is retired (scores/archive/support_theme_motto_piano.music.yaml).",
    "Jon, 2026-12-18: cohesive with Castle Crash Override, Embedded Theme and Sparse Theme; Salamander piano "
    "leads, the Emily guitar supports; no big band, no swing.",
]
score = score_text(
    "support_theme", "Support Theme",
    "Mary-O's level music: the hook Hopscotch in C mixolydian at 132 BPM, straight eighths, everything on a "
    "3+3+2. The Salamander piano plays every tune in octaves; an Emily electric guitar through a small clean "
    "amp stabs the chords and answers it, over a clean electric bass, the Naked Drums kit and a quiet organ.",
    NOTES, 2026121811, BPM, "C mixolydian", END_BAR, FORM, ENERGY, PROG, band, "compose_support_theme.py")
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
