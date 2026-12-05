"""Black Flag Jig: the Pirates Guild, as a contest. Writes its MusicIR v3 score:

    python3 dev/compose_pirates_guild_black_flag_jig.py scores/active/pirates_guild_black_flag_jig.music.yaml

The first version (scores/archive/pirates_guild_black_flag_jig_v1.music.yaml,
a General MIDI loop) was a swaggering 6/8 shanty-jig; Jon gave it 5.8: "Hey
its a pirate jig. It does its job. Nothing inspiring though." This one is
a tavern contest: the fiddle challenges the room with a jig in D minor,
and every round the guild plays it again, faster, with one more of them
joining in: the banjo and the bass, then the squeezebox and the claps,
then the whistle on top, with the bosun's tune in F between rounds and the
whole crew shouting. It starts at a dotted quarter of 92 and ends at 144,
where nobody can keep up: the band falls down a chromatic run, the tempo
staggers, someone hiccups, and the fiddle draws its bow to start again.

6/8, D minor. 62 bars, about 1:10; the whole file loops.
  challenge  1-4    the fiddle's long notes, a stamp, a shout          92
  round1     5-12   the jig, fiddle and stamping feet                  92
  round2    13-20   the banjo and the bass join                        98
  bosun1    21-28   the bosun's tune in F, the crew shouting          104
  round3    29-36   the squeezebox a third under, claps               110
  round4    37-44   the frame drum doubles the feet                   117
  bosun2    45-52   the bosun's tune, everyone                        125
  round5    53-60   the whistle on top, faster and faster         131-144
  collapse  61-62   down the chromatic stairs, a hiccup         144 to 66
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BEATS = 3  # quarter notes in a 6/8 bar
OUT = Path(sys.argv[1])
rng = random.Random(2026120508)
E = F(1, 2)  # an eighth

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
BOOM = 60
CLAP, CLAP_2 = 60, 61
FRAME, FRAME_RIM = 60, 63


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


FORM = [("challenge", 1, 5), ("round1", 5, 13), ("round2", 13, 21), ("bosun1", 21, 29), ("round3", 29, 37),
        ("round4", 37, 45), ("bosun2", 45, 53), ("round5", 53, 61), ("collapse", 61, 63)]
END_BAR = 63
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
#: Quarter-note tempo of each section (a dotted quarter is two thirds of it).
TEMPO = {"challenge": 138, "round1": 138, "round2": 147, "bosun1": 156, "round3": 165, "round4": 176,
         "bosun2": 188, "round5": 196, "collapse": 216}
JIG_CH = ["Dm", "C", "Bb", "A7", "Dm", "Gm", "A7", "Dm"]
BOSUN_CH = ["F", "C", "Bb", "A7", "F", "C", "Gm", "A7"]
HARMONY = {"challenge": ["Dm", "Dm", "Gm", "A7"], "bosun1": BOSUN_CH, "bosun2": BOSUN_CH, "collapse": ["A7", "Dm"]}
for name in ("round1", "round2", "round3", "round4", "round5"):
    HARMONY[name] = JIG_CH
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ("D", "F", "A"), "C": ("C", "E", "G"), "Bb": ("Bb", "D", "F"), "A7": ("A", "C#", "E", "G"),
         "Gm": ("G", "Bb", "D"), "F": ("F", "A", "C")}

#: The jig (eight bars), all eighths and dotted quarters. (beat, beats, note)
JIG = [
    [(0, E, "A4"), (E, E, "D5"), (1, E, "D5"), (F(3, 2), E, "F5"), (2, E, "E5"), (F(5, 2), E, "D5")],
    [(0, E, "E5"), (E, E, "C5"), (1, E, "G4"), (F(3, 2), 1, "C5"), (F(5, 2), E, "E5")],
    [(0, E, "F5"), (E, E, "D5"), (1, E, "Bb4"), (F(3, 2), E, "D5"), (2, E, "F5"), (F(5, 2), E, "Bb5")],
    [(0, 1, "A5"), (1, E, "G5"), (F(3, 2), E, "E5"), (2, E, "C#5"), (F(5, 2), E, "A4")],
    [(0, E, "D5"), (E, E, "F5"), (1, E, "A5"), (F(3, 2), E, "D6"), (2, E, "A5"), (F(5, 2), E, "F5")],
    [(0, E, "G5"), (E, E, "Bb5"), (1, E, "G5"), (F(3, 2), E, "D5"), (2, E, "Bb4"), (F(5, 2), E, "G4")],
    [(0, E, "A4"), (E, E, "C#5"), (1, E, "E5"), (F(3, 2), E, "G5"), (2, E, "E5"), (F(5, 2), E, "C#5")],
    [(0, F(3, 2), "D5"), (F(3, 2), E, "F5"), (2, E, "E5"), (F(5, 2), E, "A4")],
]
#: The bosun's tune (eight bars) in F.
BOSUN = [
    [(0, 1, "A5"), (1, E, "F5"), (F(3, 2), 1, "C6"), (F(5, 2), E, "A5")],
    [(0, 1, "G5"), (1, E, "E5"), (F(3, 2), F(3, 2), "C5")],
    [(0, 1, "D5"), (1, E, "F5"), (F(3, 2), 1, "Bb5"), (F(5, 2), E, "A5")],
    [(0, F(3, 2), "A5"), (F(3, 2), F(3, 2), "E5")],
    [(0, 1, "C6"), (1, E, "A5"), (F(3, 2), 1, "F5"), (F(5, 2), E, "A5")],
    [(0, 1, "G5"), (1, E, "E5"), (F(3, 2), 1, "C5"), (F(5, 2), E, "E5")],
    [(0, 1, "D5"), (1, E, "G5"), (F(3, 2), 1, "Bb5"), (F(5, 2), E, "G5")],
    [(0, F(3, 2), "A5"), (F(3, 2), E, "G5"), (2, E, "E5"), (F(5, 2), E, "C#5")],
]

fiddle = Clip(0.003, 3, midi("G3"), midi("E7"))
squeeze = Clip(0.003, 3, midi("A2"), midi("C6"))
whistle = Clip(0.002, 3, midi("D5"), midi("C8"))
banjo = Clip(0.003, 4, midi("C3"), midi("C6"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
crew = Clip(0.004, 3, midi("C3"), midi("E4"))
feet = Clip(0.002, 4, 60, 60)
claps = Clip(0.004, 6, 60, 61)
frame = Clip(0.002, 5, 60, 65)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in notes:
        accent = 10 if F(beat) in (0, F(3, 2)) else 0
        clip.note(T(n) + beat, F(length) * legato, midi(name) + shift, vel + accent)


def under(key: int, chord: str) -> int:
    pcs = {NOTE[x] for x in CHORD[chord]}
    for gap in (3, 4, 5, 7, 8, 9):
        if (key - gap) % 12 in pcs:
            return key - gap
    return key - 12


SUNG: dict[int, set[int]] = {}


def sing(n: int, notes):
    for beat, length, name in notes:
        if length >= 1:
            SUNG.setdefault(n, set()).add(midi(name))


# ---- The tunes -------------------------------------------------------------------------------------
JOINED = {"round1": 1, "round2": 2, "bosun1": 2, "round3": 3, "round4": 4, "bosun2": 4, "round5": 5}
for name, a, b in FORM:
    if name == "challenge":  # the fiddle draws its bow: the jig's skeleton in long notes
        tune(fiddle, a, [(0, F(3, 2), "A4"), (F(3, 2), F(3, 2), "D5")], 84, legato=F(19, 20))
        tune(fiddle, a + 1, [(0, 3, "F5")], 88, legato=F(19, 20))
        tune(fiddle, a + 2, [(0, F(3, 2), "G5"), (F(3, 2), F(3, 2), "Bb5")], 90, legato=F(19, 20))
        tune(fiddle, a + 3, [(0, 2, "A5"), (2, E, "E5"), (F(5, 2), E, "A4")], 94)
        crew.note(T(a + 3) + F(3, 2), F(3, 4), [midi("A3"), midi("C#4"), midi("E4")], 108)
    joined = JOINED.get(name, 0)
    if name.startswith("round"):
        for k in range(8):
            line = JIG[k]
            tune(fiddle, a + k, line, 92 + 2 * joined)
            sing(a + k, line)
            if joined >= 3:
                for beat, length, nm in line:
                    squeeze.note(T(a + k) + beat, F(length) * F(9, 10), under(midi(nm), JIG_CH[k]) - 12, 80)
            if joined >= 5:
                tune(whistle, a + k, line, 82, 12)
    if name.startswith("bosun"):
        for k in range(8):
            line = BOSUN[k]
            tune(fiddle, a + k, line, 96)
            tune(squeeze, a + k, line, 84, -12)
            sing(a + k, line)
            if name == "bosun2":
                tune(whistle, a + k, line, 76, 12) if k >= 4 else None
            if k in (3, 7):  # the crew shouts on the four
                crew.note(T(a + k) + F(3, 2), F(3, 4), tones(BOSUN_CH[k], midi("A3"), midi("E4"))[:3], 112)
    if name == "collapse":
        # Down the chromatic stairs, everyone at once, losing the beat.
        for i in range(12):
            at = T(a) + i * F(1, 4)
            fiddle.note(at, F(1, 5), midi("A5") - i, 100 - 2 * i)
            squeeze.note(at, F(1, 5), midi("A4") - i, 88 - 2 * i)
        fiddle.note(T(a + 1), F(1, 2), midi("D4"), 96)
        bass.note(T(a + 1), F(1, 2), midi("D2"), 104)
        banjo.note(T(a + 1), F(1, 2), [midi("D3"), midi("A3"), midi("F4")], 92)
        feet.note(T(a + 1), F(1), BOOM, 110)
        whistle.note(T(a + 1) + F(3, 2), F(1, 8), midi("F6"), 76)  # hic

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    joined = JOINED.get(section, 0)
    if section == "collapse":
        continue
    # The feet: a stamp on each dotted beat, from the first round.
    if section != "challenge" or k in (1, 3):
        for beat in (0, F(3, 2)):
            feet.note(t + beat, F(1), BOOM, (100 if beat == 0 else 90) if section != "challenge" else 96)
    if joined >= 2:
        # The banjo: oom-chick on the offbeat eighths; the bass on the dotted beats, root and fifth.
        voicing = []
        for p in tones(chord, midi("G3"), midi("G4")):
            if p % 12 not in {q % 12 for q in voicing}:
                voicing.append(p)
        sung = SUNG.get(n, set())
        voicing = [p for p in voicing if all(abs(p - s) > 2 or p == s for s in sung)][:3]
        for i in (1, 2, 4, 5):
            banjo.note(t + i * E, E * F(3, 4), voicing, 80 if i in (1, 4) else 70)
        r = root_at(chord, "E1") + (12 if root_at(chord, "E1") < midi("G1") else 0)
        fifth = next(iter(tones(chord, r + 6, r + 8)), r + 7)
        bass.note(t, F(13, 10), r, 98)
        bass.note(t + F(3, 2), F(13, 10), fifth, 88)
    if joined >= 3:  # claps on the second dotted beat
        claps.note(t + F(3, 2) + F(1, 48), F(1, 2), CLAP if k % 2 == 0 else CLAP_2, 92)
    if joined >= 4:  # the frame drum doubles the feet and fills the eighths
        for i in range(6):
            frame.note(t + i * E, E * F(4, 5), FRAME if i in (0, 3) else FRAME_RIM, 96 if i in (0, 3) else 66)

ALL = {"fiddle": fiddle, "squeeze": squeeze, "whistle": whistle, "banjo": banjo, "bass": bass, "crew": crew,
       "feet": feet, "claps": claps, "frame": frame}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


SQUEEZE = glob("**/Weresax/Weresax/Programs/saxcordion.sfz")
CLAPS = glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Claps.sfz")
FRAME_SFZ = glob("**/VCSL-1.2.2-RC/Membranophones/Struck Membranophones/Frame Drum.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"fiddle": 20.0, "squeeze": -2.0, "whistle": 8.0, "banjo": 4.0, "bass": 2.0, "crew": 2.0, "feet": 0.0,
        "claps": 16.0, "frame": 20.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


CLAPS_CHAIN = f"""    claps:
      chain:
        - {{processor: highpass, cutoff_hz: 200}}
        - {{processor: compressor, threshold_db: -26.0, ratio: 6.0, attack_ms: 0.5, release_ms: 60.0, makeup_db: 0.0}}
        - {{processor: reverb, wet: 0.26, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["claps"]}}}"""

# The tempo: a step up across the last bar of every section, a long climb in round5, then the stagger.
events = []
for (name, a, b), (nxt, _, _) in zip(FORM, FORM[1:]):
    if name == "round5":
        events.append(f"    - {{from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, bpm: [{TEMPO[name]}, {TEMPO[nxt]}], curve: linear}}")
    elif TEMPO[nxt] != TEMPO[name]:
        events.append(f"    - {{from: {{bar: {b - 1}, beat: 1}}, to: {{bar: {b}, beat: 1}}, bpm: [{TEMPO[name]}, {TEMPO[nxt]}], curve: linear}}")
events.append(f"    - {{from: {{bar: {END_BAR - 2}, beat: 1}}, to: {{bar: {END_BAR}, beat: 1}}, bpm: [{TEMPO['collapse']}, 100], curve: linear}}")
tempo_events = "\n".join(events)

ENERGY = {"challenge": 0.35, "round1": 0.5, "round2": 0.6, "bosun1": 0.7, "round3": 0.75, "round4": 0.85,
          "bosun2": 0.9, "round5": 1.0, "collapse": 0.4}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: pirates_guild_black_flag_jig
title: Black Flag Jig
description: >-
  The Pirates Guild as a tavern contest: a jig in D minor, 6/8, that the
  guild plays again every round, faster and with one more player: fiddle and
  stamping feet, then banjo and bass, squeezebox and claps, the frame drum,
  the whistle on top, with the bosun's tune in F and the crew shouting in
  between. It climbs from a dotted quarter of 92 to 144, falls down a
  chromatic run, hiccups and starts again. Generated by
  dev/compose_pirates_guild_black_flag_jig.py: edit that, not this file.
notes:
  - 'Form: challenge 1-4, round1 5-12, round2 13-20, bosun1 21-28, round3 29-36, round4 37-44, bosun2 45-52, round5 53-60, collapse 61-62; the whole file loops.'
  - 'Every melody is original.'
seed: 2026120508
timebase: {{ppq: 960}}
meter: 6/8
tempo:
  bpm: {TEMPO["challenge"]}
  events:
{tempo_events}
key: D minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 104, pan: 78, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: squeeze, group: squeeze, program: accordion, volume: 100, pan: 46, expression: 104, controls: {{1: 120}}, {SQUEEZE}}}
  - {{name: whistle, group: whistle, program: piccolo, volume: 96, pan: 90, expression: 100, {sfz("vpo.piccolo_solo_perf")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 34, expression: 104, {sfz("folk.banjo")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 60, expression: 110, {sfz("bass.upright")}}}
  - {{name: crew, group: crew, program: choir_aahs, volume: 108, pan: 64, expression: 112, {sfz("vpo.choir_male")}}}
  - {{name: feet, group: feet, is_drum: true, volume: 108, pan: 64, expression: 110, {sfz("orchestra.bass_drum")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 56, expression: 104, {CLAPS}}}
  - {{name: frame, group: frame, is_drum: true, volume: 100, pan: 70, expression: 104, {FRAME_SFZ}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("fiddle", 200, 0.18, 1.5, 5500, 0.35)}
{chain("squeeze", 150, 0.16, 1.3, 6500, -0.2)}
{chain("whistle", 500, 0.22, 1.6, 9000, 0.5)}
{chain("banjo", 150, 0.14, 1.2, 7000, -0.4)}
{chain("bass", 35, 0.06, 1.0, 3500)}
{chain("crew", 120, 0.3, 2.0, 6000)}
{chain("feet", 25, 0.2, 1.4, 2500)}
{CLAPS_CHAIN}
{chain("frame", 60, 0.16, 1.2, 6000, 0.2)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -3.5}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.1, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [banjo, bass, feet, claps, frame]
    tune: [fiddle, squeeze, whistle, crew]
  sections:
    - {{id: contest, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars")
