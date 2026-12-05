"""The Monsoon Road: the South Asia floor of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_south_asia_monsoon_road.py scores/active/history_south_asia_monsoon_road.music.yaml

The floor runs from the Southern Route out of Africa, Mehrgarh and the Indus
cities to the muslin weavers of Dhaka, the Company Raj and Ekushey (the 1952
language movement). Jon on the first version (4.0): "Boring. Not even self
serious, just boring. I don't like the low string hold. It's got a bad game
fit." and "at 1:22 its so shrill!" It was a 7/4 drone with a flute.

This version is bhangra-disco, the dance music of the South Asian diaspora:
a dhol rhythm (a frame drum for the bass head, a darbuka for the treble)
over a four-on-the-floor kit with claps, disco octaves on the bass, a
tumbi-style riff on the plucked psaltery, the tune on a clean archtop guitar,
and a violin section that doubles the chorus and runs between
phrases the way film-song strings do. There is no held low string anywhere,
and the violins stay at or below B5 behind a low-pass.
Every melody is original.

104 BPM, 4/4, the eighths swung. D Mixolydian. 64 bars, about 2:28.
The dhol, the kit, the bass and the tumbi run the whole file (the kit
drops out for the break), so the loop point is a chorus landing on the
groove, exactly as at bar 49.
  groove    1-8    the tumbi riff over the dhol and the kit
  verse     9-16   the guitar tune
  hook     17-24   the chorus: guitar and violins together
  break    25-32   the kit drops out: dhol, claps and tumbi; the guitar
                   calls and the violins answer; a dhol roll into
  verse2   33-40   the tune, the violins in a counter-line
  hook2    41-48   the chorus
  groove2  49-56   the tumbi riff, the violins running
  hook3    57-64   the chorus, A into the groove at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 104
OUT = Path(sys.argv[1])
rng = random.Random(1952)  # Ekushey: 21 February 1952

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 42, 46, 49, 51
#: VCSL hand drums: the frame drum's 61 is the large head open, 62 muted; the darbuka's 60 doum, 61-62 tek, 63-64 slap.
DHOL_OPEN, DHOL_MUTE = 61, 62
DOUM, TEK, TEK2, SLAP = 60, 61, 62, 63
CLAP = 60
#: Pitch-bend units a cent: Surge bends two semitones.
BEND_PER_CENT = 8192 / 200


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
        self.bends: list[tuple] = []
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
        if self.bends:
            lines.append(f"{indent}  automation:")
            seen = {}
            for when, value in sorted(self.bends):
                seen[frac(when)] = value
            for i, (when, value) in enumerate(seen.items()):
                lines.append(f"{indent}    - {{id: {clip_id}_bend_{i:04d}, at: {when}, pitch_bend: {value}}}")
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


def sw(pos) -> F:
    """Swing: an offbeat eighth lands two thirds of the way through its beat."""
    pos = F(pos).limit_denominator(16)
    whole, part = divmod(pos, 1)
    return whole + (F(2, 3) if part == F(1, 2) else part)


FORM = [("groove", 1, 9), ("verse", 9, 17), ("hook", 17, 25), ("break", 25, 33), ("verse2", 33, 41),
        ("hook2", 41, 49), ("groove2", 49, 57), ("hook3", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

GROOVE_PROG = ["D", "D", "C", "D"] * 2
VERSE_PROG = ["D", "C", "G", "D", "D", "C", "Em", "A"]
HOOK_PROG = ["Bm", "G", "D", "A", "Bm", "G", "Em", "A"]
BREAK_PROG = ["D"] * 8
PROG = GROOVE_PROG + VERSE_PROG + HOOK_PROG + BREAK_PROG + VERSE_PROG + HOOK_PROG + GROOVE_PROG + HOOK_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"D": ["D", "F#", "A"], "C": ["C", "E", "G"], "G": ["G", "B", "D"], "Em": ["E", "G", "B"],
         "A": ["A", "C#", "E"], "Bm": ["B", "D", "F#"]}


def root(chord: str) -> int:
    """The bass root, between D1 and C#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("D1") else pitch


def tones(chord: str, low: str, high: str) -> list[int]:
    pcs = {NOTE[n] for n in CHORD[chord]}
    return [p for p in range(midi(low), midi(high) + 1) if p % 12 in pcs]


# ---- Tunes: (beat, length, note, scoop in cents from below) ------------------------------------------------
VERSE = [
    [(0, 1, "A4", 0), (1, 0.5, "D5", 0), (1.5, 0.5, "E5", 0), (2, 1.5, "F#5", 200), (3.5, 0.5, "E5", 0)],
    [(0, 1, "E5", 0), (1, 0.5, "C5", 0), (1.5, 0.5, "D5", 0), (2, 1, "E5", 0), (3, 1, "G5", 200)],
    [(0, 1.5, "D5", 0), (1.5, 0.5, "B4", 0), (2, 0.5, "D5", 0), (2.5, 0.5, "E5", 0), (3, 1, "D5", 0)],
    [(0, 2, "A4", 200), (2, 1, "F#4", 0), (3, 1, "A4", 0)],
    [(0, 1, "A4", 0), (1, 0.5, "D5", 0), (1.5, 0.5, "E5", 0), (2, 1, "F#5", 0), (3, 1, "A5", 200)],
    [(0, 1.5, "G5", 0), (1.5, 0.5, "E5", 0), (2, 1, "E5", 0), (3, 0.5, "D5", 0), (3.5, 0.5, "C5", 0)],
    [(0, 1, "B4", 0), (1, 1, "E5", 0), (2, 1, "G5", 100), (3, 0.5, "F#5", 0), (3.5, 0.5, "E5", 0)],
    [(0, 2, "E5", 200), (2, 0.5, "D5", 0), (2.5, 0.5, "C#5", 0), (3, 1, "A4", 0)],
]
HOOK = [
    [(0, 1.5, "F#5", 200), (1.5, 0.5, "E5", 0), (2, 0.5, "D5", 0), (2.5, 0.5, "B4", 0), (3, 1, "D5", 0)],
    [(0, 1.5, "G5", 200), (1.5, 0.5, "F#5", 0), (2, 1, "E5", 0), (3, 1, "D5", 0)],
    [(0, 1, "F#5", 0), (1, 1, "A5", 200), (2, 0.5, "F#5", 0), (2.5, 0.5, "E5", 0), (3, 1, "D5", 0)],
    [(0, 3, "E5", 200), (3, 1, "C#5", 0)],
    [(0, 1.5, "F#5", 200), (1.5, 0.5, "E5", 0), (2, 0.5, "D5", 0), (2.5, 0.5, "B4", 0), (3, 1, "D5", 0)],
    [(0, 1, "G5", 0), (1, 1, "B5", 200), (2, 1, "A5", 0), (3, 1, "G5", 0)],
    [(0, 1.5, "G5", 100), (1.5, 0.5, "F#5", 0), (2, 1, "E5", 0), (3, 1, "B4", 0)],
    [(0, 1, "C#5", 0), (1, 1, "E5", 0), (2, 2, "A5", 200)],
]
#: The break: the guitar calls (bars 1 and 5), the violins answer (bars 3 and 7).
CALL = {0: [(0, 0.5, "D5", 0), (0.5, 0.5, "E5", 0), (1, 1, "F#5", 200), (2, 2, "A5", 100)],
        4: [(0, 0.5, "F#5", 0), (0.5, 0.5, "G5", 0), (1, 1, "A5", 200), (2, 2, "C6", 200)]}
ANSWER = {2: [(0, 0.5, "A5", 0), (0.5, 0.5, "G5", 0), (1, 1, "F#5", 0), (2, 1, "E5", 0), (3, 1, "D5", 0)],
          6: [(0, 0.5, "B5", 0), (0.5, 0.5, "A5", 0), (1, 1, "G5", 0), (2, 1, "E5", 0), (3, 1, "D5", 0)]}
#: The tumbi riff, one bar for D and one for C.
TUMBI = {"D": [(0, "D6"), (0.5, "D6"), (1, "A5"), (1.5, "D6"), (2, "C6"), (2.5, "A5"), (3, "G5"), (3.5, "A5")],
         "C": [(0, "C6"), (0.5, "C6"), (1, "G5"), (1.5, "C6"), (2, "E6"), (2.5, "C6"), (3, "G5"), (3.5, "G5")]}

lead = Clip(0.002, 3, midi("D4"), midi("D6"))
violins = Clip(0.004, 3, midi("G3"), midi("B5"))
tumbi = Clip(0.003, 4, 67, 91)          # VCSL Psaltery, plucked: G4 to G6
bass = Clip(0.002, 3, midi("D1"), midi("D3"))
kit = Clip(0.002, 4)
dhol = Clip(0.004, 4, 60, 65)           # VCSL Frame Drum
darbuka = Clip(0.004, 4, 60, 64)        # VCSL Darbuka
claps = Clip(0.006, 4, 60, 61)          # VCSL Claps


def scoop(clip: Clip, at, cents: float, over: float = 0.2):
    """Bend up into a note from cents below, as a voice or a shehnai does."""
    start = round(-cents * BEND_PER_CENT)
    clip.bends.append((F(at).limit_denominator(960) - F(1, 64), max(-8191, start)))
    for i in (1, 2, 3, 4):
        clip.bends.append((F(at + over * i / 4).limit_denominator(960), round(start * (1 - i / 4))))


def play(tune, first_bar: int, clip: Clip, vel: int, bend: bool = True, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name, cents in bar:
            at = T(first_bar + k) + sw(pos)
            clip.note(at, F(dur).limit_denominator(12) * legato, name, vel + (6 if pos == 0 else 0))
            if bend and cents:
                scoop(clip, float(at), cents)


for first in (9, 33):
    play(VERSE, first, lead, 96, bend=False)
for first in (17, 41, 57):
    play(HOOK, first, lead, 98, bend=False)
    play(HOOK, first, violins, 92, bend=False)
for k, bar in CALL.items():
    play([bar], 25 + k, lead, 98, bend=False)
for k, bar in ANSWER.items():
    play([bar], 25 + k, violins, 94, bend=False)


def tune_at(at: F, dur: F) -> set[int]:
    return {m % 12 for t, d, ms, _ in lead.events if t < at + dur and at < t + d for m in ms}


def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    near = tune_at(at, dur)
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in near)]


# The second verse: the violins in a counter-line, a chord tone each half bar, between A4 and A5.
for n in range(33, 41):
    for half in (0, 2):
        at = T(n) + half
        options = clear_of_tune(at, F(2), tones(PROG[n - 1], "A4", "A5"))
        if options:
            violins.note(at, F(2) - F(1, 8), options[len(options) // 2 if half == 0 else 0], 74)

# Runs: sixteenths up D Mixolydian into the next bar, on the last two beats.
MIXO = [p for p in range(midi("G3"), midi("B5") + 1) if p % 12 in {2, 4, 6, 7, 9, 11, 0}]


def run(n: int, start: str, up: bool = True):
    i = MIXO.index(midi(start))
    for k in range(8):
        violins.note(T(n) + 2 + F(k, 4), F(1, 5), MIXO[i + (k if up else -k)], 78 + 2 * k)


for n in (50, 52, 54):
    run(n, "A4")
run(56, "A5", up=False)
run(32, "D4")

# ---- The tumbi: the riff in every bar but the verses' ------------------------------------------------------
for n in range(1, END_BAR):
    section, chord = SECTION[n], PROG[n - 1]
    if section.startswith("verse"):
        continue
    riff = TUMBI["C" if chord == "C" else "D"]
    if section.startswith("hook"):
        # In the chorus the riff plays on the chord: its root an octave up and the fifth.
        r = tones(chord, "G5", "G6")
        riff = [(pos, None) for pos, _ in riff]
        for pos, _ in riff:
            at = T(n) + sw(pos)
            kept = clear_of_tune(at, F(1, 4), [r[0] if pos % 1 == 0 else r[1]])
            if kept:
                tumbi.note(at, F(1, 4), kept[0], 82 if pos % 1 == 0 else 70)
        continue
    for pos, name in riff:
        tumbi.note(T(n) + sw(pos), F(1, 4), name, 88 if pos % 1 == 0 else 74)
# In the verses the tumbi answers the tune with two notes at the end of every other bar.
for first in (9, 33):
    for n in range(first + 1, first + 8, 2):
        top = tones(PROG[n - 1], "G5", "D6")
        tumbi.note(T(n) + sw(3), F(1, 4), top[-1], 80)
        tumbi.note(T(n) + sw(3.5), F(1, 4), top[-2], 72)

# ---- Bass: disco octaves, swung --------------------------------------------------------------------------
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    r = root(chord)
    for beat in range(4):
        bass.note(t + beat, F(2, 5), r, 100 if beat in (0, 2) else 92)
        bass.note(t + sw(beat + 0.5), F(1, 4), r + 12, 84)

# ---- The dhol, the kit and the claps ----------------------------------------------------------------------
#: The dhol's chaal: the bass head on the beat and the swung "and" of two and four; the treble between.
CHAAL_BASS = [(0, DHOL_OPEN, 100), (1.5, DHOL_OPEN, 88), (2, DHOL_OPEN, 96), (3.5, DHOL_MUTE, 86)]
CHAAL_TREBLE = [(0.5, TEK, 84), (1, TEK2, 74), (2.5, TEK, 84), (3, SLAP, 90)]
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    for pos, key, vel in CHAAL_BASS:
        dhol.note(t + sw(pos), F(1, 2), key, vel)
    for pos, key, vel in CHAAL_TREBLE:
        darbuka.note(t + sw(pos), F(1, 4), key, vel)
    for beat in (1, 3):
        claps.note(t + beat, F(1, 4), CLAP, 92)
    if section == "break":
        if n == 32:
            # A dhol roll into the second verse: muted sixteenths, growing.
            for k in range(8):
                dhol.note(t + 2 + F(k, 4), F(1, 4), DHOL_MUTE if k < 6 else DHOL_OPEN, 70 + 5 * k)
        continue
    loud = 90 if section.startswith("hook") else 84
    first_of_section = any(n == a for _, a, _ in FORM)
    if first_of_section:
        kit.note(t, F(2), CRASH, loud + 20)
    for beat in range(4):
        kit.note(t + beat, F(1, 8), KICK, loud + 12)
        kit.note(t + sw(beat + 0.5), F(1, 4), OPEN_HAT if section.startswith("hook") else HAT, loud - 14)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 8), SNARE, loud + 6)
    if n % 8 == 0:
        for k in range(4):
            kit.note(t + 3 + F(k, 4), F(1, 8), SNARE, loud - 10 + 6 * k)

for clip in (lead, violins, tumbi, bass, kit, dhol, darbuka, claps):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
    clip.bends = [(t, v) for t, v in clip.bends if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Surge's Classic Lead 2 is about 10 cents flat (`cue tuning_audit`, 2026-11-04).
#: Jon, 2026-11-29: "The bass doesn't sound great, I think its the instrumentation ... The
#: melody doesn't sound great either as an instrument." The Surge lead and the Fashion bass
#: went: the tune is on the Shinyguitar archtop through a small clean amp (AI Dente's skank,
#: 9.2), and the bass is the warm Baby Blue (AI Dente's bass). The guitar does not bend.
SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
BABY_BLUE = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz'}"
CLEAN_AMP = """        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {Gain: 0.34, Tone: 0.58, Volume: 0.5}
        - processor: parametric_eq
          bands:
            - {type: peak, hz: 2800, q: 0.8, db: -2.5}
        - {processor: lowpass, cutoff_hz: 5500}
        - {processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 6.0, release_ms: 100.0, makeup_db: 2.0}
        - processor: pedalboard
          effects:
            - {effect: chorus, rate_hz: 0.8, depth: 0.15, mix: 0.2}
            - {effect: delay, delay_ms: 288, feedback: 0.2, mix: 0.12}
"""
#: The psaltery and the claps carried most of a mix that was 7 dB hotter between 2 and 5 kHz
#: than Jon's favourite cues: both lose their top.
TAME = """        - processor: parametric_eq
          bands:
            - {type: peak, hz: 3200, q: 0.7, db: -4.0}
        - {processor: lowpass, cutoff_hz: 5500}
"""
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 11.0, "violins": 4.0, "tumbi": 7.0, "bass": -4.0, "kit": 3.0, "dhol": 3.0, "claps": 5.0}
ENERGY = {"groove": 0.75, "verse": 0.75, "hook": 0.9, "break": 0.6, "verse2": 0.8, "hook2": 0.95, "groove2": 0.8,
          "hook3": 0.9}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


SOFT_TOP = "        - {processor: lowpass, cutoff_hz: 7000}\n"
PERC_COMP = "        - {processor: compressor, threshold_db: -24.0, ratio: 4.0, attack_ms: 1.0, release_ms: 60.0, makeup_db: 0.0, knee_db: 4.0}\n"

score = f"""schema: ambition.musicir.v3
id: history_south_asia_monsoon_road
title: The Monsoon Road
description: >-
  The South Asia floor of the History dimension, from the Indus cities to the
  muslin weavers of Dhaka: bhangra-disco. A dhol rhythm over a
  four-on-the-floor kit with claps, disco octaves on the bass, a tumbi-style
  riff on the plucked psaltery, the tune on a clean archtop guitar, and a
  violin section that doubles the chorus and runs between phrases. D
  Mixolydian, 104 BPM, swung. Generated by
  dev/compose_history_south_asia_monsoon_road.py: edit that, not this file.
notes:
  - 'Jon, 2026-11-03: "I also think we will want new music for different locations in the history dimension." This cue plays on the South Asia floor.'
  - 'Form: groove 1-8, verse 9-16, hook 17-24, break 25-32, verse2 33-40, hook2 41-48, groove2 49-56, hook3 57-64; bar 64 lands on the groove as bar 48 does.'
  - 'Jon on the first version: no low string hold, and it was shrill at 1:22. Nothing here holds a low string, and the violins stay at or below B5 behind a low-pass.'
  - 'Every melody is original. The first version (7/4 with a drone and a flute) is scores/archive/history_south_asia_monsoon_road_v1.music.yaml.'
seed: 1952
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
  - {{name: lead, group: lead, program: clean_guitar, volume: 104, pan: 60, expression: 112, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: violins, group: violins, program: string_ensemble_1, volume: 104, pan: 72, expression: 108, {sfz("strings.violins_1")}}}
  - {{name: tumbi, group: tumbi, program: sitar, volume: 104, pan: 46, expression: 106, {vcsl("Chordophones/Zithers/Psaltery, Bowed and Plucked - Pluck")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 114, {BABY_BLUE}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: dhol, group: dhol, is_drum: true, volume: 106, pan: 58, expression: 108, {vcsl("Membranophones/Struck Membranophones/Frame Drum")}}}
  - {{name: darbuka, group: dhol, is_drum: true, volume: 104, pan: 70, expression: 106, {vcsl("Membranophones/Struck Membranophones/Darbuka")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claps")}}}
parts:
{part("lead_part", "lead", lead)}
{part("violins_part", "violins", violins)}
{part("tumbi_part", "tumbi", tumbi)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("dhol_part", "dhol", dhol)}
{part("darbuka_part", "darbuka", darbuka)}
{part("claps_part", "claps", claps)}
processing:
  groups:
{chain("lead", 150, 0.14, 1.3, CLEAN_AMP)}
{chain("violins", 200, 0.2, 1.6, SOFT_TOP)}
{chain("tumbi", 250, 0.12, 1.0, TAME)}
{chain("bass", 35, 0, 0, "        - {processor: lowpass, cutoff_hz: 1800}\n        - {processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 20.0, release_ms: 130.0, makeup_db: 2.0}\n")}
{chain("kit", 30, 0.06, 0.8)}
{chain("dhol", 40, 0.08, 0.9, PERC_COMP)}
{chain("claps", 200, 0.14, 0.9, PERC_COMP + TAME)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -1.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [tumbi, bass, kit, dhol, claps]
    tune: [lead, violins]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
