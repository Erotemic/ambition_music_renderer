"""Mary-O Flag Victory: the course-clear stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_flag_victory.py scores/active/mary_o_flag_victory.music.yaml

The first version (scores/archive/mary_o_flag_victory_v1.music.yaml, General
MIDI) was a square-wave climb and a G major finish. Here it is Mary-O's band
(dev/mary_o_band.py), in the level theme's key and tempo, so the clear sounds
like the level arriving: the theme's motto, a climb in the synth over
clarinet and sax hits, a snare fill, and the whole band on a Bb6 with the
coin turn ringing. A one-shot: it plays once while she slides down and the
tally counts, and ends ringing.

144 BPM, swung, 4/4. Bb major. 3 bars, 5.0 s.
  1  Bb      the motto's first bar on the synth
  2  Eb F7   the climb, clarinet and sax hits on each chord, the snare fill
  3  Bb6     the band's hit and the coin turn, held to the end
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_swing_band import CRASH, KICK, SNARE, Band, T, midi, score_text, tones
from score_record import write_score

OUT = Path(sys.argv[1])
band = Band(random.Random(2026121703))
BPM, END_BAR = 144, 4
FORM = [("clear", 1, 4)]

# ---- The tune ----
MOTTO_BAR = [(F(0), F(1, 3), "Bb4"), (F(1, 3), F(1, 3), "D5"), (F(2, 3), F(1, 3), "F5"), (F(1), F(2, 3), "Bb5"),
             (F(5, 3), F(1, 3), "F5"), (F(2), F(2, 3), "D5"), (F(8, 3), F(1), "Bb4"), (F(11, 3), F(1, 3), "D5")]
CLIMB = [(F(0), F(1, 3), "Eb5"), (F(1, 3), F(1, 3), "G5"), (F(2, 3), F(1, 3), "Bb5"), (F(1), F(2, 3), "C6"),
         (F(5, 3), F(1, 3), "Bb5"), (F(2), F(1, 3), "F5"), (F(7, 3), F(1, 3), "A5"), (F(8, 3), F(1, 3), "C6"),
         (F(3), F(1), "A5")]
for bar, line in ((1, MOTTO_BAR), (2, CLIMB)):
    for at, length, note in line:
        band.lead.note(T(bar) + at, length * F(9, 10), midi(note), 90 + (8 if at % 1 == 0 else 0))
band.lead.note(T(3), F(3), midi("Bb5"), 104)

# ---- The band ----
band.ride(T(1), 78)
for beat, note in enumerate(["Bb1", "D2", "F2", "D2"]):
    band.bass.note(T(1) + beat, F(4, 5), midi(note), 88)
band.comp(T(1), "Bb", "charleston", 72)
band.push(T(1), "Eb", 92)
# Bar 2: Eb for two beats, F7 for two; the horns hit each, the bass walks up, the snare fills.
for half, chord in ((0, "Eb"), (2, "F7")):
    at = T(2) + half
    top = tones(chord, "F4", "F5")
    band.clarinet.note(at, F(1, 2), top[-1], 96)
    band.sax.note(at, F(1, 2), top[-2] - 12, 90)
    band.bones.note(at, F(1, 2), tones(chord, "Bb2", "F4")[:3], 94)
    voicing = tones(chord, "F3", "E4")[:4]
    band.piano.note(at, F(1, 2), voicing, 80)
for beat, note in enumerate(["Eb2", "G2", "F2", "A2"]):
    band.bass.note(T(2) + beat, F(4, 5), midi(note), 92)
for beat in range(2):
    band.kit.note(T(2) + beat, F(1, 8), 51, 80)
band.fill(T(2), 76)
# Bar 3: everyone on the Bb6, held; the coin turn rings over it.
band.clarinet.note(T(3), F(3), midi("F5"), 100)
band.sax.note(T(3), F(3), midi("D4"), 94)
band.bones.note(T(3), F(3), [midi("Bb2"), midi("F3"), midi("D4")], 104)
band.piano.note(T(3), F(3), [midi("D3"), midi("G3"), midi("Bb3"), midi("D4")], 92)
band.piano.note(T(3), F(3), midi("Bb2"), 90)
band.bass.note(T(3), F(3), midi("Bb1"), 104)
band.kit.note(T(3), F(3), CRASH, 104)
band.kit.note(T(3), F(1, 2), KICK, 110)
band.kit.note(T(3), F(1, 8), SNARE, 100)
for k, note in enumerate(["D6", "F6", "Bb6"]):
    band.xylophone.note(T(3) + 1 + F(k, 3), F(1, 3) if k < 2 else F(2), midi(note), 82 + 4 * k)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_flag_victory", "Mary-O Flag Victory",
    "Course-clear stinger for Mary-O's flagpole: her band in the level theme's key and tempo, the motto, a "
    "climb over horn hits, a snare fill and the whole band on a Bb6 with the coin turn.",
    ["A one-shot: 3 bars at 144 BPM, 5.0 s; the final chord is held to the end.",
     "The first bar is the support theme's motto; the climb and the hits are new."],
    2026121703, BPM, "Bb major", END_BAR, FORM, {"clear": 0.9}, ["Bb", "Eb", "Bb6"], band,
    "compose_mary_o_flag_victory.py", one_shot=True))
print(f"wrote {OUT}")
