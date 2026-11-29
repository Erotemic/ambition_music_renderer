"""Hawks of the High Aerie: the right faction's march (Coal Bear's), the doves' counterpart.
Writes its MusicIR v3 score:

    python3 dev/compose_hawks_of_the_high_aerie.py scores/active/hawks_of_the_high_aerie.music.yaml

The first version (3.7) was a brass march on General MIDI with clipped strings.
A hawkish faction's music is a concert march, and a concert march has a form,
so this follows it the way a band march does: a first strain on the trumpets,
a second strain where the low brass carry the tune (Coal Bear's growl) and the
trumpets answer, a trio in the subdominant that turns soft and sentimental and
leans on the minor iv as marches love to, a break where low brass and
trumpets fight it out in C minor, and the trio again at full volume with a
piccolo soaring over it like a hawk. The satire is only in how sincerely it
believes in itself. The snare's street beat that opens it closes it, and the
loop runs inside that. Every melody here is original.

2/4 at 120 BPM, B flat major (the trio in E flat), 80 bars, about 1:20.
  street     1-4    the snare's street beat, bass drum and tuba
  first      5-20   the first strain: trumpets, with clarinets an octave up
  second    21-36   the second strain: trombones and tuba, trumpet answers
  trio      37-52   E flat, soft: clarinets, horns on the afterbeats
  dogfight  53-60   C minor: low brass charges, trumpets answer, a climb
  grandioso 61-76   the trio fortissimo: brass, glockenspiel, the piccolo above
  street2   77-80   the street beat, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 120
BAR = F(2)
OUT = Path(sys.argv[1])
rng = random.Random(1889)  # the year a newspaper's march made the two-step a craze

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11, "Cb": 11}
HIT = 60  # VCSL marching snare, clash cymbals and bass drum all sit on key 60, layered by velocity


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    value = 12 * (octave + 1) + NOTE[pitch]
    return value - 12 if pitch == "Cb" else value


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


FORM = [("street", 1, 5), ("first", 5, 21), ("second", 21, 37), ("trio", 37, 53), ("dogfight", 53, 61),
        ("grandioso", 61, 77), ("street2", 77, 81)]
END_BAR = 81
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

STREET = ["Bb", "Bb", "F7", "F7"]
FIRST = ["Bb", "F7", "Bb", "Bb", "Eb", "Bb", "C7", "F7", "Bb", "F7", "Bb", "D7", "Gm", "Eb", "F7", "Bb"]
SECOND = ["Bb", "Bb", "Eb", "Eb", "F", "F", "Bb", "Bb", "Gm", "Gm", "C7", "C7", "F", "F", "F7", "Bb7"]
TRIO = ["Eb", "Eb", "Bb7", "Bb7", "Bb7", "Bb7", "Eb", "Eb", "Eb", "Eb7", "Ab", "Abm", "Eb", "Bb7", "Eb", "Eb"]
DOGFIGHT = ["Cm", "G7", "Cm", "G7", "Ab", "Fm", "Bb7", "Bb7"]
STREET2 = ["Eb", "Eb", "F7", "F7"]
PROG = STREET + FIRST + SECOND + TRIO + DOGFIGHT + TRIO + STREET2
assert len(PROG) == END_BAR - 1
CHORD = {"Bb": ["Bb", "D", "F"], "F7": ["F", "A", "C", "Eb"], "Eb": ["Eb", "G", "Bb"], "C7": ["C", "E", "G", "Bb"],
         "D7": ["D", "F#", "A", "C"], "Gm": ["G", "Bb", "D"], "F": ["F", "A", "C"], "Bb7": ["Bb", "D", "F", "Ab"],
         "Eb7": ["Eb", "G", "Bb", "Db"], "Ab": ["Ab", "C", "Eb"], "Abm": ["Ab", "Cb", "Eb"], "Cm": ["C", "Eb", "G"],
         "G7": ["G", "B", "D", "F"], "Fm": ["F", "Ab", "C"]}


def pc(name: str) -> int:
    return NOTE[name] % 12


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (pc(name) - floor) % 12 for name in CHORD[chord])


def root(chord: str, low: str) -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + pc(name)
    return pitch + 12 if pitch < midi(low) else pitch


# ---- The strains (beats; two to a bar) -------------------------------------------------------------------
FIRST_TUNE = [
    [(0, 0.75, "F4"), (0.75, 0.25, "F4"), (1, 1, "Bb4")],
    [(0, 0.5, "A4"), (0.5, 0.5, "C5"), (1, 0.5, "Eb5"), (1.5, 0.5, "C5")],
    [(0, 1, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "D5")],
    [(0, 1, "Bb4"), (1.5, 0.5, "F4")],
    [(0, 0.75, "G4"), (0.75, 0.25, "Bb4"), (1, 1, "Eb5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "C5"), (1, 1, "Bb4")],
    [(0, 0.5, "C5"), (0.5, 0.5, "E5"), (1, 0.5, "G5"), (1.5, 0.5, "Bb5")],
    [(0, 1, "A5"), (1, 1, "C5")],
    [(0, 0.75, "F4"), (0.75, 0.25, "F4"), (1, 1, "Bb4")],
    [(0, 0.5, "A4"), (0.5, 0.5, "C5"), (1, 0.5, "Eb5"), (1.5, 0.5, "C5")],
    [(0, 1, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "D5")],
    [(0, 0.5, "F#5"), (0.5, 0.5, "A5"), (1, 1, "C6")],
    [(0, 1, "Bb5"), (1, 0.5, "G5"), (1.5, 0.5, "D5")],
    [(0, 1, "Eb5"), (1, 0.5, "G5"), (1.5, 0.5, "Eb5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "F5"), (1, 0.5, "C5"), (1.5, 0.5, "A4")],
    [(0, 1, "Bb4")],
]
SECOND_TUNE = [  # the low brass: Coal Bear's strain
    [(0, 1, "F3"), (1, 1, "Bb3")], [(0, 0.5, "D4"), (0.5, 0.5, "C4"), (1, 1, "Bb3")],
    [(0, 1, "G3"), (1, 1, "Bb3")], [(0, 0.5, "Eb4"), (0.5, 0.5, "D4"), (1, 1, "C4")],
    [(0, 1, "A3"), (1, 1, "C4")], [(0, 0.5, "F4"), (0.5, 0.5, "Eb4"), (1, 1, "C4")],
    [(0, 1, "D4"), (1, 0.5, "C4"), (1.5, 0.5, "Bb3")], [(0, 2, "Bb3")],
    [(0, 1, "G3"), (1, 1, "Bb3")], [(0, 0.5, "D4"), (0.5, 0.5, "Bb3"), (1, 1, "G3")],
    [(0, 1, "E3"), (1, 1, "G3")], [(0, 0.5, "Bb3"), (0.5, 0.5, "G3"), (1, 1, "E3")],
    [(0, 1, "F3"), (1, 1, "A3")], [(0, 0.5, "C4"), (0.5, 0.5, "A3"), (1, 1, "F3")],
    [(0, 1, "Eb4"), (1, 1, "C4")], [(0, 1, "D4"), (1, 1, "Ab3")],
]
TRIO_TUNE = [
    [(0, 1.5, "Bb4"), (1.5, 0.5, "Eb5")], [(0, 2, "G5")], [(0, 1, "F5"), (1, 1, "Ab5")], [(0, 1.5, "F5"), (1.5, 0.5, "Eb5")],
    [(0, 1, "D5"), (1, 1, "F5")], [(0, 2, "Ab5")], [(0, 1, "G5"), (1, 1, "Bb5")], [(0, 2, "Eb5")],
    [(0, 1.5, "Bb4"), (1.5, 0.5, "Eb5")], [(0, 1, "G5"), (1, 1, "Db6")], [(0, 2, "C6")], [(0, 1, "Cb6"), (1, 1, "Ab5")],
    [(0, 1, "G5"), (1, 1, "Eb5")], [(0, 1, "F5"), (1, 1, "D5")], [(0, 2, "Eb5")], [(0, 1, "Eb5")],
]

trumpets = Clip(0.003, 4)
stabs = Clip(0.002, 4)
clarinets = Clip(0.003, 3)
horns = Clip(0.003, 4)
trombones = Clip(0.003, 4)
tuba = Clip(0.002, 3)
piccolo = Clip(0.002, 4)
glock = Clip(0.002, 3)
snare = Clip(0.002, 6)
bass_drum = Clip(0.002, 3)
cymbals = Clip(0.002, 3)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(17, 20)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, name, vel + (8 if pos == 0 else 0), shift)


play(FIRST_TUNE, 5, trumpets, 98)
play(FIRST_TUNE, 5, clarinets, 82, 12)
play(SECOND_TUNE, 21, trombones, 100)
play(SECOND_TUNE, 21, tuba, 88, -12)
for k in range(1, 16, 2):  # the trumpets answer the low brass on the second beat's "and"
    n = 21 + k
    stabs.note(T(n) + F(3, 2), F(1, 3), close(PROG[n - 1], "F4"), 98)
play(TRIO_TUNE, 37, clarinets, 80, legato=F(19, 20))
play(TRIO_TUNE, 61, trumpets, 106)
play(TRIO_TUNE, 61, trombones, 100, -12)
play(TRIO_TUNE, 61, glock, 78, 12)

# The dogfight: the low brass charge up chromatically, the trumpets strike back, then everyone climbs.
for k in range(4):
    n = 53 + k
    if k % 2 == 0:
        start = root(PROG[n - 1], "C3")
        for i in range(4):
            trombones.note(T(n) + F(i, 2), F(2, 5), start + i, 104 + 2 * i)
            tuba.note(T(n) + F(i, 2), F(2, 5), start + i - 12, 96)
    else:
        for at in (F(0), F(1, 2), F(3, 2)):
            stabs.note(T(n) + at, F(1, 3), close(PROG[n - 1], "G4"), 108)
climb = [midi("C4") + i for i in (0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22, 24, 26)]
for i, pitch in enumerate(climb):  # bars 57-60: up the C minor scale in eighths, everyone
    at = T(57) + F(i, 2)
    trumpets.note(at, F(2, 5), pitch, 96 + i)
    trombones.note(at, F(2, 5), pitch - 12, 94 + i)
# The hawk: the piccolo soars over the grandioso in sixteenths round the chord, on every second bar.
for k in range(0, 16, 2):
    n = 61 + k
    tones = close(PROG[n - 1], "C6") + close(PROG[n - 1], "C7")[:1]
    line = tones + tones[-2:0:-1]
    for i in range(8):
        piccolo.note(T(n) + 1 + F(i, 8), F(1, 9), line[i % len(line)], 84 + (8 if i == 0 else 0))
    piccolo.note(T(n + 1), F(7, 4), close(PROG[n], "C6")[-1], 90)  # held on the next bar's chord

# ---- The band: tuba and horns oom-pah, the drums --------------------------------------------------------
TUNE_EVENTS = trumpets.events + trombones.events + clarinets.events + stabs.events


def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    """The afterbeat chord without any tone a half step from a tune note sounding over it: the horns
    share the trombones' register, and the tune's passing notes win."""
    sounding = {m % 12 for t, d, ms, _ in TUNE_EVENTS if t < at + dur and at < t + d for m in ms}
    kept = [p for p in pitches if not any((p - m) % 12 in (1, 11) for m in sounding)]
    return kept if len(kept) >= 2 else pitches


STREET_BEAT = [(F(0), 110), (F(1, 2), 80), (F(3, 4), 74), (F(1), 104), (F(3, 2), 80), (F(7, 4), 74)]
for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    chord = PROG[n - 1]
    loud = section in ("first", "grandioso")
    lift = {"street": 0, "first": 8, "second": 6, "trio": -14, "dogfight": 10, "grandioso": 14, "street2": 0}[section]
    if section != "dogfight" or n >= 57:
        r = root(chord, "F1")
        fifth = r + (pc(CHORD[chord][2]) - pc(CHORD[chord][0])) % 12
        if section != "second":
            tuba.note(t, F(4, 5), r, 92 + lift // 2)
            tuba.note(t + 1, F(4, 5), fifth if fifth < midi("F2") else fifth - 12, 86 + lift // 2)
        if section not in ("street", "street2"):
            for at in (F(1, 2), F(3, 2)):  # the afterbeats
                horns.note(t + at, F(1, 3), clear_of_tune(t + at, F(1, 3), close(chord, "Bb3")), 76 + lift)
    if section in ("street", "street2"):
        for at, vel in STREET_BEAT:
            snare.note(t + at, F(1, 8), HIT, vel)
        bass_drum.note(t, F(1, 2), HIT, 96)
        bass_drum.note(t + 1, F(1, 2), HIT, 84)
        if n in (4, 80):  # a roll into the strain
            for i in range(8):
                snare.note(t + 1 + F(i, 8), F(1, 16), HIT, 70 + 5 * i)
        continue
    for at, vel in STREET_BEAT[::2] if section == "trio" else STREET_BEAT:
        snare.note(t + at, F(1, 8), HIT, vel + lift - 6)
    bass_drum.note(t, F(1, 2), HIT, 92 + lift // 2)
    bass_drum.note(t + 1, F(1, 2), HIT, 82 + lift // 2)
    if loud or section == "dogfight":
        cymbals.note(t, F(1), HIT, 70 + lift)
    if n in (5, 21, 61):
        cymbals.note(t, F(2), HIT, 112)

for clip in (trumpets, stabs, clarinets, horns, trombones, tuba, piccolo, glock, snare, bass_drum, cymbals):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"trumpets": 3.0, "stabs": 0.0, "clarinets": 3.0, "horns": -8.0, "trombones": 0.0, "tuba": -2.0, "piccolo": 2.0,
        "glock": 4.0, "snare": -1.0, "bass_drum": -5.0, "cymbals": 0.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.95 if name == 'grandioso' else (0.5 if name == 'trio' else 0.8)}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: hawks_of_the_high_aerie
title: Hawks of the High Aerie - Right Faction Theme
description: >-
  The right faction's march (Coal Bear's), in band-march form: a first strain
  on trumpets, a second strain where the low brass carry the tune and the
  trumpets answer, a soft trio in E flat leaning on the minor iv, a dogfight
  break in C minor, and the trio fortissimo with a piccolo soaring over it.
  The snare's street beat opens and closes it, and the loop runs inside it.
  B flat major, 2/4, 120 BPM. Generated by dev/compose_hawks_of_the_high_aerie.py:
  edit that, not this file.
notes:
  - 'Form: street 1-4, first 5-20, second 21-36, trio 37-52 (E flat), dogfight 53-60, grandioso 61-76, street2 77-80; street2 (Eb, F7) runs into the street beat at bar 1 (Bb).'
  - 'Every melody here is original. The first version is scores/archive/hawks_of_the_high_aerie_v1.music.yaml.'
  - 'The doves of the left faction have their own cue, doves_of_the_commons.'
seed: 1889
timebase: {{ppq: 960}}
meter: 2/4
tempo: {BPM}
key: Bb major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 104, pan: 70, expression: 106, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: stabs, group: stabs, program: trumpet, volume: 104, pan: 74, expression: 106, {sfz("orchestra.trumpets_staccato")}}}
  - {{name: clarinets, group: clarinets, program: clarinet, volume: 100, pan: 48, expression: 104, {sfz("orchestra.clarinets_sustain")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 100, pan: 56, expression: 104, {sfz("orchestra.horns_staccato")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 104, pan: 70, expression: 106, {sfz("orchestra.trombones_sustain")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 106, pan: 64, expression: 108, {sfz("orchestra.tuba_sustain")}}}
  - {{name: piccolo, group: piccolo, program: piccolo, volume: 100, pan: 56, expression: 104, controls: {{1: 96}}, {sfz("vpo.piccolo_solo_perf")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 100, pan: 54, expression: 104, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: snare, group: snare, is_drum: true, volume: 100, pan: 60, expression: 104, {vcsl("Membranophones/Struck Membranophones/Legacy Snares - drum3_marching")}}}
  - {{name: bass_drum, group: bass_drum, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
  - {{name: cymbals, group: cymbals, is_drum: true, volume: 100, pan: 68, expression: 104, {vcsl("Idiophones/Struck Idiophones/Clash Cymbals 1")}}}
parts:
{part("trumpets_part", "trumpets", trumpets)}
{part("stabs_part", "stabs", stabs)}
{part("clarinets_part", "clarinets", clarinets)}
{part("horns_part", "horns", horns)}
{part("trombones_part", "trombones", trombones)}
{part("tuba_part", "tuba", tuba)}
{part("piccolo_part", "piccolo", piccolo)}
{part("glock_part", "glock", glock)}
{part("snare_part", "snare", snare)}
{part("bass_drum_part", "bass_drum", bass_drum)}
{part("cymbals_part", "cymbals", cymbals)}
processing:
  groups:
{chain("trumpets", 150, 0.16, 1.6)}
{chain("stabs", 150, 0.14, 1.4)}
{chain("clarinets", 150, 0.16, 1.6)}
{chain("horns", 80, 0.16, 1.6)}
{chain("trombones", 60, 0.16, 1.6)}
{chain("tuba", 30, 0.12, 1.4)}
{chain("piccolo", 400, 0.18, 1.6)}
{chain("glock", 400, 0.2, 1.8)}
{chain("snare", 100, 0.12, 1.2)}
{chain("bass_drum", 30, 0.14, 1.4)}
{chain("cymbals", 300, 0.16, 1.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 10.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -1.8, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [horns, tuba, snare, bass_drum, cymbals]
    tune: [trumpets, stabs, clarinets, trombones, piccolo, glock]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {float((END_BAR - 1) * BAR * 60 / BPM):.0f} s")
