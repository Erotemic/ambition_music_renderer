"""Support Theme: Mary-O's level music. Writes its MusicIR v3 score:

    python3 dev/compose_support_theme.py scores/active/support_theme.music.yaml

Third version. The first (scores/archive/support_theme_v1.music.yaml, General MIDI) had one good cell,
the motto: a triplet run up a major triad into swung arpeggios, two bars a phrase, with a reply over IV
and V. The second, a swing band with a synth lead, is now its own radio cue, Support Theme (Swing):
Jon, 2026-12-18, "It sounds cool and all, but it doesn't fit with the rest of the mary-o game ...
Something with electric guitar and salamander piano", "use an emily guitar". The band is in
dev/mary_o_band.py.

Jon, on the first render of this version: "maybe its mostly a salamander piano piece", "I think piano is
the lead". The piano has every tune; the Emily guitar chops the chords and answers it.

Written as game music:

- It loops invisibly: the last bar is the G7 every phrase ends on, with a fill and a push, and bar 1 is
  the piano's riff over the band, so the seam is a cadence in time.
- The hook comes in at bar 3 and is heard three times, each time dressed differently: in octaves over the
  rhythm guitar; one octave lower over the left hand rolling the chords, the reply back up in octaves with
  the guitar under it; in octaves with the left hand on the beat and the organ.
- A bridge with a long-note tune, the guitar answering, the band in half time, is the contrast.
- The piano's top note is D6; crashes only start sections; no figure runs up or down in a gap.

Times are written on the shuffle grid (2/3 of a beat is the "and") and the band plays them straight
(mary_o_band.straight; Jon, 2026-12-18: "I don't think I like the swing either").

140 BPM, straight eighths, 4/4. C major. 34 bars, about 58 s; the whole file loops.
  vamp      1-2    C Am7: the piano's riff in thirds over the band, a fill into the tune
  a         3-10   the motto in octaves; the rhythm guitar chops
  a2       11-18   the motto an octave down over the rolling left hand; the reply in octaves, the guitar under it
  bridge   19-26   F F Dm7 Dm7 G7 G7 C G7: a long-note piano tune, guitar answers, half time then the groove
  a3       27-34   the motto in octaves, the left hand comping, the guitar and organ under it, a fill into the loop
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import CRASH, Band, T, midi, score_text
from score_record import write_score

BPM = 140
OUT = Path(sys.argv[1])
band = Band(random.Random(2026121801))

FORM = [("vamp", 1, 3), ("a", 3, 11), ("a2", 11, 19), ("bridge", 19, 27), ("a3", 27, 35)]
END_BAR = 35
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
MOTTO_CHORDS = ["C", "C", "F", "G7", "C", "Am7", "F", "G7"]
HARMONY = {"vamp": ["C", "Am7"], "a": MOTTO_CHORDS, "a2": MOTTO_CHORDS,
           "bridge": ["F", "F", "Dm7", "Dm7", "G7", "G7", "C", "G7"], "a3": MOTTO_CHORDS}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1

#: The motto, the first version's, in C: four 2-bar phrases of 8 notes a bar; the last is its reply over IV and V.
MOTTO = [
    ["C5", "E5", "G5", "C6", "G5", "E5", "C5", "E5"], ["G5", "E5", "C5", "G4", "C5", "E5", "G5", "C6"],
    ["A5", "F5", "C6", "A5", "F5", "C5", "A4", "C5"], ["B4", "D5", "G5", "B5", "D6", "B5", "G5", "D5"],
    ["G5", "E5", "C5", "E5", "G5", "C6", "G5", "E5"], ["A5", "E5", "C5", "A4", "C5", "E5", "A5", "E5"],
    ["C5", "F5", "A5", "C6", "A5", "F5", "C5", "A4"], ["B4", "D5", "G5", "B5", "D6", "B5", "G5", "D5"],
]
#: Its rhythm: a triplet run in, then eighths, the last note anticipating the next bar...
MID_BAR = [(F(0), F(1, 3)), (F(1, 3), F(1, 3)), (F(2, 3), F(1, 3)), (F(1), F(2, 3)), (F(5, 3), F(1, 3)),
           (F(2), F(2, 3)), (F(8, 3), F(1)), (F(11, 3), F(1, 3))]
#: ...and a phrase's second bar lands its last note on four and holds it.
END_BAR_RHYTHM = MID_BAR[:6] + [(F(8, 3), F(1, 3)), (F(3), F(1))]

#: The bridge tune (the piano plays it an octave up, in octaves): (bar in the bridge, beat, length, note).
BRIDGE = [
    (0, 0, 2, "A4"), (0, 2, 1, "C5"), (0, 3, F(2, 3), "A4"), (0, F(11, 3), F(1, 3), "G4"),
    (1, 0, 2, "F4"),
    (2, 0, 2, "A4"), (2, 2, 1, "F4"), (2, 3, F(2, 3), "G4"), (2, F(11, 3), F(1, 3), "A4"),
    (3, 0, 2, "C5"),
    (4, 0, 2, "B4"), (4, 2, 1, "D5"), (4, 3, F(2, 3), "B4"), (4, F(11, 3), F(1, 3), "A4"),
    (5, 0, 2, "G4"),
    (6, 0, 1, "E4"), (6, 1, 1, "G4"), (6, 2, 2, "C5"),
    (7, 0, 1, "B4"), (7, 1, F(2, 3), "A4"), (7, F(5, 3), F(1, 3), "G4"), (7, 2, 1, "F4"), (7, 3, 1, "D4"),
]
#: The guitar's answers in the bridge's held bars: four eighths up the chord, an octave down.
ANSWERS = {1: ["C5", "D5", "F5", "A5"], 3: ["A4", "C5", "D5", "F5"], 5: ["B4", "D5", "F5", "G5"]}
#: The vamp's riff, the piano in thirds and sixths: (bar in the vamp, beat, length, upper, lower).
VAMP_RIFF = [
    (0, 0, F(2, 3), "G5", "E5"), (0, F(5, 3), F(1, 3), "E5", "C5"), (0, 2, F(2, 3), "G5", "E5"),
    (0, F(8, 3), F(4, 3), "A5", "E5"),
    (1, 1, F(2, 3), "G5", "E5"), (1, F(5, 3), F(1, 3), "E5", "C5"), (1, 2, F(2, 3), "C5", "A4"),
    (1, F(8, 3), F(1, 3), "D5", "B4"),
]


def motto_phrase(clip, bar: int, rows: list[list[str]], vel: int, octave: int = 0, doubled: bool = False):
    """The motto from `bar`; `doubled` adds the octave below (the piano's octaves)."""
    for i, notes in enumerate(rows):
        rhythm = END_BAR_RHYTHM if i % 2 else MID_BAR
        for (at, dur), name in zip(rhythm, notes):
            accent = 10 if at in (0, 1, 2, 3) else (6 if at % 1 == F(2, 3) else 0)
            pitch = midi(name) + octave
            clip.note(T(bar + i) + at, dur * F(9, 10), [pitch - 12, pitch] if doubled else pitch, vel + accent)


# ---- The tunes: all on the piano ------------------------------------------------------------------
motto_phrase(band.piano, START["a"], MOTTO, 80, doubled=True)
motto_phrase(band.piano, START["a2"], MOTTO[:6], 86, octave=-12)
motto_phrase(band.piano, START["a2"] + 6, MOTTO[6:], 84, doubled=True)
motto_phrase(band.lead_guitar, START["a2"] + 6, MOTTO[6:], 68, octave=-12)
motto_phrase(band.piano, START["a3"], MOTTO, 86, doubled=True)

for k, beat, length, high, low in VAMP_RIFF:
    at = T(START["vamp"] + k) + beat
    band.piano.note(at, length * F(9, 10), [midi(low), midi(high)], 84 if beat % 1 == 0 else 76)

for k, beat, length, note in BRIDGE:
    p = midi(note) + 12
    band.piano.note(T(START["bridge"] + k) + beat, F(length) * F(19, 20), [p - 12, p], 86 if beat == 0 else 78)
for k, line in ANSWERS.items():
    for j, note in enumerate(line):
        at = T(START["bridge"] + k) + [F(2), F(8, 3), F(3), F(11, 3)][j]
        length = F(2, 3) if j % 2 == 0 else F(1, 3)
        band.lead_guitar.note(at, length * F(9, 10), midi(note) - 12, 88 + (6 if j % 2 == 0 else 0))

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    at, chord, section = T(n), PROG[n - 1], SECTION[n]
    nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
    k = n - START[section]
    last_of_section = any(b == n + 1 for _, _, b in FORM)
    half = section == "bridge" and k < 4
    # The bass bounces, except in the bridge's half time.
    if half:
        band.half_time_bass(at, chord)
    else:
        band.bounce(at, chord, nxt, 88 if section == "a3" else 84)
    # The kit: the groove; a crash only where a section starts after the vamp.
    band.groove(at, 74 if section == "a3" else 70, open_end=k % 2 == 1 and not half, half=half)
    if k == 0 and section != "vamp":
        band.kit.note(at, F(2), CRASH, 90 if section == "a3" else 82)
    if last_of_section:
        band.fill(at, 74)
    # The chords: the rhythm guitar under the octaves; the left hand rolls them under the lower motto and
    # in the bridge, and comps on the beat in a3.
    if section in ("a", "a3", "vamp"):
        band.chop(at, chord, 76 if section == "a3" else 70)
    if section in ("a2", "bridge"):
        band.roll(at, chord, 60)
    elif section in ("vamp", "a3"):
        band.comp(at, chord, 62)
    if section in ("bridge", "a3") and k % 2 == 0:
        band.pad(at, chord, 50 if section == "a3" else 56, bars=1 if PROG[n] != chord else 2)
    elif section == "bridge" and k % 2 == 1 and PROG[n - 2] != chord:
        band.pad(at, chord, 56)
    # A push into every phrase that is not a section's start (the fill takes those).
    if k % 2 == 1 and not last_of_section:
        band.push(at, nxt, 90, guitar=section in ("a", "a3"))

band.trim(T(END_BAR))

ENERGY = {"vamp": 0.6, "a": 0.7, "a2": 0.72, "bridge": 0.62, "a3": 0.85}
NOTES = [
    "Form: vamp 1-2, a 3-10, a2 11-18, bridge 19-26, a3 27-34; the whole file loops (G7 into the C vamp).",
    "The motto and its reply are the first version's cells; the riff, the bridge and every other part are new.",
    "Jon, 2026-12-18, on the swing version (now support_theme_swing): it does not fit the rest of Mary-O; "
    "electric guitar and Salamander piano; the Emily guitar; then: mostly a Salamander piano piece, the piano is the lead; then: no swing, straight eighths.",
]
score = score_text(
    "support_theme", "Support Theme",
    "Mary-O's level music: a Salamander piano piece in C at 140 BPM, straight eighths. The first version's motto, "
    "a run into arpeggios, on the piano; an Emily electric guitar through a small clean amp "
    "chops the chords and answers it, over a clean electric bass, the Naked Drums kit and a quiet organ.",
    NOTES, 2026121801, BPM, "C major", END_BAR, FORM, ENERGY, PROG, band, "compose_support_theme.py")
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
