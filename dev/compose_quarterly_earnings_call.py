"""Quarterly Earnings Call: a company reads its numbers to the market.
Writes its MusicIR v3 score:

    python3 dev/compose_quarterly_earnings_call.py scores/active/quarterly_earnings_call.music.yaml

The joke is the call itself, played straight. It opens on hold music, a DX
electric piano tune over a string pad. A chime says someone joined, a
stock-ticker sequencer starts, and the hold tune becomes the CFO's lead over
a four-on-the-floor groove. "Guidance" turns to D minor and the tune walks
down a stair of chords, the line going down, spoken by a formant synth that
sounds like an analyst on a speakerphone. The Q&A trades the analyst's
rising questions with the CFO's falling answers, and the build lands in G
major, a whole step up, for "beat expectations": the same three-note motif
now climbs a stair of chords, the line going up. A chime leaves the call
and the hold music comes back, which is where the loop starts again.
Every melody is original. Every pitched voice and the kick and snare are
Surge XT factory patches.

118 BPM, 4/4, straight sixteenths. F major, G major for the drop. 64 bars,
about 2:10. Bar 64's C7 resolves to bar 1.
  hold          1-8   please hold: the tune on DX piano
  joining       9-12  the chime, the ticker, the kick arrives
  results      13-28  the tune on the lead, then the brass and the B tune
  guidance     29-36  D minor, the line goes down
  q_and_a      37-44  questions and answers, the snare build, D7
  beat_expect  45-60  G major, the line goes up, the tune in the new key
  close        61-64  the chime leaves, the hold music returns
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 118
OUT = Path(sys.argv[1])
rng = random.Random(10_000_000)  # a 10-Q

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
#: General MIDI drum notes, as the Muldjord kit maps them.
SIDE, HAT, PEDAL_HAT, OPEN_HAT, CRASH, RIDE = 37, 42, 44, 46, 49, 51
#: The JX-10 brass patch sounds an octave below the written note (measured
#: with an FFT of a held C4, 2026-11-28), so its parts are written up one.
BRASS_UP = 12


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
        self.cc: list[tuple[F, int]] = []

    def note(self, at, dur, pitches, vel, transpose: int = 0):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [(p if isinstance(p, int) else midi(p)) + transpose for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}"]
        if self.cc:
            # A phrase that starts where the last one ended takes that point.
            points = dict(self.cc)
            pts = ", ".join(f"[{{beats: {frac_beats(t)}}}, {v}]" for t, v in sorted(points.items()))
            lines += [f"{indent}  automation:",
                      f"{indent}    - {{id: {clip_id}_cc1, cc: 1, interpolation: linear, resolution: 1/16, points: [{pts}]}}"]
        lines.append(f"{indent}  events:")
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def frac_beats(beats) -> str:
    v = F(beats).limit_denominator(960)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def T(n: int) -> F:
    """The first beat of bar n, in beats."""
    return F((n - 1) * 4)


FORM = [("hold", 1, 9), ("joining", 9, 13), ("results", 13, 29), ("guidance", 29, 37),
        ("q_and_a", 37, 45), ("beat_expectations", 45, 61), ("close", 61, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

# ---- Harmony ------------------------------------------------------------------------------------------
#: Chord tones from the root up (pitch classes as names); the first is the bass.
CHORD = {
    "Fmaj7": ["F", "A", "C", "E"], "Dm9": ["D", "F", "A", "C", "E"], "Gm9": ["G", "Bb", "D", "F", "A"],
    "C9sus": ["C", "F", "G", "Bb", "D"], "A7": ["A", "C#", "E", "G"], "Dm7": ["D", "F", "A", "C"],
    "C7": ["C", "E", "G", "Bb"], "Bbmaj7": ["Bb", "D", "F", "A"], "C": ["C", "E", "G"],
    "Am7": ["A", "C", "E", "G"], "Gm7": ["G", "Bb", "D", "F"], "C7sus": ["C", "F", "G", "Bb"],
    "Dm": ["D", "F", "A"], "Bb": ["Bb", "D", "F"], "Gm": ["G", "Bb", "D"], "D": ["D", "F#", "A"],
    "D7": ["D", "F#", "A", "C"], "G": ["G", "B", "D"], "Am": ["A", "C", "E"], "Bm": ["B", "D", "F#"],
    "Gmaj7": ["G", "B", "D", "F#"], "Em9": ["E", "G", "B", "D", "F#"], "Am9": ["A", "C", "E", "G", "B"],
    "D9sus": ["D", "G", "A", "C", "E"], "B7": ["B", "D#", "F#", "A"], "Em7": ["E", "G", "B", "D"],
}
HOLD = ["Fmaj7", "Dm9", "Gm9", "C9sus", "Fmaj7", "A7", "Dm7", "C7"]
B_PROG = ["Bbmaj7", "C", "Am7", "Dm7", "Gm7", "Am7", "Bbmaj7", "C7sus"]
PROG = (HOLD                                                    # hold 1-8
        + ["Fmaj7", "Fmaj7", "Bbmaj7", "C7"]                    # joining 9-12
        + HOLD + B_PROG                                         # results 13-28
        + ["Dm", "C", "Bb", "A7", "Gm", "Dm", "Bb", "A7"]       # guidance 29-36
        + ["Bb", "C", "Am7", "Dm7", "Bb", "C", "D", "D7"]       # q_and_a 37-44
        + ["G", "Am", "Bm", "C", "Gmaj7", "Em9", "Am9", "D9sus",
           "Am", "Bm", "C", "D", "Gmaj7", "B7", "Em7", "D7"]    # beat_expectations 45-60
        + ["G", "C", "Gm7", "C7"])                              # close 61-64
assert len(PROG) == END_BAR - 1


def voicing(chord: str, low: str, count: int = 4) -> list[int]:
    """`count` chord tones (skipping the root when there are more), stacked upward from `low`."""
    tones = CHORD[chord]
    use = tones[1:] if len(tones) > count else tones
    floor = midi(low)
    out = []
    for p in use[:count]:
        pitch = 12 * (floor // 12) + NOTE[p]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


def root(chord: str, octave: int) -> int:
    return midi(f"{CHORD[chord][0]}{octave}")


# ---- The tunes ------------------------------------------------------------------------------------------
#: The hold tune, eight bars over HOLD, in (beat, length, note). F major.
THEME = [
    [(0, 1, "A4"), (1, 0.5, "C5"), (1.5, 1.5, "F5"), (3, 0.5, "E5"), (3.5, 0.5, "C5")],
    [(0, 1.5, "D5"), (1.5, 0.5, "E5"), (2, 0.5, "F5"), (2.5, 1.5, "A5")],
    [(0, 0.5, "G5"), (0.5, 0.5, "F5"), (1, 1, "D5"), (2, 0.5, "Bb4"), (2.5, 0.5, "C5"), (3, 1, "D5")],
    [(0, 2, "C5"), (2, 0.5, "Bb4"), (2.5, 0.5, "A4"), (3, 1, "G4")],
    [(0, 1, "A4"), (1, 0.5, "C5"), (1.5, 1.5, "F5"), (3, 0.5, "E5"), (3.5, 0.5, "C5")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "E5"), (2, 1, "G5"), (3, 1, "A5")],
    [(0, 1, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 1, "A4"), (3, 1, "D5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "D5"), (2, 1, "Bb4"), (3, 1, "G4")],
]
#: The results B tune over B_PROG: the CFO's victory lap.
B_TUNE = [
    [(0, 0.5, "D5"), (0.5, 0.5, "F5"), (1, 1, "A5"), (2, 0.5, "G5"), (2.5, 0.5, "F5"), (3, 1, "D5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "G5"), (2, 1.5, "C6"), (3.5, 0.5, "Bb5")],
    [(0, 1, "A5"), (1, 0.5, "G5"), (1.5, 0.5, "E5"), (2, 1, "C5"), (3, 0.5, "E5"), (3.5, 0.5, "G5")],
    [(0, 2, "F5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "A4")],
    [(0, 0.5, "Bb4"), (0.5, 0.5, "D5"), (1, 1, "F5"), (2, 0.5, "G5"), (2.5, 0.5, "F5"), (3, 1, "D5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "G5"), (2, 1, "A5"), (3, 1, "C6")],
    [(0, 1, "D6"), (1, 0.5, "C6"), (1.5, 0.5, "A5"), (2, 1, "F5"), (3, 1, "A5")],
    [(0, 2, "G5"), (2, 0.5, "F5"), (2.5, 0.5, "G5"), (3, 1, "Bb5")],
]
#: The motif of the whole cue: the tune's opening third, fifth, root, as one
#: rhythm. Guidance walks it down a chord a bar; the drop walks it up.
STAIR_RHYTHM = [(0, 0.75), (0.75, 0.75), (1.5, 1.5)]


def stair(chord: str, low: str) -> list[int]:
    """The motif's three notes on `chord`: its third, fifth, then root above, from `low` up."""
    third, fifth, base = CHORD[chord][1], CHORD[chord][2], CHORD[chord][0]
    out, floor = [], midi(low)
    for p in (third, fifth, base):
        pitch = 12 * (floor // 12) + NOTE[p]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


keys = Clip(0.004, 4)       # the DX piano: hold music, and the CFO's comping
pad = Clip(0.0, 2)
bass = Clip(0.002, 3)
#: A rounder, softer bass for hold music and guidance.
soft_bass = Clip(0.002, 3)
ticker = Clip(0.0, 3)
lead = Clip(0.003, 3)       # the CFO
analyst = Clip(0.003, 3)    # the analyst on speakerphone
brass = Clip(0.002, 3)
bell = Clip(0.0, 2)
kick = Clip(0.0, 2)
snare = Clip(0.002, 4)
kit = Clip(0.003, 5)


def play(tune, first_bar: int, clip: Clip, vel: int, transpose: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, length, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(length) * legato, name, vel + (6 if pos == 0 else 0), transpose)


# ---- Hold music, and its return -------------------------------------------------------------------------
play(THEME, 1, keys, 78)
for n in list(range(1, 13)) + [62, 63, 64]:
    chord, t = PROG[n - 1], T(n)
    # A light bossa comp under the tune: the chord on 1 and on the "and" of 2.
    keys.note(t, F(3, 2), voicing(chord, "E3", 4), 56)
    keys.note(t + F(5, 2), F(1), voicing(chord, "E3", 4), 50)
    pad.note(t, F(4), voicing(chord, "A3", 3), 64)
    if n < 11 or n >= 62:
        soft_bass.note(t, F(3, 2), root(chord, 2), 70)
        soft_bass.note(t + 2, F(3, 2), midi(f"{CHORD[chord][2]}2"), 64)
# The close sings the tune's last phrases back into bar 1.
play([THEME[2], THEME[7]], 63, keys, 76)

# ---- Joining: the chime, the ticker ---------------------------------------------------------------------
bell.note(T(9), F(1, 4), "C6", 84)
bell.note(T(9) + F(1, 2), F(3, 2), "F6", 90)
# Leaving the call: the same chime, falling.
bell.note(T(62), F(1, 4), "F6", 84)
bell.note(T(62) + F(1, 2), F(3, 2), "C6", 88)


def ticker_bar(n: int, vel: int, stutter: bool = False):
    """Sixteenths up and down the chord, accented on the beat, like a scrolling price."""
    chord = PROG[n - 1]
    tones = voicing(chord, "F4", 4)
    cycle = tones + [tones[0] + 12] + tones[::-1][1:3]
    for k in range(16):
        if stutter and (k >= 8 or k % 4 == 3):
            continue
        accent = 12 if k % 4 == 0 else (4 if k % 2 == 0 else 0)
        ticker.note(T(n) + F(k, 4), F(1, 5), cycle[k % len(cycle)], vel + accent)


for n in range(9, 13):
    ticker_bar(n, 54 + 4 * (n - 9))
for n in range(13, 29):
    ticker_bar(n, 66)
for n in range(29, 37):
    ticker_bar(n, 58, stutter=True)
for n in range(37, 45):
    ticker_bar(n, 60 + (n - 37))
for n in range(45, 61):
    ticker_bar(n, 70)

# ---- The groove: bass, drums, brass ---------------------------------------------------------------------
#: A straight funk bass on the sixteenth grid, in (beat, length, which): R root,
#: O root an octave up, F the fifth, A a chromatic approach into the next bar.
GROOVE = [(0, 0.5, "R"), (0.75, 0.25, "O"), (1.5, 0.5, "R"), (2, 0.5, "R"), (2.75, 0.25, "F"), (3.5, 0.25, "O"), (3.75, 0.25, "A")]


def bass_bar(n: int, vel: int):
    chord, nxt = PROG[n - 1], PROG[n % (END_BAR - 1)]
    r = root(chord, 2)
    if r > midi("A2"):
        r -= 12
    target = root(nxt, 2)
    if target > midi("A2"):
        target -= 12
    for pos, length, which in GROOVE:
        pitch = {"R": r, "O": r + 12, "F": r + 7}.get(which)
        if which == "A":
            pitch = target - 1 if target - 1 != r else target + 1
        bass.note(T(n) + F(pos), F(length), pitch, vel + (8 if pos == 0 else 0))


for n in range(11, 13):
    bass_bar(n, 74)
for n in range(13, 29):
    bass_bar(n, 84)
for n in range(29, 37):
    # Guidance: the floor gives way to long notes.
    chord = PROG[n - 1]
    r = root(chord, 2) - (12 if root(chord, 2) > midi("A2") else 0)
    soft_bass.note(T(n), F(15, 4), r, 76)
for n in range(37, 45):
    bass_bar(n, 80)
for n in range(45, 61):
    bass_bar(n, 90)
bass.note(T(61), F(2), root("G", 1) + 12, 96)


def drums_bar(n: int, level: int, *, kick_on=True, half=False, snare_on=True, open_hats=True):
    t = T(n)
    if kick_on:
        for b in ((0, 2) if half else range(4)):
            kick.note(t + b, F(1, 2), 36, level + 18)
    if snare_on:
        snare.note(t + 1, F(1, 4), 38, level + 8)
        snare.note(t + 3, F(1, 4), 38, level + 12)
    for k in range(16):
        if open_hats and k % 4 == 2:
            kit.note(t + F(k, 4), F(1, 4), OPEN_HAT, level - 4)
        elif k % 2 == 0:
            kit.note(t + F(k, 4), F(1, 8), HAT, level - 2)
        else:
            kit.note(t + F(k, 4), F(1, 8), HAT, level - 18)


for n in range(1, 13):
    t = T(n)
    # Hold music: side stick and a soft hat, as from a lobby speaker.
    for b in range(8):
        kit.note(t + F(b, 2), F(1, 8), HAT, 40 if b % 2 else 48)
    kit.note(t + F(3, 2), F(1, 8), SIDE, 50)
    kit.note(t + 3, F(1, 8), SIDE, 54)
    if n >= 11:
        for b in range(4):
            kick.note(t + b, F(1, 2), 36, 76 + 6 * (n - 11))
for k in range(16):
    snare.note(T(12) + F(k, 4), F(1, 8), 38, 46 + 3 * k)
for n in range(62, 65):
    t = T(n)
    for b in range(8):
        kit.note(t + F(b, 2), F(1, 8), HAT, 40 if b % 2 else 48)
    kit.note(t + F(3, 2), F(1, 8), SIDE, 50)
    kit.note(t + 3, F(1, 8), SIDE, 54)

for n in range(13, 29):
    drums_bar(n, 80)
for n in (13, 21):
    kit.note(T(n), F(2), CRASH, 96)
for n in range(29, 37):
    drums_bar(n, 64, kick_on=False, snare_on=False, open_hats=False)
kick.note(T(36), F(1, 2), 36, 90)
for n in range(37, 45):
    drums_bar(n, 76, half=n < 41, snare_on=n < 41)
# The build: snare eighths, then sixteenths, louder to the end; beat 4 of bar 44 is silent.
for k in range(16):
    snare.note(T(41) + F(k, 2), F(1, 8), 38, 60 + k)
for k in range(28):
    snare.note(T(43) + F(k, 4), F(1, 8), 38, 70 + k)
kick.events = [e for e in kick.events if not (T(44) + 3 <= e[0] < T(45))]
kit.events = [e for e in kit.events if not (T(44) + 3 <= e[0] < T(45))]
for n in range(45, 61):
    drums_bar(n, 86)
for n in (45, 49, 53, 57):
    kit.note(T(n), F(2), CRASH, 104)
kick.note(T(61), F(1, 2), 36, 108)
kit.note(T(61), F(3), CRASH, 104)


def brass_hit(at, chord: str, vel: int, length=F(1, 4)):
    brass.note(at, length, voicing(chord, "F4", 3), vel, BRASS_UP)


for n in range(13, 21):
    # Under the tune, the brass only anticipates the next chord.
    if n < 20:
        brass_hit(T(n) + F(7, 2), PROG[n], 76)
for n in range(21, 29):
    chord = PROG[n - 1]
    brass_hit(T(n), chord, 90)
    brass_hit(T(n) + F(1, 2), chord, 80)
    brass_hit(T(n) + F(3, 2), chord, 86, F(1, 2))
for n in range(45, 61):
    chord = PROG[n - 1]
    brass_hit(T(n), chord, 94)
    brass_hit(T(n) + F(3, 2), chord, 86)
    # Anticipate only out of the tune's bars: in the stair bars the lead's pickup owns beat 4.
    if n % 2 == 0 and not (45 <= n <= 48 or 53 <= n <= 56):
        brass_hit(T(n) + F(7, 2), PROG[n], 88)
brass_hit(T(61), "G", 100, F(2))

# The register drawer: two quick high notes, the second left to ring.
for n in (20, 24, 48, 56):
    t = T(n) + F(7, 2)
    hi = 2 if n >= 45 else 0
    bell.note(t, F(1, 8), midi("C7") + hi, 86)
    bell.note(t + F(1, 4), F(1), midi("G7") + hi, 94)

# ---- The pad under the band -----------------------------------------------------------------------------
# Not in the drop: there the keys double the lead an octave down, in the pad's register.
for n in list(range(13, 45)) + [61]:
    pad.note(T(n), F(4) if n < 61 else F(3), voicing(PROG[n - 1], "A3", 3), 56 if SECTION[n] != "guidance" else 70)

# ---- The CFO and the analyst ----------------------------------------------------------------------------
play(THEME, 13, lead, 90)
play(B_TUNE, 21, lead, 94)
# The CFO's piano keeps comping through results.
for n in range(13, 29):
    keys.note(T(n) + F(1, 2), F(1, 2), voicing(PROG[n - 1], "E4", 3), 58)
    keys.note(T(n) + F(5, 2), F(1, 2), voicing(PROG[n - 1], "E4", 3), 54)


def analyst_says(at, notes, vel, length=None):
    """A phrase on the formant lead; the mod wheel opens its vowel across the phrase."""
    end = at
    for pos, dur, name in notes:
        analyst.note(at + F(pos), F(dur) * F(9, 10) if length is None else length, name, vel)
        end = max(end, at + F(pos) + F(dur))
    analyst.cc += [(at, 10), (end, 110), (end + F(1, 4), 10)]


# Guidance: the line goes down, a chord a bar.
for n in range(29, 37):
    chord = PROG[n - 1]
    notes = [(pos, dur, p) for (pos, dur), p in zip(STAIR_RHYTHM, stair(chord, "C4"))]
    if n == 36:
        notes = [(0, 1, "C#5"), (1, 1, "E5"), (2, 2, "A4")]
    analyst_says(T(n), notes, 92)
    # The CFO's piano answers each step with the chord, a little too cheerfully.
    keys.note(T(n) + 3, F(1, 2), voicing(chord, "E4", 3), 60)

# Q&A: the analyst asks (rising), the CFO answers (falling).
QUESTIONS = {
    37: [(0, 0.5, "D4"), (0.5, 0.5, "F4"), (1, 0.5, "Bb4"), (1.5, 1, "C5")],
    39: [(0, 0.5, "C4"), (0.5, 0.5, "E4"), (1, 0.5, "A4"), (1.5, 1, "C5")],
    41: [(0, 0.5, "D4"), (0.5, 0.5, "F4"), (1, 0.5, "Bb4"), (1.5, 1, "D5")],
}
ANSWERS = {
    38: [(0, 0.5, "G5"), (0.5, 0.5, "E5"), (1, 1, "C5"), (2, 0.5, "D5"), (2.5, 0.5, "E5"), (3, 1, "C5")],
    40: [(0, 0.5, "A5"), (0.5, 0.5, "F5"), (1, 1, "D5"), (2, 0.5, "E5"), (2.5, 0.5, "F5"), (3, 1, "A5")],
    42: [(0, 0.5, "C6"), (0.5, 0.5, "G5"), (1, 1, "E5"), (2, 0.5, "F5"), (2.5, 0.5, "G5"), (3, 1, "E5")],
}
for n, notes in QUESTIONS.items():
    analyst_says(T(n), notes, 94)
for n, notes in ANSWERS.items():
    for pos, dur, name in notes:
        lead.note(T(n) + F(pos), F(dur) * F(9, 10), name, 92)
# Bar 43 they finally agree, in thirds; bar 44 the CFO runs up into the new key.
for pos, dur, hi, lo in ((0, 1, "F#5", "D5"), (1, 1, "A5", "F#5"), (2, 1.5, "D6", "A5"), (3.5, 0.5, "C6", "A5")):
    lead.note(T(43) + F(pos), F(dur) * F(9, 10), hi, 96)
    analyst.note(T(43) + F(pos), F(dur) * F(9, 10), lo, 92)
analyst.cc += [(T(43), 60), (T(44), 110), (T(44) + F(1, 4), 10)]
for k, name in enumerate(["A4", "C5", "D5", "F#5", "A5", "C6"]):
    lead.note(T(44) + F(k, 2), F(9, 20), name, 92 + 2 * k)

# Beat expectations: the line goes up, then the tune a whole step up.
for first, chords_from in ((45, 45), (53, 53)):
    for k in range(4):
        n = first + k
        chord = PROG[n - 1]
        ps = stair(chord, "B4" if first == 45 else "C5")
        for (pos, dur), p in zip(STAIR_RHYTHM, ps):
            lead.note(T(n) + F(pos), F(dur) * F(9, 10), p, 100)
            keys.note(T(n) + F(pos), F(dur) * F(9, 10), p - 12, 74)
        # A pickup that restates the fifth and the root before the next step up.
        lead.note(T(n) + 3, F(9, 20), ps[1], 92)
        lead.note(T(n) + F(7, 2), F(9, 20), ps[2], 94)
play(THEME[:4], 49, lead, 100, transpose=2)
play(THEME[:4], 49, keys, 72, transpose=-10)
play(THEME[4:], 57, lead, 100, transpose=2)
play(THEME[4:], 57, keys, 72, transpose=-10)
lead.note(T(61), F(3), "G5", 104)
lead.note(T(61), F(3), "D5", 96)

# Nothing may ring past the end of the loop.
for clip in (keys, pad, bass, soft_bass, ticker, lead, analyst, brass, bell, kick, snare, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
analyst.cc = [(t, v) for t, v in analyst.cc if t <= T(END_BAR)]
analyst.cc.insert(0, (F(0), 10))


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, library_ref: {ref}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"keys": 0.0, "pad": -6.0, "bass": 0.5, "soft_bass": -4.0, "ticker": 0.0, "lead": 1.0, "analyst": -1.0,
        "brass": 2.0, "bell": 0.0, "kick": -1.0, "snare": 6.0, "kit": 12.0}
#: Stereo balance after a group's processing. The Muldjord hats sit 6 dB left.
BALANCE = {"kit": 0.65}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: {d}, loopable: true, role: '{role}'}}"
    for (name, a, b), e, d, role in zip(FORM, (0.3, 0.45, 0.75, 0.5, 0.7, 1.0, 0.35), (0.35, 0.5, 0.8, 0.45, 0.7, 1.0, 0.35), (
        "please hold", "someone joined the call", "the numbers, and the victory lap", "guidance: the line goes down",
        "questions and answers", "beat expectations: the line goes up", "the call ends, the hold music returns")))


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + (f"        - {{processor: balance, position: {BALANCE[group]}}}\n" if group in BALANCE else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: quarterly_earnings_call
title: Quarterly Earnings Call
description: >-
  A company reads its numbers to the market. Hold music on a DX piano becomes
  the CFO's lead over a four-on-the-floor groove and a stock-ticker
  sequencer; guidance walks the motif down a stair of D minor chords on a
  speakerphone formant synth; the Q&A trades rising questions with falling
  answers, and the drop beats expectations a whole step up, the same motif
  climbing. The hold music returns to loop. Surge XT throughout.
  F major / G major, 118 BPM. Generated by dev/compose_quarterly_earnings_call.py:
  edit that, not this file.
notes:
  - 'Form: hold 1-8, joining 9-12, results 13-28, guidance 29-36, q_and_a 37-44, beat_expectations 45-60, close 61-64; bar 64 C7 resolves to bar 1.'
  - 'Every melody here is original. The previous swung-funk version is scores/archive/quarterly_earnings_call_v1.music.yaml.'
  - 'Brass (JX-10 Double Brass) sounds an octave below the written note; its part is written up an octave.'
seed: 10000000
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: F major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: keys, group: keys, program: electric_piano_2, volume: 100, pan: 52, expression: 104, {surge("Keys/DX EP")}}}
  - {{name: pad, group: pad, program: pad_warm, volume: 88, pan: 64, expression: 96, {surge("Luna/Strings/Somewhat Rather Silky")}}}
  - {{name: bass, group: bass, program: synth_bass_1, volume: 104, pan: 64, expression: 108, {surge("Luna/Basses/Chonky Analog Bass 2")}}}
  - {{name: soft_bass, group: soft_bass, program: synth_bass_1, volume: 104, pan: 64, expression: 108, {surge("Luna/Basses/Wide Bass")}}}
  - {{name: ticker, group: ticker, program: fx_crystal, volume: 96, pan: 78, expression: 100, {surge("Luna/Plucks/Pulse String")}}}
  - {{name: lead, group: lead, program: lead_saw, volume: 104, pan: 60, expression: 108, {surge("Luna/Leads/Genesis-y Lead")}}}
  - {{name: analyst, group: analyst, program: lead_voice, volume: 100, pan: 46, expression: 104, {surge("Leads/Talky 1 MW")}}}
  - {{name: brass, group: brass, program: synth_brass_1, volume: 100, pan: 70, expression: 104, {surge("Brass/JX-10 Double Brass")}}}
  - {{name: bell, group: bell, program: tubular_bells, volume: 96, pan: 84, expression: 100, {surge("Plucks/Bell 2")}}}
  - {{name: kick, group: kick, program: synth_drum, volume: 110, pan: 64, expression: 110, {surge("Percussion/Kick 909ish")}}}
  - {{name: snare, group: snare, program: synth_drum, volume: 104, pan: 62, expression: 106, {surge("Percussion/Snare Tight")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 108, {sfz("drums.muldjord")}}}
parts:
{part("keys_part", "keys", keys)}
{part("pad_part", "pad", pad)}
{part("bass_part", "bass", bass)}
{part("soft_bass_part", "soft_bass", soft_bass)}
{part("ticker_part", "ticker", ticker)}
{part("lead_part", "lead", lead)}
{part("analyst_part", "analyst", analyst)}
{part("brass_part", "brass", brass)}
{part("bell_part", "bell", bell)}
{part("kick_part", "kick", kick)}
{part("snare_part", "snare", snare)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("keys", 120, 0.16, 1.4)}
{chain("pad", 140, 0.22, 2.0)}
{chain("bass", 40, 0, 0)}
{chain("soft_bass", 40, 0, 0)}
{chain("ticker", 300, 0.12, 0.9)}
{chain("lead", 150, 0.14, 1.2)}
{chain("analyst", 180, 0.12, 1.0)}
{chain("brass", 140, 0.12, 1.1)}
{chain("bell", 400, 0.24, 1.8)}
{chain("kick", 30, 0, 0)}
{chain("snare", 120, 0.10, 0.8)}
{chain("kit", 250, 0.08, 0.8)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      # -3 dB peak puts the cue near its Capital neighbours (about -17 LUFS) instead of 3 dB over the library median.
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [keys, pad, bass, soft_bass, kick, snare, kit]
    tune: [lead, analyst, brass, bell]
    market: [ticker]
  sections:
    - {{id: song, form: [hold, joining, results, guidance, q_and_a, beat_expectations, close], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
