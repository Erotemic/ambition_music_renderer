"""Velocity, the joy of building: Sanic's highway, a climb taken at speed.
Writes its MusicIR v3 score:

    python3 dev/compose_velocity.py scores/active/velocity.music.yaml

A motorik cue: a kick on every beat, even hats, and a groove that locks at
bar one and grows only by accretion (riff, then hook, then counter, then
everything). The first version (scores/archive/velocity_v1.music.yaml, a
General MIDI synth score) pinned its riff and hook to A while the chords
moved under them, so a C# sat against every G chord, and its hook was a GM
saw lead. Its cells stay here: the riff, the hook, the counter and the
bass's octave pops, but each is written in steps of A Mixolydian from the
current chord's root, so it moves with the harmony, and the band is real:
a clean guitar on the riff and the counter, an overdriven guitar on the
hook (twinned in thirds at the top), a picked arpeggio through a
dotted-eighth delay, a crunch rhythm guitar, a bass and a kit.

150 BPM, 4/4. A Mixolydian. 40 bars, 1:04; the whole file loops, and the
coast's last bar leads to the ignition's first.
  ignition   1-4    kit, bass, the arpeggio
  flow_a     5-12   the riff locks in
  flow_b    13-20   the hook over the riff; the rhythm guitar enters
  flow_c    21-28   the hook and the counter under it
  flow_d    29-36   everything: twin hook, counter, riff, ride
  coast     37-40   the hook once more, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 150
OUT = Path(sys.argv[1])
rng = random.Random(14920577)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap.
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, FLOOR, MID = 36, 38, 42, 46, 49, 51, 41, 45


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
        keys = [pitches] if isinstance(pitches, int) else list(pitches)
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


FORM = [("ignition", 1, 5), ("flow_a", 5, 13), ("flow_b", 13, 21), ("flow_c", 21, 29), ("flow_d", 29, 37),
        ("coast", 37, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
HARMONY = {"ignition": ["A", "A", "G", "D"], "flow_a": ["A", "A", "G", "D", "A", "Em", "G", "D"],
           "flow_b": ["A", "G", "D", "A", "Bm", "Em", "G", "D"], "flow_c": ["A", "Em", "G", "D", "A", "Bm", "D", "A"],
           "flow_d": ["A", "G", "D", "A", "Bm", "Em", "G", "A"], "coast": ["A", "G", "D", "A"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"A": ["A", "C#", "E"], "G": ["G", "B", "D"], "D": ["D", "F#", "A"], "Em": ["E", "G", "B"],
         "Bm": ["B", "D", "F#"]}
#: A Mixolydian, the scale every cell steps through; over G it takes C natural, so the G chord
#: never carries the C# a tritone from its root.
MIXO = {NOTE[n] for n in ["A", "B", "C#", "D", "E", "F#", "G"]}
SCALE = {chord: MIXO for chord in CHORD} | {"G": MIXO - {NOTE["C#"]} | {NOTE["C"]}}


def step(pitch: int, steps: int, chord: str) -> int:
    """The note `steps` scale steps from `pitch` in the chord's scale."""
    scale = SCALE[chord]
    while steps > 0:
        pitch += 1
        while pitch % 12 not in scale:
            pitch += 1
        steps -= 1
    while steps < 0:
        pitch -= 1
        while pitch % 12 not in scale:
            pitch -= 1
        steps += 1
    return pitch


def nearest(pc_name: str, low: str) -> int:
    """The first `pc_name` at or above `low`."""
    base = midi(low)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[pc_name])


def tones(chord: str, low: int, high: int) -> list[int]:
    return [p for p in range(low, high + 1) if p % 12 in {NOTE[n] for n in CHORD[chord]}]


# ---- The cells, in scale steps: (step, length in beats, velocity) ----------------------------------
#: The riff: up a triad and the octave's fourth, and back down.
RIFF = [(0, F(1, 2), 96), (1, F(1, 2), 84), (2, F(1, 2), 90), (4, F(1, 2), 94), (3, F(1, 2), 86),
        (2, F(1, 2), 90), (1, F(1, 2), 84), (0, F(1, 2), 92)]
#: The hook: a leap to the fifth and a turn home.
HOOK = [(0, F(1, 2), 92), (2, F(1, 2), 88), (4, F(3, 4), 96), (3, F(1, 4), 84), (2, F(1, 2), 88),
        (1, F(1, 2), 84), (2, F(1, 2), 90), (0, F(1), 94)]
#: The counter: down from the chord's fifth, lower than the hook.
COUNTER = [(0, F(1, 2), 82), (-1, F(1, 2), 78), (-2, F(1, 2), 80), (-3, F(1, 2), 76), (-4, F(1), 80),
           (-3, F(1, 2), 76), (-2, F(1, 2), 84)]
#: The bass's cell: the root with octave pops and the fifth to close.
BASS_CELL = [0, 0, 12, 0, 0, 0, 12, 7]

riff_gtr = Clip(0.003, 3, midi("E3"), midi("A5"))
lead = Clip(0.003, 3, midi("E3"), midi("A5"))
twin = Clip(0.003, 3, midi("E3"), midi("A5"))
arp = Clip(0.002, 3, midi("E2"), midi("E5"))
rhythm = Clip(0.003, 4, midi("E2"), midi("E5"))
bass = Clip(0.002, 3, midi("E1"), midi("A3"))
kit = Clip(0.002, 4, 35, 59)


def sounding(clip: Clip, at, dur) -> set[int]:
    return {p for t, d, ps, _ in clip.events if t < at + dur and at < t + d for p in ps}


def cell(clip: Clip, n: int, notes, start: int, vel_shift: int = 0, legato=F(9, 10), twin_clip: Clip | None = None,
         under: tuple[Clip, ...] = ()):
    """Play a cell from `start` in bar n. With `under`, each note that would sit a step from a note of
    the `under` clips moves to the nearest tone of the chord clear of them."""
    chord = PROG[n - 1]
    at = T(n)
    for s, length, vel in notes:
        if at >= T(n + 1):
            break
        length = min(length, T(n + 1) - at)
        pitch = step(start, s, chord)
        if under:
            above = set().union(*(sounding(c, at, length) for c in under))
            near = sorted((p for p in tones(chord, max(clip.lo, pitch - 9), min(clip.hi, pitch + 9))
                           if not any((p - q) % 12 in (1, 2, 10, 11) for q in above)), key=lambda p: (abs(p - pitch), p))
            if any((pitch - q) % 12 in (1, 2, 10, 11) for q in above) and near:
                pitch = near[0]
        clip.note(at, length * legato, pitch, vel + vel_shift)
        if twin_clip is not None:
            twin_clip.note(at, length * legato, step(pitch, -2, chord), vel + vel_shift - 8)
        at += length


def hook_start(chord: str) -> int:
    """The chord's root between E4 and D5, so the hook tops out by A5."""
    return nearest(CHORD[chord][0], "E4")


for n in range(1, END_BAR):
    chord, section, k = PROG[n - 1], SECTION[n], (n - FORM[[f[0] for f in FORM].index(SECTION[n])][1])
    root = hook_start(chord)
    fifth = nearest(CHORD[chord][2], "B3")
    if section == "flow_a" and k % 2 == 0:
        cell(riff_gtr, n, RIFF, root)
    if section in ("flow_b", "flow_d") and k % 2 == 1:
        cell(riff_gtr, n, RIFF, root, -12)
    if section in ("flow_b", "flow_c", "flow_d", "coast") and k % 2 == 0:
        cell(lead, n, HOOK, root, 4 if section == "flow_d" else 0,
             twin_clip=twin if section == "flow_d" else None)
    if section in ("flow_c", "flow_d") and k % 2 == 0:
        cell(riff_gtr, n, COUNTER, fifth, -4, legato=F(19, 20), under=(lead, twin))

# ---- The band ------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    last_of_section = any(b == n + 1 for _, _, b in FORM)
    r = nearest(CHORD[chord][0], "E1")
    if r < midi("G1"):
        r += 12
    # The bass cell, under every bar.
    for i, iv in enumerate(BASS_CELL):
        bass.note(t + F(i, 2), F(2, 5), r + iv, 98 if i in (0, 4) else 86)
    # The arpeggio: the triad up and down in eighths, which the delay turns to sixteenths; it gives
    # flow_c and flow_d to the counter.
    ts = tones(chord, midi("A3"), midi("E5"))[:4]
    if section not in ("flow_c", "flow_d"):
        for i, j in enumerate([0, 1, 2, 3, 2, 1, 2, 3]):
            arp.note(t + F(i, 2), F(2, 5), ts[j], (62 if section == "flow_b" else 70) + (8 if i % 4 == 0 else 0))
    # The rhythm guitar: crunch power chords in eighths, from flow_b on.
    if section in ("flow_b", "flow_d", "coast"):
        g = nearest(CHORD[chord][0], "E2")
        for i in range(8):
            rhythm.note(t + F(i, 2), F(1, 3) if i % 2 else F(2, 5), [g, g + 7], 84 if i % 2 == 0 else 70)
    # The kit: motorik. A kick on every beat, snare on two and four, even hats; the ride for flow_d.
    for beat in range(4):
        kit.note(t + beat, F(1, 2), KICK, 104 if beat == 0 else 96)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 2), SNARE, 94 if section in ("flow_b", "flow_d") else 86)
    cymbal = RIDE if section == "flow_d" else HAT
    for i in range(8):
        if last_of_section and i >= 6:
            continue
        kit.note(t + F(i, 2), F(1, 4), cymbal, 74 if i % 2 == 0 else 58)
    if n in (5, 13, 21, 29, 37) or n == 1:
        kit.note(t, F(2), CRASH, 100)
    if last_of_section:
        for j, drum in enumerate([SNARE, SNARE, MID, FLOOR]):
            kit.note(t + 3 + F(j, 4), F(1, 4), drum, 80 + 4 * j)

for clip in (riff_gtr, lead, twin, arp, rhythm, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
EMILY = "instrument_backend: {kind: sfz, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
BLACK = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"
BABY_BLUE = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz'}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"riff": 6.0, "lead": 2.0, "twin": 0.0, "arp": 2.0, "rhythm": -4.0, "bass": -2.0, "kit": 0.0}

CLEAN = """        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.36, Tone: 0.56, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: {hp}}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2800, q: 0.8, db: -2.5}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 6.0, release_ms: 100.0, makeup_db: 2.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 300, feedback: {fb}, mix: {mix}}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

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
          params: {{P6v: 0.82, Middle: 0.58, Bass: 0.5, Treble: 0.56, WET_DRY: 66.0, GAIN: -1.0}}
        - {{processor: highpass, cutoff_hz: {hp}}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 3200, q: 0.9, db: -3.5}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: {lp}}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 7.0, release_ms: 90.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 300, feedback: 0.18, mix: {mix}}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""


def group(name: str, body: str) -> str:
    return f"    {name}:\n      chain:\n{body}"


form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: 0.75, loopable: true, role: '{name}'}}"
    for (name, a, b), e in zip(FORM, (0.7, 0.75, 0.85, 0.85, 0.95, 0.8)))

score = f"""schema: ambition.musicir.v3
id: velocity
title: Velocity - The Joy of Building
description: >-
  Sanic's highway: a motorik climb in A Mixolydian at 150 BPM, a kick on
  every beat and a groove that grows by accretion: a clean guitar riff, an
  overdriven hook (twinned in thirds at the top), a counter under it, a
  delayed arpeggio, a crunch rhythm guitar, bass and kit. Every cell steps
  through the scale from the current chord's root. Generated by
  dev/compose_velocity.py: edit that, not this file.
notes:
  - 'Form: ignition 1-4, flow_a 5-12, flow_b 13-20, flow_c 21-28, flow_d 29-36, coast 37-40; the whole file loops.'
  - 'Every melody is original; the cells are the first version''s, re-voiced to follow the chords.'
seed: 14920577
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: A mixolydian
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: riff, group: riff, program: clean_guitar, volume: 104, pan: 40, expression: 112, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 104, pan: 60, expression: 112, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: twin, group: twin, program: overdrive_guitar, volume: 104, pan: 72, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: arp, group: arp, program: clean_guitar, volume: 100, pan: 84, expression: 106, {EMILY}}}
  - {{name: rhythm, group: rhythm, program: distortion_guitar, volume: 104, pan: 24, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 114, {BABY_BLUE}}}
  - {{name: kit, group: kit, is_drum: true, volume: 116, pan: 64, expression: 114, instrument_backend: {{kind: sfz, library_ref: drums.muldjord}}}}
parts:
{part("riff_part", "riff", riff_gtr)}
{part("lead_part", "lead", lead)}
{part("twin_part", "twin", twin)}
{part("arp_part", "arp", arp)}
{part("rhythm_part", "rhythm", rhythm)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{group("riff", CLEAN.format(hp=140, fb=0.2, mix=0.14, gain=GAIN["riff"], pos=-0.3))}
{group("lead", HIGH_GAIN.format(hp=120, lp=5000, mix=0.14, gain=GAIN["lead"], pos=-0.05))}
{group("twin", HIGH_GAIN.format(hp=140, lp=4800, mix=0.1, gain=GAIN["twin"], pos=0.35))}
{group("arp", CLEAN.format(hp=180, fb=0.3, mix=0.3, gain=GAIN["arp"], pos=0.4))}
{group("rhythm", HIGH_GAIN.format(hp=90, lp=6000, mix=0.0, gain=GAIN["rhythm"], pos=-0.5))}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 35}}
        - {{processor: lowpass, cutoff_hz: 3500}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 3.0, attack_ms: 10.0, release_ms: 100.0}}
        - {{processor: gain, gain_db: {GAIN["bass"]}}}
    kit:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - {{processor: lowpass, cutoff_hz: 11000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 3.0, attack_ms: 8.0, release_ms: 90.0}}
        - {{processor: reverb, wet: 0.1, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: {GAIN["kit"]}}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [arp, rhythm, bass, kit]
    tune: [riff, lead, twin]
  sections:
    - {{id: climb, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
