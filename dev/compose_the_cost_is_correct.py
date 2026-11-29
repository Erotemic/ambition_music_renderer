"""The Cost Is Correct: the game show in Hylbert's ballroom. Writes its MusicIR v3 score:

    python3 dev/compose_the_cost_is_correct.py scores/active/the_cost_is_correct.music.yaml

Jon, 2026-11-29: a song for the Monty Hall room that parodies a 1970s
television price-guessing show, "evokes price is right without actually
being the same music". It plays while the player plays Monty Carlo's three
doors, and leads into the night the car behind the door wins back.

So it is a parody of a sound, not of a tune: a bright brass section with
staccato stabs, a synth lead with the theme, disco octave bass, a clavinet,
four on the floor and open hats, a glockenspiel sparkling on the prize, a
ticking "think it over" vamp for the stay-or-switch, and a showcase that
leaps up a whole step and slides back down. Every melody is original;
nothing is taken from any show's music.

150 BPM, 4/4, B-flat major; the showcase in C. 72 bars, 1:55. Bars 65-72
and 1-8 are the same vamp, so the loop point sits inside it; the key change
and the thinking vamp are mid-loop.
  vamp         1-8    the band, no tune: come on in
  theme        9-24   the synth lead
  contestants 25-32   trumpets call, trombones answer
  thinking    33-40   the clock ticks: stay or switch?
  showcase    41-56   the theme a step up, trumpets under it
  turnaround  57-64   Ab, Bb, C, then down the slide to F7
  vamp2       65-72   the vamp, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 150
BAR = F(4)
OUT = Path(sys.argv[1])
rng = random.Random(1972)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, SIDE, HAT, PEDAL_HAT, OPEN_HAT, CRASH, RIDE, TOM_LO, TOM_HI = 36, 38, 37, 42, 44, 46, 49, 51, 45, 48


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


FORM = [("vamp", 1, 9), ("theme", 9, 25), ("contestants", 25, 33), ("thinking", 33, 41), ("showcase", 41, 57),
        ("turnaround", 57, 65), ("vamp2", 65, 73)]
END_BAR = 73
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
VAMP = ["Bb", "Eb", "Bb", "F7"] * 2
THEME = ["Bb", "Gm", "Cm7", "F7", "Bb", "Gm", "Eb", "F7", "Bb", "Bb7", "Eb", "Ebm", "Bb", "G7", "Cm7", "F7"]
CONTESTANTS = ["Eb", "Eb", "Bb", "Bb", "C7", "C7", "F7", "F7"]
THINKING = ["Gm", "Gm", "Eb", "Eb", "Cm", "Ab", "D7", "G7"]
SHOWCASE = ["C", "Am", "Dm7", "G7", "C", "Am", "F", "G7", "C", "C7", "F", "Fm", "C", "A7", "Dm7", "G7"]
TURNAROUND = ["Ab", "Bb", "C", "C", "Gm7", "C7", "F7", "F7"]
PROG = VAMP + THEME + CONTESTANTS + THINKING + SHOWCASE + TURNAROUND + VAMP
assert len(PROG) == END_BAR - 1
CHORD = {"Bb": ["Bb", "D", "F"], "Eb": ["Eb", "G", "Bb"], "F7": ["F", "A", "C", "Eb"], "Gm": ["G", "Bb", "D"],
         "Cm7": ["C", "Eb", "G", "Bb"], "Bb7": ["Bb", "D", "F", "Ab"], "Ebm": ["Eb", "Gb", "Bb"],
         "G7": ["G", "B", "D", "F"], "C7": ["C", "E", "G", "Bb"], "Cm": ["C", "Eb", "G"], "Ab": ["Ab", "C", "Eb"],
         "D7": ["D", "F#", "A", "C"], "C": ["C", "E", "G"], "Am": ["A", "C", "E"], "Dm7": ["D", "F", "A", "C"],
         "F": ["F", "A", "C"], "Fm": ["F", "Ab", "C"], "A7": ["A", "C#", "E", "G"], "Gm7": ["G", "Bb", "D", "F"]}


def chord_at(at: F) -> str:
    return PROG[min(int(at // BAR), END_BAR - 2)]


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


# ---- The tunes: (beat in the bar, length in beats, note) -----------------------------------------------
#: The theme: two notes struck on the fifth, a jump to the top of the
#: chord and a step back; then the same shape climbing on each chord, and a
#: second half that hammers one note three times and leaps.
THEME_TUNE = [
    [(0, 0.5, "F5"), (0.5, 0.5, "F5"), (1, 0.5, "Bb5"), (1.5, 1, "D6"), (2.5, 0.5, "C6"), (3, 1, "Bb5")],
    [(0, 0.5, "G5"), (0.5, 0.5, "A5"), (1, 0.5, "Bb5"), (1.5, 0.5, "D6"), (2, 2, "G6")],
    [(0, 0.75, "Eb6"), (0.75, 0.75, "D6"), (1.5, 0.5, "C6"), (2, 1, "G5"), (3, 1, "Bb5")],
    [(0, 1, "A5"), (1, 0.5, "C6"), (1.5, 0.5, "Eb6"), (2, 2, "F6")],
    [(0, 0.5, "F5"), (0.5, 0.5, "F5"), (1, 0.5, "Bb5"), (1.5, 1, "D6"), (2.5, 0.5, "C6"), (3, 1, "Bb5")],
    [(0, 0.5, "D6"), (0.5, 0.5, "C6"), (1, 0.5, "Bb5"), (1.5, 0.5, "A5"), (2, 1, "G5"), (3, 1, "D5")],
    [(0, 1, "Eb5"), (1, 0.5, "G5"), (1.5, 0.5, "Bb5"), (2, 1, "Eb6"), (3, 0.5, "D6"), (3.5, 0.5, "Eb6")],
    [(0, 1.5, "F6"), (1.5, 0.5, "Eb6"), (2, 1, "C6"), (3, 1, "A5")],
    [(0, 0.5, "D6"), (0.5, 0.5, "D6"), (1, 0.5, "D6"), (1.5, 1.5, "F6"), (3, 1, "D6")],
    [(0, 0.5, "Ab5"), (0.5, 0.5, "Bb5"), (1, 0.5, "D6"), (1.5, 0.5, "F6"), (2, 2, "F6")],
    [(0, 0.5, "Eb6"), (0.5, 0.5, "Eb6"), (1, 0.5, "Eb6"), (1.5, 1.5, "G6"), (3, 1, "Eb6")],
    [(0, 0.5, "Gb5"), (0.5, 0.5, "Bb5"), (1, 0.5, "Eb6"), (1.5, 0.5, "Gb6"), (2, 1.5, "Db6"), (3.5, 0.5, "C6")],
    [(0, 1, "D6"), (1, 0.5, "Bb5"), (1.5, 0.5, "F5"), (2, 1, "D6"), (3, 1, "F6")],
    [(0, 1, "F6"), (1, 0.5, "D6"), (1.5, 0.5, "B5"), (2, 2, "G5")],
    [(0, 0.5, "C6"), (0.5, 0.5, "D6"), (1, 0.5, "Eb6"), (1.5, 0.5, "G6"), (2, 1, "F6"), (3, 1, "Eb6")],
    [(0, 1.5, "C6"), (1.5, 0.5, "A5"), (2, 0.5, "Bb5"), (2.5, 0.5, "A5"), (3, 1, "F5")],
]
#: The contestants: the trumpets call, the trombones answer the same figure
#: an octave and a sixth below, and both shout the last two bars.
CALL = [(0, "G5"), (0.5, "G5"), (1, "Bb5"), (1.5, "G5"), (2.5, "Eb5"), (3, "F5"), (3.5, "G5"), (4, "Bb5")]
ANSWER = [(0, "D4"), (0.5, "D4"), (1, "F4"), (1.5, "D4"), (2.5, "Bb3"), (3, "C4"), (3.5, "D4"), (4, "F4")]
CALL2 = [(0, "G5"), (0.5, "G5"), (1, "Bb5"), (1.5, "G5"), (2.5, "E5"), (3, "F5"), (3.5, "G5"), (4, "Bb5")]
SHOUT = [0, F(1), F(3, 2), F(5, 2), 3, 4, F(9, 2)]
#: Thinking it over: a sly line in quarters with a chromatic slip, ending on
#: the leading tone held under a drum roll.
THINK_TUNE = [
    [(0, 1.5, "D5"), (1.5, 0.5, "Eb5"), (2, 1, "D5"), (3, 1, "A4")],
    [(0, 1.5, "Bb4"), (1.5, 0.5, "C5"), (2, 2, "D5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "F5"), (2, 1, "Eb5"), (3, 1, "Bb4")],
    [(0, 1.5, "C5"), (1.5, 0.5, "D5"), (2, 2, "Eb5")],
    [(0, 1, "G5"), (1, 0.5, "F#5"), (1.5, 0.5, "G5"), (2, 1, "Eb5"), (3, 1, "C5")],
    [(0, 1, "Eb5"), (1, 1, "F5"), (2, 1, "Ab5"), (3, 1, "C6")],
    [(0, 1, "F#5"), (1, 1, "A5"), (2, 1, "C6"), (3, 1, "D6")],
    [(0, 3.5, "B5")],
]
TURN_TUNE = [
    [(0, 2, "C6"), (2, 2, "Eb6")],
    [(0, 2, "D6"), (2, 2, "F6")],
    [(0, 0.5, "C6"), (0.5, 0.5, "E6"), (1, 0.5, "G6"), (1.5, 2.5, "E6")],
    [],
    [(0, 0.5, "F6"), (0.5, 0.5, "D6"), (1, 0.5, "Bb5"), (1.5, 0.5, "G5"), (2, 2, "F5")],
    [(0, 0.5, "E5"), (0.5, 0.5, "G5"), (1, 0.5, "Bb5"), (1.5, 0.5, "C6"), (2, 2, "E6")],
    [(0, 1, "F6"), (1, 1, "Eb6"), (2, 1, "C6"), (3, 1, "A5")],
    [],
]

lead = Clip(0.003, 3, midi("A4"), midi("A6"))
trumpets = Clip(0.002, 3, midi("F#3"), midi("C6"))
bones = Clip(0.002, 3, midi("E2"), midi("F4"))
brass_sus = Clip(0.003, 3, midi("E3"), midi("C6"))
bones_sus = Clip(0.003, 3, midi("E2"), midi("F4"))
clav = Clip(0.003, 4, midi("C4"), midi("C6"))
rhodes = Clip(0.004, 3, midi("E3"), midi("E5"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
glock = Clip(0.0, 3, midi("C5"), midi("C7"))
kit = Clip(0.002, 4)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


play(THEME_TUNE, 9, lead, 92)
play(THINK_TUNE, 33, lead, 78)
play(THEME_TUNE, 41, lead, 98, shift=2)
play(TURN_TUNE, 57, lead, 100)
# The showcase's trumpets sing the theme an octave under the lead.
play(THEME_TUNE, 41, brass_sus, 84, shift=2 - 12)


def sounding(clips, at: F, dur: F) -> set[int]:
    return {p % 12 for clip in clips for t, d, ps, _ in clip.events if t < at + dur and at < t + d for p in ps}


def clear_of_tune(pitches: list[int], at: F, dur: F, clips=(lead,)) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = sounding(clips, at, dur)
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


def stab(clip: Clip, at: F, dur: F, chord: str, low: str, high: str, vel: int, count: int = 3):
    """A brass chord clear of the lead; a stab also drops a tone a tritone
    from it, unless the chord holds that tritone itself (a dominant)."""
    voicing = clear_of_tune(tones(chord, low, high)[-count:], at, dur)
    own = {NOTE[n] for n in CHORD[chord]}
    tune = sounding((lead,), at, dur)
    voicing = [p for p in voicing if not any((p - q) % 12 == 6 and q not in own for q in tune)]
    if voicing:
        clip.note(at, dur, voicing, vel)


# ---- The contestants: call, answer, call, both shout ---------------------------------------------------
for first, figure, clip in ((25, CALL, trumpets), (27, ANSWER, bones), (29, CALL2, trumpets)):
    for pos, name in figure:
        clip.note(T(first) + F(pos), F(1, 3) if pos < 4 else F(1, 2), name, 96 if pos in (0, 4) else 88)
for n in (31, 32):
    for pos in SHOUT if n == 31 else SHOUT[:3]:
        at = T(n) + F(pos)
        stab(trumpets, at, F(1, 3), PROG[n - 1], "Bb4", "Bb5", 100 if pos == 0 else 92)
        stab(bones, at, F(1, 3), PROG[n - 1], "F3", "F4", 98 if pos == 0 else 90)
# The glockenspiel answers each call.
for n in (26, 28, 30):
    for k, pitch in enumerate(tones(PROG[n - 1], "Bb5", "Bb6")[:4]):
        glock.note(T(n) + 2 + F(k, 2), F(1, 2), pitch, 70 + 3 * k)

# ---- Brass stabs: the vamps and the theme punctuated; the showcase on every bar end ------------------------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    if section in ("vamp", "vamp2"):
        if n % 4 == 0:
            for pos in (F(3, 2), F(7, 2)):
                stab(trumpets, t + pos, F(1, 3), chord, "Bb4", "Bb5", 92)
                stab(bones, t + pos, F(1, 3), chord, "F3", "F4", 90)
        if n % 2 == 1:
            stab(trumpets, t + F(7, 2), F(1, 3), chord, "Bb4", "Bb5", 84)
    elif section in ("theme", "showcase"):
        if n % 4 == 0:
            for pos in (F(5, 2), 3, F(7, 2)):
                stab(trumpets, t + pos, F(1, 3), chord, "Bb4", "C6", 94)
                stab(bones, t + pos, F(1, 3), chord, "F3", "F4", 92)
        elif section == "showcase":
            stab(bones, t + F(3, 2), F(1, 3), chord, "F3", "F4", 84)

# ---- The thinking vamp's swell, and the turnaround's big chords and slide --------------------------------
for k in range(8):
    vel = 60 + 6 * k
    stab(brass_sus, T(40) + F(k, 2), F(1, 2), "G7", "G4", "F5", vel, 3)
    stab(bones_sus, T(40) + F(k, 2), F(1, 2), "G7", "G2", "D4", vel, 2)
for n, (pos, dur) in zip((57, 58), ((0, F(7, 2)), (0, F(7, 2)))):
    stab(brass_sus, T(n) + pos, dur, PROG[n - 1], "C4", "C5", 96)
    stab(bones_sus, T(n) + pos, dur, PROG[n - 1], "Ab2", "Eb4", 94, 3)
for pos in (0, F(3, 2), F(5, 2), 3):
    stab(trumpets, T(60) + pos, F(1, 3), "C", "C5", "C6", 102)
    stab(bones, T(60) + pos, F(1, 3), "C", "G3", "E4", 100)
#: The slide: the trombones down from F4 by half steps to the F7 below.
for k, name in enumerate(["F4", "E4", "Eb4", "D4", "Db4", "C4", "B3", "Bb3", "A3", "Ab3", "G3", "Gb3", "F3"]):
    bones_sus.note(T(64) + F(k, 4), F(1, 4), name, 90 + k)
stab(trumpets, T(64) + 3 + F(1, 4), F(1, 2), "F7", "A4", "Eb5", 104)

# ---- Clavinet: sixteenth funk in the vamps, the theme and the showcase ------------------------------------
CLAV = [F(1, 2), F(3, 4), F(3, 2), F(5, 2), F(11, 4), F(7, 2)]
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    if section in ("vamp", "vamp2", "theme", "showcase", "contestants"):
        for pos in CLAV:
            voicing = clear_of_tune(tones(chord, "D4", "Bb4")[-3:], t + pos, F(1, 8), clips=(lead, trumpets))
            if voicing:
                clav.note(t + pos, F(1, 8), voicing, 72 + (6 if pos in (F(1, 2), F(5, 2)) else 0))

# ---- Rhodes: the thinking vamp's chords --------------------------------------------------------------------
for n in range(33, 41):
    chord, t = PROG[n - 1], T(n)
    voicing = clear_of_tune(tones(chord, "F3", "D4")[:4], t, BAR)
    if voicing:
        rhodes.note(t, BAR * F(9, 10), voicing, 64)

# ---- Glockenspiel: a sparkle every other vamp bar and on the showcase's downbeats -------------------------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    if section in ("vamp", "vamp2") and n % 2 == 1:
        top = tones(chord, "Bb5", "Bb6")
        for k, pitch in enumerate(top[:3]):
            at = t + 2 + F(k, 2)
            if clear_of_tune([pitch], at, F(1, 2)):
                glock.note(at, F(1, 2), pitch, 68 + 4 * k)
    elif section == "showcase" and n % 2 == 1:
        top = tones(chord, "C6", "C7")[-1]
        if clear_of_tune([top], t, F(1)):
            glock.note(t, F(1), top, 74)

# ---- Bass: disco octaves; quarter staccato under the thinking; held roots in the turnaround's big bars ----
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    r = root(chord)
    if section == "thinking":
        for b in range(4):
            bass.note(t + b, F(2, 5), r if b % 2 == 0 else r + 7, 84)
        continue
    if section == "turnaround" and n in (57, 58):
        bass.note(t, F(7, 2), r, 100)
        continue
    for e in range(8):
        pitch = r + 12 if e % 2 == 1 else r
        bass.note(t + F(e, 2), F(2, 5), pitch, 98 if e in (0, 4) else 88)

# ---- Drums: four on the floor with open hats; the clock in the thinking vamp; fills into each section -----
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    if section == "thinking":
        for e in range(8):
            kit.note(t + F(e, 2), F(1, 4), SIDE if e % 2 == 0 else HAT, 70 if e % 2 == 0 else 58)
        if n == 40:
            for s in range(16):
                kit.note(t + F(s, 4), F(1, 4), SNARE, 50 + 3 * s)
        continue
    if section == "turnaround" and n in (57, 58):
        kit.note(t, F(2), CRASH, 108)
        kit.note(t, F(1, 2), KICK, 104)
        for s in range(12, 16):
            kit.note(t + F(s, 4), F(1, 4), TOM_HI if s < 14 else TOM_LO, 90)
        continue
    loud = 98 if section in ("showcase", "turnaround") else 92
    for b in range(4):
        kit.note(t + b, F(1, 2), KICK, loud)
    kit.note(t + 1, F(1, 2), SNARE, loud + 4)
    kit.note(t + 3, F(1, 2), SNARE, loud + 6)
    for e in range(8):
        if e % 2 == 1:
            kit.note(t + F(e, 2), F(1, 4), OPEN_HAT, loud - 26)
        else:
            kit.note(t + F(e, 2), F(1, 8), HAT, loud - 24)
    if n in (9, 25, 41, 59):
        kit.note(t, F(2), CRASH, loud + 6)
    if n in (8, 24, 32, 56, 64):
        for s in (12, 13, 14, 15):
            kit.note(t + F(s, 4), F(1, 4), SNARE, loud - 10 + 4 * (s - 12))

ALL = (lead, trumpets, bones, brass_sus, bones_sus, clav, rhodes, bass, glock, kit)
for clip in ALL:
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


GLOCK = ("instrument_backend: {kind: sfz, optional: false, sfz: '/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/"
         "sso-4.0/Sonatina Symphonic Orchestra/Percussion/Glockenspiel.sfz'}")
TRUMPET_CURVE = ("tuning_correction: {mode: curve, interpolation: linear, max_abs_cents: 50, points: {55: 0, 60: 10, 61: 10, "
                 "62: 10, 63: 6, 64: 8, 65: 9, 67: 4, 74: 7, 79: 0}}")
BONES_CURVE = "tuning_correction: {mode: curve, interpolation: linear, max_abs_cents: 50, points: {52: 0, 54: 21, 55: 0}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": -2.0, "stabs": 6.0, "brass": 0.0, "clav": -4.0, "rhodes": 0.0, "bass": 2.0, "glock": 6.0,
        "drums": 0.0}
ENERGY = {"vamp": 0.65, "theme": 0.75, "contestants": 0.75, "thinking": 0.4, "showcase": 0.9, "turnaround": 0.85,
          "vamp2": 0.65}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    reverb = f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + reverb
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: the_cost_is_correct
title: The Cost Is Correct
description: >-
  Monty Carlo's game show in Hylbert's ballroom: a parody of a 1970s
  television price-guessing show's sound, not its tune. Bright brass stabs,
  a synth lead with the theme, disco octave bass, clavinet, four on the
  floor, a glockenspiel on the prize, a ticking vamp to think over staying
  or switching, and a showcase a whole step up that slides back down.
  B-flat major, 150 BPM. Generated by dev/compose_the_cost_is_correct.py:
  edit that, not this file.
notes:
  - 'Jon 2026-11-29: the Monty Hall room''s song, "evokes price is right without actually being the same music. Its a parody."'
  - 'Form: vamp 1-8, theme 9-24, contestants 25-32, thinking 33-40, showcase 41-56 (in C), turnaround 57-64, vamp2 65-72; 65-72 and 1-8 are the same.'
  - 'Every melody is original; nothing is quoted from any show.'
seed: 1972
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
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: lead, program: lead_square, volume: 100, pan: 64, expression: 104, {surge("Luna/Leads/Genesis-y Lead")}}}
  - {{name: trumpets, group: stabs, program: trumpet, volume: 104, pan: 76, expression: 108, {TRUMPET_CURVE}, {sfz("orchestra.trumpets_staccato")}}}
  - {{name: bones, group: stabs, program: trombone, volume: 104, pan: 52, expression: 108, {BONES_CURVE}, {sfz("orchestra.trombones_staccato")}}}
  - {{name: brass_sus, group: brass, program: trumpet, volume: 104, pan: 70, expression: 108, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: bones_sus, group: brass, program: trombone, volume: 104, pan: 56, expression: 108, {sfz("orchestra.trombones_sustain")}}}
  - {{name: clav, group: clav, program: clavinet, volume: 100, pan: 42, expression: 104, {surge("Luna/Keys/Clavish")}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 100, pan: 60, expression: 104, {sfz("epiano.rhodes")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 86, expression: 100, {GLOCK}}}
  - {{name: kit, group: drums, is_drum: true, volume: 116, pan: 64, expression: 114, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("trumpets_part", "trumpets", trumpets)}
{part("bones_part", "bones", bones)}
{part("brass_sus_part", "brass_sus", brass_sus)}
{part("bones_sus_part", "bones_sus", bones_sus)}
{part("clav_part", "clav", clav)}
{part("rhodes_part", "rhodes", rhodes)}
{part("bass_part", "bass", bass)}
{part("glock_part", "glock", glock)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("lead", 200, 0.2, 1.6)}
{chain("stabs", 140, 0.16, 1.2)}
{chain("brass", 120, 0.22, 1.8)}
{chain("clav", 220, 0.12, 1.0)}
{chain("rhodes", 110, 0.2, 1.6)}
{chain("bass", 35, 0, 0)}
{chain("glock", 400, 0.3, 2.2)}
{chain("drums", 30, 0.12, 1.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 110.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.15}}
      - {{processor: loudness, target_lufs: -17.0, true_peak_db: -1.5}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [clav, rhodes, bass, drums, glock]
    tune: [lead, stabs, brass]
  sections:
    - {{id: show, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
