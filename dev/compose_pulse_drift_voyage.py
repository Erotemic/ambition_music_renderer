"""Pulse Drift Voyage: the water world's rooms, and the default for any encounter
that names no track of its own. Writes its MusicIR v3 score:

    python3 dev/compose_pulse_drift_voyage.py scores/active/pulse_drift_voyage.music.yaml

Surf rock in A Lydian. The first version (scores/archive/pulse_drift_voyage_v1.music.yaml,
a General MIDI lo-fi score) drifted on electric piano, pads, vibraphone and
flute with tunes that ran up the major-seventh chord; Jon (5.0): "This feels
very boring to me." It plays under water rooms and under fights, so it
should move: a clean guitar picks a tune of long tremolo notes through a
spring-drenched amp, the harmony leans on the Lydian B over an A pedal (the
water's shimmer), a rhythm guitar chops two and four, a low twang riff
takes the bridge, and a kit drives on the toms. The vibraphone stays from
the old cue as the tune's glimmer in the last pass. Every melody is
original.

152 BPM, 4/4. A Lydian. 48 bars, 1:16; the whole file loops.
  intro      1-4    toms, bass, the riff's first bars
  wave       5-20   the tune, twice
  undertow  21-28   C#m D C#m D Bm E A E: the low twang riff, the lead resting
  wave2     29-44   the tune with the vibraphone and the crash
  shore     45-48   the chops and the bass, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 152
OUT = Path(sys.argv[1])
rng = random.Random(202605073)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 51, 41, 45, 48
TAMB = 60  # VCSL Tambourine 1 (the Muldjord kit has none)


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


FORM = [("intro", 1, 5), ("wave", 5, 21), ("undertow", 21, 29), ("wave2", 29, 45), ("shore", 45, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
WAVE = ["A", "B/A", "Amaj7", "B/A", "F#m", "D", "E", "E"]
WAVE_HOME = WAVE[:7] + ["A"]
HARMONY = {"intro": ["A", "A", "B/A", "E"], "wave": WAVE + WAVE_HOME,
           "undertow": ["C#m", "D", "C#m", "D", "Bm", "E", "A", "E"], "wave2": WAVE + WAVE_HOME,
           "shore": ["A", "B/A", "A", "E"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"A": ("A", "C#", "E"), "Amaj7": ("A", "C#", "E", "G#"), "B/A": ("B", "D#", "F#"), "F#m": ("F#", "A", "C#"), "D": ("D", "F#", "A"),
         "E": ("E", "G#", "B"), "C#m": ("C#", "E", "G#"), "Bm": ("B", "D", "F#")}
BASS_NOTE = {"B/A": "A"}

#: The tune: long notes picked in tremolo, a short note between. (beat, length, note)
TUNE = [
    [(0, 2, "E5"), (2, 1, "C#5"), (3, 1, "E5")],
    [(0, 2, "F#5"), (2, 1, "D#5"), (3, 1, "F#5")],
    [(0, 2, "G#5"), (2, 1, "E5"), (3, 1, "C#5")],
    [(0, 3, "D#5"), (3, 1, "B4")],
    [(0, 2, "C#5"), (2, 1, "A4"), (3, 1, "C#5")],
    [(0, F(3, 2), "D5"), (F(3, 2), F(1, 2), "F#5"), (2, 2, "A5")],
    [(0, F(3, 2), "G#5"), (F(3, 2), F(1, 2), "F#5"), (2, 1, "E5"), (3, 1, "B4")],
    [(0, 4, "E5")],
]
TUNE_HOME = TUNE[:7] + [[(0, 3, "A4"), (3, 1, "E5")]]
#: The twang riff of the undertow: eighths on the low strings, offsets from the chord's root, its
#: third minor or major with the chord.
RIFF = {"minor": [0, 0, 3, 5, 7, 5, 3, 0], "major": [0, 0, 4, 5, 7, 5, 4, 0]}

lead = Clip(0.002, 3, midi("E3"), midi("A5"))
vibes = Clip(0.0, 3, midi("F3"), midi("F6"))
rhythm = Clip(0.002, 4, midi("E3"), midi("E5"))
twang = Clip(0.002, 4, midi("E2"), midi("E4"))
bass = Clip(0.002, 3, midi("E1"), midi("A3"))
kit = Clip(0.002, 4, 35, 59)
tamb = Clip(0.002, 4, TAMB, TAMB)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def at_or_above(name: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[name])


def tremolo(clip: Clip, start: F, length: F, key: int, vel: int):
    """A long note picked in sixteenths, the down strokes a little harder; short notes are one stroke."""
    if length < 1:
        clip.note(start, length * F(9, 10), key, vel)
        return
    steps = int(length * 4)
    for i in range(steps):
        clip.note(start + F(i, 4), F(1, 5), key, vel - (0 if i % 2 == 0 else 10) - (6 if i % 4 else 0) + 6)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("wave", "wave2"):
        for k in range(b - a):
            n = a + k
            bar = (TUNE if k < 8 else TUNE_HOME)[k % 8]
            for beat, length, note in bar:
                tremolo(lead, T(n) + beat, F(length), midi(note), 92 if name == "wave2" else 86)
                if name == "wave2":
                    vibes.note(T(n) + beat, min(F(length), F(3, 2)), midi(note), 70)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    last_bar = any(b == n + 1 for _, _, b in FORM)
    bass_name = BASS_NOTE.get(chord, CHORD[chord][0])
    r = at_or_above(bass_name, "E1")
    if r < midi("A1"):
        r += 12
    # The bass: driving eighths, the root with the fifth (or the line's step) on the and of four.
    fifth = r + 7 if (r + 7) % 12 in {NOTE[x] for x in CHORD[chord]} else r + 12
    for i in range(8):
        bass.note(t + F(i, 2), F(2, 5), fifth if i == 7 else r + (12 if i == 4 else 0), 98 if i in (0, 4) else 84)
    # The rhythm guitar: a chord chopped on two and four with a push on the and of four.
    if section not in ("intro",):
        triad = tones(chord, midi("B3"), midi("E5"))[:3]
        for at, vel in ((1, 86), (3, 86), (F(7, 2), 70)):
            rhythm.note(t + at, F(1, 3), triad, vel)
    # The twang riff: the undertow's, and the intro's last two bars.
    if section == "undertow" or (section == "intro" and n >= 3):
        g = at_or_above(CHORD[chord][0], "E2")
        for i, off in enumerate(RIFF["minor" if chord.endswith("m") else "major"]):
            twang.note(t + F(i, 2), F(1, 3), g + off, 96 if i in (0, 4) else 82)
    # The kit: the surf beat, kick on one and three with a push, snare two and four, tom fills.
    if section == "intro" and n <= 2:
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), FLOOR if i % 2 == 0 else MID, 92 if i % 2 == 0 else 78)
        continue
    for at in (0, F(3, 2), 2):
        kit.note(t + at, F(1, 2), KICK, 104 if at == 0 else 94)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 2), SNARE, 100)
    cymbal = RIDE if section == "wave2" else HAT
    for i in range(8):
        if last_bar and i >= 4:
            break
        kit.note(t + F(i, 2), F(1, 4), cymbal, 74 if i % 2 == 0 else 56)
    if section in ("wave", "wave2"):
        for i in (1, 3, 5, 7):  # the tambourine on the off-eighths
            tamb.note(t + F(i, 2), F(1, 4), TAMB, 70)
    if k == 0 and section != "intro" or (section == "wave2" and k % 4 == 0):
        kit.note(t, F(2), CRASH, 100)
    if last_bar:
        for j, drum in enumerate([HIGH, HIGH, MID, MID, FLOOR, FLOOR, SNARE, SNARE]):
            kit.note(t + 2 + F(j, 4), F(1, 4), drum, 82 + 4 * j)

for clip in (lead, vibes, rhythm, twang, bass, kit, tamb):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
EMILY = "instrument_backend: {kind: sfz, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
BABY_BLUE = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz'}"
VIBES = "instrument_backend: {kind: sfz, sfz_glob: '**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 6.0, "vibes": 0.0, "rhythm": 0.0, "twang": 4.0, "bass": -2.0, "kit": -2.0, "tamb": -2.0}

SURF = """        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: {drive}, Tone: 0.6, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: {hp}}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2800, q: 0.8, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5200}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 5.0, release_ms: 90.0, makeup_db: 2.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 118, feedback: 0.12, mix: {slap}}}
        - {{processor: reverb, wet: {wet}, decay_seconds: 2.6}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""


def plain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


def group(name: str, body: str) -> str:
    return f"    {name}:\n      chain:\n{body}"


form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: 0.75, loopable: true, role: '{name}'}}"
    for (name, a, b), e in zip(FORM, (0.7, 0.8, 0.75, 0.9, 0.7)))

score = f"""schema: ambition.musicir.v3
id: pulse_drift_voyage
title: Pulse Drift Voyage
description: >-
  The water world, and the default for encounters with no track of their
  own: surf rock in A Lydian at 152 BPM. A clean guitar picks long tremolo
  notes through a spring-drenched amp, the Lydian B shimmers over an A
  pedal, a rhythm guitar chops two and four, a low twang riff takes the
  bridge, the kit drives on the toms, and the vibraphone doubles the tune's
  last pass. Generated by dev/compose_pulse_drift_voyage.py: edit that, not
  this file.
notes:
  - 'Form: intro 1-4, wave 5-20, undertow 21-28, wave2 29-44, shore 45-48; the whole file loops.'
  - 'Every melody is original.'
seed: 202605073
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: A lydian
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: lead, program: clean_guitar, volume: 104, pan: 56, expression: 112, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 96, pan: 84, expression: 100, {VIBES}}}
  - {{name: rhythm, group: rhythm, program: clean_guitar, volume: 100, pan: 30, expression: 106, {EMILY}}}
  - {{name: twang, group: twang, program: clean_guitar, volume: 104, pan: 72, expression: 110, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 114, {BABY_BLUE}}}
  - {{name: kit, group: kit, is_drum: true, volume: 116, pan: 64, expression: 114, {sfz("drums.muldjord")}}}
  - {{name: tamb, group: tamb, is_drum: true, volume: 100, pan: 80, expression: 100, instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Tambourine 1.sfz', settings: {{fold_to_range: false}}}}}}
parts:
{part("lead_part", "lead", lead)}
{part("vibes_part", "vibes", vibes)}
{part("rhythm_part", "rhythm", rhythm)}
{part("twang_part", "twang", twang)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("tamb_part", "tamb", tamb)}
processing:
  groups:
{group("lead", SURF.format(drive=0.32, hp=150, slap=0.12, wet=0.36, gain=GAIN["lead"], pos=-0.05))}
{group("twang", SURF.format(drive=0.42, hp=80, slap=0.18, wet=0.3, gain=GAIN["twang"], pos=0.35))}
{group("rhythm", SURF.format(drive=0.28, hp=180, slap=0.0, wet=0.22, gain=GAIN["rhythm"], pos=-0.45))}
{plain("vibes", 200, 0.3, 2.4, 7000, 0.45)}
{plain("bass", 35, 0.05, 1.0, 3500)}
{plain("kit", 30, 0.14, 1.4, 11000)}
{plain("tamb", 400, 0.2, 1.6, 0, 0.4)}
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
    bed: [rhythm, twang, bass, kit, tamb]
    tune: [lead, vibes]
  sections:
    - {{id: voyage, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
