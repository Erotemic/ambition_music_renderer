"""Prints Itself: the song that Quine, the house band of QED-TV, plays.
Writes its MusicIR v3 score:

    python3 dev/compose_prints_itself.py scores/active/prints_itself.music.yaml

Jon, 2026-12-23, on the first version: "I DO NOT WANT growly bass used in new
songs ... I want to rework prints itself to sound more like a qween song. I
think the sax doesn't fit here. We want it also to feel good for a guitar hero
song. Channel Brian May."

A quine prints its own source. The source is two bars (original):

    G4 . . B4 C5 D5 . . | E5 . B4 C5 D5 . . .

The riff plays it, the chorus sings it, the men and the women of the opera
divide it, and the heavy riff is the source with a bug (E minor, a flat
fifth). In the second half of the solo the guitar plays a line into two
echoes, one bar and two bars late. Each new bar starts on the next note of
the chord, so the line and its two copies make three-part chords.

The means are those of 1970s British arena rock: a piano under stacked
voices, a melodic bass, an open hi-hat with the snare, a guitar with a boosted
middle in three parts, chords borrowed from the minor key, and a break for
voices. No melody, riff or words come from another song.

Form, 4/4 at 128 BPM, G major:
  intro     1-8    the source on one guitar, then on three.
  verse     9-24   the lead guitar has the tune; the voices answer it.
  pre      25-32   the bass climbs by half steps; guitar arpeggios.
  chorus   33-48   the voices sing the source; the guitars answer.
  solo     49-56   the tune solo, with harmony at the ends of phrases.
  echo     57-64   the line that prints itself.
  opera    65-72   voices and piano; the last chord builds one voice at a time.
  heavy    73-80   the source with a bug.
  reprise  81-96   the chorus with all the guitars.
  tag      97-100  E flat, F, G, D7, and back to bar 1.
  curtain 101-106  the ending. The rhythm game plays it; the stage loops 1-100.

Layers, one for each player: vocals (Freddy: the voices and the piano),
guitar (Brian), bass (John), drums (Roger).
"""

from __future__ import annotations

import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 128
OUT = Path(sys.argv[1])
rng = random.Random(20261223)
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
#: Jon hears a high lead guitar as piercing.
GUITAR_TOP = 81


def midi(name) -> int:
    if isinstance(name, int):
        return name
    shift = {"#": 1, "b": -1}.get(name[1:-1], 0)
    return 12 * (int(name[-1]) + 1) + NOTE[name[0]] + shift


def frac(beats) -> str:
    value = F(round(F(beats) * 960), 3840)
    return f"{value.numerator}/{value.denominator}"


def bar(n: int) -> float:
    return (n - 1) * 4.0


class Clip:
    def __init__(self, jitter_ms: float = 0.0, vel_jitter: int = 0):
        self.events, self.bends = [], []
        self.jitter, self.vel_jitter = jitter_ms / 1000 * BPM / 60, vel_jitter

    def note(self, at, dur, pitches, vel):
        if self.jitter and at > 0:
            at += rng.uniform(-self.jitter, self.jitter)
        vel = max(1, min(127, int(vel + rng.randint(-self.vel_jitter, self.vel_jitter))))
        for pitch in [pitches] if isinstance(pitches, (int, str)) else pitches:
            self.events.append((at, dur, midi(pitch), vel))

    def yaml(self) -> str:
        pad = " " * 12
        lines = [f"{pad}- [{frac(a)}, {frac(d)}, {p}, {v}]" for a, d, p, v in sorted(self.events)]
        if self.bends:
            lines.append(" " * 12 + "automation:")
            for i, points in enumerate(self.bends):
                row = ", ".join(f"[{frac(a)}, {round(c * 8192 / 1200)}]" for a, c in points)
                lines.append(f"{pad}  - {{id: bend_{i}, pitch_bend: 0, interpolation: smooth, resolution: 1/128, points: [{row}]}}")
        return "\n".join(lines)


rhythm_l, rhythm_r = Clip(4, 4), Clip(4, 4)
lead, twin, third = Clip(0, 3), Clip(0, 3), Clip(0, 3)
bass, piano = Clip(3, 4), Clip(4, 5)
men, women = Clip(6, 3), Clip(6, 3)
kit, hats = Clip(2, 4), Clip(2, 5)

# ---- Harmony --------------------------------------------------------------------------
#: name: pitch classes from the root up, then the bass note.
CHORDS = {
    "G": ("G B D", "G"), "G/B": ("G B D", "B"), "G/D": ("G B D", "D"), "G7/D": ("G B D F", "D"),
    "B7": ("B D# F# A", "B"), "B7/F#": ("B D# F# A", "F#"), "B7/D#": ("B D# F# A", "D#"),
    "Em": ("E G B", "E"), "Em/D": ("E G B", "D"), "E7": ("E G# B D", "E"),
    "C": ("C E G", "C"), "Cm": ("C Eb G", "C"), "Cm6": ("C Eb G A", "C"), "C#dim": ("C# E G Bb", "C#"),
    "Am": ("A C E", "A"), "A7": ("A C# E G", "A"), "A7/C#": ("A C# E G", "C#"),
    "Am7b5": ("A C Eb G", "A"), "D": ("D F# A", "D"), "D7": ("D F# A C", "D"), "D7sus": ("D G A C", "D"),
    "F": ("F A C", "F"), "Eb": ("Eb G Bb", "Eb"), "Bb/D": ("Bb D F", "D"),
}


def pc(name: str) -> int:
    return midi(name + "4") % 12


def tones(chord: str) -> list[int]:
    return [pc(n) for n in CHORDS[chord][0].split()]


def below(pitch: int, chord: str, gap: int = 3) -> int:
    """The next chord tone at least `gap` semitones under a note."""
    p = pitch - gap
    while p % 12 not in tones(chord):
        p -= 1
    return p


def low(chord: str, floor: int) -> int:
    p = floor
    while p % 12 != pc(CHORDS[chord][1]):
        p += 1
    return p


#: Each bar's chords: [(beat, chord), ...].
song: dict[int, list] = {}


def chords(first: int, text: str):
    for k, cell in enumerate(text.split("|")):
        names = cell.split()
        song[first + k] = [(i * 4 / len(names), name) for i, name in enumerate(names)]


def at(n: int, beat: float) -> str:
    return [name for start, name in song[n] if start <= beat + 1e-6][-1]


def spans(n: int):
    starts = song[n] + [(4.0, "")]
    return [(b, starts[i + 1][0] - b, name) for i, (b, name) in enumerate(song[n])]


VERSE = "G | B7/F# | Em | G7/D | C | Cm6 | "
CHORUS = "G | C D | Em B7/D# | Em/D A7/C# | C G/B | Am D7 | "
chords(1, "G | C G | G | F C D D | G | C G | G | F C D D")
chords(9, VERSE + "G/D | D7 | " + VERSE + "A7 | D7")
chords(25, "C | C#dim | G/D | E7 | Am | F | D7sus | D7")
for first in (33, 81):
    chords(first, CHORUS + "Eb F | G | " + CHORUS + "C Cm | G")
chords(49, "C | Cm | G/B | E7 | Am | F | G/D | D7")
chords(57, "G | G | G | G | G | Em | C | D7")
chords(65, "G | C D | Em | Am Em | Eb Bb/D Cm G/B | Am7b5 D7 G B7/F# | B7 | B7")
chords(73, "Em | Em | Em | Em | Am | Am | C D | D7")
chords(97, "Eb | F | G/D | D7")
chords(101, "G | C D | C Cm | G/D D7 | G | G")

# ---- Guitars ------------------------------------------------------------------------------


def sing(clip: Clip, start: float, dur: float, pitch: int, vel: int, scoop: bool = False):
    """One lead note: a bend up to the pitch, and a slow vibrato on a held note."""
    pitch = min(pitch, GUITAR_TOP) if pitch <= GUITAR_TOP else pitch - 12
    clip.note(start, dur * 0.97, pitch, vel)
    if dur < 0.95 and not scoop:
        return
    points = [(start, -200.0), (start + 0.28, 0.0)] if scoop else [(start, 0.0)]
    t, sign, depth = start + max(0.35, dur * 0.3), 1, 9.0
    end = start + dur * 0.97
    if dur >= 0.95:
        if t > points[-1][0]:
            points.append((t, 0.0))
        while t + 0.2 < end - 0.06:  # 0.19 beat for a half cycle: 5.6 Hz
            t += 0.19
            points.append((t, sign * depth))
            sign, depth = -sign, min(24.0, depth + 4)
    points.append((end - 0.01, 0.0))
    clip.bends.append(points)


def tune(n: int, notes, vel: int = 104, parts: int = 1, clips=None):
    """Bar `n` of a guitar tune: (beat, beats, note[, "bend"]), in 1 to 3 parts."""
    for beat, dur, name, *how in notes:
        pitch = midi(name)
        accent = 6 if beat == 0 else 0
        for i, clip in enumerate((clips or (lead, twin, third))[:parts]):
            if i:
                pitch = below(pitch, at(n, beat))
            sing(clip, bar(n) + beat, dur, pitch, vel + accent - 5 * i, bool(how))


def trip(beat: float, names: str):
    return [(beat + i / 3, 1 / 3, name) for i, name in enumerate(names.split())]


def eighths(names: str, step: float = 0.5, start: float = 0.0):
    return [(start + i * step, step, name) for i, name in enumerate(names.split())]


def power(chord: str) -> list[int]:
    root = low(chord, 40)
    # An inverted chord keeps its own root for the fifth: the bass has the other note.
    if "/" in chord:
        root = 40 + (pc(CHORDS[chord][0].split()[0]) - 4) % 12
    if chord in ("C#dim", "Am7b5"):
        return [root, root + 6, root + 12]
    return [root, root + 7, root + 12]


def strum(start, dur, pitches, vel, sides="lr"):
    for side, clip in (("l", rhythm_l), ("r", rhythm_r)):
        if side in sides:
            clip.note(start, dur, pitches, vel)


SOURCE = [[(0, 1.5, "G4"), (1.5, 0.5, "B4"), (2, 0.5, "C5"), (2.5, 1.5, "D5")],
          [(0, 1, "E5"), (1, 0.5, "B4"), (1.5, 0.5, "C5"), (2, 2, "D5")]]
TURN = [(0, 1, "F5"), (1, 1, "E5"), (2, 0.5, "D5"), (2.5, 0.5, "C5"), (3, 0.5, "B4"), (3.5, 0.5, "A4")]


def riff_bar(n: int, k: int):
    """The source on the right guitar in fourths; the left holds the chord."""
    if k % 4 == 3:
        for beat, dur, name in spans(n)[:3]:
            strum(bar(n) + beat, 0.9 if beat < 2 else 1.8, power(name), 106)
        return
    for beat, dur, name in SOURCE[k % 2]:
        top = midi(name) - 12
        rhythm_r.note(bar(n) + beat, dur * 0.93, [top - 5, top], 106)
    for beat, dur in ((0, 1.4), (2.5, 1.4)) if k % 2 == 0 else ((0, 0.9), (2, 1.9)):
        rhythm_l.note(bar(n) + beat, dur, power(at(n, beat)), 102)


def drive(n: int, vel: int = 100, sides="lr"):
    """Eighths on the chord: open where it changes and on the push, else muted."""
    for beat, dur, name in spans(n):
        for i in range(int(dur * 2)):
            open_hit = i == 0 or (dur == 4 and i in (3, 6))
            strum(bar(n) + beat + 0.5 * i, 0.47 if open_hit else 0.26,
                  power(name) if open_hit else power(name)[:2], vel if open_hit else vel - 24, sides)


# ---- Voices and piano ---------------------------------------------------------------------


def voices(start: float, dur: float, top: int, chord: str, vel: int = 112):
    """A stack: the tune and a part under it for the women, its octave and two
    chord tones for the men (sampled up to F#4)."""
    if top >= 67:
        women.note(start, dur, top, vel)
        under = below(top, chord)
        if under >= 67:
            women.note(start, dur, under, vel - 6)
    p = top - 12 if top - 12 <= 66 else below(67, chord, 1)
    if top < 67:
        p = top
    stack = [p]
    while len(stack) < 3 and below(stack[-1], chord) >= 47:
        stack.append(below(stack[-1], chord))
    men.note(start, dur, stack, vel - 3)


def choir(n: int, notes, vel: int = 112, gate: float = 0.95):
    for beat, dur, name in notes:
        voices(bar(n) + beat, dur * gate, midi(name), at(n, beat), vel)


def triad(chord: str, centre: int = 67) -> list[int]:
    """The chord's tones in close position near the middle of the piano."""
    out = []
    for tone in tones(chord):
        p = centre - 6
        while p % 12 != tone:
            p += 1
        out.append(p)
    return sorted(out)


def keys(n: int, style: str, vel: int = 88):
    for beat, dur, name in spans(n):
        left, hand, t = low(name, 36), triad(name), bar(n) + beat
        if style == "pump":
            for i in range(int(dur)):
                piano.note(t + i, 0.8, [left, left + 12] if i % 2 == 0 else [left + 12], vel - 4)
            for i in range(int(dur * 2)):
                piano.note(t + 0.5 * i, 0.42, hand, vel if i % 2 == 0 else vel - 16)
        elif style == "ring":
            piano.note(t, dur * 0.97, [left, left + 12], vel)
            piano.note(t, dur * 0.97, hand, vel)
        elif style == "roll":
            piano.note(t, dur * 0.95, [left, left + 12], vel)
            broken = [*hand[:3], hand[0] + 12]
            for i in range(int(dur * 2)):
                piano.note(t + 0.5 * i, 0.55, broken[(0, 1, 2, 3, 2, 1, 2, 3)[i % 8]], vel - (0 if i % 4 == 0 else 10))
        elif style == "hits":
            for i in range(int(dur)):
                piano.note(t + i, 0.4, [left, left + 12, *hand], vel)


# ---- Bass and drums -------------------------------------------------------------------------


def next_bass(n: int) -> int:
    follow = song.get(n + 1) or song[1]
    return low(follow[0][1], 28)


def walk(n: int, style: str = "melodic", vel: int = 100):
    for index, (beat, dur, name) in enumerate(spans(n)):
        root, t = low(name, 28), bar(n) + beat
        up = [root + k for k in range(1, 13) if (root + k) % 12 in tones(name)]
        fifth = min(up, key=lambda p: abs(p - root - 7))
        later = spans(n)[index + 1][2] if index + 1 < len(song[n]) else None
        goal = low(later, 28) if later else next_bass(n)
        step = goal + (1 if goal < root else -1)
        if style == "drive" or dur < 2:
            for i in range(int(dur * 2)):
                last = i == dur * 2 - 1 and dur >= 2
                bass.note(t + 0.5 * i, 0.46, step if last else (root + 12 if i == 5 else root), vel - (0 if i % 2 == 0 else 8))
        elif style == "ring":
            bass.note(t, dur * 0.96, root, vel)
        elif dur == 4:
            for b, d, p in ((0, 1.4, root), (1.5, 0.45, fifth), (2, 0.9, up[-1]), (3, 0.45, fifth), (3.5, 0.45, step)):
                bass.note(t + b, d, p, vel if b in (0, 2) else vel - 8)
        else:
            for b, d, p in ((0, 0.95, root), (1, 0.45, fifth), (1.5, 0.45, step)):
                bass.note(t + b, d, p, vel if b == 0 else vel - 8)


KICK, SNARE, HAT, OPEN, CRASH, RIDE, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 51, 41, 45, 48


def beat_bar(n: int, style: str = "rock", crash: bool = False):
    t = bar(n)
    kicks = {"light": (0, 2, 2.5), "rock": (0, 1.5, 2, 2.5), "big": (0, 0.5, 1.5, 2, 2.5), "heavy": (0, 0.75, 1.5, 2.5),
             "half": (0, 2.5), "pulse": (0, 1, 2, 3)}[style]
    for b in kicks:
        kit.note(t + b, 0.1, KICK, 110 if b in (0, 2) else 98)
    for b in {"half": (2,), "pulse": ()}.get(style, (1, 3)):
        kit.note(t + b, 0.12, SNARE, 112 if style == "light" else 119)
    if style == "big":
        for i in range(8):
            hats.note(t + 0.5 * i, 0.2, RIDE, 84 if i % 2 == 0 else 62)
    else:
        for i in range(8):  # the open hat sounds with the snare, and the next eighth shuts it
            opened = style in ("light", "rock", "heavy") and i in (2, 6)
            hats.note(t + 0.5 * i, 0.4 if opened else 0.08, OPEN if opened else HAT, 88 if i % 2 == 0 else 64)
    if crash:
        kit.note(t, 1.5, CRASH, 112)


def fill(n: int, start: float = 2.0):
    t, count = bar(n), int((4 - start) * 4)
    kit.events = [e for e in kit.events if not t + start - 0.05 <= e[0] < t + 3.98 or e[2] == KICK]
    hats.events = [e for e in hats.events if not t + start - 0.05 <= e[0] < t + 3.98]
    toms = (SNARE, SNARE, HIGH, HIGH, MID, MID, FLOOR, FLOOR)
    for i in range(count):
        kit.note(t + start + 0.25 * i, 0.1, toms[i * 8 // count], 98 + 2 * i * 8 // count)


# ---- Intro, 1-8 ------------------------------------------------------------------------------
for k in range(8):
    n = 1 + k
    riff_bar(n, k)
    if k < 2:  # one guitar and the hi-hat; the band hits with the first note
        hats.events += [(bar(n) + i, 0.08, HAT, 74) for i in range(4)]
        if k == 0:
            kit.note(bar(n), 1.5, [KICK, CRASH], 112)
            piano.note(bar(n), 1.4, ["G1", "G2", "D3", "G3"], 96)
            bass.note(bar(n), 1.4, "G1", 104)
        else:
            fill(n, 3.0)
    else:
        beat_bar(n, "rock", crash=k in (2, 4))
        walk(n, "drive")
        keys(n, "pump", 86)
    if k >= 4:
        tune(n, TURN if k == 7 else SOURCE[k % 2], 106, parts=3)
fill(8, 3.0)

# ---- Verse, 9-24 --------------------------------------------------------------------------------
VERSE_TUNE = [
    [(0.5, 0.5, "D4"), (1, 0.5, "G4"), (1.5, 1, "A4"), (2.5, 1.5, "B4")],
    [(0, 0.5, "A4"), (0.5, 0.5, "G4"), (1, 1, "F#4"), (2, 0.5, "D#4"), (2.5, 1.5, "F#4")],
    [(0.5, 0.5, "E4"), (1, 0.5, "F#4"), (1.5, 1, "G4"), (2.5, 1.5, "B4", "bend")],
    [(0, 1.5, "A4"), (1.5, 0.5, "G4"), (2, 1.5, "F4")],
    [(0, 0.5, "E4"), (0.5, 0.5, "G4"), (1, 1, "C5"), (2, 0.5, "B4"), (2.5, 0.5, "A4"), (3, 1, "G4")],
    [(0, 1, "A4"), (1, 0.5, "G4"), (1.5, 0.5, "Eb4"), (2, 2, "G4", "bend")],
    [(0, 1.5, "B4"), (1.5, 0.5, "A4"), (2, 1, "G4"), (3, 1, "D4")],
    [(0, 1, "F#4"), (1, 1.5, "A4"), (2.5, 0.5, "C5"), (3, 0.5, "B4"), (3.5, 0.5, "A4")],
    [(0.5, 0.5, "D4"), (1, 0.5, "G4"), (1.5, 0.5, "A4"), (2, 0.5, "B4"), (2.5, 1.5, "D5", "bend")],
    [(0, 1, "D#5"), (1, 0.5, "B4"), (1.5, 0.5, "A4"), (2, 2, "F#4")],
    [(0.5, 0.5, "G4"), (1, 0.5, "A4"), (1.5, 1, "B4"), (2.5, 1.5, "E5", "bend")],
    [(0, 1.5, "D5"), (1.5, 0.5, "B4"), (2, 1, "F5"), (3, 1, "D5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "D5"), (2, 1, "C5"), (3, 1, "G4")],
    [(0, 1.5, "Eb5"), (1.5, 0.5, "D5"), (2, 1, "C5"), (3, 1, "A4")],
    [(0, 1, "C#5"), (1, 0.5, "B4"), (1.5, 0.5, "A4"), (2, 1, "G4"), (3, 1, "E4")],
    [(0, 1, "F#4"), (1, 1, "A4"), (2, 1, "C5"), (3, 1, "D5")],
]
ANSWERS = {12: [(2, 1, "B4"), (3, 1, "B4")], 16: [(1, 1, "A4"), (2, 2, "C5")], 20: [(2, 1, "B4"), (3, 1, "D5")]}
for k, notes in enumerate(VERSE_TUNE):
    n = 9 + k
    tune(n, notes, 102, parts=3 if k >= 12 else 1)
    beat_bar(n, "light" if k < 8 else "rock", crash=k in (0, 8))
    walk(n)
    keys(n, "pump", 84)
    if k < 8:
        strum(bar(n), 0.9, power(at(n, 0)), 88)
        strum(bar(n) + 2.5, 0.4, power(at(n, 0)), 78, "l")
    else:
        drive(n, 90)
    if k >= 12:
        choir(n, [(0, 4, ("G4", "G4", "A4", "A4")[k - 12])], 104)
    elif n in ANSWERS:
        choir(n, ANSWERS[n], 110)
fill(16, 3.0)
fill(24, 2.0)

# ---- Pre-chorus, 25-32 -----------------------------------------------------------------------------
PRE = [[(0, 2, "G4"), (2, 2, "C5")], [(0, 2, "Bb4"), (2, 2, "C#5")], [(0, 3, "D5"), (3, 1, "B4")],
       [(0, 3, "E5"), (3, 1, "D5")], [(0, 2, "C5"), (2, 2, "E5")], [(0, 3, "F5"), (3, 1, "E5")], [(0, 4, "G5")]]
for k in range(8):
    n, name = 25 + k, song[25 + k][0][1]
    if k < 7:
        choir(n, PRE[k], 108)
        keys(n, "roll", 90)
        walk(n, "melodic" if k < 4 else "drive")
        beat_bar(n, "half" if k < 4 else "rock", crash=k in (0, 4))
        strum(bar(n), 3.8, power(name), 96)
        up = [below(76, name, 0)]
        while len(up) < 4:
            up.append(below(up[-1], name))
        d, c, b, a = up
        for i, p in enumerate((a, b, c, d, c, b, c, d)):  # an arpeggio in eighths, 3 + 3 + 2
            sing(lead, bar(n) + 0.5 * i, 0.5, p, 102 if i in (0, 3, 6) else 90)
    else:  # stop time: four hits of the band, then the guitar alone
        for b in (0, 0.75, 1.5):
            strum(bar(n) + b, 0.4, power("D7"), 116)
            voices(bar(n) + b, 0.4, midi("F#5"), "D7", 120)
            piano.note(bar(n) + b, 0.35, ["D2", "D3", *triad("D7")], 104)
            bass.note(bar(n) + b, 0.4, "D2", 108)
            kit.note(bar(n) + b, 0.2, [KICK, SNARE], 116)
        kit.note(bar(n) + 1.5, 1.2, CRASH, 104)
        tune(n, eighths("D4 E4 F#4 A4 C5 D5 E5 F#5", 0.25, 2.0), 106, parts=2)

# ---- Chorus, 33-48 and 81-96 -------------------------------------------------------------------------
HOOK = [
    SOURCE[0], SOURCE[1],
    [(0, 1.5, "G5"), (1.5, 0.5, "E5"), (2, 1.5, "F#5"), (3.5, 0.5, "D#5")],
    [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "E5"), (3, 1, "C#5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "G5"), (2, 2, "D5")],
    [(0, 1, "C5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 1, "C5"), (3, 1, "A4")],
    [(0, 1.5, "G5"), (1.5, 0.5, "Bb5"), (2, 2, "A5")],
    [(0, 3.5, "B5")],
    None, None, None, None, None,
    [(0, 1, "C5"), (1, 0.5, "E5"), (1.5, 0.5, "G5"), (2, 2, "F#5")],
    [(0, 2, "E5"), (2, 2, "Eb5")],
    [(0, 3, "D5")],
]
HOOK[8:13] = HOOK[0:5]
#: What the guitar says while the voices hold a note.
REPLY = {
    0: [(3, 0.5, "G5"), (3.5, 0.5, "F#5")],
    1: [(2.5, 0.5, "D5"), (3, 0.5, "G5"), (3.5, 0.5, "A5")],
    3: eighths("C#5 E5 G5 A5 G5 E5 C#5 A4", 0.25, 2.0),
    4: [(2.5, 0.5, "B4"), (3, 0.5, "D5"), (3.5, 0.5, "G5")],
    5: [(2, 0.5, "F#5"), (2.5, 0.5, "E5"), (3, 1, "D5")],
    7: [(0.5, 0.5, "D5"), (1, 0.5, "E5"), (1.5, 0.5, "G5"), (2, 1, "A5", "bend"), (3, 0.5, "G5"), (3.5, 0.5, "E5")],
    15: [(0, 1.5, "G5", "bend"), (1.5, 0.5, "D5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "B4")],
}


def chorus(first: int, full: bool):
    for k in range(16):
        n = first + k
        choir(n, HOOK[k], 116)
        beat_bar(n, "big", crash=k % 4 == 0)
        walk(n, "drive", 104)
        keys(n, "pump", 94)
        drive(n, 104)
        if k in REPLY and not (full and k >= 8 and k != 15):
            tune(n, REPLY[k], 106, parts=3 if k in (5, 7, 15) else 1)
        elif full or k >= 8:  # the guitars play the hook with the voices
            tune(n, HOOK[k], 104, parts=3)
    fill(first + 7, 3.0)
    fill(first + 15, 2.0)


chorus(33, full=False)

# ---- Solo, 49-56 ------------------------------------------------------------------------------------------
SOLO = [
    [(0, 1.5, "G4", "bend"), (1.5, 0.5, "E4"), (2, 0.5, "G4"), (2.5, 0.5, "A4"), (3, 1, "C5")],
    [(0, 1.5, "Eb5", "bend"), (1.5, 0.5, "C5"), (2, 1, "G4"), (3, 0.5, "C5"), (3.5, 0.5, "Eb5")],
    [(0, 2, "D5", "bend"), *trip(2, "D5 C5 B4"), (3, 1, "G4")],
    [(0, 0.5, "E4"), (0.5, 0.5, "G#4"), (1, 0.5, "B4"), (1.5, 0.5, "D5"), (2, 2, "G#5", "bend")],
    [(0, 0.5, "A5"), (0.5, 0.5, "E5"), (1, 0.5, "C5"), (1.5, 0.5, "E5"), *trip(2, "C5 B4 A4"), *trip(3, "E4 A4 C5")],
    [(0, 1, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "F5"), (2, 1.5, "A5", "bend"), (3.5, 0.5, "G5")],
    [*trip(0, "G5 D5 B4"), *trip(1, "D5 B4 G4"), *trip(2, "B4 G4 D4"), *trip(3, "G4 B4 D5")],
    [(0, 1, "F#5"), (1, 1, "G5"), (2, 2, "A5", "bend")],
]
for k, notes in enumerate(SOLO):
    n = 49 + k
    tune(n, notes, 112, parts=3 if k in (2, 5, 7) else 1)
    beat_bar(n, "rock", crash=k in (0, 4))
    walk(n)
    keys(n, "pump", 82)
    drive(n, 92)
    if k >= 4:
        choir(n, [(0, 4, ("A4", "A4", "B4", "C5")[k - 4])], 102)
fill(56, 2.0)

# ---- Echo, 57-64: a line that prints itself --------------------------------------------------------------------
SCALE = [p for p in range(40, 100) if p % 12 in (7, 9, 11, 0, 2, 4, 6)]
LINE = ((0, 0.5, 0), (0.5, 0.25, -1), (0.75, 0.25, -2), (1, 0.5, -1), (1.5, 0.5, 0), (2, 0.5, 1), (2.5, 1.5, 0))
STARTS = ["D4", "G4", "B4", "D5", "G5", "D5", "B4"]
for k, start in enumerate(STARTS):
    for late, (clip, vel) in enumerate(((lead, 110), (twin, 100), (third, 96))):
        if k + late < 7:
            for beat, dur, degree in LINE:
                pitch = SCALE[SCALE.index(midi(start)) + degree]
                sing(clip, bar(57 + k + late) + beat, dur, pitch, vel)
tune(64, [(0, 1, "F#5"), (1, 1, "E5"), (2, 2, "D5")], 112, parts=3)
for k in range(8):
    n = 57 + k
    beat_bar(n, "pulse" if k < 3 else "rock", crash=k in (0, 4))
    walk(n, "drive" if k < 4 else "melodic", 96)
    if k >= 3:
        keys(n, "pump", 82)
    if k >= 4:
        strum(bar(n), 3.7, power(song[n][0][1]), 94)
fill(60, 3.0)

# ---- Opera, 65-72 --------------------------------------------------------------------------------------------------


def unison(n: int, names: str):
    for (beat, dur, _), name in zip(SOURCE[0], names.split()):
        men.note(bar(n) + beat, dur * 0.85, [midi(name), max(43, midi(name) - 12)], 118)


kit.note(bar(65), 1.5, [KICK, CRASH], 110)
unison(65, "G3 B3 C4 D4")
choir(66, SOURCE[1], 116, gate=0.8)
unison(67, "E3 G3 A3 B3")
choir(68, [(0, 1, "C5"), (1, 0.5, "G4"), (1.5, 0.5, "A4"), (2, 2, "B4")], 116, gate=0.8)
for n in (65, 67):
    keys(n, "hits", 78)
for n in (66, 68):
    keys(n, "ring", 90)
    kit.note(bar(n) + 3, 0.2, FLOOR, 100)
    kit.note(bar(n) + 3.5, 0.2, FLOOR, 108)
    bass.note(bar(n), 1.9, low(at(n, 0), 28), 98)
    bass.note(bar(n) + 2, 1.9, low(at(n, 2), 28), 98)
tune(66, [(2.5, 0.5, "B4"), (3, 0.5, "C5"), (3.5, 0.5, "D5")], 98, parts=3)
tune(68, [(2.5, 0.5, "G4"), (3, 0.5, "A4"), (3.5, 0.5, "B4")], 98, parts=3)
for n, tops in ((69, "G5 F5 Eb5 D5"), (70, "Eb5 F#5 G5 A5")):
    choir(n, [(i, 1, name) for i, name in enumerate(tops.split())], 118, gate=0.6)
    tune(n, [(i, 0.6, name) for i, name in enumerate(tops.split())], 104, parts=3)
    keys(n, "hits", 98)
    for beat, dur, name in spans(n):
        bass.note(bar(n) + beat, 0.7, low(name, 28), 104)
        kit.note(bar(n) + beat, 0.2, [KICK, FLOOR], 104)
for i, (clip, name) in enumerate(((men, "B2"), (men, "F#3"), (men, "D#4"), (women, "A4"), (women, "B4"), (women, "F#5"))):
    clip.note(bar(71) + i, 7.4 - i, name, 104 + 3 * i)
keys(71, "ring", 92)
bass.note(bar(71), 7.4, "B1", 100)
kit.note(bar(71), 0.2, FLOOR, 104)
for i in range(14):  # the snare builds to a stop
    kit.note(bar(72) + 0.25 * i, 0.08, SNARE, 62 + 4 * i)
for clip, name in ((lead, "B4"), (twin, "F#4"), (third, "D#4")):  # the guitars swell in under the voices
    sing(clip, bar(72), 3.4, midi(name), 96, True)

# ---- Heavy, 73-80: the source with a bug ----------------------------------------------------------------------------------
BUG = [
    [(0, 0.75, "E2"), (0.75, 0.25, "E2"), (1, 0.5, "G2"), (1.5, 1, "A2"), (2.5, 0.5, "B2"), (3, 0.5, "D3"), (3.5, 0.5, "B2")],
    [(0, 0.5, "E2"), (0.5, 0.5, "E2"), (1, 0.5, "G2"), (1.5, 0.5, "A2"), (2, 0.5, "Bb2"), (2.5, 0.5, "A2"), (3, 0.5, "G2"), (3.5, 0.5, "D3")],
]
for k in range(6):
    n, shift = 73 + k, 5 if k >= 4 else 0
    for beat, dur, name in BUG[k % 2]:
        root = midi(name) + shift
        strum(bar(n) + beat, dur * 0.9, [root, root + 7], 112)
        lead.note(bar(n) + beat, dur * 0.9, root + 12, 100)
        bass.note(bar(n) + beat, dur * 0.92, root - 12 if root - 12 >= 28 else root, 106)
    beat_bar(n, "heavy", crash=k % 2 == 0)
    if k % 2:
        for b in (2, 3):
            voices(bar(n) + b, 0.5, midi("E5" if k < 4 else "A5"), song[n][0][1], 118)
    keys(n, "ring", 84)
for beat, dur, name, top in ((0, 1.5, "C", "G5"), (1.5, 2.5, "D", "A5")):
    strum(bar(79) + beat, dur * 0.95, power(name), 114)
    voices(bar(79) + beat, dur * 0.9, midi(top), name, 118)
    bass.note(bar(79) + beat, dur * 0.95, low(name, 28), 106)
    piano.note(bar(79) + beat, dur * 0.95, [low(name, 36), *triad(name)], 100)
song[79] = [(0, "C"), (1.5, "D")]
tune(79, [(0, 1.5, "G4"), (1.5, 2.5, "A4", "bend")], 108, parts=3)
beat_bar(79, "heavy", crash=True)
strum(bar(80), 1.4, power("D7"), 114)
bass.note(bar(80), 1.4, "D2", 106)
kit.note(bar(80), 1.2, [KICK, CRASH], 114)
tune(80, eighths("D4 E4 F#4 G4 A4 B4 C5 A4 B4 C5 D5 E5 F#5 G5 A5 F#5", 0.25), 108, parts=1)
fill(80, 2.0)

chorus(81, full=True)

# ---- Tag, 97-100 ----------------------------------------------------------------------------------------------------------
TAG = [[(0, 1.5, "G5"), (1.5, 0.5, "F5"), (2, 2, "Eb5")], [(0, 1.5, "A5"), (1.5, 0.5, "G5"), (2, 2, "F5")],
       [(0, 1, "D5"), (1, 1, "G5"), (2, 2, "B4")], eighths("D4 E4 F#4 G4 A4 B4 C5 D5")]
for k, notes in enumerate(TAG):
    n = 97 + k
    tune(n, notes, 108, parts=3 if k < 3 else 2)
    choir(n, [(0, 4 if k < 3 else 2, ("G5", "A5", "B4", "C5")[k])], 114)
    beat_bar(n, "big" if k < 3 else "rock", crash=k in (0, 1, 2))
    walk(n, "drive", 104)
    keys(n, "pump", 94)
    drive(n, 104)
fill(100, 2.0)

# ---- Curtain, 101-106 --------------------------------------------------------------------------------------------------------
CURTAIN = [SOURCE[0], SOURCE[1], [(0, 2, "G5"), (2, 2, "G5", "bend")], [(0, 1, "G5"), (1, 1, "B4"), (2, 1, "A4"), (3, 1, "F#5")],
           [(0, 7.5, "G5", "bend")]]
for k, notes in enumerate(CURTAIN):
    n = 101 + k
    tune(n, notes, 110, parts=3)
    choir(n, notes if k < 4 else [(0, 7.4, "G5")], 118) if k != 2 else choir(n, [(0, 2, "G5"), (2, 2, "Eb5")], 118)
    for beat, dur, name in spans(n):
        long = 7.5 if k == 4 else dur * 0.96
        strum(bar(n) + beat, long, power(name), 112)
        bass.note(bar(n) + beat, long, low(name, 28), 106)
        piano.note(bar(n) + beat, long, [low(name, 36), low(name, 36) + 12, *triad(name)], 104)
        kit.note(bar(n) + beat, 1.5, [KICK, CRASH], 112)
    if k < 4:
        beat_bar(n, "half")
fill(104, 2.0)
for i in range(8):  # one roll around the drums on the last chord
    kit.note(bar(105) + 1 + 0.25 * i, 0.1, (SNARE, HIGH, MID, FLOOR)[i // 2], 92 + 2 * i)
kit.note(bar(105) + 3, 3.0, [KICK, CRASH], 122)

END = 107

# ---- The score -----------------------------------------------------------------------------------------------------------------
#: The rhythm game shows a label when its section starts.
FORM = [("intro", 1, "intro"), ("verse", 9, "verse"), ("pre", 25, "pre-chorus"), ("chorus", 33, "chorus"),
        ("solo", 49, "solo"), ("echo", 57, "echo solo"), ("opera", 65, "opera"), ("heavy", 73, "heavy"),
        ("reprise", 81, "last chorus"), ("tag", 97, "tag"), ("curtain", 101, "curtain")]
form = "\n".join(
    f"  - {{id: {name}, label: '{label}', from: {{bar: {start}, beat: 1}}, to: {{bar: {(FORM + [('', END, '')])[i + 1][1]}, beat: 1}}"
    + (", loopable: true}" if name != "curtain" else "}") for i, (name, start, label) in enumerate(FORM))

EMILY = "sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}"
VPO = "sfz_glob: '**/Virtual-Playing-Orchestra3/Vocals/choir-%s-PERF.sfz'"
INSTRUMENTS = [
    # name, clip, program, extra fields, backend
    ("men", men, "choir_aahs", "controls: {1: 112}", VPO % "MALE"),
    ("women", women, "choir_aahs", "controls: {1: 112}", VPO % "FEMALE"),
    ("piano", piano, "acoustic_grand_piano", "", "library_ref: freepats.salamander_grand"),
    *((name, clip, "distortion_guitar", "", EMILY) for name, clip in
      (("rhythm_l", rhythm_l), ("rhythm_r", rhythm_r), ("lead", lead), ("twin", twin), ("third", third))),
    ("bass", bass, "fingered_bass", "", "library_ref: bass.fashion"),
    ("kit", kit, None, "", "library_ref: drums.muldjord, settings: {render_timeout_s: 900}"),
    ("hats", hats, None, "", "library_ref: drums.muldjord, settings: {render_timeout_s: 900}"),
]
instruments = "\n".join(
    f"  - {{name: {name}, group: {name}, " + (f"program: {program}, " if program else "is_drum: true, ")
    + f"volume: 106, pan: 64, expression: 112, {extra + ', ' if extra else ''}instrument_backend: {{kind: sfz, {backend}}}}}"
    for name, _, program, extra, backend in INSTRUMENTS)
parts = "\n".join(
    f"  - id: {name}_part\n    instrument: {name}\n    voices:\n      - id: {name}_main\n        clips:\n"
    f"          - id: {name}_all\n            at: {{bar: 1, beat: 1}}\n            events:\n{clip.yaml()}"
    for name, clip, *_ in INSTRUMENTS)


def guitar(boost: float, bite: float, gain: float, position: float, tail: str) -> str:
    """A treble booster (the middle up, the bass out) into a tube amplifier,
    then a speaker with a strong middle and a soft top."""
    return f"""      chain:
        - {{processor: highpass, cutoff_hz: 170}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 1100, q: 0.7, db: {boost}}}
            - {{type: peak, hz: 260, q: 0.9, db: -4.0}}
        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 10.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 8.0, release_ms: 110.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.5
          params: {{fslider0_: -4.0, fslider1_: 720.0, fslider2_: 0.68, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.62
          params: {{P6v: 0.7, Middle: 0.8, Bass: 0.42, Treble: 0.55, WET_DRY: 62.0, GAIN: -2.0}}
        - {{processor: highpass, cutoff_hz: 110}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 850, q: 1.1, db: 3.5}}
            - {{type: peak, hz: 2100, q: 0.8, db: {bite}}}
            - {{type: peak, hz: 4920, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 6200}}
{tail}        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {position}}}"""


ROOM = "        - {processor: reverb, wet: %s, decay_seconds: 1.7}\n"
SCORE = f"""schema: ambition.musicir.v3
id: {OUT.name.split('.')[0]}
title: Prints Itself
description: >-
  The song that Quine plays at QED Studios in Eureka: an original arena-rock song in G major. A quine is
  a program that prints its own source. The source is a tune of two bars. The guitar riff plays it, the
  stacked voices sing it, and the heavy riff is the source with a bug. In the solo, the guitar plays a
  line into two echoes, and the copies make the harmony. Generated by dev/compose_prints_itself.py: edit
  that, not this file.
notes:
  - 'Four playback layers, one for each player: vocals (the voices and the piano), guitar, bass and drums. The game plays the layers of the instruments that are in use.'
  - 'The stage loops bars 1-100 (show). Bars 101-106 (curtain) are the ending for a play from start to end.'
  - 'No melody, riff or words come from another song.'
seed: 20261223
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: G major
end: {{bar: {END}, beat: 1}}
form:
{form}
render:
  backend: pretty-midi
  sample_rate: 48000
  ogg_quality: 7
playback:
  layers:
    vocals: [men, women, piano]
    guitar: [rhythm_l, rhythm_r, lead, twin, third]
    bass: [bass]
    drums: [kit, hats]
  sections:
    - {{id: show, form: [{", ".join(name for name, *_ in FORM[:-1])}], loop: true}}
    - {{id: curtain, form: [curtain]}}
instruments:
{instruments}
parts:
{parts}
processing:
  groups:
    men:
      chain:
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 2.2, attack_ms: 12.0, release_ms: 140.0, makeup_db: 2.0}}
{ROOM % 0.18}        - {{processor: gain, gain_db: 4.5}}
    women:
      chain:
        - {{processor: highpass, cutoff_hz: 220}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 2.2, attack_ms: 12.0, release_ms: 140.0, makeup_db: 2.0}}
        - {{processor: lowpass, cutoff_hz: 7500}}
{ROOM % 0.2}        - {{processor: gain, gain_db: 6.0}}
    piano:
      chain:
        - {{processor: highpass, cutoff_hz: 70}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.2, attack_ms: 12.0, release_ms: 120.0, makeup_db: 2.0}}
{ROOM % 0.08}        - {{processor: gain, gain_db: 2.0}}
    rhythm_l:
{guitar(3.0, 2.5, -1.5, -0.65, ROOM % 0.06)}
    rhythm_r:
{guitar(3.0, 2.5, -1.5, 0.65, ROOM % 0.06)}
    lead:
{guitar(6.0, 5.0, -0.5, 0.0, ROOM % 0.16)}
    twin:
{guitar(6.0, 4.0, -2.0, -0.5, ROOM % 0.16)}
    third:
{guitar(6.0, 4.0, -2.0, 0.5, ROOM % 0.16)}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 32}}
        - processor: parametric_eq
          bands:
            - {{type: low_shelf, hz: 95, q: 0.8, db: 3.5}}
        - {{processor: compressor, threshold_db: -25.0, ratio: 2.8, attack_ms: 20.0, release_ms: 120.0, makeup_db: 2.2}}
        - {{processor: gain, gain_db: 10.5}}
    kit:
      chain:
        - {{processor: highpass, cutoff_hz: 32}}
        - {{processor: compressor, threshold_db: -16.0, ratio: 2.2, attack_ms: 18.0, release_ms: 90.0, makeup_db: 1.0}}
{ROOM % 0.09}        - {{processor: gain, gain_db: 6.0}}
    hats:
      chain:
        - {{processor: highpass, cutoff_hz: 300}}
        - {{processor: gain, gain_db: 11.5}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -17.5, ratio: 2.4, attack_ms: 14.0, release_ms: 110.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: limiter, target_peak_db: -2.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
"""
write_score(OUT, SCORE)
print(f"wrote {OUT}: {END - 1} bars, {(END - 1) * 240 / BPM:.0f} s")
