"""Hawks of the High Aerie: the right faction's march, sure of itself for no reason. Writes its MusicIR v3 score:

    python3 dev/compose_hawks_of_the_high_aerie.py scores/active/hawks_of_the_high_aerie.music.yaml

Jon gave the band march (scores/archive/hawks_of_the_high_aerie_v2.music.yaml)
4.0: "Too cheerful. I do want to give off the overconfident vibe, but don't
want it to be taken as genuine confidence. It should be self assured, but
for no good reason." So the hawks strut now: a swung brass strut in C
minor at 100, the tuba and trombones swaggering a blues riff, trumpets
stabbing, a marching snare that overplays. The joke is in the cadences.
Every fanfare climbs, the cymbals crash, and it lands in triumph on the
wrong chord: A-flat major with the tonic on top, as sure as can be. The
boast in E-flat is horns at full pomp over an oom-pah, with timpani rolls
where nothing has happened; the finale lands on D-flat, the Neapolitan,
before a tuba blurts the way home.

100 BPM, 4/4, swung. C minor. 40 bars, 1:36; the whole file loops.
  strut     1-4    snare, bass drum, the tuba's riff
  riff      5-12   the low brass riff, trumpet stabs
  fanfare  13-20   the trumpets proclaim and land on A-flat, crash
  boast    21-28   E-flat, half time: horns at full pomp, timpani rolls
  riff2    29-36   the riff, the fanfare on top
  finale   37-40   A-flat, D-flat, G7: and the tuba blurts back to C minor
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 100
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120510)
SWING = F(2, 3)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "Bb": 10, "B": 11}
HIT = 60  # VCSL marching snare, clash cymbals and bass drum all sit on key 60, layered by velocity


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def sw(beat) -> F:
    b = F(beat)
    whole = b.numerator // b.denominator
    part = b - whole
    return whole + (SWING if part == F(1, 2) else part)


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
        if keys:
            self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n) -> F:
    return F(BEATS) * (F(n) - 1)


FORM = [("strut", 1, 5), ("riff", 5, 13), ("fanfare", 13, 21), ("boast", 21, 29), ("riff2", 29, 37), ("finale", 37, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
RIFF_CH = ["Cm", "Cm", "Fm", "Cm", "Ab", "G7", "Cm", "G7"]
FANFARE_CH = ["Cm", "Fm", "Bb", "Eb", "Ab", "Db", "G7", "Ab"]
HARMONY = {"strut": ["Cm"] * 4, "riff": RIFF_CH, "fanfare": FANFARE_CH,
           "boast": ["Eb", "Eb", "Ab", "Bb", "Eb", "C7", "Fm", "G7"], "riff2": RIFF_CH, "finale": ["Ab", "Db", "G7", "Cm"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Cm": ("C", "Eb", "G"), "Fm": ("F", "Ab", "C"), "Ab": ("Ab", "C", "Eb"), "G7": ("G", "B", "D", "F"),
         "Bb": ("Bb", "D", "F"), "Eb": ("Eb", "G", "Bb"), "Db": ("Db", "F", "Ab"), "C7": ("C", "E", "G", "Bb")}

#: The riff (two bars) from the chord's root, swung: a blues strut. (beat, beats, semitones)
RIFF = [[(0, 1, 0), (1, F(1, 2), 3), (F(3, 2), F(1, 2), 5), (2, F(1, 2), 6), (F(5, 2), F(1, 2), 7)],
        [(0, F(1, 2), -2), (F(1, 2), F(1, 2), 0), (1, 1, -5)]]
#: The fanfare (eight bars) on trumpets: dotted, climbing, and landing on the wrong chord. (beat, beats, note)
FANFARE = [
    [(0, F(3, 4), "G4"), (F(3, 4), F(1, 4), "G4"), (1, 1, "C5"), (2, F(3, 4), "Eb5"), (F(11, 4), F(1, 4), "D5"), (3, 1, "C5")],
    [(0, F(3, 4), "Ab4"), (F(3, 4), F(1, 4), "Ab4"), (1, 1, "C5"), (2, F(3, 4), "F5"), (F(11, 4), F(1, 4), "Eb5"), (3, 1, "C5")],
    [(0, F(3, 4), "F4"), (F(3, 4), F(1, 4), "F4"), (1, 1, "Bb4"), (2, 1, "D5"), (3, 1, "F5")],
    [(0, 3, "G5"), (3, F(3, 4), "F5"), (F(15, 4), F(1, 4), "Eb5")],
    [(0, F(3, 4), "Eb5"), (F(3, 4), F(1, 4), "Eb5"), (1, 1, "Ab5"), (2, 1, "Eb5"), (3, 1, "C5")],
    [(0, F(3, 4), "F5"), (F(3, 4), F(1, 4), "F5"), (1, 1, "Ab5"), (2, 2, "Db5")],
    [(0, F(3, 4), "B4"), (F(3, 4), F(1, 4), "B4"), (1, 1, "D5"), (2, 1, "F5"), (3, 1, "G5")],
    [(0, 4, "C6")],
]
#: The boast (eight bars) on horns, half time and full of itself.
BOAST = [
    [(0, 2, "Bb4"), (2, 2, "Eb5")], [(0, 2, "G4"), (2, 1, "Bb4"), (3, 1, "C5")],
    [(0, 3, "C5"), (3, 1, "Eb5")], [(0, 2, "D5"), (2, 2, "F5")],
    [(0, F(3, 2), "Eb5"), (F(3, 2), F(1, 2), "D5"), (2, 2, "Bb4")], [(0, 2, "Bb4"), (2, 2, "G4")],
    [(0, 2, "Ab4"), (2, 2, "C5")], [(0, 3, "B4"), (3, 1, "D5")],
]

trumpets = Clip(0.003, 3, midi("E4"), midi("D6"))
stabs = Clip(0.003, 3, midi("E4"), midi("C6"))
horns = Clip(0.004, 3, midi("B1"), midi("F5"))
trombones = Clip(0.004, 3, midi("E2"), midi("F4"))
tuba = Clip(0.003, 3, midi("D1"), midi("F3"))
timp = Clip(0.0, 4, midi("C2"), midi("C4"))
snare = Clip(0.002, 5, 60, 60)
bass_drum = Clip(0.002, 4, 60, 60)
cymbals = Clip(0.002, 4, 60, 60)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in notes:
        clip.note(T(n) + sw(beat), F(length) * legato, midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))


def play_riff(n: int, chord: str, vel: int):
    cell = RIFF[(n - 1) % 2]
    r_tuba, r_bone = root_at(chord, "E1"), root_at(chord, "E2")
    for beat, length, semis in cell:
        tuba.note(T(n) + sw(beat), F(length) * F(4, 5), r_tuba + semis + (12 if r_tuba + semis < midi("D1") else 0), vel)
        trombones.note(T(n) + sw(beat), F(length) * F(4, 5), r_bone + semis + (12 if r_bone + semis < midi("E2") else 0), vel - 6)


def stab(n: int, beat, chord: str, vel: int):
    stabs.note(T(n) + sw(beat), F(1, 4), tones(chord, midi("G4"), midi("G5"))[:3], vel)


# ---- The tunes and the brass -----------------------------------------------------------------------
for name, a, b in FORM:
    for k in range(b - a):
        n, chord = a + k, PROG[a + k - 1]
        if name in ("strut", "riff", "riff2"):
            if name != "strut" or k >= 1:
                play_riff(n, chord, 100)
            if name != "strut":  # the trumpets stab where the riff rests
                if k % 2 == 0:
                    stab(n, 3, chord, 96)
                    stab(n, F(7, 2), chord, 90)
                else:
                    stab(n, 2, chord, 98)
                    stab(n, 3, chord, 100)
            if name == "riff2":
                tune(trumpets, n, FANFARE[k], 92)
        if name == "fanfare":
            tune(trumpets, n, FANFARE[k], 100)
            horns.note(T(n), F(39, 10), tones(chord, midi("G3"), midi("G4"))[:3], 76)
            tuba.note(T(n), F(19, 10), root_at(chord, "E1"), 96)
            tuba.note(T(n) + 2, F(19, 10), root_at(chord, "E1") + 7 if chord != "Db" else root_at(chord, "E1") + 7, 88)
            trombones.note(T(n), F(39, 10), tones(chord, midi("C3"), midi("C4"))[:3], 80)
        if name == "boast":
            tune(horns, n, BOAST[k], 100, legato=F(19, 20))
            r = root_at(chord, "E1")
            for beat in (0, 2):  # the oom-pah
                tuba.note(T(n) + beat, F(9, 10), r if beat == 0 else r + 7, 96 if beat == 0 else 86)
                trombones.note(T(n) + beat + 1, F(9, 10), tones(chord, midi("A2"), midi("A3"))[:3], 76)
            if k in (3, 7):  # a timpani roll where nothing has happened
                for i in range(16):
                    timp.note(T(n) + F(i, 4), F(1, 4), root_at(chord, "C2") if k == 3 else midi("G2"), 60 + 3 * i)
        if name == "finale":
            if k < 3:
                for beat in (0, F(3, 4), 1, 2):
                    trumpets.note(T(n) + beat, F(3, 4) if beat != 2 else F(19, 10), tones(chord, midi("G4"), midi("D6"))[-3:], 104)
                horns.note(T(n), F(39, 10), tones(chord, midi("G3"), midi("G4"))[:3], 90)
                tuba.note(T(n), F(39, 10), root_at(chord, "E1"), 104)
                trombones.note(T(n), F(39, 10), tones(chord, midi("C3"), midi("C4"))[:3], 92)
            else:  # the tuba's blurt home
                for i, (beat, key) in enumerate(((0, "G1"), (F(1, 2), "Ab1"), (1, "B1"), (F(3, 2), "C2"))):
                    tuba.note(T(n) + sw(beat), F(2, 5), midi(key), 92 + 4 * i)

# ---- The march percussion ----
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    half = section == "boast"
    for beat in ((0, 2) if not half else (0,)):
        bass_drum.note(t + beat, F(1, 2), HIT, 100 if beat == 0 else 92)
    if half:
        snare.note(t + 2, F(1, 2), HIT, 104)
        for e in (F(7, 2),):
            snare.note(t + sw(e), F(1, 4), HIT, 70)
    else:
        for beat in (1, 3):
            snare.note(t + beat, F(1, 2), HIT, 104)
        for e in (F(1, 2), F(3, 2), F(5, 2), F(7, 2)):  # it overplays: ghost strokes on every swung offbeat
            snare.note(t + sw(e), F(1, 4), HIT, 58)
        if k % 4 == 3:
            for i in range(6):
                snare.note(t + 2 + F(i, 3), F(1, 4), HIT, 76 + 5 * i)
    # Cymbals where the hawks believe something has been won.
    if (section == "fanfare" and k in (3, 7)) or (section == "riff2" and k in (3, 7)) or (section == "finale" and k < 3) \
            or (k == 0 and section != "strut"):
        cymbals.note(t, F(2), HIT, 110)
    if section in ("fanfare", "riff2", "finale") and k in (3, 7) or (section == "finale" and k == 2):
        timp.note(t, F(2), root_at(chord, "C2"), 112)

ALL = {"trumpets": trumpets, "stabs": stabs, "horns": horns, "trombones": trombones, "tuba": tuba, "timp": timp,
       "snare": snare, "bass_drum": bass_drum, "cymbals": cymbals}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"trumpets": 12.0, "stabs": 3.0, "horns": 3.0, "trombones": 6.0, "tuba": 6.0, "timp": 0.0, "snare": 11.0,
        "bass_drum": 2.0, "cymbals": 10.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"strut": 0.5, "riff": 0.7, "fanfare": 0.9, "boast": 0.75, "riff2": 0.9, "finale": 1.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: hawks_of_the_high_aerie
title: Hawks of the High Aerie
description: >-
  The right faction's march (Coal Bear's), sure of itself for no good
  reason: a swung brass strut in C minor at 100 BPM. Tuba and trombones
  swagger a blues riff, trumpets stab, a marching snare overplays; every
  fanfare climbs, crashes and lands in triumph on the wrong chord (A-flat
  with the tonic on top); the boast in E-flat is horns at full pomp with
  timpani rolls where nothing has happened, and the finale lands on D-flat
  before a tuba blurts the way home. Generated by
  dev/compose_hawks_of_the_high_aerie.py: edit that, not this file.
notes:
  - 'Form: strut 1-4, riff 5-12, fanfare 13-20, boast 21-28, riff2 29-36, finale 37-40; the whole file loops.'
  - 'Every melody here is original. The earlier versions are scores/archive/hawks_of_the_high_aerie_v1.music.yaml and _v2.'
  - 'The doves of the left faction have their own cue, doves_of_the_commons.'
seed: 2026120510
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: C minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 104, pan: 70, expression: 106, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: stabs, group: stabs, program: trumpet, volume: 104, pan: 78, expression: 106, {sfz("orchestra.trumpets_staccato")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 104, pan: 50, expression: 106, {sfz("orchestra.horns_sustain")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 104, pan: 44, expression: 106, {sfz("orchestra.trombones_sustain")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 108, pan: 60, expression: 110, {sfz("orchestra.tuba_sustain")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 64, expression: 108, {sfz("vpo.timpani_hit")}}}
  - {{name: snare, group: snare, is_drum: true, volume: 100, pan: 60, expression: 104, {vcsl("Membranophones/Struck Membranophones/Legacy Snares - drum3_marching")}}}
  - {{name: bass_drum, group: bass_drum, is_drum: true, volume: 104, pan: 64, expression: 106, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
  - {{name: cymbals, group: cymbals, is_drum: true, volume: 100, pan: 68, expression: 104, {vcsl("Idiophones/Struck Idiophones/Clash Cymbals 1")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("trumpets", 250, 0.2, 1.6, 7000, 0.25)}
{chain("stabs", 250, 0.18, 1.4, 7000, 0.4)}
{chain("horns", 80, 0.24, 2.0, 5000, -0.15)}
{chain("trombones", 60, 0.2, 1.6, 4500, -0.3)}
{chain("tuba", 30, 0.14, 1.4, 3000)}
{chain("timp", 40, 0.25, 2.0, 5000)}
{chain("snare", 120, 0.16, 1.2, 9000, 0.1)}
{chain("bass_drum", 25, 0.16, 1.4, 2500)}
{chain("cymbals", 300, 0.2, 1.8, 10000, 0.2)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -2.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.1, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [trombones, tuba, timp, snare, bass_drum, cymbals]
    tune: [trumpets, stabs, horns]
  sections:
    - {{id: hawks, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
