"""The Sun Is a Group Project: a radio song.
Writes its MusicIR v3 score:

    python3 dev/compose_the_sun_is_a_group_project.py scores/active/the_sun_is_a_group_project.music.yaml

The sun shines because hydrogen nuclei fuse: none of them can do it alone.
So the song is a group project. It is sunny indie pop with a chorus to sing
along to, and in the middle it does what group projects do: one member, the
electric piano, carries the whole song alone for four bars, chords and tune
at once. Then the others turn up one a bar (the bass, the drums, the
glockenspiel and the claps, the synth) and they fuse: the last chorus with
everyone in it, strings and all. Every melody is original.

120 BPM, 4/4, straight eighths. D major. 48 bars, about 1:36. The loop
point is a verse turning into a chorus, as at bar 16; the build and the
fusion sit in the middle.
  chorus     1-8    the hook: synth lead, glockenspiel an octave up, claps
  verse      9-16   the verse tune on the synth over guitar and electric piano
  chorus2   17-24   the hook again
  alone     25-28   the electric piano alone, doing everyone's part
  join      29-32   the others turn up, one a bar
  fusion    33-40   the hook with everyone, strings and all
  verse2    41-48   the verse, back to the chorus at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 120
OUT = Path(sys.argv[1])
rng = random.Random(4)  # four hydrogen nuclei make one helium

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, CRASH = 36, 38, 42, 46, 49
CLAP = 60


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

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


FORM = [("chorus", 1, 9), ("verse", 9, 17), ("chorus2", 17, 25), ("alone", 25, 29), ("join", 29, 33),
        ("fusion", 33, 41), ("verse2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

CHORUS = ["G", "A", "F#m", "Bm", "G", "A", "D", "A"]
VERSE = ["D", "Bm", "G", "A", "D", "Bm", "Em", "A"]
PROG = CHORUS + VERSE + CHORUS + ["D", "Bm", "G", "A"] + ["Em", "G", "A", "A"] + CHORUS + VERSE
assert len(PROG) == END_BAR - 1
CHORD = {"D": ["D", "F#", "A"], "Bm": ["B", "D", "F#"], "G": ["G", "B", "D"], "A": ["A", "C#", "E"],
         "F#m": ["F#", "A", "C#"], "Em": ["E", "G", "B"]}

#: The chorus hook over CHORUS, in (beat, length, note).
HOOK = [
    [(0, 0.5, "B4"), (0.5, 1, "D5"), (1.5, 0.5, "E5"), (2, 0.5, "D5"), (2.5, 1.5, "B4")],
    [(0, 0.5, "C#5"), (0.5, 1, "E5"), (1.5, 0.5, "F#5"), (2, 0.5, "E5"), (2.5, 1.5, "A4")],
    [(0, 0.5, "C#5"), (0.5, 1, "F#5"), (1.5, 0.5, "A5"), (2, 0.5, "F#5"), (2.5, 1.5, "C#5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "F#5"), (1, 1, "B5"), (2, 1, "A5"), (3, 1, "F#5")],
    [(0, 0.5, "B4"), (0.5, 1, "D5"), (1.5, 0.5, "E5"), (2, 0.5, "D5"), (2.5, 1.5, "B4")],
    [(0, 0.5, "C#5"), (0.5, 1, "E5"), (1.5, 0.5, "A5"), (2, 0.5, "G5"), (2.5, 1.5, "E5")],
    [(0, 1, "F#5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 1, "A5"), (3, 1, "F#5")],
    [(0, 2, "E5"), (2, 0.5, "A4"), (2.5, 0.5, "C#5"), (3, 1, "E5")],
]
#: The verse tune over VERSE: talkier, lower, with room to breathe on each downbeat.
VERSE_TUNE = [
    [(0.5, 0.5, "F#4"), (1, 0.5, "A4"), (1.5, 0.5, "B4"), (2, 1, "A4"), (3, 0.5, "F#4"), (3.5, 0.5, "E4")],
    [(0, 1.5, "D4"), (1.5, 0.5, "F#4"), (2, 0.5, "B4"), (2.5, 0.5, "A4"), (3, 1, "F#4")],
    [(0.5, 0.5, "G4"), (1, 0.5, "B4"), (1.5, 0.5, "D5"), (2, 1, "B4"), (3, 0.5, "A4"), (3.5, 0.5, "G4")],
    [(0, 2, "E4"), (2, 0.5, "A4"), (2.5, 0.5, "C#5"), (3, 1, "E5")],
    [(0.5, 0.5, "F#4"), (1, 0.5, "A4"), (1.5, 0.5, "B4"), (2, 1, "A4"), (3, 0.5, "D5"), (3.5, 0.5, "C#5")],
    [(0, 1.5, "B4"), (1.5, 0.5, "A4"), (2, 0.5, "F#4"), (2.5, 0.5, "D4"), (3, 1, "F#4")],
    [(0, 0.5, "G4"), (0.5, 0.5, "B4"), (1, 1, "E5"), (2, 0.5, "D5"), (2.5, 0.5, "B4"), (3, 1, "G4")],
    [(0, 1.5, "A4"), (1.5, 0.5, "B4"), (2, 0.5, "C#5"), (2.5, 0.5, "D5"), (3, 1, "E5")],
]

lead = Clip(0.002, 3)
glock = Clip(0.002, 3)
rhodes = Clip(0.003, 4)
guitar = Clip(0.002, 4)
bass = Clip(0.002, 3)
kit = Clip(0.003, 5)
claps = Clip(0.006, 6)
strings = Clip(0.0, 2)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (6 if pos == 0 else 0))


def voicing(chord: str, low: str) -> list[int]:
    out, floor = [], midi(low)
    for name in CHORD[chord]:
        pitch = 12 * (floor // 12) + NOTE[name]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


# ---- The tune -----------------------------------------------------------------------------------------
for first in (1, 17, 33):
    play(HOOK, first, lead, 94 if first < 33 else 100)
    play(HOOK, first, glock, 76 if first < 33 else 84, shift=12)
play(VERSE_TUNE, 9, lead, 88)
play(VERSE_TUNE, 41, lead, 90)
play(HOOK, 33, rhodes, 70, shift=-12)
# Alone: the electric piano plays the verse tune and its own chords at once.
play(VERSE_TUNE[:4], 25, rhodes, 82, shift=12)
# Join: the synth turns up last, with the hook's pickup.
for pos, dur, name in ((2, 0.5, "A4"), (2.5, 0.5, "C#5"), (3, 0.5, "E5"), (3.5, 0.5, "F#5")):
    lead.note(T(32) + F(pos), F(dur) * F(9, 10), name, 92)

# ---- The band, member by member ----------------------------------------------------------------------
STRUM = [(0, "down", 0), (1, "down", -4), (1.5, "up", -14), (2.5, "up", -10), (3, "down", -4), (3.5, "up", -14)]
for n in range(1, END_BAR):
    chord, section, t = PROG[n - 1], SECTION[n], T(n)
    alone = section == "alone"
    joined = {29: {"bass"}, 30: {"bass", "drums"}, 31: {"bass", "drums", "glock"}, 32: {"bass", "drums", "glock", "synth"}}.get(n)
    has = lambda member: (not alone) and (joined is None or member in joined)
    # Electric piano: chords on one and the "and" of two, everywhere; alone it plays every beat.
    if alone:
        for b in range(4):
            rhodes.note(t + b, F(9, 10), voicing(chord, "D3"), 76 if b % 2 == 0 else 66)
    else:
        rhodes.note(t, F(3, 2), voicing(chord, "D4"), 64)
        rhodes.note(t + F(5, 2), F(1), voicing(chord, "D4"), 58)
    # Acoustic guitar strum, not during the solo or the arrivals.
    if has("guitar") and joined is None:
        low = midi(f"{CHORD[chord][0]}2")
        low += 12 if low < midi("E2") else 0
        shape = [low] + voicing(chord, "G3") + [voicing(chord, "G3")[0] + 12]
        for pos, way, dv in STRUM:
            strings_ = shape if way == "down" else shape[::-1][:3]
            for s, pitch in enumerate(strings_):
                guitar.note(t + F(pos) + F(s, 100), F(1, 2) if way == "up" else F(9, 10), pitch, 74 + dv)
    # Bass: eighths on the root, an octave jump on the "and" of three.
    if has("bass"):
        r = midi(f"{CHORD[chord][0]}1")
        r += 12 if r < midi("E1") else 0
        for e in range(8):
            pitch = r + 12 if e == 5 else r
            bass.note(t + F(e, 2), F(2, 5), pitch, 90 if e % 2 == 0 else 76)
    # Drums: kick on one, the "and" of two, three; snare on two and four; eighth hats.
    if has("drums"):
        loud = {"chorus": 80, "verse": 72, "chorus2": 80, "join": 76, "fusion": 86, "verse2": 74}[section]
        for pos in (0, 1.5, 2):
            kit.note(t + F(pos), F(1, 2), KICK, loud + 12)
        kit.note(t + 1, F(1, 4), SNARE, loud + 4)
        kit.note(t + 3, F(1, 4), SNARE, loud + 8)
        for e in range(8):
            kit.note(t + F(e, 2), F(1, 4), OPEN_HAT if (section in ("chorus", "chorus2", "fusion") and e == 7) else HAT,
                     loud - (16 if e % 2 else 6))
    if has("glock") and section in ("chorus", "chorus2", "fusion", "join"):
        claps.note(t + 1, F(1, 4), CLAP, 86)
        claps.note(t + 3, F(1, 4), CLAP, 90)
    if joined and "glock" in joined:
        tones = voicing(chord, "A5")
        for e in range(8):
            glock.note(t + F(e, 2), F(1, 2), tones[[0, 1, 2, 1][e % 4]], 70 if e % 2 else 78)
    if section == "fusion":
        strings.note(t, F(4), voicing(chord, "A3"), 72)
# The fusion: one big hit from everyone.
kit.note(T(33), F(2), CRASH, 104)
for n in (1, 17):
    kit.note(T(n), F(2), CRASH, 86)
# A snare run into the fusion.
for k in range(8):
    kit.note(T(32) + 2 + F(k, 4), F(1, 8), SNARE, 70 + 4 * k)

for clip in (lead, glock, rhodes, guitar, bass, kit, claps, strings):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 0.0, "glock": 16.0, "rhodes": 3.0, "guitar": 3.0, "bass": 10.0, "kit": 12.0, "claps": 18.0, "strings": -9.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: {d}, loopable: true, role: '{role.replace(chr(39), chr(39) * 2)}'}}"
    for (name, a, b), e, d, role in zip(FORM, (0.85, 0.6, 0.85, 0.3, 0.6, 1.0, 0.65), (0.85, 0.6, 0.85, 0.25, 0.55, 1.0, 0.6), (
        "the hook", "the verse", "the hook again", "the electric piano does everyone's part",
        "the others turn up, one a bar", "the hook with everyone", "the verse, back to the chorus")))


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: the_sun_is_a_group_project
title: The Sun Is a Group Project
description: >-
  Sunny indie pop for the radio. The sun shines because hydrogen fuses and
  none of it can do it alone, so the song is a group project: a sing-along
  chorus on a synth lead and glockenspiel, a verse over strummed guitar and
  electric piano, and in the middle the electric piano carries the whole song
  alone until the others turn up one a bar and fuse into the last chorus.
  D major, 120 BPM. Generated by dev/compose_the_sun_is_a_group_project.py:
  edit that, not this file.
notes:
  - 'Form: chorus 1-8, verse 9-16, chorus2 17-24, alone 25-28, join 29-32, fusion 33-40, verse2 41-48; bar 48 turns to the chorus at bar 1 as bar 16 does.'
  - 'Every melody here is original. The previous v1 sing-along is scores/archive/the_sun_is_a_group_project_v1.music.yaml.'
  - 'The acoustic guitar is silent unless CC100 is up; it is set to 126.'
seed: 4
timebase: {{ppq: 960}}
meter: 4/4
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
  - {{name: lead, group: lead, program: lead_saw, volume: 100, pan: 60, expression: 104, {surge("Luna/Leads/Melody Saw")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 74, expression: 100, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 104, pan: 50, expression: 106, {sfz("epiano.rhodes")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 104, pan: 80, expression: 106, controls: {{100: 126}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {sfz("drums.muldjord")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 56, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claps")}}}
  - {{name: strings, group: strings, program: pad_warm, volume: 92, pan: 64, expression: 96, {surge("Luna/Strings/Somewhat Rather Silky")}}}
parts:
{part("lead_part", "lead", lead)}
{part("glock_part", "glock", glock)}
{part("rhodes_part", "rhodes", rhodes)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("claps_part", "claps", claps)}
{part("strings_part", "strings", strings)}
processing:
  groups:
{chain("lead", 150, 0.14, 1.2)}
{chain("glock", 500, 0.2, 1.5)}
{chain("rhodes", 90, 0.14, 1.3)}
{chain("guitar", 90, 0.12, 1.1)}
{chain("bass", 40, 0, 0)}
{chain("kit", 30, 0.08, 0.8)}
{chain("claps", 200, 0.16, 1.0)}
{chain("strings", 150, 0.24, 2.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhodes, guitar, bass, kit]
    tune: [lead, glock]
    group: [claps, strings]
  sections:
    - {{id: song, form: [chorus, verse, chorus2, alone, join, fusion, verse2], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
