"""Mary-O Flag Victory: the course-clear stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_flag_victory.py scores/active/mary_o_flag_victory.music.yaml

Mary-O's band (dev/mary_o_band.py: Salamander piano, an Emily guitar, Fashionbass, the Naked kit) in the
level theme's key and tempo, so the clear sounds like the level arriving: the theme's motto on the piano,
a climb over guitar hits and a snare fill, and the band on a held C6. A one-shot: it plays once while she
slides down and the tally counts, and ends ringing.

The second version (scores/archive/mary_o_flag_victory_swing.music.yaml) was the same shape on the swing
band; Jon, 2026-12-18: "rethink the entire big band thing". The first is
scores/archive/mary_o_flag_victory_v1.music.yaml.

Times are written on the shuffle grid (2/3 of a beat is the "and") and the band plays them straight
(mary_o_band.straight; Jon, 2026-12-18: "I don't think I like the swing either").

140 BPM, straight eighths, 4/4. C major. 3 bars, 5.1 s.
  1  C      the motto's first bar on the piano, the band in
  2  F G7   the climb on the piano, guitar hits on each chord, the snare fill
  3  C6     the band's hit, held to the end
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import CRASH, KICK, SNARE, Band, T, midi, score_text, tones
from score_record import write_score

OUT = Path(sys.argv[1])
band = Band(random.Random(2026121803))
BPM, END_BAR = 140, 4
FORM = [("clear", 1, 4)]

# ---- The tune: the piano in octaves ----
MOTTO_BAR = [(F(0), F(1, 3), "C5"), (F(1, 3), F(1, 3), "E5"), (F(2, 3), F(1, 3), "G5"), (F(1), F(2, 3), "C6"),
             (F(5, 3), F(1, 3), "G5"), (F(2), F(2, 3), "E5"), (F(8, 3), F(1), "C5"), (F(11, 3), F(1, 3), "E5")]
CLIMB = [(F(0), F(1, 3), "F5"), (F(1, 3), F(1, 3), "A5"), (F(2, 3), F(1, 3), "C6"), (F(1), F(2, 3), "D6"),
         (F(5, 3), F(1, 3), "C6"), (F(2), F(1, 3), "G5"), (F(7, 3), F(1, 3), "B5"), (F(8, 3), F(1, 3), "D6"),
         (F(3), F(1), "B5")]
for bar, line in ((1, MOTTO_BAR), (2, CLIMB)):
    for at, length, note in line:
        p = midi(note)
        band.piano.note(T(bar) + at, length * F(9, 10), [p - 12, p], 86 + (8 if at % 1 == 0 else 0))
band.piano.note(T(3), F(3), [midi("C5"), midi("E5"), midi("G5"), midi("C6")], 100)

# ---- The band ----
band.groove(T(1), 74)
band.bounce(T(1), "C", "F", 86)
band.chop(T(1), "C", 74)
band.push(T(1), "F", 92)
# Bar 2: F for two beats, G7 for two; the guitar hits each, the bass climbs, the snare fills.
for half, chord in ((0, "F"), (2, "G7")):
    at = T(2) + half
    band.guitar.note(at, F(1, 2), tones(chord, "G3", "E5")[:4], 92)
    band.piano_low.note(at, F(1, 2), tones(chord, "C3", "B3")[:3], 78)
for beat, note in enumerate(["F2", "A2", "G2", "B2"]):
    band.bass.note(T(2) + beat, F(4, 5), midi(note), 92)
for beat in range(2):
    band.kit.note(T(2) + beat, F(1, 8), 42, 80)
    band.kit.note(T(2) + beat, F(1, 8), KICK if beat == 0 else SNARE, 88)
band.fill(T(2), 76)
# Bar 3: everyone on the C6, held.
band.guitar.note(T(3), F(3), [midi("C3"), midi("G3"), midi("C4"), midi("E4"), midi("A4")], 100)
band.lead_guitar.note(T(3), F(3), [midi("G4"), midi("C5")], 88)
band.piano_low.note(T(3), F(3), [midi("C2"), midi("C3"), midi("G3")], 92)
band.bass.note(T(3), F(3), midi("C2"), 104)
band.kit.note(T(3), F(3), CRASH, 104)
band.kit.note(T(3), F(1, 2), KICK, 110)
band.kit.note(T(3), F(1, 8), SNARE, 100)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_flag_victory", "Mary-O Flag Victory",
    "Course-clear stinger for Mary-O's flagpole: her band (Salamander piano, Emily guitar) in the level "
    "theme's key and tempo; the motto, a climb over guitar hits, a snare fill and the band on a held C6.",
    ["A one-shot: 3 bars at 140 BPM, 5.1 s; the final chord is held to the end.",
     "The first bar is the support theme's motto; the climb and the hits are new."],
    2026121803, BPM, "C major", END_BAR, FORM, {"clear": 0.9}, ["C", "F", "C6"], band,
    "compose_mary_o_flag_victory.py", one_shot=True, section_id="mary_o_flag_victory"))
print(f"wrote {OUT}")
