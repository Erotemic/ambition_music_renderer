"""Between the Rivers: the History dimension's floor of the Fertile Crescent
and the Mediterranean. Writes its MusicIR v3 score:

    python3 dev/compose_history_crescent_between_the_rivers.py scores/active/history_crescent_between_the_rivers.music.yaml

The floor runs from the Levant and the first farmers to Uruk (the first
cities and the first writing) and the Classical Shore. Jon on the first
version (5.5): "Too self-serious, common history dimension problem.
Foreboding." It was a slow D Dorian piece with a lyre, an oboe, a drone
and a temple choir.

This version is Arabic disco-funk, the dance music of Cairo and Beirut
records in the seventies: a darbuka playing the maqsum rhythm with a kit
and claps under it, a tambourine, a funk bass, a harp in the role of the
Lyre of Ur playing a bright ostinato, a string section with the tune in
unison and octaves, and a saxello (a straight soprano saxophone, nasal
like a mizmar) on the chorus. The tunes are in D major; the bridge turns
to D minor and the Hijaz colour of its dominant (A Bb C# D) for eight bars
and comes back to the light.
Every melody is original.

118 BPM, 4/4. D major. 64 bars, about 2:10. The darbuka, the bass and the
lyre run the whole file, so the loop point is a chorus landing on the
groove, exactly as at bar 49.
  groove    1-8    the lyre ostinato over the maqsum, bass and kit
  verse     9-16   the string section's tune
  chorus   17-24   the saxello's tune, the strings an octave under
  hijaz    25-32   D minor and the Hijaz on A: the saxello in the mode,
                   the kit in half time, the darbuka busier
  verse2   33-40   the tune on the saxello, the strings under it
  chorus2  41-48   the chorus
  groove2  49-56   the lyre, the strings answering in short phrases
  chorus3  57-64   the chorus, into the groove at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 118
OUT = Path(sys.argv[1])
rng = random.Random(3200)  # about when Uruk began to write

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 42, 46, 49, 51
#: VCSL Darbuka: 60 doum, 61-62 tek, 63-64 slap. VCSL Tambourine 1: 60 hit, 62 shake. VCSL Claps: 60.
DOUM, TEK, TEK2, SLAP = 60, 61, 62, 63
TAMB_HIT, TAMB_SHAKE = 60, 62
CLAP = 60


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
    return F((n - 1) * 4)


FORM = [("groove", 1, 9), ("verse", 9, 17), ("chorus", 17, 25), ("hijaz", 25, 33), ("verse2", 33, 41),
        ("chorus2", 41, 49), ("groove2", 49, 57), ("chorus3", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

GROOVE_PROG = ["D", "D", "G", "A"] * 2
VERSE_PROG = ["D", "G", "A", "D", "D", "G", "Em", "A"]
CHORUS_PROG = ["G", "A", "D", "Bm", "G", "A", "D", "D"]
HIJAZ_PROG = ["Dm", "Gm", "A", "A", "Dm", "Gm", "Bb", "A"]
PROG = GROOVE_PROG + VERSE_PROG + CHORUS_PROG + HIJAZ_PROG + VERSE_PROG + CHORUS_PROG + GROOVE_PROG + CHORUS_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"D": ["D", "F#", "A"], "G": ["G", "B", "D"], "A": ["A", "C#", "E"], "Em": ["E", "G", "B"],
         "Bm": ["B", "D", "F#"], "Dm": ["D", "F", "A"], "Gm": ["G", "Bb", "D"], "Bb": ["Bb", "D", "F"]}


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    name = CHORD[chord][0]
    pitch = midi(f"{name}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


# ---- Tunes -------------------------------------------------------------------------------------------------
VERSE = [
    [(0, 0.5, "F#5"), (0.5, 0.5, "E5"), (1, 1, "D5"), (2, 0.5, "A4"), (2.5, 0.5, "B4"), (3, 1, "D5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "B4"), (1, 1, "G4"), (2, 1, "B4"), (3, 0.5, "D5"), (3.5, 0.5, "G5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "C#5"), (2, 0.5, "E5"), (2.5, 0.5, "G5"), (3, 1, "E5")],
    [(0, 2, "D5"), (2, 1, "A4"), (3, 1, "D5")],
    [(0, 0.5, "F#5"), (0.5, 0.5, "G5"), (1, 1, "A5"), (2, 0.5, "F#5"), (2.5, 0.5, "G5"), (3, 1, "A5")],
    [(0, 1, "B5"), (1, 0.5, "A5"), (1.5, 0.5, "G5"), (2, 1, "D5"), (3, 1, "B4")],
    [(0, 0.75, "G5"), (0.75, 0.25, "F#5"), (1, 1, "E5"), (2, 1, "B4"), (3, 1, "E5")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "E5"), (2, 2, "A5")],
]
CHORUS = [
    [(0, 0.5, "D5"), (0.5, 1, "G5"), (1.5, 0.5, "A5"), (2, 1, "B5"), (3, 1, "A5")],
    [(0, 0.5, "E5"), (0.5, 1, "A5"), (1.5, 0.5, "G5"), (2, 1, "E5"), (3, 1, "C#5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 1, "D5"), (3, 1, "A4")],
    [(0, 0.5, "B4"), (0.5, 1, "D5"), (1.5, 0.5, "E5"), (2, 2, "F#5")],
    [(0, 0.5, "D5"), (0.5, 1, "G5"), (1.5, 0.5, "A5"), (2, 1, "B5"), (3, 1, "A5")],
    [(0, 0.5, "E5"), (0.5, 1, "A5"), (1.5, 0.5, "B5"), (2, 1, "C#6"), (3, 1, "A5")],
    [(0, 1.5, "D6"), (1.5, 0.5, "C#6"), (2, 1, "A5"), (3, 1, "F#5")],
    [(0, 1, "E5"), (1, 3, "D5")],
]
HIJAZ = [
    [(0, 1, "D5"), (1, 0.5, "E5"), (1.5, 0.5, "F5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "A4")],
    [(0, 0.5, "Bb4"), (0.5, 0.5, "D5"), (1, 1.5, "G5"), (2.5, 0.5, "F5"), (3, 0.5, "D5"), (3.5, 0.5, "Bb4")],
    [(0, 0.5, "A4"), (0.5, 0.5, "Bb4"), (1, 0.5, "C#5"), (1.5, 0.5, "D5"), (2, 1, "E5"), (3, 0.5, "F5"),
     (3.5, 0.5, "E5")],
    [(0, 0.5, "C#5"), (0.5, 0.5, "Bb4"), (1, 3, "A4")],
    [(0, 1, "F5"), (1, 0.5, "G5"), (1.5, 0.5, "A5"), (2, 0.5, "G5"), (2.5, 0.5, "F5"), (3, 1, "D5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "F5"), (2, 1, "D5"), (3, 1, "Bb4")],
    [(0, 0.5, "D5"), (0.5, 0.5, "F5"), (1, 1, "Bb5"), (2, 0.5, "A5"), (2.5, 0.5, "G5"), (3, 1, "F5")],
    [(0, 0.5, "E5"), (0.5, 0.5, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "C#5"), (2, 0.5, "Bb4"), (2.5, 0.5, "C#5"),
     (3, 1, "A4")],
]
#: The strings' answers in the second groove: two-bar phrases in the bars the lyre leaves open.
ANSWERS = {50: [(2, 0.5, "A5"), (2.5, 0.5, "F#5"), (3, 0.5, "E5"), (3.5, 0.5, "D5")],
           52: [(2, 0.5, "B5"), (2.5, 0.5, "A5"), (3, 0.5, "G5"), (3.5, 0.5, "E5")],
           54: [(2, 0.5, "A5"), (2.5, 0.5, "B5"), (3, 0.5, "A5"), (3.5, 0.5, "F#5")],
           56: [(2, 0.5, "G5"), (2.5, 0.5, "A5"), (3, 0.5, "C#6"), (3.5, 0.5, "E5")]}

strings = Clip(0.004, 3, midi("G3"), midi("D6"))
sax = Clip(0.003, 3, 58, 89)            # VCSL Saxello: Bb3 to F6
lyre = Clip(0.002, 3, 28, 102)          # concert harp, in the role of the Lyre of Ur
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
kit = Clip(0.002, 4)
darbuka = Clip(0.004, 4, 60, 64)
tamb = Clip(0.004, 4, 60, 62)
claps = Clip(0.005, 4, 60, 61)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * legato,
                      midi(name) + shift, vel + (6 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int):
    """A second part under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord))
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * F(9, 10),
                      under, vel + (6 if pos == 0 else 0))


play(VERSE, 9, strings, 92)
play(VERSE, 9, strings, 84, -12)
play(VERSE, 33, sax, 94)
harmony_under(VERSE, 33, strings, 82)
for first in (17, 41, 57):
    play(CHORUS, first, sax, 96)
    play(CHORUS, first, strings, 84, -12)
play(HIJAZ, 25, sax, 96)
for n, bar in ANSWERS.items():
    play([bar], n, strings, 90)

# ---- The lyre: an ostinato of chord tones in eighths, every bar ---------------------------------------------
def clear_of_tune(at, dur, pitch: int) -> bool:
    """Whether a lyre note stays clear of every tune note a step or half step away sounding with it."""
    sounding = {m % 12 for clip in (strings, sax) for t, d, ms, _ in clip.events if t < at + dur and at < t + d
                for m in ms}
    return not any((pitch - m) % 12 in (1, 2, 10, 11) for m in sounding)


for n in range(1, END_BAR):
    chord = PROG[n - 1]
    r = midi(f"{CHORD[chord][0]}3")
    if r < midi("A2"):
        r += 12
    third = 3 if chord.endswith("m") else 4
    steps = (0, 7, 12, 12 + third, 19, 12 + third, 12, 7)
    soft = SECTION[n] in ("verse", "verse2", "chorus", "chorus2", "chorus3")
    for k, step in enumerate(steps):
        if clear_of_tune(T(n) + F(k, 2), F(1, 2), r + step):
            lyre.note(T(n) + F(k, 2), F(1, 2), r + step, (70 if soft else 80) + (8 if k in (0, 4) else 0))

# ---- Bass: funk octaves --------------------------------------------------------------------------------
FUNK = [(0, 0.75, 0, 100), (0.75, 0.25, 12, 80), (1.5, 0.5, 0, 90), (2, 0.5, 7, 88), (2.75, 0.25, 12, 80),
        (3, 0.5, 0, 90), (3.5, 0.5, 7, 84)]
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    r = root(chord)
    if SECTION[n] == "hijaz":
        for pos, dur, step, vel in ((0, 1.5, 0, 100), (1.5, 0.5, 12, 84), (2, 1.5, 7, 92), (3.5, 0.5, 12, 82)):
            bass.note(t + F(pos), F(dur) * F(9, 10), r + step, vel)
        continue
    for pos, dur, step, vel in FUNK:
        bass.note(t + F(pos), F(dur) * F(9, 10), r + step, vel)

# ---- The maqsum, the kit, the tambourine and the claps --------------------------------------------------
#: Maqsum: doum, tek, -, tek, doum, -, tek, - in eighths.
MAQSUM = [(0, DOUM, 100), (0.5, TEK, 82), (1.5, TEK, 86), (2, DOUM, 96), (3, TEK, 86)]
FILL = [(3, TEK), (3.25, TEK2), (3.5, SLAP), (3.75, TEK)]
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    hijaz = section == "hijaz"
    for pos, key, vel in MAQSUM:
        darbuka.note(t + F(pos), F(1, 4), key, vel)
    if hijaz or n % 2 == 0:
        for pos, key in FILL if hijaz or n % 4 == 0 else FILL[2:]:
            darbuka.note(t + F(pos), F(1, 8), key, 72 + int(pos * 4))
    for k in range(8):
        tamb.note(t + F(k, 2), F(1, 4), TAMB_HIT if k % 2 else TAMB_SHAKE, 76 if k % 2 else 60)
    loud = 90 if section.startswith("chorus") else 84
    first_of_section = any(n == a for _, a, _ in FORM)
    if first_of_section:
        kit.note(t, F(2), CRASH, loud + 20)
    if hijaz:
        kit.note(t, F(1, 8), KICK, loud + 10)
        kit.note(t + 2, F(1, 8), SNARE, loud + 10)
        claps.note(t + 2, F(1, 4), CLAP, 90)
        for k in range(4):
            kit.note(t + k, F(1, 8), RIDE, loud - 14)
        continue
    for pos in (0, 2, 2.5):
        kit.note(t + F(pos), F(1, 8), KICK, loud + (12 if pos != 2.5 else 0))
    for beat in (1, 3):
        kit.note(t + beat, F(1, 8), SNARE, loud + 8)
        claps.note(t + beat, F(1, 4), CLAP, 88)
    for k in range(8):
        if first_of_section and k == 0:
            continue
        kit.note(t + F(k, 2), F(1, 8), OPEN_HAT if k == 7 else HAT, loud - (16 if k % 2 else 6))

for clip in (strings, sax, lyre, bass, kit, darbuka, tamb, claps):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


STRUCK = "Idiophones/Struck Idiophones"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"strings": 8.0, "sax": 0.5, "lyre": 6.0, "bass": 6.0, "kit": 4.0, "darbuka": 6.0, "tamb": 4.0, "claps": 9.0}
ENERGY = {"groove": 0.75, "verse": 0.8, "chorus": 0.9, "hijaz": 0.7, "verse2": 0.8, "chorus2": 0.95, "groove2": 0.8,
          "chorus3": 0.9}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


SOFT_TOP = "        - {processor: lowpass, cutoff_hz: 7500}\n"
PERC_COMP = "        - {processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 2.0, release_ms: 80.0, makeup_db: 0.0, knee_db: 4.0}\n"

score = f"""schema: ambition.musicir.v3
id: history_crescent_between_the_rivers
title: Between the Rivers
description: >-
  The History dimension's floor of the Fertile Crescent and the Classical
  Shore: Arabic disco-funk. A darbuka on the maqsum rhythm over a kit and
  claps, a tambourine, a funk bass, a harp as the Lyre of Ur playing a bright
  ostinato, a string section with the tune in unison and octaves, and a
  saxello on the chorus. D major, with eight bars of D minor and the Hijaz on
  A in the middle. 118 BPM. Generated by
  dev/compose_history_crescent_between_the_rivers.py: edit that, not this file.
notes:
  - 'Jon, 2026-11-03: "I also think we will want new music for different locations in the history dimension." This cue plays on the Fertile Crescent floor.'
  - 'Form: groove 1-8, verse 9-16, chorus 17-24, hijaz 25-32, verse2 33-40, chorus2 41-48, groove2 49-56, chorus3 57-64; bar 64 lands on the groove as bar 48 does.'
  - 'Every melody is original. The first version (slow D Dorian with a lyre, an oboe and a choir) is scores/archive/history_crescent_between_the_rivers_v1.music.yaml.'
seed: 3200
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
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 104, pan: 70, expression: 108, {sfz("strings.violins_1")}}}
  - {{name: sax, group: sax, program: soprano_sax, volume: 104, pan: 56, expression: 108, {vcsl("Aerophones/Reed Aerophones/Saxello - Vibrato")}}}
  - {{name: lyre, group: lyre, program: orchestral_harp, volume: 104, pan: 40, expression: 108, {sfz("folk.harp")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: darbuka, group: darbuka, is_drum: true, volume: 106, pan: 76, expression: 108, {vcsl("Membranophones/Struck Membranophones/Darbuka")}}}
  - {{name: tamb, group: tamb, is_drum: true, volume: 96, pan: 30, expression: 100, {vcsl(STRUCK + "/Tambourine 1")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl(STRUCK + "/Claps")}}}
parts:
{part("strings_part", "strings", strings)}
{part("sax_part", "sax", sax)}
{part("lyre_part", "lyre", lyre)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("darbuka_part", "darbuka", darbuka)}
{part("tamb_part", "tamb", tamb)}
{part("claps_part", "claps", claps)}
processing:
  groups:
{chain("strings", 150, 0.18, 1.5, SOFT_TOP)}
{chain("sax", 150, 0.14, 1.3, SOFT_TOP)}
{chain("lyre", 80, 0.16, 1.4)}
{chain("bass", 35, 0, 0)}
{chain("kit", 30, 0.06, 0.8)}
{chain("darbuka", 60, 0.1, 0.9, PERC_COMP)}
{chain("tamb", 300, 0.1, 0.9, PERC_COMP)}
{chain("claps", 200, 0.14, 0.9, PERC_COMP)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -2.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [lyre, bass, kit, darbuka, tamb, claps]
    tune: [strings, sax]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
