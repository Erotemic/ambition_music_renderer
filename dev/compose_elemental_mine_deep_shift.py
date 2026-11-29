"""The Deep Shift: the underground of the Elemental Mine, west of Eureka in
the science dimension. Writes its MusicIR v3 score:

    python3 dev/compose_elemental_mine_deep_shift.py scores/active/elemental_mine_deep_shift.music.yaml

The mine's rooms borrowed three cues by depth: scaling_laws at the surface,
graphite_and_rain in the shaft and the galleries, vault_in_the_dark in the
deep workings and the Listening Cavern. Its underground gets its own: a
miners' work song in D Dorian, the horns calling and the trombones
answering over a low string ostinato and a tuba, an anvil striking on two
and four like picks and a brake drum ticking between; then the deep strain
(the old stope, the lower workings, the cavern that listens), where the
picks sound far off, the strings hold high and thin, and one horn calls
with no answer; and the shift again. Every melody is original.

88 BPM, 4/4. D Dorian. 48 bars, 2:11. Bars 41-48 and 1-8 are the same
stretch of picks and ostinato, so the loop point sits inside it.
  shift     1-8    picks, tuba, the string ostinato
  call      9-24   horns call, trombones answer
  deep     25-32   far picks, high strings, one horn
  call2    33-40   the call and answer with timpani
  shift2   41-48   picks and ostinato, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 88
BAR = F(4)
OUT = Path(sys.argv[1])
rng = random.Random(18)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, CRASH, RIDE = 36, 38, 42, 49, 51
#: VCSL Frame Drum: 61 the large head open, 62 muted, 64 the small head.
BODH_OPEN, BODH_MUTE, BODH_SMALL = 61, 62, 64


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0, lo: int = 0, hi: int = 127):
        self.events: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter
        self.lo, self.hi = lo, hi

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        keys = [p if isinstance(p, int) else midi(p) for p in pitches]
        for k in keys:
            if not self.lo <= k <= self.hi:
                raise ValueError(f"key {k} at beat {float(at)} is outside {self.lo}-{self.hi}")
        self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)



def T(n: int) -> F:
    return BAR * (n - 1)


FORM = [("shift", 1, 9), ("call", 9, 25), ("deep", 25, 33), ("call2", 33, 41), ("shift2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
SHIFT_PROG = ["Dm", "Dm", "C", "Dm"] * 2
CALL_PROG = ["Dm", "Dm", "G", "G", "Dm", "Dm", "A", "A"]
DEEP_PROG = ["Dm", "Bb", "Dm", "Bb", "Gm", "Gm", "A", "A"]
PROG = SHIFT_PROG + CALL_PROG * 2 + DEEP_PROG + CALL_PROG + SHIFT_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ["D", "F", "A"], "C": ["C", "E", "G"], "G": ["G", "B", "D"], "A": ["A", "C#", "E"],
         "Bb": ["Bb", "D", "F"], "Gm": ["G", "Bb", "D"]}
#: VCSL Anvil: 60 the face, 61 the horn, 62 a damped strike. Brake Drum: 60-63.
ANVIL, ANVIL_HORN, BRAKE = 60, 61, 62


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def root(chord: str, low: str = "D2") -> int:
    return next(p for p in range(midi(low), midi(low) + 12) if p % 12 == NOTE[CHORD[chord][0]])


CALL = [
    [(0, 1, "D4"), (1, 1, "F4"), (2, 2, "A4")], [(0, 1.5, "F4"), (1.5, 0.5, "A4"), (2, 2, "D4")],
    None, None,
    [(0, 1, "F4"), (1, 1, "A4"), (2, 2, "D5")], [(0, 1.5, "D5"), (1.5, 0.5, "A4"), (2, 2, "F4")],
    None, None,
]
ANSWER = [
    None, None,
    [(0, 2, "B3"), (2, 2, "D4")], [(0, 1, "G3"), (1, 1, "B3"), (2, 2, "D4")],
    None, None,
    [(0, 2, "C#4"), (2, 2, "E4")], [(0, 1, "A3"), (1, 1, "C#4"), (2, 2, "E4")],
]

horns = Clip(0.004, 3, midi("F2"), midi("F5"))
trombones = Clip(0.004, 3, midi("E2"), midi("F4"))
strings = Clip(0.003, 3, midi("C2"), midi("C7"))
tuba = Clip(0.003, 3, midi("D1"), midi("F3"))
anvil = Clip(0.003, 4, 60, 62)
brake = Clip(0.003, 5, 60, 63)
timp = Clip(0.002, 3, midi("D2"), midi("A3"))


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar or []:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int):
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar or []:
            under = next(p for p in range(midi(name) - 3, midi(name) - 10, -1) if is_tone(p, chord))
            if clip.lo <= under <= clip.hi:
                clip.note(T(first_bar + k) + F(pos), F(dur) * F(9, 10), under, vel)


for first in (9, 17, 33):
    play(CALL, first, horns, 88 if first == 9 else 94)
    play(ANSWER, first, trombones, 86 if first == 9 else 92)
harmony_under(CALL, 17, trombones, 74)
harmony_under(CALL, 33, trombones, 78)
# The deep strain: one horn, the call slowed to half, and no answer.
for k, (bar, name) in enumerate([(25, "D4"), (26, "F4"), (27, "A4"), (28, "F4"), (29, "D4"), (30, "Bb3"),
                                 (31, "A3"), (32, "C#4")]):
    horns.note(T(bar), BAR * F(9, 10), midi(name), 62)


def clear_of_tune(pitches: list[int], at: F, dur: F) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (horns, trombones) for t, d, ps, _ in clip.events if t < at + dur and at < t + d
            for p in ps}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    r = root(chord)
    if section == "deep":
        # High, thin strings and a low tuba drone; the picks far off on four.
        high = clear_of_tune(tones(chord, "A5", "F6")[:2], t, BAR)
        if high:
            strings.note(t, BAR * F(19, 20), high, 58)
        tuba.note(t, BAR * F(19, 20), root(chord, "D1"), 60)
        if n % 2 == 0:
            anvil.note(t + 3, F(1, 2), ANVIL_HORN, 40)
        continue
    # The ostinato: eighths of the root and its fifth and octave, low in the strings.
    fifth = r + 7 if is_tone(r + 7, chord) else r + 12
    for i, pitch in enumerate([r, r, fifth, r + 12, r, r, fifth, r + 12]):
        strings.note(t + F(i, 2), F(2, 5), pitch, 70 + (8 if i % 4 == 0 else 0))
    tuba.note(t, F(9, 5), root(chord, "D1") + 12 if root(chord, "D1") < midi("F1") else root(chord, "D1"), 82)
    tuba.note(t + 2, F(9, 5), r, 76)
    # The picks: the anvil on two and four, the brake drum ticking the off-beats.
    for beat in (1, 3):
        anvil.note(t + beat, F(1, 2), ANVIL, 80 if section in ("call", "call2") else 72)
    for i in range(8):
        if i % 2 == 1:
            brake.note(t + F(i, 2), F(1, 4), BRAKE, 40 + rng.randint(0, 10))
    if section == "call2":
        timp.note(t, F(1), root(chord, "D2") if root(chord, "D2") <= midi("A3") else midi("D2"), 90)

for clip in (horns, trombones, strings, tuba, anvil, brake, timp):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"horns": 6.0, "trombones": 5.0, "strings": 4.0, "tuba": -2.0, "anvil": 10.0, "brake": 12.0, "timp": 0.0}
ENERGY = {"shift": 0.55, "call": 0.7, "deep": 0.35, "call2": 0.8, "shift2": 0.55}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: elemental_mine_deep_shift
title: The Deep Shift
description: >-
  The Elemental Mine's underground: a miners' work song in D Dorian, horns
  calling and trombones answering over a low string ostinato and a tuba,
  an anvil striking like picks on two and four; in the deep strain the
  picks sound far off, the strings hold high and thin, and one horn calls
  with no answer. 88 BPM. Generated by
  dev/compose_elemental_mine_deep_shift.py: edit that, not this file.
notes:
  - 'The mine''s underground rooms (shaft, assay gallery, ventilation drift, settling basin, old sample stope, lower workings, the Listening Cavern, and the hall''s practice copy) borrowed graphite_and_rain and vault_in_the_dark; this is their own cue. The ore yard on the surface keeps scaling_laws.'
  - 'Form: shift 1-8, call 9-24, deep 25-32, call2 33-40, shift2 41-48; 41-48 and 1-8 are the same stretch.'
  - 'Every melody is original.'
seed: 18
timebase: {{ppq: 960}}
meter: 4/4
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
  - {{name: horns, group: horns, program: french_horn, volume: 104, pan: 46, expression: 106, {sfz("orchestra.horns_sustain")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 102, pan: 80, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 60, expression: 104, {sfz("vpo.strings")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 104, pan: 64, expression: 106, {sfz("orchestra.tuba_sustain")}}}
  - {{name: anvil, group: anvil, is_drum: true, volume: 96, pan: 34, expression: 100, {vcsl("Idiophones/Struck Idiophones/Anvil")}}}
  - {{name: brake, group: brake, is_drum: true, volume: 90, pan: 92, expression: 96, {vcsl("Idiophones/Struck Idiophones/Brake Drum")}}}
  - {{name: timp, group: timp, program: timpani, volume: 100, pan: 60, expression: 104, {sfz("vpo.timpani_hit")}}}
parts:
{part("horns_part", "horns", horns)}
{part("trombones_part", "trombones", trombones)}
{part("strings_part", "strings", strings)}
{part("tuba_part", "tuba", tuba)}
{part("anvil_part", "anvil", anvil)}
{part("brake_part", "brake", brake)}
{part("timp_part", "timp", timp)}
processing:
  groups:
{chain("horns", 90, 0.32, 2.8)}
{chain("trombones", 70, 0.3, 2.8)}
{chain("strings", 45, 0.3, 2.6)}
{chain("tuba", 30, 0.2, 2.2)}
{chain("anvil", 200, 0.45, 3.2)}
{chain("brake", 300, 0.35, 2.6)}
{chain("timp", 35, 0.3, 2.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [strings, tuba, anvil, brake, timp]
    tune: [horns, trombones]
  sections:
    - {{id: mine, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
