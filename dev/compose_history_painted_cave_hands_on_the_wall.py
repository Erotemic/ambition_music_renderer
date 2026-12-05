"""Hands on the Wall: the painted cave room of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_painted_cave_hands_on_the_wall.py scores/active/history_painted_cave_hands_on_the_wall.music.yaml

The painted cave is people at work by torchlight, blowing ochre around
their own hands, drawing horses on the stone thirty thousand years ago.
A swung groove on struck things: the tune on a marimba (hands striking), a
warm electric piano, an upright bass, hand claps on two and four, and a
slit drum and a shaker for the stone. Every melody is original.

Jon, 2026-11-25 (5.9): "Doesn't feel like enough of a game tune." The
first version was lo-fi at 78 with the tune on a recorder from bar 13;
here it moves at 100, the tune starts at bar 5 on the marimba, a clean
guitar doubles it the second time, the beat has a real
snare and the claps, and a clap break gives the hands their own bars.

100 BPM, 4/4, the sixteenths swung. F major. Form, 32 bars, about 1:17.
The whole file loops; bar 32's C9 leads to bar 1:
  intro    1-4    the electric piano and the shaker
  draw     5-12   the beat comes in under the marimba's tune
  carve    13-20  the tune again, the guitar under it, the claps
  hands    21-24  the break: claps and the slit drum trade
  torch    25-28  the beat drops: the marimba with the keys
  outro    29-32  the beat, and C9 to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 100
OUT = Path(sys.argv[1])
rng = random.Random(30000)
SWING = F(1, 3)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: General MIDI drum notes, as the Muldjord kit maps them.
KICK, SNARE, SIDE, HAT, PEDAL_HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 37, 42, 44, 46, 49, 51
#: VCSL Claps: 60 and 61 (the Muldjord kit has no clap).
CLAP, CLAP_2 = 60, 61


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0):
        self.events: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def sw(beat) -> F:
    """A position in sixteenths moved to its swung place: the second and
    fourth sixteenth of each beat land late."""
    b = F(beat).limit_denominator(16)
    whole = b.numerator // b.denominator
    part = b - whole
    return whole + {F(1, 4): SWING, F(3, 4): F(1, 2) + SWING}.get(part, part)


def T(n: int) -> F:
    """The first beat of bar n, in beats."""
    return F((n - 1) * 4)


SECTION = {n: ("intro" if n <= 4 else "draw" if n <= 12 else "carve" if n <= 20 else "hands" if n <= 24
               else "torch" if n <= 28 else "outro") for n in range(1, 33)}
LOOP = ["Fmaj7", "Am7", "Bbmaj7", "C9"]
PROG = LOOP * 8
VOICE = {"Fmaj7": ["A3", "C4", "E4", "G4"], "Am7": ["G3", "C4", "E4", "A4"], "Bbmaj7": ["A3", "D4", "F4", "G4"],
         "C9": ["Bb3", "D4", "E4", "G4"]}
ROOT = {"Fmaj7": "F", "Am7": "A", "Bbmaj7": "Bb", "C9": "C"}

keys = Clip(0.006, 5)
bass = Clip(0.005, 4)
lead = Clip(0.004, 4)        # the marimba
guitar = Clip(0.004, 3)
claps = Clip(0.004, 6)
kit = Clip(0.005, 6)
shaker = Clip(0.003, 8)
slit = Clip(0.004, 5)

for n in range(1, 33):
    chord, section = PROG[n - 1], SECTION[n]
    t = T(n)
    # The keys: the chord just after the beat, and again on the "and" of 3, a little late.
    keys.note(t + F(1, 16), F(3, 2), VOICE[chord], 66)
    keys.note(t + sw(F(5, 2)) + F(1, 32), F(1), VOICE[chord][1:], 58)
    if section != "intro":
        root = midi(f"{ROOT[chord]}2")
        if root > midi("E2"):
            root -= 12
        bass.note(t, F(3, 2), root, 90)
        bass.note(t + sw(F(7, 4)), F(1, 4), root + 12, 70)
        bass.note(t + 2 + F(1, 2), F(1), root + 7, 80)
    for s in range(16):
        shaker.note(t + sw(F(s, 4)), F(1, 8), 60, 50 + (14 if s % 2 == 0 else 0))

#: The tune: (beat, length, note), eight bars.
TUNE = [
    [(0, 1, "C5"), (1, 0.5, "A4"), (1.5, 0.5, "C5"), (2, 2, "E5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "C5"), (1, 1, "A4"), (2, 1.5, "G4"), (3.5, 0.5, "A4")],
    [(0, 1, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "E5"), (2, 1.5, "D5"), (3.5, 0.5, "C5")],
    [(0, 3, "G4"), (3, 0.5, "A4"), (3.5, 0.5, "Bb4")],
    [(0, 1, "C5"), (1, 0.5, "A4"), (1.5, 0.5, "C5"), (2, 1, "F5"), (3, 1, "E5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "E5"), (1, 1, "C5"), (2, 2, "A4")],
    [(0, 1, "Bb4"), (1, 0.5, "D5"), (1.5, 0.5, "F5"), (2, 1, "A5"), (3, 1, "G5")],
    [(0, 3, "E5"), (3, 1, "D5")],
]
for first, rows in ((5, TUNE), (13, TUNE), (25, TUNE[4:])):
    for k, bar in enumerate(rows):
        for pos, length, name in bar:
            lead.note(T(first + k) + sw(F(pos)), min(F(length), F(3, 2)), name, 84 + (6 if pos == 0 else 0))
            if first == 13:
                guitar.note(T(first + k) + sw(F(pos)), F(length) * F(9, 10), midi(name), 76)  # above the keys
# The slit drum answers the tune: two notes at each bar's end; in the break it trades with the claps.
for n in list(range(13, 21)) + list(range(21, 25)):
    root = midi(f"{ROOT[PROG[n - 1]]}3")
    slit.note(T(n) + 3, F(1, 2), 60 + (n % 2), 76)
    slit.note(T(n) + sw(F(7, 2)), F(1, 2), 61 - (n % 2), 70)

# ---- The beat: swung, the snare late, the claps with it ----------------------------------------------
for n in range(1, 33):
    t, section = T(n), SECTION[n]
    if section in ("intro", "torch"):
        continue
    if section == "hands":
        # The break: the hands' own rhythm, a kick under it.
        for pos in (0, F(3, 4), F(3, 2), 2, F(5, 2), F(11, 4), F(7, 2)):
            claps.note(t + sw(pos), F(1, 4), CLAP if pos in (0, 2) else CLAP_2, 96 if pos in (0, 2) else 84)
        kit.note(t, F(1, 2), KICK, 96)
        kit.note(t + 2, F(1, 2), KICK, 88)
        continue
    kit.note(t, F(1, 2), KICK, 98)
    kit.note(t + sw(F(3, 4)), F(1, 4), KICK, 78)
    kit.note(t + sw(F(9, 4)), F(1, 4), KICK, 78)
    kit.note(t + sw(F(5, 2)), F(1, 2), KICK, 90)
    back = SIDE if section == "draw" else SNARE
    kit.note(t + 1 + F(1, 24), F(1, 2), back, 96)
    kit.note(t + 3 + F(1, 24), F(1, 2), back, 100)
    if section in ("carve", "outro"):
        claps.note(t + 1 + F(1, 24), F(1, 2), CLAP, 88)
        claps.note(t + 3 + F(1, 24), F(1, 2), CLAP_2, 92)
    for e in range(8):
        kit.note(t + sw(F(e, 2)), F(1, 8), HAT, 60 + (10 if e % 2 == 0 else 0))
    if n in (5, 13, 29):
        kit.note(t, F(2), CRASH, 90)

END_BAR = 33
for clip in (keys, bass, lead, guitar, kit, claps, shaker, slit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def chain(group: str, highpass: int, wet: float, decay: float) -> str:
    rev = f"\n        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}" if wet else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {highpass}}}{rev}"
            f"\n        - {{processor: gain, gain_db: {GAIN[group]}}}")


#: group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"keys": -2.0, "bass": 1.0, "lead": 16.0, "guitar": 0.0, "drums": 1.0, "perc": 14.0, "claps": 10.0}
score = f"""schema: ambition.musicir.v3
id: history_painted_cave_hands_on_the_wall
title: Hands on the Wall
description: >-
  The painted cave of the History dimension: people at work by torchlight,
  blowing ochre around their own hands and drawing horses on the stone.
  A swung groove on struck things: the tune on a marimba, a clean guitar
  under its repeat, warm electric piano, upright bass, hand claps, and a
  slit drum and a shaker for the stone. F major, 100 BPM. Generated by
  dev/compose_history_painted_cave_hands_on_the_wall.py: edit that, not this file.
notes:
  - 'Form: intro 1-4, draw 5-12, carve 13-20, hands 21-24, torch 25-28, outro 29-32; the C9 of bar 32 leads to bar 1.'
  - 'Every melody here is original.'
  - 'Layered for a room: bed (keys, bass, drums, perc), tune (lead, guitar).'
seed: 30000
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: F major
end: {{bar: {END_BAR}, beat: 1}}
form:
  - {{id: intro, from: {{bar: 1, beat: 1}}, to: {{bar: 5, beat: 1}}, energy: 0.25, density: 0.3, loopable: true, role: 'the keys and the shaker'}}
  - {{id: draw, from: {{bar: 5, beat: 1}}, to: {{bar: 13, beat: 1}}, energy: 0.6, density: 0.6, loopable: true, role: 'the beat under the marimba tune'}}
  - {{id: carve, from: {{bar: 13, beat: 1}}, to: {{bar: 21, beat: 1}}, energy: 0.75, density: 0.7, loopable: true, role: 'the tune with the guitar and the claps'}}
  - {{id: hands, from: {{bar: 21, beat: 1}}, to: {{bar: 25, beat: 1}}, energy: 0.6, density: 0.5, loopable: true, role: 'claps and slit drum'}}
  - {{id: torch, from: {{bar: 25, beat: 1}}, to: {{bar: 29, beat: 1}}, energy: 0.4, density: 0.35, loopable: true, role: 'the marimba with the keys'}}
  - {{id: outro, from: {{bar: 29, beat: 1}}, to: {{bar: {END_BAR}, beat: 1}}, energy: 0.45, density: 0.5, loopable: true, role: 'the beat, C9 to bar 1'}}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: keys, group: keys, program: electric_piano_1, volume: 104, pan: 56, expression: 104, {sfz("epiano.rhodes")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 112, pan: 64, expression: 112, {sfz("bass.upright")}}}
  - {{name: lead, group: lead, program: marimba, volume: 104, pan: 70, expression: 106, instrument_backend: {{kind: sfz, sfz_glob: '**/VSCO-2-CE-SFZ/Marimba.sfz', settings: {{fold_to_range: false}}}}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 100, pan: 40, expression: 106, controls: {{100: 0, 107: 0}}, instrument_backend: {{kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {{fold_to_range: false}}}}}}
  - {{name: kit, group: drums, is_drum: true, volume: 112, pan: 64, expression: 110, {sfz("drums.muldjord")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 58, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claps")}}}
  - {{name: shaker, group: perc, is_drum: true, volume: 90, pan: 84, expression: 94, {vcsl("Idiophones/Struck Idiophones/Shaker, Small")}}}
  - {{name: slit, group: perc, is_drum: true, volume: 100, pan: 40, expression: 104, {vcsl("Idiophones/Struck Idiophones/Slit Drum")}}}
parts:
{part("keys_part", "keys", keys)}
{part("bass_part", "bass", bass)}
{part("lead_part", "lead", lead)}
{part("guitar_part", "guitar", guitar)}
{part("kit_part", "kit", kit)}
{part("claps_part", "claps", claps)}
{part("shaker_part", "shaker", shaker)}
{part("slit_part", "slit", slit)}
processing:
  groups:
{chain("keys", 100, 0.2, 1.8)}
{chain("bass", 35, 0, 0)}
{chain("lead", 150, 0.22, 2.0)}
{chain("guitar", 150, 0.2, 1.8)}
{chain("drums", 30, 0.08, 0.9)}
{chain("perc", 200, 0.3, 2.6)}
    claps:
      chain:
        - {{processor: highpass, cutoff_hz: 200}}
        - {{processor: compressor, threshold_db: -26.0, ratio: 6.0, attack_ms: 0.5, release_ms: 60.0, makeup_db: 0.0}}
        - {{processor: reverb, wet: 0.24, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {GAIN["claps"]}}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: lowpass, cutoff_hz: 8000}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.5, attack_ms: 12.0, release_ms: 140.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.15}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [keys, bass, drums, claps, perc]
    tune: [lead, guitar]
  sections:
    - {{id: song, form: [intro, draw, carve, hands, torch, outro], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
