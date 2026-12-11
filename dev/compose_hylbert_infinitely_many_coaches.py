"""Infinitely Many Coaches: a hot quickstep for Hylbert's Hotel. Writes its
MusicIR v3 score:

    python3 dev/compose_hylbert_infinitely_many_coaches.py scores/active/hylbert_infinitely_many_coaches.music.yaml

Hylbert's Hotel is full, and a coach arrives with infinitely many guests. The
manager asks every guest to move from room n to room 2n, and the newcomers
take the odd rooms. This is the haunted wing's ballroom band
(hylbert_haunted_wing) at its hottest: a quickstep in C minor with a banjo
and a tuba under the stride piano, a clarinet with a Charleston-rhythm tune,
staccato trumpets, a xylophone and the theremin.

In the coach section the hotel's trick is played literally. Every note of
the tune moves from beat t to beat 2t, so the tune plays at half speed over
sixteen bars, each note on a beat, its chords stretched to match; and the
newcomers, the xylophone, take every odd room, the offbeat eighth between
each pair of beats, a chord tone clear of the tune each time. The band under
them never slows. Every melody is original.

176 BPM, 4/4, lightly swung eighths. C minor. 56 bars, about 1:16. Bars
53-56 and 1-4 are one stretch of the band's vamp, so the loop point sits
inside it.
  vamp      1-4    banjo, tuba, piano, kit; trumpet Charlestons
  tune      5-12   the clarinet
  tune2    13-20   the clarinet, the xylophone an octave below, trumpets
  coach    21-36   the tune at half speed; the xylophone in the odd rooms
  tune3    37-44   the clarinet, the theremin above it
  tune4    45-52   everyone
  vamp2    53-56   the vamp, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import (CRASH, HAT, KICK, KIT, OLD_ROOM, PEDAL_HAT, RIDE, SNARE, T, XYLOPHONE, Clip, approach, chain,
                          clear_of, form_yaml, is_tone, library, midi, part, root, sfz_file, stride, surge, swing,
                          theremin_note, tones)
from score_record import write_score

BPM = 176
OUT = Path(sys.argv[1])
rng = random.Random(1935)
LATE = F(3, 5)

FORM = [("vamp", 1, 5), ("tune", 5, 13), ("tune2", 13, 21), ("coach", 21, 37), ("tune3", 37, 45),
        ("tune4", 45, 53), ("vamp2", 53, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

VAMP_PROG = ["Cm", "G7", "Cm", "G7"]
TUNE_PROG = ["Cm", "Cm", "Fm", "G7", "Cm", "Ab7", "G7", "Cm"]
#: In the coach section every chord lasts twice as long, like every note.
COACH_PROG = [c for c in TUNE_PROG for _ in range(2)]
PROG = VAMP_PROG + TUNE_PROG * 2 + COACH_PROG + TUNE_PROG * 2 + VAMP_PROG
assert len(PROG) == END_BAR - 1

#: The house tune, a Charleston on the first beat of its odd bars: (beat, length, note).
TUNE = [
    [(0, 1.5, "G5"), (1.5, 1, "Eb5"), (2.5, 0.5, "D5"), (3, 0.5, "Eb5"), (3.5, 0.5, "G4")],
    [(0, 0.5, "C5"), (0.5, 0.5, "B4"), (1, 0.5, "C5"), (1.5, 0.5, "Eb5"), (2, 1, "G5"), (3, 0.5, "F5"),
     (3.5, 0.5, "Eb5")],
    [(0, 1.5, "Ab5"), (1.5, 1, "F5"), (2.5, 0.5, "E5"), (3, 0.5, "F5"), (3.5, 0.5, "C5")],
    [(0, 0.5, "B4"), (0.5, 0.5, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "Ab5"), (2, 1, "G5"), (3, 1, "F5")],
    [(0, 1.5, "Eb5"), (1.5, 1, "C5"), (2.5, 0.5, "B4"), (3, 0.5, "C5"), (3.5, 0.5, "Eb5")],
    [(0, 0.5, "Gb5"), (0.5, 0.5, "F5"), (1, 0.5, "Eb5"), (1.5, 0.5, "C5"), (2, 1, "Ab4"), (3, 1, "C5")],
    [(0, 0.5, "B4"), (0.5, 0.5, "C5"), (1, 0.5, "D5"), (1.5, 0.5, "F5"), (2, 0.5, "Ab5"), (2.5, 0.5, "G5"),
     (3, 0.5, "F5"), (3.5, 0.5, "D5")],
    [(0, 2, "C5"), (2, 0.5, "G4"), (2.5, 0.5, "B4"), (3, 1, "C5")],
]

clarinet = Clip(rng, 0.003, 3, 50, 94)
xylo = Clip(rng, 0.002, 4, midi("G3"), midi("A#5"))
trumpets = Clip(rng, 0.003, 4, midi("E3"), midi("E6"))
theremin = Clip(rng, 0.0, 2, midi("C4"), midi("C7"))
banjo = Clip(rng, 0.002, 4, midi("D2"), midi("C5"))
tuba = Clip(rng, 0.003, 3, midi("E1"), midi("C4"))
piano = Clip(rng, 0.003, 4, midi("A0"), midi("C8"))
kit = Clip(rng, 0.003, 5)
TUNE_CLIPS = [clarinet, theremin]


def tune_notes(first_bar: int, scale: int = 1):
    """The tune's notes from `first_bar`: (start, length, pitch, on a downbeat). With `scale` 2 every note moves
    from beat t to beat 2t and lasts twice as long."""
    for k, bar in enumerate(TUNE):
        for pos, dur, name in bar:
            at = 4 * k + F(pos).limit_denominator(4)
            start, end = swing(at, LATE), swing(at + F(dur).limit_denominator(4), LATE)
            yield T(first_bar) + scale * start, scale * (end - start), midi(name), pos == 0


def play(first_bar: int, clip: Clip, vel: int, shift: int = 0, scale: int = 1, legato=F(17, 20)):
    for at, length, pitch, downbeat in tune_notes(first_bar, scale):
        clip.note(at, length * legato, pitch + shift, vel + (6 if downbeat else 0))


# ---- The tunes ---------------------------------------------------------------------------------------
for first, vel in ((5, 90), (13, 94), (37, 94), (45, 98)):
    play(first, clarinet, vel)
for first in (13, 45):
    # The xylophone an octave below the clarinet, on the tune's chord tones only: its passing notes would sit
    # in the banjo's register.
    for at, length, pitch, downbeat in tune_notes(first):
        if is_tone(pitch, PROG[first - 1 + int(at - T(first)) // 4]):
            xylo.note(at, length * F(17, 20), pitch - 12, 74 + (6 if downbeat else 0))
for first in (37, 45):
    # The theremin floats over the clarinet: each bar's longest note an octave up, wavering fast.
    for k, bar in enumerate(TUNE):
        pos, dur, name = max(bar, key=lambda e: e[1])
        at = T(first + k) + swing(pos, LATE)
        theremin_note(theremin, at, F(dur).limit_denominator(4), midi(name) + 12, 84, scoop=140, per_beat=6, depth=26)

# ---- The coach: old guests to room 2n, newcomers in the odd rooms -----------------------------------
play(21, clarinet, 92, scale=2, legato=F(9, 10))
step = 0
for beat in range(64):
    at = T(21) + beat + LATE
    n = 21 + beat // 4
    pool = clear_of(TUNE_CLIPS, tones(PROG[n - 1], "D4", "D5"), at, F(1, 3))
    if pool:
        # The newcomers climb and fall through the chord, one room each.
        cycle = pool + pool[-2:0:-1]
        xylo.note(at, F(1, 4), cycle[step % len(cycle)], 78 + (8 if beat % 4 == 0 else 0))
        step += 1

# ---- Trumpet Charlestons -----------------------------------------------------------------------------
for n in range(1, END_BAR):
    section, chord, at = SECTION[n], PROG[n - 1], T(n)
    every = section in ("vamp", "vamp2", "tune4")
    if every or (section in ("tune2", "tune3") and n % 2 == 1) or (section == "coach" and n % 4 == 0):
        for pos in (0, F(3, 2)):
            voicing = clear_of(TUNE_CLIPS, tones(chord, "A3", "C#5")[-3:], at + swing(pos, LATE), F(1, 4))
            if voicing:
                trumpets.note(at + swing(pos, LATE), F(1, 4), voicing, 94 if pos == 0 else 88)

# ---- The band: banjo, tuba, stride piano, a hot kit -------------------------------------------------
for n in range(1, END_BAR):
    chord, at, section = PROG[n - 1], T(n), SECTION[n]
    # Banjo: a strum on every beat, the backbeats harder, each chord clear of the tune.
    for beat in range(4):
        strum = clear_of(TUNE_CLIPS, tones(chord, "G3", "E4")[:4], at + beat, F(1, 2))
        for i, pitch in enumerate(strum):
            banjo.note(at + beat + F(i, 64), F(1, 2), pitch, (74 if beat % 2 else 62) - 2 * i)
    # Tuba: two to the bar, the root and then the fifth, or a step into a new chord.
    r = root(chord, "E1")
    nxt = PROG[n % len(PROG)]
    third_beat = r + 7 if nxt == chord or section == "coach" and n % 2 == 1 else approach(root(nxt, "E1"), chord)
    tuba.note(at, F(3, 2), r, 92)
    tuba.note(at + 2, F(3, 2), third_beat if third_beat >= midi("E1") else third_beat + 12, 86)
    if section not in ("vamp", "vamp2"):
        stride(piano, at, chord, TUNE_CLIPS, 64, 52)
    # Kit: two-beat kick, snare on two and four, the ride (hat in the vamps) with its swung skip.
    cymbal = HAT if section in ("vamp", "vamp2") else RIDE
    for beat in range(4):
        kit.note(at + beat, F(1, 8), cymbal, 66 if beat % 2 else 58)
        if beat % 2 == 1:
            kit.note(at + beat + LATE, F(1, 8), cymbal, 48)
            kit.note(at + beat, F(1, 8), SNARE, 72)
            kit.note(at + beat, F(1, 8), PEDAL_HAT, 52)
        else:
            kit.note(at + beat, F(1, 8), KICK, 70)
    if n + 1 in {a for _, a, _ in FORM} and n + 1 != 53:
        for i in range(6):
            kit.note(at + 2 + F(i, 3), F(1, 8), SNARE, 56 + 6 * i)
    if n in {a for _, a, _ in FORM} and n not in (1, 53):
        kit.note(at, F(1, 2), CRASH, 88)

for clip in (clarinet, xylo, trumpets, theremin, banjo, tuba, piano, kit):
    clip.trim(T(END_BAR))

GAIN = {"clarinet": 8.0, "xylo": 4.0, "trumpets": 0.0, "theremin": -10.0, "banjo": 0.0, "tuba": 2.0, "piano": 0.0,
        "kit": 10.0}
ENERGY = {"vamp": 0.7, "tune": 0.75, "tune2": 0.8, "coach": 0.8, "tune3": 0.85, "tune4": 0.9, "vamp2": 0.7}

score = f"""schema: ambition.musicir.v3
id: hylbert_infinitely_many_coaches
title: Infinitely Many Coaches
description: >-
  A hot quickstep for Hylbert's Hotel: the haunted wing's ballroom band in C
  minor with a banjo and a tuba, a clarinet with a Charleston-rhythm tune,
  staccato trumpets, a xylophone and the theremin. In the middle the hotel
  takes a coach of infinitely many guests: every note of the tune moves from
  beat t to beat 2t, and the xylophone's newcomers take the odd rooms between.
  176 BPM. Generated by dev/compose_hylbert_infinitely_many_coaches.py: edit
  that, not this file.
notes:
  - 'Not yet placed in any room. Kin to hylbert_haunted_wing: the same band and rooms.'
  - 'Form: vamp 1-4, tune 5-12, tune2 13-20, coach 21-36, tune3 37-44, tune4 45-52, vamp2 53-56; 53-56 and 1-4 are one stretch of the vamp.'
  - 'Every melody is original.'
seed: 1935
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: C minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.8)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 106, pan: 50, expression: 110, modulation: 90, {library("vpo.clarinet_solo_perf")}}}
  - {{name: xylo, group: xylo, program: xylophone, volume: 100, pan: 84, expression: 104, {sfz_file(XYLOPHONE)}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 100, pan: 38, expression: 104, {library("orchestra.trumpets_staccato")}}}
  - {{name: theremin, group: theremin, program: lead_calliope, volume: 96, pan: 80, expression: 100, {surge("Templates/Init Sine")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 30, expression: 104, {library("folk.banjo")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 108, pan: 64, expression: 110, {library("orchestra.tuba_sustain")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 44, expression: 104, {library("freepats.salamander_grand")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {KIT}}}
parts:
{part("clarinet_part", "clarinet", clarinet)}
{part("xylo_part", "xylo", xylo)}
{part("trumpets_part", "trumpets", trumpets)}
{part("theremin_part", "theremin", theremin)}
{part("banjo_part", "banjo", banjo)}
{part("tuba_part", "tuba", tuba)}
{part("piano_part", "piano", piano)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("clarinet", GAIN["clarinet"], 150, 0.2, 1.6, OLD_ROOM)}
{chain("xylo", GAIN["xylo"], 200, 0.2, 1.4)}
{chain("trumpets", GAIN["trumpets"], 120, 0.22, 1.6, OLD_ROOM)}
{chain("theremin", GAIN["theremin"], 200, 0.3, 2.0, OLD_ROOM)}
{chain("banjo", GAIN["banjo"], 120, 0.16, 1.4, OLD_ROOM)}
{chain("tuba", GAIN["tuba"], 30, 0.1, 1.2)}
{chain("piano", GAIN["piano"], 50, 0.18, 1.6, OLD_ROOM)}
{chain("kit", GAIN["kit"], 50, 0.16, 1.4, OLD_ROOM)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.5, drive: 0.95, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [banjo, tuba, piano, kit, trumpets, xylo]
    tune: [clarinet, theremin]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
