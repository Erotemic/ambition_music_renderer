"""Ante Up: the card table's theme at the Wet Whistle. Writes its MusicIR v3
score:

    python3 dev/compose_poker_ante_up.py scores/active/poker_ante_up.music.yaml

The saloon's band plays for the table: a honky-tonk upright piano, a
boom-chick guitar, an upright bass and brushes, and a tune passed round the
table like the deal.

The form is a deck: 52 bars, four suits of 13. Each suit is one chorus, a
twelve-bar tune and then the deal: the band hits once and stops, the side
stick deals four cards round the table, and the piano riffles back into the
next chorus. Spades: the fiddle has the tune. Hearts: the harmonica, the
fiddle under it in sixths. Diamonds: the banjo, an octave down, rolling under
its long notes. Clubs: the piano in octaves (the tune and the octave above), in stride, the
fiddle answering.
After clubs the deck is shuffled and spades come round again.

The tune's cell is the ante: two quick repeated notes and a step up, a chip
tossed twice and the pot raised. It is answered a fourth higher, falls down a
diminished chord, and comes home through a ragtime circle (E7 A7 D7).
Every melody is original.

112 BPM, 4/4, a light shuffle. G major. 52 bars, about 1:51.
  spades     1-13   the fiddle
  hearts    14-26   the harmonica, the fiddle in sixths
  diamonds  27-39   the banjo, rolling
  clubs     40-52   the piano in octaves and stride; into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import T, chain, form_yaml, library, part, swing
from saloon_band import (CRASH, HARMONICA, RIDE, SIDE, Clip, banjo_roll, boom_chick, chord_voicing, glob,
                         honky_chops, midi, nearest_tone, root, stride_left, train_beat, two_beat, walk_bar)
from saloon_band import BACK_ROOM
from score_record import write_score

BPM = 112
OUT = Path(sys.argv[1])
rng = random.Random(5252)
LATE = F(3, 5)  # a light shuffle

SUITS = [("spades", 1), ("hearts", 14), ("diamonds", 27), ("clubs", 40)]
FORM = [(name, a, a + 13) for name, a in SUITS]
END_BAR = 53
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

#: One chorus: twelve bars of tune and the deal. Bar 11 splits: A7, then D7.
CHORUS = ["G", "G7", "C", "C#dim7", "G", "E7", "A7", "D7", "G", "E7", "A7", "G", "D7"]
SPLIT = {11: ("A7", "D7")}
PROG = CHORUS * 4
assert len(PROG) == END_BAR - 1

#: The tune: twelve bars of (beat, beats, note).
TUNE = [
    [(0, .5, "B4"), (.5, .5, "B4"), (1, 1, "D5"), (2, .5, "E5"), (2.5, .5, "D5"), (3, 1, "B4")],
    [(0, 1, "D5"), (1, .5, "F5"), (1.5, .5, "E5"), (2, 2, "D5")],
    [(0, .5, "E5"), (.5, .5, "E5"), (1, 1, "G5"), (2, .5, "A5"), (2.5, .5, "G5"), (3, 1, "E5")],
    [(0, 1.5, "E5"), (1.5, .5, "C#5"), (2, 1, "Bb4"), (3, 1, "G4")],
    [(0, 1, "B4"), (1, .5, "A4"), (1.5, .5, "G4"), (2, 1, "D4"), (3, .5, "E4"), (3.5, .5, "G4")],
    [(0, 1, "G#4"), (1, 1, "B4"), (2, 1.5, "D5"), (3.5, .5, "E5")],
    [(0, 1.5, "C#5"), (1.5, .5, "E5"), (2, .5, "G5"), (2.5, .5, "E5"), (3, 1, "C#5")],
    [(0, 1, "D5"), (1, 1, "A4"), (2, 1, "F#4"), (3, .5, "A4"), (3.5, .5, "C5")],
    [(0, .5, "B4"), (.5, .5, "B4"), (1, 1, "D5"), (2, .5, "G5"), (2.5, .5, "F#5"), (3, 1, "E5")],
    [(0, 1, "D5"), (1, .5, "B4"), (1.5, .5, "G#4"), (2, 2, "B4")],
    [(0, 1, "C#5"), (1, 1, "E5"), (2, 1, "C5"), (3, 1, "A4")],
    [(0, .5, "D5"), (.5, .5, "B4"), (1, 2, "G4")],
]
assert len(TUNE) == 12


def chord_at(n: int, beat: float) -> str:
    k = (n - 1) % 13 + 1
    if k in SPLIT:
        return SPLIT[k][0 if beat < 2 else 1]
    return PROG[n - 1]


fiddle = Clip(rng, 0.004, 3, midi("G3"), midi("E7"))
harmonica = Clip(rng, 0.004, 3, midi("C3"), midi("C#7"))
banjo = Clip(rng, 0.003, 4, midi("D3"), midi("C5"))
piano = Clip(rng, 0.004, 4, midi("A0"), midi("C8"))
guitar = Clip(rng, 0.004, 3, midi("E2"), midi("E5"))
bass = Clip(rng, 0.003, 3, midi("E1"), midi("G3"))
kit = Clip(rng, 0.004, 4)
TUNE_CLIPS = [fiddle, harmonica, banjo]


def place(pos, dur):
    start, end = swing(pos, LATE), swing(F(pos) + F(dur).limit_denominator(12), LATE)
    return start, end - start


def play_tune(first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(TUNE):
        for pos, dur, name in bar:
            start, length = place(pos, dur)
            clip.note(T(first_bar + k) + start, length * legato, midi(name) + shift, vel + (6 if pos == 0 else 0))


# ---- The tune round the table -------------------------------------------------------------------------
play_tune(1, fiddle, 86)
play_tune(14, harmonica, 90, legato=F(1))
play_tune(40, piano, 84)
play_tune(40, piano, 70, shift=12)

# Hearts: the fiddle under the harmonica, a sixth below each long note (a chord tone near it).
for k, bar in enumerate(TUNE):
    n = 14 + k
    for pos, dur, name in bar:
        if dur >= 1:
            start, length = place(pos, dur)
            under = nearest_tone(midi(name) - 9, chord_at(n, pos), midi("G3"), midi(name) - 3)
            fiddle.note(T(n) + start, length * F(19, 20), under, 62)

# Diamonds: the banjo has the tune an octave down, and rolls under each long note.
for k, bar in enumerate(TUNE):
    n = 27 + k
    for pos, dur, name in bar:
        start, length = place(pos, dur)
        top = midi(name) - 12
        if dur >= 1.5:
            banjo.note(T(n) + start, F(1, 2), top, 82)
            banjo_roll(banjo, T(n) + start + F(1, 2), F(dur) - F(1, 2), chord_at(n, pos), top, 58)
        else:
            banjo.note(T(n) + start, length * F(9, 10), top, 80 + (4 if pos == 0 else 0))

# Clubs: the fiddle answers the piano in the tune's rests and long notes, a chord tone held high.
for k, bar in enumerate(TUNE):
    n = 40 + k
    longest = max(bar, key=lambda e: e[1])
    if longest[1] >= 1.5:
        start, length = place(*longest[:2])
        aim = midi(longest[2]) + 4
        fiddle.note(T(n) + start + F(1, 2), length - F(1, 2), nearest_tone(aim, chord_at(n, longest[0]), midi("D5"), midi("B5")), 66)

# ---- The band -----------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    k = (n - 1) % 13 + 1
    chord, at, suit = PROG[n - 1], T(n), SECTION[n]
    nxt = PROG[n % len(PROG)]
    if k == 13:
        # The deal: one hit, then four cards round the table, then the riffle home.
        hit = chord_voicing("D7", "F#3", "D5", 4)
        guitar.note(at, F(1, 2), [midi("D3")] + hit[:3], 84)
        piano.note(at, F(1, 2), [midi("D2"), midi("D3")] + chord_voicing("D7", "F#4", "D5", 3), 86)
        bass.note(at, F(1, 2), midi("D2"), 92)
        kit.note(at, F(1, 4), CRASH if suit == "clubs" else RIDE, 70)
        for i, beat in enumerate((1, F(3, 2), 2, F(5, 2))):
            kit.note(at + beat, F(1, 8), SIDE, 64 + 4 * i)
        for i, p in enumerate(("D6", "C6", "A5", "F#5", "D5", "C5", "A4", "F#4")):
            piano.note(at + 3 + F(i, 8), F(1, 8), midi(p), 70 - 2 * i)
        bass.note(at + 3, F(9, 10), midi("F#2"), 80)
        continue
    if k in SPLIT:
        first, second = SPLIT[k]
        for half, c in ((0, first), (2, second)):
            guitar.note(at + half, F(3, 4), root(c, "E2"), 74)
            for i, p in enumerate(chord_voicing(c, "G3", "E4", 4)):
                guitar.note(at + half + 1 + F(i, 96), F(1, 2), p, 66 - 2 * i)
            bass.note(at + half, F(7, 4), root(c, "E1"), 82)
            if suit != "clubs":
                piano.note(at + half + 1 + LATE, F(1, 4), chord_voicing(c, "G4", "G5", 3), 54)
            else:
                stride = Clip(rng)
                stride_left(stride, at, c, 66, TUNE_CLIPS + [piano])
                piano.events.extend(e for e in stride.events if half <= e[0] - at < half + 2)
    else:
        boom_chick(guitar, at, chord, 70 if suit != "clubs" else 74, LATE, push=(k == 12))
        if suit in ("spades", "hearts"):
            two_beat(bass, at, chord, nxt, 82)
        else:
            walk_bar(bass, at, chord, nxt, 80, chromatic=(k % 4 == 0))
        if suit == "clubs":
            stride_left(piano, at, chord, 66, [fiddle])
        else:
            honky_chops(piano, at, chord, TUNE_CLIPS, 52 if suit != "diamonds" else 58, LATE)
    train_beat(kit, at, 50 if suit in ("spades", "diamonds") else 54, LATE, ride=(suit == "clubs"))
    if k == 1 and suit in ("hearts", "clubs"):
        kit.note(at, F(1, 4), CRASH, 62)

for clip in (fiddle, harmonica, banjo, piano, guitar, bass, kit):
    clip.trim(T(END_BAR))

GAIN = {"fiddle": 10.0, "harmonica": 5.0, "banjo": 8.0, "piano": -2.0, "guitar": -3.0, "bass": 1.0, "kit": 14.0}
ENERGY = {"spades": 0.5, "hearts": 0.5, "diamonds": 0.55, "clubs": 0.6}

score = f"""schema: ambition.musicir.v3
id: poker_ante_up
title: Ante Up
description: >-
  The card table's theme at the Wet Whistle: the saloon band (honky-tonk
  upright piano, boom-chick guitar, upright bass, brushes) and a tune passed
  round the table. The form is a deck, 52 bars in four suits of 13: twelve
  bars of tune, then the deal (one hit, four side-stick cards, a piano
  riffle). Spades on the fiddle, hearts on the harmonica, diamonds on the
  banjo, clubs on the piano. 112 BPM, G major.
  Generated by dev/compose_poker_ante_up.py: edit that, not this file.
notes:
  - 'The poker table (game/ambition_poker): the first of the two table themes, which take turns.'
  - 'Form: spades 1-13, hearts 14-26, diamonds 27-39, clubs 40-52; bar 13 of each suit is the deal. Bar 52 leads into bar 1.'
  - 'The ante: two quick repeated notes and a step up. Every melody is original.'
seed: 5252
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: G major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.55)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: fiddle, group: fiddle, program: violin, volume: 100, pan: 50, expression: 104, {library("strings.violin_solo")}}}
  - {{name: harmonica, group: harmonica, program: 22, volume: 100, pan: 76, expression: 104, {glob(HARMONICA)}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 80, expression: 104, {library("folk.banjo")}}}
  - {{name: piano, group: piano, program: honky_tonk_piano, volume: 104, pan: 58, expression: 108, {library("freepats.upright_piano_kw")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 100, pan: 40, expression: 104, controls: {{100: 126}}, instrument_backend: {{kind: sfz, optional: false, library_ref: guitar.acoustic}}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 106, pan: 64, expression: 108, {library("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
parts:
{part("fiddle_part", "fiddle", fiddle)}
{part("harmonica_part", "harmonica", harmonica)}
{part("banjo_part", "banjo", banjo)}
{part("piano_part", "piano", piano)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("fiddle", GAIN["fiddle"], 180, 0.22, 1.6)}
{chain("harmonica", GAIN["harmonica"], 200, 0.2, 1.4, BACK_ROOM)}
{chain("banjo", GAIN["banjo"], 150, 0.18, 1.2)}
{chain("piano", GAIN["piano"], 60, 0.2, 1.5, BACK_ROOM)}
{chain("guitar", GAIN["guitar"], 90, 0.16, 1.2)}
{chain("bass", GAIN["bass"], 35, 0.08, 1.0)}
{chain("kit", GAIN["kit"], 60, 0.18, 1.2, BACK_ROOM)}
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
    bed: [piano, guitar, bass, kit]
    tune: [fiddle, harmonica, banjo]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
