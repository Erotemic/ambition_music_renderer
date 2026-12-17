"""Full House: the card table's winner. Writes its MusicIR v3 score:

    python3 dev/compose_poker_full_house.py scores/active/poker_full_house.music.yaml

The saloon band strikes up a hoedown for whoever cleaned out the table: the
fiddle, the banjo, the chromatic harmonica, the honky-tonk piano, the
boom-chick guitar, the upright bass, the kit and hand claps.

A full house is three of a kind and a pair, and so is every bar: five beats
grouped three and two. In the tune each bar is a three-note figure and then
a pair, one note struck twice. The band keeps the same count: the bass and
the guitar's boom on one and four, the snare (and the claps) on the end of
each group. The tune's first bar ends on a pair of sevenths that the next
bar resolves; the last ends on a pair of aces (two As).
Every melody is original.

168 BPM, 5/4 (3+2). A major. 32 bars, about 57 s.
  deal      1-8    the fiddle
  rake      9-16   the banjo with the tune, the fiddle answering
  count    17-24   the harmonica, the fiddle a third under it
  cash_out 25-32   the fiddle, the harmonica a third under it, the banjo rolling, the claps
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import T, chain, form_yaml, library, part
from saloon_band import (BACK_ROOM, CLAPS, CLAP_KEYS, CRASH, HARMONICA, HAT, KICK, SNARE, Clip, banjo_roll,
                         chord_voicing, clear_of, fifth, glob, midi, nearest_tone, root, tones, two_beat)
from score_record import write_score

BPM = 168
BEATS = 5
OUT = Path(sys.argv[1])
rng = random.Random(3322)

FORM = [("deal", 1, 9), ("rake", 9, 17), ("count", 17, 25), ("cash_out", 25, 33)]
END_BAR = 33
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
A = ["A", "A", "D", "A", "F#m", "D", "E7", "A"]
B = ["D", "D", "A", "A", "B7", "B7", "E7", "E7"]
PROG = A + A + B + A
assert len(PROG) == END_BAR - 1


def bar(n: int) -> F:
    return T(n, BEATS)


#: The tune: each bar three notes in its first three beats, then a pair.
TUNE_A = [
    [(0, .5, "A4"), (.5, .5, "C#5"), (1, 1, "E5"), (2, 1, "A5"), (3, 1, "G#5"), (4, 1, "G#5")],
    [(0, 1.5, "A5"), (1.5, .5, "F#5"), (2, 1, "E5"), (3, 1, "C#5"), (4, 1, "C#5")],
    [(0, .5, "D5"), (.5, .5, "F#5"), (1, 1, "A5"), (2, 1, "B5"), (3, 1, "A5"), (4, 1, "A5")],
    [(0, 1, "E5"), (1, 1, "C#5"), (2, 1, "A4"), (3, 1, "B4"), (4, 1, "B4")],
    [(0, .5, "C#5"), (.5, .5, "E5"), (1, 1, "F#5"), (2, 1, "A5"), (3, 1, "G#5"), (4, 1, "G#5")],
    [(0, 1, "A5"), (1, 1, "F#5"), (2, 1, "D5"), (3, 1, "E5"), (4, 1, "E5")],
    [(0, .5, "B4"), (.5, .5, "D5"), (1, 1, "G#5"), (2, 1, "B5"), (3, 1, "D5"), (4, 1, "D5")],
    [(0, 1, "C#5"), (1, 1, "E5"), (2, 1, "C#5"), (3, 1, "A4"), (4, 1, "A4")],
]
TUNE_B = [
    [(0, 2, "F#5"), (2, 1, "A5"), (3, 1, "D5"), (4, 1, "D5")],
    [(0, 1, "E5"), (1, 1, "F#5"), (2, 1, "G5"), (3, 1, "A5"), (4, 1, "A5")],
    [(0, 2, "E5"), (2, 1, "C#5"), (3, 1, "E5"), (4, 1, "E5")],
    [(0, 1, "A4"), (1, 1, "B4"), (2, 1, "C#5"), (3, 1, "C#5"), (4, 1, "C#5")],
    [(0, 2, "D#5"), (2, 1, "F#5"), (3, 1, "A5"), (4, 1, "A5")],
    [(0, 1, "B5"), (1, 1, "A5"), (2, 1, "F#5"), (3, 1, "D#5"), (4, 1, "D#5")],
    [(0, 2, "E5"), (2, 1, "G#5"), (3, 1, "B5"), (4, 1, "B5")],
    [(0, 1, "D5"), (1, 1, "B4"), (2, 1, "G#4"), (3, 1, "B4"), (4, 1, "B4")],
]

fiddle = Clip(rng, 0.003, 3, midi("G3"), midi("E7"))
harmonica = Clip(rng, 0.003, 3, midi("C3"), midi("C#7"))
banjo = Clip(rng, 0.003, 4, midi("D3"), midi("C5"))
piano = Clip(rng, 0.003, 4, midi("A0"), midi("C8"))
guitar = Clip(rng, 0.003, 3, midi("E2"), midi("E5"))
bass = Clip(rng, 0.002, 3, midi("E1"), midi("G3"))
kit = Clip(rng, 0.003, 4)
claps = Clip(rng, 0.006, 6)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(17, 20)):
    for k, notes in enumerate(tune):
        for pos, dur, name in notes:
            # The pair is struck: its two notes short and even.
            accent = 8 if pos == 0 else 4 if pos == 3 else 0
            length = F(dur) * (F(3, 5) if pos >= 3 else legato)
            clip.note(bar(first_bar + k) + F(pos), length, midi(name) + shift, vel + accent)


def third_under(tune, first_bar: int, clip: Clip, vel: int):
    """Each note's nearest tone of its chord a third under it."""
    for k, notes in enumerate(tune):
        n = first_bar + k
        pcs = {p % 12 for p in tones(PROG[n - 1], "C3", "C7")}
        for pos, dur, name in notes:
            m = midi(name)
            under = [p for p in (m - 3, m - 4) if p % 12 in pcs]
            if under:
                length = F(dur) * (F(3, 5) if pos >= 3 else F(17, 20))
                clip.note(bar(n) + F(pos), length, under[0], vel)


# ---- The tune -------------------------------------------------------------------------------------------
play(TUNE_A, 1, fiddle, 86)
play(TUNE_A, 9, banjo, 84, shift=-12)
play(TUNE_B, 17, harmonica, 90)
third_under(TUNE_B, 17, fiddle, 70)
play(TUNE_A, 25, fiddle, 92)
third_under(TUNE_A, 25, harmonica, 80)

# Rake: the fiddle answers the banjo on each pair, a chord tone above it, held.
for k in range(8):
    n = 9 + k
    pair = midi(TUNE_A[k][-1][2])
    fiddle.note(bar(n) + 3, F(9, 5), nearest_tone(pair + 4, PROG[n - 1], pair + 2, pair + 9), 66)

# ---- The band -------------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    at, chord, section = bar(n), PROG[n - 1], SECTION[n]
    nxt = PROG[n % len(PROG)]
    two_beat(bass, at, chord, nxt, 84, beats=BEATS)
    # Boom on one and four, a strum on two, three and five.
    r = root(chord, "E2")
    strum = chord_voicing(chord, "G3", "E4", 4)
    for beat in range(BEATS):
        if beat in (0, 3):
            guitar.note(at + beat, F(3, 4), r if beat == 0 else fifth(chord, "E2"), 76)
        else:
            for i, p in enumerate(strum):
                guitar.note(at + beat + F(i, 96), F(1, 2), p, 66 - 2 * i)
    # The piano's chops on the offbeats of the strums.
    for beat in (1, 2, 4):
        chop = clear_of([fiddle, harmonica, banjo], chord_voicing(chord, "A4", "A5", 3), at + beat + F(1, 2), F(1, 4))
        if chop:
            piano.note(at + beat + F(1, 2), F(1, 4), chop, 54 if section != "cash_out" else 60)
    # The kit counts three and two.
    for beat in range(BEATS):
        kit.note(at + beat, F(1, 8), HAT, 50)
        kit.note(at + beat + F(1, 2), F(1, 8), HAT, 38)
        if beat in (0, 3):
            kit.note(at + beat, F(1, 8), KICK, 80)
        if beat in (2, 4):
            kit.note(at + beat, F(1, 8), SNARE, 70 if section != "cash_out" else 80)
            if section == "cash_out":
                claps.note(at + beat, F(1, 8), CLAP_KEYS[(n + beat) % 2], 92)
    if section == "cash_out":
        top = nearest_tone(midi("A4"), chord, midi("F#4"), midi("C5"))
        banjo_roll(banjo, at, BEATS, chord, top + 1, 56)
    if n in (9, 17, 25):
        kit.note(at, F(1, 4), CRASH, 78)

for clip in (fiddle, harmonica, banjo, piano, guitar, bass, kit, claps):
    clip.trim(bar(END_BAR))

GAIN = {"fiddle": 11.0, "harmonica": 2.0, "banjo": 3.0, "piano": -2.0, "guitar": -4.0, "bass": 1.0, "kit": 7.0,
        "claps": 8.0}
ENERGY = {"deal": 0.65, "rake": 0.65, "count": 0.6, "cash_out": 0.8}

score = f"""schema: ambition.musicir.v3
id: poker_full_house
title: Full House
description: >-
  The card table's winner: the saloon band strikes up a hoedown in 5/4,
  every bar three beats and two, as a full house is three of a kind and a
  pair. Each bar of the tune is a three-note figure and then a pair, one
  note struck twice; the band counts three and two. Fiddle, banjo,
  chromatic harmonica, honky-tonk piano, boom-chick guitar, upright bass,
  kit and hand claps. 168 BPM, A major.
  Generated by dev/compose_poker_full_house.py: edit that, not this file.
notes:
  - 'The poker table (game/ambition_poker): plays when the player wins the table.'
  - 'Form: deal 1-8, rake 9-16, count 17-24, cash_out 25-32. Bar 32 ends on a pair of As and leads into bar 1.'
  - 'Every melody is original.'
seed: 3322
timebase: {{ppq: 960}}
meter: 5/4
tempo: {BPM}
key: A major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.65)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: fiddle, group: fiddle, program: violin, volume: 102, pan: 48, expression: 106, {library("strings.violin_solo")}}}
  - {{name: harmonica, group: harmonica, program: 22, volume: 100, pan: 76, expression: 104, {glob(HARMONICA)}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 84, expression: 104, {library("folk.banjo")}}}
  - {{name: piano, group: piano, program: honky_tonk_piano, volume: 102, pan: 58, expression: 106, {library("freepats.upright_piano_kw")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 100, pan: 40, expression: 104, controls: {{100: 126}}, instrument_backend: {{kind: sfz, optional: false, library_ref: guitar.acoustic}}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 106, pan: 64, expression: 108, {library("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
  - {{name: claps, group: claps, is_drum: true, volume: 96, pan: 60, expression: 100, {glob(CLAPS)}}}
parts:
{part("fiddle_part", "fiddle", fiddle)}
{part("harmonica_part", "harmonica", harmonica)}
{part("banjo_part", "banjo", banjo)}
{part("piano_part", "piano", piano)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("claps_part", "claps", claps)}
processing:
  groups:
{chain("fiddle", GAIN["fiddle"], 180, 0.2, 1.4)}
{chain("harmonica", GAIN["harmonica"], 200, 0.18, 1.2, BACK_ROOM)}
{chain("banjo", GAIN["banjo"], 150, 0.16, 1.0)}
{chain("piano", GAIN["piano"], 70, 0.18, 1.2, BACK_ROOM)}
{chain("guitar", GAIN["guitar"], 90, 0.14, 1.0)}
{chain("bass", GAIN["bass"], 35, 0.08, 0.9)}
{chain("kit", GAIN["kit"], 60, 0.16, 1.0, BACK_ROOM)}
{chain("claps", GAIN["claps"], 200, 0.2, 1.0, "        - {processor: compressor, threshold_db: -20.0, ratio: 4.0, attack_ms: 1.0, release_ms: 60.0, makeup_db: 0.0, knee_db: 3.0}\n")}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -4.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, guitar, bass, kit, claps]
    tune: [fiddle, harmonica, banjo]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
