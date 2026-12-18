"""Invincible Mary-O: the star's music. Writes its MusicIR v3 score:

    python3 dev/compose_invincible_maryo.py scores/active/invincible_maryo.music.yaml

Mary-O's band (dev/mary_o_band.py) driven hard, so the star sounds like her level with the brakes off:
the level's key and chords at 192 BPM, the piano in octaves on a riff made of the hook's first cell
(Hopscotch: up a fourth, a third, back down a step) moved onto each chord, the band on the 3+3+2 with
the guitar and the piano's left hand stabbing four in the gap the riff leaves, and the Emily guitar
doubling the riff in the second half.

Earlier versions are archived: scores/archive/invincible_maryo_{v1,swing,motto_piano}.music.yaml. The
Support Theme got a new hook on 2026-12-18 and this cue is rebuilt from it.

Game music: the star lasts ten seconds (`star_seconds` in game/ambition_demo_mary_o/assets/data/
mary_o_rules.ron), and 8 bars at 192 BPM are ten seconds, so one pass of the loop is one star, and a
refreshed star loops it invisibly (bar 8 is the hook's G, with a fill, into bar 1's C).

192 BPM, 4/4, straight. C mixolydian. 8 bars, 10.0 s; the whole file loops.
  1-4  C Bb C F   the riff on the piano, the stab on four
  5-8  C Bb F G   the Emily guitar joins the riff an octave down; a fill into the loop
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_band import Band, T, midi, score_text, tones
from score_record import write_score

OUT = Path(sys.argv[1])
band = Band(random.Random(2026121815))
BPM, END_BAR = 192, 9
FORM = [("star", 1, 9)]
PROG = ["C", "Bb", "C", "F", "C", "Bb", "F", "G"]
H = F(1, 2)

#: The riff: (beat, length, semitones from the chord's root): the hook's first cell (G C E D C over C),
#: its long note on the "and" of two, then a rest on four for the stab.
RIFF = [(F(0), H, -5), (H, H, 0), (F(1), H, 4), (F(3, 2), F(1), 2), (F(5, 2), H, 0)]
#: The root each bar's riff hangs from, so it stays between F4 and A5.
ROOTS = {"C": "C5", "Bb": "Bb4", "F": "F5", "G": "G5"}

for n, chord in enumerate(PROG, start=1):
    at = T(n)
    r = midi(ROOTS[chord])
    for beat, length, step in RIFF:
        p = r + step
        band.piano.note(at + beat, length * F(9, 10), [p - 12, p], 90 + (8 if beat % 1 == 0 else 0))
        if n >= 5:
            band.lead_guitar.note(at + beat, length * F(9, 10), p - 12, 80)
    # The stab on four, in the riff's gap: the piano's left hand and the rhythm guitar.
    band.piano_low.note(at + 3, H, tones(chord, "E3", "E4")[:3], 94)
    band.guitar.note(at + 3, H, tones(chord, "G3", "E5")[:4], 92)
    band.stabs(at, chord, [(F(0), H), (F(3, 2), H)], 76)
    band.bassline(at, chord, vel=92)
    band.drums(at, 80, open_last=n % 2 == 0 and n < 8, crash=n == 1)
band.fill(T(8), 82)

band.trim(T(END_BAR))
write_score(OUT, score_text(
    "invincible_maryo", "Invincible-Maryo",
    "Mary-O's star: her band driven hard, in C mixolydian at 192 BPM. The piano in octaves on a riff from the "
    "level theme's hook moved onto each chord, the band on the hook's 3+3+2, a stab on four, straight eighths.",
    ["Form: star 1-8, 10.0 s, the length of a star (star_seconds); the whole file loops.",
     "The riff is the support theme's hook's first cell (Hopscotch); every line is new."],
    2026121815, BPM, "C mixolydian", END_BAR, FORM, {"star": 0.95}, PROG, band, "compose_invincible_maryo.py",
    section_id="invincible_maryo"))
print(f"wrote {OUT}")
