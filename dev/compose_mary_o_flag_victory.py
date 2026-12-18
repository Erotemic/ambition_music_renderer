"""Mary-O Flag Victory: the course-clear stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_flag_victory.py scores/active/mary_o_flag_victory.music.yaml

Jon, 2026-12-18: like the death cue, it cuts the music, "maybe slightly softer of a cut, but still so the
player knows something has triggered". The game cuts the level music for it (a one-shot track cuts in);
it opens on a short, bright C chord (piano, bass and kick), lighter than the death cue's impact, and a
breath of silence. Then the piano runs the hook's pickup into a climb over the band's hits on F, F and G
(the 3+3+2), and everyone lands on a held C. It plays once while she slides down and the tally counts,
and ends ringing.

Earlier versions are archived: scores/archive/mary_o_flag_victory_{v1,swing,motto_piano}.music.yaml.

132 BPM, 4/4, straight. C mixolydian. 3 bars, 5.5 s.
  1  C     the cut: a bright staccato chord, silence, the hook's pickup
  2  F G   the climb on the piano over the band's three hits, a snare fill
  3  C     the band's hit, held to the end
"""
from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import KICK, SNARE, Band, T, midi, score_text
from score_record import write_score

OUT = Path(sys.argv[1])
band = Band(random.Random(2026121813))
BPM, END_BAR = 132, 4
FORM = [("clear", 1, 4)]
H = F(1, 2)

STAB = F(1, 4)  # staccato: a quarter of a beat


def keys(*names: str) -> list[int]:
    return [midi(n) for n in names]


# ---- The cut: a bright chord from the band, short, then a breath ----
# The cue's loudest moment is the held C at the end, not the cut: every cue is normalised to one peak,
# so the cut sits under the landing, and under the death cue's impact. It is lighter too: the piano, the
# bass and the kick, where the death cue's impact is the whole band.
band.piano.note(T(1), STAB, keys("C4", "G4", "C5", "D5", "E5", "G5"), 92)
band.bass.note(T(1), STAB, midi("C2"), 96)
band.kit.note(T(1), F(1, 8), KICK, 98)

# ---- The tune: the hook's pickup, the climb, the held C, the piano in octaves ----
band.melody(1, [
    [(F(5, 2), H, "G4"), (3, H, "C5"), (F(7, 2), H, "E5")],
    [(0, 1, "A5"), (1, H, "G5"), (F(3, 2), F(3, 2), "A5"), (3, 1, "B5")],
], 88)
band.piano.note(T(3), F(4), [midi("G5"), midi("C6")], 112)
for at in (F(5, 2), F(3), F(7, 2)):
    band.kit.note(T(1) + at, F(1, 8), SNARE, 70 + int(8 * at))

# ---- The band ----
for (beat, length), chord in zip([(F(0), H), (F(3, 2), H), (F(3), H)], ["F", "F", "G"]):
    band.stabs(T(2), chord, [(beat, length)], vel=92, size=4)
    band.stabs(T(2), chord, [(beat, length)], vel=80, clip=band.piano_low, low="E3", high="D4")
band.bassline(T(2), "F", [(0, H, 0), (F(3, 2), H, 0)], 92)
band.bassline(T(2), "G", [(3, H, 0), (F(7, 2), H, 12)], 92)
band.drums(T(2), 78, snares=(1,))
band.fill(T(2), 80)
band.hit(T(3), "C", F(4), 112)
band.lead_guitar.note(T(3), F(4), [midi("G4"), midi("C5")], 86)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_flag_victory", "Mary-O Flag Victory",
    "Course-clear stinger for Mary-O's flagpole: her band (Salamander piano, Emily guitar) in the level "
    "theme's key and tempo; a short bright chord that cuts the level music, the hook's pickup, a climb over the "
    "band's 3+3+2 hits and a held C.",
    ["A one-shot: 3 bars at 132 BPM, 5.5 s; the final chord is held to the end.",
     "The cut is on the first sample: the game cuts the level music for a one-shot track.",
     "The pickup and the 3+3+2 are the support theme's hook (Hopscotch); the cut, the climb and the hits are new."],
    2026121813, BPM, "C mixolydian", END_BAR, FORM, {"clear": 0.9}, ["C", "F", "C"], band,
    "compose_mary_o_flag_victory.py", one_shot=True, section_id="mary_o_flag_victory"))
print(f"wrote {OUT}")
