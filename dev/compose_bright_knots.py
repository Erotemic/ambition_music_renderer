"""Bright Knots: a fusion radio cue built on one knot.
Writes its MusicIR v3 score:

    python3 dev/compose_bright_knots.py scores/active/bright_knots.music.yaml

Jon on the first version (1.9): "The intro has something, if it was changed a
bit in shape, but the rest is not it." The intro was a rise, a hit and a
staircase. That gesture is now the song's knot: a two-bar figure that ties
every section to the next. A supersaw climbs over a snare roll, the whole band
lands on one bright chord (A major seventh with the sharp eleventh), and the
chords walk down a staircase, a step a beat, into the next groove. Between the
knots the band plays fusion: a clavinet chopping sixteenths, a bass hook that
answers the kick, a synth lead with a tune you can sing, synth brass that
answers it, an electric piano under the brass, and one composed solo.
Every melody is original.

124 BPM, 4/4, straight sixteenths. C# minor, bright with major sevenths.
48 bars, about 1:33. The loop point is a groove turning into a knot, exactly
as at bars 10, 20, 30 and 40.
  knot      1-2    rise, hit, staircase
  a         3-10   the synth tune over clavinet and the bass hook
  knot2    11-12
  b        13-20   the brass answer over electric piano
  knot3    21-22
  solo     23-30   the synth solo
  knot4    31-32
  a2       33-40   the synth tune with the brass in harmony
  b2       41-48   the brass answer again, into the knot at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 124
OUT = Path(sys.argv[1])
rng = random.Random(1975)  # the year fusion went to the top of the charts

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11, "B#": 0}
KICK, SNARE, SIDE, HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 37, 42, 46, 49, 51
#: The JX-10 brass patch sounds an octave below the written note (measured 2026-11-28).
BRASS_UP = 12


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    value = 12 * (octave + 1) + NOTE[pitch]
    return value + 12 if pitch == "B#" else value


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
    return F((n - 1) * 4)


FORM = [("knot", 1, 3), ("a", 3, 11), ("knot2", 11, 13), ("b", 13, 21), ("knot3", 21, 23), ("solo", 23, 31),
        ("knot4", 31, 33), ("a2", 33, 41), ("b2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

KNOT = ["G#7sus", "Amaj7#11"]
A_PROG = ["C#m9", "C#m9", "Amaj7", "B6", "C#m9", "C#m9", "F#m9", "G#7"]
B_PROG = ["Amaj7", "B6", "G#m7", "C#m9", "F#m9", "B13", "Emaj7", "G#7sus"]
PROG = KNOT + A_PROG + KNOT + B_PROG + KNOT + A_PROG + KNOT + A_PROG + B_PROG
assert len(PROG) == END_BAR - 1
CHORD = {
    "G#7sus": ["G#", "C#", "D#", "F#"], "Amaj7#11": ["A", "C#", "E", "G#", "D#"], "C#m9": ["C#", "E", "G#", "B", "D#"],
    "Amaj7": ["A", "C#", "E", "G#"], "B6": ["B", "D#", "F#", "G#"], "F#m9": ["F#", "A", "C#", "E", "G#"],
    "G#7": ["G#", "B#", "D#", "F#"], "G#m7": ["G#", "B", "D#", "F#"], "B13": ["B", "D#", "A", "G#"],
    "Emaj7": ["E", "G#", "B", "D#"],
}
HARMONY_NAME = {"G#7sus": "G#7sus4", "Amaj7#11": "Amaj7", "B13": "B7", "G#7": "G#7"}


#: Voicings the stacking rule gets wrong. B13 stacks its seventh (A5) a semitone
#: above the brass melody's thirteenth (G#5); this one keeps the A below it.
VOICING = {("B13", "C#4"): ["A4", "D#5", "G#5", "B5"]}


def voicing(chord: str, low: str, count: int = 4) -> list[int]:
    if (chord, low) in VOICING:
        return [midi(n) for n in VOICING[chord, low]]
    tones = CHORD[chord]
    use = tones[1:] if len(tones) > count else tones
    out, floor = [], midi(low)
    for name in use[:count]:
        pitch = 12 * (floor // 12) + NOTE[name]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


# ---- Tunes -------------------------------------------------------------------------------------------------
TUNE_A = [
    [(0, 0.75, "G#5"), (0.75, 0.75, "B5"), (1.5, 0.5, "D#6"), (2, 1, "C#6"), (3, 0.5, "B5"), (3.5, 0.5, "G#5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "F#5"), (2, 0.5, "G#5"), (2.5, 1.5, "B5")],
    [(0, 0.75, "A5"), (0.75, 0.75, "C#6"), (1.5, 1, "E6"), (2.5, 0.5, "D#6"), (3, 1, "C#6")],
    [(0, 1.5, "B5"), (1.5, 0.5, "G#5"), (2, 0.5, "F#5"), (2.5, 0.5, "D#5"), (3, 1, "F#5")],
    [(0, 0.75, "G#5"), (0.75, 0.75, "B5"), (1.5, 0.5, "D#6"), (2, 1, "C#6"), (3, 0.5, "B5"), (3.5, 0.5, "G#5")],
    [(0, 1, "E5"), (1, 0.5, "G#5"), (1.5, 0.5, "B5"), (2, 2, "D#6")],
    [(0, 0.75, "C#6"), (0.75, 0.75, "A5"), (1.5, 0.5, "G#5"), (2, 1, "F#5"), (3, 0.5, "E5"), (3.5, 0.5, "F#5")],
    [(0, 2, "G#5"), (2, 2, "F#5")],
]
TUNE_B = [
    [(0.5, 0.5, "C#5"), (1, 0.5, "E5"), (1.5, 1, "G#5"), (3, 0.5, "F#5"), (3.5, 0.5, "E5")],
    [(0, 1.5, "D#5"), (1.5, 0.5, "F#5"), (2, 1, "G#5"), (3, 1, "B5")],
    [(0.5, 0.5, "B4"), (1, 0.5, "D#5"), (1.5, 1, "F#5"), (3, 0.5, "E5"), (3.5, 0.5, "D#5")],
    [(0, 2, "E5"), (2, 0.5, "D#5"), (2.5, 0.5, "C#5"), (3, 1, "B4")],
    [(0.5, 0.5, "A4"), (1, 0.5, "C#5"), (1.5, 1, "E5"), (3, 0.5, "G#5"), (3.5, 0.5, "A5")],
    [(0, 1.5, "G#5"), (1.5, 0.5, "F#5"), (2, 1, "D#5"), (3, 1, "B4")],
    [(0, 1, "G#5"), (1, 0.5, "F#5"), (1.5, 0.5, "E5"), (2, 1, "D#5"), (3, 1, "B4")],
    [(0, 4, "C#5")],
]


def sixteenths(start, names):
    return [(start + k / 4, 0.25, n) for k, n in enumerate(names)]


SOLO = [
    sixteenths(0, ["G#5", "B5", "C#6", "D#6", "E6", "D#6", "C#6", "B5"]) + [(2, 1, "C#6"), (3, 0.5, "G#5"), (3.5, 0.5, "B5")],
    [(0, 0.5, "E6"), (0.5, 0.5, "D#6"), (1, 0.5, "C#6"), (1.5, 0.5, "B5"), (2, 2, "G#5")],
    sixteenths(0, ["A5", "B5", "C#6", "E6", "A5", "B5", "C#6", "E6"]) + [(2, 1, "G#6"), (3, 1, "E6")],
    [(0, 0.5, "D#6"), (0.5, 0.5, "C#6"), (1, 0.5, "B5"), (1.5, 0.5, "G#5"), (2, 0.5, "F#5"), (2.5, 0.5, "G#5"), (3, 1, "B5")],
    [(k / 3, 1 / 3, n) for k, n in enumerate(["C#6", "B5", "G#5", "B5", "G#5", "F#5", "G#5", "F#5", "E5", "F#5", "E5", "C#5"])],
    sixteenths(0, ["E5", "F#5", "G#5", "B5"]) + [(1, 1, "C#6")] + sixteenths(2, ["C#6", "D#6", "E6", "F#6"]) + [(3, 1, "G#6")],
    [(0, 1.5, "G#6"), (1.5, 0.5, "F#6"), (2, 0.5, "E6"), (2.5, 0.5, "C#6"), (3, 1, "A5")],
    sixteenths(0, ["G#5", "B#5", "D#6", "F#6", "D#6", "B#5", "G#5", "F#5"]) + [(2, 2, "G#5")],
]

lead = Clip(0.002, 3)
rise = Clip(0.0, 2)
brass = Clip(0.002, 3)
pad = Clip(0.002, 2)
clav = Clip(0.001, 4)
rhodes = Clip(0.003, 4)
bass = Clip(0.002, 3)
kit = Clip(0.002, 5)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * legato, name,
                      vel + (6 if pos == 0 else 0), shift)


play(TUNE_A, 3, lead, 92)
play(TUNE_A, 33, lead, 96)
play(SOLO, 23, lead, 96)
for first in (13, 41):
    play(TUNE_B, first, brass, 94, BRASS_UP)
    play(TUNE_B, first, brass, 86, BRASS_UP - 12)
# The second A: the brass holds the chords under the tune, a bar each.
for n in range(33, 41):
    pad.note(T(n), F(15, 4), voicing(PROG[n - 1], "E4", 3), 70, BRASS_UP)

# ---- The knot: rise, hit, staircase --------------------------------------------------------------------
STAIRS = ["G#m7", "F#m9", "Emaj7"]
for first in (1, 11, 21, 31):
    t = T(first)
    big = first == 31
    # The rise: sixteenths up two octaves on the suspended G# chord.
    ladder = [midi("G#3") + i for i in (0, 5, 7, 10, 12, 17, 19, 22, 24, 29, 31, 34, 36, 41, 43, 46)]
    for k, pitch in enumerate(ladder):
        rise.note(t + F(k, 4), F(1, 5), pitch, 64 + 3 * k)
    for k in range(16):
        kit.note(t + F(k, 4), F(1, 8), SNARE, 52 + 4 * k)
    # The hit, on the downbeat of the second bar, from everyone.
    hit = t + 4
    brass.note(hit, F(3, 4), voicing("Amaj7#11", "E4", 5), 112, BRASS_UP)
    rhodes.note(hit, F(3, 4), voicing("Amaj7#11", "C#4", 5), 100)
    clav.note(hit, F(1, 2), voicing("Amaj7#11", "E4", 4), 104)
    lead.note(hit, F(3, 4), "G#6" if big else "D#6", 104)
    bass.note(hit, F(3, 4), root("Amaj7"), 110)
    kit.note(hit, F(2), CRASH, 112)
    kit.note(hit, F(1, 2), KICK, 112)
    # The staircase: a chord a beat, down into the groove.
    for k, chord in enumerate(STAIRS):
        at = hit + 1 + k
        brass.note(at, F(1, 2), voicing(chord, "E4", 3), 100 - 4 * k, BRASS_UP)
        rhodes.note(at, F(1, 2), voicing(chord, "C#4", 4), 90 - 4 * k)
        bass.note(at, F(1, 2), root(chord), 100 - 4 * k)
        kit.note(at, F(1, 2), KICK, 100 - 4 * k)
        kit.note(at, F(1, 4), SNARE, 96 - 4 * k)

# ---- The grooves ---------------------------------------------------------------------------------------
BASS_HOOK = [(0, 0.5, 0), (0.75, 0.25, 12), (1.5, 0.25, 0), (1.75, 0.25, 7), (2, 0.5, 0), (2.75, 0.25, 12), (3.25, 0.25, 10), (3.5, 0.5, 7)]
for n in range(1, END_BAR):
    section = SECTION[n]
    if section.startswith("knot"):
        continue
    chord, t = PROG[n - 1], T(n)
    r = root(chord)
    for pos, dur, step in BASS_HOOK:
        bass.note(t + F(pos), F(dur) * F(9, 10), r + step, 96 if pos == 0 else 84)
    if section in ("a", "a2", "solo"):
        # Clavinet: offbeat sixteenths, never on the beat, so it answers the kick.
        for pos in (0.25, 0.75, 1.25, 1.5, 2.25, 2.75, 3.25, 3.75):
            clav.note(t + F(pos), F(1, 8), voicing(chord, "E4", 3), 82 if pos % 1 == 0.75 else 72)
    if section in ("b", "b2", "solo"):
        # Electric piano: on one, on the "and" of two, and on the "a" of four.
        for pos, dur, vel in ((0, 1.25, 74), (1.5, 1, 68), (3.75, 0.25, 64)):
            rhodes.note(t + F(pos), F(dur), voicing(chord, "C#4", 4), vel)
    loud = {"a": 80, "b": 76, "solo": 86, "a2": 86, "b2": 80}[section]
    for pos, vel in ((0, 14), (0.75, 2), (2.5, 8)):
        kit.note(t + F(pos), F(1, 2), KICK, loud + vel)
    kit.note(t + 1, F(1, 4), SNARE, loud + 6)
    kit.note(t + 3, F(1, 4), SNARE, loud + 10)
    for g in (1.75, 3.25):
        kit.note(t + F(g), F(1, 8), SNARE, loud - 34)  # ghosts
    for k in range(16):
        kit.note(t + F(k, 4), F(1, 8), OPEN_HAT if k == 14 else (RIDE if section == "solo" else HAT), loud - (20 if k % 2 else 10))

for clip in (lead, rise, brass, pad, clav, rhodes, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 1.0, "rise": 2.0, "brass": 2.0, "pad": -9.0, "clav": -1.5, "rhodes": 0.0, "bass": 9.0, "kit": 9.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.95 if name.startswith('knot') else 0.8}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: bright_knots
title: Bright Knots
description: >-
  Fusion for the radio, tied together by one knot: a supersaw rise, a hit
  from the whole band on A major seventh sharp eleven, and a staircase of
  chords down into the groove. Between the knots: clavinet sixteenths, a bass
  hook, a synth-lead tune, synth brass answering over electric piano, and a
  composed solo. C# minor, 124 BPM. Generated by dev/compose_bright_knots.py:
  edit that, not this file.
notes:
  - 'Form: knot 1-2, a 3-10, knot 11-12, b 13-20, knot 21-22, solo 23-30, knot 31-32, a2 33-40, b2 41-48; bar 48 turns into the knot at bar 1 as every groove does.'
  - 'Every melody here is original. The knot reshapes the first version''s intro; that version is scores/archive/bright_knots_v1.music.yaml.'
  - 'The JX-10 brass sounds an octave below the written note; its part is written up an octave.'
seed: 1975
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: C# minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(HARMONY_NAME.get(p, p) for p in PROG)}]
instruments:
  - {{name: lead, group: lead, program: lead_saw, volume: 100, pan: 60, expression: 104, {surge("Luna/Leads/Genesis-y Lead")}}}
  - {{name: rise, group: rise, program: lead_saw, volume: 96, pan: 64, expression: 100, {surge("Luna/Leads/JP8K Supersaw")}}}
  - {{name: brass, group: brass, program: synth_brass_1, volume: 100, pan: 70, expression: 104, {surge("Brass/JX-10 Double Brass")}}}
  - {{name: pad, group: pad, program: synth_brass_1, volume: 100, pan: 56, expression: 104, {surge("Brass/JX-10 Double Brass")}}}
  - {{name: clav, group: clav, program: clavinet, volume: 100, pan: 42, expression: 104, {surge("Luna/Keys/Clavish")}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 104, pan: 52, expression: 106, {sfz("epiano.rhodes")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("rise_part", "rise", rise)}
{part("brass_part", "brass", brass)}
{part("pad_part", "pad", pad)}
{part("clav_part", "clav", clav)}
{part("rhodes_part", "rhodes", rhodes)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("lead", 150, 0.14, 1.2)}
{chain("rise", 200, 0.2, 1.4)}
{chain("brass", 140, 0.12, 1.1)}
{chain("pad", 140, 0.2, 1.6)}
{chain("clav", 150, 0.08, 0.8)}
{chain("rhodes", 90, 0.14, 1.3)}
{chain("bass", 40, 0, 0)}
{chain("kit", 30, 0.08, 0.8)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -4.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [clav, rhodes, pad, bass, kit]
    tune: [lead, brass, rise]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
