"""Arcane Lanterns: the Mages Guild of the art dimension. Writes its MusicIR v3
score:

    python3 dev/compose_mages_guild_arcane_lanterns.py scores/active/mages_guild_arcane_lanterns.music.yaml

Learned, ancient and a little unsafe, as a scherzo. The first version
(scores/archive/mages_guild_arcane_lanterns_v1.music.yaml, a General MIDI
score) was a slow occult waltz at 72 with choir fog, celesta, music box
and bassoon; Jon gave it 4.1. Its spell motif stays: up the D harmonic
minor scale to the raised seventh, then the natural seventh on the way
down, the spell turning back on itself, and its answer, a ward that falls
through the A dominant. Here they run at one beat a bar: pizzicato strings
oom-pah-pah under a clarinet that casts the spell and a bassoon that
wards it, celesta sparks, a bass clarinet an octave under the bassoon in the second strain,
a male choir under it, and the horns and timpani for the storm.

168 BPM, 3/4, one beat a bar. D harmonic minor. 64 bars, 1:09; the whole
file loops.
  intro     1-8    the pizzicato ostinato, the celesta
  spell     9-24   the clarinet's spell, the bassoon's ward
  ward     25-40   the spell in the bassoon over the bass clarinet; choir
  storm    41-56   the spell in the horns over staccato strings and timpani
  return   57-64   the ostinato and the celesta, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 168
BEATS = 3
OUT = Path(sys.argv[1])
rng = random.Random(2026050941)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
DRUM = 60  # VCSL Bass Drum 1


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float, vel_jitter: int, lo: int, hi: int):
        self.events: list[tuple] = []
        self.drift, self.vel_jitter, self.lo, self.hi = drift, vel_jitter, lo, hi

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        keys = [pitches] if isinstance(pitches, int) else [p if isinstance(p, int) else midi(p) for p in pitches]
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
    return F(BEATS * (n - 1))


FORM = [("intro", 1, 9), ("spell", 9, 25), ("ward", 25, 41), ("storm", 41, 57), ("return", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
#: Sixteen bars: the spell and its ward, then the spell again and home.
#: The ward's bars are plain A, not A7: the ward sings the G#.
STRAIN = ["Dm", "A", "F", "Dm", "A", "A", "E7", "A", "Dm", "A", "F", "Gm", "Bb", "A7", "Dm", "Dm"]
INTRO = ["Dm", "Dm", "A7", "A7", "Dm", "Dm", "A7", "A7"]
HARMONY = {"intro": INTRO, "spell": STRAIN, "ward": STRAIN, "storm": STRAIN, "return": INTRO}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ("D", "F", "A"), "A": ("A", "C#", "E"), "A7": ("A", "C#", "E", "G"), "F": ("F", "A", "C"),
         "E7": ("E", "G#", "B", "D"), "Gm": ("G", "Bb", "D"), "Bb": ("Bb", "D", "F")}

#: The spell: up the harmonic minor to the raised seventh, down by the natural one. (beat, beats, note)
SPELL = [
    [(0, 1, "D5"), (1, 1, "E5"), (2, 1, "F5")],
    [(0, 1, "A5"), (1, 2, "C#6")],
    [(0, 2, "C6"), (2, 1, "A5")],
    [(0, 1, "F5"), (1, 1, "E5"), (2, 1, "D5")],
]
#: The ward: falling through the A dominant, then up to its fifth's fifth.
WARD = [
    [(0, 2, "A4"), (2, 1, "G#4")],
    [(0, 1, "E4"), (1, 2, "C#4")],
    [(0, 1, "E4"), (1, 1, "G#4"), (2, 1, "B4")],
    [(0, 3, "A4")],
]
#: The spell's second time ends at home.
HOME = [
    [(0, 1, "G5"), (1, 1, "F5"), (2, 1, "D5")],
    [(0, 1, "F5"), (1, 1, "E5"), (2, 1, "C#5")],
    [(0, 3, "D5")],
    [(0, 2, "D5"), (2, 1, "A4")],
]
TUNE = SPELL + WARD + SPELL[:3] + [HOME[0]] + [[(0, 1, "D5"), (1, 2, "F5")], HOME[1], HOME[2], HOME[3]]
assert len(TUNE) == 16

clarinet = Clip(0.004, 3, midi("D3"), midi("C7"))
bassoon = Clip(0.004, 3, midi("Bb1"), midi("E5"))
bass_clar = Clip(0.004, 3, midi("Bb1"), midi("G5"))
horns = Clip(0.004, 3, midi("F2"), midi("F5"))
pizz_low = Clip(0.002, 3, midi("C2"), midi("C4"))
pizz_high = Clip(0.002, 3, midi("G3"), midi("A5"))
violins = Clip(0.003, 3, midi("G3"), midi("C7"))
celesta = Clip(0.0, 2, midi("C4"), midi("C8"))
choir = Clip(0.006, 2, midi("C3"), midi("E4"))
timp = Clip(0.002, 3, midi("D2"), midi("A3"))
drum = Clip(0.002, 3, DRUM, DRUM)
TAMB = 60  # VCSL Tambourine 1: 60-62
tamb = Clip(0.002, 4, TAMB, TAMB)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


#: Every tune note, (start, end, key): the pizzicato chords step off these.
SUNG: list[tuple[F, F, int]] = []


def play(clip: Clip, n: int, bar, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in bar:
        clip.note(T(n) + beat, F(length) * legato, midi(name) + shift, vel + (6 if beat == 0 else 0))
        SUNG.append((T(n) + beat, T(n) + beat + F(length), midi(name) + shift))


def clear(key: int, at: F, dur: F) -> bool:
    return not any((key - m) % 12 in (1, 2, 10, 11) for a, e, m in SUNG if a < at + dur and at < e)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    for k in range(b - a):
        n = a + k
        if name == "spell":
            bar = TUNE[k]
            play(clarinet if not 4 <= k < 8 else bassoon, n, bar, 88, 0 if not 4 <= k < 8 else -12)
        elif name == "ward":
            play(bassoon, n, TUNE[k], 86, -12)
            # The bass clarinet doubles only the long notes, two octaves down: the passing ones would grind.
            play(bass_clar, n, [x for x in TUNE[k] if x[1] >= 2], 74, -24)
        elif name == "storm":
            play(horns, n, TUNE[k], 96, -12)
            play(violins, n, TUNE[k], 80, 0, legato=F(2, 5))

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    # The oom-pah-pah: the root low on one, the chord on two and three.
    root = root_at(chord, "D2")
    pizz_low.note(t, F(4, 5), root if k % 2 == 0 else root + 7, 92)  # the root, then the fifth
    upper = tones(chord, midi("A3"), midi("A4"))[:3]
    for beat in (1, 2):
        chord_now = [p for p in upper if clear(p, t + beat, F(2, 5))]
        if chord_now:
            pizz_high.note(t + beat, F(2, 5), chord_now, 74 if beat == 1 else 68)
    # The celesta's sparks: an arpeggio up the chord on the last beat of every other bar.
    if section in ("intro", "spell", "return") and k % 2 == 1:
        spark = tones(chord, midi("A5"), midi("A6"))[:4]
        for i, key in enumerate(spark):
            celesta.note(t + 2 + F(i, 4), F(1, 4), key, 70 + 3 * i)
    # The choir: a low fog under the ward.
    if section == "ward":
        choir.note(t, F(29, 10), tones(chord, midi("D3"), midi("D4"))[:3], 66)
    # The storm: timpani on one, a drum on every bar, the choir louder.
    if section == "storm":
        tk = root_at(chord, "D2")
        timp.note(t, F(1), tk if tk <= midi("A3") else tk - 12, 100 if k % 2 == 0 else 88)
        drum.note(t, F(1), DRUM, 96)
        choir.note(t, F(29, 10), tones(chord, midi("D3"), midi("D4"))[:3], 72)
        if k in (7, 15):
            for i in range(12):
                timp.note(t + F(i, 4), F(1, 5), root_at("A7", "D2"), 60 + 4 * i)
    if section in ("spell", "storm"):
        for beat in (1, 2):
            tamb.note(t + beat, F(1, 4), TAMB, 64 if section == "spell" else 76)
    if section in ("spell", "ward") and k == 0:
        timp.note(t, F(2), root_at(chord, "D2"), 92)

for clip in (clarinet, bassoon, bass_clar, horns, pizz_low, pizz_high, violins, celesta, choir, timp, drum, tamb):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vpo(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/Virtual-Playing-Orchestra3/{path}.sfz', settings: {{fold_to_range: false}}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"clarinet": 14.0, "bassoon": 10.0, "bass_clar": 4.0, "horns": 2.0, "pizz": -2.0, "violins": 6.0,
        "celesta": 8.0, "choir": 0.0, "timp": 0.0, "drum": 0.0, "tamb": -4.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"intro": 0.55, "spell": 0.65, "ward": 0.7, "storm": 0.9, "return": 0.6}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: mages_guild_arcane_lanterns
title: Arcane Lanterns
description: >-
  The Mages Guild: a scherzo in D harmonic minor, 3/4 at 168 BPM, one beat a
  bar. Pizzicato strings oom-pah-pah under a clarinet that casts the spell
  (up to the raised seventh, down by the natural one) and a bassoon that
  wards it; celesta sparks; a bass clarinet under the bassoon over a male choir; then
  the horns, staccato strings and timpani for the storm. Generated by
  dev/compose_mages_guild_arcane_lanterns.py: edit that, not this file.
notes:
  - 'Form: intro 1-8, spell 9-24, ward 25-40, storm 41-56, return 57-64; the whole file loops.'
  - 'The spell and the ward are the first version''s motifs; every melody is original.'
seed: 2026050941
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: D minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 72, expression: 108, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: bassoon, group: bassoon, program: bassoon, volume: 104, pan: 46, expression: 108, {vpo("Woodwinds/bassoon-SOLO-PERF")}}}
  - {{name: bass_clar, group: bass_clar, program: clarinet, volume: 104, pan: 82, expression: 106, {vpo("Woodwinds/bass-clarinet-SOLO-PERF")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 104, pan: 52, expression: 108, {sfz("orchestra.horns_sustain")}}}
  - {{name: pizz_low, group: pizz, program: pizzicato_strings, volume: 104, pan: 44, expression: 106, {vpo("Strings/cello-SEC-pizzicato")}}}
  - {{name: pizz_high, group: pizz, program: pizzicato_strings, volume: 100, pan: 78, expression: 104, {vpo("Strings/1st-violin-SEC-pizzicato")}}}
  - {{name: violins, group: violins, program: violin, volume: 100, pan: 70, expression: 104, {sfz("strings.violins_1_staccato")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 110, pan: 88, expression: 110, {vpo("Keys/celesta")}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 96, pan: 64, expression: 100, {sfz("vpo.choir_male")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 106, {sfz("vpo.timpani_hit")}}}
  - {{name: drum, group: drum, is_drum: true, volume: 104, pan: 64, expression: 104, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
  - {{name: tamb, group: tamb, is_drum: true, volume: 100, pan: 36, expression: 100, {vcsl("Idiophones/Struck Idiophones/Tambourine 1")}}}
parts:
{part("clarinet_part", "clarinet", clarinet)}
{part("bassoon_part", "bassoon", bassoon)}
{part("bass_clar_part", "bass_clar", bass_clar)}
{part("horns_part", "horns", horns)}
{part("pizz_low_part", "pizz_low", pizz_low)}
{part("pizz_high_part", "pizz_high", pizz_high)}
{part("violins_part", "violins", violins)}
{part("celesta_part", "celesta", celesta)}
{part("choir_part", "choir", choir)}
{part("timp_part", "timp", timp)}
{part("drum_part", "drum", drum)}
{part("tamb_part", "tamb", tamb)}
processing:
  groups:
{chain("clarinet", 150, 0.24, 2.2, 0, 0.15)}
{chain("bassoon", 60, 0.24, 2.2, 0, -0.15)}
{chain("bass_clar", 60, 0.24, 2.2, 6000, 0.3)}
{chain("horns", 70, 0.26, 2.4)}
{chain("pizz", 50, 0.22, 2.0)}
{chain("violins", 200, 0.24, 2.0, 8000, 0.2)}
{chain("celesta", 300, 0.32, 2.6, 8000, 0.4)}
{chain("choir", 90, 0.34, 3.0, 5500)}
{chain("timp", 35, 0.28, 2.4)}
{chain("drum", 30, 0.26, 2.2)}
{chain("tamb", 400, 0.2, 1.6, 0, -0.3)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [pizz, choir, timp, drum, tamb]
    tune: [clarinet, bassoon, bass_clar, horns, violins, celesta]
  sections:
    - {{id: guild, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
