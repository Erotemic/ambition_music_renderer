"""Between Buildings: a shortcut down the alley, where everything echoes. Writes its MusicIR v3 score:

    python3 dev/compose_between_buildings.py scores/active/between_buildings.music.yaml

The first version (scores/archive/between_buildings_v1.music.yaml) was a
walking pulse in F-sharp minor with an electric piano and a vibraphone;
Jon gave it 5.8: "Fine, not special. Feels lifeless, but not terrible
background music." This one keeps the key and the walk and gives it legs:
an alley funk at 100, a syncopated bass, a tight kit with ghost notes, a
scratching guitar, Rhodes stabs, claps, and a sax whose every short call
comes back off the far wall: the same notes, softer, from the other side,
two beats later. In the bridge the alley narrows and the echoes come back
twice.

4/4, quarter = 100. F-sharp Dorian. 36 bars, about 86 s.
  street    1-4    the bass and the kit, the claps
  alley     5-12   the sax's calls and their echoes
  alley2   13-20   the guitar and the Rhodes join, the calls get busier
  narrow   21-24   the bridge (D, E, C#7): two echoes each, from both walls
  alley3   25-32   everything, the vibes in the echo
  street2  33-36   one last call and three echoes, back to the street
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
rng = random.Random(2026120523)
E, S = F(1, 2), F(1, 4)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "E#": 5, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9,
        "A#": 10, "Bb": 10, "B": 11, "B#": 0}
KICK, SNARE, GHOST, HAT, HAT_OPEN = 36, 38, 37, 42, 46
CLAP = (60, 61)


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


FORM = [("street", 1, 5), ("alley", 5, 13), ("alley2", 13, 21), ("narrow", 21, 25), ("alley3", 25, 33),
        ("street2", 33, 37)]
END_BAR = 37
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
VAMP = ["F#m7", "B7"] * 4
PROG = ["F#m7", "B7", "F#m7", "B7"] + VAMP + VAMP + ["Dmaj7", "E", "C#7", "C#7"] + VAMP + ["F#m7", "B7", "F#m7", "F#m7"]
assert len(PROG) == END_BAR - 1
CHORD = {"F#m7": ("F#", "A", "C#", "E"), "B7": ("B", "D#", "F#", "A"), "Dmaj7": ("D", "F#", "A", "C#"),
         "E": ("E", "G#", "B"), "C#7": ("C#", "E#", "G#", "B")}

#: The sax's calls: two beats of notes, then two beats for the wall to answer.
CALLS = [
    [(0, E, "C#5"), (E, S, "E5"), (F(3, 4), S, "F#5"), (1, E, "A5"), (F(3, 2), E, "F#5")],
    [(0, E, "B4"), (E, E, "D#5"), (1, E, "F#5"), (F(3, 2), S, "E5"), (F(7, 4), S, "D#5")],
    [(0, E, "A5"), (E, E, "F#5"), (1, S, "E5"), (F(5, 4), S, "C#5"), (F(3, 2), E, "E5")],
    [(0, 1, "F#5"), (1, E, "E5"), (F(3, 2), E, "D#5")],
    [(0, S, "F#4"), (S, S, "A4"), (E, E, "C#5"), (1, E, "E5"), (F(3, 2), E, "C#5")],
    [(0, E, "D#5"), (E, S, "F#5"), (F(3, 4), S, "A5"), (1, 1, "B5")],
    [(0, E, "A5"), (E, E, "G#5"), (1, E, "F#5"), (F(3, 2), E, "C#5")],
    [(0, F(3, 2), "B4"), (F(3, 2), E, "A4")],
]
BRIDGE = [
    [(0, E, "F#5"), (E, E, "A5"), (1, 1, "C#5")],
    [(0, E, "G#5"), (E, E, "E5"), (1, 1, "B4")],
    [(0, E, "E#5"), (E, E, "G#5"), (1, 1, "B5")],
    [(0, E, "G#5"), (E, S, "E#5"), (F(3, 4), S, "C#5"), (1, 1, "G#4")],
]

sax = Clip(0.004, 4, midi("A2"), midi("C6"))
echo = Clip(0.0, 0, midi("A2"), midi("C6"))
echo2 = Clip(0.0, 0, midi("A2"), midi("C6"))
vibes = Clip(0.0, 0, midi("F3"), midi("F6"))
rhodes = Clip(0.004, 4, midi("E2"), midi("C6"))
guitar = Clip(0.002, 5, midi("E2"), midi("E5"))
bass = Clip(0.002, 4, midi("E1"), midi("G3"))
kit = Clip(0.002, 5, 36, 51)
claps = Clip(0.004, 6, 60, 61)


def call(n: int, notes, vel: int, echoes: int = 1, vibes_too=False):
    """A call, and the wall's answer two beats later from the other side, softer each time."""
    for at, length, name in notes:
        sax.note(T(n) + at, F(length) * F(9, 10), midi(name), vel + (6 if at == 0 else 0))
    for e in range(echoes):
        clip = echo if e % 2 == 0 else echo2
        for at, length, name in notes:
            when = T(n) + 2 * (e + 1) + at
            clip.note(when, F(length) * F(9, 10), midi(name), vel - 14 - 10 * e)
            if vibes_too and e == 0:
                vibes.note(when, F(length), midi(name), vel - 22)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_in(chord: str, lo: str) -> int:
    base = midi(lo)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


# ---- The calls --------------------------------------------------------------------------------------
for k in range(8):
    call(START["alley"] + k, CALLS[k], 88)
    # Rotations stay even, so a call written over B7 still lands on a B7 bar.
    call(START["alley2"] + k, CALLS[(k + 2) % 8], 92)
    call(START["alley3"] + k, CALLS[(k + 4) % 8], 96, vibes_too=True)
for k in range(4):  # the narrow part: two echoes, from both walls, the second running into the next call
    call(START["narrow"] + k, BRIDGE[k], 92, echoes=1)
    for at, length, name in BRIDGE[k]:  # the near wall answers too, but only until the bar line
        if 3 + at < BEATS:
            echo2.note(T(START["narrow"] + k) + 3 + at, min(F(length) * F(4, 5), BEATS - 3 - F(at)), midi(name), 64)
call(END_BAR - 2, CALLS[0], 90, echoes=1)  # the first echo lands on beat 3 of the second-last bar
for clip, offset, vel in ((echo2, 4, 62), (echo, 6, 52)):  # then two more across the last bar
    for at, length, name in CALLS[0]:
        clip.note(T(END_BAR - 2) + offset + at, F(length) * F(4, 5), midi(name), vel)

# ---- The band ---------------------------------------------------------------------------------------
#: The bass riff, sixteenth positions in a bar: (position, degree) where degree is root/octave/fifth/seventh.
RIFF = [(0, "r"), (3, "o"), (6, "7"), (8, "r"), (10, "r"), (11, "5"), (12, "7"), (14, "o")]
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_in(chord, "E1") + (12 if root_in(chord, "E1") < midi("F#1") else 0)
    third = next(p for p in tones(chord, r + 3, r + 4))
    seventh = next(iter(tones(chord, r + 10, r + 11)), r + 10)
    degrees = {"r": r, "o": r + 12, "5": r + 7, "7": seventh if seventh <= midi("G3") else seventh - 12}
    for pos, deg in RIFF:
        p = degrees[deg]
        if p > midi("G3"):
            p -= 12
        bass.note(t + pos * S, S * F(9, 10) if pos not in (0, 8) else E, p, 98 if pos in (0, 8) else 84)
    # Kit: kick on one and the "and" of two, snare on two and four, ghost notes and sixteenth hats.
    thin = section in ("street", "street2") and k < 2
    for pos in (0, 6, 10):
        kit.note(t + pos * S, F(1, 4), KICK, 96 if pos == 0 else 82)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 4), SNARE, 96)
        claps.note(t + beat, F(1, 4), CLAP[beat // 3], 80 if section != "narrow" else 70)
    if not thin:
        for pos in (3, 7, 9, 13, 15):
            kit.note(t + pos * S, F(1, 8), GHOST, 46 + rng.randint(0, 10))
    for pos in range(16):
        if pos == 14 and k % 2 == 1:
            kit.note(t + pos * S, F(1, 4), HAT_OPEN, 70)
        elif not (pos == 15 and k % 2 == 1):
            kit.note(t + pos * S, F(1, 8), HAT, 64 if pos % 4 == 0 else (54 if pos % 2 == 0 else 44))
    # Guitar: a muted sixteenth scratch with the chord on the offbeats, from the second alley on.
    if section in ("alley2", "narrow", "alley3"):
        shell = [p for p in tones(chord, midi("C#4"), midi("B4")) if p % 12 != NOTE[CHORD[chord][0]]][:3]
        for pos in range(16):
            if pos in (2, 6, 10, 14):
                guitar.note(t + pos * S, F(1, 8), shell, 80)
            elif pos % 2 == 1 and rng.random() < 0.7:
                guitar.note(t + pos * S, F(1, 16), shell[:1], 46)
    # Rhodes: stabs on the "and" of one and three, a held chord in the narrow part.
    voicing = [p for p in tones(chord, midi("E3"), midi("D#4")) if p % 12 != NOTE[CHORD[chord][0]]][:3]
    if section == "narrow":
        rhodes.note(t, F(39, 10), voicing, 70)
    elif section in ("alley2", "alley3"):
        for pos in (2, 10):
            rhodes.note(t + pos * S, F(1, 3), voicing, 74)

ALL = {"sax": sax, "echo": echo, "echo2": echo2, "vibes": vibes, "rhodes": rhodes, "guitar": guitar, "bass": bass,
       "kit": kit, "claps": claps}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"sax": 6.0, "echo": 2.0, "echo2": 2.0, "vibes": 2.0, "rhodes": 2.0, "guitar": 0.0, "bass": -1.0, "kit": 0.0,
        "claps": 14.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"street": 0.45, "alley": 0.6, "alley2": 0.7, "narrow": 0.6, "alley3": 0.8, "street2": 0.5}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: between_buildings
title: Between Buildings
description: >-
  A shortcut down the alley, where everything echoes: an F-sharp Dorian
  funk at 100 with a syncopated bass, a tight kit with ghost notes, claps,
  a scratching guitar and Rhodes stabs, and a sax whose short calls come
  back off the far wall two beats later, softer and from the other side.
  Generated by dev/compose_between_buildings.py: edit that, not this file.
notes:
  - 'Form: street 1-4, alley 5-12, alley2 13-20, narrow 21-24, alley3 25-32, street2 33-36; the whole file loops.'
  - 'Every melody is original.'
seed: 2026120523
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: F#, mode: dorian}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: sax, group: sax, program: alto_sax, volume: 104, pan: 30, expression: 108, {sfz("winds.tenor_sax")}}}
  - {{name: echo, group: echo, program: alto_sax, volume: 100, pan: 100, expression: 100, {sfz("winds.tenor_sax")}}}
  - {{name: echo2, group: echo2, program: alto_sax, volume: 100, pan: 20, expression: 100, {sfz("winds.tenor_sax")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 96, pan: 96, expression: 100, {glob("**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz")}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 96, pan: 52, expression: 100, {sfz("epiano.rhodes")}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 96, pan: 76, expression: 100, {glob("**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 110, pan: 62, expression: 110, {glob("**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 100, {sfz("drums.muldjord")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 96, pan: 58, expression: 100, {glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Claps.sfz")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("sax", 150, 0.16, 1.4, 6500, -0.55)}
{chain("echo", 300, 0.34, 2.2, 3500, 0.7)}
{chain("echo2", 300, 0.38, 2.4, 3000, -0.7)}
{chain("vibes", 200, 0.3, 2.2, 7000, 0.6)}
{chain("rhodes", 80, 0.16, 1.4, 7000, 0.0)}
{chain("guitar", 150, 0.12, 1.2, 7000, 0.35)}
{chain("bass", 35, 0.04, 0.8, 3500, 0.0)}
{chain("kit", 30, 0.12, 1.1, 11000, 0.0)}
{chain("claps", 300, 0.2, 1.4, 10000, -0.1)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: -3.5}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.16}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.8, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhodes, guitar, bass, kit, claps]
    tune: [sax, echo, echo2, vibes]
  sections:
    - {{id: alley, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
