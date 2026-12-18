"""Invincible Mary-O: the star's music. Writes its MusicIR v3 score:

    python3 dev/compose_invincible_maryo.py scores/active/invincible_maryo.music.yaml

Jon, 2026-12-18: "for invincible maryo, we might want some of the shredding that happen in castle crash.
That tune can play anywhere in the game, and you should feel very powerful when it plays. It doesn't
always go with support theme."

So it is its own piece, not the level theme sped up: Castle Crash Override's rock rig (the two driven
rhythm guitars panned hard left and right, the Emily lead through the same tube screamer and JCM800,
the Big Rusty kit; their settings and chains are read from that score) with Mary-O's Salamander piano
and clean bass. The piano has the riff for four bars, in octaves, over power chords chugging in eighths;
then the Emily guitar shreds sixteenth-note sweeps up and down each chord while the piano hits the
chords, and a run up the last bar throws it back to the top.

Game music: the star lasts ten seconds (`star_seconds` in game/ambition_demo_mary_o/assets/data/
mary_o_rules.ron), and 8 bars at 192 BPM are ten seconds, so one pass of the loop is one star, and a
refreshed star loops it invisibly. The cadence into the loop is Ab, Bb, C.

Earlier versions are archived: scores/archive/invincible_maryo_{v1,swing,motto_piano}.music.yaml; the
Hopscotch version (the level hook's cell on the band) is in git history.

192 BPM, 4/4, straight. C mixolydian. 8 bars, 10.0 s; the whole file loops.
  1-4  C Bb F G     the piano's riff in octaves over chugging power chords, the lead doubling its top
  5-8  C Bb Ab Bb   the Emily guitar shreds; the piano hits the chords; a run up into bar 1
"""

from __future__ import annotations

import random
import sys
import textwrap
from fractions import Fraction as F
from pathlib import Path

import yaml

from mary_o_band import (CRASH, GROUPS, HAT, INSTRUMENTS, KICK, OPEN_HAT, SNARE, Band, Clip, T, midi, root,
                         score_text, tones)
from score_record import write_score

OUT = Path(sys.argv[1])
REPO = Path(__file__).resolve().parents[1]
CASTLE = yaml.safe_load((REPO / "scores/active/castle_crash_override.music.yaml").read_text())
BPM, END_BAR = 192, 9
FORM = [("star", 1, 9)]
PROG = ["C", "Bb", "F", "G", "C", "Bb", "Ab", "Bb"]
H, Q = F(1, 2), F(1, 4)

rng = random.Random(2026121816)
rhythm_l = Clip(rng, 0.004, 4, midi("E2"), midi("E5"))
rhythm_r = Clip(rng, 0.004, 4, midi("E2"), midi("E5"))
lead = Clip(rng, 0.002, 3, midi("E3"), midi("F6"))
drums = Clip(rng, 0.003, 5, 35, 59)


class StarBand(Band):
    """Mary-O's piano and bass with Castle Crash Override's rock rig."""

    def clips(self) -> dict[str, Clip]:
        return {"piano": self.piano, "bass": self.bass, "rhythm_l": rhythm_l, "rhythm_r": rhythm_r,
                "lead_guitar": lead, "drums": drums}


band = StarBand(rng)


def power(chord: str) -> list[int]:
    """A power chord: the root from E2 up, its fifth and its octave."""
    r = root(chord, "E2")
    return [r, r + 7, r + 12]


#: The riff: (beat, length, semitones from the chord's root): the root, the fifth below, the root, the
#: third held, the second, the fifth above held.
RIFF = [(F(0), H, 0), (H, H, -5), (F(1), H, 0), (F(3, 2), F(1), 4), (F(5, 2), H, 2), (F(3), F(1), 7)]
RIFF_ROOT = {"C": "C5", "Bb": "Bb4", "F": "F4", "G": "G4"}
#: The shred: sixteenths up and down the chord's tones from G4.
SWEEP = [0, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 5, 4, 3, 2, 1]
#: Bar 8's run up into the loop, sixteenths over Bb.
RUN = ["F4", "Bb4", "D5", "F5", "G5", "Bb5", "C6", "D6", "F5", "G5", "Bb5", "C6", "D6", "F6", "D6", "F6"]

for n, chord in enumerate(PROG, start=1):
    at = T(n)
    # ---- The rhythm guitars: eighths, the left steady, the right accenting the 3+3+2 ----
    for k in range(8):
        beat = H * k
        accent = beat in (0, F(3, 2), 3)
        rhythm_l.note(at + beat, H * F(9, 10), power(chord), 100 if accent else 84)
        rhythm_r.note(at + beat, H if accent else H * F(9, 10), power(chord), 104 if accent else 78)
    # ---- The bass: eighths on the root, the octave on the accents ----
    r = root(chord, "E1")
    for k in range(8):
        beat = H * k
        band.bass.note(at + beat, H * F(9, 10), r + (12 if beat in (F(3, 2), 3) else 0), 96 if k % 2 == 0 else 86)
    # ---- The tune ----
    if n <= 4:
        base = midi(RIFF_ROOT[chord])
        for beat, length, step in RIFF:
            p = base + step
            band.piano.note(at + beat, length * F(9, 10), [p - 12, p], 98 + (8 if beat % 1 == 0 else 0))
            lead.note(at + beat, length * F(9, 10), p, 84)
    else:
        rungs = tones(chord, "G4", "F6")
        notes = [midi(x) for x in RUN] if n == 8 else [rungs[min(i, len(rungs) - 1)] for i in SWEEP]
        for k, p in enumerate(notes):
            lead.note(at + Q * k, Q * F(9, 10), p, 100 + (10 if k % 4 == 0 else 0))
        top = root(chord, "C4") + 12
        for beat in (F(0), F(3, 2), F(3)):
            band.piano.note(at + beat, H, [top - 12, top - 5, top], 104)
    # ---- The kit: the kick on the 3+3+2 and the "and" of four, the backbeat, a crash on each half ----
    for k in range(8):
        drums.note(at + H * k, F(1, 8), OPEN_HAT if k == 7 and n % 2 == 0 and n < 8 else HAT, 92 if k % 2 == 0 else 74)
    for b in (0, F(3, 2), 3, F(7, 2)):
        drums.note(at + b, F(1, 8), KICK, 112)
    for b in (1, 3):
        drums.note(at + b, F(1, 8), SNARE, 112)
    if n in (1, 5):
        drums.note(at, F(2), CRASH, 112)
# Bar 8: the snare in sixteenths over beats three and four, into the loop.
for j in range(8):
    drums.note(T(8) + 2 + Q * j, F(1, 16), SNARE, 90 + 3 * j)

band.trim(T(END_BAR))

# ---- The instruments and the mix: Mary-O's piano and bass, Castle Crash's guitars and kit ----
mary = {i["name"]: i for i in yaml.safe_load(textwrap.dedent(INSTRUMENTS))}
castle = {i["name"]: i for i in CASTLE["instruments"]}
players = [
    mary["piano"], mary["bass"],
    {**castle["rhy_l"], "name": "rhythm_l"}, {**castle["rhy_r"], "name": "rhythm_r"},
    {**castle["lead_main"], "name": "lead_guitar"}, {**castle["kit"], "name": "drums"},
]
mary_groups = yaml.safe_load("groups:\n" + GROUPS)["groups"]
castle_groups = CASTLE["processing"]["groups"]
groups = {"piano": mary_groups["piano"], "bass": mary_groups["bass"], "rhythm_l": castle_groups["rhythm_l"],
          "rhythm_r": castle_groups["rhythm_r"], "lead_guitar": castle_groups["lead_guitar"],
          "drums": castle_groups["drums"]}

write_score(OUT, score_text(
    "invincible_maryo", "Invincible-Maryo",
    "Mary-O's star: its own power piece in C mixolydian at 192 BPM on Castle Crash Override's rock rig (two "
    "driven rhythm guitars, the Emily lead through a tube screamer and JCM800, the Big Rusty kit) with her "
    "Salamander piano: the piano's riff over chugging power chords, then the guitar shreds sixteenth sweeps.",
    ["Form: star 1-8, 10.0 s, the length of a star (star_seconds); the whole file loops.",
     "The guitars, the kit and their chains are Castle Crash Override's, read from its score when composed.",
     "Jon, 2026-12-18: some of Castle Crash's shredding; it plays anywhere and should feel very powerful."],
    2026121816, BPM, "C mixolydian", END_BAR, FORM, {"star": 0.95}, PROG, band, "compose_invincible_maryo.py",
    section_id="invincible_maryo",
    instruments=textwrap.indent(yaml.safe_dump(players, sort_keys=False, width=200), "  ").rstrip(),
    groups=textwrap.indent(yaml.safe_dump(groups, sort_keys=False, width=200), "    ").rstrip(),
    layers=(["rhythm_l", "rhythm_r", "bass", "drums"], ["piano", "lead_guitar"])))
print(f"wrote {OUT}")
