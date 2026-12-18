"""Mary-O: You Died: the death stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_you_died.py scores/active/mary_o_you_died.music.yaml

Mary-O's band (dev/mary_o_band.py): the level theme's hook (Hopscotch) starts on the piano as if nothing
were wrong, then trips and falls down C minor with the guitar under it; the band lands the 3+3+2 one last
time on Ab and G, and a low C thud on the floor tom.

Earlier versions are archived: scores/archive/mary_o_you_died_{v1,swing,motto_piano}.music.yaml. The
Support Theme got a new hook on 2026-12-18 and this stinger is rebuilt from it.

The game holds the level for the length of this cue (`replay_level_after_death_s` in
game/ambition_demo_mary_o/assets/data/room_rules.ron: 3.2 s). Two bars of 4/4 at 150 BPM are 3.2 s:
change the tempo or the bars, and change that number.

150 BPM, 4/4, straight. C into C minor. 2 bars, 3.2 s.
  1  C    the hook's pickup, then the fall
  2  Cm   Ab and G on the 3+3+2, the thud on the "and" of three, ringing to the end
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
band = Band(random.Random(2026121814))
BPM, END_BAR = 150, 3
FORM = [("fall", 1, 3)]
H = F(1, 2)

# ---- The tune: the hook's opening, a stumble, and the fall ----
band.melody(1, [[(H, H, "G4"), (1, H, "C5"), (F(3, 2), H, "E5")]], 88)
FALL = [(F(2), H, "Eb5"), (F(5, 2), H, "C5"), (F(3), H, "Ab4"), (F(7, 2), H, "G4")]
for at, length, note in FALL:
    p = midi(note)
    band.piano.note(T(1) + at, length * F(9, 10), [p - 12, p], 84 - 2 * int(at))
    band.lead_guitar.note(T(1) + at, length * F(9, 10), p - 12, 78)

# ---- The band ----
band.stabs(T(1), "C", [(F(0), H), (F(3, 2), H)], 76)
band.bassline(T(1), "C", [(0, H, 0), (F(3, 2), H, 0)], 86)
for at, vel in ((F(0), 72), (H, 54), (F(1), 74), (F(3, 2), 54)):
    band.kit.note(T(1) + at, F(1, 8), HAT, vel)
band.kit.note(T(1), F(1, 8), KICK, 86)
band.kit.note(T(1) + 1, F(1, 8), SNARE, 84)
band.kit.note(T(1) + F(3, 2), F(1, 8), KICK, 80)
# The floor gives way: the snare trips over the fall.
for at, vel in ((F(2), 60), (F(5, 2), 54), (F(3), 62), (F(7, 2), 56)):
    band.kit.note(T(1) + at, F(1, 8), SNARE, vel)
# Bar 2: the 3+3+2 one last time: bVI, V, and the thud on i, held.
HITS = [(F(0), F(3, 2), ["Ab2", "Eb3", "Ab3"], "Ab1", 92),
        (F(3, 2), F(1), ["G2", "D3", "G3"], "G1", 94),
        (F(5, 2), F(3, 2), ["C3", "G3", "C4"], "C2", 104)]
for at, length, power, bass, vel in HITS:
    band.guitar.note(T(2) + at, length, [midi(n) for n in power], vel)
    band.bass.note(T(2) + at, length, midi(bass), vel)
    band.piano_low.note(T(2) + at, length, [midi(power[0]), midi(power[0]) + 12], vel - 10)
    band.kit.note(T(2) + at, F(1, 4), KICK, vel + 4)
band.kit.note(T(2) + F(5, 2), F(3, 2), FLOOR_TOM, 104)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_you_died", "Mary-O: You Died",
    "Death stinger for Mary-O: her band starts the level theme's hook on the piano, it falls down C minor "
    "with the guitar under it, and the band lands Ab, G and a low C thud on the hook's 3+3+2.",
    ["A one-shot: 2 bars at 150 BPM, 3.2 s; room_rules.ron holds the level for exactly that long.",
     "The pickup and the 3+3+2 are the support theme's hook (Hopscotch); the fall and the hits are new."],
    2026121814, BPM, "C minor", END_BAR, FORM, {"fall": 0.7}, ["C", "Cm"], band,
    "compose_mary_o_you_died.py", one_shot=True, section_id="mary_o_you_died"))
print(f"wrote {OUT}")
