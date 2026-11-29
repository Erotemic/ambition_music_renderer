"""Solstice Stones: the Europe floor of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_europe_solstice_stones.py scores/active/history_europe_solstice_stones.music.yaml

The floor runs from Ice Age Europe through the first farmers and the
megalith builders to the Celtic frontier and the Viking north. Jon on the
first version (5.1): "It's so heavy and such a downer. It feels so
self-serious, and doesn't give me comfort of home feel much, it just
doesn't feel like a good fit for the game." It was a slow E Dorian piece
with a bone flute, a men's chant and a held drone.

This version is the comfort of home: a folk band playing a jig by the
fire. A tin whistle (a soprano recorder) and a fiddle trade the tunes, an
acoustic guitar strums the jig rhythm, a bodhran (the frame drum) and a
light kit keep it bouncing, an upright bass walks the roots, and in the
middle the band sits down for a gentler tune on the harp and the fiddle.
Every melody is original.

6/8 at a dotted quarter of 56 (168 quarter notes a minute). D major. 96
bars, about 1:43. The guitar, bass, bodhran and kit play everywhere but
the hearth, so the loop point is the band changing tunes, as at bar 17:
the third A ends on D and the whistle starts the first A again.
  a       1-16   the A tune on the whistle, played twice
  b      17-32   the B tune on the fiddle, the whistle joins in harmony
  hearth 33-48   the band sits down: the harp and the fiddle, a gentler tune
  a2     49-64   the A tune, fiddle and whistle together, the band back in
  b2     65-80   the B tune, whistle and fiddle in harmony
  a3     81-96   the A tune on the fiddle, the whistle a third under
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 168
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(3200)  # about 3200 BC: the first great stone circles

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, CRASH, RIDE = 36, 38, 42, 49, 51
#: VCSL Frame Drum: 61 the large head open, 62 muted, 64 the small head.
BODH_OPEN, BODH_MUTE, BODH_SMALL = 61, 62, 64


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0, lo: int = 0, hi: int = 127):
        self.events: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter
        self.lo, self.hi = lo, hi

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        keys = [p if isinstance(p, int) else midi(p) for p in pitches]
        for k in keys:
            if not self.lo <= k <= self.hi:
                raise ValueError(f"key {k} at beat {float(at)} is outside {self.lo}-{self.hi}")
        self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return BAR * (n - 1)


FORM = [("a", 1, 17), ("b", 17, 33), ("hearth", 33, 49), ("a2", 49, 65), ("b2", 65, 81), ("a3", 81, 97)]
END_BAR = 97
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

A_PROG = ["D", "G", "D", "A", "D", "G", "A", "D"]
B_PROG = ["G", "D", "Em", "A", "G", "D", "A", "D"]
C_PROG = ["Bm", "G", "D", "A", "Bm", "G", "Em", "A"]
PROG = (A_PROG * 2 + B_PROG * 2 + C_PROG * 2 + A_PROG * 2 + B_PROG * 2 + A_PROG * 2)
assert len(PROG) == END_BAR - 1
CHORD = {"D": ["D", "F#", "A"], "G": ["G", "B", "D"], "A": ["A", "C#", "E"], "Em": ["E", "G", "B"],
         "Bm": ["B", "D", "F#"]}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def eighths(*names):
    """A bar of six eighths; '-' holds the note before it one eighth longer."""
    out = []
    for k, name in enumerate(names):
        if name == "-":
            pos, dur, n = out[-1]
            out[-1] = (pos, dur + 0.5, n)
        else:
            out.append((k * 0.5, 0.5, name))
    return out


# ---- Tunes (quarter-note beats in a bar of three) -------------------------------------------------------
A_TUNE = [
    eighths("F#5", "A5", "A5", "D6", "A5", "F#5"),
    eighths("G5", "B5", "B5", "D6", "B5", "G5"),
    eighths("F#5", "A5", "D6", "E6", "F#6", "E6"),
    eighths("D6", "C#6", "B5", "A5", "-", "-"),
    eighths("F#5", "A5", "A5", "D6", "A5", "F#5"),
    eighths("G5", "B5", "D6", "G6", "F#6", "E6"),
    eighths("F#6", "E6", "D6", "C#6", "B5", "C#6"),
    eighths("D6", "-", "A5", "F#5", "-", "E5"),
]
B_TUNE = [
    eighths("B5", "D6", "D6", "G6", "D6", "B5"),
    eighths("A5", "D6", "D6", "F#6", "D6", "A5"),
    eighths("G5", "B5", "E6", "G6", "E6", "B5"),
    eighths("A5", "C#6", "E6", "A6", "-", "-"),
    eighths("B5", "D6", "G6", "F#6", "E6", "D6"),
    eighths("A5", "D6", "F#6", "E6", "D6", "B5"),
    eighths("A5", "B5", "C#6", "E6", "D6", "C#6"),
    eighths("D6", "-", "-", "C#6", "B5", "A5"),
]
C_TUNE = [
    [(0, 1.5, "F#5"), (1.5, 1, "D5"), (2.5, 0.5, "E5")],
    [(0, 1, "D5"), (1, 0.5, "B4"), (1.5, 1.5, "D5")],
    [(0, 1.5, "A5"), (1.5, 1, "F#5"), (2.5, 0.5, "A5")],
    [(0, 3, "E5")],
    [(0, 1, "F#5"), (1, 0.5, "G5"), (1.5, 1.5, "A5")],
    [(0, 1, "B5"), (1, 0.5, "A5"), (1.5, 1.5, "G5")],
    [(0, 1, "E5"), (1, 0.5, "F#5"), (1.5, 1, "G5"), (2.5, 0.5, "E5")],
    [(0, 1.5, "E5"), (1.5, 1, "C#5"), (2.5, 0.5, "E5")],
]

whistle = Clip(0.003, 4, 72, 98)        # VCSL Baroque Soprano Recorder: C5 to D7
fiddle = Clip(0.004, 4, midi("G3"), midi("E7"))
harp = Clip(0.003, 3, 28, 102)
guitar = Clip(0.0, 3, midi("E2"), midi("E6"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
bodhran = Clip(0.004, 4, 60, 65)
kit = Clip(0.002, 4)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(17, 20)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            at = T(first_bar + k) + F(pos).limit_denominator(12)
            strong = pos in (0, 1.5)
            clip.note(at, F(dur).limit_denominator(12) * legato, midi(name) + shift, vel + (8 if strong else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0):
    """A second part under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord))
            if under + shift < clip.lo:
                continue  # below the instrument: the harmony rests for that note
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * F(17, 20),
                      under + shift, vel + (8 if pos in (0, 1.5) else 0))


play(A_TUNE * 2, 1, whistle, 90)
play(B_TUNE * 2, 17, fiddle, 92, -12)
harmony_under(B_TUNE, 25, whistle, 80)
play(C_TUNE * 2, 33, fiddle, 90, legato=F(19, 20))
play(A_TUNE * 2, 49, fiddle, 92, -12)
play(A_TUNE * 2, 49, whistle, 88)
play(B_TUNE * 2, 65, whistle, 90)
harmony_under(B_TUNE * 2, 65, fiddle, 84, -12)
play(A_TUNE * 2, 81, fiddle, 94, -12)
harmony_under(A_TUNE * 2, 81, whistle, 80)

# ---- The harp: arpeggios in the hearth, and a ripple at the top of each tune --------------------------------
SHAPE = {"D": ["D3", "A3", "D4", "F#4", "A4", "D5"], "G": ["G2", "D3", "G3", "B3", "D4", "G4"],
         "A": ["A2", "E3", "A3", "C#4", "E4", "A4"], "Em": ["E3", "B3", "E4", "G4", "B4", "E5"],
         "Bm": ["B2", "F#3", "B3", "D4", "F#4", "B4"]}
for n in range(33, 49):
    shape = [midi(x) for x in SHAPE[PROG[n - 1]]]
    for k, idx in enumerate((0, 1, 2, 3, 4, 3)):
        harp.note(T(n) + F(k, 2), min(F(3, 2), BAR - F(k, 2)), shape[idx], 76 if k in (0, 3) else 66)

# ---- The guitar: the jig strum, down on the strong eighths ------------------------------------------------
GSHAPE = {"D": ["D3", "A3", "D4", "F#4"], "G": ["G2", "B2", "D3", "G3", "D4"], "A": ["A2", "E3", "A3", "C#4", "E4"],
          "Em": ["E2", "B2", "E3", "G3", "B3"], "Bm": ["B2", "F#3", "B3", "D4"]}
STRUM = [(0, "down", 0), (0.5, "up", -14), (1, "down", -10), (1.5, "down", -2), (2, "up", -14), (2.5, "down", -10)]
for n in range(1, END_BAR):
    section, t, chord = SECTION[n], T(n), PROG[n - 1]
    notes = [midi(x) for x in GSHAPE[chord]]
    soft = section == "hearth"
    for pos, way, dv in STRUM:
        if soft and pos not in (0, 1.5):
            continue
        order = notes if way == "down" else list(reversed(notes[1:]))
        for s, pitch in enumerate(order):
            at = t + F(pos) + F(s, 120)
            ring = min(F(1, 2) if way == "up" else F(1), t + BAR - at)  # no strum rings into the next chord
            guitar.note(at, ring, pitch, (66 if soft else 78) + dv)

# ---- Bass, bodhran and kit --------------------------------------------------------------------------------
BASS_ROOT = {"D": "D2", "G": "G1", "A": "A1", "Em": "E2", "Bm": "B1"}
for n in range(1, END_BAR):
    section, t, chord = SECTION[n], T(n), PROG[n - 1]
    r = midi(BASS_ROOT[chord])
    fifth = r + 7
    soft = section == "hearth"
    bass.note(t, F(1), r, 96 if not soft else 84)
    bass.note(t + F(3, 2), F(1), fifth if n % 2 else r, 88 if not soft else 76)
    # The bodhran: the big beats open, the eighths between muted, and a roll at the end of each eight bars.
    for k in range(6):
        pos = F(k, 2)
        if k in (0, 3):
            bodhran.note(t + pos, F(1, 2), BODH_OPEN, (96 if k == 0 else 90) - (14 if soft else 0))
        elif not soft:
            bodhran.note(t + pos, F(1, 2), BODH_MUTE, 70 + (8 if k == 5 else 0))
    if n % 8 == 0 and not soft:
        for k in range(6):
            bodhran.note(t + F(3, 2) + F(k, 4), F(1, 4), BODH_SMALL if k % 2 else BODH_MUTE, 68 + 4 * k)
    if section != "hearth":
        loud = 80 if section in ("a", "b") else 84
        if n in (1, 17, 49, 65, 81):
            kit.note(t, F(2), CRASH, loud + 18)
        kit.note(t, F(1, 8), KICK, loud + 10)
        kit.note(t + F(3, 2), F(1, 8), SNARE, loud + 4)
        if n % 2 == 0:
            kit.note(t + F(5, 2), F(1, 8), KICK, loud - 6)
        for k in range(6):
            if n in (1, 17, 49, 65, 81) and k == 0:
                continue
            kit.note(t + F(k, 2), F(1, 8), HAT, loud - (18 if k % 3 else 6))

for clip in (whistle, fiddle, harp, guitar, bass, bodhran, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"whistle": 8.0, "fiddle": 10.0, "harp": 8.0, "guitar": 0.0, "bass": 4.0, "bodhran": 4.0, "kit": 2.0}
ENERGY = {"a": 0.75, "b": 0.8, "hearth": 0.55, "a2": 0.9, "b2": 0.9, "a3": 0.85}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


PERC_COMP = "        - {processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 2.0, release_ms: 80.0, makeup_db: 0.0, knee_db: 4.0}\n"

score = f"""schema: ambition.musicir.v3
id: history_europe_solstice_stones
title: Solstice Stones
description: >-
  The Europe floor of the History dimension, from the painted caves to the
  Viking north: a folk band playing a jig by the fire. Tin whistle and fiddle
  trade the tunes, an acoustic guitar strums the jig, a bodhran and a light
  kit keep it bouncing, an upright bass walks the roots, and in the middle the
  band sits down for a gentler tune on harp and fiddle. D major, 6/8 at 168
  quarter notes a minute. Generated by
  dev/compose_history_europe_solstice_stones.py: edit that, not this file.
notes:
  - 'Jon, 2026-11-03: "I also think we will want new music for different locations in the history dimension." This cue plays on the Europe floor.'
  - 'Jon on the first version: "doesn''t give me comfort of home feel much". This one is a fireside jig.'
  - 'Form: a 1-16, b 17-32, hearth 33-48, a2 49-64, b2 65-80, a3 81-96. Guitar, bass, bodhran and kit play everywhere but the hearth; bar 96 hands to the whistle''s A as bar 16 hands to the fiddle''s B.'
  - 'Every melody is original. The first version (slow E Dorian with a bone flute and a chant) is scores/archive/history_europe_solstice_stones_v1.music.yaml.'
  - 'The acoustic guitar is silent unless CC100 is up; it is set to 126.'
seed: 3200
timebase: {{ppq: 960}}
meter: 6/8
tempo: {BPM}
key: D major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: whistle, group: whistle, program: recorder, volume: 100, pan: 50, expression: 104, {vcsl("Aerophones/Edge-blown Aerophones/Baroque Soprano Recorder - Sustain")}}}
  - {{name: fiddle, group: fiddle, program: violin, volume: 110, pan: 78, expression: 112, controls: {{1: 100}}, {sfz("vpo.violin_solo_perf")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 104, pan: 40, expression: 108, {sfz("folk.harp")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 104, pan: 30, expression: 106, controls: {{100: 126}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.upright")}}}
  - {{name: bodhran, group: bodhran, is_drum: true, volume: 106, pan: 60, expression: 108, {vcsl("Membranophones/Struck Membranophones/Frame Drum")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {sfz("drums.muldjord")}}}
parts:
{part("whistle_part", "whistle", whistle)}
{part("fiddle_part", "fiddle", fiddle)}
{part("harp_part", "harp", harp)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("bodhran_part", "bodhran", bodhran)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("whistle", 300, 0.16, 1.4)}
{chain("fiddle", 180, 0.18, 1.5)}
{chain("harp", 60, 0.2, 1.8)}
{chain("guitar", 90, 0.12, 1.2)}
{chain("bass", 35, 0.04, 0.8)}
{chain("bodhran", 40, 0.1, 1.0, PERC_COMP)}
{chain("kit", 30, 0.08, 0.9)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -4.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, bass, bodhran, kit, harp]
    tune: [whistle, fiddle]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 3 * 60 / BPM:.0f} s")
