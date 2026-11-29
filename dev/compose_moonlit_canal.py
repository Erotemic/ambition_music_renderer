"""Moonlit Canal: a barcarolle for the radio.
Writes its MusicIR v3 score:

    python3 dev/compose_moonlit_canal.py scores/examples/moonlit_canal.music.yaml

The first version (3.5) was a demonstration that the renderer could be calm:
sparse piano, mallets, winds and pads with algorithmic sparkles, on General
MIDI. A calm piece on a canal at night already has a form: the barcarolle,
the boatman's song in six-eight, the left hand rocking like the boat. A piano
rocks, a flute sings, a clarinet takes the song lower while a cello answers
it, the moon goes behind a cloud in F minor and the cello has the tune, and
the flute and clarinet sing it together before the piano rocks alone again,
which is the loop. Every melody here is original.

6/8 at dotted quarter = 56 (quarter = 84), A flat major, 40 bars, about 1:26.
  drift   1-4    the piano rocking, a harp ripple
  song    5-12   the flute's song over the piano
  song2  13-20   the clarinet's song, the flute high above, a cello answering, strings
  cloud  21-28   F minor: the cello's song, vibraphone on the water
  song3  29-36   flute and clarinet in thirds
  drift2 37-40   the piano rocking alone, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 84
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1880)  # about when the barcarolle had become every nocturne's boat

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
AB_MAJOR = [8, 10, 0, 1, 3, 5, 7]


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


FORM = [("drift", 1, 5), ("song", 5, 13), ("song2", 13, 21), ("cloud", 21, 29), ("song3", 29, 37), ("drift2", 37, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

DRIFT = ["Ab", "Dbmaj7", "Ab", "Eb7"]
SONG = ["Ab", "Fm", "Dbmaj7", "Eb7", "Ab", "Cm7", "Bbm7", "Eb7"]
CLOUD = ["Fm", "Db", "Bbm7", "Eb7", "Fm", "Db", "Bbm7", "Eb7"]
SONG3 = SONG[:7] + ["Ab"]
PROG = DRIFT + SONG + SONG + CLOUD + SONG3 + DRIFT
assert len(PROG) == END_BAR - 1
CHORD = {"Ab": ["Ab", "C", "Eb"], "Dbmaj7": ["Db", "F", "Ab", "C"], "Eb7": ["Eb", "G", "Bb", "Db"], "Fm": ["F", "Ab", "C"],
         "Cm7": ["C", "Eb", "G", "Bb"], "Bbm7": ["Bb", "Db", "F", "Ab"], "Db": ["Db", "F", "Ab"]}


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[name] - floor) % 12 for name in CHORD[chord])


def tone(chord: str, index: int, low: str) -> int:
    pitch = 12 * (midi(low) // 12) + NOTE[CHORD[chord][index]]
    return pitch + 12 if pitch < midi(low) else pitch


def third_below(pitch: int) -> int:
    steps, p = 0, pitch
    while steps < 2:
        p -= 1
        if p % 12 in AB_MAJOR:
            steps += 1
    return p


# ---- Songs (positions in quarter beats; a bar is three) --------------------------------------------------
SONG_TUNE = [
    [(0, 1, "C6"), (1, 0.5, "Bb5"), (1.5, 1.5, "Ab5")],
    [(0, 1, "C6"), (1, 0.5, "Db6"), (1.5, 1, "C6"), (2.5, 0.5, "Ab5")],
    [(0, 1.5, "F5"), (1.5, 1, "Ab5"), (2.5, 0.5, "C6")],
    [(0, 1.5, "Bb5"), (1.5, 1.5, "G5")],
    [(0, 1, "Eb6"), (1, 0.5, "Db6"), (1.5, 1.5, "C6")],
    [(0, 1, "Bb5"), (1, 0.5, "C6"), (1.5, 1, "Eb6"), (2.5, 0.5, "G5")],
    [(0, 1.5, "Db6"), (1.5, 1, "F5"), (2.5, 0.5, "Ab5")],
    [(0, 3, "G5")],
]
SONG_HOME = SONG_TUNE[:7] + [[(0, 3, "Ab5")]]
CLOUD_TUNE = [
    [(0, 1.5, "C4"), (1.5, 1, "Ab3"), (2.5, 0.5, "C4")], [(0, 1.5, "F4"), (1.5, 1.5, "Db4")],
    [(0, 1, "Db4"), (1, 0.5, "C4"), (1.5, 1.5, "Bb3")], [(0, 1.5, "G3"), (1.5, 1.5, "Bb3")],
    [(0, 1.5, "Ab3"), (1.5, 1, "C4"), (2.5, 0.5, "F4")], [(0, 1.5, "Ab4"), (1.5, 1.5, "F4")],
    [(0, 1.5, "Db4"), (1.5, 1.5, "F4")], [(0, 1.5, "G4"), (1.5, 1.5, "Eb4")],
]
#: The cello's answers in the second song: a figure in each bar's second half.
ANSWERS = {14: ["Ab3", "C4"], 16: ["G3", "Bb3"], 18: ["G3", "Eb3"], 20: ["Bb3", "G3"]}
DESCANT = ["Eb6", "F6", "F6", "Eb6", "Eb6", "Eb6", "F6", "Eb6"]

flute = Clip(0.004, 3)
clarinet = Clip(0.004, 3)
cello = Clip(0.004, 3)
piano = Clip(0.004, 4)
harp = Clip(0.003, 4)
vibes = Clip(0.003, 3)
strings = Clip(0.004, 2)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, harmony=None, legato=F(19, 20)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            pitch = midi(name) + shift
            if harmony:
                pitch = harmony(pitch)
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, pitch, vel + (6 if F(pos) in (0, F(3, 2)) else 0))


play(SONG_TUNE, 5, flute, 84)
play(SONG_TUNE, 13, clarinet, 84, -12)
for k, name in enumerate(DESCANT):
    flute.note(T(13 + k), BAR - F(1, 8), name, 44)
for n, (a, b) in ANSWERS.items():
    cello.note(T(n) + F(3, 2), F(3, 4), a, 72)
    cello.note(T(n) + F(9, 4), F(3, 4), b, 68)
play(CLOUD_TUNE, 21, cello, 86)
play(SONG_HOME, 29, flute, 88)
play(SONG_HOME, 29, clarinet, 76, harmony=lambda p: third_below(p) - 12)

# ---- The boat: piano, harp, water, strings ----------------------------------------------------------------
for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    chord = PROG[n - 1]
    # The left hand rocks: the root low, then the fifth, the tenth, the octave, the tenth, the fifth.
    low = tone(chord, 0, "E2")
    rock = [low, tone(chord, 2, "C3"), tone(chord, 1, "Ab3"), low + 24, tone(chord, 1, "Ab3"), tone(chord, 2, "C3")]
    for i, pitch in enumerate(rock):
        piano.note(t + F(i, 2), F(1, 2) if i else F(3, 2), pitch, (66 if i == 0 else 52) + (4 if i == 3 else 0))
    if section in ("drift", "drift2"):  # alone, the right hand answers the rocking with the chord's top
        piano.note(t, F(3, 2), close(chord, "Eb4"), 60)
        piano.note(t + F(3, 2), F(3, 2), close(chord, "Eb4"), 56)
    if n % 2 == 1 and section != "cloud":  # a harp ripple up the chord every second bar
        tones = close(chord, "Ab3") + close(chord, "Ab4")
        for i, pitch in enumerate(tones[:6]):
            harp.note(t + F(i, 6), F(3, 2) - F(i, 6), pitch, 58 + 2 * i)  # rings half a bar, out of the tune's passing notes
    if section == "cloud":  # moonlight on the water: chord tones, high and slow
        tones = close(chord, "C5")
        for i, at in enumerate((F(0), F(3, 2))):  # (the vibraphone's samples stop at F6)
            vibes.note(t + at, F(3, 2), tones[(n + i) % len(tones)], 58)
    if section in ("song2", "cloud", "song3"):
        strings.note(t, BAR - F(1, 8), close(chord, "Ab3"), 50 if section != "song3" else 56)

for clip in (flute, clarinet, cello, piano, harp, vibes, strings):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"flute": 0.0, "clarinet": 0.0, "cello": 4.0, "piano": 2.0, "harp": 0.0, "vibes": 0.0, "strings": -4.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: 0.35, density: 0.4, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: moonlit_canal
title: Moonlit Canal Nocturne
description: >-
  A barcarolle: the piano rocks like a boat in six-eight, a flute sings, a
  clarinet takes the song lower while a cello answers, the moon goes behind a
  cloud in F minor and the cello has the tune, flute and clarinet sing it in
  thirds, and the piano rocks alone again, which loops. A flat major, dotted
  quarter = 56. Generated by dev/compose_moonlit_canal.py: edit that, not this
  file.
notes:
  - 'Form: drift 1-4, song 5-12, song2 13-20, cloud 21-28, song3 29-36, drift2 37-40; drift2 is the drift, so the loop runs inside the rocking piano.'
  - 'Every melody here is original. The first version is scores/archive/moonlit_canal_v1.music.yaml.'
seed: 1880
timebase: {{ppq: 960}}
meter: 6/8
tempo: {BPM}
key: Ab major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: flute, group: flute, program: flute, volume: 100, pan: 70, expression: 104, controls: {{1: 88}}, {sfz("vpo.flute_solo_perf")}}}
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 100, pan: 56, expression: 104, controls: {{1: 84}}, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: cello, group: cello, program: cello, volume: 104, pan: 50, expression: 106, {sfz("strings.cello")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 62, expression: 104, {sfz("freepats.salamander_grand")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 72, expression: 104, {vcsl("Chordophones/Composite Chordophones/Concert Harp")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 60, expression: 104, {vcsl("Idiophones/Struck Idiophones/Vibraphone - Soft Mallets")}}}
  - {{name: strings, group: strings, program: string_ensemble_2, volume: 100, pan: 60, expression: 104, {sfz("vpo.strings")}}}
parts:
{part("flute_part", "flute", flute)}
{part("clarinet_part", "clarinet", clarinet)}
{part("cello_part", "cello", cello)}
{part("piano_part", "piano", piano)}
{part("harp_part", "harp", harp)}
{part("vibes_part", "vibes", vibes)}
{part("strings_part", "strings", strings)}
processing:
  groups:
{chain("flute", 200, 0.26, 2.4)}
{chain("clarinet", 120, 0.26, 2.4)}
{chain("cello", 50, 0.24, 2.4)}
{chain("piano", 40, 0.22, 2.2)}
{chain("harp", 80, 0.28, 2.6)}
{chain("vibes", 150, 0.32, 3.0)}
{chain("strings", 80, 0.3, 2.8)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -22.0, ratio: 1.8, attack_ms: 20.0, release_ms: 240.0, makeup_db: 1.0, knee_db: 8.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -6.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, harp, vibes, strings]
    tune: [flute, clarinet, cello]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {float((END_BAR - 1) * BAR * 60 / BPM):.0f} s")
