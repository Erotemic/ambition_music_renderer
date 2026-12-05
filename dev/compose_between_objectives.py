"""Between Objectives: the time between quests, as a bossa nova. Writes its MusicIR v3 score:

    python3 dev/compose_between_objectives.py scores/active/between_objectives.music.yaml

The first version (scores/archive/between_objectives_v1.music.yaml, a General
MIDI score) was a dreamy 84 BPM suspension of maj7 and sus chords under a
kalimba ostinato and a patient flute; Jon gave it 4.9: "I forgot about this
one, it probably could be better with work." Nothing is wrong between
objectives; you are only waiting for the next one, so this is the best
waiting-room music you ever heard: a bossa nova in D. A flute has a tune
that never quite comes home (the last bar of every chorus is A7sus4, the
first version's way of not cadencing); an archtop guitar comps, an upright
plays root and fifth, a cross-stick and a shaker keep the bossa, and the
first version's kalimba ostinato opens and closes the loop. In the middle
the harmony blooms to B-flat and C (the first version's borrowed chords) and
the vibraphone takes the tune.

132 BPM, 4/4. D major. 48 bars, 1:27; the whole file loops.
  intro    1-4    the kalimba and the guitar
  tune     5-20   the flute
  bloom   21-28   B-flat and C: the vibraphone sings
  tune2   29-44   the flute, the vibraphone under its long notes, the Rhodes
  outro   45-48   the kalimba again, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 132
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120503)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, STICK, RIDE, PEDAL_HAT = 36, 37, 51, 44
SHAKE, SHAKE_2 = 60, 61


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


FORM = [("intro", 1, 5), ("tune", 5, 21), ("bloom", 21, 29), ("tune2", 29, 45), ("outro", 45, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
TUNE_CH = ["Dmaj7", "Dmaj7", "Gmaj7", "Gm6", "F#m7", "B7", "Em7", "A7",
           "Dmaj7", "Bm7", "Em7", "A7", "F#m7", "B7", "Em7", "A7sus4"]
BLOOM_CH = ["Bbmaj7", "Bbmaj7", "Cmaj7", "Cmaj7", "Bm7", "E7", "Em7", "A7sus4"]
EDGE = ["Dmaj7", "Gm6", "Dmaj7", "A7sus4"]
HARMONY = {"intro": EDGE, "tune": TUNE_CH, "bloom": BLOOM_CH, "tune2": TUNE_CH, "outro": EDGE}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Dmaj7": ("D", "F#", "A", "C#"), "Gmaj7": ("G", "B", "D", "F#"), "Gm6": ("G", "Bb", "D", "E"),
         "F#m7": ("F#", "A", "C#", "E"), "B7": ("B", "D#", "F#", "A"), "Em7": ("E", "G", "B", "D"),
         "A7": ("A", "C#", "E", "G"), "Bm7": ("B", "D", "F#", "A"), "A7sus4": ("A", "D", "E", "G"),
         "Bbmaj7": ("Bb", "D", "F", "A"), "Cmaj7": ("C", "E", "G", "B"), "E7": ("E", "G#", "B", "D")}

#: The flute's tune (sixteen bars). (bar, beat, beats, note)
TUNE = [
    (0, 0, F(3, 2), "A5"), (0, F(3, 2), F(1, 2), "F#5"), (0, 2, 1, "E5"), (0, 3, 1, "F#5"),
    (1, 0, F(5, 2), "C#5"), (1, F(7, 2), F(3, 2), "D5"),
    (2, 1, F(1, 2), "E5"), (2, F(3, 2), F(1, 2), "F#5"), (2, 2, 2, "B5"),
    (3, 0, F(3, 2), "Bb5"), (3, F(3, 2), F(1, 2), "G5"), (3, 2, 1, "E5"), (3, 3, 1, "D5"),
    (4, 0, F(3, 2), "C#5"), (4, F(3, 2), F(1, 2), "E5"), (4, 2, 2, "A5"),
    (5, 0, F(5, 2), "A5"), (5, 3, 1, "F#5"),
    (6, 0, F(3, 2), "G5"), (6, F(3, 2), F(1, 2), "F#5"), (6, 2, 1, "E5"), (6, 3, 1, "D5"),
    (7, 0, 2, "C#5"), (7, 2, 1, "E5"), (7, 3, 1, "G5"),
    (8, 0, F(3, 2), "F#5"), (8, F(3, 2), F(1, 2), "A5"), (8, 2, 2, "C#6"),
    (9, 0, F(3, 2), "B5"), (9, F(3, 2), F(1, 2), "A5"), (9, 2, 1, "F#5"), (9, 3, 1, "D5"),
    (10, 0, F(3, 2), "G5"), (10, F(3, 2), F(1, 2), "B5"), (10, 2, 2, "E5"),
    (11, 0, 1, "E5"), (11, 1, 1, "G5"), (11, 2, F(3, 2), "C#6"), (11, F(7, 2), F(1, 2), "A5"),
    (12, 0, F(3, 2), "A5"), (12, F(3, 2), F(1, 2), "C#6"), (12, 2, 2, "E5"),
    (13, 0, F(3, 2), "D#5"), (13, F(3, 2), F(1, 2), "F#5"), (13, 2, 2, "A5"),
    (14, 0, F(3, 2), "G5"), (14, F(3, 2), F(1, 2), "F#5"), (14, 2, 1, "E5"), (14, 3, 1, "B4"),
    (15, 0, 4, "D5"),
]
#: The bloom's tune on the vibraphone (eight bars).
BLOOM = [
    (0, 0, 2, "D5"), (0, 2, 1, "F5"), (0, 3, 1, "A5"),
    (1, 0, F(5, 2), "A5"), (1, F(5, 2), F(1, 2), "G5"), (1, 3, 1, "F5"),
    (2, 0, 2, "E5"), (2, 2, 1, "G5"), (2, 3, 1, "B5"),
    (3, 0, F(5, 2), "B5"), (3, F(5, 2), F(1, 2), "A5"), (3, 3, 1, "G5"),
    (4, 0, F(3, 2), "F#5"), (4, F(3, 2), F(1, 2), "D5"), (4, 2, 2, "B4"),
    (5, 0, F(3, 2), "G#5"), (5, F(3, 2), F(1, 2), "B5"), (5, 2, 2, "D6"),
    (6, 0, F(3, 2), "B5"), (6, F(3, 2), F(1, 2), "G5"), (6, 2, 1, "E5"), (6, 3, 1, "D5"),
    (7, 0, 2, "E5"), (7, 2, 2, "G5"),
]

flute = Clip(0.003, 3, midi("C4"), midi("D7"))
vibes = Clip(0.0, 3, midi("F3"), midi("F6"))
guitar = Clip(0.004, 3, midi("E2"), midi("E5"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
rhodes = Clip(0.004, 3, midi("C3"), midi("C6"))
kalimba = Clip(0.002, 4, midi("B3"), midi("C6"))
kit = Clip(0.003, 4, 35, 59)
shaker = Clip(0.002, 6, 60, 61)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


SUNG: dict[int, set[int]] = {}


def melody(clip: Clip, a: int, notes, vel: int, legato=F(9, 10)):
    for bar, beat, length, name in notes:
        at = T(a + bar) + beat
        clip.note(at, F(length) * legato, midi(name), vel + (6 if F(beat) % 1 == 0 else 0))
        for m in range(a + bar, a + bar + 1 + int((F(beat) + length - F(1, 100)) // BEATS)):
            SUNG.setdefault(m, set()).add(midi(name))


def under(key: int, chord: str) -> int:
    """A chord tone a third to a fifth under a tune note."""
    pcs = {NOTE[x] for x in CHORD[chord]}
    for gap in (3, 4, 5, 7):
        if (key - gap) % 12 in pcs:
            return key - gap
    return key - 5


def chord_at(at: F) -> str:
    return PROG[min(int(at // BEATS), END_BAR - 2)]


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("tune", "tune2"):
        melody(flute, a, TUNE, 90 if name == "tune" else 94)
        if name == "tune2":  # the vibraphone under the flute's long notes
            for bar, beat, length, nm in TUNE:
                if length >= 2:
                    at = T(a + bar) + beat
                    vibes.note(at, F(length) * F(9, 10), under(midi(nm), chord_at(at)), 74)
    if name == "bloom":
        melody(vibes, a, BLOOM, 88)
        for bar, beat, length, nm in BLOOM:  # the flute an octave up only on the long notes, soft
            if length >= F(5, 2):
                flute.note(T(a + bar) + beat, F(length) * F(9, 10), midi(nm) + 12, 66)

# ---- The band --------------------------------------------------------------------------------------
#: The kalimba's ostinato: chord tones in eighths grouped 3+3+2, the first version's restless identity.
KAL_STEPS = [0, 1, 2, 0, 1, 2, 3, 1]


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E1")
    if r < midi("A1"):
        r += 12
    fifth = next(iter(tones(chord, r + 6, r + 8)), r + 7)
    # The bass: root, then the fifth, the root again anticipating the next bar.
    if section != "intro" or k >= 2:
        for beat, length, key, vel in ((0, F(7, 5), r, 92), (F(3, 2), F(2, 5), fifth, 74),
                                       (2, F(7, 5), fifth, 84), (F(7, 2), F(2, 5), r, 70)):
            bass.note(t + beat, length, key, vel)
    # The guitar: the bossa comping, rootless shells, a two-bar pattern.
    shell = []
    for p in tones(chord, midi("G3"), midi("D5")):
        if p % 12 != NOTE[CHORD[chord][0]] and p % 12 not in {q % 12 for q in shell}:
            shell.append(p)
    shell = clear(shell[:3], n)
    hits = (0, F(3, 2), F(5, 2)) if n % 2 == 1 else (F(1, 2), 2, 3)
    for beat in hits:
        guitar.note(t + beat, F(2, 5), shell, 78 if beat in (0, 2) else 70)
    guitar.note(t, F(9, 10), r if r >= midi("E2") else r + 12, 66)  # the thumb
    guitar.note(t + 2, F(9, 10), fifth if fifth >= midi("E2") else fifth + 12, 60)
    # The kalimba: the ostinato in the intro, the bloom and the outro.
    if section in ("intro", "bloom", "outro"):
        ladder = []
        for p in tones(chord, midi("B3"), midi("C6")):
            if p >= midi("D4") and p % 12 not in {q % 12 for q in ladder[-3:]}:
                ladder.append(p)
        ladder = clear(ladder, n) if section == "bloom" else ladder
        ladder = [p for p in ladder if all(abs(p - q) != 1 for q in shell)]
        for i, step in enumerate(KAL_STEPS):
            if step < len(ladder):
                kalimba.note(t + F(i, 2), F(2, 5), ladder[step], 76 if i in (0, 3, 6) else 62)
    # The Rhodes: soft pads in the second chorus.
    if section in ("tune2", "bloom"):
        rhodes.note(t, F(39, 10), [p + 12 for p in shell if p + 12 <= midi("A4")] or shell, 54)  # the guitar's shell, held

    # ---- The kit and the shaker: a cross-stick bossa, the kick on one and three with its pickups ----
    if section == "intro" and k < 2:
        for e in range(8):
            shaker.note(t + F(e, 2), F(1, 4), SHAKE if e % 2 == 0 else SHAKE_2, 62 if e % 2 == 0 else 48)
        continue
    sticks = (0, F(3, 2), 3) if n % 2 == 1 else (1, F(5, 2))
    for beat in sticks:
        kit.note(t + beat, F(1, 4), STICK, 78)
    for beat, vel in ((0, 80), (F(3, 2), 60), (2, 74), (F(7, 2), 58)):
        kit.note(t + beat, F(1, 2), KICK, vel)
    for e in range(16):
        accent = 70 if e % 4 == 2 else (56 if e % 2 == 0 else 42)
        shaker.note(t + F(e, 4), F(1, 6), SHAKE if e % 2 == 0 else SHAKE_2, accent)
    if section == "bloom":
        for q in range(4):
            kit.note(t + q, F(1, 2), RIDE, 58)
    kit.note(t + 1, F(1, 4), PEDAL_HAT, 48)
    kit.note(t + 3, F(1, 4), PEDAL_HAT, 48)

ALL = {"flute": flute, "vibes": vibes, "guitar": guitar, "bass": bass, "rhodes": rhodes, "kalimba": kalimba,
       "kit": kit, "shaker": shaker}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


VIBES = glob("**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz")
KALIMBA = glob("**/VCSL-1.2.2-RC/Idiophones/Plucked Idiophones/Kalimba, Kenya.sfz")
SHAKER = glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Shaker, Small.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"flute": 17.0, "vibes": 1.0, "guitar": 4.0, "bass": 3.0, "rhodes": -2.0, "kalimba": 10.0, "kit": 2.0,
        "shaker": 16.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"intro": 0.35, "tune": 0.55, "bloom": 0.6, "tune2": 0.65, "outro": 0.4}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.55, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: between_objectives
title: Between Objectives
description: >-
  The time between quests: a bossa nova in D at 132 BPM. A flute tune that
  never quite comes home (every chorus ends on A7sus4), an archtop guitar
  comping rootless shells, an upright on root and fifth, a cross-stick, a
  shaker; a kalimba ostinato opens and closes the loop, and a bloom to
  B-flat and C gives the tune to the vibraphone. Generated by
  dev/compose_between_objectives.py: edit that, not this file.
notes:
  - 'Form: intro 1-4, tune 5-20, bloom 21-28, tune2 29-44, outro 45-48; the whole file loops.'
  - 'The kalimba ostinato, the A7sus4 that stands in for a cadence, and the B-flat/C bloom come from the first version; every melody is original.'
seed: 2026120503
timebase: {{ppq: 960}}
meter: 4/4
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
  - {{name: flute, group: flute, program: flute, volume: 100, pan: 70, expression: 106, {sfz("vpo.flute_solo_perf")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 84, expression: 104, {VIBES}}}
  - {{name: guitar, group: guitar, program: nylon_guitar, volume: 100, pan: 44, expression: 104, controls: {{100: 126, 107: 0}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 60, expression: 110, {sfz("bass.upright")}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 96, pan: 40, expression: 100, {sfz("epiano.rhodes")}}}
  - {{name: kalimba, group: kalimba, program: kalimba, volume: 100, pan: 76, expression: 104, {KALIMBA}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 104, {sfz("drums.muldjord")}}}
  - {{name: shaker, group: shaker, is_drum: true, volume: 100, pan: 80, expression: 100, {SHAKER}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("flute", 250, 0.24, 1.8, 9000, 0.1)}
{chain("vibes", 200, 0.26, 2.0, 8000, 0.4)}
{chain("guitar", 90, 0.16, 1.4, 7000, -0.35)}
{chain("bass", 35, 0.06, 1.0, 3000)}
{chain("rhodes", 120, 0.2, 1.8, 5500, -0.25)}
{chain("kalimba", 200, 0.22, 1.6, 8000, 0.3)}
{chain("kit", 30, 0.12, 1.2, 9000)}
{chain("shaker", 300, 0.1, 1.0, 9000, 0.35)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, bass, rhodes, kalimba, kit, shaker]
    tune: [flute, vibes]
  sections:
    - {{id: between, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
