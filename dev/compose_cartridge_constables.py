"""Cartridge Constables: the platform police on patrol, as a chiptune march. A radio cue.
Writes its MusicIR v3 score:

    python3 dev/compose_cartridge_constables.py scores/active/cartridge_constables.music.yaml

The first version (3.0, "major polish") had the right idea, a strict but goofy
chiptune patrol, played on General MIDI squares, music box and whistle. This
one is built from the chip voices themselves in Surge XT: two pulse channels,
a triangle-like bass and noise drums, writing the way a sound chip makes you
write: echoes made by a second channel an eighth behind, chords as arpeggios.

It is a march, because constables march. The patrol theme, a HALT! where the
band stops dead and a whistle trills while the lead interrogates you in G
minor, and a broad trio in the subdominant as a march trio should be. Then the
cartridge glitches: the trio stutters, sinks an octave a beat, cuts out, and a
boot arpeggio brings the patrol back as though nothing happened. Every melody
here is original, and no real company is named.

138 BPM, 4/4, Bb major, 48 bars, about 1:23.
  patrol    1-8    the theme; pulse two echoes it an eighth behind
  patrol2   9-16   the theme over arpeggiated chords
  halt     17-24   HALT! stabs, the whistle, the interrogation (G minor)
  trio     25-32   E flat major: a broad tune over the arpeggios
  glitch   33-36   stutter, sink, silence, boot
  patrol3  37-44   the theme with echo and arpeggios
  vamp     45-48   the march bass and drums with the arpeggios, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 138
OUT = Path(sys.argv[1])
rng = random.Random(1985)  # the year a console's lockout chip made publishers ask permission

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT = 36, 38, 60


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, vel_jitter: int = 0):
        self.events: list[tuple] = []
        self.vel_jitter = vel_jitter

    def note(self, at, dur, pitches, vel, shift: int = 0):
        at = F(at).limit_denominator(960)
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
    return F((n - 1) * 4)


FORM = [("patrol", 1, 9), ("patrol2", 9, 17), ("halt", 17, 25), ("trio", 25, 33), ("glitch", 33, 37),
        ("patrol3", 37, 45), ("vamp", 45, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

A_PROG = [[(0, "Bb")], [(0, "Bb")], [(0, "Cm"), (2, "F7")], [(0, "Bb")], [(0, "Eb")], [(0, "Edim7")],
          [(0, "Bb"), (2, "F7")], [(0, "Bb")]]
HALT = [[(0, "Gm")], [(0, "D7")], [(0, "Gm")], [(0, "D7")], [(0, "Cm")], [(0, "Gm")], [(0, "Am7b5"), (2, "D7")], [(0, "Bb7")]]
TRIO = [[(0, "Eb")], [(0, "Ab")], [(0, "Eb")], [(0, "Bb7")], [(0, "Eb")], [(0, "Ab")], [(0, "Eb"), (2, "Bb7")], [(0, "Eb")]]
GLITCH = [[(0, "Eb")], [(0, "Eb")], [(0, "Eb")], [(0, "F7")]]
VAMP = [[(0, "Bb")], [(0, "F7")], [(0, "Bb")], [(0, "F7")]]
BARS = A_PROG + A_PROG + HALT + TRIO + GLITCH + A_PROG + VAMP
assert len(BARS) == END_BAR - 1
CHORD = {
    "Bb": ["Bb", "D", "F"], "Cm": ["C", "Eb", "G"], "F7": ["F", "A", "C", "Eb"], "Eb": ["Eb", "G", "Bb"],
    "Edim7": ["E", "G", "Bb", "Db"], "Gm": ["G", "Bb", "D"], "D7": ["D", "F#", "A", "C"], "Am7b5": ["A", "C", "Eb", "G"],
    "Bb7": ["Bb", "D", "F", "Ab"], "Ab": ["Ab", "C", "Eb"],
}


def chord_at(n: int, beat) -> str:
    current = BARS[n - 1][0][1]
    for at, name in BARS[n - 1]:
        if beat >= at:
            current = name
    return current


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[name] - floor) % 12 for name in CHORD[chord])


def root(chord: str, low: str) -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name]
    return pitch + 12 if pitch < midi(low) else pitch


# ---- Tunes ----------------------------------------------------------------------------------------------
THEME = [
    [(0, 0.5, "F5"), (0.5, 0.5, "F5"), (1, 0.5, "D5"), (1.5, 0.5, "F5"), (2, 1, "Bb5"), (3, 0.5, "A5"), (3.5, 0.5, "Bb5")],
    [(0, 1, "C6"), (1, 0.5, "Bb5"), (1.5, 0.5, "A5"), (2, 1.5, "F5"), (3.5, 0.5, "D5")],
    [(0, 0.5, "Eb5"), (0.5, 0.5, "G5"), (1, 0.5, "C6"), (1.5, 0.5, "Bb5"), (2, 0.5, "A5"), (2.5, 0.5, "F5"), (3, 1, "Eb5")],
    [(0, 1, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "Bb5"), (2, 1.5, "D6")],
    [(0, 0.5, "Eb6"), (0.5, 0.5, "D6"), (1, 0.5, "C6"), (1.5, 0.5, "Bb5"), (2, 1, "G5"), (3, 1, "Bb5")],
    [(0, 0.5, "Db6"), (0.5, 0.5, "Bb5"), (1, 0.5, "G5"), (1.5, 0.5, "E5"), (2, 1, "G5"), (3, 1, "Bb5")],
    [(0, 1, "D6"), (1, 1, "Bb5"), (2, 0.5, "A5"), (2.5, 0.5, "C6"), (3, 1, "Eb6")],
    [(0, 0.5, "D6"), (0.5, 0.5, "D6"), (1, 1, "Bb5"), (2, 0.5, "F5"), (2.5, 0.5, "F5"), (3, 0.5, "Bb4")],
]
#: The interrogation: bars 18, 20 and 21-24 (17 and 19 are HALT!).
QUESTIONS = {
    18: [(0, 0.5, "F#5"), (0.5, 0.5, "A5"), (1, 0.5, "C6"), (1.5, 0.5, "A5"), (2, 1, "D6")],
    20: [(0, 0.5, "A5"), (0.5, 0.5, "F#5"), (1, 0.5, "D5"), (1.5, 0.5, "C5"), (2, 1.5, "D5")],
    21: [(0, 1, "Eb5"), (1, 0.5, "G5"), (1.5, 0.5, "C6"), (2, 1, "Eb6"), (3, 0.5, "D6"), (3.5, 0.5, "C6")],
    22: [(0, 1, "Bb5"), (1, 0.5, "D6"), (1.5, 0.5, "Bb5"), (2, 1, "G5"), (3, 1, "D5")],
    23: [(0, 0.5, "C6"), (0.5, 0.5, "A5"), (1, 0.5, "Eb5"), (1.5, 0.5, "G5"), (2, 0.5, "F#5"), (2.5, 0.5, "A5"), (3, 1, "C6")],
    24: [(0, 0.5, "D6"), (0.5, 0.5, "D6"), (1, 0.5, "Ab5"), (1.5, 0.5, "F5"), (2, 1, "D5"), (3, 1, "Ab5")],
}
TRIO_TUNE = [
    [(0, 2, "G5"), (2, 1, "Bb5"), (3, 1, "Eb6")],
    [(0, 3, "C6"), (3, 1, "Ab5")],
    [(0, 2, "Bb5"), (2, 1, "G5"), (3, 1, "Eb5")],
    [(0, 2, "F5"), (2, 1, "Ab5"), (3, 1, "D6")],
    [(0, 2, "Eb6"), (2, 1, "D6"), (3, 1, "C6")],
    [(0, 2, "C6"), (2, 1, "Ab5"), (3, 1, "F5")],
    [(0, 2, "G5"), (2, 2, "F5")],
    [(0, 4, "Eb5")],
]

pulse1 = Clip(2)
pulse2 = Clip(3)
gameboy = Clip(2)
tri = Clip(2)
kick = Clip(2)
snare = Clip(4)
hat = Clip(4)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, delay=F(0), legato=F(4, 5)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos) + delay, F(dur) * legato, name, vel + (6 if pos == 0 else 0), shift)


def arps(n: int, vel: int, low: str = "Bb4", start=F(0), end=F(4)):
    """A chord as a chip plays it: its tones in turn, a sixteenth each."""
    i = 0
    beat = start
    while beat < end:
        tones = close(chord_at(n, beat), low)
        tones = tones + [tones[0] + 12]
        cycle = tones + tones[-2:0:-1]
        pulse2.note(T(n) + beat, F(1, 5), cycle[i % len(cycle)], vel + (8 if i % 4 == 0 else 0))
        i += 1
        beat += F(1, 4)


play(THEME, 1, pulse1, 92)
play(THEME, 1, pulse2, 60, delay=F(1, 2))  # the echo: pulse two, an eighth behind
play(THEME, 9, pulse1, 94)
for n in range(9, 17):
    arps(n, 62)
for n, tune in QUESTIONS.items():
    play([tune], n, pulse1, 94)
play(TRIO_TUNE, 25, gameboy, 96, legato=F(19, 20))
for n in range(25, 33):
    arps(n, 60, "G4")
play(THEME, 37, pulse1, 98)
play(THEME, 37, pulse2, 58, delay=F(1, 2))
for n in range(45, 49):
    arps(n, 64)

# HALT! The band stops dead twice, and the whistle trills where it stopped.
for n in (17, 19):
    chord = chord_at(n, 0)
    for at in (F(0), F(1)):
        pulse1.note(T(n) + at, F(2, 5), close(chord, "G5")[-1], 112)
        pulse2.note(T(n) + at, F(2, 5), close(chord, "D5"), 100)
        tri.note(T(n) + at, F(2, 5), root(chord, "F2"), 110)
        kick.note(T(n) + at, F(1, 4), KICK, 116)
        snare.note(T(n) + at, F(1, 4), SNARE, 110)
    for i in range(12):  # thirty-second notes between two notes a half step apart: the whistle
        pulse1.note(T(n) + 2 + F(i, 8), F(1, 9), "Bb6" if i % 2 == 0 else "A6", 72 + 2 * i)
    pulse1.note(T(n) + F(7, 2), F(1, 3), "Bb6", 96)

# The glitch: the trio's first sixteenth over and over, then the power sinks, then nothing, then boot.
for i in range(16):
    gameboy.note(T(33) + F(i, 4), F(1, 5), "G5", 96 - i)
    pulse2.note(T(33) + F(i, 4), F(1, 5), close("Eb", "G4")[0] + (12 if i % 8 >= 4 else 0), 64)
for beat, octave in enumerate((5, 4, 3)):
    gameboy.note(T(34) + beat, F(9, 10), f"G{octave}", 92 - 8 * beat)
    tri.note(T(34) + beat, F(9, 10), midi("Eb3") - 12 * (beat // 2), 96 - 8 * beat)
snare.note(T(35) + 2, F(1, 8), SNARE, 50)  # the click of the cartridge going back in
boot = ["F4", "A4", "C5", "Eb5", "F5", "A5", "C6", "Eb6"]
for i, name in enumerate(boot):
    pulse1.note(T(36) + F(i, 2), F(2, 5), name, 76 + 3 * i)
pulse2.note(T(36) + 0, F(31, 8), ["F5", "A5", "C6"], 58)
tri.note(T(36), F(15, 8), "F2", 96)
tri.note(T(36) + 2, F(15, 8), "C3", 96)
for i in range(8):
    snare.note(T(36) + 2 + F(i, 4), F(1, 8), SNARE, 64 + 6 * i)

# ---- The march: triangle bass, kick, snare, hat ----------------------------------------------------------
for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    if section == "glitch" or (section == "halt" and n in (17, 19)):
        continue
    lift = {"patrol": 0, "patrol2": 4, "halt": -2, "trio": 2, "patrol3": 8, "vamp": 0}[section]
    # Triangle: root and fifth, a beat each, a march bass.
    for beat in range(4):
        chord = chord_at(n, beat)
        r = root(chord, "F2")
        fifth = r + (NOTE[CHORD[chord][2]] - NOTE[CHORD[chord][0]]) % 12
        pitch = r if beat % 2 == 0 else (fifth if fifth <= midi("E3") else fifth - 12)
        tri.note(t + beat, F(4, 5), pitch, 96 + lift // 2)
    for beat in (0, 2):
        kick.note(t + beat, F(1, 4), KICK, 108 + lift // 2)
    for beat in (1, 3):
        snare.note(t + beat, F(1, 4), SNARE, 96 + lift)
    for i in range(8):
        hat.note(t + F(i, 2), F(1, 8), HAT, (70 if i % 2 else 56) + lift)
    if n % 4 == 0 and section != "halt":  # a march-snare roll into every fourth bar line
        for i in range(6):
            snare.note(t + 3 + F(i, 6), F(1, 12), SNARE, 70 + 5 * i)

for clip in (pulse1, pulse2, gameboy, tri, kick, snare, hat):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"pulse1": 4.0, "pulse2": -12.0, "gameboy": 2.0, "tri": -2.0, "kick": 5.5, "snare": 5.5, "hat": -2.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.6 if name == 'glitch' else 0.8}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, lp: int, wet: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + f"        - {{processor: lowpass, cutoff_hz: {lp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: 0.7}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: cartridge_constables
title: Cartridge Constables
description: >-
  The platform police on patrol, as a chiptune march on Surge XT chip voices:
  two pulse channels, a triangle-like bass and noise drums. The patrol theme,
  a HALT! with a whistle and an interrogation in G minor, a march trio in E
  flat, and a cartridge glitch that reboots into the patrol. Bb major,
  138 BPM. Generated by dev/compose_cartridge_constables.py: edit that, not
  this file.
notes:
  - 'Form: patrol 1-8, patrol2 9-16, halt 17-24, trio 25-32, glitch 33-36, patrol3 37-44, vamp 45-48; the vamp is the march with its arpeggios, so the loop runs inside it.'
  - 'Every melody here is original, and no real company is named. The first version is scores/archive/cartridge_constables_v1.music.yaml.'
seed: 1985
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: Bb major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(bar[0][1] for bar in BARS)}]
instruments:
  - {{name: pulse1, group: pulse1, program: lead_square, volume: 96, pan: 58, expression: 100, {surge("Templates/Init Square")}}}
  - {{name: pulse2, group: pulse2, program: lead_square, volume: 96, pan: 72, expression: 100, {surge("Leads/Square")}}}
  - {{name: gameboy, group: gameboy, program: lead_square, volume: 96, pan: 60, expression: 100, {surge("Luna/Leads/Gameboy")}}}
  - {{name: tri, group: tri, program: synth_bass_1, volume: 104, pan: 64, expression: 106, {surge("Templates/Init Sine")}}}
  - {{name: kick, group: kick, program: synth_drum, volume: 106, pan: 64, expression: 108, {surge("Luna/Drums/NES Kick")}}}
  - {{name: snare, group: snare, program: synth_drum, volume: 100, pan: 62, expression: 104, {surge("Luna/Drums/Noise Snare 1")}}}
  - {{name: hat, group: hat, program: synth_drum, volume: 96, pan: 68, expression: 100, {surge("Luna/Drums/Noise Snare 2")}}}
parts:
{part("pulse1_part", "pulse1", pulse1)}
{part("pulse2_part", "pulse2", pulse2)}
{part("gameboy_part", "gameboy", gameboy)}
{part("tri_part", "tri", tri)}
{part("kick_part", "kick", kick)}
{part("snare_part", "snare", snare)}
{part("hat_part", "hat", hat)}
processing:
  groups:
{chain("pulse1", 150, 8000, 0.08)}
{chain("pulse2", 200, 7000, 0.1)}
{chain("gameboy", 150, 8000, 0.1)}
{chain("tri", 40, 3000, 0)}
{chain("kick", 30, 8000, 0)}
{chain("snare", 150, 10000, 0.06)}
{chain("hat", 3000, 14000, 0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.0, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -6.2, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [tri, kick, snare, hat]
    tune: [pulse1, pulse2, gameboy]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
