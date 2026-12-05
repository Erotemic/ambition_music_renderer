"""Ninety-Five More Years: Orchestral Fury. Writes its MusicIR v3 score:

    python3 dev/compose_ninety_five_more_years_orchestral_fury.py scores/active/ninety_five_more_years_orchestral_fury.music.yaml

The first version (scores/archive/ninety_five_more_years_orchestral_fury_v1.music.yaml)
built an orchestral anger cue around a 32-bar piano piece, the cue's spine,
which it kept note for note at bars 5-36; Jon gave it 5.0: "Really wants major
polish / rework." The piano stays exactly as it was (this script reads its 483
notes from the archived first version), and everything around it is new and
made literal. The cue is about a copyright term that keeps being extended:
the brass shout the title in its speech rhythm (NINE-ty-FIVE more YEARS), a
rubber stamp (a bass drum and a woodblock) comes down on every renewal, the
claves type the fine print with a bell at the end of each line, the horns
protest, a fanfare celebrates a victory that is not one, a tuba says
DE-NIED, and the coda renews the whole thing again, faster.

4/4, quarter = 168, pushing to 184 from bar 40. D minor. 48 bars, about 66 s.
  cease     1-4    the motto, hammered chords, the rage cell, a stamp
  fine      5-8    the piano alone with the typed fine print and a mumbling clarinet
  renewal   9-16   a staccato string engine, RE-NEWED stabs and stamps, the motto
  protest  17-24   the horns and trombones sing a protest over a snare march
  chase    25-32   3+3+2 string motors, trumpet triplets
  victory  33-36   a fanfare and a glockenspiel, deflating into D minor
  denied   37-40   DE-NIED on the tuba, a stamp, DE-NIED on the trombones, the rage cell
  coda     41-48   renewed again: the motto on every chord, faster, a last stamp
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

import yaml

from score_record import write_score

BPM = 168
BEATS = 4
OUT = Path(sys.argv[1])
ARCHIVE = Path(__file__).resolve().parent.parent / "scores/archive/ninety_five_more_years_orchestral_fury_v1.music.yaml"
rng = random.Random(2026120519)
E, S = F(1, 2), F(1, 4)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "Bb": 10, "B": 11}
HIT = 60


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


FORM = [("cease", 1, 5), ("fine", 5, 9), ("renewal", 9, 17), ("protest", 17, 25), ("chase", 25, 33),
        ("victory", 33, 37), ("denied", 37, 41), ("coda", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
#: The first version's harmony for bars 1-40 (the piano's own changes at 5-36); a new coda.
PROG = ["Dm", "Eb", "Gm", "A7", "Dm", "Bbmaj7", "C6", "A7",
        "Dm", "F", "Gm", "A7", "Bb", "C", "A7", "Dm",
        "Gm", "Eb", "F", "Dm", "Bbmaj7", "C7", "Am7", "A7",
        "Dm", "F", "Gm", "A7", "Bb", "C6", "A7", "Dm",
        "Bbmaj7", "C7", "A7", "Dm", "Dm", "Bb", "Gm", "A7",
        "Dm", "Eb", "Gm", "A7", "Dm", "Bb", "Gm", "A7"]
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ("D", "F", "A"), "Eb": ("Eb", "G", "Bb"), "Gm": ("G", "Bb", "D"), "A7": ("A", "C#", "E", "G"),
         "Bbmaj7": ("Bb", "D", "F", "A"), "C6": ("C", "E", "G", "A"), "F": ("F", "A", "C"), "Bb": ("Bb", "D", "F"),
         "C": ("C", "E", "G"), "C7": ("C", "E", "G", "Bb"), "Am7": ("A", "C", "E", "G")}


def tones(chord: str, lo: int, hi: int, triad=False) -> list[int]:
    names = CHORD[chord][:3] if triad else CHORD[chord]
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in names}]


def root(chord: str, lo: str) -> int:
    base = midi(lo)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


piano = Clip(0.0, 0, midi("A0"), midi("C8"))
violins = Clip(0.003, 4, midi("G3"), midi("E7"))
vln_st = Clip(0.002, 5, midi("G3"), midi("E7"))
vln2_st = Clip(0.002, 5, midi("G3"), midi("E6"))
celli = Clip(0.002, 4, midi("C2"), midi("A4"))
basses = Clip(0.003, 3, midi("C1"), midi("G3"))
horns = Clip(0.004, 4, midi("A2"), midi("F5"))
trumpets = Clip(0.003, 4, midi("F#3"), midi("D6"))
trombones = Clip(0.004, 4, midi("E2"), midi("F4"))
tuba = Clip(0.004, 3, midi("D#1"), midi("D3"))
clarinet = Clip(0.003, 5, midi("D3"), midi("A6"))
timp = Clip(0.002, 4, midi("D2"), midi("A3"))
snare = Clip(0.002, 6, HIT, HIT)
claves = Clip(0.004, 8, 60, 61)
glock = Clip(0.0, 3, midi("C5"), midi("C8"))
cym = Clip(0.0, 3, HIT, HIT)
stamp = Clip(0.0, 3, HIT, HIT)
block = Clip(0.0, 3, 60, 62)

# ---- The piano spine, exactly as the first version kept it ------------------------------------------
_v1 = yaml.safe_load(ARCHIVE.read_text())
SPINE = _v1["sections"][0]["layers"][0]["notes"]
assert len(SPINE) == 483, len(SPINE)
for bar0, beat, name, dur, vel in SPINE:
    piano.note(T(bar0 + 1) + F(str(beat)), F(str(dur)), midi(name), vel)


def do_stamp(at, vel=110):
    """The rubber stamp: a thud and a knock together."""
    stamp.note(at, F(1), HIT, vel)
    block.note(at, F(1, 2), 60, vel - 6)


#: The motto, NINE-ty-FIVE more YEARS, from the chord's root up: root, root, fifth, fourth, fifth.
MOTTO_RHYTHM = [(0, F(3, 4)), (F(3, 4), S), (1, 1), (2, E), (F(5, 2), F(3, 2))]


def motto(n: int, clip: Clip, base: int, vel: int, minor_fourth=True):
    steps = [0, 0, 7, 5, 7]
    for (at, length), step in zip(MOTTO_RHYTHM, steps):
        clip.note(T(n) + at, length * F(9, 10), base + step, vel + (10 if at in (0, 1) else 0))


def hammer(n: int, chord: str, vel: int, beats=(0, F(3, 2), 3)):
    """Tutti chords on a 3+3+2 skeleton."""
    for beat in beats:
        brass = tones(chord, midi("A3"), midi("A4"), triad=True)
        trumpets.note(T(n) + beat, F(1, 3), brass, vel)
        horns.note(T(n) + beat, F(1, 3), tones(chord, midi("D3"), midi("D4"), triad=True), vel - 6)
        trombones.note(T(n) + beat, F(1, 3), tones(chord, midi("F2"), midi("F3"), triad=True), vel - 4)
        vln_st.note(T(n) + beat, F(1, 3), tones(chord, midi("A4"), midi("A5"), triad=True), vel - 4)
        celli.note(T(n) + beat, F(1, 3), root(chord, "C2") + 12, vel)
        basses.note(T(n) + beat, F(1, 3), root(chord, "C2"), vel)


def rage(n: int, chord: str, vel: int, crescendo=False):
    """The rage cell: the root hammered in eighths, accents on the 3+3+2."""
    r = root(chord, "C2")
    for i in range(8):
        v = vel + (12 if i in (0, 3, 6) else 0) + (i * 3 if crescendo else 0)
        celli.note(T(n) + i * E, E * F(4, 5), r + 12, v)
        basses.note(T(n) + i * E, E * F(4, 5), r, v - 4)
        vln2_st.note(T(n) + i * E, E * F(4, 5), r + 36 if r + 36 <= midi("E6") else r + 24, v - 10)


# ---- cease (1-4) ------------------------------------------------------------------------------------
motto(1, trumpets, midi("D5"), 104)
motto(1, horns, midi("D4"), 98)
for n in (1,):
    basses.note(T(n), F(4), midi("D2"), 96)
    celli.note(T(n), F(4), midi("D3"), 92)
hammer(2, "Eb", 108)
do_stamp(T(2) + 3)
motto(3, trombones, midi("G3"), 102)
motto(3, horns, midi("G3"), 96)
basses.note(T(3), F(4), midi("G1"), 96)
rage(4, "A7", 84, crescendo=True)
for i in range(16):
    snare.note(T(4) + i * S, S, HIT, 60 + 3 * i)
cym.note(T(1), F(2), HIT, 108)
timp.note(T(1), F(1), midi("D2"), 110)
timp.note(T(3), F(1), midi("G2"), 104)
for i in range(8):
    timp.note(T(4) + 2 + i * S, S, midi("A2"), 74 + 4 * i)

# ---- fine (5-8): the fine print, typed ---------------------------------------------------------------
for n in range(5, 9):
    chord = PROG[n - 1]
    # Typing: claves in sixteenths with gaps, a bell at the end of every other line.
    for i in range(16):
        if rng.random() < 0.55 and not (n % 2 == 0 and i >= 12):
            claves.note(T(n) + i * S, F(1, 8), 60 + rng.randint(0, 1), 58 + rng.randint(0, 18))
    if n % 2 == 0:
        glock.note(T(n) + 3, F(1), midi("A6"), 92)
    # The small print: a clarinet mumbling staccato in its low register, chord tones and steps.
    pool = tones(chord, midi("D4"), midi("A4"))
    walk = pool[0]
    for i in range(0, 8):
        if i in (0, 3, 6) or rng.random() < 0.5:
            walk = rng.choice([p for p in pool if abs(p - walk) <= 5] or pool)
            clarinet.note(T(n) + i * E, F(1, 4), walk, 62 + (8 if i in (0, 3, 6) else 0))
do_stamp(T(8) + F(7, 2), 104)

# ---- renewal (9-16): the engine ---------------------------------------------------------------------
for n in range(9, 17):
    chord = PROG[n - 1]
    r = root(chord, "C2")
    for i in range(8):
        basses.note(T(n) + i * E, E * F(4, 5), r, 86 + (10 if i in (0, 3, 6) else 0))
        if i % 2 == 1:
            vln_st.note(T(n) + i * E, F(1, 3), tones(chord, midi("D4"), midi("D5"), triad=True), 80)
            vln2_st.note(T(n) + i * E, F(1, 3), tones(chord, midi("A3"), midi("A4"), triad=True), 74)
    celli.note(T(n), F(1, 2), r + 12, 92)
    celli.note(T(n) + F(3, 2), F(1, 2), r + 12, 86)
    celli.note(T(n) + 3, F(1, 2), r + 12, 88)
    timp_root = min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == r % 12), default=midi("D2"))
    timp.note(T(n), F(1), timp_root, 96)
    for beat in (1, 3):
        snare.note(T(n) + beat, S, HIT, 84)
    if n in (12, 14):  # RE-NEWED: two stabs and a stamp
        hammer(n, chord, 104, beats=(2, 3))
        do_stamp(T(n) + 3)
motto(16, trumpets, midi("D5"), 106)
motto(16, horns, midi("D4"), 100)
cym.note(T(9), F(2), HIT, 100)

# ---- protest (17-24) --------------------------------------------------------------------------------
PROTEST = [[(0, 2, "D4"), (2, 1, "Bb3"), (3, 1, "D4")], [(0, 2, "Eb4"), (2, 2, "G4")],
           [(0, 3, "F4"), (3, 1, "Eb4")], [(0, 4, "D4")],
           [(0, 2, "F4"), (2, 1, "D4"), (3, 1, "F4")], [(0, 2, "G4"), (2, 2, "Bb4")],
           [(0, 2, "A4"), (2, 1, "G4"), (3, 1, "E4")], [(0, 2, "C#4"), (2, 1, "E4"), (3, 1, "A4")]]
for k, bar in enumerate(PROTEST):
    n = 17 + k
    for at, length, name in bar:
        horns.note(T(n) + at, F(length) * F(19, 20), midi(name), 96 + (8 if at == 0 else 0))
        trombones.note(T(n) + at, F(length) * F(19, 20), midi(name) - 12, 88)
        if k >= 4:
            violins.note(T(n) + at, F(length) * F(19, 20), midi(name) + 12, 90)
    chord = PROG[n - 1]
    r = root(chord, "C2")
    basses.note(T(n), F(2), r, 88)
    basses.note(T(n) + 2, F(2), r, 82)
    for i, (beat, vel) in enumerate(((0, 96), (E + S, 70), (1, 82), (2, 90), (2 + E, 72), (2 + E + S, 72), (3, 84), (3 + E, 70))):
        snare.note(T(n) + beat, S, HIT, vel)
    timp.note(T(n), F(1), min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == r % 12), default=midi("D2")), 90)
cym.note(T(17), F(2), HIT, 100)
cym.note(T(21), F(2), HIT, 96)

# ---- chase (25-32) ----------------------------------------------------------------------------------
for n in range(25, 33):
    chord = PROG[n - 1]
    r = root(chord, "C2")
    upper = tones(chord, midi("D5"), midi("D6"), triad=True)
    for i in range(8):
        accent = i in (0, 3, 6)
        vln_st.note(T(n) + i * E, F(1, 3), upper[i % len(upper)] if not accent else upper[-1], 90 if accent else 72)
        celli.note(T(n) + i * E, F(1, 3), r + 12 + (7 if i % 2 else 0), 88 if accent else 74)
        snare.note(T(n) + i * E, F(1, 8), HIT, 92 if accent else 66)
    basses.note(T(n), F(3, 2), r, 92)
    basses.note(T(n) + F(3, 2), F(3, 2), r, 86)
    basses.note(T(n) + 3, F(1), r + 7 if r + 7 <= midi("G3") else r, 84)
    # Trumpet triplets on two and four, answered by the horns on the next beat.
    triad = tones(chord, midi("A4"), midi("A5"), triad=True)[:3]
    for beat, clip, shift, vel in ((1, trumpets, 0, 96), (2, horns, -12, 90), (3, trumpets, 0, 98)):
        for j, p in enumerate(triad):
            clip.note(T(n) + beat + F(j, 3), F(1, 4), p + shift, vel + (6 if j == 0 else 0))
    timp.note(T(n), F(1), min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == r % 12), default=midi("D2")), 100)
cym.note(T(25), F(2), HIT, 104)

# ---- victory (33-36) --------------------------------------------------------------------------------
FANFARE = [[(0, E, "F4"), (E, E, "F4"), (1, 1, "Bb4"), (2, 2, "D5")], [(0, E, "G4"), (E, E, "G4"), (1, 1, "C5"), (2, 2, "E5")],
           [(0, E, "A4"), (E, E, "A4"), (1, 1, "C#5"), (2, 2, "E5")]]
for k, bar in enumerate(FANFARE):
    n = 33 + k
    for at, length, name in bar:
        trumpets.note(T(n) + at, F(length) * F(9, 10), midi(name), 104)
        horns.note(T(n) + at, F(length) * F(9, 10), midi(name) - 12, 96)
    chord = PROG[n - 1]
    trombones.note(T(n), F(39, 10), tones(chord, midi("F2"), midi("E3"), triad=True), 86)
    basses.note(T(n), F(4), root(chord, "C2"), 90)
    glock.note(T(n) + 2, F(2), midi(bar[-1][2]) + 12, 84)
    cym.note(T(n), F(2), HIT, 96)
    for i in range(8):
        vln_st.note(T(n) + i * E, F(1, 3), tones(chord, midi("A4"), midi("A5"), triad=True)[i % 3], 78)
# ...and it deflates: the trombones slump down into D minor.
for i, name in enumerate(("A3", "Ab3", "G3", "F3")):
    trombones.note(T(36) + i, F(19, 20), midi(name), 96 - 4 * i)
basses.note(T(36), F(4), midi("D2"), 84)

# ---- denied (37-40) ---------------------------------------------------------------------------------
tuba.note(T(37), F(9, 10), midi("A2"), 110)
tuba.note(T(37) + 1, F(19, 10), midi("D2"), 114)
do_stamp(T(37) + 3, 116)
timp.note(T(37) + 3, F(1), midi("D2"), 104)
violins.note(T(38) + 2, F(1, 4), midi("F5"), 54)  # a single nervous pizzicato-length note in the silence
trombones.note(T(39), F(9, 10), [midi("D3"), midi("Bb3")], 108)
trombones.note(T(39) + 1, F(19, 10), [midi("G2"), midi("D3")], 112)
tuba.note(T(39) + 1, F(19, 10), midi("G1"), 110)
do_stamp(T(39) + 3, 118)
rage(40, "A7", 80, crescendo=True)
for i in range(16):
    snare.note(T(40) + i * S, S, HIT, 58 + 3 * i)
for i in range(8):
    timp.note(T(40) + 2 + i * S, S, midi("A2"), 76 + 4 * i)

# ---- coda (41-48): renewed again ---------------------------------------------------------------------
for n in range(41, 49):
    chord = PROG[n - 1]
    r = root(chord, "C2")
    rage(n, chord, 88)
    for i in range(16):
        snare.note(T(n) + i * S, F(1, 8), HIT, 82 if i % 4 == 0 else 62)
    timp.note(T(n), F(1), min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == r % 12), default=midi("D2")), 104)
    if n % 2 == 1:
        top = root(chord, "C5")
        motto(n, trumpets, top if top <= midi("D5") else top - 12, 108)
        motto(n, horns, (top if top <= midi("D5") else top - 12) - 12, 100)
        cym.note(T(n), F(2), HIT, 104)
    else:
        hammer(n, chord, 106)
    violins.note(T(n), F(39, 10), tones(chord, midi("D5"), midi("D6"), triad=True)[-1], 88)
do_stamp(T(48) + 3, 120)

ALL = {"piano": piano, "violins": violins, "vln_st": vln_st, "vln2_st": vln2_st, "celli": celli, "basses": basses,
       "horns": horns, "trumpets": trumpets, "trombones": trombones, "tuba": tuba, "clarinet": clarinet, "timp": timp,
       "snare": snare, "claves": claves, "glock": glock, "cym": cym, "stamp": stamp, "block": block}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


def vcsl(path: str) -> str:
    return glob(f"**/VCSL-1.2.2-RC/{path}.sfz")


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"piano": 7.0, "violins": 6.0, "vln_st": 4.0, "vln2_st": 2.0, "celli": 4.0, "basses": 3.0, "horns": 6.0,
        "trumpets": 10.0, "trombones": 4.0, "tuba": 8.0, "clarinet": 14.0, "timp": 3.0, "snare": 8.0, "claves": 13.0,
        "glock": 10.0, "cym": 11.0, "stamp": 8.0, "block": 10.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"cease": 0.95, "fine": 0.45, "renewal": 0.75, "protest": 0.8, "chase": 0.9, "victory": 0.85, "denied": 0.5,
          "coda": 1.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: ninety_five_more_years_orchestral_fury
title: Ninety-Five More Years — Orchestral Fury
description: >-
  An orchestral fury about a copyright term that keeps being extended,
  around the cue's original 32-bar piano piece (kept note for note at bars
  5-36). The brass shout the title in its speech rhythm, a rubber stamp
  comes down on every renewal, claves type the fine print with a bell at
  each line, the horns protest, a fanfare deflates, a tuba says DE-NIED,
  and the coda renews it all again, faster. Generated by
  dev/compose_ninety_five_more_years_orchestral_fury.py: edit that, not this file.
notes:
  - 'Form: cease 1-4, fine 5-8, renewal 9-16, protest 17-24, chase 25-32, victory 33-36, denied 37-40, coda 41-48; the whole file loops.'
  - 'The piano at bars 5-36 is the first version''s 483 notes, unchanged; every other melody is original.'
seed: 2026120519
timebase: {{ppq: 960}}
meter: 4/4
tempo:
  bpm: {BPM}
  events:
    - {{from: {{bar: 40, beat: 1}}, to: {{bar: 44, beat: 1}}, bpm: [168, 184], curve: linear}}
key: {{tonic: D, mode: minor}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 104, pan: 56, expression: 108, {sfz("freepats.salamander_grand")}}}
  - {{name: violins, group: violins, program: violin, volume: 104, pan: 40, expression: 106, {sfz("strings.violins_1")}}}
  - {{name: vln_st, group: vln_st, program: string_ensemble_1, volume: 100, pan: 36, expression: 104, {sfz("strings.violins_1_staccato")}}}
  - {{name: vln2_st, group: vln2_st, program: string_ensemble_1, volume: 100, pan: 52, expression: 104, {sfz("strings.violins_2_staccato")}}}
  - {{name: celli, group: celli, program: cello, volume: 104, pan: 70, expression: 106, {sfz("strings.celli_staccato")}}}
  - {{name: basses, group: basses, program: contrabass, volume: 104, pan: 74, expression: 106, {sfz("strings.basses")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 100, pan: 58, expression: 104, {sfz("orchestra.horns_sustain")}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 104, pan: 72, expression: 108, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 100, pan: 80, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 104, pan: 76, expression: 106, {glob("**/WarTuba/War_tuba/Programs/2-solo-poly.sfz")}}}
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 100, pan: 30, expression: 104, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 106, {sfz("vpo.timpani_hit")}}}
  - {{name: snare, group: snare, is_drum: true, volume: 100, pan: 58, expression: 104, {vcsl("Membranophones/Struck Membranophones/Legacy Snares - drum3_marching")}}}
  - {{name: claves, group: claves, is_drum: true, volume: 100, pan: 40, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claves")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 30, expression: 100, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: cym, group: cym, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Idiophones/Struck Idiophones/Clash Cymbals 1")}}}
  - {{name: stamp, group: stamp, is_drum: true, volume: 104, pan: 64, expression: 106, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
  - {{name: block, group: block, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Idiophones/Struck Idiophones/Woodblock")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("piano", 50, 0.16, 1.6, 10000, 0.0)}
{chain("violins", 200, 0.24, 2.0, 9000, -0.3)}
{chain("vln_st", 200, 0.2, 1.8, 9000, -0.4)}
{chain("vln2_st", 200, 0.2, 1.8, 8000, -0.15)}
{chain("celli", 60, 0.2, 1.8, 5000, 0.2)}
{chain("basses", 30, 0.2, 2.0, 2500, 0.25)}
{chain("horns", 90, 0.26, 2.2, 5000, 0.1)}
{chain("trumpets", 150, 0.22, 2.0, 10000, 0.25)}
{chain("trombones", 70, 0.24, 2.2, 5000, 0.35)}
{chain("tuba", 30, 0.2, 2.0, 3000, 0.2)}
{chain("clarinet", 150, 0.18, 1.6, 7000, -0.4)}
{chain("timp", 40, 0.22, 2.2, 4000, 0.0)}
{chain("snare", 150, 0.18, 1.6, 10000, -0.1)}
{chain("claves", 400, 0.14, 1.2, 10000, -0.3)}
{chain("glock", 600, 0.26, 2.0, 9000, -0.4)}
{chain("cym", 300, 0.24, 2.4, 12000, 0.0)}
{chain("stamp", 25, 0.14, 1.2, 3000, 0.0)}
{chain("block", 300, 0.12, 1.0, 8000, 0.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3000, q: 0.8, db: -3.0}}
          - {{type: peak, hz: 7500, q: 0.7, db: 3.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [vln_st, vln2_st, celli, basses, timp, snare, cym, stamp, block, claves]
    tune: [piano, violins, horns, trumpets, trombones, tuba, clarinet, glock]
  sections:
    - {{id: fury, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars")
