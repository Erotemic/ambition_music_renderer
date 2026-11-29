"""Broken Transmitter: a radio cue. Writes its MusicIR v3 score:

    python3 dev/compose_broken_transmitter.py scores/active/broken_transmitter.music.yaml

Jon, 2026-11-29: "Broken Transmitter needs a complete rework." The folk
song it replaces (v2, archived) is gone; nothing of it is kept but the name.

A transmitter that keeps calling, and keeps failing. New wave at 132: picked
eighth-note bass, a kit with a big snare, a string pad, a chorused clean
guitar singing the verse and a supersaw lead with the chorus. The hook is
the radio call CQ ("calling any station") keyed in Morse on a square-wave
beep, dah dit dah dit, dah dah dit dah: two bars, eighths for dits and
quarters for dahs, the pitches walking the chord. The chorus sings the same
rhythm. Mid-loop the set breaks: the band cuts out for two beats, the bass
and kick stick on one sixteenth, the beep sends QRM ("I am being
interfered with") on one flat tone, climbs looking for the frequency, and
the drums build the band back. Every melody is original.

132 BPM, 4/4, B minor. 72 bars, 2:11. Bars 65-72 and 1-8 are the same, so
the loop point sits inside the steady signal; the fault is mid-loop.
  signal    1-8    beep, bass, kit, pad
  verse     9-24   the guitar
  chorus   25-32   the supersaw, the CQ rhythm sung
  fault    33-40   the transmitter breaks and comes back
  verse2   41-48   the guitar
  chorus2  49-56   the supersaw with a harmony
  bridge   57-64   long lead notes, guitar arpeggios, half time
  signal2  65-72   the signal, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 132
BAR = F(4)
OUT = Path(sys.argv[1])
rng = random.Random(1912)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10,
        "Bb": 10, "B": 11}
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


FORM = [("signal", 1, 9), ("verse", 9, 25), ("chorus", 25, 33), ("fault", 33, 41), ("verse2", 41, 49),
        ("chorus2", 49, 57), ("bridge", 57, 65), ("signal2", 65, 73)]
END_BAR = 73
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
SIGNAL = ["Bm", "Bm", "G", "G", "D", "D", "A", "A"]
VERSE = ["Bm", "G", "D", "A", "Bm", "G", "D", "A", "Em", "G", "D", "A", "Em", "G", "A", "A"]
CHORUS = ["G", "A", "Bm", "Bm", "G", "A", "D", "F#"]
FAULT = ["Bm", "Bm", "G", "G", "Bm", "Bm", "A", "A"]
VERSE2 = ["Bm", "G", "D", "A", "Em", "G", "A", "A"]
BRIDGE = ["Em", "G", "Bm", "A", "Em", "G", "F#", "F#"]
PROG = SIGNAL + VERSE + CHORUS + FAULT + VERSE2 + CHORUS + BRIDGE + SIGNAL
assert len(PROG) == END_BAR - 1
CHORD = {"Bm": ["B", "D", "F#"], "G": ["G", "B", "D"], "D": ["D", "F#", "A"], "A": ["A", "C#", "E"],
         "Em": ["E", "G", "B"], "F#": ["F#", "A#", "C#"]}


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


# ---- Morse ---------------------------------------------------------------------------------------------
#: C and Q: dah dit dah dit, dah dah dit dah. Each element's start and slot
#: in eighths; a dah is two, a dit one, a letter ends with an eighth's gap.
CQ = [(0, 2), (2, 1), (3, 2), (5, 1), (7, 2), (9, 2), (11, 1), (12, 2)]
#: The beep's pitches for the eight elements, by the chord sounding at each:
#: the same contour on every chord, up to its top and back down below.
BEEP = {
    "Bm": ["F#5", "F#5", "B5", "F#5", "D6", "B5", "F#5", "D5"],
    "G": ["G5", "G5", "B5", "G5", "D6", "B5", "G5", "D5"],
    "D": ["F#5", "F#5", "A5", "F#5", "D6", "A5", "F#5", "D5"],
    "A": ["E5", "E5", "A5", "E5", "C#6", "A5", "E5", "C#5"],
    "Em": ["E5", "E5", "G5", "E5", "B5", "G5", "E5", "B4"],
    "F#": ["F#5", "F#5", "A#5", "F#5", "C#6", "A#5", "F#5", "C#5"],
}
#: International Morse for the fault's message.
MORSE = {"Q": "--.-", "R": ".-.", "M": "--"}


# ---- The tunes: (beat in the bar, length in beats, note) -----------------------------------------------
VERSE_TUNE = [
    [(0, 1.5, "D5"), (1.5, 0.5, "C#5"), (2, 1, "B4"), (3, 0.5, "D5"), (3.5, 0.5, "F#5")],
    [(0, 2, "G5"), (2, 1, "F#5"), (3, 1, "D5")],
    [(0, 1, "A5"), (1, 0.5, "F#5"), (1.5, 0.5, "E5"), (2, 2, "D5")],
    [(0, 1, "C#5"), (1, 1, "E5"), (2, 1.5, "A5"), (3.5, 0.5, "G5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 1, "D5"), (3, 0.5, "F#5"), (3.5, 0.5, "A5")],
    [(0, 2, "B5"), (2, 1, "A5"), (3, 1, "G5")],
    [(0, 1, "F#5"), (1, 1, "A5"), (2, 1, "D6"), (3, 1, "C#6")],
    [(0, 1, "C#6"), (1, 3, "A5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "F#5"), (2, 1, "E5"), (3, 0.5, "G5"), (3.5, 0.5, "B5")],
    [(0, 2, "D6"), (2, 1, "B5"), (3, 1, "G5")],
    [(0, 1, "A5"), (1, 0.5, "F#5"), (1.5, 0.5, "A5"), (2, 2, "D5")],
    [(0, 1, "E5"), (1, 1, "C#5"), (2, 2, "E5")],
    [(0, 1, "B4"), (1, 1, "E5"), (2, 1, "G5"), (3, 1, "B5")],
    [(0, 1.5, "D6"), (1.5, 0.5, "B5"), (2, 2, "G5")],
    [(0, 1, "A5"), (1, 1, "C#6"), (2, 2, "E6")],
    [(0, 2, "C#6"), (2, 1, "B5"), (3, 1, "A5")],
]
#: The chorus: the CQ rhythm sung, two bars a call; the fourth call climbs
#: and the last bar lands on F# for the turn.
def cq_phrase(pitches: list[str], last: float = 1.0) -> list[tuple]:
    """Eight pitches on the CQ rhythm from beat 0 of a two-bar span, as
    (beat from the span's start, length, note); the last note can ring."""
    out = []
    for k, ((start, slot), name) in enumerate(zip(CQ, pitches)):
        length = slot * 0.5 * (0.9 if k < 7 else last)
        out.append((start * 0.5, length, name))
    return out


HOOK = [
    cq_phrase(["D6", "B5", "D6", "G5", "A5", "C#6", "B5", "A5"], last=1.75),
    cq_phrase(["F#5", "A5", "B5", "D6", "F#6", "E6", "D6", "B5"], last=1.75),
    cq_phrase(["D6", "B5", "D6", "G5", "A5", "C#6", "D6", "E6"], last=1.75),
    [(0, 1, "F#6"), (1, 0.5, "E6"), (1.5, 1, "D6"), (2.5, 0.5, "A5"), (3.5, 1.4, "C#6"), (5, 1, "A#5"),
     (6, 1.8, "F#5")],
]
BRIDGE_TUNE = [
    [(0, 3, "B5"), (3, 1, "G5")], [(0, 2, "D6"), (2, 2, "B5")], [(0, 3, "F#5"), (3, 1, "A5")],
    [(0, 2, "E6"), (2, 2, "C#6")], [(0, 2, "G5"), (2, 1, "B5"), (3, 1, "E6")], [(0, 3, "D6"), (3, 1, "B5")],
    [(0, 2, "C#6"), (2, 2, "A#5")], [(0, 4, "F#5")],
]

beep = Clip(0.0, 2, midi("B4"), midi("F#6"))
#: The same beep under a tune: Init Square ignores velocity, so the quieter
#: CQ is a second instrument with its own gain.
beep_soft = Clip(0.0, 2, midi("B4"), midi("F#6"))
lead = Clip(0.003, 3, midi("D5"), midi("A6"))
harmony = Clip(0.003, 3, midi("G4"), midi("F#6"))
guitar = Clip(0.004, 3, midi("E3"), midi("E6"))
arp = Clip(0.003, 3, midi("E3"), midi("B5"))
bass = Clip(0.002, 3, midi("E1"), midi("B3"))
pad = Clip(0.0, 2, midi("D3"), midi("F#5"))
kit = Clip(0.002, 4)


def play(tune, first_bar: int, clip: Clip, vel: int, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name), vel + (8 if pos == 0 else 0))


def play_span(phrase, first_bar: int, clip: Clip, vel: int):
    for pos, dur, name in phrase:
        clip.note(T(first_bar) + F(pos), F(dur), midi(name), vel + (6 if pos in (0, 4) else 0))


def send_cq(first_bar: int, vel: int, clip=None, under=()):
    """CQ on the beep from ``first_bar``: two bars, each element on the chord
    under it. A dah stops at a barline where the chord changes, and an
    element a step or half step from a note of ``under`` moves to the
    nearest chord tone clear of it."""
    clip = clip or beep
    for k, (start, slot) in enumerate(CQ):
        at = T(first_bar) + F(start, 2)
        chord = chord_at(at)
        length = F(1, 3) if slot == 1 else F(3, 4)
        barline = (at // BAR + 1) * BAR
        if at + length > barline and chord_at(barline) != chord:
            length = barline - at - F(1, 16)
        pitch = midi(BEEP[chord][k])
        if under:
            heard = sounding(under, at, length)
            options = sorted(tones(chord, "B4", "F#6"), key=lambda p: abs(p - pitch))
            pitch = next((p for p in options if not any((p - q) % 12 in (1, 2, 10, 11) for q in heard)), None)
            if pitch is None:
                continue
        clip.note(at, length, pitch, vel + (8 if slot == 2 else 0))


def send_morse(text: str, at: F, pitch: str, vel: int, unit=F(1, 4)) -> F:
    """``text`` in Morse from ``at``: a dit is a unit, a dah two, a unit
    between letters; returns where it ends."""
    for letter in text:
        for symbol in MORSE[letter]:
            slot = 1 if symbol == "." else 2
            beep.note(at, unit * slot * F(4, 5), pitch, vel + (6 if slot == 2 else 0))
            at += unit * slot
        at += unit
    return at


# ---- Melodies ------------------------------------------------------------------------------------------
play(VERSE_TUNE, 9, guitar, 90)
play(VERSE_TUNE[0:4] + VERSE_TUNE[12:16], 41, guitar, 92)
for first in (25, 49):
    for k, phrase in enumerate(HOOK):
        play_span(phrase, first + 2 * k, lead, 96)


def harmony_under(clip_src: Clip, start: F, end: F, clip: Clip, vel: int):
    """A second line under the lead: the nearest chord tone a third or more below each note."""
    for at, dur, keys, _v in list(clip_src.events):
        if start <= at < end:
            chord = chord_at(at)
            top = keys[0]
            under = next((p for p in range(top - 3, top - 10, -1) if is_tone(p, chord)), None)
            if under is not None and under >= clip.lo:
                clip.note(at, dur, under, vel)


harmony_under(lead, T(49), T(57), harmony, 82)
play(BRIDGE_TUNE, 57, lead, 82)

def sounding(clips, at: F, dur: F) -> set[int]:
    return {p % 12 for clip in clips for t, d, ps, _ in clip.events if t < at + dur and at < t + d for p in ps}


def clear_of_tune(pitches: list[int], at: F, dur: F, clips=(lead, guitar, harmony)) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = sounding(clips, at, dur)
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


# ---- The beep: CQ through the signal; quieter, and clear of the tune, in the verses and bridge -----------
for first in range(1, END_BAR, 2):
    section = SECTION[first]
    if section in ("signal", "signal2"):
        send_cq(first, 92)
    elif section in ("verse", "verse2"):
        send_cq(first, 84, beep_soft, under=(guitar,))
    elif section == "fault" and first == 33:
        send_cq(first, 92)
    elif section == "bridge" and first in (57, 61):
        send_cq(first, 80, beep_soft, under=(lead,))


# ---- The fault, bars 33-40 -----------------------------------------------------------------------------
#: 33-34 the signal as usual; 35 cuts out at beat 3; 36 sticks on one
#: sixteenth; 37 sends QRM on one flat tone and 38 climbs looking for the
#: frequency; 39-40 the drums build the band back.
CUT = T(35) + 2
STUCK = range(36, 37)
QUIET = range(37, 39)
for k in range(0, 8, 2):
    beep.note(T(36) + 2 + F(k, 4), F(1, 6), "B5", 70 + 3 * k)
end = send_morse("QRM", T(37), "B5", 88)
climb = ["B4", "D5", "F#5", "B5", "D5", "F#5", "B5", "D6", "F#5", "B5", "D6", "F#6"]
step = (T(39) - end) / len(climb)
for k, name in enumerate(climb):
    beep.note(end + step * k, step * F(3, 5), name, 64 + 2 * k)

# ---- Guitar arpeggios: the choruses (eighths, high) and the bridge (eighths, low) -----------------------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    if section in ("chorus", "chorus2"):
        run = tones(chord, "D4", "D5")[:4]
        seq = run + run[1:3][::-1] + run[:2]
        for i, pitch in enumerate(seq):
            if clear_of_tune([pitch], t + F(i, 2), F(1, 2), clips=(lead, harmony)):
                arp.note(t + F(i, 2), F(2, 5), pitch, 72 + (8 if i % 2 == 0 else 0))
    elif section == "bridge":
        run = tones(chord, "E3", "E4")[:4]
        seq = run + run[::-1]
        for i, pitch in enumerate(seq):
            arp.note(t + F(i, 2), F(1, 2), pitch, 70 + (6 if i == 0 else 0))

# ---- Pad: the chord held a bar, clear of the tunes; cut with the band in bar 35 -------------------------
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    dur = (CUT - t) if n == 35 else BAR
    if n in STUCK:
        continue
    voicing = clear_of_tune(tones(chord, "D4", "D5")[:3], t, dur)
    if voicing:
        pad.note(t, dur * F(19, 20), voicing, 62 if SECTION[n] in ("chorus", "chorus2") else 54)

# ---- Bass: picked eighths on the root; octaves in the choruses; half time in the bridge -----------------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    r = root(chord)
    if section == "fault" and n >= 35:
        if n == 35:
            for e in range(4):
                bass.note(t + F(e, 2), F(2, 5), r, 92)
        elif n in STUCK:
            for s in range(8):
                bass.note(t + F(s, 4), F(1, 5), r, 86 + s)
        elif n in QUIET:
            bass.note(t, BAR * F(19, 20), r, 76)
        elif n == 39:
            for e in range(8):
                bass.note(t + F(e, 2), F(2, 5), r, 70 + 3 * e)
        else:
            for e in range(8):
                bass.note(t + F(e, 2), F(2, 5), r, 96 if e == 0 else 90)
        continue
    if section == "bridge":
        for b in range(4):
            bass.note(t + b, F(9, 10), r if b % 2 == 0 else r + 7, 92)
        continue
    octave = section in ("chorus", "chorus2")
    for e in range(8):
        pitch = r + 12 if (octave and e % 2 == 1) or (not octave and e == 7) else r
        bass.note(t + F(e, 2), F(2, 5), pitch, 98 if e in (0, 4) else 88)

# ---- Drums ---------------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    if section == "fault" and n >= 35:
        if n == 35:
            kit.note(t, F(1, 2), KICK, 96)
            kit.note(t + 1, F(1, 2), SNARE, 100)
            for e in range(4):
                kit.note(t + F(e, 2), F(1, 4), HAT, 66)
        elif n in STUCK:
            for s in range(8):
                kit.note(t + F(s, 4), F(1, 4), KICK, 84 + 2 * s)
        elif n == 39:
            for s in range(16):
                kit.note(t + F(s, 4), F(1, 4), SNARE if s % 2 == 0 or s >= 8 else SIDE, 56 + 3 * s)
        elif n == 40:
            kit.note(t, F(2), CRASH, 108)
            for b in range(4):
                kit.note(t + b, F(1, 2), KICK, 100)
            kit.note(t + 1, F(1, 2), SNARE, 104)
            kit.note(t + 3, F(1, 2), SNARE, 106)
            for s in (12, 13, 14, 15):
                kit.note(t + F(s, 4), F(1, 4), TOM_HI if s < 14 else TOM_LO, 92)
        continue
    if section == "bridge":
        kit.note(t, F(1, 2), KICK, 90)
        kit.note(t + 2, F(1, 2), SNARE, 96)
        for b in range(4):
            kit.note(t + b, F(1, 2), RIDE, 70 + (6 if b == 0 else 0))
        if n == 64:
            for s in range(8, 16):
                kit.note(t + F(s, 4), F(1, 4), SNARE, 70 + 4 * (s - 8))
        continue
    big = section in ("chorus", "chorus2")
    loud = 100 if big else 92
    kicks = (0, 1, 2, 3) if big else (0, F(3, 2), 2)
    for b in kicks:
        kit.note(t + b, F(1, 2), KICK, loud)
    kit.note(t + 1, F(1, 2), SNARE, loud + 4)
    kit.note(t + 3, F(1, 2), SNARE, loud + 6)
    for e in range(8):
        if big and e % 2 == 1:
            kit.note(t + F(e, 2), F(1, 4), OPEN_HAT, loud - 26)
        else:
            kit.note(t + F(e, 2), F(1, 8), HAT, loud - 30 + (10 if e % 2 == 0 else 0))
    if n in (9, 25, 41, 49, 57):
        kit.note(t, F(2), CRASH, loud + 6)
    if n in (24, 32, 48, 56):
        for s in (12, 13, 14, 15):
            kit.note(t + F(s, 4), F(1, 4), SNARE, loud - 10 + 4 * (s - 12))

for clip in (beep, beep_soft, lead, harmony, guitar, arp, bass, pad, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events
                   if t < T(END_BAR) and not (CUT <= t < T(36))]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"beep": -3.0, "beep_soft": -9.0, "lead": -4.0, "harmony": -12.0, "guitar": 10.0, "arp": 3.0, "bass": 0.0,
        "pad": -10.0, "drums": 0.0}
ENERGY = {"signal": 0.6, "verse": 0.65, "chorus": 0.85, "fault": 0.5, "verse2": 0.7, "chorus2": 0.9,
          "bridge": 0.6, "signal2": 0.6}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    reverb = f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra + reverb
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


#: A dotted-eighth echo at 132 (341 ms), the transmitter's own.
ECHO = "        - processor: pedalboard\n          effects:\n            - {effect: delay, delay_ms: 341, feedback: 0.25, mix: 0.2}\n"
CHORUS_FX = ("        - processor: pedalboard\n          effects:\n            - {effect: chorus, rate_hz: 0.8, depth: 0.2, mix: 0.3}\n"
             "            - {effect: delay, delay_ms: 341, feedback: 0.2, mix: 0.14}\n")

score = f"""schema: ambition.musicir.v3
id: broken_transmitter
title: Broken Transmitter
description: >-
  A transmitter that keeps calling and keeps failing. New wave: picked eighth
  bass, a big snare, a string pad, a chorused clean guitar with the verse and
  a supersaw with the chorus; the hook is CQ, "calling any station", keyed in
  Morse on a square-wave beep, and the chorus sings its rhythm. Mid-loop the
  set breaks, sends QRM, hunts for the frequency and comes back. B minor,
  132 BPM. Generated by dev/compose_broken_transmitter.py: edit that, not
  this file.
notes:
  - 'Jon 2026-11-29: "Broken Transmitter needs a complete rework." v2 (folk-industrial) is archived as scores/archive/broken_transmitter_v2.music.yaml.'
  - 'Form: signal 1-8, verse 9-24, chorus 25-32, fault 33-40, verse2 41-48, chorus2 49-56, bridge 57-64, signal2 65-72; 65-72 and 1-8 are the same.'
  - 'The Morse is real: CQ (-.-. --.-) is the hook, QRM (--.- .-. --) the fault.'
  - 'Every melody is original.'
seed: 1912
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: B minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: beep, group: beep, program: lead_square, volume: 100, pan: 70, expression: 104, {surge("Templates/Init Square")}}}
  - {{name: beep_soft, group: beep_soft, program: lead_square, volume: 100, pan: 70, expression: 104, {surge("Templates/Init Square")}}}
  - {{name: lead, group: lead, program: lead_saw, volume: 100, pan: 64, expression: 104, tuning_correction: {{mode: global, cents: -11.0}}, {surge("Luna/Leads/JP8K Supersaw")}}}
  - {{name: harmony, group: harmony, program: lead_saw, volume: 96, pan: 56, expression: 100, tuning_correction: {{mode: global, cents: -11.0}}, {surge("Luna/Leads/JP8K Supersaw")}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 104, pan: 50, expression: 108, controls: {{100: 126}}, {sfz("guitar.clean")}}}
  - {{name: arp, group: arp, program: clean_guitar, volume: 100, pan: 78, expression: 104, controls: {{100: 126}}, {sfz("guitar.clean")}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, {sfz("bass.growly")}}}
  - {{name: pad, group: pad, program: synth_strings_1, volume: 96, pan: 64, expression: 100, {surge("Luna/Strings/Somewhat Rather Silky")}}}
  - {{name: kit, group: drums, is_drum: true, volume: 116, pan: 64, expression: 114, {sfz("drums.muldjord")}}}
parts:
{part("beep_part", "beep", beep)}
{part("beep_soft_part", "beep_soft", beep_soft)}
{part("lead_part", "lead", lead)}
{part("harmony_part", "harmony", harmony)}
{part("guitar_part", "guitar", guitar)}
{part("arp_part", "arp", arp)}
{part("bass_part", "bass", bass)}
{part("pad_part", "pad", pad)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("beep", 250, 0.18, 1.4, ECHO + "        - {processor: lowpass, cutoff_hz: 5000}\n")}
{chain("beep_soft", 250, 0.18, 1.4, ECHO + "        - {processor: lowpass, cutoff_hz: 5000}\n")}
{chain("lead", 200, 0.24, 1.8)}
{chain("harmony", 220, 0.24, 1.8)}
{chain("guitar", 200, 0.2, 1.6, CHORUS_FX)}
{chain("arp", 240, 0.2, 1.6, CHORUS_FX)}
{chain("bass", 35, 0, 0)}
{chain("pad", 150, 0.3, 2.4)}
{chain("drums", 30, 0.16, 1.2)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 110.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.15}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [bass, drums, pad, arp]
    tune: [beep, beep_soft, lead, harmony, guitar]
  sections:
    - {{id: transmission, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
