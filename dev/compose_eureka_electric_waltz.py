"""Eureka: the science dimension's institute town. Writes its MusicIR v3 score:

    python3 dev/compose_eureka_electric_waltz.py scores/active/eureka_electric_waltz.music.yaml

Eureka's streets and buildings (the gate court, the quad, the steam plant,
the first lab, the collider, the test range, the elevator station) played
a_possible_morning, Hobford's morning theme. Eureka is an inventors' town:
Tesseract's coil hall, Stargan's dome, the Science Horse reading the news.
So it gets an electric waltz from a world's fair of the 1890s: oom-pah-pah
strings over a pizzicato bass, a harp, a celesta (new in 1886), flute and
oboe with the tunes, and in the middle the coil lab switched on, a synth
arpeggio sparking over the waltz with a glockenspiel. Every melody is
original.

150 quarter notes a minute, 3/4. G major, its B strain in D. 80 bars,
1:36. Bars 73-80 and 1-8 are the same oom-pah-pah, so the loop point sits
inside it.
  intro     1-8    the oom-pah-pah, a celesta sparkle
  a         9-24   the flute
  b        25-40   the oboe, in D
  spark    41-56   the coil lab: arpeggios and glockenspiel
  a2       57-72   flute and oboe in thirds
  intro2   73-80   the oom-pah-pah, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 150
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1893)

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


FORM = [("intro", 1, 9), ("a", 9, 25), ("b", 25, 41), ("spark", 41, 57), ("a2", 57, 73), ("intro2", 73, 81)]
END_BAR = 81
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
INTRO_PROG = ["G", "G", "C", "C", "G", "G", "D7", "D7"]
A_PROG = ["G", "G", "D7", "D7", "D7", "D7", "G", "G", "G", "G", "C", "C", "G", "D7", "G", "G"]
B_PROG = ["D", "D", "A7", "A7", "A7", "A7", "D", "D", "Bm", "Bm", "Em", "Em", "A7", "A7", "D7", "D7"]
SPARK_PROG = ["Em", "Em", "C", "C", "G", "G", "D7", "D7", "Em", "Em", "C", "C", "Am", "Am", "D7", "D7"]
PROG = INTRO_PROG + A_PROG + B_PROG + SPARK_PROG + A_PROG + INTRO_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"G": ["G", "B", "D"], "C": ["C", "E", "G"], "D7": ["D", "F#", "A", "C"], "D": ["D", "F#", "A"],
         "A7": ["A", "C#", "E", "G"], "Bm": ["B", "D", "F#"], "Em": ["E", "G", "B"], "Am": ["A", "C", "E"]}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


A_TUNE = [
    [(0, 2, "B5"), (2, 1, "A5")], [(0, 1, "G5"), (1, 1, "D5"), (2, 1, "G5")],
    [(0, 2, "A5"), (2, 1, "F#5")], [(0, 3, "C6")],
    [(0, 1, "A5"), (1, 1, "F#5"), (2, 1, "D5")], [(0, 1, "E5"), (1, 1, "F#5"), (2, 1, "A5")],
    [(0, 2, "G5"), (2, 1, "B5")], [(0, 3, "D6")],
    [(0, 2, "B5"), (2, 1, "A5")], [(0, 1, "G5"), (1, 1, "B5"), (2, 1, "D6")],
    [(0, 2, "E6"), (2, 1, "C6")], [(0, 1, "G5"), (1, 1, "E5"), (2, 1, "C5")],
    [(0, 2, "D5"), (2, 1, "G5")], [(0, 2, "F#5"), (2, 1, "A5")],
    [(0, 1, "B5"), (1, 1, "A5"), (2, 1, "B5")], [(0, 3, "G5")],
]
B_TUNE = [
    [(0, 1, "F#5"), (1, 1, "A5"), (2, 1, "D6")], [(0, 2, "A5"), (2, 1, "F#5")],
    [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "C#6")], [(0, 3, "A5")],
    [(0, 1, "G5"), (1, 1, "E5"), (2, 1, "C#5")], [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "A5")],
    [(0, 2, "F#5"), (2, 1, "D5")], [(0, 3, "A5")],
    [(0, 1, "B5"), (1, 1, "D6"), (2, 1, "F#5")], [(0, 2, "D6"), (2, 1, "B5")],
    [(0, 1, "G5"), (1, 1, "B5"), (2, 1, "E6")], [(0, 3, "B5")],
    [(0, 1, "C#6"), (1, 1, "A5"), (2, 1, "E5")], [(0, 2, "G5"), (2, 1, "E5")],
    [(0, 1, "F#5"), (1, 1, "A5"), (2, 1, "C6")], [(0, 3, "A5")],
]

flute = Clip(0.004, 3, midi("C4"), midi("C7"))
oboe = Clip(0.004, 3, midi("Bb3"), midi("A6"))
strings = Clip(0.003, 3, midi("C3"), midi("C6"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
harp = Clip(0.003, 3, 28, 102)
celesta = Clip(0.002, 3, 60, 108)
spark = Clip(0.0, 3, midi("C4"), midi("C7"))
glock = Clip(0.0, 3, midi("C5"), midi("C6"))


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0):
    """A second part under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord))
            if under + shift < clip.lo:
                continue
            clip.note(T(first_bar + k) + F(pos), F(dur) * F(9, 10), under + shift, vel + (6 if pos == 0 else 0))


play(A_TUNE, 9, flute, 88)
play(B_TUNE, 25, oboe, 90)
play(A_TUNE, 57, flute, 90)
harmony_under(A_TUNE, 57, oboe, 80)


def clear_of_tune(pitches: list[int], at: F, dur: F) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (flute, oboe) for t, d, ps, _ in clip.events if t < at + dur and at < t + d for p in ps}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


# ---- The coil lab: arpeggios up and down two octaves, a glockenspiel on each downbeat -------------------
for n in range(41, 57):
    chord, t = PROG[n - 1], T(n)
    run = tones(chord, "E4", "E6")
    up = (n - 41) % 2 == 0
    seq = run[:6] if up else list(reversed(run[-6:]))
    for i, pitch in enumerate(seq):
        spark.note(t + F(i, 2), F(1, 2), pitch, 70 + (10 if i == 0 else 0))
    glock.note(t, F(1), tones(chord, "C5", "C6")[-1], 66)
    # The oboe holds the chord's top line, a long note a bar.
    oboe.note(t, BAR * F(9, 10), tones(chord, "G4", "E5")[-1], 74)

# ---- Celesta: a sparkle in the intros, and a bell at the end of each strain ----------------------------
for n in (2, 4, 6, 8, 74, 76, 78, 80, 24, 72):
    chord, t = PROG[n - 1], T(n)
    top = tones(chord, "D6", "D7")
    for k, pitch in enumerate(reversed(top[:3])):
        at = t + 1 + F(k, 2)
        if clear_of_tune([pitch], at, F(1, 2)):
            celesta.note(at, F(1), pitch, 64 - 4 * k)

# ---- The waltz: a pizzicato root on one, strings on two and three, the harp rolling each downbeat -------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    r = root(chord)
    fifth = r + 7 if is_tone(r + 7, chord) else r + 12
    bass.note(t, F(4, 5), r if n % 2 else (fifth if fifth <= midi("G3") else r), 88)
    voicing = clear_of_tune(tones(chord, "D4", "C5")[:3], t + 1, F(2))
    for beat in (1, 2):
        if voicing:
            strings.note(t + beat, F(1, 2), voicing, 64 if section in ("intro", "intro2") else 58)
    if section == "spark":
        strings.note(t, BAR * F(9, 10), clear_of_tune(tones(chord, "G3", "B3")[:1], t, BAR) or [r + 24], 54)
    roll = [p for p in tones(chord, "G2", "G4")][:5]
    ring = F(3, 2)
    roll = clear_of_tune(roll, t, ring)
    for k, pitch in enumerate(roll):
        harp.note(t + F(k, 12), ring - F(k, 12), pitch, 66 - 2 * k)

for clip in (flute, oboe, strings, bass, harp, celesta, spark, glock):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def sonatina(name: str) -> str:
    return ("instrument_backend: {kind: sfz, optional: false, sfz: '/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/"
            f"sso-4.0/Sonatina Symphonic Orchestra/Percussion/{name}.sfz'}}")


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"flute": 9.0, "oboe": 9.0, "strings": 7.0, "bass": -1.0, "harp": 5.0, "celesta": 4.0, "spark": -19.0,
        "glock": 6.0}
ENERGY = {"intro": 0.45, "a": 0.6, "b": 0.6, "spark": 0.7, "a2": 0.65, "intro2": 0.45}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: eureka_electric_waltz
title: The Electric Waltz
description: >-
  Eureka, the science dimension's inventors' town: an electric waltz from a
  world's fair of the 1890s. Oom-pah-pah strings over a pizzicato bass, a
  harp, a celesta, flute and oboe with the tunes, and in the middle the coil
  lab switched on, a synth arpeggio sparking over the waltz. G major, 3/4
  at 150. Generated by dev/compose_eureka_electric_waltz.py: edit that, not
  this file.
notes:
  - 'Eureka''s rooms (eureka_gate_court, quad, elevator_station, test_range, steam_plant, first_lab, collider) played a_possible_morning, Hobford''s morning theme; this is their own cue.'
  - 'Form: intro 1-8, a 9-24, b 25-40, spark 41-56, a2 57-72, intro2 73-80; 73-80 and 1-8 are the same oom-pah-pah.'
  - 'Every melody is original.'
seed: 1893
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: G major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: flute, group: flute, program: flute, volume: 102, pan: 72, expression: 106, {sfz("vpo.flute_solo_perf")}}}
  - {{name: oboe, group: oboe, program: oboe, volume: 100, pan: 56, expression: 104, {sfz("vpo.oboe_solo_perf")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 96, pan: 60, expression: 100, {sfz("vpo.strings")}}}
  - {{name: bass, group: bass, program: pizzicato_strings, volume: 106, pan: 64, expression: 108, {sfz("bass.meatbass_pizz")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 40, expression: 104, {sfz("folk.harp")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 96, pan: 84, expression: 100, {sonatina("Celeste")}}}
  - {{name: spark, group: spark, program: lead_square, volume: 96, pan: 70, expression: 100, {surge("Plucks/Diamonds")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 92, pan: 82, expression: 96, {sonatina("Glockenspiel")}}}
parts:
{part("flute_part", "flute", flute)}
{part("oboe_part", "oboe", oboe)}
{part("strings_part", "strings", strings)}
{part("bass_part", "bass", bass)}
{part("harp_part", "harp", harp)}
{part("celesta_part", "celesta", celesta)}
{part("spark_part", "spark", spark)}
{part("glock_part", "glock", glock)}
processing:
  groups:
{chain("flute", 200, 0.28, 2.2)}
{chain("oboe", 180, 0.26, 2.2)}
{chain("strings", 120, 0.3, 2.4)}
{chain("bass", 35, 0.15, 1.6)}
{chain("harp", 60, 0.28, 2.4)}
{chain("celesta", 300, 0.35, 2.6)}
{chain("spark", 250, 0.3, 2.0)}
{chain("glock", 400, 0.35, 2.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -2.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [strings, bass, harp, celesta, spark, glock]
    tune: [flute, oboe]
  sections:
    - {{id: town, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 3 * 60 / BPM:.0f} s")
