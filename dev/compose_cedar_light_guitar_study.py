"""Cedar Light: a flatpicking guitar study. Writes its MusicIR v3 score:

    python3 dev/compose_cedar_light_guitar_study.py scores/active/cedar_light_guitar_study.music.yaml

The first version (scores/archive/cedar_light_guitar_study_v1.music.yaml, a
General MIDI loop) had grown from a guitar study into "Angelic Full
Ensemble", nearly four minutes of choir, brass and timpani over a strummed
guitar; Jon gave it 5.0. Its spin-off, Birds in the Rafters, kept the
acoustic folk band and scored 8.5. This one goes back to the name: a
guitar study, an original fiddle tune in D for a flatpicked acoustic guitar,
in the old AABB form, with the band taking breaks.

Cut time, quarter = 120. D major. 58 bars, about 116 s.
  kickoff   1-2    the rhythm guitar's boom-chuck, the lead's pickup
  A        3-18    the guitar plays the A part twice, the second time crosspicked
  B       19-34    the B part twice, up the neck, the fiddle joining underneath
  banjo   35-42    the banjo rolls the A part
  fiddle  43-50    the fiddle takes the B part with double stops
  last    51-58    the guitar plays the A part once more and a run back to the top
The banjo (the SFZ Instruments Ganjo) is measured about 40 cents sharp; its
tuning_correction pulls each sampled note back (see BANJO_CENTS).
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 120
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120517)
E = F(1, 2)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
STOMP = 60
SHAKE = (60, 61)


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


FORM = [("kickoff", 1, 3), ("A", 3, 19), ("B", 19, 35), ("banjo", 35, 43), ("fiddle", 43, 51), ("last", 51, 59)]
END_BAR = 59
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
A_CHORDS = ["D", "G", "D", "A", "D", "G", "A", "D"]
B_CHORDS = ["G", "D", "Bm", "A", "G", "D", "A", "D"]
HARMONY = {"kickoff": ["D", "D"], "A": A_CHORDS * 2, "B": B_CHORDS * 2, "banjo": A_CHORDS, "fiddle": B_CHORDS,
           "last": A_CHORDS}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"D": ("D", "F#", "A"), "G": ("G", "B", "D"), "A": ("A", "C#", "E"), "Bm": ("B", "D", "F#")}
D_MAJOR = {NOTE[x] for x in ("D", "E", "F#", "G", "A", "B", "C#")}


def eighths(names: str):
    """Eight eighth notes from a space-separated string; '-' ties the previous note over."""
    out = []
    for i, tok in enumerate(names.split()):
        if tok == "-":
            at, length, name = out[-1]
            out[-1] = (at, length + E, name)
        else:
            out.append((i * E, E, tok))
    return out


#: The A part (sounding pitch; a flatpicked guitar sits an octave under the written tune).
A_PART = [
    eighths("D3 E3 F#3 A3 B3 A3 F#3 E3"),
    eighths("D3 B2 G2 B2 D3 G3 B3 G3"),
    eighths("A3 - F#3 A3 D4 - A3 F#3"),
    eighths("E3 F#3 E3 C#3 A2 - E3 -"),
    eighths("D3 E3 F#3 A3 B3 D4 B3 A3"),
    eighths("G3 F#3 E3 D3 B2 D3 G3 B3"),
    eighths("A3 G3 F#3 E3 C#3 E3 A2 C#3"),
    eighths("D3 - F#3 A3 D3 - - -"),
]
B_PART = [
    eighths("B3 - D4 B3 G3 A3 B3 D4"),
    eighths("F#4 - E4 D4 A3 B3 A3 F#3"),
    eighths("B3 C#4 D4 F#4 B4 - F#4 D4"),
    eighths("E4 F#4 E4 C#4 A3 - C#4 -"),
    eighths("B3 D4 G4 D4 B3 G3 A3 B3"),
    eighths("A3 F#3 D3 F#3 A3 D4 F#4 D4"),
    eighths("E4 D4 C#4 B3 A3 C#4 E4 C#4"),
    eighths("D4 - A3 F#3 D3 - - -"),
]


def crosspick(bar, chord: str):
    """The A part's second time: every long note becomes a three-string crosspicking roll around it."""
    out = []
    for at, length, name in bar:
        if length >= 1:
            key = midi(name)
            above = [p for p in range(key + 1, key + 10) if p % 12 in {NOTE[x] for x in CHORD[chord]}][:2]
            pattern = [key] + above
            for i in range(int(length / E)):
                out.append((at + i * E, E, pattern[i % 3]))
        else:
            out.append((at, length, midi(name)))
    return out


lead = Clip(0.003, 5, midi("E2"), midi("E5"))
rhythm = Clip(0.004, 5, midi("D2"), midi("E4"))
banjo = Clip(0.002, 5, midi("D2"), midi("C5"))
fiddle = Clip(0.003, 4, midi("G3"), midi("E6"))
bass = Clip(0.003, 4, midi("E1"), midi("G3"))
stomp = Clip(0.002, 4, 60, 60)
shaker = Clip(0.002, 6, 60, 61)

SUNG: dict[int, set[int]] = {}


def play(clip: Clip, a: int, bars, vel: int, shift: int = 0, legato=F(9, 10), mark=True):
    for k, bar in enumerate(bars):
        for at, length, name in bar:
            key = (name if isinstance(name, int) else midi(name)) + shift
            clip.note(T(a + k) + at, F(length) * legato, key, vel + (8 if F(at) in (0, 2) else 0))
            if mark and length >= 1:
                SUNG.setdefault(a + k, set()).add(key)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


# ---- The tunes -------------------------------------------------------------------------------------
lead.note(T(2) + 2, E * F(9, 10), midi("A2"), 84)
lead.note(T(2) + F(5, 2), E * F(9, 10), midi("B2"), 88)
lead.note(T(2) + 3, F(9, 10), midi("C#3"), 92)
a = START["A"]
play(lead, a, A_PART, 94)
play(lead, a + 8, [crosspick(bar, A_CHORDS[k]) for k, bar in enumerate(A_PART)], 92)
a = START["B"]
play(lead, a, B_PART, 96)
play(lead, a + 8, B_PART, 98)
play(lead, START["last"], A_PART, 98)

# The banjo's break: forward rolls (3+3+2) with the A part's melody note on each accent.
for k, bar in enumerate(A_PART):
    n = START["banjo"] + k
    chord = A_CHORDS[k]

    def sounding(at):
        return next(midi(name) for b, length, name in reversed(bar) if b <= at)

    for i in range(8):
        at = i * E
        if i in (0, 3, 6):
            key = sounding(at) + 12
            while key > midi("C5"):
                key -= 12
            vel = 96
        else:
            pool = [p for p in tones(chord, midi("G3"), midi("C5")) if p != sounding(at) + 12]
            key = pool[-1] if i in (2, 5, 7) else pool[len(pool) // 2]
            vel = 74
        banjo.note(T(n) + at, F(3, 4), key, vel)

# The fiddle's break: the B part an octave up, double stops a sixth below on the long notes.
a = START["fiddle"]
for k, bar in enumerate(B_PART):
    for at, length, name in bar:
        key = midi(name) + 12
        fiddle.note(T(a + k) + at, F(length) * F(9, 10), key, 92 + (8 if F(at) in (0, 2) else 0))
        if length >= 1:
            below = max((p for p in tones(B_CHORDS[k], key - 10, key - 3)), default=None)
            if below is not None and below >= midi("G3"):
                fiddle.note(T(a + k) + at, F(length) * F(9, 10), below, 78)
            SUNG.setdefault(a + k, set()).add(key)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    root = next(p for p in range(midi("D2"), midi("D2") + 12) if p % 12 == NOTE[CHORD[chord][0]])
    fifth = root + 7 if root + 7 <= midi("A2") + 2 else root - 5
    # Rhythm guitar: boom-chuck, the root and the fifth on one and three, a strum on two and four.
    strum = clear(tones(chord, midi("D3"), midi("D4"))[:4], n) or tones(chord, midi("D3"), midi("D4"))[:2]
    rhythm.note(t, F(9, 10), root, 84)
    rhythm.note(t + 1, F(2, 5), strum, 76)
    if section != "kickoff" and k % 8 == 7 and n != END_BAR - 1:
        # The end of a phrase: the bass strings walk up two scale steps into the next root.
        nxt = PROG[n % (END_BAR - 1)]
        target = next(p for p in range(midi("E2") + 1, midi("E2") + 13) if p % 12 == NOTE[CHORD[nxt][0]])
        below = [p for p in range(target - 4, target) if p % 12 in D_MAJOR][-2:]
        for i, p in enumerate(below):
            rhythm.note(t + 2 + i, F(9, 10), p, 82 + 4 * i)
    else:
        rhythm.note(t + 2, F(9, 10), fifth, 80)
        rhythm.note(t + 3, F(2, 5), strum, 74)
    # Bass: two-beat, the root and the fifth, an octave down.
    if section != "kickoff":
        bass.note(t, F(9, 10), root - 12 if root - 12 >= midi("E1") else root, 96)
        bass.note(t + 2, F(9, 10), fifth - 12 if fifth - 12 >= midi("E1") else fifth, 88)
    # The banjo behind the guitar and the fiddle: quiet forward rolls on chord tones.
    if section in ("A", "B", "fiddle", "last") and not (section == "A" and k < 8):
        pool = clear(tones(chord, midi("G3"), midi("C5")), n) or tones(chord, midi("G3"), midi("C5"))
        roll = [pool[0], pool[len(pool) // 2], pool[-1]]
        for i, idx in enumerate((0, 1, 2, 0, 1, 2, 0, 2)):
            banjo.note(t + i * E, F(3, 4), roll[idx], 62 if i in (0, 3, 6) else 54)
    # The fiddle behind the B part: long notes, the chord's third.
    if section == "B" and k >= 8:
        third = clear(tones(chord, midi("A4"), midi("A5")), n)
        if third:
            fiddle.note(t, F(39, 10), third[0], 56)
    # The porch: a stomp on one and three, a shaker in eighths once the band is in.
    if section != "kickoff":
        for beat in (0, 2):
            stomp.note(t + beat, F(1), STOMP, 92 if beat == 0 else 80)
        if not (section == "A" and k < 8):
            for i in range(8):
                shaker.note(t + i * E, F(1, 4), SHAKE[i % 2], 74 if i % 2 else 60)

# The run back to the top: the last bar's second half walks up to the kickoff.
n = END_BAR - 1
for i, name in enumerate(("A2", "B2", "C#3", "A2")):
    lead.note(T(n) + 2 + i * E, E * F(9, 10), midi(name), 88 + 2 * i)

ALL = {"lead": lead, "rhythm": rhythm, "banjo": banjo, "fiddle": fiddle, "bass": bass, "stomp": stomp,
       "shaker": shaker}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: The Ganjo's samples measured against their key centres: about 40 cents sharp, more in the
#: middle of the neck. Filled from `instruments tuning_audit folk.banjo`.
BANJO_CENTS: dict[int, float] = {}


def banjo_tuning() -> str:
    if not BANJO_CENTS:
        return ""
    body = ", ".join(f"{k}: {v}" for k, v in sorted(BANJO_CENTS.items()))
    return f"tuning_correction: {{mode: curve, interpolation: linear, max_abs_cents: 70, points: {{{body}}}}}, "


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 8.0, "rhythm": 4.0, "banjo": 9.0, "fiddle": 18.0, "bass": 4.0, "stomp": 0.0, "shaker": 10.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"kickoff": 0.4, "A": 0.6, "B": 0.75, "banjo": 0.7, "fiddle": 0.8, "last": 0.75}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: cedar_light_guitar_study
title: Cedar Light - Guitar Study
description: >-
  A flatpicking guitar study: an original fiddle tune in D, AABB, for a
  lead acoustic guitar over a boom-chuck rhythm guitar, upright bass, a
  porch stomp and a shaker. The second A is crosspicked; the banjo rolls
  the A part and the fiddle takes the B part with double stops before the
  guitar plays it home. Generated by dev/compose_cedar_light_guitar_study.py:
  edit that, not this file.
notes:
  - 'Form: kickoff 1-2, A 3-18, B 19-34, banjo 35-42, fiddle 43-50, last 51-58; the whole file loops.'
  - 'Every melody is original.'
seed: 2026120517
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: D, mode: major}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: lead, program: steel_guitar, volume: 104, pan: 58, expression: 108, controls: {{100: 126, 107: 0}}, {sfz("guitar.acoustic")}}}
  - {{name: rhythm, group: rhythm, program: steel_guitar, volume: 100, pan: 40, expression: 104, controls: {{100: 126, 107: 0}}, {sfz("guitar.acoustic")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 84, expression: 104, {banjo_tuning()}{sfz("folk.banjo")}}}
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 104, pan: 76, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 62, expression: 110, {sfz("bass.upright")}}}
  - {{name: stomp, group: stomp, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
  - {{name: shaker, group: shaker, is_drum: true, volume: 96, pan: 72, expression: 100, {vcsl("Idiophones/Struck Idiophones/Shaker, Small")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("lead", 80, 0.16, 1.5, 9000, 0.1)}
{chain("rhythm", 90, 0.14, 1.3, 8000, -0.35)}
{chain("banjo", 150, 0.14, 1.3, 9000, 0.4)}
{chain("fiddle", 200, 0.2, 1.6, 6000, 0.3)}
{chain("bass", 35, 0.06, 1.0, 3000)}
{chain("stomp", 25, 0.16, 1.4, 2500)}
{chain("shaker", 400, 0.12, 1.0, 11000, 0.25)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: -2.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.7, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhythm, bass, stomp, shaker]
    tune: [lead, banjo, fiddle]
  sections:
    - {{id: study, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
