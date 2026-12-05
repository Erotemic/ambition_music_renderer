"""Windows Still Lit: who else is up at two in the morning. Writes its MusicIR v3 score:

    python3 dev/compose_windows_still_lit.py scores/active/windows_still_lit.music.yaml

The first version (scores/archive/windows_still_lit_v1.music.yaml) was a
slow 3/4 of harp and violas under a flute; Jon gave it 5.2: "Schmaltzy! I
don't like schmaltzy songs." This one keeps the three-beat span and the
late hour and loses the sentiment: a night-owl jazz waltz in E at 138 for
an alto sax and a vibraphone over brushes, upright bass and Rhodes, and the
windows of the block across the street lighting up one by one as celesta
notes on a pentatonic grid.

3/4, quarter = 138. E major. 40 bars, about 52 s.
  windows   1-4    the Rhodes and the celesta: lights coming on
  tune      5-20   the sax's tune, the vibes answering at the ends of phrases
  vibes    21-28   the vibes take a chorus, the sax riffing under it
  tune2    29-36   the tune's second half, both of them
  lights   37-40   the windows again, a few going out
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 138
BEATS = 3
OUT = Path(sys.argv[1])
rng = random.Random(2026120522)
E = F(1, 2)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10,
        "Bb": 10, "B": 11}
KICK, RIDE, HAT_FOOT, BRUSH = 36, 51, 44, 38


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def sw(at) -> F:
    at = F(at)
    whole = at.numerator // at.denominator
    return whole + F(2, 3) if at - whole == E else at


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


FORM = [("windows", 1, 5), ("tune", 5, 21), ("vibes", 21, 29), ("tune2", 29, 37), ("lights", 37, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
#: A jazz waltz in E: two bars to a chord mostly, ii-V turns.
TUNE_CHORDS = ["Emaj7", "Emaj7", "C#m7", "C#m7", "F#m7", "B7", "Emaj7", "G#7",
               "Amaj7", "Am7", "G#m7", "C#7", "F#m7", "B7", "Emaj7", "B7"]
PROG = (["Emaj7", "Amaj7", "Emaj7", "B7"] + TUNE_CHORDS + TUNE_CHORDS[:8] + TUNE_CHORDS[8:]
        + ["Emaj7", "Amaj7", "Emaj7", "B7"])
assert len(PROG) == END_BAR - 1, len(PROG)
CHORD = {"Emaj7": ("E", "G#", "B", "D#"), "C#m7": ("C#", "E", "G#", "B"), "F#m7": ("F#", "A", "C#", "E"),
         "B7": ("B", "D#", "F#", "A"), "G#7": ("G#", "B#", "D#", "F#"), "Amaj7": ("A", "C#", "E", "G#"),
         "Am7": ("A", "C", "E", "G"), "G#m7": ("G#", "B", "D#", "F#"), "C#7": ("C#", "E#", "G#", "B")}
NOTE.update({"B#": 0, "E#": 5})

#: The sax's tune, sixteen bars: (beat, beats, note); swung eighths.
TUNE = [
    [(0, 1, "B4"), (1, E, "G#4"), (F(3, 2), E, "B4"), (2, 1, "D#5")],
    [(0, 2, "E5"), (2, E, "D#5"), (F(5, 2), E, "C#5")],
    [(0, 1, "B4"), (1, E, "G#4"), (F(3, 2), E, "E4"), (2, 1, "G#4")],
    [(0, 3, "B4")],
    [(0, 1, "A4"), (1, E, "C#5"), (F(3, 2), E, "E5"), (2, 1, "A5")],
    [(0, E, "G#5"), (E, E, "F#5"), (1, 1, "D#5"), (2, 1, "B4")],
    [(0, 2, "E5"), (2, 1, "B4")],
    [(0, 1, "B#4"), (1, 1, "D#5"), (2, 1, "F#5")],
    [(0, 1, "E5"), (1, E, "C#5"), (F(3, 2), E, "A4"), (2, 1, "G#4")],
    [(0, 1, "G4"), (1, E, "A4"), (F(3, 2), E, "C5"), (2, 1, "E5")],
    [(0, 1, "D#5"), (1, E, "B4"), (F(3, 2), E, "G#4"), (2, 1, "F#4")],
    [(0, 1, "E#4"), (1, 1, "G#4"), (2, 1, "B4")],
    [(0, 1, "A4"), (1, E, "C#5"), (F(3, 2), E, "E5"), (2, 1, "F#5")],
    [(0, E, "A5"), (E, E, "F#5"), (1, 1, "D#5"), (2, 1, "C#5")],
    [(0, 3, "E5")],
    [(0, 1, "D#5"), (1, 1, "F#5"), (2, 1, "A5")],
]
#: The vibes' answers at the ends of the tune's phrases (bars 4, 8, 12, 16 of the tune).
ANSWERS = {3: [(0, E, "E5"), (E, E, "F#5"), (1, E, "G#5"), (F(3, 2), E, "B5"), (2, 1, "E6")],
           7: [(0, E, "D#6"), (E, E, "B5"), (1, E, "F#5"), (F(3, 2), E, "D#5"), (2, 1, "B#5")],
           11: [(0, E, "B5"), (E, E, "G#5"), (1, E, "E#5"), (F(3, 2), E, "C#5"), (2, 1, "G#5")],
           15: [(0, E, "A5"), (E, E, "F#5"), (1, E, "D#5"), (F(3, 2), E, "B4"), (2, 1, "A5")]}

sax = Clip(0.004, 4, midi("A2"), midi("C6"))
vibes = Clip(0.002, 4, midi("F3"), midi("F6"))
rhodes = Clip(0.004, 4, midi("E2"), midi("C6"))
celesta = Clip(0.0, 3, midi("C4"), midi("C8"))
bass = Clip(0.003, 4, midi("E1"), midi("G3"))
kit = Clip(0.003, 5, 36, 51)

SUNG: dict[int, set[int]] = {}


def play(clip: Clip, a: int, bars, vel: int, shift: int = 0, legato=F(9, 10), mark=True):
    for k, bar in enumerate(bars):
        for at, length, name in bar:
            key = midi(name) + shift
            clip.note(T(a + k) + sw(at), F(length) * legato, key, vel + (8 if F(at) == 0 else 0))
            if mark and length >= 1:
                SUNG.setdefault(a + k, set()).add(key)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] % 12 for x in CHORD[chord]}]


def root_in(chord: str, lo: str) -> int:
    base = midi(lo)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]] % 12)


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


# ---- The tunes -------------------------------------------------------------------------------------
play(sax, START["tune"], TUNE, 90)
for k, bars in ANSWERS.items():
    play(vibes, START["tune"] + k, [bars], 84, mark=False)
# The vibes' chorus: the tune's shape an octave up, broken into eighths around each long note.
a = START["vibes"]
for k, bar in enumerate(TUNE[:8]):
    n = a + k
    pool = tones(PROG[n - 1], midi("B4"), midi("E6"))
    for at, length, name in bar:
        key = midi(name) + 12
        if key > midi("F6"):
            key -= 12
        vibes.note(T(n) + sw(at), F(length) * F(9, 10), key, 90)
        if length >= 2:  # fill a long note with a quick figure down the chord
            below = [p for p in pool if p < key][-3:][::-1]
            for j, p in enumerate(below):
                vibes.note(T(n) + at + 1 + j * F(1, 3), F(1, 3), p, 74)
    SUNG.setdefault(n, set())
    # The sax riffs under it: a two-note figure on the chord's third and seventh.
    guide = [p for p in tones(PROG[n - 1], midi("D4"), midi("B4")) if p % 12 in
             {NOTE[CHORD[PROG[n - 1]][1]] % 12, NOTE[CHORD[PROG[n - 1]][3]] % 12}][:2]
    for j, p in enumerate(guide):
        sax.note(T(n) + 1 + sw(E) * j, F(1, 2), p, 70)
play(sax, START["tune2"], TUNE[8:], 94)
play(vibes, START["tune2"], TUNE[8:], 70, mark=False)

# Windows lighting up: celesta notes on an E pentatonic grid, a few at a time, rising; then some going out.
GRID = [p for p in range(midi("E5"), midi("E7") + 1) if p % 12 in {4, 6, 8, 11, 1}]
lit: list[int] = []
for n in list(range(1, 5)) + list(range(37, 41)):
    for beat in (0, 1, 2):
        if rng.random() < (0.85 if n < 5 else 0.55):
            p = rng.choice(GRID[: 4 + 2 * ((n - 1) % 4) + beat])
            celesta.note(T(n) + beat + rng.choice([0, F(1, 3), F(2, 3)]), F(1), p, 66 + rng.randint(0, 14))

# ---- The rhythm section -----------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    # Rhodes: rootless shells on one, a soft push on the "and" of two.
    shell = [p for p in tones(chord, midi("E3"), midi("D#4")) if p % 12 != NOTE[CHORD[chord][0]] % 12][:3]
    shell = clear(shell, n) or shell[:2]
    rhodes.note(t, F(9, 10), shell, 72)
    if k % 2 == 1:
        rhodes.note(t + sw(F(3, 2)), F(1), shell, 62)
    if section in ("windows", "lights"):
        continue
    # Bass: a jazz waltz, the root on one, walking on the other beats into the next chord.
    nxt = PROG[n % (END_BAR - 1)]
    r = root_in(chord, "E1") + (12 if root_in(chord, "E1") < midi("G1") else 0)
    target = root_in(nxt, "E1") + (12 if root_in(nxt, "E1") < midi("G1") else 0)
    mid = min((p for p in tones(chord, r + 3, r + 8)), default=r + 7)
    approach = target - 1 if (target - 1) % 12 in {NOTE[x] % 12 for x in CHORD[chord]} or rng.random() < 0.5 else target + 1
    for i, p in enumerate((r, mid, approach if midi("E1") <= approach <= midi("G3") else mid)):
        bass.note(t + i, F(9, 10), p, 92 if i == 0 else 80)
    # Brushes: the ride's ding-ding-da-ding in three, the hat's foot on two and three.
    kit.note(t, F(1, 2), RIDE, 74)
    kit.note(t + 1, F(1, 2), RIDE, 66)
    kit.note(t + 1 + F(2, 3), F(1, 3), RIDE, 56)
    kit.note(t + 2, F(1, 2), RIDE, 68)
    for beat in (1, 2):
        kit.note(t + beat, F(1, 4), HAT_FOOT, 52)
    kit.note(t, F(1, 2), KICK, 54)

ALL = {"sax": sax, "vibes": vibes, "rhodes": rhodes, "celesta": celesta, "bass": bass, "kit": kit}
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
GAIN = {"sax": 6.0, "vibes": 0.0, "rhodes": 2.0, "celesta": 8.0, "bass": 4.0, "kit": 7.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"windows": 0.3, "tune": 0.6, "vibes": 0.65, "tune2": 0.65, "lights": 0.35}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.5, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: windows_still_lit
title: Windows Still Lit
description: >-
  Who else is up at two in the morning: a night-owl jazz waltz in E at 138
  for an alto sax and a vibraphone over brushes, upright bass and Rhodes,
  with the windows across the street lighting up one by one as celesta
  notes on a pentatonic grid, and a few going out at the end.
  Generated by dev/compose_windows_still_lit.py: edit that, not this file.
notes:
  - 'Form: windows 1-4, tune 5-20, vibes 21-28, tune2 29-36, lights 37-40; the whole file loops.'
  - 'Every melody is original; no flute, no string pads.'
seed: 2026120522
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: {{tonic: E, mode: major}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: sax, group: sax, program: alto_sax, volume: 104, pan: 70, expression: 108, {sfz("winds.tenor_sax")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 40, expression: 104, {glob("**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz")}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 96, pan: 54, expression: 100, {sfz("epiano.rhodes")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 96, pan: 24, expression: 100, {glob("**/Virtual-Playing-Orchestra3/Keys/celesta.sfz")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 62, expression: 110, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 96, pan: 64, expression: 100, {sfz("drums.muldjord")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("sax", 150, 0.2, 1.8, 6500, 0.25)}
{chain("vibes", 200, 0.24, 2.0, 9000, -0.35)}
{chain("rhodes", 80, 0.18, 1.6, 7000, 0.05)}
{chain("celesta", 400, 0.3, 2.4, 9000, -0.5)}
{chain("bass", 35, 0.06, 1.0, 3000, 0.05)}
{chain("kit", 30, 0.14, 1.3, 10000, 0.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: 0.0}}
          - {{type: peak, hz: 7500, q: 0.7, db: 4.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.0, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhodes, bass, kit]
    tune: [sax, vibes, celesta]
  sections:
    - {{id: night, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
