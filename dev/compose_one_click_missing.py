"""One Click Missing: the High Belt, the railway over the Western world. Writes its
MusicIR v3 score:

    python3 dev/compose_one_click_missing.py scores/active/one_click_missing.music.yaml

Jon, 2026-12-27, of the belt: "almost like it's orbiting the planet". Ringold
Starr, its conductor, says that the rails go click-clack, "and then there's one
missing by the coaling stage. I put it in."

Wide country with a train beat, in A at 96 BPM. The wheels click in pairs, and
the second click of beat four is not there. The whole band leaves that
sixteenth open in each bar, and one knock on wood fills it. In the middle the
band stops for a bar and the knock is alone; four bars later all of the band
plays it. Every melody here is original.

The hook leaps a sixth and drifts down by steps, on A, then a tone lower on G,
and the D minor near its end is the view from the window. The strings come
down by half steps over it the third time.

One cycle of 48 bars, 2 minutes, with no intro and no ending.
  ride      1-8    the guitar has the tune
  ride_2    9-16   the cellos answer; a second ending
  span     17-24   the horns and the violins, wide, over a ride cymbal
  window   25-32   the electric piano, and the two stops for the knock
  ride_3   33-40   the guitar again, the violins falling over it
  home     41-48   the horns begin the tune and the guitar ends it
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 96
OUT = Path(sys.argv[1])
rng = random.Random(1974)

NOTE = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap.
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, TOM_LO, TOM_MID, TOM_HI = 36, 38, 42, 46, 49, 51, 41, 45, 48


def midi(name: str) -> int:
    return 12 * (int(name[-1]) + 1) + NOTE[name[:-1]]


def frac(beats) -> str:
    value = F(round(F(beats) * 960), 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, jitter: int = 0):
        self.events: list[tuple] = []
        self.drift = drift
        self.jitter = jitter

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at = max(F(0), at + F(rng.uniform(-self.drift, self.drift)).limit_denominator(960))
        vel = max(1, min(127, int(vel + rng.randint(-self.jitter, self.jitter))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur).limit_denominator(960), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def line(self, first_bar, bars, vel, octave=0, short=1.0):
        """Bars of (beat, length, note) rows."""
        for i, row in enumerate(bars):
            for at, dur, name in row:
                self.note(bar(first_bar + i) + at, dur * short, midi(name) + 12 * octave, vel + (6 if at == 0 else 0))

    def yaml(self) -> str:
        rows = []
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(map(str, pitches)) + "]"
            rows.append(f"              - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(rows)


def bar(n: int) -> float:
    return (n - 1) * 4.0


guitar = Clip(0.006, 4)
horns = Clip(0.006, 3)
rhodes = Clip(0.005, 4)
picking = Clip(0.004, 6)
cellos = Clip(0.006, 3)
violins = Clip(0.006, 3)
violas = Clip(0.006, 2)
bass = Clip(0.004, 4)
kit = Clip(0.003, 4)
rail = Clip(0.002, 4)
knock = Clip(0.0, 3)

#: The click that is not there: the second sixteenth of beat four.
HOLE = 3.25

# ---- Harmony -----------------------------------------------------------------------
HOOK = ["Amaj7", "Amaj7", "G", "D", "F#m7", "Bm7", "Dm6", "E7"]
SPAN = ["D", "D", "C#m7", "F#m7", "Bm7", "E7", "Amaj7", "C#7"]
WINDOW = ["F#m7", "F#m7", "Bm7", "Bm7", "G", "G", "E7", "E7"]
CHORDS = HOOK + HOOK[:7] + ["A7"] + SPAN + WINDOW + HOOK + HOOK
GRIP = {"Amaj7": ["G#3", "C#4", "E4"], "G": ["G3", "B3", "D4"], "D": ["F#3", "A3", "D4"], "F#m7": ["E3", "A3", "C#4"],
        "Bm7": ["F#3", "A3", "D4"], "Dm6": ["F3", "B3", "D4"], "E7": ["G#3", "B3", "D4"], "A7": ["G3", "C#4", "E4"],
        "C#m7": ["G#3", "B3", "E4"], "C#7": ["F3", "G#3", "B3"]}
ROOT = {"Amaj7": "A1", "G": "G1", "D": "D2", "F#m7": "F#1", "Bm7": "B1", "Dm6": "D2", "E7": "E2", "A7": "A1", "C#m7": "C#2", "C#7": "C#2"}
#: The bars where the band stops: the knock is alone, then with everybody.
ALONE, TOGETHER = 28, 32

# ---- The tunes ----------------------------------------------------------------------
TUNE = [
    [(0.0, 0.5, "E4"), (0.5, 2.0, "C#5"), (2.5, 0.6, "B4"), (3.5, 0.5, "A4")],
    [(0.0, 1.5, "B4"), (1.5, 0.5, "G#4"), (2.0, 1.2, "E4")],
    [(0.0, 0.5, "D4"), (0.5, 2.0, "B4"), (2.5, 0.6, "A4"), (3.5, 0.5, "G4")],
    [(0.0, 1.5, "A4"), (1.5, 0.5, "F#4"), (2.0, 1.2, "D4")],
    [(0.0, 0.5, "F#4"), (0.5, 1.5, "A4"), (2.0, 0.5, "B4"), (2.5, 0.6, "C#5"), (3.5, 0.5, "E5")],
    [(0.0, 2.0, "D5"), (2.0, 0.5, "C#5"), (2.5, 0.6, "B4"), (3.5, 0.5, "A4")],
    [(0.0, 1.5, "B4"), (1.5, 0.5, "A4"), (2.0, 1.2, "F4"), (3.5, 0.5, "A4")],
    [(0.0, 1.5, "G#4"), (1.5, 0.5, "B4"), (2.0, 1.2, "D5"), (3.5, 0.5, "B4")],
]
#: The second time it opens on the way to the span.
OPENS = [(0.0, 1.5, "A4"), (1.5, 0.5, "C#5"), (2.0, 1.2, "E5"), (3.5, 0.5, "G5")]
guitar.line(1, TUNE, 98)
guitar.line(9, TUNE[:7] + [OPENS], 102)
guitar.line(33, TUNE, 104)
guitar.line(45, TUNE[4:], 102)
# While the horns have it, the guitar answers in their rests.
for n, names in ((42, ("E5", "C#5")), (44, ("D5", "A4"))):
    guitar.note(bar(n) + 2.5, 0.5, names[0], 84)
    guitar.note(bar(n) + 3.5, 0.5, names[1], 80)

#: The span: the leap laid out flat, long notes that step up a chord and fall.
SPAN_TUNE = [
    [(0.0, 3.1, "A4"), (3.5, 0.5, "F#4")],
    [(0.0, 1.0, "F#4"), (1.0, 1.0, "A4"), (2.0, 1.2, "D5"), (3.5, 0.5, "C#5")],
    [(0.0, 3.1, "B4"), (3.5, 0.5, "G#4")],
    [(0.0, 1.0, "A4"), (1.0, 1.0, "C#5"), (2.0, 1.2, "E5"), (3.5, 0.5, "C#5")],
    [(0.0, 2.0, "D5"), (2.0, 1.2, "B4"), (3.5, 0.5, "C#5")],
    [(0.0, 2.0, "D5"), (2.0, 1.2, "G#4"), (3.5, 0.5, "B4")],
    [(0.0, 3.1, "C#5"), (3.5, 0.5, "B4")],
    [(0.0, 1.5, "C#5"), (1.5, 0.5, "B4"), (2.0, 1.2, "G#4")],
]
horns.line(17, SPAN_TUNE, 92, octave=-1)
violins.line(17, SPAN_TUNE, 84)
horns.line(41, TUNE[:4], 94, octave=-1)

WINDOW_TUNE = [
    [(0.0, 0.5, "C#5"), (0.5, 1.0, "E5"), (1.5, 0.5, "C#5"), (2.0, 1.2, "A4"), (3.5, 0.5, "B4")],
    [(0.0, 1.5, "C#5"), (1.5, 0.5, "A4"), (2.0, 1.2, "F#4")],
    [(0.0, 0.5, "B4"), (0.5, 1.0, "D5"), (1.5, 0.5, "B4"), (2.0, 1.2, "F#4"), (3.5, 0.5, "A4")],
    [(0.0, 0.8, "B4")],
    [(0.0, 0.5, "B4"), (0.5, 1.0, "D5"), (1.5, 0.5, "B4"), (2.0, 1.2, "G4"), (3.5, 0.5, "A4")],
    [(0.0, 1.5, "B4"), (1.5, 0.5, "D5"), (2.0, 1.2, "G5"), (3.5, 0.5, "F#5")],
    [(0.0, 1.5, "E5"), (1.5, 0.5, "D5"), (2.0, 1.2, "B4"), (3.5, 0.5, "G#4")],
    [(0.0, 0.8, "B4")],
]
rhodes.line(25, WINDOW_TUNE, 100)

#: The cellos' answer, in half notes.
ANSWER = [("E3", "C#3"), ("G#3", "E3"), ("G3", "B3"), ("A3", "F#3"), ("F#3", "E3"), ("D3", "F#3"), ("F3", "D3"), ("E3", "G#3")]
for first in (9, 33, 41):
    for i, (a, b) in enumerate(ANSWER):
        if (first, i) == (9, 7):
            a, b = "E3", "G3"
        # At the end of the cycle they leave: bar 1 has none.
        soft = 78 - (8 * (i - 5) if first == 41 and i > 5 else 0)
        cellos.note(bar(first + i), 2.0, a, soft)
        if not (first == 41 and i == 7):
            cellos.note(bar(first + i) + 2, 1.9, b, soft - 4)
for i, name in enumerate(("D3", "F#3", "C#3", "F#3", "B2", "E3", "A2", "C#3")):
    cellos.note(bar(17 + i), 3.8, name, 80)
#: The violins come down by half steps, high over the third time.
for i, name in enumerate(("A5", "G#5", "G5", "F#5", "E5", "F#5", "F5", "E5")):
    violins.note(bar(33 + i), 3.9, name, 80)
for i in range(8):
    violas.note(bar(17 + i), 3.2, GRIP[SPAN[i]][1:], 70)
    violas.note(bar(33 + i), 3.8, GRIP[HOOK[i]][1:], 64)

# ---- The rhythm section -------------------------------------------------------------
for n in range(1, 49):
    t, name = bar(n), CHORDS[n - 1]
    root, target = midi(ROOT[name]), midi(ROOT[CHORDS[n % 48]])
    fifth = root + 7 if root < 36 else root - 5
    grip = GRIP[name]
    spanning, window = 17 <= n <= 24, 25 <= n <= 32
    if n in (ALONE, TOGETHER):
        # One beat, then nothing but the wheels, and then not even those.
        bass.note(t, 0.8, root, 104)
        kit.note(t, 0.3, KICK, 104)
        kit.note(t, 0.8, CRASH, 62)
        picking.note(t, 0.8, [*grip], 84)
        for at, pitch in ((0.0, 60), (0.25, 61), (1.0, 60), (1.25, 61), (2.0, 60), (2.25, 61)):
            rail.note(t + at, 0.2, pitch, 92 if pitch == 60 else 78)
        knock.note(t + HOLE, 0.2, 60, 118)
        if n == TOGETHER:
            bass.note(t + HOLE, 0.55, root - 12 if root > 38 else root, 112)
            kit.note(t + HOLE, 0.2, KICK, 112)
            kit.note(t + HOLE, 0.2, SNARE, 108)
            rhodes.note(t + HOLE, 0.5, [*grip, "E4"], 102)
            horns.note(t + HOLE, 0.5, ["G#3", "D4"], 100)
            picking.note(t + HOLE, 0.5, grip, 98)
        continue
    # Bass in two, with a push over the hole to the next root.
    bass.note(t, 1.4, root, 104)
    bass.note(t + 1.5, 0.4, root, 80)
    bass.note(t + 2, 1.15, fifth, 96)
    if target != root:
        bass.note(t + 3.5, 0.45, target + (1 if name in ("Dm6", "E7") else -1 if target > root else 2), 88)
    else:
        bass.note(t + 3.5, 0.45, fifth, 82)
    # The picked guitar: eighths over the chord. It rests under the piano's tune.
    order = (0, 1, 2, 1, 0, 2, 1, 2)
    for i, k in enumerate(order):
        # In the span the last eighth is the horns' way to their next note.
        if window and i in (1, 3, 6) or spanning and i == 7:
            continue
        picking.note(t + i / 2, 0.55, midi(grip[k]) + (12 if k == 0 and not spanning else 0), 80 if i % 4 == 0 else 64)
    if not window:
        rhodes.note(t, 1.4, grip, 66)
        rhodes.note(t + 1.5, 1.6, grip, 58)
    else:
        rhodes.note(t, 1.9, grip[:2], 54)
        rhodes.note(t + 2, 1.15, grip[:2], 50)
    # The train beat: sixteenths on the snare, and none in the hole.
    kit.note(t, 0.2, KICK, 98)
    kit.note(t + 2, 0.2, KICK, 92)
    if n % 2 == 0:
        kit.note(t + 2.5, 0.2, KICK, 76)
    for i in range(16):
        at = i / 4
        if at == HOLE:
            continue
        if at in (1.0, 3.0):
            kit.note(t + at, 0.2, SNARE, 88 if not window else 74)
        elif not window or i % 2 == 0:
            kit.note(t + at, 0.1, SNARE, 44 if i % 2 == 0 else 32)
    for i in range(4):
        if spanning:
            kit.note(t + i, 0.5, RIDE, 72)
            kit.note(t + i + 0.5, 0.3, RIDE, 52)
        elif i % 2:
            kit.note(t + i, 0.1, 44, 60)
    # The wheels, and the knock.
    for i in range(4):
        rail.note(t + i, 0.2, 60, 84)
        if i + 0.25 != HOLE:
            rail.note(t + i + 0.25, 0.2, 61, 70)
    knock.note(t + HOLE, 0.2, 60, 96)
for n in (17, 33):
    kit.note(bar(n), 1.5, CRASH, 74)
for n in (16, 24, 40):
    for at, drum, vel in ((2.0, TOM_HI, 72), (2.5, TOM_MID, 78), (3.5, TOM_LO, 84), (3.75, TOM_LO, 78)):
        kit.note(bar(n) + at, 0.2, drum, vel)

# ---- The score ----------------------------------------------------------------------
VCSL = "'**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/%s.sfz'"


def sfz(source: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, {source}}}"


#: Set from each group's measured level.
GAIN = {"guitar": 26.0, "horns": 8.5, "rhodes": 7.5, "picking": 8.0, "strings": 8.0, "cellos": 10.0, "bass": 9.0, "drums": 10.0, "rail": 14.0, "knock": 24.0}
#: Measured note by note in a render.
BASS_TUNING = ("tuning_correction: {mode: curve, interpolation: linear, max_abs_cents: 50, points: {28: 10, 30: -5, 33: -5, 34: 0, 35: 10, 36: 15, "
               "37: 5, 38: -15, 39: -20, 40: -20, 41: -10}}, ")
CLIPS = [
    ("guitar", "guitar", "program: clean_guitar", sfz("library_ref: guitar.hollowbody, sfz: '**/04-green_twang.sfz'"), guitar),
    ("horns", "horns", "program: french_horn", sfz("library_ref: orchestra.horns_sustain"), horns),
    ("rhodes", "rhodes", "program: electric_piano_1", sfz("library_ref: epiano.rhodes"), rhodes),
    ("picking", "picking", "program: steel_guitar", "controls: {100: 126}, " + sfz("library_ref: guitar.acoustic"), picking),
    ("cellos", "cellos", "program: cello", sfz("library_ref: strings.celli"), cellos),
    ("violins", "strings", "program: string_ensemble_1", sfz("library_ref: strings.violins_1"), violins),
    ("violas", "strings", "program: viola", sfz("library_ref: strings.violas"), violas),
    ("bass", "bass", "program: acoustic_bass", BASS_TUNING + sfz("library_ref: bass.meatbass_pizz"), bass),
    ("kit", "drums", "is_drum: true", sfz("library_ref: drums.muldjord, settings: {render_timeout_s: 900}"), kit),
    ("rail", "rail", "is_drum: true", sfz("sfz_glob: " + VCSL % "Brake Drum"), rail),
    ("knock", "knock", "is_drum: true", sfz("sfz_glob: " + VCSL % "Woodblock"), knock),
]
instruments = "\n".join(f"  - {{name: {n}, group: {g}, {p}, volume: 104, pan: 64, expression: 110, {b}}}" for n, g, p, b, _ in CLIPS)
parts = "\n".join(f"  - id: {n}_part\n    instrument: {n}\n    voices:\n      - id: {n}_main\n        clips:\n"
                  f"          - id: {n}_all\n            at: {{bar: 1, beat: 1}}\n            events:\n{c.yaml()}" for n, *_, c in CLIPS)
FAST = "{processor: compressor, threshold_db: -26.0, ratio: 5.0, attack_ms: 0.5, release_ms: 60.0}"
CHAIN = {
    "guitar": ["{processor: highpass, cutoff_hz: 110}", "{processor: compressor, threshold_db: -26.0, ratio: 2.8, attack_ms: 6.0, release_ms: 160.0}",
               "{processor: reverb, wet: 0.26, decay_seconds: 2.4}"],
    "horns": ["{processor: highpass, cutoff_hz: 100}", "{processor: lowpass, cutoff_hz: 6500}", "{processor: reverb, wet: 0.24, decay_seconds: 2.4}"],
    "rhodes": ["{processor: highpass, cutoff_hz: 130}", "{processor: compressor, threshold_db: -26.0, ratio: 2.2, attack_ms: 8.0, release_ms: 140.0}",
               "{processor: reverb, wet: 0.18, decay_seconds: 2.0}"],
    "picking": ["{processor: highpass, cutoff_hz: 180}", "{processor: compressor, threshold_db: -26.0, ratio: 2.6, attack_ms: 4.0, release_ms: 100.0}",
                "{processor: reverb, wet: 0.14, decay_seconds: 1.6}"],
    "cellos": ["{processor: highpass, cutoff_hz: 80}", "{processor: reverb, wet: 0.24, decay_seconds: 2.4}"],
    "strings": ["{processor: highpass, cutoff_hz: 180}", "{processor: lowpass, cutoff_hz: 9000}", "{processor: reverb, wet: 0.28, decay_seconds: 2.6}"],
    "bass": ["{processor: highpass, cutoff_hz: 36}", "{processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 12.0, release_ms: 120.0}"],
    "drums": ["{processor: highpass, cutoff_hz: 38}", "{processor: compressor, threshold_db: -22.0, ratio: 2.6, attack_ms: 10.0, release_ms: 90.0}",
              "{processor: reverb, wet: 0.1, decay_seconds: 1.0}"],
    "rail": ["{processor: highpass, cutoff_hz: 260}", FAST, "{processor: lowpass, cutoff_hz: 4200}", "{processor: reverb, wet: 0.2, decay_seconds: 1.6}"],
    "knock": ["{processor: highpass, cutoff_hz: 240}", FAST, "{processor: reverb, wet: 0.16, decay_seconds: 1.4}"],
}
PLACE = {"guitar": -0.12, "horns": 0.2, "rhodes": 0.3, "picking": -0.45, "strings": -0.15, "cellos": 0.35, "rail": -0.3, "knock": 0.5}
groups = "\n".join(f"    {g}:\n      chain:\n" + "".join(f"        - {step}\n" for step in chain)
                   + f"        - {{processor: gain, gain_db: {GAIN[g]}}}"
                   + (f"\n        - {{processor: balance, position: {PLACE[g]}}}" if g in PLACE else "") for g, chain in CHAIN.items())
write_score(OUT, f"""schema: ambition.musicir.v3
id: one_click_missing
title: One Click Missing
description: >-
  Wide country with a train beat for the High Belt: A major at 96 BPM. The
  wheels click in pairs with one click left out of each bar, the band leaves
  the hole, and a knock on wood fills it. One cycle of 48 bars with no intro or
  ending. Generated by dev/compose_one_click_missing.py: edit that, not this file.
notes:
  - 'The whole file loops: bar 48 is the tune that leads back into bar 1.'
seed: 1974
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: A major
end: {{bar: 49, beat: 1}}
form:
  - {{id: ride, from: {{bar: 1, beat: 1}}, to: {{bar: 9, beat: 1}}, energy: 0.55, density: 0.55, loopable: true, role: 'the guitar has the tune'}}
  - {{id: ride_2, from: {{bar: 9, beat: 1}}, to: {{bar: 17, beat: 1}}, energy: 0.6, density: 0.6, loopable: true, role: 'the cellos answer'}}
  - {{id: span, from: {{bar: 17, beat: 1}}, to: {{bar: 25, beat: 1}}, energy: 0.7, density: 0.65, loopable: true, role: 'the horns and the violins, wide'}}
  - {{id: window, from: {{bar: 25, beat: 1}}, to: {{bar: 33, beat: 1}}, energy: 0.5, density: 0.45, loopable: true, role: 'the electric piano, and two stops for the knock'}}
  - {{id: ride_3, from: {{bar: 33, beat: 1}}, to: {{bar: 41, beat: 1}}, energy: 0.7, density: 0.7, loopable: true, role: 'the tune under falling violins'}}
  - {{id: home, from: {{bar: 41, beat: 1}}, to: {{bar: 49, beat: 1}}, energy: 0.6, density: 0.6, loopable: true, role: 'horns, then guitar, into bar 1'}}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(CHORDS)}]
instruments:
{instruments}
parts:
{parts}
processing:
  groups:
{groups}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 28}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 20.0, release_ms: 150.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
""")
print(f"wrote {OUT}: 48 bars, {192 * 60 / BPM:.0f} s")
