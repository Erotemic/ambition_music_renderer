"""Crooked Ascent: a klezmer boss battle in a Balkan seven. Boss music and a radio cue.
Writes its MusicIR v3 score:

    python3 dev/compose_crooked_ascent_boss.py scores/examples/crooked_ascent_boss.music.yaml

The first version (3.0, "major polish") had the idea, a klezmer/Bartok boss
fight in A freygish with the clarinet leading, on General MIDI. This one is on
the sampled orchestra: the VPO solo clarinet and oboe, string sections, brass,
timpani and a darbuka, in 7/8 grouped 2+2+3 so the fight limps forward on
purpose.

The clarinet sobs (a krekhts: a grace note from above into every long note).
The strings play a Balkan oom-pa: the low strings on each group's first eighth,
the chord on the eighths between. The tune turns on freygish's augmented
second (B flat up to C sharp). The bridge moves to D with a raised fourth, and
the violins run sixteenths under a horn chord. Then the crooked ascent: the
tune's first bar climbs a step every two bars, A, B flat, C, D, never by the
same step twice, onto a tutti climax with the brass carrying the tune. The
cue ends where it began, on the groove and the clarinet's lament, which is
the loop. Every melody here is original.

Plays for Hunny Horror and Mode Collapse until each has a track of its own
(docs/planning/game/bosses.md), and on the radio.

7/8 at quarter = 150 (eighth = 300), A freygish, 56 bars, about 1:18.
  groove   1-8    darbuka, the oom-pa, timpani; the clarinet's lament from bar 3
  a        9-16   the tune on clarinet; brass stabs on the groups
  a2      17-24   the tune on oboe with the clarinet an octave below
  b       25-32   D with a raised fourth: violin sixteenths, horns, a clarinet wail
  climb   33-40   the first bar of the tune up A, B flat, C, D
  climax  41-48   tutti: the brass carry the tune, clarinet and oboe above, string tremolo
  tail    49-56   the groove and the lament, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 150
BAR = F(7, 2)  # quarter-note beats in a bar of 7/8
OUT = Path(sys.argv[1])
rng = random.Random(1923)  # the year Bartok's Dance Suite set a Budapest anniversary concert limping

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
DOUM, TEK, KA = 60, 61, 63  # the VCSL darbuka: sample 1 is the low doum (143 Hz), 2-3 tek, 4-5 the slap
GROUPS = (F(0), F(1), F(2))  # 2+2+3: where each group of eighths starts, in quarter beats


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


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
    return (n - 1) * BAR


FORM = [("groove", 1, 9), ("a", 9, 17), ("a2", 17, 25), ("b", 25, 33), ("climb", 33, 41), ("climax", 41, 49),
        ("tail", 49, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

GROOVE = ["A", "A", "A", "A", "A", "A", "Gm", "A"]
A_PROG = ["A", "Bb", "A", "Gm", "Dm", "A", "Gm", "A"]
B_PROG = ["Dm", "E", "Dm", "E", "Am", "Dm", "E", "A"]
CLIMB = ["A", "A", "Bb", "Bb", "C", "C", "D", "D"]
PROG = GROOVE + A_PROG + A_PROG + B_PROG + CLIMB + A_PROG + GROOVE
assert len(PROG) == END_BAR - 1
CHORD = {"A": ["A", "C#", "E"], "Bb": ["Bb", "D", "F"], "Gm": ["G", "Bb", "D"], "Dm": ["D", "F", "A"],
         "E": ["E", "G#", "B"], "Am": ["A", "C", "E"], "C": ["C", "E", "G"], "D": ["D", "F#", "A"]}


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[name] - floor) % 12 for name in CHORD[chord])


def root(chord: str, low: str) -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name]
    return pitch + 12 if pitch < midi(low) else pitch


# ---- Tunes (positions in quarter beats; a bar is 3.5) -----------------------------------------------------
TUNE = [
    [(0, 0.5, "E5"), (0.5, 0.5, "F5"), (1, 1, "E5"), (2, 0.5, "D5"), (2.5, 0.5, "C#5"), (3, 0.5, "D5")],
    [(0, 1, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 0.5, "Bb4"), (2.5, 1, "C#5")],
    [(0, 0.5, "E5"), (0.5, 0.5, "F5"), (1, 0.5, "G5"), (1.5, 0.5, "F5"), (2, 1.5, "E5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "E5"), (1, 1, "F5"), (2, 0.5, "G5"), (2.5, 0.5, "F5"), (3, 0.5, "E5")],
    [(0, 1, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "A5"), (2, 1.5, "D6")],
    [(0, 0.5, "C#6"), (0.5, 0.5, "D6"), (1, 0.5, "C#6"), (1.5, 0.5, "Bb5"), (2, 1.5, "A5")],
    [(0, 0.5, "G5"), (0.5, 0.5, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "F5"), (2, 0.5, "G5"), (2.5, 0.5, "Bb5"), (3, 0.5, "A5")],
    [(0, 0.5, "Bb4"), (0.5, 0.5, "C#5"), (1, 2.5, "A4")],
]
#: The lament over the groove: low, slow, sobbing (bars 3-8 of the groove).
LAMENT = [
    [(0, 3.5, "A4")],
    [(0, 1, "Bb4"), (1, 1, "C#5"), (2, 1.5, "D5")],
    [(0, 2, "E5"), (2, 1.5, "D5")],
    [(0, 1, "C#5"), (1, 1, "Bb4"), (2, 1.5, "C#5")],
    [(0, 2, "D5"), (2, 1.5, "Bb4")],
    [(0, 3.5, "A4")],
]
#: The clarinet's wail over the violins' second half of the bridge.
WAIL = [[(0, 3.5, "A5")], [(0, 2, "B5"), (2, 1.5, "G#5")], [(0, 3.5, "E5")], [(0, 1, "G#5"), (1, 2.5, "A5")]]

clarinet = Clip(0.004, 4)
oboe = Clip(0.004, 4)
violins = Clip(0.003, 5)
chords = Clip(0.003, 5)
low = Clip(0.003, 4)
basses = Clip(0.003, 4)
horns = Clip(0.004, 3)
trombones = Clip(0.004, 3)
stabs = Clip(0.003, 4)
timpani = Clip(0.002, 4)
darbuka = Clip(0.004, 6)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, sob: bool = False, legato=F(9, 10)):
    """Lay a tune in; with `sob`, every note a beat or longer gets a krekhts: a grace note from a
    step above, a twelfth of a beat before it."""
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            at = T(first_bar + k) + F(pos)
            pitch = midi(name) + shift
            if sob and dur >= 1 and at > 0:
                clip.note(at - F(1, 12), F(1, 12), pitch + 2, vel - 10)
            clip.note(at, F(dur).limit_denominator(12) * legato, pitch, vel + (6 if F(pos) in GROUPS else 0))


play(LAMENT, 3, clarinet, 78, sob=True)
play(TUNE, 9, clarinet, 92, sob=True)
play(TUNE, 17, oboe, 92, sob=True)
play(TUNE, 17, clarinet, 80, -12)
play(WAIL, 29, clarinet, 96, sob=True)
# The climb: the tune's first bar, a step higher every two bars, clarinet and oboe in octaves.
for k, step in enumerate((0, 1, 3, 5)):
    for rep in range(2):
        n = 33 + 2 * k + rep
        play([TUNE[0]], n, clarinet, 90 + 3 * k, step)
        play([TUNE[0]], n, oboe, 86 + 3 * k, step + 12 if rep else step)
play(TUNE, 41, clarinet, 102, sob=True)
play(TUNE, 41, oboe, 98)
play(TUNE, 41, horns, 104, -12)
play(TUNE, 41, trombones, 96, -12)  # in unison with the horns: an octave lower muddied the oom-pa
play(LAMENT, 51, clarinet, 80, sob=True)

# ---- The band ---------------------------------------------------------------------------------------------
TUNE_EVENTS = clarinet.events + oboe.events + horns.events + trombones.events


def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    """A chord without any tone a half step from a tune note sounding over it: in the climax the
    brass carry the tune down in the chords' own register, and its passing notes win."""
    sounding = {m % 12 for t, d, ms, _ in TUNE_EVENTS if t < at + dur and at < t + d for m in ms}
    kept = [p for p in pitches if not any((p - m) % 12 in (1, 11) for m in sounding)]
    return kept if len(kept) >= 2 else pitches


for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    chord = PROG[n - 1]
    lift = {"groove": 0, "a": 4, "a2": 6, "b": 6, "climb": 4 + (n - 33) * 2, "climax": 16, "tail": 0}[section]
    # The oom-pa: low strings on each group's first eighth, the chord on the eighths between.
    for at in GROUPS:
        pitch = root(chord, "E2") + (7 if at == 1 and section != "groove" else 0)
        pitch -= 12 if pitch > midi("D3") else 0
        low.note(t + at, F(2, 5), pitch, 92 + lift // 2 + (8 if at == 0 else 0))
        basses.note(t + at, F(2, 5), root(chord, "E1") + 12 if at == 0 else root(chord, "E1") + 12, 88 + lift // 2)
    for at in (F(1, 2), F(3, 2), F(5, 2), F(3)):
        chords.note(t + at, F(1, 4), clear_of_tune(t + at, F(1, 4), close(chord, "E4")), 74 + lift)
    # Violins: sixteenths in the bridge, a measured tremolo on the chord in the climax.
    if section == "b":
        scale = [2, 4, 5, 8, 9, 11, 0]  # D with a raised fourth: D E F G# A B C
        tones = [p for p in range(midi("D5"), midi("D6") + 1) if p % 12 in scale]
        line = tones + tones[-2:0:-1]
        offset = (n - 25) * 3
        for i in range(14):
            violins.note(t + F(i, 4), F(1, 5), line[(i + offset) % len(line)], 78 + (10 if F(i, 4) in GROUPS else 0))
        horns.note(t, BAR - F(1, 8), close(chord, "A3"), 78)  # (the bridge has no tune in the horns' register)
    if section == "climax":
        for i in range(14):
            tones = clear_of_tune(t + F(i, 4), F(1, 5), close(chord, "A5"))
            violins.note(t + F(i, 4), F(1, 5), tones[i % len(tones)], 70 + (12 if F(i, 4) in GROUPS else 0))
    # Brass stabs on the groups' first eighths from the first tune on (not under the lament).
    if section in ("a", "a2", "climb", "climax"):
        for at in ((F(0), F(2)) if section != "climax" else GROUPS):
            stabs.note(t + at, F(1, 3), clear_of_tune(t + at, F(1, 3), close(chord, "A3")), 92 + lift // 2)
    # Timpani: the bar's first eighth on A or the chord's root; a roll up the last two bars of the climb.
    if section in ("climb",) and n >= 39:
        for i in range(14):
            timpani.note(t + F(i, 4), F(1, 4), root(chord, "A2"), 70 + 2 * (i + 14 * (n - 39)))
    else:
        timpani.note(t, F(1), root(chord, "A2") if chord in ("A", "Bb", "C", "D", "Dm") else midi("A2"), 88 + lift // 2)
    # Darbuka: doum on the first eighth, tek on the other groups, ka between, louder as it climbs.
    pattern = [(F(0), DOUM, 104), (F(1, 2), KA, 58), (F(1), TEK, 92), (F(3, 2), KA, 58), (F(2), DOUM, 98),
               (F(5, 2), TEK, 80), (F(3), TEK, 88)]
    for at, key, vel in pattern:
        darbuka.note(t + at, F(1, 4), key, vel + lift // 2)
    if n % 8 == 0 and section not in ("tail",):  # a fill of sixteenths through the last group
        for i in range(6):
            darbuka.note(t + 2 + F(i, 4), F(1, 8), TEK if i % 2 else KA, 70 + 6 * i)

for clip in (clarinet, oboe, violins, chords, low, basses, horns, trombones, stabs, timpani, darbuka):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"clarinet": 6.0, "oboe": 6.0, "violins": 3.0, "chords": -2.0, "low": -3.0, "basses": 3.0, "horns": 2.0,
        "trombones": -2.0, "stabs": -1.0, "timpani": 0.0, "darbuka": -1.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.95 if name == 'climax' else 0.75}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: crooked_ascent_boss
title: Crooked Ascent - Klezmer/Bartok Boss Battle
description: >-
  A klezmer boss battle in a limping Balkan seven (2+2+3): the solo clarinet
  sobs a freygish tune over a string oom-pa, darbuka and timpani; the oboe
  takes it up, the violins run a bridge in D with a raised fourth, the tune's
  first bar climbs A, B flat, C, D onto a brass-led tutti, and the cue sinks
  back to the groove and the clarinet's lament, which loops. A freygish,
  quarter = 150. Generated by dev/compose_crooked_ascent_boss.py: edit that,
  not this file.
notes:
  - 'Form: groove 1-8, a 9-16, a2 17-24, b 25-32, climb 33-40, climax 41-48, tail 49-56; the tail is the groove with the lament, so the loop runs inside the oom-pa.'
  - 'Every melody here is original. The first version is scores/archive/crooked_ascent_boss_v1.music.yaml.'
  - 'Temporary boss music for Hunny Horror and Mode Collapse (docs/planning/game/bosses.md).'
seed: 1923
timebase: {{ppq: 960}}
meter: 7/8
tempo: {BPM}
key: A phrygian dominant
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 58, expression: 106, controls: {{1: 104}}, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: oboe, group: oboe, program: oboe, volume: 104, pan: 72, expression: 106, controls: {{1: 100}}, {sfz("vpo.oboe_solo_perf")}}}
  - {{name: violins, group: violins, program: string_ensemble_1, volume: 100, pan: 52, expression: 104, {sfz("strings.violins_1_staccato")}}}
  - {{name: chords, group: chords, program: string_ensemble_2, volume: 100, pan: 62, expression: 104, {sfz("strings.violins_2_staccato")}}}
  - {{name: low, group: low, program: cello, volume: 104, pan: 74, expression: 106, {sfz("strings.celli_staccato")}}}
  - {{name: basses, group: basses, program: contrabass, volume: 104, pan: 72, expression: 106, {sfz("strings.basses")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 100, pan: 62, expression: 104, {sfz("orchestra.horns_sustain")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 100, pan: 64, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: stabs, group: stabs, program: brass_section, volume: 100, pan: 66, expression: 104, {sfz("orchestra.trombones_staccato")}}}
  - {{name: timpani, group: timpani, program: timpani, volume: 104, pan: 60, expression: 106, {sfz("orchestra.timpani")}}}
  - {{name: darbuka, group: darbuka, is_drum: true, volume: 100, pan: 56, expression: 104, {vcsl("Membranophones/Struck Membranophones/Darbuka")}}}
parts:
{part("clarinet_part", "clarinet", clarinet)}
{part("oboe_part", "oboe", oboe)}
{part("violins_part", "violins", violins)}
{part("chords_part", "chords", chords)}
{part("low_part", "low", low)}
{part("basses_part", "basses", basses)}
{part("horns_part", "horns", horns)}
{part("trombones_part", "trombones", trombones)}
{part("stabs_part", "stabs", stabs)}
{part("timpani_part", "timpani", timpani)}
{part("darbuka_part", "darbuka", darbuka)}
processing:
  groups:
{chain("clarinet", 150, 0.16, 1.6)}
{chain("oboe", 180, 0.16, 1.6)}
{chain("violins", 180, 0.16, 1.4)}
{chain("chords", 160, 0.14, 1.4)}
{chain("low", 50, 0.12, 1.4)}
{chain("basses", 35, 0.1, 1.4)}
{chain("horns", 80, 0.18, 1.8)}
{chain("trombones", 60, 0.16, 1.8)}
{chain("stabs", 80, 0.14, 1.4)}
{chain("timpani", 35, 0.18, 1.8)}
{chain("darbuka", 60, 0.12, 1.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 10.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -4.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [chords, low, basses, timpani, darbuka, stabs, violins]
    tune: [clarinet, oboe, horns, trombones]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {float((END_BAR - 1) * BAR * 60 / BPM):.0f} s")
