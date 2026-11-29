"""Shareholder Ritual: a mass for quarterly growth, in waltz time. A tech-bro banger for the radio.
Writes its MusicIR v3 score:

    python3 dev/compose_shareholder_ritual.py scores/active/shareholder_ritual.music.yaml

The first version (3.0, "major polish") was a slow ritual waltz for a
boardroom cult on General MIDI: choir aahs, halo pad, music box, shakuhachi.
The idea was good and the cult needed a church. This one is a mass: a pipe
organ plays the waltz, a men's choir sings the Kyrie (have mercy, the market),
the women's choir and the violins bring the offering while a celesta
counts the dividends, and in the Gloria the numbers go up: D major, full
organ, timpani, the choirs together and the bells pealing. Then the quarter
ends and the ritual begins again in D minor, which is the loop. It is solemn
on purpose; the joke is that it is sincere. Every melody is original.

3/4 at 84 BPM, D minor (the Gloria in D major), 40 bars, about 1:26.
  procession  1-8    the organ waltz, the harp, the bell
  kyrie       9-16   the men's choir; celli under it
  offering   17-24   F major: the women's choir and violins; the celesta's coins
  gloria     25-32   D major: full organ, both choirs, timpani, the bells pealing
  recession  33-40   the organ waltz again, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 84
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1602)  # the year a company first sold shares to anyone who would buy them

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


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


FORM = [("procession", 1, 9), ("kyrie", 9, 17), ("offering", 17, 25), ("gloria", 25, 33), ("recession", 33, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

WALTZ = ["Dm", "Dm", "Gm", "Dm", "Bb", "Gm", "A7", "Dm"]
KYRIE = ["Dm", "A7", "Dm", "Gm", "Bb", "F", "A7", "Dm"]
OFFERING = ["F", "C7", "F", "Bb", "Gm", "C7", "F", "A7"]
GLORIA = ["D", "A7", "D", "G", "Bm", "Em", "A7", "D"]
PROG = WALTZ + KYRIE + OFFERING + GLORIA + WALTZ
CHORD = {"Dm": ["D", "F", "A"], "Gm": ["G", "Bb", "D"], "Bb": ["Bb", "D", "F"], "A7": ["A", "C#", "E", "G"],
         "F": ["F", "A", "C"], "C7": ["C", "E", "G", "Bb"], "D": ["D", "F#", "A"], "G": ["G", "B", "D"],
         "Bm": ["B", "D", "F#"], "Em": ["E", "G", "B"]}


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[name] - floor) % 12 for name in CHORD[chord])


def root(chord: str, low: str) -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name]
    return pitch + 12 if pitch < midi(low) else pitch


# ---- Chant (positions in beats; a bar is three) ----------------------------------------------------------
KYRIE_TUNE = [  # the men, inside their sampled range (G2-F#4)
    [(0, 2, "A3"), (2, 1, "D4")], [(0, 2, "C#4"), (2, 1, "E4")], [(0, 2, "F4"), (2, 1, "E4")], [(0, 2, "D4"), (2, 1, "Bb3")],
    [(0, 2, "D4"), (2, 1, "F4")], [(0, 2, "C4"), (2, 1, "A3")], [(0, 2, "E4"), (2, 1, "C#4")], [(0, 3, "D4")],
]
OFFERING_TUNE = [  # the women (G4-C6)
    [(0, 2, "A4"), (2, 1, "C5")], [(0, 2, "Bb4"), (2, 1, "G4")], [(0, 2, "A4"), (2, 1, "F5")], [(0, 2, "D5"), (2, 1, "Bb4")],
    [(0, 2, "Bb4"), (2, 1, "D5")], [(0, 2, "E5"), (2, 1, "G5")], [(0, 3, "F5")], [(0, 2, "E5"), (2, 1, "C#5")],
]
GLORIA_TUNE = [
    [(0, 2, "A4"), (2, 1, "D5")], [(0, 2, "C#5"), (2, 1, "E5")], [(0, 2, "F#5"), (2, 1, "A5")], [(0, 2, "B5"), (2, 1, "G5")],
    [(0, 2, "F#5"), (2, 1, "D5")], [(0, 2, "G5"), (2, 1, "E5")], [(0, 2, "E5"), (2, 1, "C#5")], [(0, 3, "D5")],
]

men = Clip(0.004, 3)
women = Clip(0.004, 3)
organ = Clip(0.0, 2)
full = Clip(0.0, 2)  # the loud organ, for the Gloria
pedal = Clip(0.0, 2)
harp = Clip(0.003, 4)
bells = Clip(0.002, 3)
celesta = Clip(0.003, 4)
celli = Clip(0.004, 3)
violins = Clip(0.004, 3)
timpani = Clip(0.002, 3)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(19, 20)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, name, vel + (6 if pos == 0 else 0), shift)


play(KYRIE_TUNE, 9, men, 90)
play(OFFERING_TUNE, 17, women, 88)
play(OFFERING_TUNE, 17, violins, 70, 12)
play(GLORIA_TUNE, 25, women, 100)
play(GLORIA_TUNE, 25, violins, 84, 12)
for k, chord in enumerate(GLORIA):  # the men hold the chord's root and fifth under the Gloria
    n = 25 + k
    r = root(chord, "D3")
    fifth = r + (NOTE[CHORD[chord][2]] - NOTE[CHORD[chord][0]]) % 12
    men.note(T(n), BAR - F(1, 8), [r if r <= midi("F#4") else r - 12, fifth if fifth <= midi("F#4") else fifth - 12], 88)
for k, chord in enumerate(KYRIE):  # the celli under the Kyrie: the chord's third, a bar each
    celli.note(T(9 + k), BAR - F(1, 8), close(chord, "D3")[1], 66)

# ---- The organ waltz, the harp, the bells, the coins -----------------------------------------------------
for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    chord = PROG[n - 1]
    loud = section == "gloria"
    pedal.note(t, F(2), root(chord, "D2"), 92 if loud else 80)
    manual = full if loud else organ
    for beat in (1, 2):
        manual.note(t + beat, F(4, 5), close(chord, "F3"), 84 if loud else 70)
    if loud:  # in the Gloria the organ also holds the chord high, the whole bar
        full.note(t, BAR - F(1, 8), close(chord, "A4"), 72)
        timpani.note(t, F(1), root(chord, "F2"), 100)
        timpani.note(t + 2, F(1, 2), root(chord, "F2"), 76)
    if section in ("procession", "recession", "offering"):
        tones = close(chord, "D4")
        line = tones + [tones[0] + 12, tones[1] + 12, tones[2] + 12]
        for i in range(6):  # each note rings to the bar line, never into the next chord
            harp.note(t + F(i, 2), min(F(3, 2), BAR - F(i, 2)), line[i], 66 + (8 if i == 0 else 0))
    if section in ("procession", "recession") and n % 4 == 1:
        bells.note(t, F(3), "D4", 88)
    if section == "offering":  # the celesta counts the dividends: high chord tones, an eighth each from beat two
        tones = close(chord, "A5")
        for i in range(4):
            celesta.note(t + 1 + F(i, 2), F(1, 3), tones[i % len(tones)] + (12 if i == 3 else 0), 64)
    if section == "gloria" and n in (25, 29):  # the peal: down the chord, a beat a bell, inside the bells' range
        tones = sorted((p for p in range(midi("C4"), midi("F5") + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}), reverse=True)
        for i, pitch in enumerate(tones[:3]):
            bells.note(t + i, BAR - i, pitch, 94 - 4 * i)
    if section == "gloria" and n == 32:
        bells.note(t, F(3), ["D4", "A4", "D5"], 96)

for clip in (men, women, organ, full, pedal, harp, bells, celesta, celli, violins, timpani):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"men": 4.0, "women": 1.0, "organ": -4.0, "full": -3.0, "pedal": -8.0, "harp": 2.0, "bells": 8.0, "celesta": 6.0,
        "celli": 2.0, "violins": 0.0, "timpani": 0.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.95 if name == 'gloria' else 0.55}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: shareholder_ritual
title: Shareholder Ritual
description: >-
  A mass for quarterly growth in waltz time: a pipe organ waltz, a men's
  choir Kyrie, an offering from the women's choir and violins while a
  celesta counts the dividends, and a Gloria in D major where the numbers go
  up (full organ, timpani, bells). Then the quarter ends and the ritual
  begins again in D minor, which loops. 3/4, 84 BPM. Generated by
  dev/compose_shareholder_ritual.py: edit that, not this file.
notes:
  - 'Form: procession 1-8, kyrie 9-16, offering 17-24 (F major), gloria 25-32 (D major), recession 33-40; the recession is the procession, so the loop runs inside the organ waltz.'
  - 'Every melody here is original. The first version is scores/archive/shareholder_ritual_v1.music.yaml.'
seed: 1602
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: D minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: men, group: men, program: choir_aahs, volume: 100, pan: 54, expression: 104, {sfz("vpo.choir_male")}}}
  - {{name: women, group: women, program: choir_aahs, volume: 100, pan: 74, expression: 104, {sfz("vpo.choir")}}}
  - {{name: organ, group: organ, program: church_organ, volume: 100, pan: 60, expression: 104, {vcsl("Aerophones/Edge-blown Aerophones/Pipe Organ - Quiet")}}}
  - {{name: full, group: full, program: church_organ, volume: 100, pan: 60, expression: 104, {vcsl("Aerophones/Edge-blown Aerophones/Pipe Organ - Loud")}}}
  - {{name: pedal, group: pedal, program: church_organ, volume: 100, pan: 64, expression: 104, {vcsl("Aerophones/Edge-blown Aerophones/Pipe Organ - Quiet Pedal")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 64, expression: 104, {vcsl("Chordophones/Composite Chordophones/Concert Harp")}}}
  - {{name: bells, group: bells, program: tubular_bells, volume: 100, pan: 70, expression: 104, {vcsl("Idiophones/Struck Idiophones/Tubular Bells 1")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 100, pan: 64, expression: 104, {sfz("celeste")}}}
  - {{name: celli, group: celli, program: cello, volume: 100, pan: 60, expression: 104, {sfz("strings.celli")}}}
  - {{name: violins, group: violins, program: string_ensemble_1, volume: 100, pan: 56, expression: 104, {sfz("strings.violins_1")}}}
  - {{name: timpani, group: timpani, program: timpani, volume: 104, pan: 58, expression: 106, {sfz("orchestra.timpani")}}}
parts:
{part("men_part", "men", men)}
{part("women_part", "women", women)}
{part("organ_part", "organ", organ)}
{part("full_part", "full", full)}
{part("pedal_part", "pedal", pedal)}
{part("harp_part", "harp", harp)}
{part("bells_part", "bells", bells)}
{part("celesta_part", "celesta", celesta)}
{part("celli_part", "celli", celli)}
{part("violins_part", "violins", violins)}
{part("timpani_part", "timpani", timpani)}
processing:
  groups:
{chain("men", 70, 0.3, 2.6)}
{chain("women", 150, 0.3, 2.6)}
{chain("organ", 60, 0.3, 2.8)}
{chain("full", 60, 0.3, 2.8)}
{chain("pedal", 30, 0.26, 2.8)}
{chain("harp", 80, 0.24, 2.2)}
{chain("bells", 150, 0.3, 3.0)}
{chain("celesta", 300, 0.26, 2.2)}
{chain("celli", 50, 0.24, 2.4)}
{chain("violins", 180, 0.26, 2.4)}
{chain("timpani", 35, 0.26, 2.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -20.0, ratio: 2.0, attack_ms: 15.0, release_ms: 200.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [organ, full, pedal, harp, bells, celesta, celli, timpani]
    tune: [men, women, violins]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {float((END_BAR - 1) * BAR * 60 / BPM):.0f} s")
