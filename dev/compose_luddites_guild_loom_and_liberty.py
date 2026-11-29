"""Loom and Liberty: the Luddites Guild's theme, and the Art dimension's loom hall.
Writes its MusicIR v3 score:

    python3 dev/compose_luddites_guild_loom_and_liberty.py scores/active/luddites_guild_loom_and_liberty.music.yaml

The first version (3.0, "major polish") was folk-industrial on General MIDI:
dulcimer, fiddle, accordion, strings. The Luddites were skilled textile workers
(Nottinghamshire framework knitters, Yorkshire croppers, 1811-1816) who broke
the machines that were used to cut their pay, under the name of a General Ludd
who did not exist; their hammers were made by a smith called Enoch, and they
said Enoch made them and Enoch would break them. They are told fairly here.

The machine and the people are two kinds of music. The frame is a plucked
psaltery running eighths at one even velocity, never early, never late. The
people are a fiddle jig in D dorian, a whistle, a bodhran, an upright bass and
the clogs the mill hands wore, danced as they learned to dance in them. In
the middle the frame stops, a cello swears an oath in F, and Enoch's hammer
falls four times while the frame tries to start and fails. Then the people
dance. At the end the frame starts again, because it did, and the fiddle plays
the tune at half speed over it; that is the loop. Every melody is original.

6/8 at dotted quarter = 104 (quarter = 156), D dorian, 56 bars, about 1:05.
  loom     1-8    the frame alone with the clogs and a cello drone; the whistle at 5
  tune     9-16   the fiddle jig over the frame
  tune2   17-24   fiddle and whistle, bodhran and bass
  oath    25-32   the frame stops: a cello oath in F, the fiddle above, clogs keeping time
  enoch   33-36   four hammer blows; the frame tries to restart and breaks
  dance   37-48   the jig with the whistle a third above, clogs dancing
  loom2   49-56   the frame again, the tune at half speed, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 156
BAR = F(3)  # quarter beats in a bar of 6/8
OUT = Path(sys.argv[1])
rng = random.Random(1812)  # the year frame-breaking was made a hanging offence

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
HEEL, TOE = 60, 61  # VCSL claves, the two pitches: the clogs
BOOM, MUTE = 61, 62  # VCSL frame drum, large: open hit and muted
HAMMER = 60  # VCSL anvil
DORIAN = [2, 4, 5, 7, 9, 11, 0]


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

    def note(self, at, dur, pitches, vel, shift: int = 0):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [(p if isinstance(p, int) else midi(p)) + shift for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return (n - 1) * BAR


FORM = [("loom", 1, 9), ("tune", 9, 17), ("tune2", 17, 25), ("oath", 25, 33), ("enoch", 33, 37), ("dance", 37, 49),
        ("loom2", 49, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

A_PROG = ["Dm", "Dm", "C", "C", "Dm", "Dm", "G", "Dm"]
OATH = ["F", "C", "Dm", "Bb", "F", "C", "Bb", "C"]
ENOCH = ["Dm", "Dm", "Dm", "A"]
DANCE = A_PROG + ["Dm", "Dm", "G", "Dm"]
LOOM2 = ["Dm", "Dm", "Dm", "Dm", "C", "C", "C", "C"]
PROG = A_PROG + A_PROG + A_PROG + OATH + ENOCH + DANCE + LOOM2
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ["D", "F", "A"], "C": ["C", "E", "G"], "G": ["G", "B", "D"], "F": ["F", "A", "C"], "Bb": ["Bb", "D", "F"],
         "A": ["A", "C#", "E"], "Am": ["A", "C", "E"]}


def root(chord: str, low: str) -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name]
    return pitch + 12 if pitch < midi(low) else pitch


def tone(chord: str, index: int, low: str) -> int:
    pitch = 12 * (midi(low) // 12) + NOTE[CHORD[chord][index]]
    return pitch + 12 if pitch < midi(low) else pitch


def third_above(pitch: int) -> int:
    """Two steps up D dorian (the whistle's harmony in the dance)."""
    steps, p = 0, pitch
    while steps < 2:
        p += 1
        if p % 12 in DORIAN:
            steps += 1
    return p


# ---- Tunes (positions in quarter beats; a bar is three) --------------------------------------------------
JIG = [
    [(0, 0.5, "A4"), (0.5, 0.5, "D5"), (1, 0.5, "E5"), (1.5, 1, "F5"), (2.5, 0.5, "E5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "C5"), (1, 0.5, "A4"), (1.5, 1, "D5"), (2.5, 0.5, "A4")],
    [(0, 0.5, "G4"), (0.5, 0.5, "C5"), (1, 0.5, "E5"), (1.5, 0.5, "G5"), (2, 0.5, "E5"), (2.5, 0.5, "C5")],
    [(0, 1, "D5"), (1, 0.5, "E5"), (1.5, 1.5, "C5")],
    [(0, 0.5, "A4"), (0.5, 0.5, "D5"), (1, 0.5, "E5"), (1.5, 0.5, "F5"), (2, 0.5, "G5"), (2.5, 0.5, "A5")],
    [(0, 1, "C6"), (1, 0.5, "A5"), (1.5, 1, "G5"), (2.5, 0.5, "F5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "G5"), (1, 0.5, "B5"), (1.5, 0.5, "A5"), (2, 0.5, "G5"), (2.5, 0.5, "E5")],
    [(0, 0.5, "F5"), (0.5, 0.5, "E5"), (1, 0.5, "C5"), (1.5, 1.5, "D5")],
]
OATH_TUNE = [
    [(0, 1.5, "A3"), (1.5, 1.5, "C4")], [(0, 2, "G3"), (2, 1, "E3")], [(0, 1.5, "F3"), (1.5, 1.5, "A3")], [(0, 3, "D4")],
    [(0, 1.5, "C4"), (1.5, 1, "A3"), (2.5, 0.5, "C4")], [(0, 1.5, "E4"), (1.5, 1.5, "G4")], [(0, 1.5, "F4"), (1.5, 1.5, "D4")],
    [(0, 3, "E4")],
]

frame = Clip(0.0, 0)  # the machine: no drift, no jitter
fiddle = Clip(0.004, 4)
whistle = Clip(0.004, 3)
cello = Clip(0.004, 3)
bass = Clip(0.003, 4)
clogs = Clip(0.006, 8)
bodhran = Clip(0.004, 6)
anvil = Clip(0.0, 0)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, stretch: int = 1, harmony=None, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            at = T(first_bar) + (k * BAR + F(pos)) * stretch
            pitch = midi(name) + shift
            if harmony:
                pitch = harmony(pitch)
            clip.note(at, F(dur) * stretch * legato, pitch, vel + (6 if F(pos) in (0, F(3, 2)) else 0))


def frame_bar(n: int, vel: int = 70, broken: int = 0, start: int = 0, stop: int = 6):
    """The shuttle: fifth, root, third, root, fifth, root, an eighth each. `broken` bends notes off."""
    chord = PROG[n - 1]
    fifth, rt, third = tone(chord, 2, "G4"), root(chord, "C5"), tone(chord, 1, "C5")
    for i, pitch in enumerate([fifth, rt, third, rt, fifth, rt][start:stop], start):
        if broken and rng.random() < 0.5:
            pitch += rng.choice((-1, 1)) * broken
        frame.note(T(n) + F(i, 2), F(2, 5), pitch, vel)


for n in range(1, 25):
    frame_bar(n)
for n in range(49, END_BAR):
    frame_bar(n)
play([JIG[0], JIG[1]], 5, whistle, 74, 12)
play([JIG[4], JIG[5]], 7, whistle, 76, 12)
play(JIG, 9, fiddle, 90)
play(JIG, 17, fiddle, 94)
play(JIG, 17, whistle, 80, 12)
play(OATH_TUNE, 25, cello, 88)
for k, chord in enumerate(OATH):  # the fiddle holds the chord's third and fifth over the oath
    fiddle.note(T(25 + k), BAR - F(1, 8), [tone(chord, 1, "A4"), tone(chord, 2, "A4")], 40)
play(JIG, 37, fiddle, 98)
play(JIG, 37, whistle, 82, harmony=lambda p: third_above(p) + (12 if third_above(p) < midi("C5") else 0))  # the whistle stops at C5
play(JIG[4:], 45, fiddle, 100)
play(JIG[4:], 45, whistle, 86, 12)
play(JIG[:4], 49, fiddle, 78, stretch=2)  # the tune at half speed over the frame that came back

# Enoch: four blows. Between them the frame tries to start, worse each time.
for k in range(4):
    n = 33 + k
    chord = PROG[n - 1]
    anvil.note(T(n), F(2), HAMMER, 124)
    bodhran.note(T(n), F(1), BOOM, 122)
    cello.note(T(n), F(5, 2), [root(chord, "D2"), tone(chord, 2, "D2") + 12], 78)
    bass.note(T(n), F(5, 2), root(chord, "E1"), 104)
    fiddle.note(T(n), F(5, 2), [tone(chord, 0, "D4"), tone(chord, 2, "D4") + 12], 70)
    if k < 3:
        frame_bar(n, 64 - 6 * k, broken=k, start=1, stop=6 - 2 * k)

# ---- The people's rhythm section ------------------------------------------------------------------------
CLOG_WALK = [(F(0), HEEL, 74), (F(1), TOE, 56), (F(3, 2), HEEL, 70), (F(5, 2), TOE, 56)]
CLOG_DANCE = [(F(0), HEEL, 92), (F(1, 4), TOE, 60), (F(1, 2), TOE, 70), (F(1), HEEL, 80), (F(3, 2), HEEL, 90),
              (F(7, 4), TOE, 60), (F(2), TOE, 72), (F(9, 4), TOE, 58), (F(5, 2), HEEL, 82)]
for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    chord = PROG[n - 1]
    if section == "enoch":
        continue
    lift = {"loom": 0, "tune": 2, "tune2": 6, "oath": -4, "dance": 10, "loom2": -2}[section]
    pattern = CLOG_DANCE if section in ("dance", "tune2") else CLOG_WALK
    for at, key, vel in pattern:
        clogs.note(t + at, F(1, 6), key, vel + lift)
    if section in ("tune2", "dance"):
        for i in range(6):
            bodhran.note(t + F(i, 2), F(1, 4), BOOM if i in (0, 3) else MUTE, (96 if i in (0, 3) else 62) + lift)
        bass.note(t, F(13, 10), root(chord, "E1") + 12 if root(chord, "E1") < midi("A1") else root(chord, "E1"), 92)
        bass.note(t + F(3, 2), F(13, 10), tone(chord, 2, "A1"), 86)
    elif section == "oath":
        bodhran.note(t, F(1, 2), MUTE, 70)
        bass.note(t, F(14, 5), root(chord, "E1"), 84)
    else:
        bodhran.note(t, F(1, 2), MUTE, 66 + lift)
        bodhran.note(t + F(3, 2), F(1, 2), MUTE, 58 + lift)
    if section in ("loom", "tune", "loom2"):  # the cello's drone under the frame: D and A
        if n % 2 == 1:
            cello.note(t, 2 * BAR - F(1, 8), ["D3", "A3"], 32)

for clip in (frame, fiddle, whistle, cello, bass, clogs, bodhran, anvil):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"frame": 10.0, "fiddle": 13.0, "whistle": 8.0, "cello": 12.0, "bass": 0.0, "clogs": 14.0, "bodhran": -2.0, "anvil": 6.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.9 if name in ('dance', 'enoch') else 0.65}, density: 0.65, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: luddites_guild_loom_and_liberty
title: Loom and Liberty
description: >-
  The Luddites Guild's theme. The frame is a plucked psaltery running perfectly
  even eighths; the people are a fiddle jig in D dorian, a whistle, bodhran,
  upright bass and mill clogs. The frame stops for a cello oath, Enoch's hammer
  falls four times while the frame fails to restart, the people dance, and the
  frame starts again under the tune at half speed, which loops. 6/8, dotted
  quarter = 104. Generated by dev/compose_luddites_guild_loom_and_liberty.py:
  edit that, not this file.
notes:
  - 'Form: loom 1-8, tune 9-16, tune2 17-24, oath 25-32, enoch 33-36, dance 37-48, loom2 49-56; loom2 runs the frame into the frame at bar 1, so the loop is inside it.'
  - 'Every melody here is original. The first version is scores/archive/luddites_guild_loom_and_liberty_v1.music.yaml.'
seed: 1812
timebase: {{ppq: 960}}
meter: 6/8
tempo: {BPM}
key: D dorian
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: frame, group: frame, program: dulcimer, volume: 100, pan: 40, expression: 104, {vcsl("Chordophones/Zithers/Psaltery, Bowed and Plucked - Pluck")}}}
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 108, pan: 62, expression: 110, {sfz("strings.violin_solo")}}}
  - {{name: whistle, group: whistle, program: recorder, volume: 100, pan: 66, expression: 104, {vcsl("Aerophones/Edge-blown Aerophones/Baroque Soprano Recorder - Sustain")}}}
  - {{name: cello, group: cello, program: cello, volume: 104, pan: 54, expression: 106, {sfz("strings.cello")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 106, pan: 66, expression: 108, {sfz("bass.upright")}}}
  - {{name: clogs, group: clogs, is_drum: true, volume: 100, pan: 70, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claves")}}}
  - {{name: bodhran, group: bodhran, is_drum: true, volume: 100, pan: 58, expression: 104, {vcsl("Membranophones/Struck Membranophones/Frame Drum")}}}
  - {{name: anvil, group: anvil, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Idiophones/Struck Idiophones/Anvil")}}}
parts:
{part("frame_part", "frame", frame)}
{part("fiddle_part", "fiddle", fiddle)}
{part("whistle_part", "whistle", whistle)}
{part("cello_part", "cello", cello)}
{part("bass_part", "bass", bass)}
{part("clogs_part", "clogs", clogs)}
{part("bodhran_part", "bodhran", bodhran)}
{part("anvil_part", "anvil", anvil)}
processing:
  groups:
{chain("frame", 200, 0.1, 1.0)}
{chain("fiddle", 180, 0.16, 1.4)}
{chain("whistle", 300, 0.16, 1.4)}
{chain("cello", 50, 0.16, 1.6)}
{chain("bass", 35, 0, 0)}
{chain("clogs", 200, 0.12, 1.0)}
{chain("bodhran", 40, 0.12, 1.0)}
{chain("anvil", 100, 0.3, 2.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 10.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -2.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [frame, cello, bass, clogs, bodhran, anvil]
    tune: [fiddle, whistle]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {float((END_BAR - 1) * BAR * 60 / BPM):.0f} s")
