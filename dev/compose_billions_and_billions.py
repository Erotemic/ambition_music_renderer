"""Billions and Billions: Carl Stargan's song, a cosmic synth-and-piano theme.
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
I'm looking for more of a vangelis feel." Jon, 2026-12-05 (5.9), of the
first synth version: "Certainly more the feel I was looking for, but this
song needs to be fantastic ... weird interactions or tuning issues ... NO
CHOIR! ... we want some salamander chords in addition to good surge xt
synths."

What the tuning measurement of that render's stems found, and what changed:
  - the timpani's "D" sounded about 150 cents flat (its strongest partial;
    no estimator agrees on a pitch), booming every two bars under D major:
    the booms are now the orchestral bass drum and the kick, which have no
    pitch to be wrong;
  - the floor tom in the boom rang at its own pitch: gone;
  - the string pad and the sequencer patches drift 10-20 cents note to note:
    replaced by patches measured in tune (see STRINGS_PATCH, SEQ_PATCH);
  - the lead scooped up a third of a semitone into every long note, against
    a brass doubling that did not: no scoops, a gentler vibrato, no chorus;
  - dotted-eighth echoes with feedback carried the lead and the bells across
    chord changes (an F from the Bb bar under the C bar's E): shorter, lower;
  - the sequencer and the bells added sixths and ninths: now chord tones only;
  - held accompaniment sat a semitone from the tune's passing notes: every
    held chord drops any note a minor second from a tune note it sounds
    under (see `clear`).
The choir is gone; the Salamander grand plays chords throughout.

D major at 72 BPM, 60 bars, the whole song loops:
  first_light    1-8   the boom; brass swells and piano chords over a D pedal:
                       D, G/D, Bb/D, C/D; star bells; the sequencer wakes
  voyage         9-24  the voyage theme on the synth lead, twice, over piano
                       chords that push on the "and" of 2; the second time it
                       turns to Bb and C and lands high on D
  starstuff     25-32  the grand rolls, the brass has the starstuff theme
                       over Bm G D A, half-time drum hits
  pale_blue_dot 33-40  the pulse stops; bells and soft piano over Bbmaj7 C
                       Dsus2, the tempo eases to 60 and returns through a roll
  summit        41-56  the voyage theme with everything: lead and brass in
                       octaves, driving piano chords
  afterglow     57-60  the pedal chords again, thinning, back to the boom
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

LEAD_PATCH = "Luna/Brass/Analog Brass"
BRASS_PATCH = "Luna/Brass/Analog Brass"
STRINGS_PATCH = "Luna/Strings/Synthier Strings"
WARM_PATCH = "Pads/MKS-70 Warm Pad"
SEQ_PATCH = "Polysynths/FM Poly"  # sounds an octave under the written key
BELLS_PATCH = "Luna/Bells/Tubular Bellsish"
BASS_PATCH = "Basses/Sub 1"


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
        #: pitch-bend points (beat, value), for the lead's vibrato
        self.bend: list[tuple[float, int]] = []

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        keys = [p if isinstance(p, int) else midi(p) for p in pitches]
        if keys:
            self.events.append((at, F(dur), keys, vel))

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
piano = Clip(0.003, 4)
seq = Clip(0.0, 3)
bells = Clip(0.002, 6)
bass = Clip(0.0, 2)
boomer = Clip(0.0, 3)
kit = Clip(0.002, 3)

# ---- Harmony ---------------------------------------------------------------------------
#: a five-voice spread for the brass, the pads and the piano, low to high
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


def chord_pcs(chord: str) -> list[int]:
    """The pitch classes of the chord as voiced, root first."""
    out: list[int] = []
    for key in voicing(chord):
        if key % 12 not in out:
            out.append(key % 12)
    return out


# ---- Tunes -----------------------------------------------------------------------------
#: The voyage theme, one bar per chord of VOYAGE_1: (beat, duration, note). Long notes that climb
#: a fourth and hold.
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

#: Every tune note, (start, end, key): held accompaniment steps off these (see `clear`).
MELODY: list[tuple[float, float, int]] = []

BEND_PER_SEMITONE = 4096  # Analog Brass bends about two semitones at full scale (measured)


def clear(keys: list[int], start: float, end: float) -> list[int]:
    """Drop the keys that would sound a minor second (or a major seventh) from any tune note
    sounding in [start, end)."""
    sung = {key % 12 for a, b, key in MELODY if a < end and b > start}
    return [k for k in keys if all((k - s) % 12 not in (1, 11) for s in sung)]


def sing(n0: int, phrase, vel: int, octave: int = 0, brass_double: int | None = None, vibrato: bool = True):
    """The lead plays the phrase; long notes grow a gentle delayed vibrato. With `brass_double`,
    the brass doubles the line that many octaves down."""
    for k, notes in enumerate(phrase):
        for at, dur, name in notes:
            start = T(n0 + k) + at
            key = midi(name) + 12 * octave
            lead.note(start, dur * 0.97, key, vel + (8 if dur >= 2 else 0))
            MELODY.append((start, start + dur, key))
            if brass_double is not None:
                brass.note(start, dur * 0.97, key - 12 * brass_double, vel - 8)
            if vibrato and dur >= 2:
                onset, top = start + 0.9, start + dur * 0.97 - 0.05
                t = onset
                while t < top:
                    depth = min(1.0, (t - onset) / 0.8) * BEND_PER_SEMITONE * 0.09  # about 10 cents
                    phase = 2 * math.pi * 4.8 * (t - onset) * 60 / BPM  # 4.8 Hz
                    lead.bend.append((round(t, 4), int(depth * math.sin(phase))))
                    t += 1 / 24
                lead.bend.append((round(top, 4), 0))


# ---- Beds ------------------------------------------------------------------------------
def held(clip: Clip, n: int, keys: list[int], beats: float, vel: int, at: float = 0.0):
    start = T(n) + at
    keys = clear(keys, start, start + beats)
    clip.note(start, beats, keys, vel)


def brass_swell(n: int, chord: str, bars: int, vel: int):
    held(brass, n, voicing(chord), 4.0 * bars - 0.08, vel)


def strings_bar(n: int, chord: str, vel: int, bars: int = 1, shift: int = 12):
    held(strings, n, voicing(chord, shift)[1:], 4.0 * bars - 0.05, vel)


def warm_bar(n: int, chord: str, vel: int, bars: int = 1):
    # the patch doubles an octave down, so it is written an octave up
    held(warm, n, voicing(chord, 12)[:4], 4.0 * bars - 0.05, vel)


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
    """Sixteenths on chord tones only: root, octave, fifth, octave, and the third on the last
    sixteenth of each beat (a sus chord's fourth or second)."""
    root = midi(("D" if pedal else ROOT[chord]) + "3")
    if root > midi("G3"):
        root -= 12
    pcs = chord_pcs(chord)
    third = [p for p in pcs if p not in (root % 12, (root + 7) % 12)]
    for i in range(16):
        step = i % 4
        if step == 3 and third:
            key = root + 12 + ((third[(i // 4) % len(third)] - root) % 12)
        else:
            key = (root, root + 12, root + 7, root + 12)[step]
        start = T(n) + 0.25 * i
        if clear([key], start, start + 0.25):
            seq.note(start, 0.16, key + 12, vel + (10 if step == 0 else 0))  # FM Poly: written up


def piano_chord(n: int, chord: str, at: float, beats: float, vel: int, octave_bass: bool = True, top: bool = True):
    """A grand-piano chord: the root in octaves in the left hand, the voicing an octave up in the
    right."""
    root = midi(ROOT[chord] + "2")
    if root > midi("F#2"):
        root -= 12
    left = [root, root + 12] if octave_bass else []
    right = voicing(chord, 12)[1:] if top else voicing(chord)[1:]
    start = T(n) + at
    keys = left + clear(right, start, start + beats)
    piano.note(start, beats, keys, vel)


def piano_push(n: int, chord: str, vel: int):
    """The voyage pattern: the chord on the bar, pushed again on the "and" of 2."""
    piano_chord(n, chord, 0.0, 1.45, vel)
    piano_chord(n, chord, 1.5, 2.45, vel - 10, octave_bass=False)


def piano_drive(n: int, chord: str, vel: int):
    """The summit pattern: the chord on every beat, accented on 1 and 3, octaves under 1 and 3."""
    for b in range(4):
        piano_chord(n, chord, float(b), 0.9, vel + (8 if b % 2 == 0 else -4), octave_bass=b % 2 == 0)


def piano_roll(n: int, chord: str, vel: int):
    """The grand rolls sixteenths up through two octaves and back, sustained like a pedal."""
    v = voicing(chord)
    up = [v[0], v[1], v[2], v[3], v[4], v[2] + 12, v[3] + 12, v[4] + 12]
    order = up + up[::-1]
    for i, key in enumerate(order):
        start = T(n) + 0.25 * i
        dur = min(1.5, 4.0 - 0.25 * i)
        if clear([key], start, start + dur):
            piano.note(start, dur, key, vel + (10 if i % 4 == 0 else 0) - (6 if i >= 8 else 0))


def stars(n: int, chord: str, count: int, vel: int):
    """Star bells: chord tones at random eighths, high, never against a sung note."""
    slots = rng.sample(range(8), count)
    for s in sorted(slots):
        at = T(n) + 0.5 * s
        choices = [p for p in chord_pcs(chord) if clear([60 + p], at, at + 1.5)]
        if not choices:
            continue
        p = rng.choice(choices)
        key = midi("D6") + ((p - NOTE["D"]) % 12) - (12 if rng.random() < 0.4 else 0)
        bells.note(at, 1.5, key, vel + rng.randint(-8, 8))


KICK, SNARE, CRASH = 36, 38, 49
GRAN_CASSA = 60  # orchestra.bass_drum maps its hits to key 60


def boom(n: int, beat: float, vel: int, crash: bool = False):
    """The big hit: the kick and the orchestral bass drum together, under a long reverb."""
    t = T(n) + beat
    kit.note(t, 0.5, KICK, vel - 4)
    boomer.note(t, 2.0, GRAN_CASSA, vel)
    if crash:
        kit.note(t, 2.0, CRASH, vel - 16)


def drum_roll(n: int, beats: float, v0: int, v1: int, start: float = 0.0):
    steps = int(beats * 6)
    for i in range(steps):
        boomer.note(T(n) + start + i / 6, 0.2, GRAN_CASSA, int(v0 + (v1 - v0) * i / max(1, steps - 1)))


def cymbal_swell(n: int, beats: float, v0: int, v1: int, start: float = 0.0):
    steps = int(beats * 8)
    for i in range(steps):
        kit.note(T(n) + start + i / 8, 0.15, CRASH, int(v0 + (v1 - v0) * i / max(1, steps - 1)))


# ---- The song --------------------------------------------------------------------------
# The tunes first, so the held accompaniment can step off them.
sing(9, VOYAGE_A, 92)
sing(17, VOYAGE_A[:4] + VOYAGE_B, 96)
for k, notes in enumerate(STARSTUFF_TUNE):
    for at, dur, name in notes:
        start = T(25 + k) + at
        brass.note(start, dur * 0.97, midi(name) - 12, 96)
        lead.note(start, dur * 0.97, midi(name), 84)
        MELODY.append((start, start + dur, midi(name)))
for k, notes in enumerate(DOT_BELLS):
    for at, dur, name in notes:
        bells.note(T(33 + k) + at, dur, midi(name), 80)
        MELODY.append((T(33 + k) + at, T(33 + k) + at + dur, midi(name)))
sing(41, VOYAGE_A, 104, brass_double=1)
sing(49, VOYAGE_A[:4] + VOYAGE_B, 108, brass_double=1)

# first_light: the boom, then brass swells and piano chords over the pedal; stars come out
boom(1, 0.0, 112)
for k, chord in enumerate(PEDAL):
    n = 1 + k
    if k in (0, 2, 4, 5, 6):
        span = 2 if k in (0, 2, 6) else 1
        brass_swell(n, chord, span, 84 + 4 * (k // 2))
        piano_chord(n, chord, 0.0, 4.0 * span - 0.1, 78 + 3 * (k // 2))
    warm_bar(n, chord, 70)
    bass_bar(n, chord, 82, pulse=False, pedal=True)
    if k >= 2:
        strings_bar(n, chord, 60 + 4 * k)
    stars(n, chord, min(1 + k // 2, 3), 60)
    if k >= 6:
        sequencer(n, chord, 52 + 8 * (k - 6), pedal=True)
drum_roll(8, 2.0, 40, 92, start=2.0)
cymbal_swell(8, 2.0, 30, 80, start=2.0)

# voyage: the theme on the lead, twice, over piano pushes
for k, chord in enumerate(VOYAGE_1 + VOYAGE_2):
    n = 9 + k
    sequencer(n, chord, 66 + (6 if k >= 8 else 0))
    piano_push(n, chord, 76 + (6 if k >= 8 else 0))
    warm_bar(n, chord, 64)
    strings_bar(n, chord, 66 + (8 if k >= 8 else 0))
    bass_bar(n, chord, 88, pulse=k >= 8)
    if k % 2 == 0:
        boom(n, 0.0, 96 + (8 if k >= 8 else 0), crash=k in (0, 8))
    if k >= 8:
        kit.note(T(n) + 2.0, 0.5, SNARE, 90)
    if k >= 12:
        brass_swell(n, chord, 1, 78)
    stars(n, chord, 1, 50)
drum_roll(24, 2.0, 44, 100, start=2.0)

# starstuff: the grand rolls under the brass's tune, half-time drums
for k, chord in enumerate(STARSTUFF):
    n = 25 + k
    piano_roll(n, chord, 76)
    piano_chord(n, chord, 0.0, 1.0, 70, top=False)
    strings_bar(n, chord, 70, shift=24)
    warm_bar(n, chord, 60)
    sequencer(n, chord, 60)
    bass_bar(n, chord, 90, pulse=True)
    boom(n, 0.0, 100, crash=k == 0)
    kit.note(T(n) + 2.0, 0.5, SNARE, 98)
    stars(n, chord, 1, 48)

# pale_blue_dot: the pulse stops; bells and soft piano over the flat side, then the roll back
for k, chord in enumerate(DOT):
    n = 33 + k
    piano_chord(n, chord, 0.0, 3.9, 58 + 2 * k, octave_bass=k % 2 == 0, top=False)
    warm_bar(n, chord, 64)
    strings_bar(n, chord, 54 + 2 * k)
    bass_bar(n, chord, 74, pulse=False)
    if k >= 4:
        stars(n, chord, 1, 46)
    if k >= 6:
        sequencer(n, chord, 48 + 10 * (k - 6))
drum_roll(39, 8.0, 30, 104)
cymbal_swell(40, 4.0, 24, 92)

# summit: the voyage theme with everything; the brass doubles the lead an octave down
for k, chord in enumerate(VOYAGE_1 + VOYAGE_2):
    n = 41 + k
    sequencer(n, chord, 72)
    piano_drive(n, chord, 76)
    strings_bar(n, chord, 80)
    warm_bar(n, chord, 62)
    bass_bar(n, chord, 92, pulse=True)
    boom(n, 0.0, 108, crash=k in (0, 8, 12))
    kit.note(T(n) + 2.0, 0.5, SNARE, 104)
    if k in (7, 15):
        drum_roll(n, 2.0, 56, 108, start=2.0)

# afterglow: the pedal chords, thinning, back to the boom
for k, chord in enumerate(AFTERGLOW):
    n = 57 + k
    brass_swell(n, chord, 1, 80 - 6 * k)
    piano_chord(n, chord, 0.0, 3.9, 72 - 4 * k)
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
form_rows = [
    ("first_light", 1, 9, 0.35, 0.3, "the boom; brass swells and piano chords over a D pedal; star bells; the sequencer wakes"),
    ("voyage", 9, 25, 0.65, 0.6, "the voyage theme on the synth lead, twice, over piano pushes; the second turns to Bb and C"),
    ("starstuff", 25, 33, 0.85, 0.8, "the grand rolls, the brass has the starstuff theme, half-time drums"),
    ("pale_blue_dot", 33, 41, 0.3, 0.3, "bells and soft piano over Bbmaj7 C Dsus2, slower; a drum roll back"),
    ("summit", 41, 57, 1.0, 1.0, "the voyage theme with everything: lead and brass in octaves, driving piano"),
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
  Carl Stargan's song: a cosmic synth-and-piano theme in D major at 72 BPM.
  It opens on a bass-drum boom under analog brass and grand-piano chords over
  a D pedal (D, G/D, Bb/D, C/D) while star bells come out one by one. A
  sequencer wakes and the synth lead sings the voyage theme, long notes with a
  delayed vibrato, over piano chords pushed on the "and" of 2; the second time
  it turns to Bb and C and lands high. The grand rolls under the brass's
  starstuff theme; the pale blue dot is bells and soft piano over Bbmaj7 C
  Dsus2, slower; the summit is the voyage theme with lead and brass in
  octaves over driving piano chords. The whole song loops. Generated by
  dev/compose_billions_and_billions.py: edit that, not this file.
notes:
  - 'Form: first_light 1-8, voyage 9-24, starstuff 25-32, pale_blue_dot 33-40, summit 41-56, afterglow 57-60, ring 61-63 (the silent loop tail); the afterglow ends on C/D and hands to the boom on D at bar 1.'
  - 'Tempo: 72, easing to 60 across bar 32 for the dot, back to 72 across bars 37-40.'
  - 'Layered for a room: bed (warm pad, string pad, bass), motion (sequencer, piano), tune (lead, bells), power (brass), drums (kit, bass drum).'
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
  - {{name: brass, group: brass, program: synth_brass_2, volume: 104, pan: 64, expression: 108, {surge(BRASS_PATCH)}}}
  - {{name: strings, group: pad, program: string_ensemble_2, volume: 100, pan: 64, expression: 104, {surge(STRINGS_PATCH)}}}
  - {{name: warm, group: pad, program: pad_warm, volume: 96, pan: 64, expression: 100, {surge(WARM_PATCH)}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 108, pan: 64, expression: 112, {sfz("freepats.salamander_grand")}}}
  - {{name: seq, group: seq, program: lead_saw, volume: 96, pan: 64, expression: 100, {surge(SEQ_PATCH)}}}
  - {{name: bells, group: bells, program: tubular_bells, volume: 100, pan: 64, expression: 104, {surge(BELLS_PATCH)}}}
  - {{name: bass, group: bass, program: synth_bass_1, volume: 110, pan: 64, expression: 112, {surge(BASS_PATCH)}}}
  - {{name: boomer, group: boom, volume: 110, pan: 64, expression: 112, is_drum: true, {sfz("orchestra.bass_drum")}}}
  - {{name: kit, group: drums, volume: 120, pan: 64, expression: 118, is_drum: true, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("brass_part", "brass", brass)}
{part("strings_part", "strings", strings)}
{part("warm_part", "warm", warm)}
{part("piano_part", "piano", piano)}
{part("seq_part", "seq", seq)}
{part("bells_part", "bells", bells)}
{part("bass_part", "bass", bass)}
{part("boomer_part", "boomer", boomer)}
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
            - {{effect: delay, delay_ms: {ECHO}, feedback: 0.12, mix: 0.1}}
        - {{processor: reverb, wet: 0.32, decay_seconds: 3.8, damping_hz: 5000}}
        - {{processor: gain, gain_db: 1.0}}
    brass:
      chain:
        - {{processor: highpass, cutoff_hz: 110}}
        - {{processor: lowpass, cutoff_hz: 8500}}
        - {{processor: reverb, wet: 0.3, decay_seconds: 4.0, damping_hz: 4500}}
        - {{processor: gain, gain_db: -6.0}}
        - {{processor: balance, position: -0.1}}
    pad:
      chain:
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: lowpass, cutoff_hz: 6000}}
        - {{processor: reverb, wet: 0.3, decay_seconds: 4.0, damping_hz: 4000}}
        - {{processor: gain, gain_db: -16.0}}
    piano:
      chain:
        - {{processor: highpass, cutoff_hz: 50}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 12.0, release_ms: 110.0, makeup_db: 1.0}}
        - {{processor: reverb, wet: 0.28, decay_seconds: 3.5, damping_hz: 5500}}
        - {{processor: gain, gain_db: 2.0}}
        - {{processor: balance, position: 0.1}}
    seq:
      chain:
        - {{processor: highpass, cutoff_hz: 100}}
        - {{processor: lowpass, cutoff_hz: 3200}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: {ECHO}, feedback: 0.15, mix: 0.18}}
        - {{processor: reverb, wet: 0.22, decay_seconds: 3.0}}
        - {{processor: gain, gain_db: -14.0}}
    bells:
      chain:
        - {{processor: highpass, cutoff_hz: 300}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: {ECHO * 2}, feedback: 0.15, mix: 0.18}}
        - {{processor: reverb, wet: 0.36, decay_seconds: 4.5, damping_hz: 6000}}
        - {{processor: gain, gain_db: -10.0}}
        - {{processor: balance, position: 0.2}}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 28}}
        - {{processor: lowpass, cutoff_hz: 1800}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 2.6, attack_ms: 20.0, release_ms: 120.0, makeup_db: 2.0}}
        - {{processor: gain, gain_db: -10.0}}
    boom:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - {{processor: lowpass, cutoff_hz: 4000}}
        - {{processor: reverb, wet: 0.32, decay_seconds: 3.5}}
        - {{processor: gain, gain_db: -2.0}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 32}}
        - {{processor: lowpass, cutoff_hz: 11000}}
        - {{processor: compressor, threshold_db: -18.0, ratio: 3.0, attack_ms: 10.0, release_ms: 80.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.34, decay_seconds: 3.0, damping_hz: 4500}}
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
      - {{processor: limiter, target_peak_db: -1.5, drive: 1.2, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [pad, bass]
    motion: [seq, piano]
    tune: [lead, bells]
    power: [brass]
    drums: [drums, boom]
  sections:
    - {{id: song, form: [first_light, voyage, starstuff, pale_blue_dot, summit, afterglow], loop: true, tail: ring}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars")
