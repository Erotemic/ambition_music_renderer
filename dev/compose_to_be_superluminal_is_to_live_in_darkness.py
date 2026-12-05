"""To Be Superluminal Is to Live in Darkness: Sanic's act 3. Writes its MusicIR
v3 score:

    python3 dev/compose_to_be_superluminal_is_to_live_in_darkness.py \\
        scores/active/to_be_superluminal_is_to_live_in_darkness.music.yaml

Outrunning the light cone: past the speed of seeing, speed is not
brightness but isolation. The first version
(scores/archive/to_be_superluminal_is_to_live_in_darkness_v1.music.yaml, a
General MIDI score by GPT-5.6) had the feel: B minor at 160, everything
moving in 3+3+2, a fast pulse under a dark pad. Jon (4.9): "this seems to
suffer from that default LLM melody, but the feel is kinda interesting."
Its tunes ran up and down the chord in even eighths. Here the feel stays
and the tune is new: long notes in the 3+3+2 itself (dotted quarter,
dotted quarter, quarter), so the melody moves slower than everything
under it, falling through each chord and leaping at the end of the bar.
The umbra section turns to a low riff that leans on the Phrygian C, and
the old signal motif (B F# A E) is the lead's call into the dark.

160 BPM, 4/4 felt as 3+3+2. B minor. 48 bars, 1:12; the whole file loops.
  intro          1-4    the pulse, the pad, the hats
  cone           5-20   the tune, twice; the second time twinned in thirds
  umbra         21-28   half time, the low riff, the choir, the signal
  superluminal  29-44   the tune over everything, the kick in 3+3+2
  afterimage    45-48   the pulse and the signal, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 160
OUT = Path(sys.argv[1])
rng = random.Random(2026071201)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 51, 41, 45, 48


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


FORM = [("intro", 1, 5), ("cone", 5, 21), ("umbra", 21, 29), ("superluminal", 29, 45), ("afterimage", 45, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
CONE = ["Bm", "G", "D", "A", "Bm", "G", "Em", "F#"]
UMBRA = ["Bm", "C", "Bm", "C", "G", "A", "F#", "F#"]
HARMONY = {"intro": ["Bm", "Bm", "G", "F#"], "cone": CONE * 2, "umbra": UMBRA, "superluminal": CONE * 2,
           "afterimage": ["Bm", "G", "Em", "F#"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Bm": ("B", "D", "F#"), "G": ("G", "B", "D"), "D": ("D", "F#", "A"), "A": ("A", "C#", "E"),
         "Em": ("E", "G", "B"), "F#": ("F#", "A#", "C#"), "C": ("C", "E", "G")}
#: The 3+3+2 of the whole cue, in beats.
GROUP = [F(0), F(3, 2), F(3)]
LENGTH = [F(3, 2), F(3, 2), F(1)]

#: The tune: three notes a bar on the 3+3+2, falling through the chord and leaping at the bar's end.
TUNE = [["F#5", "E5", "D5"], ["B4", "D5", "G5"], ["F#5", "E5", "D5"], ["C#5", "E5", "A5"],
        ["A5", "F#5", "D5"], ["B4", "D5", "E5"], ["G5", "F#5", "E5"], ["A#4", "C#5", "F#5"]]
#: The signal, the old cue's code: a lead's call into the dark at the end of a phrase.
SIGNAL = [(0, F(1, 4), "B4"), (F(1, 4), F(1, 4), "F#4"), (F(1, 2), F(1, 2), "A4"), (1, F(3), "E4")]
#: The umbra riff, eighths in 3+3+2 offsets from the root: on B it climbs to the flat fifth, on the
#: Phrygian C it falls back by the half step to B; the other chords take root and fifth.
RIFF = {"B": [0, 0, 0, 3, 3, 3, 5, 6], "C": [0, 0, 0, 4, 4, 4, 0, -1]}
FIFTHS = [0, 0, 0, 7, 7, 7, 12, 12]

lead = Clip(0.002, 3, midi("E3"), midi("A5"))
twin = Clip(0.002, 3, midi("E3"), midi("A5"))
pulse = Clip(0.001, 3, midi("E2"), midi("E5"))
riff = Clip(0.002, 4, midi("E2"), midi("A5"))
bass = Clip(0.002, 3, midi("E1"), midi("A3"))
strings = Clip(0.004, 2, midi("C2"), midi("B5"))
choir = Clip(0.006, 2, midi("C3"), midi("E4"))
kit = Clip(0.002, 4, 35, 59)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


B_MINOR = {NOTE[x] for x in ("B", "C#", "D", "E", "F#", "G", "A")}


def third_below(pitch: int, chord: str) -> int:
    """The chord tone three to seven half steps under a tune note, else the B minor third under it."""
    for d in (3, 4, 5, 7):
        if (pitch - d) % 12 in {NOTE[x] for x in CHORD[chord]}:
            return pitch - d
    return next(pitch - d for d in (3, 4) if (pitch - d) % 12 in B_MINOR)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("cone", "superluminal"):
        for k in range(b - a):
            n = a + k
            notes = TUNE[k % 8]
            second = k >= 8
            for j, note in enumerate(notes):
                vel = (88 if name == "cone" else 96) + (6 if j == 0 else 0)
                key = midi(note)
                lead.note(T(n) + GROUP[j], LENGTH[j] * F(19, 20), key, vel)
                if second or name == "superluminal":
                    twin.note(T(n) + GROUP[j], LENGTH[j] * F(19, 20), third_below(key, PROG[n - 1]), vel - 10)
    if name == "umbra":
        for k in (3, 7):
            for at, length, note in SIGNAL:
                lead.note(T(a + k) + at, length * F(9, 10), midi(note), 86)
    if name == "afterimage":
        for at, length, note in SIGNAL:
            lead.note(T(a + 2) + at, length * F(9, 10), midi(note), 78)
for at, length, note in SIGNAL:  # the intro's call
    lead.note(T(3) + at, length * F(9, 10), midi(note), 74)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    last_bar = any(b == n + 1 for _, _, b in FORM)
    r = root_at(chord, "E1")
    if r < midi("G1"):
        r += 12
    # The pulse: the chord broken in eighths on a clean guitar, accents on the 3+3+2; the delay
    # doubles it to sixteenths.
    ts = tones(chord, midi("F#3"), midi("D5"))[:4]
    if section != "umbra":
        for i, j in enumerate([0, 2, 1, 3, 2, 1, 3, 2]):
            pulse.note(t + F(i, 2), F(2, 5), ts[j], 72 + (10 if i in (0, 3, 6) else 0))
    else:
        for i in (0, 3, 6):
            pulse.note(t + F(i, 2), F(2, 5), ts[0], 70)
    # The bass: the root on the 3+3+2, the octave between.
    if section == "umbra":
        for i, off in enumerate(RIFF.get(CHORD[chord][0], FIFTHS)):
            bass.note(t + F(i, 2), F(2, 5), r + off, 96 if i in (0, 3, 6) else 82)
            g = root_at(chord, "E2") + off
            riff.note(t + F(i, 2), F(1, 3), [g, g + 12], 92 if i in (0, 3, 6) else 72)  # octaves, not fifths
    else:
        for i in range(8):
            key = r if i in (0, 3, 6) else r + 12 if i in (2, 5) else r
            bass.note(t + F(i, 2), F(2, 5), key, 98 if i in (0, 3, 6) else 80)
    # The pad: strings low and dark; the choir under the umbra.
    pad = tones(chord, midi("B2"), midi("F#4"))[:3]
    if section == "umbra":  # with the choir, it lets go before the riff's last group
        strings.note(t, F(29, 10), pad, 64)
    elif section != "superluminal":
        strings.note(t, F(39, 10), pad, 58 if section == "intro" or section == "afterimage" else 64)
    else:
        strings.note(t, F(39, 10), tones(chord, midi("D4"), midi("B5"))[:3], 62)
    if section == "umbra":
        # The choir lets go before the riff's last group, which leans off the chord.
        choir.note(t, F(29, 10), tones(chord, midi("D3"), midi("D4"))[:3], 70)
    # The kit: kick on the 3+3+2, snare on two and four; half time in the umbra.
    if section == "umbra":
        kit.note(t, F(1, 2), KICK, 104)
        kit.note(t + F(3, 2), F(1, 2), KICK, 90)
        kit.note(t + 2, F(1, 2), SNARE, 100)
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), RIDE, 66 if i % 2 == 0 else 50)
    elif section in ("intro", "afterimage"):
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), HAT, 66 if i in (0, 3, 6) else 48)
        if section == "afterimage" or n >= 3:
            kit.note(t, F(1, 2), KICK, 96)
            kit.note(t + F(3, 2), F(1, 2), KICK, 86)
    else:
        for at in GROUP:
            kit.note(t + at, F(1, 2), KICK, 106 if at == 0 else 96)
        for beat in (1, 3):
            kit.note(t + beat, F(1, 2), SNARE, 102 if section == "superluminal" else 96)
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), HAT, 74 if i in (0, 3, 6) else 54)
            if section == "superluminal" and i % 2 == 1:
                kit.note(t + F(i, 2) + F(1, 4), F(1, 8), HAT, 44)
    if k == 0 and section != "intro":
        kit.note(t, F(2), CRASH, 102)
    if last_bar and section != "afterimage":
        for j, drum in enumerate([SNARE, SNARE, SNARE, HIGH, HIGH, MID, FLOOR, FLOOR]):
            kit.note(t + 2 + F(j, 4), F(1, 4), drum, 82 + 4 * j)

for clip in (lead, twin, pulse, riff, bass, strings, choir, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


EMILY = "instrument_backend: {kind: sfz, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
BLACK = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 4.0, "twin": 1.0, "pulse": 8.0, "riff": -4.0, "bass": 3.0, "strings": 2.0, "choir": 0.0, "kit": -1.0}

HIGH_GAIN = """        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 6.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.62
          params: {{fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.66
          params: {{P6v: 0.82, Middle: 0.58, Bass: 0.52, Treble: 0.54, WET_DRY: 66.0, GAIN: -1.0}}
        - {{processor: highpass, cutoff_hz: {hp}}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 3000, q: 0.8, db: -5.0}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: {lp}}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 7.0, release_ms: 90.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 375, feedback: 0.24, mix: {mix}}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 2.4}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

PULSE = f"""    pulse:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.3, Tone: 0.5, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 160}}
        - {{processor: lowpass, cutoff_hz: 4800}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 3.0, attack_ms: 4.0, release_ms: 80.0, makeup_db: 2.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 281, feedback: 0.32, mix: 0.32}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 2.0}}
        - {{processor: gain, gain_db: {GAIN["pulse"]}}}
        - {{processor: balance, position: 0.35}}"""


def plain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: 0.75, loopable: true, role: '{name}'}}"
    for (name, a, b), e in zip(FORM, (0.6, 0.8, 0.65, 0.95, 0.6)))

score = f"""schema: ambition.musicir.v3
id: to_be_superluminal_is_to_live_in_darkness
title: To Be Superluminal Is to Live in Darkness
description: >-
  Sanic's act 3: past the speed of seeing, speed is isolation. B minor at
  160 BPM, everything in 3+3+2: a clean guitar pulse doubled by its delay, a
  dark string pad, a kick on the 3+3+2, and a tune of long notes in the same
  grouping on an overdriven guitar, slower than everything under it. The
  umbra drops to half time on a low riff that leans on the Phrygian C, with
  a choir and the signal call. Generated by
  dev/compose_to_be_superluminal_is_to_live_in_darkness.py: edit that, not
  this file.
notes:
  - 'Form: intro 1-4, cone 5-20, umbra 21-28, superluminal 29-44, afterimage 45-48; the whole file loops.'
  - 'The feel and the signal motif are the first version''s; the tune is new, and every melody is original.'
seed: 2026071201
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: B minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 104, pan: 60, expression: 112, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: twin, group: twin, program: overdrive_guitar, volume: 104, pan: 76, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: pulse, group: pulse, program: clean_guitar, volume: 100, pan: 84, expression: 106, {EMILY}}}
  - {{name: riff, group: riff, program: distortion_guitar, volume: 104, pan: 24, expression: 108, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 114, pan: 64, expression: 114, {sfz("bass.growly")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 56, expression: 104, {sfz("vpo.strings")}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 96, pan: 64, expression: 100, {sfz("vpo.choir_male")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 116, pan: 64, expression: 114, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("twin_part", "twin", twin)}
{part("pulse_part", "pulse", pulse)}
{part("riff_part", "riff", riff)}
{part("bass_part", "bass", bass)}
{part("strings_part", "strings", strings)}
{part("choir_part", "choir", choir)}
{part("kit_part", "kit", kit)}
processing:
  groups:
    lead:
      chain:
{HIGH_GAIN.format(hp=120, lp=4800, mix=0.18, gain=GAIN["lead"], pos=-0.05)}
    twin:
      chain:
{HIGH_GAIN.format(hp=140, lp=4600, mix=0.12, gain=GAIN["twin"], pos=0.4)}
    riff:
      chain:
{HIGH_GAIN.format(hp=80, lp=5000, mix=0.0, gain=GAIN["riff"], pos=-0.45)}
{PULSE}
{plain("bass", 35, 0.04, 1.0, 3800)}
{plain("strings", 60, 0.34, 3.0, 6000, -0.1)}
{plain("choir", 90, 0.34, 3.0, 5500)}
{plain("kit", 30, 0.12, 1.4, 11000)}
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
    bed: [pulse, riff, bass, strings, choir, kit]
    tune: [lead, twin]
  sections:
    - {{id: darkness, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
