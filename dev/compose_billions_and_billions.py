"""Billions and Billions: Carl Stargan's song, a cosmic synth-orchestral theme.
Writes its MusicIR v3 score:

    python3 dev/compose_billions_and_billions.py scores/active/billions_and_billions.music.yaml

Jon, 2026-10-29: "compose a song specifically for Carl Stargan ... a
completely original tune using high quality instruments. Make it a standout
single for the game." Carl is the astronomer of Eureka's observatory: look
up, the pale dot above the cable is the station, billions and billions of
stars, you are made of starstuff.

Jon, 2026-11-24 (5.8): "sooooo sappy ... a sappy broadway musical love song
... it's not giving me awe of the universe." Jon, 2026-12-05 (5.8), of a
rework that kept the tunes and the orchestra: "very similar to what it was.
I'm looking for more of a vangelis feel." So the song is rebuilt from the
sound up, with new tunes: analog-synth brass with a slow swell, a lead that
scoops into its long notes and sings with a delayed vibrato, a sequencer
under everything, star bells, a rolling grand piano, timpani and big
reverberant drum hits, and a wash of reverb. It starts on the sound: bar 1
is a timpani boom under a brass chord, not a pulse.

D major at 72 BPM, 60 bars, the whole song loops:
  first_light    1-8   the boom, brass swells over a D pedal: D, G/D, Bb/D, C/D;
                       the star bells come out one by one, the sequencer wakes
  voyage         9-24  the voyage theme on the synth lead: long notes that climb
                       and hold, twice; the second time turns to Bb and C and
                       lands high on D
  starstuff     25-32  the grand piano rolls, the brass has the starstuff theme
                       over Bm G D A, choir pad, half-time drum hits
  pale_blue_dot 33-40  the pulse stops; bells alone over Bbmaj7 C Dsus2, the tempo
                       eases to 60 and returns through a timpani roll
  summit        41-56  the voyage theme with everything: lead and brass in
                       octaves, real choir, piano, timpani
  afterglow     57-60  the pedal chords again, thinning, back to the boom at bar 1
"""

from __future__ import annotations

import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 72
OUT = Path(sys.argv[1])
rng = random.Random(1934)  # Carl Sagan's birth year

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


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
        #: pitch-bend points (beat, value), for the lead's scoops and vibrato
        self.bend: list[tuple[float, int]] = []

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
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}"]
        if self.bend:
            pts = ", ".join(f"[{{ticks: {round(b * 960)}}}, {v}]" for b, v in sorted(self.bend))
            lines.append(f"{indent}  automation:")
            lines.append(f"{indent}    - {{id: {clip_id}_bend, pitch_bend: 0, interpolation: linear, resolution: 1/128, points: [{pts}]}}")
        lines.append(f"{indent}  events:")
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> float:
    """The first beat of bar n, in beats."""
    return (n - 1) * 4.0


lead = Clip(0.0, 2)
brass = Clip(0.004, 3)
strings = Clip(0.0, 0)
warm = Clip(0.0, 0)
choir_pad = Clip(0.0, 0)
choir_f = Clip(0.006, 2)
choir_m = Clip(0.006, 2)
piano = Clip(0.003, 4)
seq = Clip(0.0, 3)
bells = Clip(0.002, 6)
bass = Clip(0.0, 2)
timpani = Clip(0.002, 3)
kit = Clip(0.002, 3)

# ---- Harmony ---------------------------------------------------------------------------
#: a five-voice spread for the brass and the string pad, low to high
VOICING = {
    "D": ["D3", "A3", "D4", "F#4", "A4"], "Dadd9": ["D3", "A3", "E4", "F#4", "A4"],
    "G/D": ["D3", "G3", "D4", "G4", "B4"], "Bb/D": ["D3", "F3", "Bb3", "D4", "F4"],
    "C/D": ["D3", "G3", "C4", "E4", "G4"], "Bm": ["B2", "F#3", "B3", "D4", "F#4"],
    "G": ["G2", "D3", "G3", "B3", "D4"], "A": ["A2", "E3", "A3", "C#4", "E4"],
    "Asus4": ["A2", "E3", "A3", "D4", "E4"], "Em": ["E3", "B3", "E4", "G4", "B4"],
    "Bb": ["Bb2", "F3", "Bb3", "D4", "F4"], "C": ["C3", "G3", "C4", "E4", "G4"],
    "Bbmaj7": ["Bb2", "F3", "A3", "D4", "F4"], "C6": ["C3", "G3", "A3", "E4", "G4"],
    "Dsus2": ["D3", "A3", "D4", "E4", "A4"], "Gm": ["G2", "D3", "G3", "Bb3", "D4"],
}
ROOT = {"D": "D", "Dadd9": "D", "G/D": "D", "Bb/D": "D", "C/D": "D", "Bm": "B", "G": "G", "A": "A",
        "Asus4": "A", "Em": "E", "Bb": "Bb", "C": "C", "Bbmaj7": "Bb", "C6": "C", "Dsus2": "D", "Gm": "G"}
#: the chord's own notes (pitch classes) for the bells and the piano, without the pedal under it
COLOR = {
    "D": "D E F# A B", "Dadd9": "D E F# A", "G/D": "G B D A", "Bb/D": "Bb D F C", "C/D": "C E G D",
    "Bm": "B D F# A", "G": "G B D A", "A": "A C# E B", "Asus4": "A D E B", "Em": "E G B D",
    "Bb": "Bb D F C", "C": "C E G D", "Bbmaj7": "Bb D F A", "C6": "C E G A", "Dsus2": "D E A",
    "Gm": "G Bb D A",
}

PEDAL = ["Dadd9", "Dadd9", "G/D", "G/D", "Bb/D", "C/D", "D", "D"]
VOYAGE_1 = ["D", "D", "Bm", "G", "D", "A", "G", "A"]
VOYAGE_2 = ["D", "D", "Bm", "G", "Bb", "C", "D", "D"]
STARSTUFF = ["Bm", "G", "D", "A", "Bm", "G", "Em", "Asus4"]
DOT = ["Bbmaj7", "C6", "Dsus2", "Dsus2", "Gm", "Bbmaj7", "Asus4", "A"]
AFTERGLOW = ["D", "G/D", "Bb/D", "C/D"]
SECTIONS = [("first_light", 1, PEDAL), ("voyage", 9, VOYAGE_1 + VOYAGE_2), ("starstuff", 25, STARSTUFF),
            ("pale_blue_dot", 33, DOT), ("summit", 41, VOYAGE_1 + VOYAGE_2), ("afterglow", 57, AFTERGLOW)]
END_BAR = 61  # the song; bars 61-63 are the silent ring the loop's tail fills
RING_END = 64
harmony: dict[int, str] = {}
for _, first, chords in SECTIONS:
    for k, chord in enumerate(chords):
        harmony[first + k] = chord


def voicing(chord: str, shift: int = 0) -> list[int]:
    return [midi(x) + shift for x in VOICING[chord]]


def pcs(chord: str) -> list[int]:
    return [NOTE[x] for x in COLOR[chord].split()]


# ---- Tunes -----------------------------------------------------------------------------
#: The voyage theme, one bar per chord of VOYAGE_1: (beat, duration, note). Long notes that climb
#: a fourth and hold; every held note is a place for the lead to scoop up and sing.
VOYAGE_A = [
    [(0.0, 2.0, "A4"), (2.0, 1.0, "D5"), (3.0, 1.0, "E5")],
    [(0.0, 4.0, "F#5")],
    [(0.0, 1.5, "E5"), (1.5, 0.5, "D5"), (2.0, 2.0, "F#5")],
    [(0.0, 4.0, "B4")],
    [(0.0, 2.0, "A4"), (2.0, 1.0, "D5"), (3.0, 1.0, "E5")],
    [(0.0, 3.0, "A5"), (3.0, 1.0, "G5")],
    [(0.0, 2.0, "F#5"), (2.0, 1.0, "E5"), (3.0, 1.0, "D5")],
    [(0.0, 4.0, "E5")],
]
#: The second half of the second statement, over Bb C D D: the turn to the flat side, then the
#: theme lands an octave up on the tonic's fifth and holds it.
VOYAGE_B = [
    [(0.0, 2.0, "F5"), (2.0, 1.0, "D5"), (3.0, 1.0, "Bb4")],
    [(0.0, 2.0, "C5"), (2.0, 1.0, "E5"), (3.0, 1.0, "G5")],
    [(0.0, 4.0, "A5")],
    [(0.0, 4.0, "A5")],
]
#: The starstuff theme over STARSTUFF: a broad answer that reaches up to D6 and settles on A.
STARSTUFF_TUNE = [
    [(0.0, 3.0, "F#5"), (3.0, 1.0, "G5")],
    [(0.0, 4.0, "D5")],
    [(0.0, 3.0, "A5"), (3.0, 1.0, "B5")],
    [(0.0, 4.0, "E5")],
    [(0.0, 2.0, "F#5"), (2.0, 2.0, "A5")],
    [(0.0, 3.0, "B5"), (3.0, 1.0, "D6")],
    [(0.0, 4.0, "G5")],
    [(0.0, 4.0, "A5")],
]
#: The bells' line in the dot, the top of each chord, slow.
DOT_BELLS = [
    [(0.0, 4.0, "A5")], [(0.0, 2.0, "G5"), (2.0, 2.0, "E5")], [(0.0, 4.0, "E5")],
    [(0.0, 2.0, "F#5"), (2.0, 2.0, "A5")], [(0.0, 2.0, "Bb5"), (2.0, 2.0, "G5")],
    [(0.0, 2.0, "F5"), (2.0, 2.0, "D5")], [(0.0, 4.0, "D5")], [(0.0, 2.0, "C#5"), (2.0, 2.0, "E5")],
]

#: Every tune note, (start, end, key): the bells step off these.
MELODY: list[tuple[float, float, int]] = []

BEND_PER_SEMITONE = 4096  # the patch bends two semitones at full scale


def sing(n0: int, phrase, vel: int, octave: int = 0, brass_double: int | None = None):
    """The lead plays the phrase; long notes scoop up from below and grow a vibrato. With
    `brass_double`, the brass doubles the line that many octaves down."""
    for k, notes in enumerate(phrase):
        for at, dur, name in notes:
            start = T(n0 + k) + at
            key = midi(name) + 12 * octave
            # legato: each note runs into the next
            lead.note(start, dur + 0.04, key, vel + (8 if dur >= 2 else 0))
            MELODY.append((start, start + dur, key))
            if brass_double is not None:
                brass.note(start, dur * 0.98, key - 12 * brass_double, vel - 8)
            if dur >= 1.5:
                lead.bend += [(start, -BEND_PER_SEMITONE // 3), (start + 0.18, 0)]
                onset, top = start + 0.7, start + dur - 0.1
                t = onset
                while t < top:
                    depth = min(1.0, (t - onset) / 0.8) * BEND_PER_SEMITONE * 0.14
                    phase = 2 * math.pi * 4.6 * (t - onset) * 60 / BPM  # 4.6 Hz
                    lead.bend.append((round(t, 4), int(depth * math.sin(phase))))
                    t += 1 / 24
                lead.bend.append((top, 0))


# ---- Beds ------------------------------------------------------------------------------
def brass_swell(n: int, chord: str, bars: int, vel: int):
    brass.note(T(n), 4.0 * bars - 0.08, voicing(chord), vel)


def strings_bar(n: int, chord: str, vel: int, bars: int = 1):
    strings.note(T(n), 4.0 * bars - 0.05, voicing(chord, 12)[1:], vel)


def warm_bar(n: int, chord: str, vel: int, bars: int = 1):
    # the patch doubles an octave down, so it is written an octave up
    warm.note(T(n), 4.0 * bars - 0.05, voicing(chord, 12)[:4], vel)


def bass_bar(n: int, chord: str, vel: int, pulse: bool, pedal: bool = False):
    # Sub 1 sounds an octave under the written key: written D3 is heard as D2
    root = midi(("D" if pedal else ROOT[chord]) + "3")
    if root > midi("F#3"):
        root -= 12
    if pulse:  # eighths on the root, an octave leap on the "and" of 2 and 4
        for i in range(8):
            bass.note(T(n) + 0.5 * i, 0.42, root + (12 if i in (3, 7) else 0), vel + (8 if i % 2 == 0 else 0))
    else:
        bass.note(T(n), 3.95, root, vel)


def sequencer(n: int, chord: str, vel: int, pedal: bool = False):
    """Sixteenths: root, octave, fifth, octave, with the chord's colour note on the last of each beat."""
    root = midi(("D" if pedal else ROOT[chord]) + "3")
    if root > midi("G3"):
        root -= 12
    color = [p for p in pcs(chord) if p != root % 12]
    for i in range(16):
        step = i % 4
        if step == 3:
            c = color[(i // 4) % len(color)]
            key = root + 12 + ((c - root) % 12)
        else:
            key = (root, root + 12, root + 7, root + 12)[step]
        seq.note(T(n) + 0.25 * i, 0.16, key, vel + (10 if step == 0 else 0))


def piano_roll(n: int, chord: str, vel: int):
    """The grand rolls sixteenths up through two octaves and back, sustained like a pedal."""
    v = voicing(chord)
    up = [v[0], v[1], v[2], v[3], v[4], v[2] + 12, v[3] + 12, v[4] + 12]
    order = up + up[::-1]
    for i, key in enumerate(order):
        piano.note(T(n) + 0.25 * i, min(1.5, 4.0 - 0.25 * i), key, vel + (10 if i % 4 == 0 else 0) - (6 if i >= 8 else 0))


def choir_bar(n: int, chord: str, vel: int, bars: int = 1):
    v = voicing(chord)
    choir_m.note(T(n), 4.0 * bars - 0.1, v[:2], vel)
    choir_f.note(T(n), 4.0 * bars - 0.1, [x + 12 for x in v[2:4]], vel - 4)


def stars(n: int, chord: str, count: int, vel: int):
    """Star bells: notes of the chord at random eighths, high, never on a sung note."""
    slots = rng.sample(range(8), count)
    for s in sorted(slots):
        at = T(n) + 0.5 * s
        sung = {key % 12 for a, b, key in MELODY if a <= at + 1.0 and b > at}
        choices = [p for p in pcs(chord) if all((p - k) % 12 not in (1, 11) for k in sung)]
        if not choices:
            continue
        p = rng.choice(choices)
        key = midi("D6") + ((p - NOTE["D"]) % 12) - (12 if rng.random() < 0.4 else 0)
        bells.note(at, 1.5, key, vel + rng.randint(-8, 8))


KICK, SNARE, CRASH, FLOOR_TOM, LOW_TOM = 36, 38, 49, 41, 43


def boom(n: int, beat: float, vel: int, crash: bool = False):
    """The big hit: kick, floor tom and timpani together, under a long reverb."""
    t = T(n) + beat
    kit.note(t, 0.5, KICK, vel)
    kit.note(t, 0.5, FLOOR_TOM, vel - 6)
    timpani.note(t, 1.5, midi("D3"), vel)
    if crash:
        kit.note(t, 2.0, CRASH, vel - 14)


def timpani_roll(n: int, beats: float, key: str, v0: int, v1: int, start: float = 0.0):
    steps = int(beats * 6)
    for i in range(steps):
        timpani.note(T(n) + start + i / 6, 0.2, midi(key), int(v0 + (v1 - v0) * i / max(1, steps - 1)))


def cymbal_swell(n: int, beats: float, v0: int, v1: int, start: float = 0.0):
    steps = int(beats * 8)
    for i in range(steps):
        kit.note(T(n) + start + i / 8, 0.15, CRASH, int(v0 + (v1 - v0) * i / max(1, steps - 1)))


# ---- The song --------------------------------------------------------------------------
# first_light: the boom, then brass swells over the pedal; stars come out one at a time
boom(1, 0.0, 112)
for k, chord in enumerate(PEDAL):
    n = 1 + k
    if k in (0, 2, 4, 5, 6):
        span = 2 if k in (0, 2) else 1
        brass_swell(n, chord, span if k != 6 else 2, 84 + 4 * (k // 2))
    warm_bar(n, chord, 70)
    bass_bar(n, chord, 82, pulse=False, pedal=True)
    if k >= 2:
        strings_bar(n, chord, 60 + 4 * k)
    stars(n, chord, min(1 + k // 2, 3), 60)
    if k >= 6:
        sequencer(n, chord, 52 + 8 * (k - 6), pedal=True)
timpani_roll(8, 2.0, "A2", 46, 96, start=2.0)
cymbal_swell(8, 2.0, 30, 80, start=2.0)

# voyage: the theme on the lead, twice
sing(9, VOYAGE_A, 92)
sing(17, VOYAGE_A[:4] + VOYAGE_B, 96)
for k, chord in enumerate(VOYAGE_1 + VOYAGE_2):
    n = 9 + k
    sequencer(n, chord, 68 + (6 if k >= 8 else 0))
    warm_bar(n, chord, 66)
    strings_bar(n, chord, 70 + (8 if k >= 8 else 0))
    bass_bar(n, chord, 88, pulse=k >= 8)
    if k % 2 == 0:
        boom(n, 0.0, 96 + (8 if k >= 8 else 0), crash=k in (0, 8))
    if k >= 8:
        kit.note(T(n) + 2.0, 0.5, SNARE, 92)
    if k >= 12:
        brass_swell(n, chord, 1, 80)
    stars(n, chord, 1, 52)
timpani_roll(24, 2.0, "A2", 50, 104, start=2.0)

# starstuff: the grand rolls, the brass has the tune, half-time drums
for k, notes in enumerate(STARSTUFF_TUNE):
    for at, dur, name in notes:
        start = T(25 + k) + at
        brass.note(start, dur * 0.98, midi(name) - 12, 96)
        lead.note(start, dur + 0.04, midi(name), 84)
        MELODY.append((start, start + dur, midi(name)))
        if dur >= 1.5:
            lead.bend += [(start, -BEND_PER_SEMITONE // 3), (start + 0.18, 0)]
for k, chord in enumerate(STARSTUFF):
    n = 25 + k
    piano_roll(n, chord, 74)
    choir_pad.note(T(n), 3.95, voicing(chord, 12)[1:4], 72)
    strings_bar(n, chord, 76)
    sequencer(n, chord, 62)
    bass_bar(n, chord, 90, pulse=True)
    boom(n, 0.0, 100, crash=k == 0)
    kit.note(T(n) + 2.0, 0.5, SNARE, 100)
    stars(n, chord, 1, 50)

# pale_blue_dot: the pulse stops; the bells alone over the flat side, then the roll back
for k, notes in enumerate(DOT_BELLS):
    for at, dur, name in notes:
        bells.note(T(33 + k) + at, dur, midi(name), 80)
        MELODY.append((T(33 + k) + at, T(33 + k) + at + dur, midi(name)))
for k, chord in enumerate(DOT):
    n = 33 + k
    choir_pad.note(T(n), 3.95, voicing(chord, 12)[1:4], 64 + 2 * k)
    warm_bar(n, chord, 62)
    bass_bar(n, chord, 74, pulse=False)
    if k >= 4:
        stars(n, chord, 1, 46)
    if k >= 6:
        sequencer(n, chord, 48 + 10 * (k - 6))
timpani_roll(39, 8.0, "A2", 36, 108)
cymbal_swell(40, 4.0, 24, 92)

# summit: the voyage theme with everything; the brass doubles the lead an octave down
sing(41, VOYAGE_A, 104, brass_double=1)
sing(49, VOYAGE_A[:4] + VOYAGE_B, 108, brass_double=1)
for k, chord in enumerate(VOYAGE_1 + VOYAGE_2):
    n = 41 + k
    sequencer(n, chord, 72)
    piano_roll(n, chord, 70)
    choir_bar(n, chord, 84 + (6 if k >= 8 else 0))
    strings_bar(n, chord, 82)
    warm_bar(n, chord, 64)
    bass_bar(n, chord, 92, pulse=True)
    boom(n, 0.0, 108, crash=k in (0, 8, 12))
    kit.note(T(n) + 2.0, 0.5, SNARE, 106)
    if k in (7, 15):
        timpani_roll(n, 2.0, "A2", 60, 110, start=2.0)

# afterglow: the pedal chords, thinning, back to the boom
for k, chord in enumerate(AFTERGLOW):
    n = 57 + k
    brass_swell(n, chord, 1, 80 - 6 * k)
    warm_bar(n, chord, 66)
    strings_bar(n, chord, 66 - 4 * k)
    bass_bar(n, chord, 80, pulse=False, pedal=True)
    sequencer(n, chord, 60 - 6 * k, pedal=True)
    stars(n, chord, 2, 54)
cymbal_swell(60, 2.0, 24, 70, start=2.0)

progression = [harmony.get(n, "D") for n in range(1, RING_END)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, library_ref: {ref}}}"


ECHO = round(60000 / BPM * 0.75)  # a dotted eighth
LEAD_PATCH = "Luna/Brass/Analog Brass"
form_rows = [
    ("first_light", 1, 9, 0.35, 0.3, "the boom; brass swells over a D pedal; star bells; the sequencer wakes"),
    ("voyage", 9, 25, 0.65, 0.6, "the voyage theme on the synth lead, twice; the second turns to Bb and C"),
    ("starstuff", 25, 33, 0.85, 0.8, "the grand rolls, the brass has the starstuff theme, half-time drums"),
    ("pale_blue_dot", 33, 41, 0.3, 0.3, "bells alone over Bbmaj7 C Dsus2, slower; a timpani roll back"),
    ("summit", 41, 57, 1.0, 1.0, "the voyage theme with everything: lead and brass in octaves, choir"),
    ("afterglow", 57, 61, 0.4, 0.35, "the pedal chords, thinning, back to the boom at bar 1"),
]
ring_row = "  - {id: ring, from: {bar: 61, beat: 1}, to: {bar: 64, beat: 1}, energy: 0.1, density: 0.0, role: 'silence: the loop tail, the reverb rings into it and is added onto bar 1'}"
form_yaml = "\n".join(
    f"  - {{id: {i}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: {d}, loopable: true, role: '{r}'}}"
    for i, a, b, e, d, r in form_rows) + "\n" + ring_row
score = f"""schema: ambition.musicir.v3
id: billions_and_billions
title: Billions and Billions
description: >-
  Carl Stargan's song: a cosmic synth-orchestral theme in D major at 72 BPM.
  It opens on a timpani boom under analog brass swelling over a D pedal (D,
  G/D, Bb/D, C/D) while star bells come out one by one. A sequencer wakes and
  the synth lead sings the voyage theme, long notes that scoop up and hold
  with a delayed vibrato; the second time it turns to Bb and C and lands high.
  The grand piano rolls under the brass's starstuff theme; the pale blue dot
  is bells alone over Bbmaj7 C Dsus2, slower; the summit is the voyage theme
  with lead and brass in octaves, real choir, timpani and big reverberant
  hits. The whole song loops. Generated by
  dev/compose_billions_and_billions.py: edit that, not this file.
notes:
  - 'Form: first_light 1-8, voyage 9-24, starstuff 25-32, pale_blue_dot 33-40, summit 41-56, afterglow 57-60, ring 61-63 (the silent loop tail); the afterglow ends on C/D and hands to the boom on D at bar 1.'
  - 'Tempo: 72, easing to 60 across bar 32 for the dot, back to 72 across bars 37-40.'
  - 'Layered for a room: bed (warm pad, string pad, bass), motion (sequencer, piano), tune (lead, bells), power (brass, choir), drums (kit, timpani).'
seed: 1934
timebase: {{ppq: 960}}
meter: 4/4
tempo:
  bpm: {BPM}
  events:
    - {{from: {{bar: 32, beat: 1}}, to: {{bar: 33, beat: 1}}, bpm: [{BPM}, 60], curve: linear}}
    - {{from: {{bar: 37, beat: 1}}, to: {{bar: 41, beat: 1}}, bpm: [60, {BPM}], curve: linear}}
key: D major
end: {{bar: {RING_END}, beat: 1}}
form:
{form_yaml}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(progression)}]
instruments:
  - {{name: lead, group: lead, program: synth_brass_1, volume: 112, pan: 64, expression: 116, {surge(LEAD_PATCH)}}}
  - {{name: brass, group: brass, program: synth_brass_2, volume: 104, pan: 64, expression: 108, {surge("Luna/Brass/Analog Brass")}}}
  - {{name: strings, group: pad, program: string_ensemble_2, volume: 100, pan: 64, expression: 104, {surge("Rozzer/Pads/Symphonic Strings")}}}
  - {{name: warm, group: pad, program: pad_warm, volume: 96, pan: 64, expression: 100, {surge("Pads/MKS-70 Warm Pad")}}}
  - {{name: choir_pad, group: synth_choir, program: synth_voice, volume: 96, pan: 64, expression: 100, {surge("Pads/Retro Choir")}}}
  - {{name: choir_f, group: choir, program: choir_aahs, volume: 98, pan: 64, expression: 102, {sfz("vpo.choir")}}}
  - {{name: choir_m, group: choir, program: choir_aahs, volume: 100, pan: 64, expression: 104, {sfz("vpo.choir_male")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 104, pan: 64, expression: 108, {sfz("freepats.salamander_grand")}}}
  - {{name: seq, group: seq, program: lead_saw, volume: 96, pan: 64, expression: 100, {surge("Polysynths/Jupiter-8")}}}
  - {{name: bells, group: bells, program: tubular_bells, volume: 100, pan: 64, expression: 104, {surge("Luna/Bells/Tubular Bellsish")}}}
  - {{name: bass, group: bass, program: synth_bass_1, volume: 110, pan: 64, expression: 112, {surge("Basses/Sub 1")}}}
  - {{name: timpani, group: timpani, volume: 110, pan: 64, expression: 112, is_drum: true, {sfz("orchestra.timpani")}}}
  - {{name: kit, group: drums, volume: 120, pan: 64, expression: 118, is_drum: true, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("brass_part", "brass", brass)}
{part("strings_part", "strings", strings)}
{part("warm_part", "warm", warm)}
{part("choir_pad_part", "choir_pad", choir_pad)}
{part("choir_f_part", "choir_f", choir_f)}
{part("choir_m_part", "choir_m", choir_m)}
{part("piano_part", "piano", piano)}
{part("seq_part", "seq", seq)}
{part("bells_part", "bells", bells)}
{part("bass_part", "bass", bass)}
{part("timpani_part", "timpani", timpani)}
{part("kit_part", "kit", kit)}
processing:
  groups:
    lead:
      chain:
        - {{processor: highpass, cutoff_hz: 150}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 3000, q: 0.8, db: 3.0}}
        - {{processor: lowpass, cutoff_hz: 10000}}
        - processor: pedalboard
          effects:
            - {{effect: chorus, rate_hz: 0.5, depth: 0.2, mix: 0.3}}
            - {{effect: delay, delay_ms: {ECHO}, feedback: 0.3, mix: 0.18}}
        - {{processor: reverb, wet: 0.38, decay_seconds: 5.0, damping_hz: 5000}}
        - {{processor: gain, gain_db: 1.0}}
    brass:
      chain:
        - {{processor: highpass, cutoff_hz: 110}}
        - {{processor: lowpass, cutoff_hz: 8500}}
        - processor: pedalboard
          effects:
            - {{effect: chorus, rate_hz: 0.3, depth: 0.25, mix: 0.35}}
        - {{processor: reverb, wet: 0.36, decay_seconds: 5.5, damping_hz: 4500}}
        - {{processor: gain, gain_db: -6.0}}
        - {{processor: balance, position: -0.1}}
    pad:
      chain:
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: lowpass, cutoff_hz: 6000}}
        - {{processor: reverb, wet: 0.4, decay_seconds: 6.0, damping_hz: 4000}}
        - {{processor: gain, gain_db: -16.0}}
    synth_choir:
      chain:
        - {{processor: highpass, cutoff_hz: 150}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: reverb, wet: 0.42, decay_seconds: 6.0, damping_hz: 4500}}
        - {{processor: gain, gain_db: -15.0}}
    choir:
      chain:
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: lowpass, cutoff_hz: 6500}}
        - {{processor: reverb, wet: 0.42, decay_seconds: 6.0, damping_hz: 4500}}
        - {{processor: gain, gain_db: -8.0}}
    piano:
      chain:
        - {{processor: highpass, cutoff_hz: 70}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 12.0, release_ms: 110.0, makeup_db: 1.0}}
        - {{processor: reverb, wet: 0.36, decay_seconds: 4.5, damping_hz: 5000}}
        - {{processor: gain, gain_db: -2.0}}
        - {{processor: balance, position: 0.15}}
    seq:
      chain:
        - {{processor: highpass, cutoff_hz: 100}}
        - {{processor: lowpass, cutoff_hz: 3200}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: {ECHO}, feedback: 0.3, mix: 0.25}}
        - {{processor: reverb, wet: 0.25, decay_seconds: 3.5}}
        - {{processor: gain, gain_db: -14.0}}
    bells:
      chain:
        - {{processor: highpass, cutoff_hz: 300}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: {ECHO * 2}, feedback: 0.4, mix: 0.3}}
        - {{processor: reverb, wet: 0.45, decay_seconds: 6.0, damping_hz: 6000}}
        - {{processor: gain, gain_db: -10.0}}
        - {{processor: balance, position: 0.2}}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 28}}
        - {{processor: lowpass, cutoff_hz: 1800}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 2.6, attack_ms: 20.0, release_ms: 120.0, makeup_db: 2.0}}
        - {{processor: gain, gain_db: -10.0}}
    timpani:
      chain:
        - {{processor: highpass, cutoff_hz: 35}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: reverb, wet: 0.35, decay_seconds: 4.5}}
        - {{processor: gain, gain_db: -2.0}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 32}}
        - {{processor: lowpass, cutoff_hz: 11000}}
        - {{processor: compressor, threshold_db: -18.0, ratio: 3.0, attack_ms: 10.0, release_ms: 80.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.4, decay_seconds: 3.5, damping_hz: 4500}}
        - {{processor: gain, gain_db: -6.0}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: low_shelf, hz: 140, q: 0.7, db: -2.5}}
          - {{type: peak, hz: 3500, q: 0.7, db: 3.0}}
      - {{processor: compressor, threshold_db: -24.0, ratio: 2.2, attack_ms: 20.0, release_ms: 160.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.2}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [pad, synth_choir, bass]
    motion: [seq, piano]
    tune: [lead, bells]
    power: [brass, choir]
    drums: [drums, timpani]
  sections:
    - {{id: song, form: [first_light, voyage, starstuff, pale_blue_dot, summit, afterglow], loop: true, tail: ring}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars")
