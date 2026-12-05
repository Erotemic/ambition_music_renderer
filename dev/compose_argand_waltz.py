"""The Argand Waltz: a turn through the complex plane, danced. Writes its MusicIR v3 score:

    python3 dev/compose_argand_waltz.py scores/active/argand_waltz.music.yaml

The first version (scores/archive/argand_waltz_v1.music.yaml, a General MIDI
score) was a sweet violin waltz at 88 BPM; Jon gave it 4.0: "Boring. I
forget about this." Its heavy sibling, Argand Overdrive, is the one he
liked, for its rotations and its roots of unity, so this is the ballroom
version of the same idea: a Viennese waltz at 176 on the same palindrome
theme (D E F# A B A F# E D, conjugate symmetry), rotated a quarter turn at
a time, as multiplying by i turns the plane: D, F, A flat, B, and home.
Every turn is prepared (the last bar of each key is the next key's
dominant) and swept in by a harp, and the bridge dances the three cube
roots of unity. Strings play the oom-pah-pah, the violins the theme, horns
a countermelody, a glockenspiel sparkles on the repeats.

176 BPM, 3/4. D major. 60 bars, about 1:01; the whole file loops.
  intro    1-4    oom-pah-pah, a harp sweep
  one      5-12   the theme in D on violins
  i       13-20   times i: F, the horns answering
  minus   21-28   times minus one: A flat, the glockenspiel with the violins
  minus_i 29-36   times minus i: B
  roots   37-48   the cube roots of unity: D, F sharp, B flat, twice round
  home    49-56   one: D, everyone
  coda    57-60   the turn home, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 176
BEATS = 3
OUT = Path(sys.argv[1])
rng = random.Random(2026120513)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "Bb": 10, "B": 11}
NAMES = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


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


FORM = [("intro", 1, 5), ("one", 5, 13), ("i", 13, 21), ("minus", 21, 29), ("minus_i", 29, 37), ("roots", 37, 49),
        ("home", 49, 57), ("coda", 57, 61)]
END_BAR = 61
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
#: Each key's rotation from D in semitones (a quarter turn is a minor third).
TURN = {"one": 0, "i": 3, "minus": 6, "minus_i": 9, "home": 0}
NEXT = {"one": "i", "i": "minus", "minus": "minus_i", "minus_i": "roots", "home": "coda"}
#: The theme's harmony as degrees: I I IV V vi IV V, then the pivot to the next key.
DEGREES = [(0, ""), (0, ""), (5, ""), (7, ""), (9, "m"), (5, ""), (7, "")]


def chord_name(root_pc: int, quality: str) -> str:
    return NAMES[root_pc % 12] + quality


def key_prog(turn: int, next_turn: int) -> list[str]:
    bars = [chord_name(2 + turn + d, q) for d, q in DEGREES]
    bars.append(chord_name(2 + next_turn + 7, "7"))  # the next key's dominant: every turn is prepared
    return bars


HARMONY = {"intro": ["D", "D", "A7", "A7"], "coda": ["D", "G", "A7", "A7"],
           "roots": ["D", "D", "F#", "F#", "Bb", "Bb", "D", "D", "F#", "F#", "Bb", "A7"]}
for name in ("one", "i", "minus", "minus_i", "home"):
    nxt = NEXT[name]
    HARMONY[name] = key_prog(TURN[name], TURN.get(nxt, 0))
HARMONY["minus_i"][-1] = "A7"  # into the roots, which start on D
HARMONY["home"][-1] = "A7"
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1


def tones_of(chord: str) -> list[int]:
    root = NOTE[chord[:2]] if len(chord) > 1 and chord[1] in "b#" else NOTE[chord[0]]
    q = chord[len(NAMES[root]) if chord.startswith(NAMES[root]) else 1:]
    if chord[1:2] in ("b", "#"):
        q = chord[2:]
    else:
        q = chord[1:]
    ints = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10)}[q]
    return [(root + i) % 12 for i in ints]


def tones(chord: str, lo: int, hi: int) -> list[int]:
    pcs = set(tones_of(chord))
    return [p for p in range(lo, hi + 1) if p % 12 in pcs]


def root_pc(chord: str) -> int:
    return tones_of(chord)[0]


#: The theme: the real part (three bars), a fill, the imaginary part (three bars), the pivot bar. Semitones from the tonic.
REAL = [(0, F(1, 2), 0), (F(1, 2), F(1, 2), 2), (1, 1, 4), (2, 1, 7), (3, 1, 9), (4, 1, 7), (5, F(1, 2), 4), (F(11, 2), F(1, 2), 2), (6, 3, 0)]
IMAG = [(0, 1, 4), (1, 1, 5), (2, 1, 7), (3, F(3, 2), 9), (F(9, 2), F(1, 2), 7), (5, 1, 5), (6, 1, 4), (7, 1, 2), (8, 1, 0)]
#: The horns' countermelody, an answer on the long notes: degrees from the tonic, a bar each.
COUNTER = [4, 4, 0, 2, 0, 0, 2, -1]

violins = Clip(0.003, 3, midi("G3"), midi("E7"))
glock = Clip(0.0, 3, midi("C5"), midi("C8"))
horns = Clip(0.004, 3, midi("B1"), midi("F5"))
pah = Clip(0.003, 3, midi("C3"), midi("C6"))
oom = Clip(0.003, 3, midi("C1"), midi("C4"))
harp = Clip(0.0, 3, midi("C2"), midi("C7"))
timp = Clip(0.0, 4, midi("C2"), midi("C4"))


def theme(a: int, turn: int, vel: int, clip: Clip = violins, octave: int = 0):
    tonic = midi("D5") + turn + octave
    while tonic > midi("A5") + octave:
        tonic -= 12
    for first, part, bias in ((a, REAL, 0), (a + 4, IMAG, -12)):
        for pos, dur, semis in part:
            clip.note(T(first) + pos, F(dur) * F(9, 10), tonic + bias + semis, vel + (8 if F(pos) % 3 == 0 else 0))
    for fill_bar in (a + 3,):
        tri = tones(PROG[fill_bar - 1], tonic - 5, tonic + 9)[:5]
        for i, p in enumerate(tri):
            clip.note(T(fill_bar) + F(i, 2), F(2, 5), p, vel - 6 + 2 * i)


def sweep(n: int, chord: str, vel: int = 80):
    """A harp sweep up the new chord from the downbeat of bar n, over a beat and a half."""
    keys = tones(chord, midi("D3"), midi("D6"))
    for i, p in enumerate(keys):
        harp.note(T(n) + F(3, 2) * i / len(keys), F(3, 2), p, vel - 10 + i)


# ---- The theme, the turns, the roots ---------------------------------------------------------------
for name, a, b in FORM:
    if name in TURN:
        turn = TURN[name]
        theme(a, turn, 98 if name != "home" else 104)
        if name in ("minus", "home"):
            theme(a, turn, 82, glock, 12)
        if name in ("i", "minus_i", "home"):
            tonic = midi("D3") + turn
            tonic = tonic - 12 if tonic > midi("A3") else tonic
            scale = [0, 2, 4, 5, 7, 9, 11]
            for k, deg in enumerate(COUNTER):
                pitch = tonic + 12 * (deg // 7) + scale[deg % 7] if deg >= 0 else tonic - 1
                horns.note(T(a + k), F(29, 10), pitch + 12, 86)
        sweep(a, PROG[a - 1], 84)
    if name == "roots":
        last = midi("D5")
        for k in range(12):
            n, chord = a + k, PROG[a + k - 1]
            pool = tones(chord, midi("A4"), midi("A6"))
            start = min(pool, key=lambda p: abs(p - last))
            idx = max(0, min(pool.index(start), len(pool) - 4))
            line = pool[idx:idx + 4] + [pool[idx + 2]] + [pool[idx + 1]]  # up a turn and back
            for i, p in enumerate(line):
                violins.note(T(n) + F(i, 2), F(2, 5), p, 92 + (8 if i == 0 else 0))
            glock.note(T(n), F(1), line[0] + 12 if line[0] + 12 <= midi("C8") else line[0], 80)
            last = line[-1]
            horns.note(T(n), F(29, 10), tones(chord, midi("F3"), midi("F4"))[:2], 80)
            if k in (0, 2, 4, 6, 8, 10):
                sweep(n, chord, 78)
    if name == "coda":
        theme_tail = [(0, 1, "F#5"), (1, 1, "E5"), (2, 1, "D5")]
        for k, line in enumerate(([(0, 1, "A5"), (1, 1, "F#5"), (2, 1, "D5")], [(0, 1, "B5"), (1, 1, "G5"), (2, 1, "D5")],
                                  [(0, 1, "C#5"), (1, 1, "E5"), (2, 1, "G5")], [(0, 2, "A5"), (2, 1, "C#5")])):
            for pos, dur, nm in line:
                violins.note(T(a + k) + pos, F(dur) * F(9, 10), midi(nm), 92)
    if name == "intro":
        sweep(a + 2, "A7", 80)
        sweep(a, "D", 76)

# ---- The oom-pah-pah ---------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = midi("C2") + (root_pc(chord) - 0) % 12
    r = r - 12 if r > midi("G2") else r
    bar_in_phrase = k % 2
    oom.note(t, F(9, 10), r if bar_in_phrase == 0 else r + 7 if r + 7 <= midi("C4") else r, 100)
    voicing = []
    for p in tones(chord, midi("F3"), midi("F4")):
        if p % 12 not in {q % 12 for q in voicing}:
            voicing.append(p)
    for beat in (1, 2):
        pah.note(t + beat, F(2, 5), voicing[:3], 78 if beat == 1 else 70)
    if k == 0 and section in ("one", "i", "minus", "minus_i", "roots", "home"):
        timp.note(t, F(3, 2), midi("C2") + (root_pc(chord) - 0) % 12 if midi("C2") + root_pc(chord) <= midi("C4") else r + 12, 108)
    if section == "coda" and k == 3:
        timp.note(t, F(3), midi("A2"), 100)

ALL = {"violins": violins, "glock": glock, "horns": horns, "pah": pah, "oom": oom, "harp": harp, "timp": timp}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


GLOCK = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Glockenspiel.sfz', settings: {fold_to_range: false}}"
PIZZ = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Virtual-Playing-Orchestra3/Strings/basses-SEC-pizzicato.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"violins": 11.0, "glock": 2.0, "horns": 0.0, "pah": 7.0, "oom": -1.0, "harp": 4.0, "timp": 0.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"intro": 0.5, "one": 0.7, "i": 0.75, "minus": 0.8, "minus_i": 0.85, "roots": 0.8, "home": 0.95, "coda": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: argand_waltz
title: "The Argand Waltz \\u2014 a turn through the complex plane"
description: >-
  The ballroom sibling of Argand Overdrive: a Viennese waltz in D at 176 BPM
  on the palindrome theme, rotated a quarter turn at a time as multiplying by
  i turns the plane (D, F, A flat, B, home), every turn prepared by the next
  key's dominant and swept in by a harp; the bridge dances the cube roots of
  unity. Strings on the oom-pah-pah, violins on the theme, horns answering, a
  glockenspiel on the repeats, timpani at each turn. Generated by
  dev/compose_argand_waltz.py: edit that, not this file.
notes:
  - 'Form: intro 1-4, one 5-12 (D), i 13-20 (F), minus 21-28 (A flat), minus_i 29-36 (B), roots 37-48, home 49-56, coda 57-60; the whole file loops.'
  - 'The palindrome theme and the cube roots come from the first version; every other melody is original.'
seed: 2026120513
timebase: {{ppq: 960}}
meter: 3/4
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
  - {{name: violins, group: violins, program: violin, volume: 104, pan: 46, expression: 108, {sfz("strings.violins_1")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 80, expression: 100, {GLOCK}}}
  - {{name: horns, group: horns, program: french_horn, volume: 100, pan: 70, expression: 104, {sfz("orchestra.horns_sustain")}}}
  - {{name: pah, group: pah, program: string_ensemble_1, volume: 100, pan: 60, expression: 104, {sfz("strings.violins_2_staccato")}}}
  - {{name: oom, group: oom, program: contrabass, volume: 108, pan: 64, expression: 110, {PIZZ}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 30, expression: 104, {sfz("folk.harp")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 64, expression: 108, {sfz("vpo.timpani_hit")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("violins", 180, 0.26, 2.0, 5000, -0.2)}
{chain("glock", 600, 0.26, 2.0, 10000, 0.45)}
{chain("horns", 80, 0.26, 2.2, 5000, 0.3)}
{chain("pah", 200, 0.22, 1.8, 8000, 0.1)}
{chain("oom", 30, 0.2, 1.6, 3000)}
{chain("harp", 120, 0.3, 2.4, 9000, -0.5)}
{chain("timp", 40, 0.25, 2.0, 5000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: -4.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.0, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [pah, oom, harp, timp]
    tune: [violins, glock, horns]
  sections:
    - {{id: ballroom, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
