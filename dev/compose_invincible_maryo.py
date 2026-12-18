"""Invincible Mary-O: the star's music. Writes its MusicIR v3 score:

    python3 dev/compose_invincible_maryo.py scores/active/invincible_maryo.music.yaml

The first version (scores/archive/invincible_maryo_v1.music.yaml) was a
violin over sixteenth-note piano at 208 BPM, a sound of its own. Here it is
Mary-O's band (dev/mary_o_band.py) driven harder, so the star sounds like her
level with the brakes off: up a step to C, at 192 BPM, the synth on a riff
built from the motto's triplet run, the clarinet and sax shouting on two in
the gap the riff leaves, a backbeat under the ride, and a run up into the
loop.

Game music: the star lasts ten seconds (`star_seconds` in
game/ambition_demo_mary_o/assets/data/mary_o_rules.ron), and 8 bars at 192
BPM are ten seconds, so one pass of the loop is one star, and a refreshed
star loops it invisibly (the run in bar 8 leads into bar 1).

192 BPM, swung, 4/4. C major. 8 bars, 10.0 s; the whole file loops.
  1-6  C C F G7 C Am7   the riff, the shout on two
  7-8  Dm7 G7           the horns join the riff, then the run up into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_swing_band import CRASH, SNARE, Band, T, midi, score_text, tones, walk
from score_record import write_score

OUT = Path(sys.argv[1])
band = Band(random.Random(2026121705))
BPM, END_BAR = 192, 9
FORM = [("star", 1, 9)]
PROG = ["C", "C", "F", "G7", "C", "Am7", "Dm7", "G7"]

#: The riff: (beat, length, rung of the chord's ladder from C5): the triplet run up, the top, a turn,
#: a rest on two for the horns' shout, and back up anticipating the next bar.
RIFF = [(F(0), F(1, 3), 0), (F(1, 3), F(1, 3), 1), (F(2, 3), F(1, 3), 2), (F(1), F(2, 3), 3), (F(5, 3), F(1, 3), 2),
        (F(8, 3), F(1, 3), 1), (F(3), F(2, 3), 2), (F(11, 3), F(1, 3), 3)]
#: Bar 8's run up into the loop, on G7.
RUN = ["G4", "A4", "B4", "D5", "F5", "G5", "B5", "C6"]

for n, chord in enumerate(PROG, start=1):
    at = T(n)
    nxt = PROG[n % len(PROG)]
    ladder = tones(chord, "C5", "C6")
    if n < 8:
        for beat, length, rung in RIFF:
            band.lead.note(at + beat, length * F(9, 10), ladder[rung], 92 + (8 if beat % 1 == 0 else 0))
            if n == 7:
                band.clarinet.note(at + beat, length * F(9, 10), ladder[rung], 84)
                band.sax.note(at + beat, length * F(9, 10), ladder[rung] - 12, 80)
    else:
        for k, note in enumerate(RUN):
            band.lead.note(at + F(k, 2) + (F(1, 6) if k % 2 else 0), F(1, 3), midi(note), 92 + 2 * k)
            band.clarinet.note(at + F(k, 2) + (F(1, 6) if k % 2 else 0), F(1, 3), midi(note), 80 + 2 * k)
    # The shout on two, in the riff's gap: clarinet and sax on the chord, trombones under.
    if n < 7:
        top = tones(chord, "E4", "E5")
        band.clarinet.note(at + 2, F(1, 2), top[-1], 98)
        band.sax.note(at + 2, F(1, 2), top[-2] - 12, 92)
        band.bones.note(at + 2, F(1, 2), tones(chord, "Bb2", "F4")[:3], 92)
    # The band driven harder: walking quarters, shout comping, the ride with a backbeat under it.
    walk(band.bass, at, chord, nxt, vel=92)
    band.comp(at, chord, "shout", 76)
    band.ride(at, 84)
    for beat in (1, 3):
        band.kit.note(at + beat, F(1, 8), SNARE, 74)
    if n in (2, 6):
        band.coin_turn(at, chord, ring=F(1, 3))  # it stops at the bar line: the next chord moves
    if n == 8:
        band.push(at, "C", 100, horns=False)
band.kit.note(T(1), F(2), CRASH, 90)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "invincible_maryo", "Invincible-Maryo",
    "Mary-O's star: her band driven harder, up a step to C at 192 BPM. The synth on a riff from the motto's "
    "triplet run, clarinet and sax shouting on two, a backbeat under the ride, a run up into the loop.",
    ["Form: star 1-8, 10.0 s, the length of a star (star_seconds); the whole file loops.",
     "The riff is built from the support theme's motto; every line is new."],
    2026121705, BPM, "C major", END_BAR, FORM, {"star": 0.95}, PROG, band, "compose_invincible_maryo.py"))
print(f"wrote {OUT}")
