"""Invincible Mary-O: the star's music. Writes its MusicIR v3 score:

    python3 dev/compose_invincible_maryo.py scores/active/invincible_maryo.music.yaml

Mary-O's band (dev/mary_o_band.py) driven hard, so the star sounds like her level with the brakes off:
the level's key, at 192 BPM, the piano (the band's lead) on a riff built from the motto's triplet run in
octaves, the rhythm guitar and the piano's left hand stabbing on two in the gap the riff leaves, a fast straight groove with a backbeat, and a run up
into the loop.

The second version (scores/archive/invincible_maryo_swing.music.yaml) was the same shape on the swing
band; Jon, 2026-12-18: "rethink the entire big band thing". The first is
scores/archive/invincible_maryo_v1.music.yaml.

Game music: the star lasts ten seconds (`star_seconds` in game/ambition_demo_mary_o/assets/data/
mary_o_rules.ron), and 8 bars at 192 BPM are ten seconds, so one pass of the loop is one star, and a
refreshed star loops it invisibly (the run in bar 8 leads into bar 1).

Times are written on the shuffle grid (2/3 of a beat is the "and") and the band plays them straight
(mary_o_band.straight; Jon, 2026-12-18: "I don't think I like the swing either").

192 BPM, straight eighths, 4/4. C major. 8 bars, 10.0 s; the whole file loops.
  1-6  C C F G7 C Am7   the riff on the piano, the stab on two
  7-8  Dm7 G7           the Emily guitar joins the riff, then the run up into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import CRASH, Band, T, midi, score_text, tones
from score_record import write_score

OUT = Path(sys.argv[1])
band = Band(random.Random(2026121805))
BPM, END_BAR = 192, 9
FORM = [("star", 1, 9)]
PROG = ["C", "C", "F", "G7", "C", "Am7", "Dm7", "G7"]

#: The riff: (beat, length, rung of the chord's ladder from C4): the triplet run up, the top, a turn,
#: a rest on two for the stab, and back up anticipating the next bar.
RIFF = [(F(0), F(1, 3), 0), (F(1, 3), F(1, 3), 1), (F(2, 3), F(1, 3), 2), (F(1), F(2, 3), 3), (F(5, 3), F(1, 3), 2),
        (F(8, 3), F(1, 3), 1), (F(3), F(2, 3), 2), (F(11, 3), F(1, 3), 3)]
#: Bar 8's run up into the loop, on G7.
RUN = ["G3", "A3", "B3", "D4", "F4", "G4", "B4", "C5"]

for n, chord in enumerate(PROG, start=1):
    at = T(n)
    nxt = PROG[n % len(PROG)]
    ladder = tones(chord, "C4", "C5")
    if n < 8:
        for beat, length, rung in RIFF:
            band.piano.note(at + beat, length * F(9, 10), [ladder[rung], ladder[rung] + 12],
                            90 + (8 if beat % 1 == 0 else 0))
            if n == 7:
                band.lead_guitar.note(at + beat, length * F(9, 10), ladder[rung], 84)
    else:
        for k, note in enumerate(RUN):
            when = at + F(k, 2) + (F(1, 6) if k % 2 else 0)
            band.piano.note(when, F(1, 3), [midi(note), midi(note) + 12], 90 + 2 * k)
            band.lead_guitar.note(when, F(1, 3), midi(note), 80 + 2 * k)
    # The stab on two, in the riff's gap: the piano's left hand and the rhythm guitar on the chord.
    if n < 7:
        band.piano_low.note(at + 2, F(1, 2), tones(chord, "E3", "E4")[:3], 96)
        band.guitar.note(at + 2, F(1, 2), tones(chord, "G3", "E5")[:4], 94)
    # The band driven hard: the bounce, chord chops, the groove.
    band.bounce(at, chord, nxt, 92)
    band.chop(at, chord, 78)
    band.groove(at, 80, open_end=n % 2 == 0)
    if n == 8:
        band.push(at, "C", 100, guitar=False)
band.kit.note(T(1), F(2), CRASH, 90)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "invincible_maryo", "Invincible-Maryo",
    "Mary-O's star: her band driven hard, in C at 192 BPM. The piano in octaves on a riff from the motto's "
    "triplet run, the rhythm guitar and the left hand stabbing on two, straight eighths, a run up into the loop.",
    ["Form: star 1-8, 10.0 s, the length of a star (star_seconds); the whole file loops.",
     "The riff is built from the support theme's motto; every line is new."],
    2026121805, BPM, "C major", END_BAR, FORM, {"star": 0.95}, PROG, band, "compose_invincible_maryo.py",
    section_id="invincible_maryo"))
print(f"wrote {OUT}")
