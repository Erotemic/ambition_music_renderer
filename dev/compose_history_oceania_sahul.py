"""Sahul: the Oceania floor of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_oceania_sahul.py scores/active/history_oceania_sahul.music.yaml

The floor runs from Sahul (Australia and New Guinea joined, reached by sea
about 50,000 years ago) through Lake Mungo and the eel traps of Budj Bim to
the island stone of Nan Madol and Yap. Jon's review of the first version
(4.0) put it with the History cues that sound like a documentary: a slow
drone, a solo voice, nothing to move to. This version is a rock band with a
didgeridoo in it, the way Australian bands have played with the instrument
since the eighties: a ringing guitar riff, an acoustic guitar strumming, a
driving bass, a kit with floor toms, clapsticks keeping the beat, and the
didgeridoo holding its drone under all of it. The recorded drone sounds C#2,
so the song is in C# minor, and every chord sits over that C#.
Every melody is original.

112 BPM, 4/4, straight eighths. C# minor. 64 bars, about 2:17.
The didgeridoo, the clapsticks, the bass and the strumming run the whole
file, so the loop point is one groove turning into the next. Bar 64 is the
end of a chorus going into the riff, exactly as bar 16 goes into bar 17.
  riff       1-8    the guitar riff: C#m C#m A B
  hook       9-16   the chorus tune on the guitar: C#m A E B
  riff2     17-24   the riff, a second guitar answering
  breakdown 25-32   the kit drops to floor toms, the didgeridoo speaks in
                    phrases, the clapsticks double; a snare build to
  hook2     33-40   the chorus with the second guitar in harmony
  solo      41-48   a guitar solo over F#m E A B
  riff3     49-56   the riff
  hook3     57-64   the chorus, into the riff at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 112
OUT = Path(sys.argv[1])
rng = random.Random(50000)  # years since the crossing to Sahul

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt): toms are 48, 47, 45 and the floor tom 41.
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 42, 46, 49, 51
TOM1, TOM2, TOM3, FLOOR = 48, 47, 45, 41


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
        #: the playable keys of the sample; a note outside them is a script error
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


FORM = [("riff", 1, 9), ("hook", 9, 17), ("riff2", 17, 25), ("breakdown", 25, 33), ("hook2", 33, 41),
        ("solo", 41, 49), ("riff3", 49, 57), ("hook3", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

RIFF_PROG = ["C#m", "C#m", "A", "B"] * 2
HOOK_PROG = ["C#m", "A", "E", "B"] * 2
BREAK_PROG = ["C#m"] * 8
SOLO_PROG = ["F#m", "E", "A", "B"] * 2
PROG = RIFF_PROG + HOOK_PROG + RIFF_PROG + BREAK_PROG + HOOK_PROG + SOLO_PROG + RIFF_PROG + HOOK_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"C#m": ["C#", "E", "G#"], "A": ["A", "C#", "E"], "B": ["B", "D#", "F#"], "E": ["E", "G#", "B"],
         "F#m": ["F#", "A", "C#"]}


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


# ---- Tunes -------------------------------------------------------------------------------------------------
def sixteenths(start, names):
    return [(start + k / 4, 0.25, n) for k, n in enumerate(names)]


RIFF = [
    [(0, 0.5, "C#5"), (0.5, 0.5, "E5"), (1, 0.75, "G#5"), (1.75, 0.25, "F#5"), (2, 0.5, "E5"), (2.5, 0.5, "C#5"),
     (3, 0.5, "B4"), (3.5, 0.5, "C#5")],
    [(0, 1, "E5"), (1.5, 0.5, "G#4"), (2, 0.5, "B4"), (2.5, 1.5, "C#5")],
    [(0, 0.5, "C#5"), (0.5, 0.5, "E5"), (1, 0.75, "A5"), (1.75, 0.25, "G#5"), (2, 0.5, "E5"), (2.5, 0.5, "C#5"),
     (3, 0.5, "A4"), (3.5, 0.5, "C#5")],
    [(0, 1, "D#5"), (1, 0.5, "F#5"), (1.5, 0.5, "D#5"), (2, 0.5, "B4"), (2.5, 1.5, "F#4")],
]
#: The second guitar's answer in the riff's rests: two bars of quiet chime an octave up.
ANSWER = [
    [],
    [(1, 0.5, "B5"), (1.5, 0.5, "G#5"), (3, 0.5, "E5"), (3.5, 0.5, "G#5")],
    [],
    [(2.5, 0.5, "F#5"), (3, 0.5, "B5"), (3.5, 0.5, "D#6")],
]
HOOK = [
    [(0, 1.5, "G#5"), (1.5, 0.5, "B5"), (2, 1, "C#6"), (3, 0.5, "B5"), (3.5, 0.5, "G#5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "C#5"), (2, 0.5, "E5"), (2.5, 1.5, "F#5")],
    [(0, 1, "G#5"), (1, 0.5, "B5"), (1.5, 0.5, "G#5"), (2, 1, "E5"), (3, 1, "B4")],
    [(0, 0.5, "D#5"), (0.5, 0.5, "B4"), (1, 2, "F#5"), (3, 1, "D#5")],
    [(0, 1.5, "G#5"), (1.5, 0.5, "B5"), (2, 1, "C#6"), (3, 0.5, "B5"), (3.5, 0.5, "G#5")],
    [(0, 1, "E6"), (1, 0.5, "C#6"), (1.5, 0.5, "B5"), (2, 2, "A5")],
    [(0, 1.5, "G#5"), (1.5, 0.5, "F#5"), (2, 1, "E5"), (3, 0.5, "B4"), (3.5, 0.5, "E5")],
    [(0, 2, "F#5"), (2, 1, "D#5"), (3, 1, "B4")],
]
SOLO = [
    sixteenths(0, ["A5", "G#5", "F#5", "E5"]) + [(1, 0.5, "C#5"), (1.5, 0.5, "E5"), (2, 1.5, "F#5"), (3.5, 0.5, "A5")],
    [(0, 1, "G#5"), (1, 0.5, "B5"), (1.5, 0.5, "G#5"), (2, 0.5, "E5"), (2.5, 0.5, "F#5"), (3, 1, "G#5")],
    [(0, 0.75, "C#6"), (0.75, 0.25, "B5"), (1, 0.5, "A5"), (1.5, 0.5, "E5"), (2, 0.5, "A5"), (2.5, 0.5, "B5"),
     (3, 1, "C#6")],
    [(0, 1.5, "D#6"), (1.5, 0.5, "C#6"), (2, 0.5, "B5"), (2.5, 0.5, "F#5"), (3, 1, "D#5")],
    [(k / 3, 1 / 3, n) for k, n in enumerate(["C#6", "B5", "A5", "B5", "A5", "F#5", "A5", "F#5", "E5", "F#5",
                                              "E5", "C#5"])],
    sixteenths(0, ["B4", "C#5", "E5", "F#5"]) + [(1, 1, "G#5")] + sixteenths(2, ["G#5", "B5", "C#6", "D#6"])
    + [(3, 1, "E6")],
    [(0, 1.5, "E6"), (1.5, 0.5, "C#6"), (2, 0.5, "B5"), (2.5, 0.5, "A5"), (3, 1, "E5")],
    [(0, 0.5, "F#5"), (0.5, 0.5, "G#5"), (1, 0.5, "A5"), (1.5, 0.5, "B5"), (2, 2, "D#6")],
]

GUITAR = (midi("E2"), midi("E6"))
lead = Clip(0.003, 4, *GUITAR)          # green twang guitar
second = Clip(0.004, 4, *GUITAR)        # black twang guitar
strum = Clip(0.0, 3, *GUITAR)           # Shinyguitar acoustic, through its microphone
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
kit = Clip(0.002, 5)
sticks = Clip(0.004, 4, 60, 61)         # VCSL Claves, as clapsticks
didge = Clip(0.0, 0, 60, 71)            # VCSL Didgeridoo: one recorded drone or phrase per key

# The didgeridoo keys, and the velocity that brings each recording to one level.
# Measured fundamentals (first version): Sus2 C#2 +5 cents, Sus3 +13, Phrase1 -10, Phrase5 +11, Phrase8 -8.
DRONE_A, DRONE_B, PHRASE_1, PHRASE_5, PHRASE_8 = 68, 69, 62, 64, 66
DIDGE_VEL = {DRONE_A: 118, DRONE_B: 108, PHRASE_1: 74, PHRASE_5: 44, PHRASE_8: 90}
STICK_A, STICK_B = 60, 61


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * legato,
                      midi(name) + shift, vel + (6 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int):
    """A second guitar under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord))
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * F(9, 10),
                      under, vel + (6 if pos == 0 else 0))


for first in (1, 17, 49):
    play(RIFF * 2, first, lead, 90)
play(ANSWER * 2, 17, second, 70)
for first in (9, 33, 57):
    play(HOOK, first, lead, 96 if first == 33 else 92)
harmony_under(HOOK, 33, second, 84)
play(SOLO, 41, lead, 92)
# The breakdown's last four bars: the riff comes back on the second guitar, an octave down, under the build.
play(RIFF, 29, second, 66, -12)

# ---- The strumming: open-position shapes, down on the beat and up between ----------------------------------
SHAPE = {"C#m": ["C#3", "G#3", "C#4", "E4"], "A": ["A2", "E3", "A3", "C#4", "E4"], "B": ["B2", "F#3", "B3", "D#4"],
         "E": ["E2", "B2", "E3", "G#3", "B3"], "F#m": ["F#2", "C#3", "F#3", "A3", "C#4"]}
STRUM = [(0, "down", 0), (1, "down", -6), (1.5, "up", -16), (2.5, "up", -12), (3, "down", -6), (3.5, "up", -16)]


def tune_at(t: F) -> set[int]:
    """The pitch classes the lead and second guitars sound at time t."""
    out = set()
    for clip in (lead, second):
        for at, dur, keys, _ in clip.events:
            if at <= t < at + dur:
                out.update(k % 12 for k in keys)
    return out


def clear_of_tune(pitches: list[int], t: F) -> list[int]:
    """Drop a strummed tone a half step from a tune note sounding at the same moment."""
    near = tune_at(t)
    return [p for p in pitches if not any((p - q) % 12 in (1, 11) for q in near)]


for n in range(1, END_BAR):
    if SECTION[n] == "breakdown":
        continue
    t, chord = T(n), PROG[n - 1]
    for pos, way, dv in STRUM:
        notes = [midi(x) for x in SHAPE[chord]]
        order = notes if way == "down" else list(reversed(notes[1:]))
        for s, pitch in enumerate(clear_of_tune(order, t + F(pos))):
            strum.note(t + F(pos) + F(s, 96), F(1, 2) if way == "up" else F(9, 10), pitch, 76 + dv)

# ---- Bass: eighths on the root, a pentatonic walk at the end of each four bars ----------------------------
for n in range(1, END_BAR):
    t, chord = T(n), PROG[n - 1]
    r = root(chord)
    section = SECTION[n]
    if section == "breakdown":
        # Root, octave, root: a pulse that leaves room for the toms.
        for pos, dur, step, vel in ((0, 0.75, 0, 96), (1.5, 0.5, 0, 84), (2, 0.75, 12, 88), (3.5, 0.5, 7, 80)):
            bass.note(t + F(pos), F(dur), r + step, vel)
        continue
    last_of_four = n % 4 == 0
    for k in range(8):
        pos = F(k, 2)
        if last_of_four and k >= 4:
            break
        step = 12 if k == 3 else 0
        bass.note(t + pos, F(2, 5), r + step, 98 if k == 0 else (90 if k % 2 == 0 else 82))
    if last_of_four:
        # Walk up the chord into the next bar: third, fifth, sixth (or minor seventh), octave.
        minor = chord.endswith("m")
        for k, step in enumerate((3 if minor else 4, 7, 10 if minor else 9, 12)):
            bass.note(t + 2 + F(k, 2), F(2, 5), r + step, 90)

# ---- Kit and clapsticks -----------------------------------------------------------------------------------
FILL = [(2, TOM1), (2.25, TOM1), (2.5, TOM2), (2.75, TOM2), (3, TOM3), (3.25, TOM3), (3.5, FLOOR), (3.75, FLOOR)]
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    first_of_section = any(n == a for _, a, _ in FORM)
    if section == "breakdown":
        # Floor toms and kick: a heavy, open beat; then a snare build in the last two bars.
        kit.note(t, F(1, 2), KICK, 100)
        kit.note(t + 2, F(1, 2), KICK, 92)
        for pos, drum, vel in ((0, FLOOR, 96), (1.5, FLOOR, 84), (2, FLOOR, 92), (3, TOM3, 88), (3.5, TOM2, 82)):
            kit.note(t + F(pos), F(1, 2), drum, vel)
        if n >= 31:
            steps = 8 if n == 31 else 16
            for k in range(steps):
                kit.note(t + F(4 * k, steps), F(1, 8), SNARE, 50 + (k * 40) // steps + (24 if n == 32 else 0))
        for k in range(8):
            sticks.note(t + F(k, 2), F(1, 8), STICK_A if k % 2 == 0 else STICK_B, 92 if k % 2 == 0 else 72)
        continue
    hook = section.startswith("hook")
    loud = 84 if hook or section == "solo" else 78
    if first_of_section:
        kit.note(t, F(2), CRASH, loud + 24)
    kicks = (0, 1.5, 2, 3.5) if hook else (0, 1.5, 2)
    for pos in kicks:
        kit.note(t + F(pos), F(1, 2), KICK, loud + (14 if pos == 0 else 6))
    kit.note(t + 1, F(1, 4), SNARE, loud + 10)
    fill = n % 8 == 0
    if not fill:
        kit.note(t + 3, F(1, 4), SNARE, loud + 12)
    cymbal = RIDE if hook or section == "solo" else HAT
    for k in range(8):
        if fill and k >= 4:
            break
        if first_of_section and k == 0:
            continue
        kit.note(t + F(k, 2), F(1, 4), cymbal, loud - (18 if k % 2 else 6))
    if fill:
        for pos, drum in FILL:
            kit.note(t + F(pos), F(1, 4), drum, loud + 4 + int(pos * 3))
    elif n % 2 == 0:
        kit.note(t + F(7, 2), F(1, 4), FLOOR, loud - 4)  # the floor tom answers every other bar
    # Clapsticks: the beat, every beat.
    for k in range(4):
        sticks.note(t + k, F(1, 8), STICK_A, 90 if k % 2 == 0 else 80)

# ---- Didgeridoo: the drone, retaken every four bars, and phrases in the breakdown -------------------------
for n in range(1, END_BAR, 4):
    if SECTION[n] == "breakdown":
        continue
    key = DRONE_A if (n // 4) % 2 == 0 else DRONE_B
    didge.note(T(n), F(16), key, DIDGE_VEL[key])
for n, key in ((25, PHRASE_8), (27, PHRASE_1), (29, PHRASE_5), (31, PHRASE_8)):
    didge.note(T(n), F(8), key, DIDGE_VEL[key])

for clip in (lead, second, strum, bass, kit, sticks, didge):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def twang(program: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: guitar.hollowbody, sfz: '**/{program}.sfz'}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 18.0, "second": 12.0, "strum": -2.0, "bass": 4.5, "kit": 6.0, "sticks": 15.0, "didge": 18.0}
ENERGY = {"riff": 0.75, "hook": 0.85, "riff2": 0.8, "breakdown": 0.6, "hook2": 0.95, "solo": 0.9, "riff3": 0.8,
          "hook3": 0.85}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


STICKS_COMP = "        - {processor: compressor, threshold_db: -24.0, ratio: 4.0, attack_ms: 1.0, release_ms: 60.0, makeup_db: 0.0, knee_db: 4.0}\n"

score = f"""schema: ambition.musicir.v3
id: history_oceania_sahul
title: Sahul
description: >-
  The Oceania floor of the History dimension: a rock band with a didgeridoo
  in it. A ringing guitar riff, an acoustic guitar strumming, a driving bass,
  a kit with floor toms, clapsticks on the beat, and the didgeridoo's drone on
  C# under every chord. A chorus tune, a breakdown where the didgeridoo speaks,
  and a guitar solo. C# minor, 112 BPM. Generated by
  dev/compose_history_oceania_sahul.py: edit that, not this file.
notes:
  - 'Jon, 2026-11-03: "I also think we will want new music for different locations in the history dimension." This cue plays on the Oceania floor rooms.'
  - 'Form: riff 1-8, hook 9-16, riff2 17-24, breakdown 25-32, hook2 33-40, solo 41-48, riff3 49-56, hook3 57-64. The didgeridoo, clapsticks, bass and strumming run the whole file; bar 64 goes into bar 1 as bar 16 goes into bar 17.'
  - 'The didgeridoo keys are recordings, not pitches, so it is is_drum. Its drones sound C#2, the key of the song.'
  - 'Every melody is original. The first version (a slow drone piece at 84 BPM) is scores/archive/history_oceania_sahul_v1.music.yaml.'
  - 'The acoustic guitar is silent unless CC100 is up; it is set to 126.'
seed: 50000
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: C# minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: lead, program: clean_guitar, volume: 108, pan: 52, expression: 110, {twang("04-green_twang")}}}
  - {{name: second, group: second, program: clean_guitar, volume: 104, pan: 84, expression: 106, {twang("07-black_twang")}}}
  - {{name: strum, group: strum, program: steel_guitar, volume: 104, pan: 36, expression: 106, controls: {{100: 126}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: sticks, group: sticks, is_drum: true, volume: 96, pan: 74, expression: 100, {vcsl("Idiophones/Struck Idiophones/Claves")}}}
  - {{name: didge, group: didge, is_drum: true, volume: 110, pan: 60, expression: 112, {vcsl("Aerophones/Lip Aerophones/Didgeridoo")}}}
parts:
{part("lead_part", "lead", lead)}
{part("second_part", "second", second)}
{part("strum_part", "strum", strum)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("sticks_part", "sticks", sticks)}
{part("didge_part", "didge", didge)}
processing:
  groups:
{chain("lead", 120, 0.18, 1.4)}
{chain("second", 140, 0.22, 1.6)}
{chain("strum", 100, 0.1, 1.0)}
{chain("bass", 35, 0, 0)}
{chain("kit", 30, 0.08, 0.9)}
{chain("sticks", 300, 0.1, 0.8, STICKS_COMP)}
{chain("didge", 40, 0.08, 1.2)}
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
    bed: [strum, bass, kit, sticks, didge]
    tune: [lead, second]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
