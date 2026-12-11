"""Checkout Is Never: a slow foxtrot for the haunted floors of Hylbert's
Hotel. Writes its MusicIR v3 score:

    python3 dev/compose_hylbert_checkout_is_never.py scores/active/hylbert_checkout_is_never.music.yaml

The guests of the haunted wing walk the corridor to its end and back, and
never check out. This is the wing's ballroom band (hylbert_haunted_wing)
after midnight: a slow foxtrot in F minor, a tenor sax with the tune, the
theremin, a vibraphone, stride piano, upright bass and brushes.

Every eight-bar phrase is a palindrome: its last four bars are its first four
played backwards, note for note, and its chords read the same both ways, so
the backward half fits its harmony exactly. A phrase ends on the note it
began with. At each phrase's turn the brushes roll up into a soft cymbal,
whose ring dies away as the roll grew: the corridor's far end. The form is a
palindrome as well: sax, theremin, vibraphone, theremin, sax.
Every melody is original.

88 BPM, 4/4, swung eighths. F minor. 40 bars, about 1:49.
  walk      1-8    the tenor sax
  hall      9-16   the theremin
  far_end  17-24   the vibraphone; the sax holds the chords' guide tones
  hall2    25-32   the theremin, the sax beneath it
  back     33-40   the tenor sax, the theremin an octave above; into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import (CRASH, KIT, OLD_ROOM, RIDE, SNARE, T, VIBRAPHONE, Clip, brushes, chain, form_yaml, library,
                          midi, nearest_tone, part, root, sfz_file, stride, surge, swing, theremin_note, walk)
from score_record import write_score

BPM = 88
OUT = Path(sys.argv[1])
rng = random.Random(1934)

FORM = [("walk", 1, 9), ("hall", 9, 17), ("far_end", 17, 25), ("hall2", 25, 33), ("back", 33, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}


def mirror(half: list) -> list:
    """Four bars and then the same four backwards: each bar's notes reversed in time, the bars in reverse order."""
    back = [[(4 - pos - dur, dur, note) for pos, dur, note in reversed(bar)] for bar in reversed(half)]
    return half + back


def palindrome(chords: list[str]) -> list[str]:
    return chords + chords[::-1]


WALK_PROG = palindrome(["Fm", "Db7", "Bbm6", "C7"])
HALL_PROG = palindrome(["Fm", "Bbm", "Eb7", "Ab"])
FAR_PROG = palindrome(["Db", "C7", "Fm", "Eb7"])
PROG = WALK_PROG + HALL_PROG + FAR_PROG + HALL_PROG + WALK_PROG
assert len(PROG) == END_BAR - 1 and PROG == PROG[::-1]

#: The tenor's tune: four bars, then the same four backwards.
WALK = mirror([
    [(0, 1, "F4"), (1, 0.5, "Ab4"), (1.5, 0.5, "G4"), (2, 1.5, "F4"), (3.5, 0.5, "C4")],
    [(0, 2, "Ab4"), (2, 0.5, "F4"), (2.5, 0.5, "Db4"), (3, 1, "B3")],
    [(0, 1, "Bb3"), (1, 0.5, "Db4"), (1.5, 0.5, "F4"), (2, 1.5, "G4"), (3.5, 0.5, "F4")],
    [(0, 1, "E4"), (1, 1, "Db4"), (2, 2, "C4")],
])
#: The theremin's tune.
HALL = mirror([
    [(0, 2, "C5"), (2, 2, "Ab4")],
    [(0, 3, "Db5"), (3, 1, "F5")],
    [(0, 2, "Db5"), (2, 2, "G4")],
    [(0, 1, "C5"), (1, 3, "Eb5")],
])
#: The vibraphone at the far end.
FAR = mirror([
    [(0, 1, "F5"), (1, 1, "Ab5"), (2, 1, "C6"), (3, 1, "Db6")],
    [(0, 1, "Bb5"), (1, 1, "G5"), (2, 1, "E5"), (3, 1, "Db5")],
    [(0, 1, "C5"), (1, 0.5, "Ab4"), (1.5, 0.5, "C5"), (2, 2, "F5")],
    [(0, 1, "G5"), (1, 1, "Db5"), (2, 1, "Eb5"), (3, 1, "Bb4")],
])

sax = Clip(rng, 0.004, 3, midi("Ab2"), midi("F6"))       # tenor sax, played from B3 to Ab4 mostly
theremin = Clip(rng, 0.0, 2, midi("C4"), midi("C7"))
vibes = Clip(rng, 0.002, 3, midi("F3"), midi("F6"))
piano = Clip(rng, 0.003, 4, midi("A0"), midi("C8"))
bass = Clip(rng, 0.003, 3, midi("E1"), midi("G3"))
kit = Clip(rng, 0.004, 4)
TUNE_CLIPS = [sax, theremin, vibes]


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    """Each note runs to the swung place of its end, so a swung offbeat never overlaps the note after it."""
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            start, end = swing(pos), swing(F(pos) + F(dur).limit_denominator(12))
            clip.note(T(first_bar + k) + start, (end - start) * legato, midi(name) + shift,
                      vel + (5 if pos == 0 else 0))


def theremin_tune(tune, first_bar: int, vel: int, shift: int = 0, longest_only: bool = False):
    for k, bar in enumerate(tune):
        notes = [max(bar, key=lambda e: e[1])] if longest_only else bar
        for pos, dur, name in notes:
            start, end = swing(pos), swing(F(pos) + F(dur).limit_denominator(12))
            theremin_note(theremin, T(first_bar + k) + start, end - start, midi(name) + shift, vel,
                          scoop=120 if dur >= 2 else 0, per_beat=3, depth=24)


play(WALK, 1, sax, 88)
theremin_tune(HALL, 9, 88)
play(FAR, 17, vibes, 78)
theremin_tune(HALL, 25, 86)
play(WALK, 33, sax, 90)
theremin_tune(WALK, 33, 80, 12, longest_only=True)

# The sax under the vibraphone and the theremin: one guide tone a bar, falling and rising back.
for first in (17, 25):
    for k in range(8):
        n = first + k
        aim = midi("Ab3") - [0, 1, 2, 3, 3, 2, 1, 0][k]
        sax.note(T(n), F(4) * F(9, 10), nearest_tone(aim, PROG[n - 1], midi("F3"), midi("C4")), 62)

# Vibraphone shadows in the tenor's phrases: a chord tone high up, then the one below it.
for n in (2, 7, 34, 39):
    top = nearest_tone(midi("Db6"), PROG[n - 1], midi("A5"), midi("F6"))
    lower = nearest_tone(top - 4, PROG[n - 1], midi("F5"), top - 1)
    vibes.note(T(n) + 2, F(1), top, 56)
    vibes.note(T(n) + 3, F(1), lower, 52)

# ---- The band ----------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    chord, at, section = PROG[n - 1], T(n), SECTION[n]
    stride(piano, at, chord, TUNE_CLIPS, 66, 54)
    if section == "far_end":
        walk(bass, at, chord, PROG[n % len(PROG)], vel=72)
    else:
        # Two to the bar: the root, then the fifth.
        r = root(chord)
        bass.note(at, F(9, 5), r, 80)
        bass.note(at + 2, F(9, 5), r + 7 if r + 7 <= midi("G3") else r - 5, 74)
    brushes(kit, at, ride=section in ("far_end",), vel=44)
    # The turn of each palindrome: the brushes roll up into a soft cymbal.
    if (n - 1) % 8 == 3:
        for i in range(8):
            kit.note(at + 2 + F(i, 4), F(1, 8), SNARE, 26 + 6 * i)
    if (n - 1) % 8 == 4:
        kit.note(at, F(2), CRASH if section in ("far_end", "back") else RIDE, 60)

for clip in (sax, theremin, vibes, piano, bass, kit):
    clip.trim(T(END_BAR))

GAIN = {"sax": 3.0, "theremin": -12.0, "vibes": 11.0, "piano": 3.0, "bass": 2.0, "kit": 15.0}
ENERGY = {"walk": 0.4, "hall": 0.45, "far_end": 0.5, "hall2": 0.45, "back": 0.5}

score = f"""schema: ambition.musicir.v3
id: hylbert_checkout_is_never
title: Checkout Is Never
description: >-
  A slow foxtrot for the haunted floors of Hylbert's Hotel: the wing's
  ballroom band after midnight, in F minor, a tenor sax and the theremin
  over a vibraphone, stride piano, upright bass and brushes. Every phrase is
  a palindrome, its second half its first played backwards over chords that
  read the same both ways; the form reads the same both ways too. 88 BPM.
  Generated by dev/compose_hylbert_checkout_is_never.py: edit that, not this file.
notes:
  - 'Not yet placed in any room. Kin to hylbert_haunted_wing: the same band and rooms.'
  - 'Form: walk 1-8, hall 9-16, far_end 17-24, hall2 25-32, back 33-40. Every phrase is a palindrome and ends on its first note; bar 40 leads into bar 1.'
  - 'Every melody is original.'
seed: 1934
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: F minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.5)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: sax, group: sax, program: tenor_sax, volume: 102, pan: 54, expression: 106, {library("winds.tenor_sax")}}}
  - {{name: theremin, group: theremin, program: lead_calliope, volume: 96, pan: 78, expression: 100, {surge("Templates/Init Sine")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 98, pan: 72, expression: 102, {sfz_file(VIBRAPHONE)}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 44, expression: 104, {library("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {library("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {KIT}}}
parts:
{part("sax_part", "sax", sax)}
{part("theremin_part", "theremin", theremin)}
{part("vibes_part", "vibes", vibes)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("sax", GAIN["sax"], 90, 0.32, 2.6, OLD_ROOM)}
{chain("theremin", GAIN["theremin"], 200, 0.4, 3.0, OLD_ROOM)}
{chain("vibes", GAIN["vibes"], 200, 0.4, 3.0)}
{chain("piano", GAIN["piano"], 60, 0.3, 2.4, OLD_ROOM)}
{chain("bass", GAIN["bass"], 35, 0.12, 1.6)}
{chain("kit", GAIN["kit"], 60, 0.26, 2.0, OLD_ROOM)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -4.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, bass, kit, vibes]
    tune: [sax, theremin]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
