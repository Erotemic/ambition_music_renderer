"""Shatter the Iron Sky: an evil thrash combat loop, executed. Writes its MusicIR v3 score:

    python3 dev/compose_shatter_the_iron_sky.py scores/active/shatter_the_iron_sky.music.yaml

The first version (scores/archive/shatter_the_iron_sky_v1.music.yaml) was a
104-bar thrash loop with E, F and B-flat power chords and an eight-bar shred
solo; Jon gave it 3.1: "Honestly, I thought I deleted this song. It never
got there, had an idea, but it doesn't execute it well, needs major
revision." The idea stays (E Phrygian, the flat second and the tritone as
the evil) and the execution is new and tight, on the guitars and chains of
Glider Gun: a galloping sixteenth riff that bites on F and B-flat, a
twin-lead hook in Phrygian thirds over a double-kick, a half-time
breakdown under a men's choir, a shred solo that always lands, and the hook
again. 1:14, and every section earns its bars.

168 BPM, 4/4. E Phrygian. 52 bars; the whole file loops.
  intro     1-4    the choir and the toms; the riff comes in alone
  verse     5-12   the riff, the band
  verse2   13-20   the riff, the lead stabbing the flat second
  hook     21-28   twin leads over a double kick
  break    29-32   half time, the choir on F
  solo     33-40   the shred solo over the riff
  hook2    41-48   the hook, everything
  outro    49-52   the riff, F to E, back to the top
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 168
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120512)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, RIDE, RIDE_BELL, CRASH, CRASH2, CHINA = 36, 38, 42, 46, 51, 53, 49, 57, 52
TOMS = (48, 47, 45, 41)
TOP = 81  # A5: no lead note above it
PHRYGIAN = ["E", "F", "G", "A", "B", "C", "D"]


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


FORM = [("intro", 1, 5), ("verse", 5, 13), ("verse2", 13, 21), ("hook", 21, 29), ("break", 29, 33),
        ("solo", 33, 41), ("hook2", 41, 49), ("outro", 49, 53)]
END_BAR = 53
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
HOOK_CH = ["Em", "G", "F", "Em"] * 2
HARMONY = {"intro": ["E5"] * 4, "verse": ["E5"] * 8, "verse2": ["E5"] * 8, "hook": HOOK_CH,
           "break": ["E5", "F5", "E5", "F5"], "solo": ["E5"] * 8, "hook2": HOOK_CH, "outro": ["E5", "E5", "F5", "E5"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"E5": ("E", "B"), "F5": ("F", "C"), "Em": ("E", "G", "B"), "G": ("G", "B", "D"), "F": ("F", "A", "C")}

#: The riff (two bars) on a sixteenth grid: "c" a palm-muted E, a name a power chord on that root.
RIFF = [["c", "c", "c", "c", "F", "-", "c", "c", "c", "c", "c", "c", "Bb", "-", "A", "-"],
        ["c", "c", "c", "c", "G", "-", "F", "-", "c", "c", "c", "c", "C", "-", "B", "-"]]
#: The hook (four bars), the lead; the twin plays it a Phrygian third under. (beat, beats, note)
HOOK = [
    [(0, F(1, 2), "E5"), (F(1, 2), F(1, 2), "F5"), (1, 1, "E5"), (2, F(1, 2), "B4"), (F(5, 2), F(1, 2), "C5"), (3, 1, "B4")],
    [(0, F(1, 2), "G4"), (F(1, 2), F(1, 2), "A4"), (1, F(1, 2), "B4"), (F(3, 2), F(1, 2), "A4"), (2, 2, "G4")],
    [(0, F(1, 2), "A4"), (F(1, 2), F(1, 2), "C5"), (1, 1, "F5"), (2, F(1, 2), "E5"), (F(5, 2), F(1, 2), "C5"), (3, 1, "A4")],
    [(0, F(1, 2), "B4"), (F(1, 2), F(1, 2), "A4"), (1, F(1, 2), "G4"), (F(3, 2), F(1, 2), "F4"), (2, 2, "E4")],
]

rhythm_l = Clip(0.002, 4, midi("E2"), midi("E4"))
rhythm_r = Clip(0.002, 4, midi("E2"), midi("E4"))
lead = Clip(0.002, 3, midi("E3"), TOP)
twin = Clip(0.002, 3, midi("E3"), TOP)
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
choir = Clip(0.004, 3, midi("C3"), midi("E4"))
kit = Clip(0.002, 4, 35, 59)


def phrygian_below(key: int, steps: int = 2) -> int:
    """The E Phrygian note `steps` scale steps under `key`."""
    pcs = sorted(NOTE[x] for x in PHRYGIAN)
    p = key
    count = 0
    while count < steps:
        p -= 1
        if p % 12 in pcs:
            count += 1
    return p


def scale_run(start: str, count: int, direction: int) -> list[int]:
    pcs = {NOTE[x] for x in PHRYGIAN}
    out, p = [midi(start)], midi(start)
    while len(out) < count:
        p += direction
        if p % 12 in pcs:
            out.append(p)
    return out


def play_riff(n: int, vel: int, sparse: bool = False, pedal: bool = False):
    cell = RIFF[(n - 1) % 2]
    e2 = midi("E2")
    for s, slot in enumerate(cell):
        at = T(n) + F(s, 4)
        if slot == "-":
            continue
        if pedal and slot != "c":  # under the solo: the E pedal only, the accents left to the lead
            slot = "c"
        if slot == "c":
            if sparse and s % 4:
                continue
            for clip in (rhythm_l, rhythm_r):
                clip.note(at, F(1, 6), [e2, e2 + 7], vel - 18)
            bass.note(at, F(1, 5), midi("E1"), vel - 10)
        else:
            root = next(p for p in range(e2, e2 + 12) if p % 12 == NOTE[slot])
            fifth = 6 if slot == "B" else 7  # B takes F, its flat fifth: Phrygian, and the thrash tritone
            for clip in (rhythm_l, rhythm_r):
                clip.note(at, F(2, 5), [root, root + fifth, root + 12], vel)
            bass.note(at, F(2, 5), root - 12, vel)


def hook(n: int, k: int, vel: int):
    for beat, length, name in HOOK[k % 4]:
        key = midi(name)
        lead.note(T(n) + beat, F(length) * F(9, 10), key, vel + (6 if F(beat) % 1 == 0 else 0))
        twin.note(T(n) + beat, F(length) * F(9, 10), phrygian_below(key), vel - 6)


# ---- The guitars and the choir ---------------------------------------------------------------------
for name, a, b in FORM:
    for k in range(b - a):
        n, chord = a + k, PROG[a + k - 1]
        if name == "intro":
            length = F(39, 10) if k < 2 else F(1)  # once the riff is in, the choir only marks the downbeat
            choir.note(T(n), length, [midi("E3"), midi("B3")] if k % 2 == 0 else [midi("F3"), midi("C4")], 84 + 4 * k)
            if k >= 2:
                play_riff(n, 100)
        if name in ("verse", "verse2", "solo", "outro"):
            play_riff(n, 104, pedal=name == "solo")
            if name == "verse2" and k % 2 == 1:  # the lead stabs the flat second
                for beat in (3, F(7, 2)):
                    lead.note(T(n) + beat, F(2, 5), midi("F5") if beat == 3 else midi("E5"), 100)
        if name in ("hook", "hook2"):
            hook(n, k, 100 if name == "hook" else 106)
            root = {"Em": "E2", "G": "G2", "F": "F2"}[chord]
            r = midi(root)
            for s in range(0, 16, 2):  # the rhythm guitars chug the hook's chords in eighths
                for clip in (rhythm_l, rhythm_r):
                    clip.note(T(n) + F(s, 4), F(1, 5) if s % 8 else F(2, 5), [r, r + 7, r + 12], 100 if s % 8 == 0 else 84)
                bass.note(T(n) + F(s, 4), F(1, 4), r - 12, 98)
            if name == "hook2":
                choir.note(T(n), F(39, 10), [r + 12, r + 19], 88)
        if name == "break":
            r = midi("E2") if chord == "E5" else midi("F2")
            for at, length in ((0, F(3, 4)), (F(3, 4), F(1, 4)), (F(3, 2), F(1, 2)), (3, F(1, 2)), (F(7, 2), F(1, 4))):
                for clip in (rhythm_l, rhythm_r):
                    clip.note(T(n) + at, length * F(9, 10), [r, r + 7, r + 12], 106)
                bass.note(T(n) + at, length * F(9, 10), r - 12, 104)
            choir.note(T(n), F(39, 10), [r + 12, r + 19], 96)

# ---- The solo: runs that always land ----
SOLO = [("E4", 16, 1, "B4"), ("A5", 12, -1, "E5"), ("B4", 12, 1, "F5"), ("G5", 16, -1, "E5"),
        ("E5", 8, 1, "B5"), ("A5", 16, -1, "C5"), ("C5", 12, 1, "A5"), ("A5", 8, -1, "E5")]
for k, (start, count, direction, land) in enumerate(SOLO):
    n = START["solo"] + k
    notes = scale_run(start, count, direction)
    notes = [p for p in notes if p <= TOP]
    for i, p in enumerate(notes):
        lead.note(T(n) + F(i, 4), F(1, 5), p, 96 + (8 if i % 4 == 0 else 0))
    rest = F(len(notes), 4)
    land_key = min(midi(land), TOP)
    if rest < 4:
        lead.note(T(n) + rest, (4 - rest) * F(9, 10), land_key, 108)

# ---- The kit ----
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    k = n - START[section]
    if section == "intro":
        for i in range(4):
            kit.note(t + i, F(1, 2), TOMS[3 - (i + k) % 4], 80 + 6 * k)
        if k == 3:
            for i in range(8):
                kit.note(t + 2 + F(i, 4), F(1, 4), SNARE, 84 + 4 * i)
        continue
    if section == "break":
        kit.note(t, F(1, 2), KICK, 110)
        kit.note(t + F(3, 4), F(1, 4), KICK, 96)
        kit.note(t + F(3, 2), F(1, 2), KICK, 104)
        kit.note(t + 2, F(1, 2), SNARE, 112)
        for q in range(4):
            kit.note(t + q, F(1, 2), CHINA, 84 if q % 2 == 0 else 70)
        continue
    double = section in ("hook", "hook2")
    if double:
        for s in range(16):
            kit.note(t + F(s, 4), F(1, 6), KICK, 92 if s % 4 == 0 else 80)
        for pos in (1, 3):
            kit.note(t + pos, F(1, 2), SNARE, 110)
        for q in range(4):
            kit.note(t + q, F(1, 2), RIDE_BELL if q % 2 else RIDE, 84)
    else:  # the thrash skank: kick on the beat, snare on the "and"
        for e in range(8):
            if e % 2 == 0:
                kit.note(t + F(e, 2), F(1, 2), KICK, 102)
            else:
                kit.note(t + F(e, 2), F(1, 2), SNARE, 100)
            kit.note(t + F(e, 2), F(1, 4), HAT, 78 if e % 2 == 0 else 64)
    if k == 0 or (double and k == 4):
        kit.note(t, F(2), CRASH if k == 0 else CRASH2, 108)
    if (section in ("verse", "verse2", "solo", "hook", "hook2") and k == 7) or (section == "outro" and k == 3):
        for i, tom in enumerate(TOMS):
            kit.note(t + 2 + F(i, 2), F(1, 4), tom, 96 + 3 * i)

ALL = {"rhythm_l": rhythm_l, "rhythm_r": rhythm_r, "lead": lead, "twin": twin, "bass": bass, "choir": choir, "kit": kit}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
for clip in (lead, twin):
    assert max(max(p) for _, _, p, _ in clip.events) <= TOP, "no lead note above A5"


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


# The guitars' chains are Glider Gun's (dev/compose_glider_gun.py), Jon's 9.5.
HIGH_GAIN = """        - processor: pedalboard
          effects:
            - {effect: gain, gain_db: %(pre)s}
            - {effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.62
          params: {fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.66
          params: {P6v: 0.82, Middle: 0.56, Bass: 0.56, Treble: 0.6, WET_DRY: 66.0, GAIN: -1.0}"""

RHYTHM_TAIL = """        - {{processor: highpass, cutoff_hz: 85}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 1500, q: 0.9, db: 1.5}}
            - {{type: peak, hz: 3400, q: 1.2, db: -3.0}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 6800}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 2.5, attack_ms: 6.0, release_ms: 80.0}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

LEAD_TAIL = """        - {{processor: highpass, cutoff_hz: 120}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 700, q: 0.8, db: 1.5}}
            - {{type: peak, hz: 3000, q: 0.8, db: -3.5}}
            - {{type: peak, hz: 4130, q: 3.0, db: -3.0}}
            - {{type: peak, hz: 4920, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5600}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 7.0, release_ms: 90.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 268, feedback: 0.2, mix: 0.14}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

GUITAR = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
BLACK = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"rhythm": 0.0, "lead": 3.0, "twin": 1.0, "bass": -2.0, "choir": 1.5, "kit": -3.5}

ENERGY = {"intro": 0.6, "verse": 0.85, "verse2": 0.9, "hook": 0.95, "break": 0.8, "solo": 0.95, "hook2": 1.0, "outro": 0.85}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.85, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: shatter_the_iron_sky
title: Shatter the Iron Sky
description: >-
  An evil thrash combat loop in E Phrygian at 168 BPM, on Glider Gun's
  guitars: a galloping sixteenth riff that bites on F and B-flat, a
  twin-lead hook in Phrygian thirds over a double kick, a half-time
  breakdown under a men's choir, a shred solo that always lands, and the
  hook again. Generated by dev/compose_shatter_the_iron_sky.py: edit that,
  not this file.
notes:
  - 'Form: intro 1-4, verse 5-12, verse2 13-20, hook 21-28, break 29-32, solo 33-40, hook2 41-48, outro 49-52; the whole file loops.'
  - 'E Phrygian (E F G A B C D) with the B-flat tritone in the riff; every melody is original.'
seed: 2026120512
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: E, mode: phrygian}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: rhythm_l, group: rhythm_l, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: rhythm_r, group: rhythm_r, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: lead, group: lead, program: distortion_guitar, volume: 104, pan: 64, expression: 112, {GUITAR}}}
  - {{name: twin, group: twin, program: distortion_guitar, volume: 104, pan: 64, expression: 112, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, mix_gain_db: 6.0, instrument_backend: {{kind: sfz, optional: false, library_ref: bass.growly}}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 104, pan: 64, expression: 108, instrument_backend: {{kind: sfz, optional: false, library_ref: vpo.choir_male}}}}
  - {{name: kit, group: drums, volume: 124, pan: 64, expression: 120, is_drum: true, mix_gain_db: 1.0, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.muldjord}}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
    rhythm_l:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(gain=GAIN["rhythm"], pos=-0.85)}
    rhythm_r:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(gain=GAIN["rhythm"], pos=0.85)}
    lead:
      chain:
{HIGH_GAIN % {"pre": "12.0"}}
{LEAD_TAIL.format(gain=GAIN["lead"], pos=-0.3)}
    twin:
      chain:
{HIGH_GAIN % {"pre": "12.0"}}
{LEAD_TAIL.format(gain=GAIN["twin"], pos=0.3)}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 32}}
        - processor: pedalboard
          effects:
            - {{effect: distortion, drive_db: 4.0}}
        - processor: parametric_eq
          bands:
            - {{type: low_shelf, hz: 80, q: 0.8, db: 2.0}}
            - {{type: peak, hz: 250, q: 0.9, db: -1.5}}
            - {{type: peak, hz: 900, q: 1.0, db: 1.0}}
        - {{processor: lowpass, cutoff_hz: 3200}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 15.0, release_ms: 110.0, makeup_db: 2.0}}
        - {{processor: gain, gain_db: {GAIN["bass"]}}}
    choir:
      chain:
        - {{processor: highpass, cutoff_hz: 90}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: reverb, wet: 0.28, decay_seconds: 2.6}}
        - {{processor: gain, gain_db: {GAIN["choir"]}}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 70, q: 1.0, db: 2.0}}
            - {{type: peak, hz: 400, q: 1.0, db: -2.0}}
            - {{type: peak, hz: 3500, q: 1.0, db: 1.5}}
        - {{processor: lowpass, cutoff_hz: 12500}}
        - {{processor: compressor, threshold_db: -16.0, ratio: 2.4, attack_ms: 12.0, release_ms: 80.0, makeup_db: 1.5}}
        - {{processor: gain, gain_db: {GAIN["kit"]}}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 34}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 380, q: 0.8, db: -1.5}}
      - {{processor: compressor, threshold_db: -17.0, ratio: 3.0, attack_ms: 10.0, release_ms: 90.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: reverb, wet: 0.04, decay_seconds: 1.3}}
      - {{processor: stereo_width, amount: 0.06}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.92, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    band: [rhythm_l, rhythm_r, bass, drums]
    keys: [choir]
    lead: [lead, twin]
  sections:
    - {{id: fight, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
