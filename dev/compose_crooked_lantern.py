"""The Crooked Lantern: the warm rooms of the Evil dimension's Searchlight
Moor. Writes its MusicIR v3 score:

    python3 dev/compose_crooked_lantern.py scores/active/crooked_lantern.music.yaml

The Crooked Lantern (the inn at the moor's west end, Gudrun and Tobias
inside), Crumbs' bakery and the lower hamlet under Castle Godwin played
argand_waltz, a complex-numbers violin waltz for the Math dimension (an old
General MIDI score). These are the places the regime's searchlights sweep
past: so their cue is a hushed tavern waltz in E minor, a violin with the
tune, an acoustic guitar, an upright bass, brushes, a clarinet for the
second strain; and twice the band stops dead for two bars while a low
string chord swells and fades, the room holding its breath as the beam
passes the window, then picks up where it was. Every melody is original.

132 quarter notes a minute, 3/4. E minor, the B strain in G. 64 bars,
1:27. Bars 61-64 and 1-8 are the same vamp, so the loop point sits inside
it.
  intro     1-8    guitar, bass and brushes
  a         9-24   the violin
  hush1    25-26   the searchlight passes
  b        27-42   the clarinet, in G, the violin above
  hush2    43-44   the searchlight passes
  a2       45-60   violin and clarinet
  outro    61-64   the vamp, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 132
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1987)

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


FORM = [("intro", 1, 9), ("a", 9, 25), ("hush1", 25, 27), ("b", 27, 43), ("hush2", 43, 45), ("a2", 45, 61),
        ("outro", 61, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
HUSH = {"hush1", "hush2"}
INTRO_PROG = ["Em", "Em", "Am", "B7"] * 2
A_PROG = ["Em", "Em", "Am", "Am", "D", "D", "G", "G", "C", "C", "Am", "B7", "Em", "Am", "B7", "Em"]
B_PROG = ["G", "G", "D", "D", "D7", "D7", "G", "G", "C", "C", "G", "Em", "Am", "D7", "G", "B7"]
PROG = INTRO_PROG + A_PROG + ["Em", "Em"] + B_PROG + ["Em", "Em"] + A_PROG + ["Em", "Em", "Am", "B7"]
assert len(PROG) == END_BAR - 1
CHORD = {"Em": ["E", "G", "B"], "Am": ["A", "C", "E"], "B7": ["B", "D#", "F#", "A"], "D": ["D", "F#", "A"],
         "G": ["G", "B", "D"], "C": ["C", "E", "G"], "D7": ["D", "F#", "A", "C"]}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


A_TUNE = [
    [(0, 2, "B5"), (2, 1, "G5")], [(0, 1, "E5"), (1, 1, "F#5"), (2, 1, "G5")],
    [(0, 2, "A5"), (2, 1, "C6")], [(0, 2, "E6"), (2, 1, "C6")],
    [(0, 2, "D6"), (2, 1, "A5")], [(0, 1, "F#5"), (1, 1, "E5"), (2, 1, "D5")],
    [(0, 2, "G5"), (2, 1, "B5")], [(0, 3, "D6")],
    [(0, 2, "E6"), (2, 1, "C6")], [(0, 1, "G5"), (1, 1, "A5"), (2, 1, "C6")],
    [(0, 2, "A5"), (2, 1, "E5")], [(0, 2, "D#6"), (2, 1, "F#5")],
    [(0, 2, "G5"), (2, 1, "B5")], [(0, 2, "C6"), (2, 1, "A5")],
    [(0, 1, "F#5"), (1, 1, "A5"), (2, 1, "D#5")], [(0, 3, "E5")],
]
B_TUNE = [
    [(0, 2, "D5"), (2, 1, "B4")], [(0, 1, "G4"), (1, 1, "A4"), (2, 1, "B4")],
    [(0, 2, "A4"), (2, 1, "F#4")], [(0, 3, "D5")],
    [(0, 2, "C5"), (2, 1, "A4")], [(0, 1, "F#4"), (1, 1, "A4"), (2, 1, "C5")],
    [(0, 2, "B4"), (2, 1, "G4")], [(0, 3, "D5")],
    [(0, 2, "E5"), (2, 1, "C5")], [(0, 1, "G4"), (1, 1, "C5"), (2, 1, "E5")],
    [(0, 2, "D5"), (2, 1, "B4")], [(0, 2, "G4"), (2, 1, "B4")],
    [(0, 2, "C5"), (2, 1, "A4")], [(0, 1, "F#4"), (1, 1, "A4"), (2, 1, "C5")],
    [(0, 3, "B4")], [(0, 2, "D#5"), (2, 1, "B4")],
]

violin = Clip(0.004, 3, midi("G3"), midi("E7"))
clarinet = Clip(0.004, 3, 50, 94)
guitar = Clip(0.004, 4, midi("E2"), midi("E6"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
strings = Clip(0.0, 2, midi("C2"), midi("C6"))
kit = Clip(0.004, 4)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int):
    """A second part under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            under = next(p for p in range(midi(name) - 3, midi(name) - 10, -1) if is_tone(p, chord))
            if under >= clip.lo:
                clip.note(T(first_bar + k) + F(pos), F(dur) * F(9, 10), under, vel + (6 if pos == 0 else 0))


def long_over(tune, first_bar: int, clip: Clip, vel: int):
    """A held line over the tune: a chord tone a third to a sixth above each bar's first note, a step clear of
    every tune note in the bar; where none is, the line rests."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        top = midi(bar[0][2])
        notes = {midi(name) % 12 for _, _, name in bar}
        over = next((p for p in range(top + 3, top + 10) if is_tone(p, chord)
                     and not any((p - q) % 12 in (1, 2, 10, 11) for q in notes)), None)
        if over is not None:
            clip.note(T(first_bar + k), BAR * F(19, 20), over, vel)


play(A_TUNE, 9, violin, 88)
play(B_TUNE, 27, clarinet, 90)
long_over(B_TUNE, 27, violin, 70)
play(A_TUNE, 45, violin, 90)
harmony_under(A_TUNE, 45, clarinet, 80)


def clear_of_tune(pitches: list[int], at: F, dur: F) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (violin, clarinet) for t, d, ps, _ in clip.events if t < at + dur and at < t + d
            for p in ps}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


# ---- The band: bass on one, the guitar on two and three, brushes; silent while the light passes ----------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    if section in HUSH:
        continue
    r = root(chord)
    fifth = r + 7 if r + 7 <= midi("G3") and is_tone(r + 7, chord) else r
    bass.note(t, F(4, 5), r if n % 2 else fifth, 84)
    for beat in (1, 2):
        voicing = clear_of_tune(tones(chord, "E3", "D4")[:4], t + beat, F(1, 2))
        if voicing:
            guitar.note(t + beat, F(1, 2), voicing, 66 if beat == 1 else 58)
    if section not in ("intro", "outro") or n % 2:
        guitar.note(t, F(1, 2), [r + 12], 70)
    kit.note(t, F(1, 8), 36, 44)
    for beat in (1, 2):
        kit.note(t + beat, F(1, 8), 44, 46)
        kit.note(t + beat, F(1, 8), 37, 36 if beat == 1 else 30)

# ---- The searchlight: a low string chord swells and fades across two bars -----------------------------
for name, a, b in FORM:
    if name in HUSH:
        t = T(a)
        for k, vel in enumerate([44, 58, 70, 62, 48, 36]):
            strings.note(t + k, F(1), [midi("E2"), midi("B2"), midi("G3")], vel)

for clip in (violin, clarinet, guitar, bass, strings, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"violin": 10.0, "clarinet": 7.0, "guitar": 0.0, "bass": 4.0, "strings": 4.0, "kit": 16.0}
ENERGY = {"intro": 0.4, "a": 0.5, "hush1": 0.15, "b": 0.5, "hush2": 0.15, "a2": 0.55, "outro": 0.4}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.5, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


#: Jon, 2026-12-05: 5.9, "its fine". The violin and the clarinet put 4-5 dB more of the mix
#: between 2 and 5 kHz than his favourite cues do: each loses its bite at 3 kHz and its top.
TAME = {"violin": (5500, -4.0, 3000), "clarinet": (6000, -3.0, 2800)}


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    tame = ""
    if group in TAME:
        lp, db, hz = TAME[group]
        tame = (f"        - processor: parametric_eq\n          bands:\n"
                f"            - {{type: peak, hz: {hz}, q: 0.7, db: {db}}}\n"
                f"            - {{type: high_shelf, hz: 6000, q: 0.7, db: -3.0}}\n"
                f"        - {{processor: lowpass, cutoff_hz: {lp}}}\n")
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + tame
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: crooked_lantern
title: The Crooked Lantern
description: >-
  The warm rooms of the Evil dimension's Searchlight Moor (the Crooked
  Lantern inn, Crumbs' bakery, the lower hamlet): a hushed tavern waltz in E
  minor, violin, acoustic guitar, upright bass, brushes and a clarinet; twice
  the band stops for two bars while a low string chord swells and fades, the
  room holding its breath as the searchlight passes. 3/4 at 132. Generated
  by dev/compose_crooked_lantern.py: edit that, not this file.
notes:
  - 'evil_crooked_lantern, evil_crumbs_bakery and evil_lower_godwin played argand_waltz (a Math-dimension waltz, an old General MIDI score); this is their own cue.'
  - 'Form: intro 1-8, a 9-24, hush1 25-26, b 27-42, hush2 43-44, a2 45-60, outro 61-64; 61-64 and 1-8 are the same vamp.'
  - 'Every melody is original.'
seed: 1987
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: E minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: violin, group: violin, program: violin, volume: 102, pan: 72, expression: 106, modulation: 80, {sfz("vpo.violin_solo_perf")}}}
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 100, pan: 52, expression: 104, modulation: 80, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 98, pan: 40, expression: 102, controls: {{100: 126}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 104, pan: 62, expression: 106, {sfz("bass.upright")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 96, pan: 64, expression: 100, {sfz("vpo.strings")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 96, pan: 64, expression: 100, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
parts:
{part("violin_part", "violin", violin)}
{part("clarinet_part", "clarinet", clarinet)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("strings_part", "strings", strings)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("violin", 180, 0.24, 1.8)}
{chain("clarinet", 150, 0.24, 1.8)}
{chain("guitar", 90, 0.2, 1.6)}
{chain("bass", 35, 0.12, 1.4)}
{chain("strings", 50, 0.4, 3.0)}
{chain("kit", 60, 0.2, 1.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -5.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, bass, kit, strings]
    tune: [violin, clarinet]
  sections:
    - {{id: tavern, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 3 * 60 / BPM:.0f} s")
