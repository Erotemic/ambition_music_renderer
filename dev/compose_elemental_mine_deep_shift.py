"""The Deep Shift: the underground of the Elemental Mine, west of Eureka in
the science dimension. Writes its MusicIR v3 score:

    python3 dev/compose_elemental_mine_deep_shift.py scores/active/elemental_mine_deep_shift.music.yaml

The mine's rooms borrowed three cues by depth: scaling_laws at the surface,
graphite_and_rain in the shaft and the galleries, vault_in_the_dark in the
deep workings and the Listening Cavern. Its underground gets its own: a
miners' work song in D Dorian played as a brass stomp. The horns call and
the trombones answer over a band: a chugging rhythm guitar, a picked bass,
and a kit whose backbeat an anvil doubles like a pick. In the deep strain
(the old stope, the lower workings, the cavern that listens) the kit drops
to half time on the floor tom, the strings hold high and thin, and one horn
calls with no answer; then the call comes back with timpani and tuba, and
the shift again. Every melody is original.

116 BPM, 4/4. D Dorian. 48 bars, 1:39. Bars 41-48 and 1-8 are the same
stretch of riff and picks, so the loop point sits inside it.
  shift     1-8    the riff: guitar, bass, kit, anvil
  call      9-24   horns call, trombones answer
  deep     25-32   half time, high strings, one horn
  call2    33-40   the call and answer with timpani and tuba
  shift2   41-48   the riff, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 116
BAR = F(4)
OUT = Path(sys.argv[1])
rng = random.Random(18)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 51, 41, 45, 48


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


FORM = [("shift", 1, 9), ("call", 9, 25), ("deep", 25, 33), ("call2", 33, 41), ("shift2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
SHIFT_PROG = ["Dm", "Dm", "C", "Dm"] * 2
CALL_PROG = ["Dm", "Dm", "G", "G", "Dm", "Dm", "A", "A"]
DEEP_PROG = ["Dm", "Bb", "Dm", "Bb", "Gm", "Gm", "A", "A"]
PROG = SHIFT_PROG + CALL_PROG * 2 + DEEP_PROG + CALL_PROG + SHIFT_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ["D", "F", "A"], "C": ["C", "E", "G"], "G": ["G", "B", "D"], "A": ["A", "C#", "E"],
         "Bb": ["Bb", "D", "F"], "Gm": ["G", "Bb", "D"]}
#: VCSL Anvil: 60 the face, 61 the horn.
ANVIL, ANVIL_HORN = 60, 61


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def root(chord: str, low: str = "D2") -> int:
    return next(p for p in range(midi(low), midi(low) + 12) if p % 12 == NOTE[CHORD[chord][0]])


CALL = [
    [(0, 1, "D4"), (1, 1, "F4"), (2, 2, "A4")], [(0, 1.5, "F4"), (1.5, 0.5, "A4"), (2, 2, "D4")],
    None, None,
    [(0, 1, "F4"), (1, 1, "A4"), (2, 2, "D5")], [(0, 1.5, "D5"), (1.5, 0.5, "A4"), (2, 2, "F4")],
    None, None,
]
ANSWER = [
    None, None,
    [(0, 2, "B3"), (2, 2, "D4")], [(0, 1, "G3"), (1, 1, "B3"), (2, 2, "D4")],
    None, None,
    [(0, 2, "C#4"), (2, 2, "E4")], [(0, 1, "A3"), (1, 1, "C#4"), (2, 2, "E4")],
]

horns = Clip(0.004, 3, midi("F2"), midi("F5"))
trombones = Clip(0.004, 3, midi("E2"), midi("F4"))
strings = Clip(0.003, 3, midi("C2"), midi("C7"))
tuba = Clip(0.003, 3, midi("D1"), midi("F3"))
guitar = Clip(0.003, 4, midi("E2"), midi("E5"))
bass = Clip(0.002, 4, midi("E1"), midi("A3"))
kit = Clip(0.002, 5, 35, 59)
anvil = Clip(0.003, 4, 60, 62)
timp = Clip(0.002, 3, midi("D2"), midi("A3"))


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar or []:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int):
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar or []:
            under = next(p for p in range(midi(name) - 3, midi(name) - 10, -1) if is_tone(p, chord))
            if clip.lo <= under <= clip.hi:
                clip.note(T(first_bar + k) + F(pos), F(dur) * F(9, 10), under, vel)


for first in (9, 17, 33):
    play(CALL, first, horns, 92 if first == 9 else 98)
    play(ANSWER, first, trombones, 90 if first == 9 else 96)
harmony_under(CALL, 17, trombones, 76)
harmony_under(CALL, 33, trombones, 80)
# The deep strain: one horn, the call slowed to half, and no answer.
for k, (bar, name) in enumerate([(25, "D4"), (26, "F4"), (27, "A4"), (28, "F4"), (29, "D4"), (30, "Bb3"),
                                 (31, "A3"), (32, "C#4")]):
    horns.note(T(bar), BAR * F(9, 10), midi(name), 70)


def clear_of_tune(pitches: list[int], at: F, dur: F) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (horns, trombones) for t, d, ps, _ in clip.events if t < at + dur and at < t + d
            for p in ps}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


def section_start(n: int) -> bool:
    return any(a == n for _, a, _ in FORM)


def section_end(n: int) -> bool:
    return any(b == n + 1 for _, _, b in FORM)


#: The riff's three struck chords: on one, the and of two, and four; the rest is palm-muted chug.
STRIKES = {0: F(3, 4), 3: F(3, 4), 6: F(1, 2)}
#: The lick that closes every fourth bar of the shift, up the Dorian from D.
LICK = [(4, "D3"), (5, "F3"), (6, "G3"), (7, "A3")]

for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
    g = root(chord, "E2")
    r = root(chord, "D2") if root(chord, "D2") <= midi("A2") else root(chord, "D2") - 12
    if section == "deep":
        # Half time: the kick on one, the snare on three, the floor tom walking quarters.
        high = clear_of_tune(tones(chord, "A5", "F6")[:2], t, BAR)
        if high:
            strings.note(t, BAR * F(19, 20), high, 62)
        tuba.note(t, BAR * F(19, 20), root(chord, "D1"), 62)
        bass.note(t, F(3, 2), r, 92)
        bass.note(t + F(5, 2), F(1, 2), r, 74)
        bass.note(t + 3, F(9, 10), r + 12 if n % 2 == 0 else r, 78)
        kit.note(t, F(1, 2), KICK, 100)
        kit.note(t + F(5, 2), F(1, 2), KICK, 78)
        kit.note(t + 2, F(1, 2), SNARE, 92)
        for beat in range(4):
            kit.note(t + beat, F(1, 2), FLOOR, 60 + (10 if beat == 0 else 0))
            kit.note(t + beat + F(1, 2), F(1, 4), HAT, 44)
        if n % 2 == 1:
            guitar.note(t, BAR * F(9, 10), [g, g + 7], 70)
        else:
            anvil.note(t + 3, F(1, 2), ANVIL_HORN, 52)
        continue
    full = section in ("call", "call2")
    # The guitar: power chords struck on the riff's three, palm-muted chug between.
    lick = section in ("shift", "shift2") and n % 4 == 0
    for i in range(8):
        if lick and i >= 4:
            continue
        if i in STRIKES:
            guitar.note(t + F(i, 2), STRIKES[i], [g, g + 7, g + 12], 96 + (6 if i == 0 else 0))
        elif i not in (1, 4, 7) or not full:
            guitar.note(t + F(i, 2), F(1, 5), [g, g + 7], 64)
    if lick:
        for i, name in LICK:
            guitar.note(t + F(i, 2), F(2, 5), midi(name), 92)
    # The bass: driving eighths on the root; the last eighth leans into the next chord from a tone of this one.
    for i in range(8):
        pitch = r + 12 if i == 6 else r
        if i == 7 and nxt != chord:
            target = root(nxt, "D2") if root(nxt, "D2") <= midi("A2") else root(nxt, "D2") - 12
            near = [p for p in (target - 1, target + 1, target - 2, target + 2) if is_tone(p, chord)]
            pitch = near[0] if near else target
        bass.note(t + F(i, 2), F(2, 5), pitch, 96 + (10 if i in STRIKES else 0))
    # The kit: kick under the strikes, snare and anvil together on two and four.
    for at in (0, F(3, 2), 3 if n % 2 == 0 else 2):
        kit.note(t + at, F(1, 2), KICK, 108 if at == 0 else 98)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 2), SNARE, 104 if full else 96)
        anvil.note(t + beat, F(1, 2), ANVIL, 86 if full else 78)
    cymbal = RIDE if section == "call2" else HAT
    for i in range(8):
        if section_end(n) and i >= 4:
            break
        if n % 2 == 0 and i == 7 and cymbal == HAT:
            kit.note(t + F(i, 2), F(1, 2), OPEN_HAT, 70)
        else:
            kit.note(t + F(i, 2), F(1, 4), cymbal, (82 if i % 2 == 0 else 62) - (6 if cymbal == RIDE else 0))
    if section_start(n) or (n - 1) % 8 == 0:
        kit.note(t, F(2), CRASH, 104)
    if section_end(n):
        # A fill down the toms into the next section.
        for j, drum in enumerate([HIGH, HIGH, MID, MID, FLOOR, FLOOR, SNARE, SNARE]):
            kit.note(t + 2 + F(j, 4), F(1, 4), drum, 84 + 3 * j)
    if section == "call2":
        if n % 2 == 1:
            timp.note(t, F(1), root(chord, "D2") if root(chord, "D2") <= midi("A3") else midi("D2"), 96)
        tuba.note(t, F(17, 10), root(chord, "D1") + 12 if root(chord, "D1") < midi("F1") else root(chord, "D1"), 84)

for clip in (horns, trombones, strings, tuba, guitar, bass, kit, anvil, timp):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


GUITAR = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"horns": 8.0, "trombones": 10.0, "strings": 4.0, "tuba": -2.0, "guitar": 0.0, "bass": 2.0, "kit": 2.0,
        "anvil": 6.0, "timp": 0.0}
ENERGY = {"shift": 0.7, "call": 0.8, "deep": 0.5, "call2": 0.9, "shift2": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


GUITAR_CHAIN = f"""    guitar:
      chain:
        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 6.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.6
          params: {{fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.64
          params: {{P6v: 0.8, Middle: 0.6, Bass: 0.5, Treble: 0.55, WET_DRY: 64.0, GAIN: -1.0}}
        - {{processor: highpass, cutoff_hz: 90}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 3400, q: 1.2, db: -3.5}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 6200}}
        - {{processor: reverb, wet: 0.14, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {GAIN["guitar"]}}}"""

score = f"""schema: ambition.musicir.v3
id: elemental_mine_deep_shift
title: The Deep Shift
description: >-
  The Elemental Mine's underground: a miners' work song in D Dorian played
  as a brass stomp, horns calling and trombones answering over a chugging
  guitar, a picked bass and a kit whose backbeat an anvil doubles like a
  pick; in the deep strain the kit drops to half time, the strings hold high
  and thin, and one horn calls with no answer. 116 BPM. Generated by
  dev/compose_elemental_mine_deep_shift.py: edit that, not this file.
notes:
  - 'The mine''s underground rooms (shaft, assay gallery, ventilation drift, settling basin, old sample stope, lower workings, the Listening Cavern, and the hall''s practice copy) borrowed graphite_and_rain and vault_in_the_dark; this is their own cue. The ore yard on the surface keeps scaling_laws.'
  - 'Form: shift 1-8, call 9-24, deep 25-32, call2 33-40, shift2 41-48; 41-48 and 1-8 are the same stretch.'
  - 'Every melody is original.'
seed: 18
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: D dorian
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: horns, group: horns, program: french_horn, volume: 104, pan: 46, expression: 106, {sfz("orchestra.horns_sustain")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 102, pan: 80, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 60, expression: 104, {sfz("vpo.strings")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 104, pan: 64, expression: 106, {sfz("orchestra.tuba_sustain")}}}
  - {{name: guitar, group: guitar, program: distortion_guitar, volume: 104, pan: 30, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {GUITAR}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 114, pan: 64, expression: 114, {sfz("bass.growly")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 116, pan: 64, expression: 114, {sfz("drums.muldjord")}}}
  - {{name: anvil, group: anvil, is_drum: true, volume: 96, pan: 92, expression: 100, {vcsl("Idiophones/Struck Idiophones/Anvil")}}}
  - {{name: timp, group: timp, program: timpani, volume: 100, pan: 60, expression: 104, {sfz("vpo.timpani_hit")}}}
parts:
{part("horns_part", "horns", horns)}
{part("trombones_part", "trombones", trombones)}
{part("strings_part", "strings", strings)}
{part("tuba_part", "tuba", tuba)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("anvil_part", "anvil", anvil)}
{part("timp_part", "timp", timp)}
processing:
  groups:
{chain("horns", 90, 0.24, 2.2)}
{chain("trombones", 70, 0.22, 2.2)}
{chain("strings", 45, 0.3, 2.6, 7000)}
{chain("tuba", 30, 0.18, 2.0)}
{GUITAR_CHAIN}
{chain("bass", 35, 0.06, 1.2, 4000)}
{chain("kit", 30, 0.12, 1.4, 11000)}
{chain("anvil", 200, 0.3, 2.4, 7500)}
{chain("timp", 35, 0.3, 2.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, bass, kit, anvil, strings, tuba, timp]
    tune: [horns, trombones]
  sections:
    - {{id: mine, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
