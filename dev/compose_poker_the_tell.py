"""The Tell: the card table's second theme at the Wet Whistle, after dark.
Writes its MusicIR v3 score:

    python3 dev/compose_poker_the_tell.py scores/active/poker_the_tell.music.yaml

A slow, sly swing in D minor: a harmon-muted trumpet with the tune, a
twangy electric guitar answering it, an upright bass walking, the upright
piano comping, brushes.

A player's tell is a small habit that gives the hand away. The tune has one:
a nervous twitch on the guitar (a note, the note above, the note again, too
quick) that plays only in the bar before the key changes. It gives away the
change to D minor's mediant, F minor, and back. Once it lies: at bar 24 the
guitar twitches, the band stops to see, and the tune stays in F minor. That
is the bluff, and the trumpet calls it.

The tune's cell slides in on the offbeat, steps up a fourth and sinks back
past where it began: a hand slid under the table.
Every melody is original.

88 BPM, 4/4, swung eighths. D minor, then F minor. 40 bars, about 1:49.
  hand      1-8    the trumpet
  hold      9-16   the trumpet, the guitar answering; the tell (to F minor)
  raise    17-24   the guitar has the tune in F minor; the tell, a bluff
  call     25-32   the trumpet, in F minor; the tell (to D minor)
  show     33-40   the trumpet and the guitar an octave down; into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import T, brushes, chain, clear_of, form_yaml, library, part, swing, transpose
from saloon_band import (CRASH, HARMON_TRUMPET, HAT, TWANG, BACK_ROOM, Clip, glob, midi, nearest_tone, shell, tones,
                         walk_bar)
from score_record import write_score

BPM = 88
OUT = Path(sys.argv[1])
rng = random.Random(8808)

FORM = [("hand", 1, 9), ("hold", 9, 17), ("raise", 17, 25), ("call", 25, 33), ("show", 33, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

A = ["Dm", "Dm7", "Bbmaj7", "A7", "Dm", "Gm7", "Gm6", "A7"]
B = [transpose(c, 3) for c in A]
#: Each tell bar is the next key's dominant: C7 into F minor, A7 back into D minor.
PROG = A + A[:7] + ["C7"] + B + B + A
TELLS = {16: "change", 24: "bluff", 32: "change"}
PROG[24 - 1] = "C7"
PROG[32 - 1] = "A7"
assert len(PROG) == END_BAR - 1

#: The tune in D minor: eight bars of (beat, beats, note).
TUNE = [
    [(.5, .5, "A4"), (1, .5, "D5"), (1.5, 1, "C5"), (2.5, 1, "A4"), (3.5, .5, "F4")],
    [(0, 2, "E4"), (2, .5, "F4"), (2.5, .5, "G4"), (3, 1, "A4")],
    [(.5, .5, "F4"), (1, .5, "Bb4"), (1.5, 1, "A4"), (2.5, 1, "F4"), (3.5, .5, "D4")],
    [(0, 1, "E4"), (1, .5, "G4"), (1.5, .5, "F4"), (2, 2, "E4")],
    [(.5, .5, "D5"), (1, .5, "F5"), (1.5, 1, "E5"), (2.5, 1, "D5"), (3.5, .5, "A4")],
    [(0, 2, "Bb4"), (2, .5, "A4"), (2.5, .5, "G4"), (3, 1, "F4")],
    [(0, 1, "E4"), (1, 1, "G4"), (2, 1, "Bb4"), (3, .5, "D5"), (3.5, .5, "C#5")],
    [(0, 1.5, "A4"), (1.5, .5, "G4"), (2, 2, "E4")],
]
#: The second phrase climbs where the first sank, and stops short on the tell.
TUNE2 = TUNE[:5] + [
    [(0, 1, "D5"), (1, 1, "F5"), (2, 2, "D5")],
    [(0, 1, "E5"), (1, .5, "D5"), (1.5, .5, "Bb4"), (2, 1, "G4"), (3, 1, "E4")],
    [(0, 1.5, "E4")],
]

trumpet = Clip(rng, 0.005, 3, midi("Bb3"), midi("C6"))
guitar = Clip(rng, 0.004, 3, midi("E2"), midi("E6"))
piano = Clip(rng, 0.005, 4, midi("A0"), midi("C8"))
bass = Clip(rng, 0.003, 3, midi("E1"), midi("G3"))
kit = Clip(rng, 0.005, 4)
TUNE_CLIPS = [trumpet, guitar]


def place(pos, dur):
    start, end = swing(pos), swing(F(pos) + F(dur).limit_denominator(12))
    return start, end - start


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            start, length = place(pos, dur)
            clip.note(T(first_bar + k) + start, length * legato, midi(name) + shift, vel + (5 if pos == 0 else 0))


def tell_bar(n: int):
    """The tune's last phrase note, then the twitch: the dominant's third, the
    note above, the third again, too quick, and a low seventh to hide it."""
    chord = PROG[n - 1]
    third = nearest_tone(midi("E4"), chord, midi("C#4"), midi("F4"))
    seventh = nearest_tone(midi("Bb3"), chord, midi("G3"), midi("Bb3"))
    at = T(n) + F(5, 2)
    for i, p in enumerate((third, third + 1, third)):
        guitar.note(at + F(i, 6), F(1, 6), p, 78 + 4 * i)
    guitar.note(at + F(1, 2) + F(1, 6), F(2, 3), seventh, 64)
    kit.note(at, F(1, 8), HAT, 40)


def answer(n: int, beat, vel: int = 66):
    """The guitar's three-note answer in a long note of the tune: chord tones
    stepping down, under the tune."""
    chord = PROG[n - 1]
    top = nearest_tone(midi("D4"), chord, midi("A3"), midi("F4"))
    mid = nearest_tone(top - 3, chord, top - 5, top - 1)
    low = nearest_tone(mid - 3, chord, mid - 5, mid - 1)
    for i, p in enumerate((top, mid, low)):
        start, length = place(F(beat) + F(i, 2), F(1, 2))
        guitar.note(T(n) + start, length * F(9, 10) if i < 2 else F(1), p, vel - 3 * i)


# ---- The tune -----------------------------------------------------------------------------------------
play(TUNE, 1, trumpet, 86)
play(TUNE2, 9, trumpet, 88)
play(TUNE, 17, guitar, 84, shift=3)
play(TUNE2[:7] + [TUNE[7]], 25, trumpet, 90, shift=3)
play(TUNE, 33, trumpet, 92)

# The show: the guitar under the trumpet in thirds, each a tone of the chord
# a third below the tune's note (a held tone where none fits).
for k, bar in enumerate(TUNE):
    n = 33 + k
    for pos, dur, name in bar:
        start, length = place(pos, dur)
        m = midi(name)
        below = [p for p in (m - 3, m - 4) if p % 12 in {q % 12 for q in tones(PROG[n - 1], "C3", "C6")}]
        if below:
            guitar.note(T(n) + start, length * F(9, 10), below[0], 72 + (4 if pos == 0 else 0))

# The guitar answers each held note of the trumpet's second and fourth phrases.
for first in (9, 25):
    for k, bar in enumerate(TUNE2 if first == 9 else TUNE2[:7] + [TUNE[7]]):
        n = first + k
        if n in TELLS:
            continue
        for pos, dur, _ in bar:
            if dur >= 2:
                answer(n, F(pos) + F(1, 2))

# The trumpet under the guitar's phrase in F minor: a guide tone a bar, held low.
for k in range(8):
    n = 17 + k
    if n in TELLS:
        continue
    aim = midi("C4") + [0, -1, -1, -2, 0, 1, 0, -2][k]
    trumpet.note(T(n), F(4) * F(9, 10), nearest_tone(aim, PROG[n - 1], midi("Bb3"), midi("Eb4")), 60)

for n, kind in TELLS.items():
    tell_bar(n)

# ---- The band -----------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    chord, at, section = PROG[n - 1], T(n), SECTION[n]
    nxt = PROG[n % len(PROG)]
    bluff = TELLS.get(n) == "bluff"
    if bluff:
        # The bluff: the band stops on beat three to look at the guitar.
        bass.note(at, F(9, 10), nearest_tone(midi("C2"), chord, midi("E1"), midi("G2")), 84)
        bass.note(at + 1, F(9, 10), nearest_tone(midi("E2"), chord, midi("E1"), midi("G2")), 76)
        piano.note(at, F(3, 2), tones(chord, "E3", "D4")[:3], 58)
        brushes(kit, at, ride=False, vel=40)
        kit.events = [e for e in kit.events if not (at + 2 <= e[0] < at + 4)]
        continue
    # Chromatic into each new key and at each phrase's turn; inside a phrase, by the chord's own tones.
    walk_bar(bass, at, chord, nxt, 76, chromatic=(n % 4 == 0))
    # Charleston comping: a shell on one and on the "and" of two.
    for beat, vel in ((0, 56), (F(3, 2), 50)):
        comp = clear_of(TUNE_CLIPS, shell(chord), at + swing(beat), F(1, 2))
        if comp:
            piano.note(at + swing(beat), F(1, 2), comp, vel)
    brushes(kit, at, ride=section in ("raise", "show"), vel=44 if section in ("hand", "hold") else 48)
    if n in (17, 25, 33):
        kit.note(at, F(1, 4), CRASH, 58)

for clip in (trumpet, guitar, piano, bass, kit):
    clip.trim(T(END_BAR))

GAIN = {"trumpet": 11.0, "guitar": 2.0, "piano": 2.0, "bass": 0.0, "kit": 18.0}
ENERGY = {"hand": 0.35, "hold": 0.4, "raise": 0.45, "call": 0.45, "show": 0.5}

score = f"""schema: ambition.musicir.v3
id: poker_the_tell
title: The Tell
description: >-
  The card table's second theme at the Wet Whistle, after dark: a slow,
  sly swing in D minor, a harmon-muted trumpet with the tune, a twangy
  electric guitar answering, upright bass, upright piano and brushes. The
  guitar has a tell, a nervous twitch it plays only in the bar before the
  key changes (to F minor and back); once, at bar 24, it twitches and the
  key stays, a bluff the band stops to look at. 88 BPM.
  Generated by dev/compose_poker_the_tell.py: edit that, not this file.
notes:
  - 'The poker table (game/ambition_poker): the second of the two table themes, which take turns.'
  - 'Form: hand 1-8, hold 9-16 (the tell), raise 17-24 in F minor (the bluff), call 25-32 (the tell), show 33-40 in D minor. Bar 40 leads into bar 1.'
  - 'Every melody is original.'
seed: 8808
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: D minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.45)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: trumpet, group: trumpet, program: muted_trumpet, volume: 102, pan: 56, expression: 106, {glob(HARMON_TRUMPET)}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 102, pan: 78, expression: 108, controls: {{100: 0, 107: 0}}, {glob(TWANG)}}}
  - {{name: piano, group: piano, program: honky_tonk_piano, volume: 100, pan: 46, expression: 104, {library("freepats.upright_piano_kw")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 106, pan: 64, expression: 108, {library("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
parts:
{part("trumpet_part", "trumpet", trumpet)}
{part("guitar_part", "guitar", guitar)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("trumpet", GAIN["trumpet"], 180, 0.28, 2.0, BACK_ROOM)}
{chain("guitar", GAIN["guitar"], 120, 0.3, 2.2)}
{chain("piano", GAIN["piano"], 70, 0.24, 1.8, BACK_ROOM)}
{chain("bass", GAIN["bass"], 35, 0.1, 1.2)}
{chain("kit", GAIN["kit"], 60, 0.22, 1.6, BACK_ROOM)}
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
    bed: [piano, bass, kit]
    tune: [trumpet, guitar]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
