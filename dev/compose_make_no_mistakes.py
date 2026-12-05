"""Make No Mistakes: the bossofthegame's anthem, arena rock with a keytar.
Writes its MusicIR v3 score:

    python3 dev/compose_make_no_mistakes.py scores/active/make_no_mistakes.music.yaml

The final boss (docs/planning/game/final-boss.md) stands on the shoulders of
Full Stack, a giant guitar-amp robot, and his band plays the fight: he sings
and plays the keytar, Full Stack the bass and a lead guitar, Geppetto the
rhythm guitar, Clause the drums, Wren the triangle. Jon, 2026-12-03: "The
final boss rock anthem needs to be really really good, gnutons is already
fantastic, so we would have to outdo ourselves."

GNU-ton's fight is a call between the rider and the giant; so is this one.
The Boss calls on the keytar and Full Stack answers on the guitar an octave
down. The call is new (Jon, 2026-11-20: novel melodies only):

    B4 E5 . D5 E5 G5 . | F#5 . E5 C#5 B4        (the call: up a fourth, a
                                                  third, then down through
                                                  the Dorian sixth to B)
    E4 B3 . C4 B3 G3 . | A3 . B3 D4 E4           (the answer: the call turned
                                                  over, up to the home E)

Its first bar, a fourth up and a held note, is also the head of the chorus.
Phase one's three moves are the song's three things: the CHORD (the
stop-time hits of the intro), the RIFF (E minor, with a tritone B-flat in it)
and the FEEDBACK (the breakdown's tremolo cry).

Form, 4/4 at 150 BPM:
  intro       1-12   the opening chord and the feedback; the call and the
                     answer; the drums rise; C, D, E hit and stop; Wren's
                     triangle, alone; the fill.
  fight (loop, Phases 1-2)
    riff      13-20  the riff.
    verse     21-36  the tune on the guitar over a muted riff, the keytar an
                     octave over it from bar 29; the guitar answers every
                     fourth bar.
    climb     37-44  A minor, C, D: half time, then the drums build; the
                     keytar joins halfway.
    chorus    45-60  C, D, E minor: each phrase starts with the call's cell,
                     and the third bar is the call itself. The keytar sings,
                     the guitar answers in the held bars and comes in a third
                     under it for the second half.
    riff      61-64  the riff again.
    duel      65-80  keytar against guitar: two bars each, then one, then
                     both in thirds.
    feedback  81-88  the breakdown: Full Stack's kick, the ringing chord, the
                     feedback's cry; then the build to D.
    chorus    89-104 the guitar sings it with the twin a third under; the
                     keytar answers.
    home     105-108 C, D, B, B7 back to the riff.
  encore (loop, Enrage: "the music goes up a level")
    riff     109-112 the riff a whole step up, in F# minor.
    solo     113-128 the Boss's keytar solo; Full Stack answers its last
                     phrase.
    chorus   129-144 the chorus in F# minor, everyone: the keytar sings,
                     the guitars a third and an octave under.
    home     145-148 D, E, C#, C#7 back to the encore's riff.
  outro      149-156 the band plays him off: the chorus's head in F# minor,
                     D, E, A, the last hit, its ring, and the triangle.

Layers (the band, one layer each): stack = Full Stack's bass and kick (its
cones are the kick drum), drums = Clause's kit, rhythm = Geppetto's rhythm
guitar, guitar = Full Stack's guitars, keytar, triangle. Phase two calls
Geppetto off his guitar: its state drops the rhythm layer, and the song
goes on without a restart.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score  # noqa: E402

BPM = 150
OUT = Path(sys.argv[1])
rng = random.Random(20261203)

NOTE = {"B#": 0, "E#": 5, "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
        "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(name) -> int:
    if isinstance(name, int):
        return name
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


#: Jon hears high lead guitar as piercing: no guitar note above A5. The
#: keytar may reach B5 in the encore, a synth and not a guitar.
GUITAR_TOP = midi("A5")
KEYTAR_TOP = midi("B5")


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, jitter_ms: float = 0.0, vel_jitter: int = 0):
        self.events: list[tuple] = []
        self.jitter = jitter_ms / 1000.0 * BPM / 60.0
        self.vel_jitter = vel_jitter

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.jitter and at > 0:
            at += F(rng.uniform(-self.jitter, self.jitter)).limit_denominator(960)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur).limit_denominator(960), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def bar(n: int) -> float:
    return (n - 1) * 4.0


rhythm_l = Clip(jitter_ms=4, vel_jitter=4)   # Geppetto
rhythm_r = Clip(jitter_ms=4, vel_jitter=4)   # Full Stack
lead = Clip(jitter_ms=2, vel_jitter=3)       # Full Stack's lead
twin = Clip(jitter_ms=3, vel_jitter=3)       # the lead's harmony
bass = Clip(jitter_ms=3, vel_jitter=3)       # Full Stack
kick = Clip(jitter_ms=1, vel_jitter=3)       # Full Stack's cones
kit = Clip(jitter_ms=2, vel_jitter=4)        # Clause
keytar = Clip(jitter_ms=1, vel_jitter=3)     # the Boss
triangle = Clip(vel_jitter=2)                # Wren

harmony: dict[int, str] = {}

# ---- Chords ------------------------------------------------------------------------------
ROOTS = {"Em": "E2", "C": "C3", "D": "D3", "B": "B2", "B7": "B2", "G": "G2", "Am": "A2", "A": "A2",
         "E": "E2", "F#m": "F#2", "C#": "C#3", "C#7": "C#3", "Bm": "B2", "Bb": "Bb2", "F#": "F#2"}
PCS = {"Em": {4, 7, 11}, "C": {0, 4, 7}, "D": {2, 6, 9}, "B": {11, 3, 6}, "B7": {11, 3, 6, 9}, "G": {7, 11, 2},
       "Am": {9, 0, 4}, "A": {9, 1, 4}, "E": {4, 8, 11}, "F#m": {6, 9, 1}, "C#": {1, 5, 8}, "C#7": {1, 5, 8, 11},
       "Bm": {11, 2, 6}}
#: The encore is a whole step up: each chord of the fight, two semitones higher.
UP = {"Em": "F#m", "C": "D", "D": "E", "B": "C#", "B7": "C#7", "G": "A", "Am": "Bm", "Bm": "C#m"}


def power(root: int) -> list[int]:
    """A power chord: root, fifth, octave."""
    return [root, root + 7, root + 12]


def root_of(name: str, shift: int = 0) -> int:
    return midi(ROOTS[name]) + shift


def both(at, dur, pitches, vel, gep=True):
    """Both rhythm guitars: Geppetto (left) and Full Stack (right)."""
    if gep:
        rhythm_l.note(at, dur, pitches, vel)
    rhythm_r.note(at, dur, pitches, vel)


def line(clip: Clip, n: int, notes, vel: int, shift: int = 0, octave: int = 0, top: int | None = None,
         legato: float = 0.94):
    """Notes in bar `n`: (beat, beats, name). `shift` semitones, `octave` octaves."""
    for beat, dur, name in notes:
        pitch = midi(name) + shift + 12 * octave
        if top is not None:
            while pitch > top:
                pitch -= 12
        accent = 6 if beat == 0 else (3 if float(beat).is_integer() else 0)
        clip.note(bar(n) + beat, dur * legato, pitch, vel + accent)


def sixteenths(clip: Clip, at: float, names, vel: int, shift: int = 0, octave: int = 0, top: int | None = None,
               step: float = 0.25):
    for i, name in enumerate(names):
        pitch = midi(name) + shift + 12 * octave
        if top is not None:
            while pitch > top:
                pitch -= 12
        clip.note(at + i * step, step * 0.9, pitch, vel + (8 if i % 4 == 0 else 0))


def scale_third_below(pitch: int, chord: str, key_pcs: set[int]) -> int:
    """The twin's note: a chord tone a third below a note on a chord tone,
    otherwise the key's third below."""
    for below in (pitch - 3, pitch - 4):
        if below % 12 in PCS[chord]:
            return below
    for below in (pitch - 3, pitch - 4):
        if below % 12 in key_pcs:
            return below
    return pitch - 3


E_MINOR = {4, 6, 7, 9, 11, 0, 2}
G_MAJOR = E_MINOR

# ---- Drums (GM keys of the Muldjord kit) -------------------------------------------------
KICK, SNARE, HAT, OPEN_HAT, CRASH, CHINA, RIDE, RIDE_BELL, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 52, 51, 53, 41, 45, 48
TRI = 81  # GM open triangle


def kicks(n: int, offsets, vel=108):
    for o in offsets:
        kick.note(bar(n) + o, 0.1, KICK, vel)


def drums(n: int, style: str, crash: bool = False):
    t = bar(n)
    if style == "rock":  # the riff: kick with the riff's pushes, snare 2 and 4, eighth hats
        kicks(n, (0, 0.75, 1.5, 2.0, 2.75))
        for i in range(8):
            kit.note(t + 0.5 * i, 0.08, HAT, 84 if i % 2 == 0 else 64)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 118)
    elif style == "verse":  # lighter: the kick on 1 and 3 and their pushes, a closed hat
        kicks(n, (0, 1.5, 2.0), 100)
        for i in range(8):
            kit.note(t + 0.5 * i, 0.08, HAT, 76 if i % 2 == 0 else 54)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 110)
    elif style == "half":  # half time: snare on 3
        kicks(n, (0, 1.5, 2.5), 108)
        kit.note(t + 2, 0.14, SNARE, 120)
        for i in range(4):
            kit.note(t + i, 0.08, OPEN_HAT if i % 2 else HAT, 70)
    elif style == "chorus":  # the riff's kick pushes under a ride, the bell on the beat
        kicks(n, (0, 0.75, 1.5, 2.0, 2.75), 104)
        for i in range(8):
            kit.note(t + 0.5 * i, 0.12, RIDE_BELL if i % 2 == 0 else RIDE, 82 if i % 2 == 0 else 64)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 120)
    elif style == "anthem":  # driving kick and ride for the turnarounds
        kicks(n, [0.5 * i for i in range(8)], 100)
        for beat in range(4):
            kit.note(t + beat, 0.2, RIDE_BELL if beat % 2 == 0 else RIDE, 86)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 122)
    elif style == "double":  # the duel: double kick under a ride
        kicks(n, [0.25 * i for i in range(16)], 92)
        for beat in range(4):
            kit.note(t + beat, 0.1, RIDE_BELL if beat % 2 == 0 else RIDE, 84)
            kit.note(t + beat + 0.5, 0.08, RIDE, 62)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 122)
    elif style == "four":  # the breakdown: Full Stack's kick alone, four to the bar
        kicks(n, (0, 1, 2, 3), 112)
    if crash:
        kit.note(t, 0.8, CRASH, 118)
        kick.note(t, 0.12, KICK, 122)


def fill(n: int, start: float = 2.0, vel: int = 96):
    t = bar(n)
    toms = [SNARE, SNARE, HIGH, HIGH, MID, MID, FLOOR, FLOOR]
    count = int((4 - start) / 0.25)
    for i in range(count):
        kit.note(t + start + 0.25 * i, 0.1, toms[min(7, i * 8 // count)], vel + 2 * i)
        if i % 2 == 0:
            kick.note(t + start + 0.25 * i, 0.08, KICK, 100)


def snare_build(n: int, bars: int):
    """Quarters, eighths, then sixteenths, louder each bar."""
    for k in range(bars):
        t = bar(n + k)
        step = (1.0, 0.5, 0.25, 0.25)[min(3, k * 4 // bars)]
        count = int(4 / step)
        for i in range(count):
            kit.note(t + i * step, 0.08, SNARE, min(124, 74 + 12 * k + i * (2 if step < 0.5 else 1)))
        kick.note(t, 0.1, KICK, 104)
        kick.note(t + 2, 0.1, KICK, 104)


def wren(n: int, beat: float = 0.0, vel: int = 70):
    triangle.note(bar(n) + beat, 2.0, TRI, vel)


# ---- The riff ----------------------------------------------------------------------------
# Two bars of sixteenths: the muted low string ("m") against accented power
# chords, with the tritone B-flat for teeth. The second bar ends C, B to fall
# back onto E; the fourth climbs G, A, B instead.
RIFF_A = [(0, 2, "m"), (2, 1, "m"), (3, 1, "m"), (4, 2, "G2"), (6, 2, "m"), (8, 1, "m"), (9, 1, "m"),
          (10, 2, "A2"), (12, 2, "Bb2"), (14, 2, "A2")]
RIFF_B = [(0, 2, "m"), (2, 1, "m"), (3, 1, "m"), (4, 2, "G2"), (6, 2, "m"), (8, 3, "D3"), (11, 1, "m"),
          (12, 2, "C3"), (14, 2, "B2")]
RIFF_C = [(0, 2, "m"), (2, 1, "m"), (3, 1, "m"), (4, 2, "G2"), (6, 2, "m"), (8, 2, "G2"), (10, 2, "A2"),
          (12, 4, "B2")]


def riff_bar(n: int, pattern, shift: int = 0, vel: int = 104, gep: bool = True, muted_only: bool = False):
    t = bar(n)
    low = midi("E2") + shift
    for step, length, what in pattern:
        at = t + step * 0.25
        dur = length * 0.25
        if what == "m":
            both(at, dur * 0.7, [low, low + 7], vel - 22, gep)
            bass.note(at, dur * 0.9, low, 96)
        elif not muted_only:
            r = midi(what) + shift
            both(at, dur * 0.92, power(r), vel, gep)
            bass.note(at, dur * 0.92, r, 104)
        else:
            both(at, dur * 0.6, [low, low + 7], vel - 18, gep)
            bass.note(at, dur * 0.9, low, 96)


def riff(n: int, bars: int = 8, shift: int = 0, crash_every: int = 4):
    for k in range(bars):
        pattern = (RIFF_A, RIFF_B, RIFF_A, RIFF_C)[k % 4]
        riff_bar(n + k, pattern, shift)
        drums(n + k, "rock", crash=k % crash_every == 0)
        harmony[n + k] = "F#m" if shift else "Em"


def chug(n: int, chord: str, shift: int = 0, vel: int = 88, accents=(0,)):
    """A bar of palm-muted eighths on the chord's root, accents open."""
    r = root_of(chord) + shift
    if r > midi("D3"):
        r -= 12
    for i in range(8):
        at = bar(n) + 0.5 * i
        if i in accents:
            both(at, 0.45, power(r), vel + 14)
        else:
            both(at, 0.3, [r, r + 7], vel)
        bass.note(at, 0.45, r, 94)


def drive(n: int, chord: str, shift: int = 0, vel: int = 100):
    """A bar of open power-chord eighths: accents on 1 and 3."""
    r = root_of(chord) + shift
    if r > midi("D3"):
        r -= 12
    for i in range(8):
        accent = i in (0, 4)
        both(bar(n) + 0.5 * i, 0.42 if accent else 0.22, power(r) if accent else [r, r + 7], vel + (8 if accent else 0))
        bass.note(bar(n) + 0.5 * i, 0.45, r + (12 if i in (3, 7) else 0), 100 if accent else 90)


def gallop(n: int, chord: str, shift: int = 0, vel: int = 96):
    """Eighth and two sixteenths on each beat."""
    r = root_of(chord) + shift
    if r > midi("D3"):
        r -= 12
    for beat in range(4):
        for o, d in ((0, 0.4), (0.5, 0.2), (0.75, 0.2)):
            both(bar(n) + beat + o, d, [r, r + 7] if o else power(r), vel + (10 if o == 0 else 0))
            bass.note(bar(n) + beat + o, d, r, 98)


def ring(n: int, chord: str, beats: float = 4.0, vel: int = 112, shift: int = 0, gep: bool = True):
    r = root_of(chord) + shift
    if r > midi("D3"):
        r -= 12
    both(bar(n), beats - 0.1, power(r), vel, gep)
    bass.note(bar(n), beats - 0.1, r, 108)


# ---- The call and the answer ---------------------------------------------------------------
CALL = [
    [(0, 0.5, "B4"), (0.5, 1.0, "E5"), (1.5, 0.5, "D5"), (2, 0.5, "E5"), (2.5, 1.5, "G5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 1.0, "C#5"), (3, 1.0, "B4")],
]
ANSWER = [
    [(0, 0.5, "E4"), (0.5, 1.0, "B3"), (1.5, 0.5, "C4"), (2, 0.5, "B3"), (2.5, 1.5, "G3")],
    [(0, 1.5, "A3"), (1.5, 0.5, "B3"), (2, 1.0, "D4"), (3, 1.0, "E4")],
]

# ---- Intro, bars 1-12 ----------------------------------------------------------------------
# 1-2: the opening chord rings; the feedback swells over it.
ring(1, "Em", 8.0, 112)
harmony.update({1: "Em", 2: "Em"})
kit.note(bar(1), 2.0, CRASH, 96)
kick.note(bar(1), 0.2, KICK, 112)
for i in range(32):  # the feedback: a tremolo on E5, swelling
    lead.note(bar(1) + 0.25 * i, 0.22, midi("E5"), 34 + 2 * i)
for beat in (0, 2):
    kit.note(bar(2) + beat, 0.2, FLOOR, 70 + 6 * beat)
# 3-4: the call, over the chord struck again.
ring(3, "Em", 8.0, 108)
harmony.update({3: "Em", 4: "C"})
line(keytar, 3, CALL[0], 100)
line(keytar, 4, CALL[1], 100)
for n in (3, 4):
    for beat in range(4):
        kit.note(bar(n) + beat, 0.2, FLOOR, 76 + 2 * beat)
# 5-6: the answer, an octave down, on Full Stack's guitar; the drums rise.
ring(5, "Em", 4.0, 108)
ring(6, "C", 2.0, 108)
both(bar(6) + 2, 1.9, power(midi("D3") - 12), 108)
bass.note(bar(6) + 2, 1.9, midi("D2"), 108)
harmony.update({5: "Em", 6: "C"})
line(lead, 5, ANSWER[0], 104)
line(lead, 6, ANSWER[1], 104)
for n in (5, 6):
    kicks(n, (0, 1, 2, 3), 104)
    for i in range(8):
        kit.note(bar(n) + 0.5 * i, 0.15, FLOOR, 82 + i)
# 7-8: the call again with the guitar a third under it; the snare builds.
ring(7, "Em", 4.0, 110)
# All of bar 8 on a low D: the call's F#, an octave down on the guitar, would
# grind against C's G, and its C# against a D an octave higher.
both(bar(8), 3.9, power(midi("D2")), 110)
bass.note(bar(8), 3.9, midi("D2"), 110)
harmony.update({7: "Em", 8: "D"})
line(keytar, 7, CALL[0], 106)
line(keytar, 8, CALL[1], 106)
for (beat, dur, name), chord in zip(CALL[0], ("Em",) * 5):
    twin.note(bar(7) + beat, dur * 0.94, scale_third_below(midi(name), chord, E_MINOR), 98)
for beat, dur, name in CALL[1]:
    twin.note(bar(8) + beat, dur * 0.94, scale_third_below(midi(name), "D", E_MINOR), 98)
line(lead, 7, CALL[0], 100, octave=-1)
line(lead, 8, CALL[1], 100, octave=-1)
kicks(7, (0, 1, 2, 3), 108)
for i in range(8):
    kit.note(bar(7) + 0.5 * i, 0.1, SNARE, 70 + 3 * i)
for i in range(16):
    kit.note(bar(8) + 0.25 * i, 0.08, SNARE, 90 + 2 * i)
kicks(8, (0, 1, 2, 3), 112)
# 9-11: the chord, stop time: C, D, then E three times; Wren alone on 11's last beat.
for n, name in ((9, "C"), (10, "D")):
    r = midi(ROOTS[name]) - 12
    both(bar(n), 3.6, power(r), 124)
    bass.note(bar(n), 3.6, r, 118)
    kit.note(bar(n), 1.5, CRASH, 124)
    kit.note(bar(n), 0.2, SNARE, 120)
    kick.note(bar(n), 0.2, KICK, 124)
    keytar.note(bar(n), 3.6, [midi(ROOTS[name]) + 24, midi(ROOTS[name]) + 28 + (0 if name != "D" else 0)], 104)
    harmony[n] = name
for o in (0.0, 0.75, 1.5):
    both(bar(11) + o, 0.6 if o < 1.5 else 1.4, power(midi("E2")), 126)
    bass.note(bar(11) + o, 0.6 if o < 1.5 else 1.4, midi("E2"), 120)
    kit.note(bar(11) + o, 0.6, CRASH if o != 0.75 else CHINA, 122)
    kit.note(bar(11) + o, 0.15, SNARE, 122)
    kick.note(bar(11) + o, 0.15, KICK, 124)
    keytar.note(bar(11) + o, 0.6 if o < 1.5 else 1.4, [midi("E5"), midi("G5"), midi("B5")], 108)
harmony[11] = "Em"
wren(11, 3.0, 84)
# 12: the fill, the guitars' tremolo rising into the riff.
for i in range(16):
    both(bar(12) + 0.25 * i, 0.2, [midi("E2"), midi("B2")], 70 + 3 * i)
    bass.note(bar(12) + 0.25 * i, 0.2, midi("E2"), 80 + 2 * i)
sixteenths(keytar, bar(12) + 2, ["E4", "G4", "B4", "D5", "E5", "G5", "A5", "B5"], 96)
fill(12, 0.0, 84)
harmony[12] = "B"
LOOP = 13

# ---- Fight: riff, 13-20 -------------------------------------------------------------------------
riff(13, 8)

# ---- Fight: verse, 21-36 ------------------------------------------------------------------------
VERSE_CHORDS = ["Em", "Em", "C", "D", "Em", "Em", "C", "B"] * 2
VERSE = [
    [(1, 0.5, "E4"), (1.5, 0.5, "G4"), (2, 1, "B4"), (3, 0.5, "A4"), (3.5, 0.5, "G4")],
    [(0, 1.5, "A4"), (1.5, 0.5, "G4"), (2, 2, "E4")],
    [(0.5, 0.5, "E4"), (1, 0.5, "G4"), (1.5, 0.5, "C5"), (2, 1, "B4"), (3, 1, "G4")],
    [(0, 2, "A4")],
    [(1, 0.5, "E4"), (1.5, 0.5, "G4"), (2, 1, "B4"), (3, 0.5, "D5"), (3.5, 0.5, "B4")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "B4"), (2, 2, "G4")],
    [(0.5, 0.5, "G4"), (1, 0.5, "A4"), (1.5, 0.5, "B4"), (2, 1, "C5"), (3, 1, "E5")],
    [(0, 2, "D#5"), (2, 1, "B4"), (3, 1, "F#4")],
    [(1, 0.5, "E4"), (1.5, 0.5, "G4"), (2, 1, "B4"), (3, 0.5, "A4"), (3.5, 0.5, "G4")],
    [(0, 1.5, "A4"), (1.5, 0.5, "G4"), (2, 2, "E4")],
    [(0.5, 0.5, "E4"), (1, 0.5, "G4"), (1.5, 0.5, "C5"), (2, 1, "E5"), (3, 1, "D5")],
    [(0, 2, "F#5")],
    [(0, 1, "B4"), (1, 1, "E5"), (2, 1, "D5"), (3, 1, "B4")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "D5"), (2, 2, "E5")],
    [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "E5"), (3, 1, "C5")],
    [(0, 3, "D#5"), (3, 1, "F#5")],
]
#: The guitar's answers in the gaps of bars 4 and 12 (beats 3-4).
VERSE_ANSWERS = {
    3: ["A3", "B3", "D4", "E4", "F#4", "E4", "D4", "B3"],
    11: ["D4", "E4", "F#4", "A4", "B4", "A4", "F#4", "D4"],
}
for k in range(16):
    n = 21 + k
    name = VERSE_CHORDS[k]
    harmony[n] = name
    chug(n, name, vel=84, accents=(0, 3) if k % 2 == 0 else (0,))
    drums(n, "verse", crash=k in (0, 8))
    line(lead, n, VERSE[k], 92)
    if k >= 8:  # the Boss joins the tune for its second half, an octave over the guitar
        line(keytar, n, VERSE[k], 84, octave=1, top=KEYTAR_TOP)
    if k in VERSE_ANSWERS:
        sixteenths(lead, bar(n) + 2, VERSE_ANSWERS[k], 94)
fill(36, 3.0)

# ---- Fight: the climb, 37-44 ------------------------------------------------------------------------
CLIMB_CHORDS = ["Am", "C", "D", "D", "Am", "C", "D", "D"]
CLIMB = [
    [(0, 1.5, "A4"), (1.5, 0.5, "C5"), (2, 2, "E5")],
    [(0, 1.5, "G4"), (1.5, 0.5, "C5"), (2, 2, "E5")],
    [(0, 1.5, "A4"), (1.5, 0.5, "D5"), (2, 2, "F#5")],
    [(0, 1, "E5"), (1, 1, "D5"), (2, 2, "A4")],
    [(0, 1.5, "C5"), (1.5, 0.5, "E5"), (2, 2, "G5")],
    [(0, 1.5, "C5"), (1.5, 0.5, "E5"), (2, 2, "G5")],
    [(0, 1, "D5"), (1, 1, "E5"), (2, 1, "F#5"), (3, 1, "G5")],
    [(0, 2, "F#5")],
]
for k in range(8):
    n = 37 + k
    name = CLIMB_CHORDS[k]
    harmony[n] = name
    if k < 6:
        ring(n, name, 2.0, 104)
        r = root_of(name) - (12 if root_of(name) > midi("D3") else 0)
        both(bar(n) + 2, 1.9, power(r), 100)
        bass.note(bar(n) + 2, 1.9, r, 100)
        drums(n, "half", crash=k in (0, 4))
    else:  # the last two bars: sixteenth chugs, louder, under the snare build
        r = root_of(name) - 12
        for i in range(16):
            both(bar(n) + 0.25 * i, 0.2, [r, r + 7], 78 + 2 * i + 12 * (k - 6))
            bass.note(bar(n) + 0.25 * i, 0.2, r, 90 + i)
    line(lead, n, CLIMB[k], 96)
    if k >= 4:
        line(keytar, n, CLIMB[k], 88, octave=0)
    # The twin a third under from the second half: the lift begins.
    if k >= 4:
        for beat, dur, nm in CLIMB[k]:
            twin.note(bar(n) + beat, dur * 0.94, scale_third_below(midi(nm), name, G_MAJOR), 90)
snare_build(43, 2)
sixteenths(keytar, bar(44) + 2, ["D5", "F#5", "A5", "D5", "F#5", "A5", "B5", "A5"], 92, top=KEYTAR_TOP)

# ---- The chorus ----------------------------------------------------------------------------------------
# Each phrase starts with the call's own cell (an eighth, up a fourth, a step
# down and back, a third up and held), carried onto C and D, so the chorus
# arrives on the call itself in its third bar. The long notes sit on the
# chords' thirds and ninths; the leading tone D#, held over B, turns home.
# No G major and no unison lead: the keytar sings, the guitar answers in the
# held bars, and the twin's thirds come under the tune.
CHORUS_CHORDS = ["C", "D", "Em", "Em", "C", "D", "B", "B", "C", "D", "Em", "C", "Am", "D", "B", "B7"]
CHORUS = [
    [(0, 0.5, "G4"), (0.5, 1.0, "C5"), (1.5, 0.5, "B4"), (2, 0.5, "C5"), (2.5, 1.5, "E5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 1.0, "D5"), (3, 1.0, "A4")],
    [(0, 0.5, "B4"), (0.5, 1.0, "E5"), (1.5, 0.5, "D5"), (2, 0.5, "E5"), (2.5, 1.5, "G5")],
    [(0, 2.5, "F#5"), (2.5, 1.5, "E5")],
    [(0, 0.5, "G4"), (0.5, 1.0, "C5"), (1.5, 0.5, "B4"), (2, 0.5, "C5"), (2.5, 1.5, "G5")],
    [(0, 1.5, "A5"), (1.5, 0.5, "G5"), (2, 1.0, "F#5"), (3, 1.0, "D5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 2.0, "D#5")],
    [(0, 2.0, "D#5")],
    [(0, 0.5, "E5"), (0.5, 1.0, "A5"), (1.5, 0.5, "G5"), (2, 0.5, "A5"), (2.5, 1.5, "E5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "G5"), (2, 1.0, "A5"), (3, 1.0, "F#5")],
    [(0, 0.5, "E5"), (0.5, 1.5, "G5"), (2, 1.0, "F#5"), (3, 1.0, "E5")],
    [(0, 2.0, "E5")],
    [(0, 0.5, "A4"), (0.5, 1.0, "C5"), (1.5, 0.5, "B4"), (2, 0.5, "C5"), (2.5, 1.5, "E5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 1.0, "D5"), (3, 1.0, "C5")],
    [(0, 2.0, "B4"), (2, 1.0, "D#5"), (3, 1.0, "F#5")],
    [(0, 2.0, "E5"), (2, 2.0, "D#5")],
]
assert len(CHORUS) == len(CHORUS_CHORDS) == 16
#: The other lead's answers in the held bars (beats 2-4): the answer's turn,
#: down an octave, in eighths and then sixteenths.
CHORUS_ANSWERS = {
    3: ["B3", "D4", "E4", "G4"],
    7: ["B3", "C#4", "D#4", "F#4", "A4", "B4", "C#5", "D#5"],
    11: ["G3", "A3", "C4", "E4"],
}


def under(pitch: int, chord: str, key: set[int]) -> int:
    """The harmony note under a chorus note: a chord tone a third to a fourth
    below (so a held suspension takes the root, not a flat ninth), else the
    key's third below."""
    for below in (pitch - 3, pitch - 4, pitch - 5):
        if below % 12 in PCS[chord]:
            return below
    return scale_third_below(pitch, chord, key)


def chorus_band(n: int, chord: str, shift: int, vel: int, gep: bool = True):
    """Open power chords pushed on 1, the and of 2 and 4 (the riff's 3+3+2),
    muted eighths between; the bass on every eighth with the octave last."""
    r = root_of(chord, shift)
    if r > midi("D3"):
        r -= 12
    for i in range(8):
        at = bar(n) + 0.5 * i
        if i in (0, 3, 6):
            both(at, 1.4 if i < 6 else 0.9, power(r), vel + 8, gep)
            bass.note(at, 0.45, r, 104)
        else:
            both(at, 0.2, [r, r + 7], vel - 22, gep)
            bass.note(at, 0.4, r + (12 if i == 7 else 0), 90)


def chorus(n: int, shift: int = 0, singer: str = "keytar", vel: int = 100, key: set[int] = E_MINOR):
    """The chorus from bar `n`. `singer` is keytar (the guitar answers and
    harmonises the second half), guitar (the twin under it all through, the
    keytar answering), or everyone (the keytar sings, the guitars harmonise)."""
    for k, name in enumerate(CHORUS_CHORDS):
        t = n + k
        chord = UP[name] if shift else name
        harmony[t] = chord
        chorus_band(t, name, shift, vel - 6)
        drums(t, "chorus", crash=k % 4 == 0)
        notes = CHORUS[k]
        thirds = [(beat, dur, under(midi(nm) + shift, chord, key)) for beat, dur, nm in notes]
        if singer == "keytar":
            line(keytar, t, notes, vel, shift=shift, legato=0.97, top=KEYTAR_TOP)
            if k >= 8:
                line(lead, t, thirds, vel - 8, legato=0.97)
            if k in CHORUS_ANSWERS:
                sixteenths(lead, bar(t) + 2, CHORUS_ANSWERS[k], vel - 2, shift=shift,
                           step=2.0 / len(CHORUS_ANSWERS[k]))
        elif singer == "guitar":
            line(lead, t, notes, vel, shift=shift, legato=0.97, top=GUITAR_TOP)
            line(twin, t, thirds, vel - 8, legato=0.97)
            if k in CHORUS_ANSWERS:
                sixteenths(keytar, bar(t) + 2, CHORUS_ANSWERS[k], vel - 6, shift=shift, octave=1,
                           step=2.0 / len(CHORUS_ANSWERS[k]), top=KEYTAR_TOP)
        else:
            line(keytar, t, notes, vel, shift=shift, legato=0.97, top=KEYTAR_TOP)
            line(lead, t, thirds, vel - 4, legato=0.97)
            # The octave under carries only the long notes: a passing eighth an
            # octave down lands in the rhythm guitars' register and grinds.
            line(twin, t, [nt for nt in notes if nt[1] >= 1.0], vel - 8, shift=shift, octave=-1, legato=0.97)
            if k in CHORUS_ANSWERS:
                sixteenths(lead, bar(t) + 2, CHORUS_ANSWERS[k], vel - 2, shift=shift,
                           step=2.0 / len(CHORUS_ANSWERS[k]))
    wren(n + 8, 0.0, 66)


chorus(45)
fill(60, 3.0)

# ---- Fight: riff, 61-64 -------------------------------------------------------------------------------
riff(61, 4)

# ---- Fight: the duel, 65-80 ---------------------------------------------------------------------------
DUEL_CHORDS = ["Em", "Em", "C", "D", "Em", "Em", "C", "B", "Em", "C", "Em", "D", "Am", "C", "B", "B"]
K1 = (["E5", "D5", "B4", "D5", "E5", "G5", "E5", "D5", "B4", "D5", "E5", "G5", "A5", "G5", "E5", "D5"],
      [(0, 1.5, "E5"), (1.5, 0.5, "D5"), (2, 0.5, "B4"), (2.5, 0.5, "D5"), (3, 1, "E5")])
G1 = (["C4", "E4", "G4", "E4", "C5", "G4", "E4", "G4", "C4", "E4", "G4", "C5", "E5", "C5", "G4", "E4"],
      [(0, 1.5, "F#4"), (1.5, 0.5, "A4"), (2, 1, "D5"), (3, 1, "A4")])
K2 = (["G5", "E5", "D5", "E5", "G5", "A5", "G5", "E5", "D5", "E5", "G5", "A5", "B5", "A5", "G5", "E5"],
      [(0, 1.5, "G5"), (1.5, 0.5, "E5"), (2, 2, "B4")])
G2 = (["E4", "G4", "C5", "E5", "G4", "C5", "E5", "G5", "C5", "E5", "G5", "E5", "C5", "G4", "E4", "C4"],
      [(0, 1.5, "D#5"), (1.5, 0.5, "B4"), (2, 1, "F#4"), (3, 1, "D#4")])
K3 = ["E5", "G5", "A5", "G5", "E5", "D5", "B4", "D5", "E5", "G5", "B5", "G5", "E5", "D5", "E5", "G5"]
G3 = ["C4", "E4", "G4", "E4", "C4", "D4", "E4", "G4", "C5", "G4", "E4", "G4", "C5", "D5", "E5", "G5"]
K4 = ["E5", "G5", "B5", "G5", "E5", "D5", "B4", "G4", "E5", "G5", "B5", "A5", "G5", "E5", "D5", "B4"]
G4 = ["D4", "F#4", "A4", "F#4", "D5", "A4", "F#4", "A4", "D5", "E5", "F#5", "E5", "D5", "A4", "F#4", "D4"]
TOGETHER = [["A4", "C5", "E5", "C5", "A4", "C5", "E5", "A5", "E5", "C5", "A4", "C5", "E5", "G5", "A5", "G5"],
            ["G4", "C5", "E5", "C5", "G4", "C5", "E5", "G5", "E5", "C5", "G4", "C5", "E5", "G5", "A5", "G5"],
            ["F#4", "B4", "D#5", "B4", "F#4", "B4", "D#5", "F#5", "D#5", "B4", "F#4", "B4", "D#5", "F#5", "A5", "F#5"]]
for k in range(16):
    n = 65 + k
    name = DUEL_CHORDS[k]
    harmony[n] = name
    gallop(n, name, vel=94)
    drums(n, "double", crash=k % 4 == 0)
duel_plan = [
    (65, keytar, K1, 0), (67, lead, G1, 0), (69, keytar, K2, 0), (71, lead, G2, 0),
]
for n, clip, (run16, tail), octv in duel_plan:
    vel = 98 if clip is keytar else 102
    top = KEYTAR_TOP if clip is keytar else GUITAR_TOP
    sixteenths(clip, bar(n), run16, vel, top=top)
    line(clip, n + 1, tail, vel, top=top)
for n, clip, run16 in ((73, keytar, K3), (74, lead, G3), (75, keytar, K4), (76, lead, G4)):
    sixteenths(clip, bar(n), run16, 100, top=KEYTAR_TOP if clip is keytar else GUITAR_TOP)
for k, n in enumerate((77, 78)):
    sixteenths(keytar, bar(n), TOGETHER[k], 100, top=KEYTAR_TOP)
    sixteenths(lead, bar(n), TOGETHER[k], 100, octave=-1)
    for i, nm in enumerate(TOGETHER[k]):
        twin.note(bar(n) + 0.25 * i, 0.22, scale_third_below(midi(nm) - 12, DUEL_CHORDS[12 + k], E_MINOR), 92)
for n in (79, 80):
    sixteenths(keytar, bar(n), TOGETHER[2], 102, top=KEYTAR_TOP)
    sixteenths(lead, bar(n), TOGETHER[2], 102, octave=-1)
    for i, nm in enumerate(TOGETHER[2]):
        twin.note(bar(n) + 0.25 * i, 0.22, scale_third_below(midi(nm) - 12, "B", E_MINOR), 94)
fill(80, 2.0)

# ---- Fight: the feedback, 81-88 ------------------------------------------------------------------------
BREAK_CHORDS = ["Em", "Em", "C", "B", "Em", "C", "Am", "D"]
CRY = [("B4", 8), ("C5", 4), ("B4", 4)]
for k in range(4):
    n = 81 + k
    name = BREAK_CHORDS[k]
    harmony[n] = name
    if k in (0, 2, 3):
        ring(n, name, 8.0 if k == 0 else 4.0, 100)
    drums(n, "four")
at = bar(81)
for name, beats in CRY:  # the feedback: a tremolo cry, swelling to each change
    count = int(beats / 0.25)
    for i in range(count):
        lead.note(at + 0.25 * i, 0.22, midi(name), 70 + int(40 * i / count))
    at += beats
for k in range(4, 8):
    n = 81 + k
    name = BREAK_CHORDS[k]
    harmony[n] = name
    r = root_of(name) - (12 if root_of(name) > midi("D3") else 0)
    for i in range(8 if k < 6 else 16):
        step = 0.5 if k < 6 else 0.25
        both(bar(n) + step * i, step * 0.8, [r, r + 7], 82 + 4 * (k - 4) + i)
        bass.note(bar(n) + step * i, step * 0.9, r, 92 + i)
    arp = sorted(p for p in range(midi("E4"), midi("B5") + 1) if p % 12 in PCS[name])
    up = (arp * 2)[:16]
    sixteenths(keytar, bar(n), up, 84 + 4 * (k - 4), top=KEYTAR_TOP)
snare_build(85, 4)
fill(88, 3.0, 104)

# ---- Fight: the chorus again, 89-104: the guitar sings, the twin under it ------------------------------
chorus(89, singer="guitar", vel=104)
fill(104, 3.0)

# ---- Fight: home, 105-108 ---------------------------------------------------------------------------------
HOME = [("C", ["C5", "E5", "G5", "E5", "C5", "E5", "G5", "A5"]), ("D", ["D5", "F#5", "A5", "F#5", "D5", "F#5", "A5", "B5"]),
        ("B", ["B4", "D#5", "F#5", "D#5", "B4", "D#5", "F#5", "A5"]), ("B7", None)]
for k, (name, eighths) in enumerate(HOME):
    n = 105 + k
    harmony[n] = name
    if eighths:
        drive(n, name, vel=106)
        drums(n, "anthem", crash=True)
        for i, nm in enumerate(eighths):
            keytar.note(bar(n) + 0.5 * i, 0.45, midi(nm), 100)
            lead.note(bar(n) + 0.5 * i, 0.45, min(GUITAR_TOP, midi(nm)) - 12, 100)
    else:
        ring(n, "B", 2.0, 116)
        keytar.note(bar(n), 1.9, [midi("A4"), midi("D#5"), midi("F#5")], 100)
        lead.note(bar(n), 1.9, midi("A4"), 100)
        kit.note(bar(n), 1.0, CRASH, 116)
        kick.note(bar(n), 0.2, KICK, 118)
fill(108, 2.0, 100)
ENCORE = 109

# ---- Encore: the riff up a whole step, 109-112 ---------------------------------------------------------------
riff(109, 4, shift=2)

# ---- Encore: the Boss's solo, 113-128 ------------------------------------------------------------------------
SOLO_CHORDS = ["F#m", "F#m", "D", "E", "F#m", "F#m", "D", "C#", "F#m", "D", "E", "C#", "Bm", "D", "E", "C#7"]
F_SHARP_MINOR = {6, 8, 9, 11, 1, 2, 4}


# The solo is built from one cell, a turn round the chord's top (the call's
# own shape, up a fourth and back), carried higher each four bars; then
# sixteenth runs; then a held cry and Full Stack's answer.
SOLO = [
    ("cell", ["C#5", "F#5", "E5", "F#5", "A5", "G#5", "F#5", "E5"]),
    ("held", [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 1, "C#5"), (3, 1, "B4")]),
    ("cell", ["D5", "F#5", "E5", "F#5", "A5", "B5", "A5", "F#5"]),
    ("held", [(0, 1.5, "G#5"), (1.5, 0.5, "F#5"), (2, 2, "E5")]),
    ("cell", ["E5", "A5", "G#5", "A5", "B5", "A5", "G#5", "F#5"]),
    ("held", [(0, 1.5, "A5"), (1.5, 0.5, "G#5"), (2, 1, "F#5"), (3, 1, "C#5")]),
    ("run", ["A4", "D5", "F#5", "A5", "B5", "A5", "F#5", "D5", "E5", "F#5", "A5", "B5", "A5", "F#5", "E5", "D5"]),
    ("run", ["C#5", "F5", "G#5", "B5", "G#5", "F5", "C#5", "G#4", "F4", "G#4", "C#5", "F5", "G#5", "F5", "C#5", "G#4"]),
    ("run", ["F#5", "C#5", "A4", "C#5", "F#5", "A5", "F#5", "C#5", "A4", "C#5", "F#5", "A5", "B5", "A5", "F#5", "C#5"]),
    ("run", ["D5", "A4", "F#4", "A4", "D5", "F#5", "D5", "A4", "D5", "F#5", "A5", "F#5", "D5", "F#5", "A5", "B5"]),
    ("run", ["E5", "B4", "G#4", "B4", "E5", "G#5", "E5", "B4", "E5", "G#5", "B5", "G#5", "E5", "G#5", "B5", "G#5"]),
    ("run", ["F5", "C#5", "G#4", "C#5", "F5", "G#5", "F5", "C#5", "F5", "G#5", "B5", "G#5", "F5", "C#5", "G#4", "F4"]),
    ("held", [(0, 4, "B5")]),
    ("held", [(0, 2, "A5"), (2, 2, "F#5")]),
    ("answer", None),
    ("answer", None),
]
STACK_ANSWER = [
    ["F#4", "E4", "C#4", "E4", "F#4", "A4", "G#4", "F#4", "E4", "F#4", "G#4", "A4", "B4", "C#5", "E5", "F#5"],
    ["C#5", "B4", "G#4", "F4", "G#4", "B4", "C#5", "F5", "G#5", "F5", "C#5", "B4", "G#4", "F4", "G#4", "B4"],
]
for k in range(16):
    n = 113 + k
    name = SOLO_CHORDS[k]
    harmony[n] = name
    gallop(n, name, shift=0 if name in ("F#m", "Bm", "C#7", "C#") else 0, vel=96)
    drums(n, "double" if k >= 8 else "rock", crash=k % 4 == 0)
    kind, body = SOLO[k]
    if kind == "cell":
        for i, nm in enumerate(body):
            keytar.note(bar(n) + 0.5 * i, 0.45, min(KEYTAR_TOP, midi(nm)), 100 + (6 if i % 4 == 0 else 0))
    elif kind == "held":
        line(keytar, n, body, 104, top=KEYTAR_TOP)
    elif kind == "run":
        sixteenths(keytar, bar(n), body, 100, top=KEYTAR_TOP)
    else:
        sixteenths(lead, bar(n), STACK_ANSWER[k - 14], 104, top=GUITAR_TOP)
        sixteenths(twin, bar(n), STACK_ANSWER[k - 14], 92, octave=-1)
fill(128, 2.0, 104)

# ---- Encore: the chorus in F# minor, everyone, 129-144 -----------------------------------------------------
chorus(129, shift=2, singer="everyone", vel=106, key=F_SHARP_MINOR)
fill(144, 3.0)

# ---- Encore: home, 145-148 ----------------------------------------------------------------------------------------
HOME_UP = [("D", ["D5", "F#5", "A5", "F#5", "D5", "F#5", "A5", "B5"]), ("E", ["E5", "G#5", "B5", "G#5", "E5", "G#5", "B5", "A5"]),
           ("C#", ["C#5", "F5", "G#5", "F5", "C#5", "F5", "G#5", "B5"]), ("C#7", None)]
ROOTS.update({"C#": "C#3"})
for k, (name, eighths) in enumerate(HOME_UP):
    n = 145 + k
    harmony[n] = name
    if eighths:
        drive(n, name, vel=108)
        drums(n, "anthem", crash=True)
        for i, nm in enumerate(eighths):
            keytar.note(bar(n) + 0.5 * i, 0.45, min(KEYTAR_TOP, midi(nm)), 102)
            lead.note(bar(n) + 0.5 * i, 0.45, min(GUITAR_TOP, midi(nm)) - 12, 100)
    else:
        ring(n, "C#", 2.0, 118)
        keytar.note(bar(n), 1.9, [midi("B4"), midi("F5"), midi("G#5")], 102)
        lead.note(bar(n), 1.9, midi("B4"), 100)
        kit.note(bar(n), 1.0, CRASH, 118)
        kick.note(bar(n), 0.2, KICK, 120)
fill(148, 2.0, 104)
OUTRO = 149

# ---- Outro, 149-156: the band plays him off ----------------------------------------------------------------------------
for k, chord in enumerate(CHORUS_CHORDS[:4]):
    n = 149 + k
    harmony[n] = UP[chord]
    ring(n, chord, 4.0, 108, shift=2)
    drums(n, "half", crash=k == 0)
    line(keytar, n, CHORUS[k], 102, shift=2, legato=0.98, top=KEYTAR_TOP)
    line(lead, n, [(b, d, under(midi(nm) + 2, UP[chord], F_SHARP_MINOR)) for b, d, nm in CHORUS[k]],
         98, legato=0.98)
# 153-154: D, E broad; 155: the last hit on A; 156: its ring, then Wren.
for n, name in ((153, "D"), (154, "E")):
    harmony[n] = name
    ring(n, name, 4.0, 118)
    kit.note(bar(n), 1.0, CRASH, 116)
    for i in range(8):
        kit.note(bar(n) + 0.5 * i, 0.12, FLOOR if i % 2 else SNARE, 81 + 4 * i + (8 if n == 154 else 0))
    kick.note(bar(n), 0.2, KICK, 118)
    kick.note(bar(n) + 2, 0.2, KICK, 112)
line(keytar, 153, [(0, 2, "F#5"), (2, 2, "A5")], 104)
line(keytar, 154, [(0, 2, "G#5"), (2, 2, "B5")], 108)
line(lead, 153, [(0, 2, "D5"), (2, 2, "F#5")], 104)
line(lead, 154, [(0, 2, "E5"), (2, 2, "G#5")], 108)
harmony[155] = "A"
harmony[156] = "A"
ring(155, "A", 7.6, 126)
kit.note(bar(155), 3.0, CRASH, 126)
kit.note(bar(155), 3.0, CHINA, 110)
kick.note(bar(155), 0.3, KICK, 126)
kit.note(bar(155), 0.2, SNARE, 124)
keytar.note(bar(155), 7.6, [midi("A4"), midi("C#5"), midi("E5"), midi("A5")], 108)
lead.note(bar(155), 7.6, midi("A4"), 108)
twin.note(bar(155), 7.6, midi("E4"), 100)
wren(156, 3.0, 88)

END_BAR = 158
progression = [harmony.get(n, "Em") for n in range(1, END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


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
            - {{effect: delay, delay_ms: 300, feedback: 0.2, mix: 0.14}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

GUITAR = "instrument_backend: {kind: sfz, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"

score = f"""schema: ambition.musicir.v3
id: make_no_mistakes
title: Make No Mistakes
description: >-
  The bossofthegame's anthem: arena rock in E minor at 150 BPM, the band of
  the final boss. His keytar calls and Full Stack's guitar answers an octave
  down; the chord, the riff and the feedback are the song. A verse, a climb,
  a chorus built on the call's own cell over C, D and E minor, a duel
  between the keytar and the guitar, the feedback's breakdown and the chorus
  again with twin guitars; then an encore a whole step up with the Boss's
  keytar solo and the chorus with everyone; and an outro that plays him
  off, with the last word to Wren's triangle. Composed from first
  principles. Generated by dev/compose_make_no_mistakes.py: edit that, not
  this file.
notes:
  - 'E minor; the chorus keeps it (C, D, E minor; B for the leading tone). The encore is a whole step up (F# minor); the outro resolves to A major.'
  - 'The call: B4 E5 D5 E5 G5 | F#5 E5 C#5 B4; the answer, an octave down: E4 B3 C4 B3 G3 | A3 B3 D4 E4.'
  - 'The intro plays once; the fight loops bars 13-108 and the encore bars 109-148; the outro is 149-157.'
  - 'Layers are the band: stack (Full Stack bass and kick), drums (Clause), rhythm (Geppetto), guitar (Full Stack), keytar (the Boss), triangle (Wren).'
  - 'The keytar is the General MIDI saw lead (as in Tech Bros Disruption); the triangle is the General MIDI open triangle.'
seed: 20261203
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: E, mode: minor}}
end: {{bar: {END_BAR}, beat: 1}}
form:
  - {{id: intro, from: {{bar: 1, beat: 1}}, to: {{bar: 13, beat: 1}}, energy: 0.7, density: 0.55, role: 'the chord and the feedback, the call and the answer, the stop-time hits'}}
  - {{id: riff, from: {{bar: 13, beat: 1}}, to: {{bar: 21, beat: 1}}, energy: 0.85, density: 0.85, loopable: true, role: 'the riff'}}
  - {{id: verse, from: {{bar: 21, beat: 1}}, to: {{bar: 37, beat: 1}}, energy: 0.75, density: 0.75, loopable: true, role: 'the tune over a muted riff'}}
  - {{id: climb, from: {{bar: 37, beat: 1}}, to: {{bar: 45, beat: 1}}, energy: 0.8, density: 0.7, loopable: true, role: 'half time, then the build'}}
  - {{id: chorus, from: {{bar: 45, beat: 1}}, to: {{bar: 61, beat: 1}}, energy: 0.9, density: 0.85, loopable: true, role: 'the call carried over C, D and E minor; the keytar sings'}}
  - {{id: riff_again, from: {{bar: 61, beat: 1}}, to: {{bar: 65, beat: 1}}, energy: 0.85, density: 0.85, loopable: true, role: 'the riff'}}
  - {{id: duel, from: {{bar: 65, beat: 1}}, to: {{bar: 81, beat: 1}}, energy: 0.95, density: 0.95, loopable: true, role: 'keytar against guitar'}}
  - {{id: feedback, from: {{bar: 81, beat: 1}}, to: {{bar: 89, beat: 1}}, energy: 0.7, density: 0.5, loopable: true, role: 'the breakdown and the build'}}
  - {{id: chorus_again, from: {{bar: 89, beat: 1}}, to: {{bar: 105, beat: 1}}, energy: 0.95, density: 0.9, loopable: true, role: 'the chorus on twin guitars'}}
  - {{id: home, from: {{bar: 105, beat: 1}}, to: {{bar: 109, beat: 1}}, energy: 0.9, density: 0.85, loopable: true, role: 'C, D, B back to the riff'}}
  - {{id: encore_riff, from: {{bar: 109, beat: 1}}, to: {{bar: 113, beat: 1}}, energy: 0.95, density: 0.9, loopable: true, role: 'the riff a whole step up'}}
  - {{id: solo, from: {{bar: 113, beat: 1}}, to: {{bar: 129, beat: 1}}, energy: 1.0, density: 0.95, loopable: true, role: 'the keytar solo'}}
  - {{id: encore_chorus, from: {{bar: 129, beat: 1}}, to: {{bar: 145, beat: 1}}, energy: 1.0, density: 0.95, loopable: true, role: 'the chorus in F# minor, everyone'}}
  - {{id: encore_home, from: {{bar: 145, beat: 1}}, to: {{bar: 149, beat: 1}}, energy: 0.95, density: 0.9, loopable: true, role: 'D, E, C# back to the riff'}}
  - {{id: outro, from: {{bar: 149, beat: 1}}, to: {{bar: {END_BAR}, beat: 1}}, energy: 0.85, density: 0.6, role: 'the band plays him off'}}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(progression)}]
instruments:
  - {{name: rhythm_l, group: rhythm_l, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: rhythm_r, group: rhythm_r, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: lead, group: lead, program: distortion_guitar, volume: 104, pan: 64, expression: 112, {GUITAR}}}
  - {{name: twin, group: twin, program: distortion_guitar, volume: 104, pan: 64, expression: 112, controls: {{111: 0, 114: 52, 116: 20}}, instrument_backend: {{kind: sfz, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {{fold_to_range: false}}}}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, mix_gain_db: 6.0, instrument_backend: {{kind: sfz, library_ref: bass.growly}}}}
  - {{name: keytar, group: keytar, program: lead_saw, volume: 100, pan: 64, expression: 104, modulation: 6}}
  - {{name: kick, group: kick, volume: 124, pan: 64, expression: 120, is_drum: true, mix_gain_db: 1.0, instrument_backend: {{kind: sfz, library_ref: drums.muldjord}}}}
  - {{name: kit, group: drums, volume: 124, pan: 64, expression: 120, is_drum: true, mix_gain_db: 1.0, instrument_backend: {{kind: sfz, library_ref: drums.muldjord}}}}
  - {{name: triangle, group: triangle, volume: 100, pan: 64, expression: 100, is_drum: true}}
parts:
{part("rhythm_l_part", "rhythm_l", rhythm_l)}
{part("rhythm_r_part", "rhythm_r", rhythm_r)}
{part("lead_part", "lead", lead)}
{part("twin_part", "twin", twin)}
{part("bass_part", "bass", bass)}
{part("keytar_part", "keytar", keytar)}
{part("kick_part", "kick", kick)}
{part("kit_part", "kit", kit)}
{part("triangle_part", "triangle", triangle)}
processing:
  groups:
    rhythm_l:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(pos=-0.6)}
    rhythm_r:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(pos=0.6)}
    lead:
      chain:
{HIGH_GAIN % {"pre": "12.0"}}
{LEAD_TAIL.format(gain=2.5, pos=-0.15)}
    twin:
      chain:
{HIGH_GAIN % {"pre": "12.0"}}
{LEAD_TAIL.format(gain=0.0, pos=0.3)}
    keytar:
      chain:
        - {{processor: highpass, cutoff_hz: 140}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 900, q: 0.8, db: 1.0}}
            - {{type: peak, hz: 3200, q: 1.0, db: -2.5}}
        - {{processor: lowpass, cutoff_hz: 7500}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 2.0, attack_ms: 8.0, release_ms: 90.0}}
        - processor: pedalboard
          effects:
            - {{effect: chorus, rate_hz: 0.6, depth: 0.2, mix: 0.25}}
            - {{effect: delay, delay_ms: 300, feedback: 0.22, mix: 0.16}}
        - {{processor: reverb, wet: 0.14, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: 5.0}}
        - {{processor: balance, position: 0.15}}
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
        - {{processor: gain, gain_db: -2.0}}
    kick:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 65, q: 1.0, db: 2.0}}
            - {{type: peak, hz: 400, q: 1.0, db: -3.0}}
            - {{type: peak, hz: 3500, q: 1.0, db: 1.5}}
        - {{processor: compressor, threshold_db: -16.0, ratio: 2.4, attack_ms: 12.0, release_ms: 80.0, makeup_db: 1.5}}
        - {{processor: gain, gain_db: -2.0}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 60}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 400, q: 1.0, db: -2.0}}
            - {{type: peak, hz: 3500, q: 1.0, db: 1.5}}
        - {{processor: lowpass, cutoff_hz: 12500}}
        - {{processor: compressor, threshold_db: -16.0, ratio: 2.4, attack_ms: 12.0, release_ms: 80.0, makeup_db: 1.5}}
        - {{processor: gain, gain_db: 1.0}}
    triangle:
      chain:
        - {{processor: highpass, cutoff_hz: 2000}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 2.0}}
        - {{processor: gain, gain_db: -1.0}}
        - {{processor: balance, position: 0.45}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 34}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 380, q: 0.8, db: -1.5}}
      - {{processor: compressor, threshold_db: -17.0, ratio: 3.0, attack_ms: 10.0, release_ms: 90.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: reverb, wet: 0.04, decay_seconds: 1.3}}
      - {{processor: stereo_width, amount: 0.06}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.92, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    stack: [bass, kick]
    drums: [drums]
    rhythm: [rhythm_l]
    guitar: [rhythm_r, lead, twin]
    keytar: [keytar]
    triangle: [triangle]
  sections:
    - {{id: intro, form: [intro]}}
    - {{id: fight, form: [riff, verse, climb, chorus, riff_again, duel, feedback, chorus_again, home], loop: true}}
    - {{id: encore, form: [encore_riff, solo, encore_chorus, encore_home], loop: true}}
    - {{id: outro, form: [outro]}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
