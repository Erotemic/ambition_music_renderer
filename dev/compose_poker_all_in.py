"""All In: the card table when someone has pushed every chip into the pot.
Writes its MusicIR v3 score:

    python3 dev/compose_poker_all_in.py scores/active/poker_all_in.music.yaml

The saloon holds its breath: staccato cellos, a heartbeat on the kick drum
and a clock ticking on the hat, a banjo picking at one nerve, then a fiddle,
then the brass.

Five cards make the board, and five notes make the ostinato under all of
it: eighths in a cycle of five against a bar of eight, so they fall a little
later in every bar and come back to the downbeat every five bars, as the
chords do (Em Em C Am B7). The music is dealt like a board, ten bars to a
street:
  flop      1-10   three voices: the cellos' five, the heartbeat and the clock, the banjo
  turn     11-20   the fourth: the fiddle's tune
  river    21-30   the fifth: the brass stabs and the high strings; the banjo lets go; a snare roll
  showdown 31-40   all of it, the trumpets with the fiddle on the tune
The showdown ends on the downbeat of the next hand, which is the flop again.
Every melody is original.

138 BPM, 4/4. E minor (Phrygian). 40 bars, about 1:10.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import T, chain, form_yaml, library, part
from saloon_band import (CRASH, HARMONICA, HAT, KICK, SNARE, Clip, clear_of, glob, midi, nearest_tone, root, tones)
from score_record import write_score

BPM = 138
OUT = Path(sys.argv[1])
rng = random.Random(5555)

FORM = [("flop", 1, 11), ("turn", 11, 21), ("river", 21, 31), ("showdown", 31, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
CYCLE = ["Em", "Em", "C", "Am", "B7"]
PROG = CYCLE * 8
assert len(PROG) == END_BAR - 1

#: The five-note cell for each chord: root, fifth, octave, a neighbour above
#: the octave (the Phrygian F over E, the flat ninth over B), a note below it.
#: The cells climb through the cycle (Am and B7 an octave above the cello's
#: floor), so each five bars wind up and drop back.
CELL = {
    "Em": ["E2", "B2", "E3", "F3", "D3"],
    "C": ["C2", "G2", "C3", "D3", "B2"],
    "Am": ["A2", "E3", "A3", "B3", "G3"],
    "B7": ["B2", "F#3", "B3", "C4", "A3"],
}

#: The fiddle's tune over one ten-bar street: (beat, beats, note).
TUNE = [
    [(0, 3, "B4"), (3, .5, "C5"), (3.5, .5, "B4")],
    [(0, 2, "G4"), (2, 1, "A4"), (3, 1, "B4")],
    [(0, 3, "E5"), (3, 1, "D5")],
    [(0, 2, "C5"), (2, 1, "B4"), (3, 1, "A4")],
    [(0, 2, "D#5"), (2, 1, "F#5"), (3, .5, "E5"), (3.5, .5, "D#5")],
    [(0, 4, "E5")],
    [(0, 1, "G5"), (1, 1, "F#5"), (2, 2, "E5")],
    [(0, 2, "G5"), (2, 1, "E5"), (3, 1, "C5")],
    [(0, 1.5, "A5"), (1.5, .5, "G5"), (2, 1, "E5"), (3, 1, "C5")],
    [(0, 2, "B4"), (2, 2, "D#5")],
]
assert len(TUNE) == 10

cellos = Clip(rng, 0.002, 4, midi("C2"), midi("A4"))
bass = Clip(rng, 0.002, 3, midi("E1") - 4, midi("G3"))
kit = Clip(rng, 0.002, 4)
banjo = Clip(rng, 0.003, 4, midi("D3"), midi("C5"))
fiddle = Clip(rng, 0.003, 3, midi("G3"), midi("E7"))
harmonica = Clip(rng, 0.003, 3, midi("C3"), midi("C#7"))
stabs = Clip(rng, 0.002, 4, midi("E3"), midi("C6"))
trumpets = Clip(rng, 0.003, 3, midi("E3"), midi("C6"))
strings = Clip(rng, 0.003, 3, midi("G3"), midi("C7"))


def play(first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(19, 20)):
    for k, bar in enumerate(TUNE):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (6 if pos == 0 else 0))


# ---- The five ------------------------------------------------------------------------------------------
# One eighth at a time through the cell of the chord sounding then; a new
# cycle of five always starts on its first note, accented.
for i in range((END_BAR - 1) * 8):
    at = F(i, 2)
    n = int(at // 4) + 1
    chord = PROG[n - 1]
    name = CELL[chord][i % 5]
    section = SECTION[n]
    vel = (84 if i % 5 == 0 else 66) + {"flop": 0, "turn": 2, "river": 6, "showdown": 10}[section]
    cellos.note(at, F(2, 5), midi(name), vel)

# ---- The heartbeat, the clock, the banjo's nerve -------------------------------------------------------
for n in range(1, END_BAR):
    at, chord, section = T(n), PROG[n - 1], SECTION[n]
    full = section == "showdown"
    # Lub-dub on one; in the showdown, on three as well.
    for beat in ((0, 2) if full else (0,)):
        kit.note(at + beat, F(1, 8), KICK, 86)
        kit.note(at + beat + F(1, 2), F(1, 8), KICK, 66)
    for e in range(8):
        kit.note(at + F(e, 2), F(1, 8), HAT, (46 if e % 2 == 0 else 34) + (8 if full else 0))
    if section == "river":
        kit.note(at + 2, F(1, 8), SNARE, 58)
    if full:
        kit.note(at + 1, F(1, 8), SNARE, 84)
        kit.note(at + 3, F(1, 8), SNARE, 86)
    # The bass on each chord's root, held.
    bass.note(at, F(15, 4), root(chord, "E1"), 78 + (8 if full else 0))
    # The banjo picks one nerve: the chord's fifth, repeated, every other bar.
    if section in ("flop", "turn") and n % 2 == 1:
        nerve = nearest_tone(midi("B3"), chord, midi("F#3"), midi("C4"))
        for e in range(8):
            banjo.note(at + F(e, 2), F(2, 5), nerve, 58 - (6 if e % 2 else 0) + (6 if section != "flop" else 0))

# The river's last bar: a snare roll up into the showdown.
for i in range(16):
    kit.note(T(30) + F(i, 4), F(1, 8), SNARE, 40 + 3 * i)
kit.note(T(31), F(1, 4), CRASH, 100)
kit.note(T(36), F(1, 4), CRASH, 84)

# ---- The tune ------------------------------------------------------------------------------------------
play(11, fiddle, 84)
play(21, fiddle, 90)
play(21, harmonica, 76, shift=-12)
play(31, fiddle, 98)
play(31, trumpets, 84)

# ---- The brass and the high strings (river and showdown) -----------------------------------------------
for n in range(21, END_BAR):
    at, chord = T(n), PROG[n - 1]
    # Stabs under the tune, clear of the note it holds; the strings over it.
    for beat in (0, F(5, 2)) if SECTION[n] == "river" else (0, F(3, 2), F(5, 2)):
        voicing = clear_of([fiddle], tones(chord, "B3", "G4")[:3], at + beat, F(1, 4))
        if voicing:
            stabs.note(at + beat, F(1, 4), voicing, 86 if beat == 0 else 74)
    high = nearest_tone(midi("B5") if SECTION[n] == "river" else midi("E6"), chord, midi("G5"), midi("A6"))
    strings.note(at, F(4) * F(19, 20), high, 62 if SECTION[n] == "river" else 70)

for clip in (cellos, bass, kit, banjo, fiddle, harmonica, stabs, trumpets, strings):
    clip.trim(T(END_BAR))

GAIN = {"cellos": 0.0, "bass": 3.0, "kit": 7.0, "banjo": 5.0, "fiddle": 6.0, "harmonica": 2.0, "stabs": 2.0,
        "trumpets": 5.0, "strings": 0.0}
ENERGY = {"flop": 0.5, "turn": 0.6, "river": 0.75, "showdown": 0.9}

score = f"""schema: ambition.musicir.v3
id: poker_all_in
title: All In
description: >-
  The card table when someone has pushed every chip into the pot: a
  five-note ostinato on staccato cellos, one note for each card of the
  board, cycling against the bar and meeting its downbeat every five bars;
  a heartbeat and a ticking clock; a banjo picking one nerve. The music is
  dealt like a board, ten bars to a street: the flop (three voices), the
  turn (the fiddle's tune), the river (brass and high strings) and the
  showdown (all of it). 138 BPM, E minor.
  Generated by dev/compose_poker_all_in.py: edit that, not this file.
notes:
  - 'The poker table (game/ambition_poker): plays from an all-in until the next hand is dealt.'
  - 'Form: flop 1-10, turn 11-20, river 21-30, showdown 31-40. Bar 40 leads into bar 1.'
  - 'Every melody is original.'
seed: 5555
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: E minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.6)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: cellos, group: cellos, program: cello, volume: 104, pan: 52, expression: 108, {library("strings.celli_staccato")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 104, pan: 64, expression: 106, {library("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 84, expression: 104, {library("folk.banjo")}}}
  - {{name: fiddle, group: fiddle, program: violin, volume: 102, pan: 44, expression: 106, {library("strings.violin_solo")}}}
  - {{name: harmonica, group: harmonica, program: 22, volume: 100, pan: 74, expression: 104, {glob(HARMONICA)}}}
  - {{name: stabs, group: stabs, program: trumpet, volume: 100, pan: 70, expression: 104, {library("orchestra.trumpets_staccato")}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 100, pan: 60, expression: 104, {library("orchestra.trumpets_sustain")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 64, expression: 100, {library("strings.violins_1")}}}
parts:
{part("cellos_part", "cellos", cellos)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("banjo_part", "banjo", banjo)}
{part("fiddle_part", "fiddle", fiddle)}
{part("harmonica_part", "harmonica", harmonica)}
{part("stabs_part", "stabs", stabs)}
{part("trumpets_part", "trumpets", trumpets)}
{part("strings_part", "strings", strings)}
processing:
  groups:
{chain("cellos", GAIN["cellos"], 50, 0.16, 1.4)}
{chain("bass", GAIN["bass"], 35, 0.08, 1.0)}
{chain("kit", GAIN["kit"], 45, 0.16, 1.2)}
{chain("banjo", GAIN["banjo"], 150, 0.2, 1.4)}
{chain("fiddle", GAIN["fiddle"], 180, 0.26, 2.0)}
{chain("harmonica", GAIN["harmonica"], 200, 0.24, 1.8)}
{chain("stabs", GAIN["stabs"], 150, 0.22, 1.6)}
{chain("trumpets", GAIN["trumpets"], 150, 0.28, 2.0)}
{chain("strings", GAIN["strings"], 200, 0.32, 2.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 12.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -4.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [cellos, bass, kit, banjo]
    tune: [fiddle, harmonica, stabs, trumpets, strings]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
