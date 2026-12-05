"""Silverleaf Reverie: the Elves faction, dancing. Writes its MusicIR v3 score:

    python3 dev/compose_elves_faction_silverleaf_reverie.py scores/active/elves_faction_silverleaf_reverie.music.yaml

The first version (scores/archive/elves_faction_silverleaf_reverie_v1.music.yaml,
a General MIDI loop) was a gentle 6/8 processional led by a flute; Jon gave
it 4.0: "Has the flute I don't really like, and overall boring." The elves
here are old, proud and quick on their feet: a modal folk dance in D
Mixolydian (the flat seventh, C, is their silver), 6/8 at a dotted quarter
of 120. A solo violin has the hook over a harp ostinato, an acoustic guitar
strums on the big beats, an upright bass, a frame drum and a tambourine
keep the dance; at court the harmony broadens and a women's choir sings a
long tune with a cello under it; then the dance again with a glockenspiel on
the violin's line. No flute.

6/8, quarter = 180 (a dotted quarter of 120). D Mixolydian. 52 bars, about 52 s.
  intro    1-4    the harp alone, the frame drum joining
  dance    5-20   the violin's hook, twice, over the band
  court   21-32   the choir's long tune, the cello under it
  dance2  33-48   the hook with the glockenspiel, the harp in sixteenths
  outro   49-52   the harp and the drum, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 180  # quarter notes; a 6/8 bar is three of them
BEATS = 3
OUT = Path(sys.argv[1])
rng = random.Random(2026120514)
E = F(1, 2)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
BOOM = 60
FRAME, FRAME_RIM = 60, 63
TAMB = (60, 61, 62)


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


FORM = [("intro", 1, 5), ("dance", 5, 21), ("court", 21, 33), ("dance2", 33, 49), ("outro", 49, 53)]
END_BAR = 53
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
DANCE = ["D", "C", "G", "D", "Bm", "C", "G", "A"]
COURT = ["G", "A", "Bm", "Bm", "G", "A", "D", "D", "C", "G", "Em", "A"]
HARMONY = {"intro": ["D", "C", "D", "C"], "dance": DANCE * 2, "court": COURT, "dance2": DANCE * 2,
           "outro": ["D", "C", "G", "A"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"D": ("D", "F#", "A"), "C": ("C", "E", "G"), "G": ("G", "B", "D"), "Bm": ("B", "D", "F#"),
         "A": ("A", "C#", "E"), "Em": ("E", "G", "B")}

#: The hook (eight bars) on the violin. (beat, beats, note); an eighth is half a beat.
HOOK = [
    [(0, E, "A4"), (E, E, "D5"), (1, E, "E5"), (F(3, 2), F(3, 2), "F#5")],
    [(0, E, "G5"), (E, E, "E5"), (1, E, "C5"), (F(3, 2), 1, "E5"), (F(5, 2), E, "G5")],
    [(0, 1, "D5"), (1, E, "B4"), (F(3, 2), E, "D5"), (2, E, "G5"), (F(5, 2), E, "B5")],
    [(0, F(3, 2), "A5"), (F(3, 2), E, "F#5"), (2, E, "E5"), (F(5, 2), E, "D5")],
    [(0, E, "F#5"), (E, E, "D5"), (1, E, "B4"), (F(3, 2), 1, "D5"), (F(5, 2), E, "F#5")],
    [(0, 1, "E5"), (1, E, "G5"), (F(3, 2), 1, "C6"), (F(5, 2), E, "G5")],
    [(0, E, "B5"), (E, E, "A5"), (1, E, "G5"), (F(3, 2), E, "D5"), (2, E, "B4"), (F(5, 2), E, "G4")],
    [(0, 1, "C#5"), (1, E, "E5"), (F(3, 2), F(3, 2), "A5")],
]
#: The court's long tune for the women's choir (twelve bars).
COURT_TUNE = [
    [(0, 3, "B4")], [(0, F(3, 2), "C#5"), (F(3, 2), F(3, 2), "E5")], [(0, 3, "D5")],
    [(0, F(3, 2), "F#5"), (F(3, 2), F(3, 2), "D5")], [(0, 3, "G5")], [(0, F(3, 2), "E5"), (F(3, 2), F(3, 2), "C#5")],
    [(0, 3, "D5")], [(0, 3, "A4")], [(0, F(3, 2), "G4"), (F(3, 2), F(3, 2), "C5")],
    [(0, F(3, 2), "B4"), (F(3, 2), F(3, 2), "D5")], [(0, 3, "E5")], [(0, 3, "C#5")],
]

violin = Clip(0.003, 3, midi("G3"), midi("E7"))
glock = Clip(0.0, 3, midi("C5"), midi("C8"))
choir = Clip(0.004, 3, midi("A3"), midi("A5"))
cello = Clip(0.004, 3, midi("C2"), midi("A4"))
harp = Clip(0.002, 4, midi("C2"), midi("C7"))
guitar = Clip(0.004, 4, midi("E2"), midi("E5"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
drum = Clip(0.002, 4, 60, 60)
frame = Clip(0.002, 5, 60, 65)
tamb = Clip(0.002, 6, 60, 62)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


SUNG: dict[int, set[int]] = {}


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10), mark: bool = True):
    for beat, length, name in notes:
        accent = 8 if F(beat) in (0, F(3, 2)) else 0
        clip.note(T(n) + beat, F(length) * legato, midi(name) + shift, vel + accent)
        if mark and length >= 1:
            SUNG.setdefault(n, set()).add(midi(name) + shift)


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    for k in range(b - a):
        n = a + k
        if name in ("dance", "dance2"):
            tune(violin, n, HOOK[k % 8], 94 if name == "dance" else 100)
            if name == "dance2":
                tune(glock, n, HOOK[k % 8], 72, 12, mark=False)
        if name == "court":
            tune(choir, n, COURT_TUNE[k], 88, legato=F(19, 20))
            chord = PROG[n - 1]
            low = tones(chord, midi("D3"), midi("D4"))
            cello.note(T(n), F(29, 10), low[1] if len(low) > 1 else low[0], 80)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    # The harp: a rising-and-falling arpeggio, eighths, sixteenths in the second dance.
    shape = []
    for p in tones(chord, midi("D3"), midi("D5")):
        if p % 12 not in {q % 12 for q in shape[-2:]}:
            shape.append(p)
    shape = clear(shape, n) or shape
    line = shape[:4] + shape[4:6][::-1] if len(shape) >= 6 else (shape + shape[::-1])[:6]
    step = F(1, 4) if section == "dance2" else E
    count = int(BEATS / step)
    pattern = (shape[:6] + shape[1:5][::-1])[:count] if section == "dance2" else line[:6]
    while len(pattern) < count:
        pattern += pattern
    for i in range(count):
        harp.note(t + i * step, min(step * 2, BEATS - i * step), pattern[i % len(pattern)], 74 if i % 3 == 0 else 62)
    if section in ("intro", "outro"):
        if k >= 2 or section == "outro":
            for beat in (0, F(3, 2)):
                frame.note(t + beat, F(1, 2), FRAME, 92)
            frame.note(t + F(5, 2), F(1, 4), FRAME_RIM, 64)
        continue
    # The guitar: the big strum on one and four, a light chop on three and six.
    v = clear(tones(chord, midi("E3"), midi("E4"))[:4], n)
    for beat, length, vel in ((0, F(1), 86), (1, F(1, 4), 66), (F(3, 2), F(1), 80), (F(5, 2), F(1, 4), 64)):
        guitar.note(t + beat, length, v, vel)
    # The bass: the root and the fifth on the dotted beats.
    r = root_at(chord, "E1") + (12 if root_at(chord, "E1") < midi("G1") else 0)
    fifth = next(iter(tones(chord, r + 6, r + 8)), r + 7)
    bass.note(t, F(13, 10), r, 96)
    bass.note(t + F(3, 2), F(13, 10), fifth, 86)
    # The drums: frame drum on the dotted beats, a soft bass drum on one, tambourine eighths in the dances.
    drum.note(t, F(1), BOOM, 86 if section != "court" else 74)
    for beat in (0, F(3, 2)):
        frame.note(t + beat, F(1, 2), FRAME, 96)
    for beat in (E, 1, 2, F(5, 2)):
        frame.note(t + beat, F(1, 4), FRAME_RIM, 60)
    if section in ("dance", "dance2"):
        for i in range(6):
            tamb.note(t + i * E, F(1, 4), TAMB[i % 3], 78 if i in (0, 3) else 60)

ALL = {"violin": violin, "glock": glock, "choir": choir, "cello": cello, "harp": harp, "guitar": guitar, "bass": bass,
       "drum": drum, "frame": frame, "tamb": tamb}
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
GAIN = {"violin": 21.0, "glock": 0.0, "choir": 3.0, "cello": 5.0, "harp": 9.0, "guitar": 1.0, "bass": 2.0,
        "drum": 0.0, "frame": 20.0, "tamb": 4.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"intro": 0.4, "dance": 0.75, "court": 0.6, "dance2": 0.9, "outro": 0.45}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.65, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: elves_faction_silverleaf_reverie
title: Silverleaf Reverie
description: >-
  The Elves faction, dancing: a modal folk dance in D Mixolydian, 6/8 at a
  dotted quarter of 120. A solo violin has the hook over a harp ostinato,
  an acoustic guitar strums the big beats, an upright bass, a frame drum and
  a tambourine keep the dance; at court a women's choir sings a long tune
  over a cello, then the dance returns with a glockenspiel on the violin's
  line. Generated by dev/compose_elves_faction_silverleaf_reverie.py: edit
  that, not this file.
notes:
  - 'Form: intro 1-4, dance 5-20, court 21-32, dance2 33-48, outro 49-52; the whole file loops.'
  - 'Every melody is original; no flute.'
seed: 2026120514
timebase: {{ppq: 960}}
meter: 6/8
tempo: {BPM}
key: {{tonic: D, mode: mixolydian}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: violin, group: violin, program: violin, volume: 104, pan: 72, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 84, expression: 100, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 100, pan: 60, expression: 104, {sfz("vpo.choir")}}}
  - {{name: cello, group: cello, program: cello, volume: 100, pan: 44, expression: 104, {sfz("strings.celli")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 36, expression: 104, {sfz("folk.harp")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 100, pan: 52, expression: 104, controls: {{100: 126, 107: 0}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.upright")}}}
  - {{name: drum, group: drum, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("orchestra.bass_drum")}}}
  - {{name: frame, group: frame, is_drum: true, volume: 100, pan: 58, expression: 104, {vcsl("Membranophones/Struck Membranophones/Frame Drum")}}}
  - {{name: tamb, group: tamb, is_drum: true, volume: 96, pan: 78, expression: 100, {vcsl("Idiophones/Struck Idiophones/Tambourine 1")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("violin", 200, 0.22, 1.8, 5000, 0.3)}
{chain("glock", 600, 0.26, 2.0, 10000, 0.5)}
{chain("choir", 150, 0.32, 2.6, 7000, 0.0)}
{chain("cello", 60, 0.24, 2.0, 4000, -0.3)}
{chain("harp", 120, 0.24, 2.0, 9000, -0.4)}
{chain("guitar", 90, 0.16, 1.4, 7000, 0.1)}
{chain("bass", 35, 0.06, 1.0, 3000)}
{chain("drum", 25, 0.16, 1.4, 2500)}
{chain("frame", 60, 0.16, 1.2, 6000, -0.15)}
{chain("tamb", 400, 0.16, 1.2, 10000, 0.5)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: -5.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.0, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [harp, guitar, bass, drum, frame, tamb]
    tune: [violin, glock, choir, cello]
  sections:
    - {{id: grove, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
