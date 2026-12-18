"""Mary-O: You Died: the death stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_you_died.py scores/active/mary_o_you_died.music.yaml

The first version (scores/archive/mary_o_you_died_v1.music.yaml, General MIDI)
was a pickup and a tumble down to a low thud. Here it is Mary-O's band
(dev/mary_o_band.py): the level theme's motto starts, as if nothing were
wrong, and falls apart. The synth tumbles down Bb minor with the clarinet
under it, then the band lands three low hits, Gb, F7 and a Bb thud on the
trombones, bass, tenor sax and kick, the comic landing the cue exists for.

The game holds the level for the length of this cue (`replay_level_after_
death_s` in game/ambition_demo_mary_o/assets/data/room_rules.ron: 3.2 s).
Two bars of 4/4 at 150 BPM are 3.2 s: change the tempo or the bars, and
change that number.

150 BPM, swung, 4/4. Bb major into Bb minor. 2 bars, 3.2 s.
  1  Bb   the motto's run, then the tumble
  2  Bbm  Gb, F7, and the thud on three, ringing to the end
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_swing_band import KICK, RIDE, SNARE, Band, T, midi, score_text
from score_record import write_score

FLOOR_TOM = 41
OUT = Path(sys.argv[1])
band = Band(random.Random(2026121704))
BPM, END_BAR = 150, 3
FORM = [("fall", 1, 3)]

# ---- The tune: the motto's run, a stumble, and the tumble down Bb minor ----
RUN = [(F(0), F(1, 3), "Bb4"), (F(1, 3), F(1, 3), "D5"), (F(2, 3), F(1, 3), "F5"), (F(1), F(2, 3), "Bb5"),
       (F(5, 3), F(1, 3), "A5")]
TUMBLE = [(F(2), F(2, 3), "Gb5"), (F(8, 3), F(1, 3), "F5"), (F(3), F(2, 3), "Db5"), (F(11, 3), F(1, 3), "Bb4")]
for at, length, note in RUN:
    band.lead.note(T(1) + at, length * F(9, 10), midi(note), 92 + (6 if at % 1 == 0 else 0))
for at, length, note in TUMBLE:
    band.lead.note(T(1) + at, length * F(9, 10), midi(note), 88)
    band.clarinet.note(T(1) + at, length * F(9, 10), midi(note) - 12, 80)

# ---- The band ----
band.kit.note(T(1), F(1, 8), RIDE, 76)
band.kit.note(T(1) + 1, F(1, 8), RIDE, 80)
band.kit.note(T(1) + F(5, 3), F(1, 8), RIDE, 62)
band.bass.note(T(1), F(4, 5), midi("Bb1"), 88)
band.bass.note(T(1) + 1, F(4, 5), midi("D2"), 84)
band.comp(T(1), "Bb", "charleston", 70)
# The floor gives way: the snare trips over the tumble.
for at, vel in ((F(2), 58), (F(8, 3), 50), (F(3), 62), (F(11, 3), 54)):
    band.kit.note(T(1) + at, F(1, 8), SNARE, vel)
# Bar 2: three low hits, bVI, V7, i: the last one held.
HITS = [(F(0), F(1, 2), ["Gb2", "Db3", "Bb3"], "Gb1", "Bb3", 92),
        (F(1), F(1, 2), ["F2", "C3", "A3"], "F1", "A3", 94),
        (F(2), F(2), ["Bb1", "F2", "Bb2"], "Bb1", "Bb2", 104)]
for at, length, bones, bass, sax, vel in HITS:
    band.bones.note(T(2) + at, length, [midi(n) for n in bones if midi(n) >= midi("E2")], vel)
    band.bass.note(T(2) + at, length, midi(bass) if midi(bass) >= midi("E1") else midi(bass) + 12, vel)
    band.sax.note(T(2) + at, length, midi(sax), vel - 8)
    band.piano.note(T(2) + at, length, [midi(n) + 12 for n in bones], vel - 16)
    band.kit.note(T(2) + at, F(1, 4), KICK, vel + 4)
band.kit.note(T(2) + 2, F(1, 2), FLOOR_TOM, 104)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_you_died", "Mary-O: You Died",
    "Death stinger for Mary-O: her band starts the level theme's motto, the synth tumbles down Bb minor with the "
    "clarinet under it, and the band lands Gb, F7 and a low Bb thud.",
    ["A one-shot: 2 bars at 150 BPM, 3.2 s; room_rules.ron holds the level for exactly that long.",
     "The run is the support theme's motto; the tumble and the hits are new."],
    2026121704, BPM, "Bb minor", END_BAR, FORM, {"fall": 0.7}, ["Bb", "Bbm"], band,
    "compose_mary_o_you_died.py", one_shot=True))
print(f"wrote {OUT}")
