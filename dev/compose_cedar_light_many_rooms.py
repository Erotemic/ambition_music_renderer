"""Cedar Light: a procession of many rooms. Writes its MusicIR v3 score:

    python3 dev/compose_cedar_light_many_rooms.py scores/active/cedar_light_many_rooms.music.yaml

The first version (scores/archive/cedar_light_many_rooms_v1.music.yaml, a
General MIDI loop) was a long medley rehearsal of separate "rooms"; Jon gave
it 5.5. This one makes the title literal: the Cedar Light tune (shared with
cedar_light_guitar_study, from dev/cedar_light_tune.py) walks through the
rooms of a cedar lodge, and every room plays it its own way, in its own key
and at its own pace. At each door the tempo leans toward the next room and
the bass walks through the doorway.

4/4. 56 bars, about 112 s.
  porch      1-8    D, 116   the harmonica has the A part over a boom-chuck guitar
  kitchen    9-16   G, 132   the fiddle saws the A part, a barrelhouse piano, claps
  workshop  17-24   A, 126   the banjo picks the B part, woodblock hammering
  attic     25-32   E, 104   the glockenspiel and the harp, the fiddle's birds in the rafters
  parlour   33-40   F, 112   the parlour piano strides through the B part, a cello under it
  hall      41-56   D, 120   everyone: the A part, then the B part, then out to the porch again
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from cedar_light_tune import A_CHORDS, A_PART, B_CHORDS, B_PART
from score_record import write_score

BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120518)
E, S = F(1, 2), F(1, 4)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
SHARP = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
FLAT_KEYS = {"F", "Bb", "Eb"}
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


#: (room, first bar, end bar, key, semitones from D, tempo, part)
ROOMS = [("porch", 1, 9, "D", 0, 116, "A"), ("kitchen", 9, 17, "G", 5, 132, "A"),
         ("workshop", 17, 25, "A", -5, 126, "B"), ("attic", 25, 33, "E", 2, 104, "A"),
         ("parlour", 33, 41, "F", 3, 112, "B"), ("hall", 41, 57, "D", 0, 120, "AB")]
END_BAR = 57
ROOM = {n: r for r in ROOMS for n in range(r[1], r[2])}


def spell(pc: int, key: str) -> str:
    name = SHARP[pc % 12]
    if key in FLAT_KEYS and name in ("C#", "F#"):
        return {"C#": "Db", "F#": "Gb"}[name]
    if key not in FLAT_KEYS and name in ("Eb", "Ab", "Bb") and key in ("E", "A"):
        return {"Eb": "D#", "Ab": "G#", "Bb": "A#"}[name]
    return name


def move(chord: str, shift: int, key: str) -> str:
    minor = chord.endswith("m")
    root = chord[:-1] if minor else chord
    return spell(NOTE[root] + shift, key) + ("m" if minor else "")


PROG: list[str] = []
for name, a, b, key, shift, bpm, which in ROOMS:
    chords = {"A": A_CHORDS, "B": B_CHORDS, "AB": A_CHORDS + B_CHORDS}[which]
    PROG += [move(c, shift, key) for c in chords]
assert len(PROG) == END_BAR - 1


def chord_tones(chord: str) -> set[int]:
    minor = chord.endswith("m")
    root = NOTE[chord[:-1] if minor else chord]
    return {root, (root + (3 if minor else 4)) % 12, (root + 7) % 12}


def tones(chord: str, lo: int, hi: int) -> list[int]:
    pcs = chord_tones(chord)
    return [p for p in range(lo, hi + 1) if p % 12 in pcs]


def root_pc(chord: str) -> int:
    return NOTE[chord[:-1] if chord.endswith("m") else chord]


def root_in(chord: str, lo: str) -> int:
    base = midi(lo)
    return next(p for p in range(base, base + 12) if p % 12 == root_pc(chord))


def scale(key: str) -> set[int]:
    r = NOTE[key]
    return {(r + i) % 12 for i in (0, 2, 4, 5, 7, 9, 11)}


harmonica = Clip(0.004, 4, midi("C3"), midi("C#7"))
fiddle = Clip(0.003, 4, midi("G3"), midi("E7"))
banjo = Clip(0.002, 5, midi("D2"), midi("C5"))
glock = Clip(0.0, 3, midi("C5"), midi("C8"))
piano = Clip(0.004, 5, midi("A0"), midi("C8"))
guitar = Clip(0.004, 5, midi("D2"), midi("E4"))
bass = Clip(0.003, 4, midi("E1"), midi("G3"))
cello = Clip(0.004, 3, midi("C2"), midi("A4"))
harp = Clip(0.002, 4, midi("C2"), midi("C7"))
stomp = Clip(0.002, 4, HIT, HIT)
claps = Clip(0.004, 6, 60, 61)
wood = Clip(0.002, 5, 60, 62)
shaker = Clip(0.002, 6, 60, 61)

SUNG: dict[int, set[int]] = {}


def play(clip: Clip, a: int, bars, vel: int, shift: int, legato=F(9, 10), mark=True, only_long=False):
    for k, bar in enumerate(bars):
        for at, length, name in bar:
            if only_long and length < 1:
                continue
            key = midi(name) + shift
            clip.note(T(a + k) + at, F(length) * legato, key, vel + (8 if F(at) in (0, 2) else 0))
            if mark and length >= 1:
                SUNG.setdefault(a + k, set()).add(key)


def roll_lead(a: int, bars, chords, shift: int, vel: int):
    """The banjo's way with a tune: the melody note on the beat, its long notes rolled across the chord."""
    for k, bar in enumerate(bars):
        pcs = chord_tones(chords[k])
        for at, length, name in bar:
            key = midi(name) + shift
            SUNG.setdefault(a + k, set()).add(key) if length >= 1 else None
            if length >= 1:
                above = [p for p in range(key + 1, key + 10) if p % 12 in pcs and p <= midi("C5")][:2] or [key]
                pattern = [key] + above
                for i in range(int(length / E)):
                    banjo.note(T(a + k) + at + i * E, F(11, 20), pattern[i % len(pattern)], vel if i == 0 else vel - 18)
            else:
                banjo.note(T(a + k) + at, F(11, 20), key, vel)


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


# ---- The tunes, room by room -------------------------------------------------------------------------
for name, a, b, key, shift, bpm, which in ROOMS:
    if name == "porch":
        play(harmonica, a, A_PART, 92, shift + 12)
    elif name == "kitchen":
        play(fiddle, a, A_PART, 96, shift + 12)
    elif name == "workshop":
        roll_lead(a, B_PART, [move(c, shift, key) for c in B_CHORDS], shift, 96)
    elif name == "attic":
        play(glock, a, A_PART, 84, shift + 36)
    elif name == "parlour":
        play(piano, a, B_PART, 90, shift + 12)
    elif name == "hall":
        play(fiddle, a, A_PART, 98, 12)
        play(harmonica, a, A_PART, 84, 12, mark=False)
        play(fiddle, a + 8, B_PART, 100, 12)
        roll_lead(a + 8, B_PART, B_CHORDS, 0, 90)
        play(glock, a + 8, B_PART, 70, 24, mark=False, only_long=True)

# ---- The rooms' bands ------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord = T(n), PROG[n - 1]
    name, a, b, key, shift, bpm, which = ROOM[n]
    k = n - a
    low = root_in(chord, "D2")
    fifth = low + 7 if low + 7 <= midi("B2") else low - 5
    door = n == b - 1
    nxt_chord = PROG[n % (END_BAR - 1)]
    nxt_key = ROOM[n % (END_BAR - 1) + 1][3]
    # Bass: two-beat everywhere but the attic; through each door it walks two steps of the next key.
    bass_low = low - 12 if low - 12 >= midi("E1") else low
    if name == "attic":
        bass.note(t, F(1, 2), bass_low, 84)
        bass.note(t + 2, F(1, 2), fifth - 12 if fifth - 12 >= midi("E1") else fifth, 74)
    elif door:
        target = root_in(nxt_chord, "F1")
        steps = [p for p in range(target - 4, target) if p % 12 in scale(nxt_key)][-2:]
        bass.note(t, F(9, 10), bass_low, 96)
        for i, p in enumerate(steps):
            bass.note(t + 2 + i, F(9, 10), p, 88 + 4 * i)
    else:
        bass.note(t, F(9, 10), bass_low, 96)
        bass.note(t + 2, F(9, 10), fifth - 12 if fifth - 12 >= midi("E1") else fifth, 88)
    strum = clear(tones(chord, midi("D3"), midi("D4"))[:4], n) or tones(chord, midi("D3"), midi("D4"))[:2]
    if name in ("porch", "hall"):
        guitar.note(t, F(9, 10), low, 84)
        guitar.note(t + 1, F(2, 5), strum, 76)
        guitar.note(t + 2, F(9, 10), fifth, 80)
        guitar.note(t + 3, F(2, 5), strum, 74)
    if name == "workshop":
        for beat in (1, 3):
            guitar.note(t + beat, F(1, 4), strum, 78)
        for i in range(1, 8, 2):
            wood.note(t + i * E, F(1, 4), 60 + (i // 2) % 3, 84 if i in (3, 7) else 70)
    if name in ("kitchen", "hall"):
        oom = root_in(chord, "C2")
        pah = clear(tones(chord, midi("G3"), midi("G4"))[:3], n) or tones(chord, midi("G3"), midi("G4"))[:2]
        for beat in (0, 2):
            piano.note(t + beat, F(9, 10), [oom, oom + 12] if name == "kitchen" else oom + 12, 88 if name == "kitchen" else 70)
        for beat in (1, 3):
            piano.note(t + beat, F(2, 5), pah, 80 if name == "kitchen" else 66)
        for beat in (1, 3):
            claps.note(t + beat, F(1, 4), 60 + beat // 3, 90)
    if name == "parlour":  # stride: a low root and a tenth-ish chord, the right hand has the tune
        oom = root_in(chord, "C2")
        pah = clear(tones(chord, midi("E3"), midi("E4"))[:3], n) or tones(chord, midi("E3"), midi("E4"))[:2]
        piano.note(t, F(9, 10), [oom, oom + 12], 82)
        piano.note(t + 2, F(9, 10), oom + 7 if oom + 7 <= midi("B2") else oom - 5, 78)
        for beat in (1, 3):
            piano.note(t + beat, F(2, 5), pah, 72)
        third = clear([p for p in tones(chord, midi("C3"), midi("C4")) if p % 12 == (root_pc(chord) + (3 if chord.endswith("m") else 4)) % 12], n)
        if third:
            cello.note(t, F(39, 10), third[0], 76)
    if name == "attic":
        shape = clear(tones(chord, midi("D3"), midi("D5")), n) or tones(chord, midi("D3"), midi("D5"))
        line = (shape[:4] + shape[1:4][::-1] + shape[:1])[:8]
        for i in range(8):
            harp.note(t + i * E, min(F(1), BEATS - i * E), line[i % len(line)], 70 if i % 4 == 0 else 58)
            shaker.note(t + i * E, F(1, 4), 60 + i % 2, 60 if i % 2 else 50)
        # A bird in the rafters: a quick pair of high chord tones on an offbeat, now and then.
        if rng.random() < 0.75:
            beat = rng.choice([E, 1 + E, 2 + E, 3 + E])
            perch = tones(chord, midi("E6"), midi("E7"))
            hi = rng.choice(perch[1:])
            lo2 = max(p for p in perch if p < hi)
            fiddle.note(t + beat, F(1, 8), hi, 70)
            fiddle.note(t + beat + F(1, 8), F(1, 8), lo2, 64)
            fiddle.note(t + beat + S, F(1, 8), hi, 66)
    # Banjo rolls behind the hall's A part.
    if name == "hall" and k < 8:
        pool = clear(tones(chord, midi("G3"), midi("C5")), n) or tones(chord, midi("G3"), midi("C5"))
        roll = [pool[0], pool[len(pool) // 2], pool[-1]]
        for i, idx in enumerate((0, 1, 2, 0, 1, 2, 0, 2)):
            banjo.note(t + i * E, F(3, 4), roll[idx], 66 if i in (0, 3, 6) else 56)
    # The floor: a stomp on one and three, the shaker in the busy rooms.
    if name in ("porch", "kitchen", "workshop", "hall"):
        for beat in (0, 2):
            stomp.note(t + beat, F(1), HIT, 92 if beat == 0 else 80)
    if name in ("kitchen", "hall"):
        for i in range(8):
            shaker.note(t + i * E, F(1, 4), 60 + i % 2, 72 if i % 2 else 58)

ALL = {"harmonica": harmonica, "fiddle": fiddle, "banjo": banjo, "glock": glock, "piano": piano, "guitar": guitar,
       "bass": bass, "cello": cello, "harp": harp, "stomp": stomp, "claps": claps, "wood": wood, "shaker": shaker}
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
GAIN = {"harmonica": 10.0, "fiddle": 18.0, "banjo": 9.0, "glock": 10.0, "piano": 4.0, "guitar": 4.0, "bass": 4.0,
        "cello": 4.0, "harp": 11.0, "stomp": 0.0, "claps": 4.0, "wood": 8.0, "shaker": 8.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


tempo_events = []
for i, (name, a, b, key, shift, bpm, which) in enumerate(ROOMS):
    nxt_bpm = ROOMS[(i + 1) % len(ROOMS)][5]
    if nxt_bpm != bpm:  # the door: the last two beats lean into the next room's pace
        tempo_events.append(f"    - {{from: {{bar: {b - 1}, beat: 3}}, to: {{bar: {b}, beat: 1}}, bpm: [{bpm}, {nxt_bpm}], curve: linear}}")
tempo_events = [e for e in tempo_events if f"to: {{bar: {END_BAR}," not in e]
ENERGY = {"porch": 0.5, "kitchen": 0.8, "workshop": 0.7, "attic": 0.4, "parlour": 0.55, "hall": 0.85}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b, *_ in ROOMS)
total = sum((b - a) * BEATS * 60 / bpm for _, a, b, _, _, bpm, _ in ROOMS)

score = f"""schema: ambition.musicir.v3
id: cedar_light_many_rooms
title: Cedar Light - Procession of Many Rooms
description: >-
  The Cedar Light tune walks through the rooms of a cedar lodge and every
  room plays it its own way: a harmonica on the porch, a sawing fiddle and
  a barrelhouse piano in the kitchen, a picked banjo and woodblock hammering
  in the workshop, a glockenspiel, harp and fiddle birds in the attic, a
  striding parlour piano with a cello, and the whole band in the hall.
  Each room has its own key and pace. Generated by
  dev/compose_cedar_light_many_rooms.py: edit that, not this file.
notes:
  - 'Rooms: porch 1-8 (D), kitchen 9-16 (G), workshop 17-24 (A), attic 25-32 (E), parlour 33-40 (F), hall 41-56 (D); the whole file loops.'
  - 'The tune is shared with cedar_light_guitar_study (dev/cedar_light_tune.py); every melody is original.'
seed: 2026120518
timebase: {{ppq: 960}}
meter: 4/4
tempo:
  bpm: {ROOMS[0][5]}
  events:
{chr(10).join(tempo_events)}
    - {{from: {{bar: {END_BAR - 1}, beat: 3}}, to: {{bar: {END_BAR}, beat: 1}}, bpm: [120, 116], curve: linear}}
key: {{tonic: D, mode: major}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: harmonica, group: harmonica, program: 22, volume: 100, pan: 70, expression: 104, {vcsl("Aerophones/Free Aerophones/Harmonica-Hohner-Super64 - Accented")}}}
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 104, pan: 76, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 84, expression: 104, {sfz("folk.banjo")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 30, expression: 100, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 56, expression: 104, {sfz("freepats.salamander_grand")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 100, pan: 40, expression: 104, controls: {{100: 126, 107: 0}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 62, expression: 110, {sfz("bass.upright")}}}
  - {{name: cello, group: cello, program: cello, volume: 100, pan: 48, expression: 104, {sfz("strings.celli")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 36, expression: 104, {sfz("folk.harp")}}}
  - {{name: stomp, group: stomp, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 70, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claps")}}}
  - {{name: wood, group: wood, is_drum: true, volume: 100, pan: 52, expression: 104, {vcsl("Idiophones/Struck Idiophones/Woodblock")}}}
  - {{name: shaker, group: shaker, is_drum: true, volume: 96, pan: 72, expression: 100, {vcsl("Idiophones/Struck Idiophones/Shaker, Small")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("harmonica", 200, 0.16, 1.4, 5000, 0.2)}
{chain("fiddle", 200, 0.2, 1.6, 6000, 0.3)}
{chain("banjo", 150, 0.14, 1.3, 9000, 0.4)}
{chain("glock", 600, 0.26, 2.0, 6500, -0.4)}
{chain("piano", 60, 0.18, 1.6, 9000, 0.05)}
{chain("guitar", 90, 0.14, 1.3, 8000, -0.35)}
{chain("bass", 35, 0.06, 1.0, 3000)}
{chain("cello", 60, 0.22, 1.8, 4000, -0.2)}
{chain("harp", 120, 0.24, 2.0, 9000, -0.3)}
{chain("stomp", 25, 0.16, 1.4, 2500)}
{chain("claps", 300, 0.18, 1.3, 10000, 0.2)}
{chain("wood", 300, 0.16, 1.2, 6000, -0.1)}
{chain("shaker", 400, 0.12, 1.0, 11000, 0.25)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: -2.0}}
          - {{type: peak, hz: 8000, q: 0.7, db: -3.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.8, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, bass, piano, cello, harp, stomp, claps, wood, shaker]
    tune: [harmonica, fiddle, banjo, glock]
  sections:
    - {{id: lodge, form: [{", ".join(r[0] for r in ROOMS)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {total:.0f} s")
