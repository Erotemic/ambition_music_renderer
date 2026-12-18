"""Mary-O: You Died: the death stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_you_died.py scores/active/mary_o_you_died.music.yaml

Mary-O's band (dev/mary_o_band.py): the level theme's motto starts on the piano as if nothing were
wrong, stumbles, and tumbles down C minor with the guitar under it; then the band lands three low hits,
Ab, G7 and a C thud on guitar, bass, piano and kick, the comic landing the cue exists for.

The second version (scores/archive/mary_o_you_died_swing.music.yaml) was the same shape on the swing band;
Jon, 2026-12-18: "rethink the entire big band thing". The first is scores/archive/mary_o_you_died_v1.music.yaml.

The game holds the level for the length of this cue (`replay_level_after_death_s` in
game/ambition_demo_mary_o/assets/data/room_rules.ron: 3.2 s). Two bars of 4/4 at 150 BPM are 3.2 s:
change the tempo or the bars, and change that number.

Times are written on the shuffle grid (2/3 of a beat is the "and") and the band plays them straight
(mary_o_band.straight; Jon, 2026-12-18: "I don't think I like the swing either").

150 BPM, straight eighths, 4/4. C major into C minor. 2 bars, 3.2 s.
  1  C    the motto's run, then the tumble
  2  Cm   Ab, G7, and the thud on three, ringing to the end
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import HAT, KICK, SNARE, Band, T, midi, score_text
from score_record import write_score

FLOOR_TOM = 41
OUT = Path(sys.argv[1])
band = Band(random.Random(2026121804))
BPM, END_BAR = 150, 3
FORM = [("fall", 1, 3)]

# ---- The tune: the motto's run on the piano, a stumble, and the tumble down C minor ----
RUN = [(F(0), F(1, 3), "C5"), (F(1, 3), F(1, 3), "E5"), (F(2, 3), F(1, 3), "G5"), (F(1), F(2, 3), "C6"),
       (F(5, 3), F(1, 3), "B5")]
TUMBLE = [(F(2), F(2, 3), "Ab5"), (F(8, 3), F(1, 3), "G5"), (F(3), F(2, 3), "Eb5"), (F(11, 3), F(1, 3), "C5")]
for at, length, note in RUN:
    p = midi(note)
    band.piano.note(T(1) + at, length * F(9, 10), [p - 12, p], 88 + (6 if at % 1 == 0 else 0))
for at, length, note in TUMBLE:
    p = midi(note)
    band.piano.note(T(1) + at, length * F(9, 10), [p - 12, p], 84)
    band.lead_guitar.note(T(1) + at, length * F(9, 10), p - 12, 80)

# ---- The band ----
for at, vel in ((F(0), 72), (F(2, 3), 54), (F(1), 74), (F(5, 3), 54)):
    band.kit.note(T(1) + at, F(1, 8), HAT, vel)
band.kit.note(T(1), F(1, 8), KICK, 86)
band.kit.note(T(1) + 1, F(1, 8), SNARE, 84)
band.bass.note(T(1), F(2, 3), midi("C2"), 88)
band.bass.note(T(1) + 1, F(1, 2), midi("C3"), 80)
band.bass.note(T(1) + F(5, 3), F(1, 3), midi("G2"), 78)
band.guitar.note(T(1), F(1, 2), [midi("G3"), midi("C4"), midi("E4")], 74)
band.guitar.note(T(1) + F(5, 3), F(1, 4), [midi("G3"), midi("C4"), midi("E4")], 66)
# The floor gives way: the snare trips over the tumble.
for at, vel in ((F(2), 58), (F(8, 3), 50), (F(3), 62), (F(11, 3), 54)):
    band.kit.note(T(1) + at, F(1, 8), SNARE, vel)
# Bar 2: three low hits, bVI, V7, i: the last one held.
HITS = [(F(0), F(1, 2), ["Ab2", "Eb3", "Ab3"], "Ab1", 92),
        (F(1), F(1, 2), ["G2", "D3", "G3"], "G1", 94),
        (F(2), F(2), ["C3", "G3", "C4"], "C2", 104)]
for at, length, power, bass, vel in HITS:
    band.guitar.note(T(2) + at, length, [midi(n) for n in power], vel)
    band.bass.note(T(2) + at, length, midi(bass), vel)
    band.piano_low.note(T(2) + at, length, [midi(power[0]), midi(power[0]) + 12], vel - 10)
    band.kit.note(T(2) + at, F(1, 4), KICK, vel + 4)
band.kit.note(T(2) + 2, F(1, 2), FLOOR_TOM, 104)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_you_died", "Mary-O: You Died",
    "Death stinger for Mary-O: her band starts the level theme's motto on the piano, it tumbles down C minor "
    "with the guitar under it, and the band lands Ab, G7 and a low C thud.",
    ["A one-shot: 2 bars at 150 BPM, 3.2 s; room_rules.ron holds the level for exactly that long.",
     "The run is the support theme's motto; the tumble and the hits are new."],
    2026121804, BPM, "C minor", END_BAR, FORM, {"fall": 0.7}, ["C", "Cm"], band,
    "compose_mary_o_you_died.py", one_shot=True, section_id="mary_o_you_died"))
print(f"wrote {OUT}")
