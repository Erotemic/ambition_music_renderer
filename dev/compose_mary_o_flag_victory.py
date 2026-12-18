"""Mary-O Flag Victory: the course-clear stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_flag_victory.py scores/active/mary_o_flag_victory.music.yaml

Mary-O's band (dev/mary_o_band.py) in the level theme's key and tempo, so the clear sounds like the level
arriving: the hook's first bar (Hopscotch) on the piano over the 3+3+2, the band hitting F, F and G
under a climb, and everything on a held C with the piano on top. A one-shot: it plays once while she
slides down and the tally counts, and ends ringing.

Earlier versions are archived: scores/archive/mary_o_flag_victory_{v1,swing,motto_piano}.music.yaml.
The Support Theme got a new hook on 2026-12-18 and this stinger is rebuilt from it.

132 BPM, 4/4, straight. C mixolydian. 3 bars, 5.5 s.
  1  C     the hook's first bar, the band on the 3+3+2
  2  F G   the climb on the piano over the band's three hits, a snare fill
  3  C     the band's hit, held to the end
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import Band, T, midi, score_text
from score_record import write_score

OUT = Path(sys.argv[1])
band = Band(random.Random(2026121813))
BPM, END_BAR = 132, 4
FORM = [("clear", 1, 4)]
H = F(1, 2)

# ---- The tune: the piano in octaves ----
band.melody(1, [
    [(H, H, "G4"), (1, H, "C5"), (F(3, 2), 1, "E5"), (F(5, 2), H, "D5"), (3, H, "C5"), (F(7, 2), H, "E5")],
    [(0, 1, "A5"), (1, H, "G5"), (F(3, 2), F(3, 2), "A5"), (3, 1, "B5")],
], 88)
band.piano.note(T(3), F(4), [midi("G5"), midi("C6")], 100)

# ---- The band ----
band.stabs(T(1), "C", vel=80)
band.bassline(T(1), "C", vel=88)
band.drums(T(1), 76)
for (beat, length), chord in zip([(F(0), H), (F(3, 2), H), (F(3), H)], ["F", "F", "G"]):
    band.stabs(T(2), chord, [(beat, length)], vel=92, size=4)
    band.stabs(T(2), chord, [(beat, length)], vel=80, clip=band.piano_low, low="E3", high="D4")
band.bassline(T(2), "F", [(0, H, 0), (F(3, 2), H, 0)], 92)
band.bassline(T(2), "G", [(3, H, 0), (F(7, 2), H, 12)], 92)
band.drums(T(2), 78, snares=(1,))
band.fill(T(2), 80)
band.hit(T(3), "C", F(4), 100)
band.lead_guitar.note(T(3), F(4), [midi("G4"), midi("C5")], 86)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_flag_victory", "Mary-O Flag Victory",
    "Course-clear stinger for Mary-O's flagpole: her band (Salamander piano, Emily guitar) in the level "
    "theme's key and tempo; the hook's first bar, a climb over the band's 3+3+2 hits and a held C.",
    ["A one-shot: 3 bars at 132 BPM, 5.5 s; the final chord is held to the end.",
     "The first bar is the support theme's hook (Hopscotch); the climb and the hits are new."],
    2026121813, BPM, "C mixolydian", END_BAR, FORM, {"clear": 0.9}, ["C", "F", "C"], band,
    "compose_mary_o_flag_victory.py", one_shot=True, section_id="mary_o_flag_victory"))
print(f"wrote {OUT}")
