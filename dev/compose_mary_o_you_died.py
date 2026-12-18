"""Mary-O: You Died: the death stinger. Writes its MusicIR v3 score:

    python3 dev/compose_mary_o_you_died.py scores/active/mary_o_you_died.music.yaml

Jon, 2026-12-18: "the death music should have an immediate loud chord that stops the other music to
indicate death happens. It shouldn't be a smooth transition to death ... the current music just breaks
and the death music plays, with a Staccato ... the initial chord to feel like an impact like 'oh no'."

So it opens on the impact: the whole band, as loud as it plays, a short diminished chord over a low C,
then a silence. The game cuts the level music for it (a one-shot track cuts in: STING_CUT_SECONDS in
crates/ambition_platformer2d_audio/src/music/intent.rs). After the silence the piano sinks down three
half steps alone, and the band lands the level theme's 3+3+2 one last time on Ab and G, and a low C thud.

Earlier versions are archived: scores/archive/mary_o_you_died_{v1,swing,motto_piano}.music.yaml.

The game holds the level for the length of this cue (`replay_level_after_death_s` in
game/ambition_demo_mary_o/assets/data/room_rules.ron: 3.2 s). Two bars of 4/4 at 150 BPM are 3.2 s:
change the tempo or the bars, and change that number.

150 BPM, 4/4, straight. C minor. 2 bars, 3.2 s.
  1  C dim   the impact on one, staccato; silence; the piano sinks Eb, D, Db
  2  Cm      Ab and G on the 3+3+2, the thud on the "and" of three, ringing to the end
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import KICK, SNARE, Band, T, midi, score_text
from score_record import write_score

FLOOR_TOM = 41
OUT = Path(sys.argv[1])
band = Band(random.Random(2026121814))
BPM, END_BAR = 150, 3
FORM = [("fall", 1, 3)]
H = F(1, 2)
STAB = F(1, 4)  # staccato: a quarter of a beat, 0.1 s


def keys(*names: str) -> list[int]:
    return [midi(n) for n in names]


# ---- The impact: everyone at once, short, then nothing ----
band.piano.note(T(1), STAB, keys("C4", "Gb4", "A4", "C5", "Eb5", "Gb5"), 124)
band.piano_low.note(T(1), STAB, keys("C2", "C3", "Gb3"), 124)
band.guitar.note(T(1), STAB, keys("C3", "Gb3", "C4", "Eb4", "A4"), 124)
band.lead_guitar.note(T(1), STAB, keys("Gb4", "C5"), 116)
band.bass.note(T(1), STAB, midi("C2"), 124)
for drum in (KICK, SNARE, FLOOR_TOM):
    band.kit.note(T(1), F(1, 8), drum, 124)

# ---- The piano sinks, alone ----
for at, note in ((F(1), "Eb5"), (F(2), "D5"), (F(3), "Db5")):
    p = midi(note)
    band.piano.note(T(1) + at, F(3, 4), [p - 12, p], 80 - 4 * int(at))
    band.lead_guitar.note(T(1) + at, F(3, 4), p - 12, 70)

# ---- Bar 2: the 3+3+2 one last time: bVI, V, and the thud on i, held ----
HITS = [(F(0), F(3, 2), ["Ab2", "Eb3", "Ab3"], "Ab1", "C5", 92),
        (F(3, 2), F(1), ["G2", "D3", "G3"], "G1", "B4", 94),
        (F(5, 2), F(3, 2), ["C3", "G3", "C4"], "C2", "C5", 104)]
for at, length, power, bass, top, vel in HITS:
    band.guitar.note(T(2) + at, length, keys(*power), vel)
    band.bass.note(T(2) + at, length, midi(bass), vel)
    band.piano_low.note(T(2) + at, length, [midi(power[0]), midi(power[0]) + 12], vel - 10)
    band.piano.note(T(2) + at, length, [midi(top) - 12, midi(top)], vel - 8)
    band.kit.note(T(2) + at, F(1, 4), KICK, vel + 4)
band.kit.note(T(2) + F(5, 2), F(3, 2), FLOOR_TOM, 104)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "mary_o_you_died", "Mary-O: You Died",
    "Death stinger for Mary-O: it cuts the level music with a loud, short diminished chord from the whole band, "
    "a silence, the piano sinking alone, and the level theme's 3+3+2 one last time on Ab, G and a low C thud.",
    ["A one-shot: 2 bars at 150 BPM, 3.2 s; room_rules.ron holds the level for exactly that long.",
     "The impact is on the first sample: the game cuts the level music for a one-shot track.",
     "The 3+3+2 is the support theme's hook (Hopscotch); the impact, the fall and the hits are new."],
    2026121814, BPM, "C minor", END_BAR, FORM, {"fall": 0.7}, ["Cdim", "Cm"], band,
    "compose_mary_o_you_died.py", one_shot=True, section_id="mary_o_you_died"))
print(f"wrote {OUT}")
