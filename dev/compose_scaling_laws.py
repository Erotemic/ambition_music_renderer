"""Scaling Laws: Eureka, the Elemental Mine's ore yard and the boss stage. Writes its
MusicIR v3 score:

    python3 dev/compose_scaling_laws.py scores/active/scaling_laws.music.yaml

Additive minimalism made into a groove: a cell grows by notes, section by
section, so the music literally scales. The first version
(scores/archive/scaling_laws_v1.music.yaml, a General MIDI score) had the
idea and a terraced crescendo of wonder, but played its cell on GM saw,
calliope and voice leads, pinned to G while the chords moved to F, C and Am
(a B against every F). Jon gave it 4.0. Here the process is real
instruments: a marimba plays an eight-note ostinato in which rests become
notes (3, then 5, 7 and all 8), each note a step of the chord's own scale;
a piano follows it in canon an eighth behind; a clean guitar rounds it two
eighths behind at the top; and at the bloom the horns and strings carry a
long tune of their own over everything, reaching G5 once, on the
Mixolydian F chord's way home. Every melody is original.

120 BPM, 4/4. G Mixolydian. 40 bars, 1:20; the whole file loops.
  seed     1-4    the cell's three notes, the bass pedal, the pad
  grow_1   5-12   five notes; hats and rim; the vibraphone's bells
  grow_2  13-20   seven notes; the piano canon; the full kit, the bass in eighths
  grow_3  21-28   all eight; the guitar round; the strings
  bloom   29-36   the long tune in horns and strings over everything
  settle  37-40   five notes again, back to the seed
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 120
OUT = Path(sys.argv[1])
rng = random.Random(2026062011)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
KICK, STICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, FLOOR = 36, 37, 38, 42, 46, 49, 51, 41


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
        self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return F(4 * (n - 1))


FORM = [("seed", 1, 5), ("grow_1", 5, 13), ("grow_2", 13, 21), ("grow_3", 21, 29), ("bloom", 29, 37),
        ("settle", 37, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
HARMONY = {"seed": ["G", "G", "F", "C"], "grow_1": ["G", "F", "C", "G", "Am", "C", "D", "G"],
           "grow_2": ["G", "C", "D", "G", "F", "C", "G", "D"], "grow_3": ["G", "F", "C", "D", "Em", "C", "G", "D"],
           "bloom": ["G", "C", "D", "G", "Em", "C", "F", "G"], "settle": ["G", "G", "F", "C"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"G": ("G", "B", "D"), "F": ("F", "A", "C"), "C": ("C", "E", "G"), "Am": ("A", "C", "E"),
         "D": ("D", "F#", "A"), "Em": ("E", "G", "B")}
MIXO = {NOTE[n] for n in ("G", "A", "B", "C", "D", "E", "F")}
#: Each chord steps through G Mixolydian, except D, whose F# takes the place of F.
SCALE = {c: MIXO for c in CHORD} | {"D": MIXO - {NOTE["F"]} | {NOTE["F#"]}}
#: The cell, as scale steps from the chord's root on each eighth of the bar: up to the octave and back
#: through the sixth; a minor chord turns on its seventh instead, clear of the flat sixth.
CELL = {"major": [0, 2, 4, 5, 7, 5, 4, 2], "minor": [0, 2, 4, 6, 7, 6, 4, 2]}
#: Which eighths of the cell sound in each section: the additive process.
MASK = {"seed": {0, 1, 2}, "grow_1": {0, 1, 2, 3, 4}, "grow_2": {0, 1, 2, 3, 4, 5, 6}, "grow_3": set(range(8)),
        "bloom": set(range(8)), "settle": {0, 1, 2, 3, 4}}
#: The bloom's long tune, two notes a bar at most. (beat, length, note)
BLOOM = [
    [(0, 4, "D5")], [(0, 2, "E5"), (2, 2, "G5")], [(0, 4, "F#5")], [(0, 2, "G5"), (2, 2, "D5")],
    [(0, 3, "E5"), (3, 1, "B4")], [(0, 2, "C5"), (2, 2, "E5")], [(0, 2, "F5"), (2, 2, "A5")], [(0, 4, "G5")],
]

marimba = Clip(0.002, 4, midi("C3"), midi("C7"))
piano = Clip(0.003, 3, midi("A0"), midi("C8"))
guitar = Clip(0.002, 3, midi("E3"), midi("A5"))
vibes = Clip(0.0, 2, midi("F3"), midi("F6"))
horns = Clip(0.004, 3, midi("F2"), midi("F5"))
strings = Clip(0.004, 2, midi("C2"), midi("C7"))
bass = Clip(0.002, 3, midi("E1"), midi("A3"))
kit = Clip(0.002, 4, 35, 59)


def step(pitch: int, steps: int, chord: str) -> int:
    scale = SCALE[chord]
    while steps > 0:
        pitch += 1
        while pitch % 12 not in scale:
            pitch += 1
        steps -= 1
    return pitch


def root_near(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    last_bar = any(b == n + 1 for _, _, b in FORM)
    root = root_near(chord, "E4")
    cell = [step(root, s, chord) for s in CELL["minor" if chord.endswith("m") else "major"]]
    mask = MASK[section]
    # The engine: the marimba's cell, its rests filling in section by section.
    for i, key in enumerate(cell):
        if i in mask:
            marimba.note(t + F(i, 2), F(2, 5), key, 82 + (10 if i % 4 == 0 else 0))
    # The canon: the piano an octave down, an eighth behind; the guitar two eighths behind, at the top.
    if section in ("grow_2", "grow_3", "bloom"):
        for i, key in enumerate(cell):
            if i in mask and i + 1 < 8:  # the canon stays inside the bar, on its own chord
                at = t + F(i + 1, 2)
                piano.note(at, F(2, 5), key - 12, 66 + (6 if i % 4 == 0 else 0))
    if section in ("grow_3", "bloom"):
        for i, key in enumerate(cell[:6]):
            at = t + F(i + 2, 2)
            guitar.note(at, F(2, 5), key - 12 if key - 12 >= midi("E3") else key, 74)
    # The bells: the vibraphone on the chord's fifth at the head of each two bars.
    if section != "seed" and k % 2 == 0:
        vibes.note(t, F(3), tones(chord, midi("A5"), midi("E6"))[0], 70)
    # The pad and the strings: held chords, higher and fuller as it grows.
    if section in ("seed", "grow_1", "grow_2", "settle"):
        strings.note(t, F(39, 10), tones(chord, midi("G3"), midi("D5"))[:3], 54 if section != "grow_2" else 60)
    else:
        strings.note(t, F(39, 10), tones(chord, midi("D4"), midi("A5"))[:4], 64)
    # The bloom's tune: horns doubled by the strings an octave up.
    if section == "bloom":
        for beat, length, name in BLOOM[k]:
            horns.note(t + beat, F(length) * F(19, 20), midi(name) - 12, 92)
            strings.note(t + beat, F(length) * F(19, 20), midi(name), 76)
    # The bass: a pedal at the seed, quarters while it grows, eighths once the kit is in.
    r = root_near(chord, "E1")
    if r < midi("G1"):
        r += 12
    if section in ("seed", "settle"):
        bass.note(t, F(39, 10), r, 86)
    elif section == "grow_1":
        for beat in range(4):
            bass.note(t + beat, F(9, 10), r if beat != 2 else r + 7, 90)
    else:
        for i in range(8):
            bass.note(t + F(i, 2), F(2, 5), r + (12 if i in (3, 6) else 0), 96 if i in (0, 4) else 84)
    # The kit: hats and rim while it grows; then the drive.
    if section == "seed":
        continue
    if section in ("grow_1", "settle"):
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), HAT, 64 if i % 2 == 0 else 46)
        for beat in (1, 3):
            kit.note(t + beat, F(1, 2), STICK, 74)
        kit.note(t, F(1, 2), KICK, 88)
    else:
        for at in (0, F(3, 2), 2, F(7, 2) if k % 2 else 3):
            kit.note(t + at, F(1, 2), KICK, 104 if at == 0 else 92)
        for beat in (1, 3):
            kit.note(t + beat, F(1, 2), SNARE, 98)
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), RIDE if section == "bloom" else HAT, 72 if i % 2 == 0 else 54)
        if k == 0:
            kit.note(t, F(2), CRASH, 100)
    if last_bar and section not in ("settle",):
        for j in range(4):
            kit.note(t + 3 + F(j, 4), F(1, 4), SNARE if j < 2 else FLOOR, 80 + 6 * j)

for clip in (marimba, piano, guitar, vibes, horns, strings, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
BABY_BLUE = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz'}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"marimba": 14.0, "piano": 5.0, "guitar": 5.0, "vibes": 0.0, "horns": 2.0, "strings": 1.0, "bass": -2.0,
        "kit": -2.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


GUITAR_CHAIN = f"""    guitar:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.3, Tone: 0.56, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 160}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 5.0, release_ms: 90.0, makeup_db: 2.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 375, feedback: 0.25, mix: 0.2}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 2.0}}
        - {{processor: gain, gain_db: {GAIN["guitar"]}}}
        - {{processor: balance, position: 0.25}}"""

form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: 0.7, loopable: true, role: '{name}'}}"
    for (name, a, b), e in zip(FORM, (0.5, 0.65, 0.75, 0.85, 0.95, 0.6)))

score = f"""schema: ambition.musicir.v3
id: scaling_laws
title: Scaling Laws
description: >-
  Additive minimalism as a groove, in G Mixolydian at 120 BPM: a marimba's
  eight-note cell fills its rests section by section (3, 5, 7, 8 notes), a
  piano follows in canon an eighth behind, a clean guitar rounds it at the
  top, and at the bloom horns and strings carry a long tune to G5 over a
  kit and bass. Generated by dev/compose_scaling_laws.py: edit that, not
  this file.
notes:
  - 'Form: seed 1-4, grow_1 5-12, grow_2 13-20, grow_3 21-28, bloom 29-36, settle 37-40; the whole file loops.'
  - 'Every melody is original.'
seed: 2026062011
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: G mixolydian
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: marimba, group: marimba, program: marimba, volume: 104, pan: 40, expression: 108, {glob("**/VSCO-2-CE-SFZ/Marimba.sfz")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 76, expression: 104, {sfz("freepats.salamander_grand")}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 100, pan: 90, expression: 106, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 96, pan: 84, expression: 100, {glob("**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 104, pan: 52, expression: 108, {sfz("orchestra.horns_sustain")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 64, expression: 104, {sfz("vpo.strings")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 114, {BABY_BLUE}}}
  - {{name: kit, group: kit, is_drum: true, volume: 114, pan: 64, expression: 112, {sfz("drums.muldjord")}}}
parts:
{part("marimba_part", "marimba", marimba)}
{part("piano_part", "piano", piano)}
{part("guitar_part", "guitar", guitar)}
{part("vibes_part", "vibes", vibes)}
{part("horns_part", "horns", horns)}
{part("strings_part", "strings", strings)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("marimba", 120, 0.2, 1.8, 7000, -0.1)}
{chain("piano", 80, 0.2, 1.8, 6000, 0.15)}
{GUITAR_CHAIN}
{chain("vibes", 200, 0.3, 2.4, 7000, 0.4)}
{chain("horns", 80, 0.26, 2.4, 0, -0.1)}
{chain("strings", 50, 0.3, 2.6, 7000)}
{chain("bass", 35, 0.05, 1.0, 3500)}
{chain("kit", 30, 0.12, 1.4, 11000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 12.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [marimba, piano, bass, kit, strings]
    tune: [guitar, horns, vibes]
  sections:
    - {{id: scale, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
