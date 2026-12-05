"""Argand Overdrive: the complex plane, distorted. A metal waltz for the radio.
Writes its MusicIR v3 score:

    python3 dev/compose_argand_overdrive.py scores/active/argand_overdrive.music.yaml

Jon on the first version (3.6): "Instruments sound bad. This probably could be
improved into something good, but its very bad as is." It played General MIDI
distortion guitars. This one is built on the rig of The Iron Toccata: Emily
guitars through a TS9 and a JCM800 preamp, a Black and Green twin, a growly
bass and the Muldjord kit.

It is the heavy sibling of The Argand Waltz and keeps its theme, the
palindrome D E F# A B A F# E D (conjugate symmetry), and its answer. The
waltz is rotation, so this one rotates: multiplying by i turns a quarter of
the way round, and a quarter of the twelve semitones is a minor third. The
theme is stated in D, then times i in F, then times i squared, which is minus
one, half way round in G sharp minor and upside down (the mirror image), then
times i cubed in B. The bridge is the three cube roots of unity, D, F sharp
and B flat, a third of the way round each. Then i to the fourth is one: home
in D, with the twin in harmony, into the riff it began on.

Jon on the second version (5.0): "I like the roots of unity idea. And the
"roots" part is genuinely fun, maybe we can extend it with more roots? And
have them with smoother transitions?" So the bridge now walks every order of
root that divides twelve: the square roots (D, A flat), the cube roots (D,
F sharp, B flat), the fourth roots (D, F, A flat, B) and the sixth roots (the
whole-tone climb D E F# Ab Bb C). Each sweep starts on the chord tone
nearest where the last one ended, the strings voice-lead from triad to
triad, and the bass walks into every new root.

3/4 at 168 BPM, 72 bars, about 1:17.
  riff     1-8    the waltz riff in D: oom-chug-chug
  one      9-16   the theme in D, the answer on the twin
  i       17-24   times i: F
  minus   25-32   times i squared: G sharp minor, the theme inverted
  minus_i 33-40   times i cubed: B
  roots   41-64   the roots of unity, square to sixth, sweeps over a string chorale; the turn on A
  home    65-72   i to the fourth: D, lead and twin in thirds, into the riff
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 168
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1806)  # the year Argand published the plane

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, CRASH, RIDE, RIDE_BELL, FLOOR, MID, HIGH = 36, 38, 42, 49, 51, 53, 41, 45, 48


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0):
        self.events: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter

    def note(self, at, dur, pitches, vel, shift: int = 0):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [(p if isinstance(p, int) else midi(p)) + shift for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return (n - 1) * BAR


FORM = [("riff", 1, 9), ("one", 9, 17), ("i", 17, 25), ("minus", 25, 33), ("minus_i", 33, 41), ("roots", 41, 65),
        ("home", 65, 73)]
END_BAR = 73
#: The roots of unity of every order that divides twelve, as keys a twelfth of a turn apart, then the turn home.
ROOTS = [("square", ["D", "D", "Ab", "Ab"]), ("cube", ["D", "D", "F#", "F#", "Bb", "Bb"]),
         ("fourth", ["D", "F", "Ab", "B"]), ("sixth", ["D", "E", "F#", "Ab", "Bb", "C"]), ("turn", ["D", "D", "A", "A"])]
ROOT_CHORDS = [c for _, cs in ROOTS for c in cs]
assert len(ROOT_CHORDS) == 24
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

# The theme's harmony in D, as degrees: I I IV V vi IV V V.
DEGREES = [(0, ""), (0, ""), (5, ""), (7, ""), (9, "m"), (5, ""), (7, ""), (7, "")]
#: The mirror of the theme lies in G sharp minor (its notes are B major's), with the mirrored harmony.
MIRROR = [(8, "m"), (8, "m"), (4, ""), (6, ""), (1, "m"), (4, ""), (6, ""), (6, "")]
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def prog(shift: int, degrees=DEGREES) -> list[str]:
    return [NAMES[(2 + shift + d) % 12] + q if degrees is DEGREES else NAMES[d % 12] + q for d, q in degrees]


ROTATION = {"one": 0, "i": 3, "minus": 6, "minus_i": 9, "home": 0}
PROG = (prog(0) + prog(0) + prog(3) + prog(0, MIRROR) + prog(9) + ROOT_CHORDS + prog(0))
assert len(PROG) == END_BAR - 1


def root_of(chord: str) -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    return NOTE[name]


def power(chord: str) -> list[int]:
    """A power chord rooted between E2 and D#3 (the guitars' low string is E2)."""
    r = midi("E2") + (root_of(chord) - 4) % 12
    return [r, r + 7, r + 12]


def triad(chord: str, low: str) -> list[int]:
    r = root_of(chord)
    third = 3 if chord.endswith("m") else 4
    floor = midi(low)
    return sorted(floor + (pc - floor) % 12 for pc in (r, r + third, r + 7))


# ---- The theme and its answer (beats; three to a bar) -----------------------------------------------------
REAL = [(0, 0.5, 0), (0.5, 0.5, 2), (1, 1, 4), (2, 1, 7), (3, 1, 9), (4, 1, 7), (5, 0.5, 4), (5.5, 0.5, 2), (6, 3, 0)]
IMAG = [(0, 1, 4), (1, 1, 5), (2, 1, 7), (3, 1.5, 9), (4.5, 0.5, 7), (5, 1, 5), (6, 1, 4), (7, 1, 2), (8, 1, 0)]
#: The intervals are D major's scale degrees counted in semitones from D; 5 is G, 9 is B.
D_MAJOR = [2, 4, 6, 7, 9, 11, 1]

lead = Clip(0.003, 3)
twin = Clip(0.003, 3)
rhythm_l = Clip(0.002, 4)
rhythm_r = Clip(0.002, 4)
bass = Clip(0.002, 3)
strings = Clip(0.004, 3)
kit = Clip(0.002, 4)


def theme(first_bar: int, clip: Clip, root: str, shift: int, invert: bool, vel: int, harmony: int = 0):
    """The real part over bars 1-3 and the answer over bars 5-7, rotated by `shift` and mirrored if `invert`.
    `harmony` lowers each note by that many scale steps (the twin a third under the lead)."""
    base = midi(root) + shift
    for first, part, bias in ((first_bar, REAL, 0), (first_bar + 4, IMAG, -12)):
        for pos, dur, interval in part:
            semis = -interval if invert else interval
            pitch = base + bias + semis
            if harmony:
                scale = [(pc + shift) % 12 for pc in D_MAJOR] if not invert else [8, 10, 11, 1, 3, 4, 6]
                for _ in range(harmony):
                    pitch -= 1
                    while pitch % 12 not in scale:
                        pitch -= 1
            clip.note(T(first) + F(pos), F(dur) * F(9, 10), pitch, vel + (8 if pos in (0, 3, 6) else 0))
    # Bar 4 and bar 8: a fill on the lead, up the chord, into the next phrase.
    for tag in (first_bar + 3, first_bar + 7):
        tones = triad(PROG[tag - 1], "D5" if not invert else "G#4")
        for i, pitch in enumerate(tones + [tones[0] + 12, tones[1] + 12, tones[2] + 12]):
            clip.note(T(tag) + F(i, 2), F(2, 5), pitch, vel - 6 + 2 * i)


theme(9, lead, "D5", 0, False, 100)
theme(9, twin, "D4", 0, False, 84)  # an octave under: the real and imaginary parts, both
theme(17, lead, "D5", 3, False, 102)
theme(25, lead, "G#5", 0, True, 102)
theme(33, lead, "D5", 9 - 12, False, 104)
theme(65, lead, "D5", 0, False, 108)
theme(65, twin, "D5", 0, False, 96, harmony=2)

# The roots of unity: a bar of sixteenth sweeps on each root's triad. Each sweep starts on the chord tone nearest
# where the last one ended and turns the other way, so the keys hand over by common tones and half steps.
last, direction = midi("D5"), 1
for n in range(41, 65):
    chord = PROG[n - 1]
    pool = [p for p in range(midi("G3"), midi("A5") + 1) if (p - root_of(chord)) % 12 in
            ((0, 3, 7) if chord.endswith("m") else (0, 4, 7))]
    start = min(pool, key=lambda p: (abs(p - last), p))
    idx = pool.index(start)
    if direction > 0 and idx + 5 >= len(pool) or direction < 0 and idx - 5 < 0:
        direction = -direction
    idx = min(idx, len(pool) - 6) if direction > 0 else max(idx, 5)  # room for the run, as near the last note as fits
    line = [pool[idx + direction * j] for j in range(6)] + [pool[idx + direction * j] for j in range(5, -1, -1)]
    for i, p in enumerate(line):
        lead.note(T(n) + F(i, 4), F(1, 5), p, 94 + (8 if i % 6 == 0 else 0))
    last, direction = line[-1], -direction
# The strings move with the least motion from triad to triad, a voice-led chorale under the sweeps.
voices = triad("D", "D4")
for n in range(41, 65):
    chord = PROG[n - 1]
    tones = [p for p in range(midi("A3"), midi("D5") + 1) if (p - root_of(chord)) % 12 in
             ((0, 3, 7) if chord.endswith("m") else (0, 4, 7))]
    nxt = []
    for v in voices:
        best = min((p for p in tones if p not in nxt and (p % 12) not in {q % 12 for q in nxt}), key=lambda p: abs(p - v))
        nxt.append(best)
    voices = sorted(nxt)
    strings.note(T(n), BAR - F(1, 16), voices, 74)
def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    """The strings' chord without any tone a half step from a lead or twin note sounding over it."""
    sounding = {m % 12 for t, d, ms, _ in lead.events + twin.events if t < at + dur and at < t + d for m in ms}
    kept = [p for p in pitches if not any((p - m) % 12 in (1, 11) for m in sounding)]
    return kept if kept else pitches[:1]


for n in range(65, 73):  # half a bar at a time, so a passing note only thins the half it passes through
    for half in (F(0), F(3, 2)):
        strings.note(T(n) + half, F(3, 2) - F(1, 16), clear_of_tune(T(n) + half, F(3, 2), triad(PROG[n - 1], "C4")), 70)


# ---- The band: oom-chug-chug ------------------------------------------------------------------------------
def drums(n: int, style: str):
    t = T(n)
    if style == "waltz":  # boom on one, snare on two and three, the hat in eighths
        kit.note(t, F(1, 8), KICK, 112)
        kit.note(t + F(5, 2), F(1, 8), KICK, 92)
        for beat in (1, 2):
            kit.note(t + beat, F(1, 8), SNARE, 110 if beat == 1 else 96)
        for i in range(6):
            kit.note(t + F(i, 2), F(1, 12), HAT, 80 if i % 2 == 0 else 60)
    elif style == "drive":  # eighth kicks, snare on two and three, ride on the beat
        for i in range(6):
            kit.note(t + F(i, 2), F(1, 12), KICK, 104 if i % 2 == 0 else 90)
        for beat in range(3):
            kit.note(t + beat, F(1, 5), RIDE_BELL if beat == 0 else RIDE, 88)
        for beat in (1, 2):
            kit.note(t + beat, F(1, 8), SNARE, 118 if beat == 1 else 104)
    elif style == "half":  # the roots: kick on one, snare on three, floor tom between
        kit.note(t, F(1, 8), KICK, 114)
        kit.note(t + 2, F(1, 8), SNARE, 120)
        kit.note(t + 1, F(1, 8), FLOOR, 90)
        for i in range(6):
            kit.note(t + F(i, 2), F(1, 12), RIDE, 72)


def fill(n: int):
    t = T(n) + 1
    toms = [SNARE, SNARE, HIGH, HIGH, MID, MID, FLOOR, FLOOR]
    for i in range(8):
        kit.note(t + F(i, 4), F(1, 12), toms[i], 96 + 3 * i)


for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    chord = PROG[n - 1]
    pc = power(chord)
    accent = 118 if section in ("home", "minus_i", "minus") else 112
    if section == "roots":
        for r in (rhythm_l, rhythm_r):
            r.note(t, BAR - F(1, 8), pc, accent)
        low = pc[0] - 12 if pc[0] - 12 >= midi("B0") else pc[0]
        bass.note(t, F(2) - F(1, 8), low, 108)
        nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
        if nxt != chord:  # the bass walks into the next root: the turn made smooth
            target = midi("E2") + (root_of(nxt) - 4) % 12
            target = target - 12 if target - 12 >= midi("B0") else target
            third = 3 if chord.endswith("m") else 4
            step = min((low + d for d in (third, 7, third - 12, -5) if low + d >= midi("B0")), key=lambda p: abs(p - target))
            bass.note(t + 2, F(9, 10), step, 98)  # the current chord's tone nearest the next root
        else:
            bass.note(t + 2, F(9, 10), low + 7, 96)
    else:
        # Oom on one (the chord rung), then chug-chug: palm-muted root eighths with the chord on two and three.
        for i in range(6):
            at = F(i, 2)
            if i == 0:
                notes, dur, vel = pc, F(9, 10), accent
            elif i in (2, 4):
                notes, dur, vel = pc, F(2, 5), accent - 10 - rng.randint(0, 6)
            else:
                notes, dur, vel = pc[:1], F(1, 5), 88 + rng.randint(0, 8)
            for r in (rhythm_l, rhythm_r):
                r.note(t + at, dur, notes, vel)
            bass.note(t + at, dur if i else F(9, 10), pc[0], 104 if i % 2 == 0 else 92)
    style = "half" if section == "roots" else ("drive" if section in ("minus", "minus_i", "home") else "waltz")
    drums(n, style)
    if n in (1, 9, 17, 25, 33, 41, 45, 51, 55, 61, 65):
        kit.note(t, F(3, 5), CRASH, 118)
    if n % 8 == 0:
        fill(n)

for clip in (lead, twin, rhythm_l, rhythm_r, bass, strings, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


# The guitar rig is The Iron Toccata's (dev/compose_iron_toccata.py, reviewed 9.7).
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

GUITAR = "instrument_backend: {kind: sfz, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"rhythm": 0.0, "lead": 5.0, "twin": 1.0, "bass": -2.0, "strings": 0.0, "drums": -2.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.95 if name in ('home', 'minus_i') else 0.85}, density: 0.85, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: argand_overdrive
title: "Argand Overdrive — the complex plane, distorted"
description: >-
  The heavy sibling of The Argand Waltz: a metal waltz on its palindrome
  theme, rotated as multiplication by i rotates the plane, a minor third a
  quarter turn: D, F, G sharp minor (minus one: the theme mirrored), B; then
  the roots of unity of every order that divides twelve (square, cube,
  fourth and sixth roots: sweeps that hand over by common tones over a
  voice-led string chorale and a walking bass) and home. Emily guitars
  through a TS9 and a JCM800, a Black and Green twin, growly bass, Muldjord
  kit. 3/4, 168 BPM. Generated by dev/compose_argand_overdrive.py: edit that,
  not this file.
notes:
  - 'Form: riff 1-8, one 9-16 (D), i 17-24 (F), minus 25-32 (G# minor, inverted), minus_i 33-40 (B), roots 41-64 (square, cube, fourth and sixth roots of unity, then the turn), home 65-72; home runs into the riff in D.'
  - 'The theme is The Argand Waltz''s; the rig is The Iron Toccata''s. The first version is scores/archive/argand_overdrive_v1.music.yaml.'
seed: 1806
timebase: {{ppq: 960}}
meter: 3/4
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
  - {{name: rhythm_l, group: rhythm_l, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: rhythm_r, group: rhythm_r, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: lead, group: lead, program: distortion_guitar, volume: 104, pan: 64, expression: 112, {GUITAR}}}
  - {{name: twin, group: twin, program: distortion_guitar, volume: 104, pan: 64, expression: 112, controls: {{111: 0, 114: 52, 116: 20}}, instrument_backend: {{kind: sfz, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {{fold_to_range: false}}}}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, mix_gain_db: 6.0, instrument_backend: {{kind: sfz, library_ref: bass.growly}}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: strings.violins_1}}}}
  - {{name: kit, group: drums, volume: 124, pan: 64, expression: 120, is_drum: true, mix_gain_db: 1.0, instrument_backend: {{kind: sfz, library_ref: drums.muldjord}}}}
parts:
{part("rhythm_l_part", "rhythm_l", rhythm_l)}
{part("rhythm_r_part", "rhythm_r", rhythm_r)}
{part("lead_part", "lead", lead)}
{part("twin_part", "twin", twin)}
{part("bass_part", "bass", bass)}
{part("strings_part", "strings", strings)}
{part("kit_part", "kit", kit)}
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
{LEAD_TAIL.format(gain=GAIN["lead"], pos=-0.2)}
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
    strings:
      chain:
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: reverb, wet: 0.24, decay_seconds: 2.2}}
        - {{processor: gain, gain_db: {GAIN["strings"]}}}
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
        - {{processor: gain, gain_db: {GAIN["drums"]}}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 34}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 380, q: 0.8, db: -1.5}}
      - {{processor: compressor, threshold_db: -17.0, ratio: 3.0, attack_ms: 10.0, release_ms: 90.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: reverb, wet: 0.04, decay_seconds: 1.3}}
      - {{processor: stereo_width, amount: 0.06}}
      - {{processor: limiter, target_peak_db: -2.5, drive: 0.92, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    band: [rhythm_l, rhythm_r, bass, drums]
    lead: [lead, twin, strings]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {float((END_BAR - 1) * BAR * 60 / BPM):.0f} s")
