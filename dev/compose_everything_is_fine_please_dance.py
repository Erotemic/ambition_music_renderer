"""Everything Is Fine, Please Dance: the pit band of the Art dimension's amphitheatre.
Writes its MusicIR v3 score:

    python3 dev/compose_everything_is_fine_please_dance.py scores/active/everything_is_fine_please_dance.music.yaml

Jon on the first version (2.0): "pretty bad". It was a square-wave General MIDI
earworm with no stage in it. The room is the performance quarter: an audition
where the stage shuts, stagehands, mimes and critics. This is the band in the
pit for a show that must go on: a vaudeville two-beat with a grin it holds a
little too hard. A clarinet sings the hook, the trumpets take it over, the
bridge leans into a minor chord like scenery that is not nailed down, and in
the stop-time break the band leaves the tap dancer alone to carry the number.
The trombone falls down a chromatic slide, the xylophone runs back up, and the
band comes back louder, as though nothing happened. A fake ending (a held chord
a half step too high, a button) drops into a vamp, and the vamp is the loop
point. Every melody here is original.

176 BPM, 4/4, swung eighths. Bb major. 56 bars, about 1:16.
  a1     1-8    the hook on clarinet; trumpet stabs push each phrase
  a2     9-16   the hook on trumpets; the clarinet answers in triplets
  bridge 17-24  the clarinet over a melting trombone line, a walking bass
  a3    25-32   the hook on trumpets and trombone
  brk   33-40   stop time: band hits on one, the tap shoes in between;
                the trombone falls at 39, the xylophone climbs at 40
  shout 41-48   everyone, louder
  tag   49-52   Gb7 held, F7, a button, a drum pickup
  vamp  53-56   the rhythm section and a clarinet doodle, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 176
OUT = Path(sys.argv[1])
rng = random.Random(1927)  # the year the talkies arrived and vaudeville began to go dark

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11, "Cb": 11}
KICK, SNARE, PEDAL_HAT, HAT, CRASH, RIDE = 36, 38, 44, 42, 49, 51
TAP = 60  # the VCSL woodblock, three round robins
SWING = F(2, 3)  # where the offbeat eighth falls inside a beat


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def sw(pos) -> F:
    """A written position in beats, with the offbeat eighths swung."""
    pos = F(pos).limit_denominator(12)
    beat, rest = divmod(pos, 1)
    return beat + (SWING if rest == F(1, 2) else rest)


def swdur(pos, dur) -> F:
    return sw(F(pos) + F(dur)) - sw(pos)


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
    return F((n - 1) * 4)


FORM = [("a1", 1, 9), ("a2", 9, 17), ("bridge", 17, 25), ("a3", 25, 33), ("brk", 33, 41), ("shout", 41, 49),
        ("tag", 49, 53), ("vamp", 53, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

# Chords per bar: a list of (beat, chord).
A_BARS = [[(0, "Bb6")], [(0, "Bdim7")], [(0, "Cm7")], [(0, "F7")], [(0, "Bb6")], [(0, "D7")],
          [(0, "Gm7"), (2, "C7")], [(0, "Cm7"), (2, "F7")]]
A_TURN = A_BARS[:7] + [[(0, "Bb7")]]  # the second A turns toward the bridge's E flat
BRIDGE = [[(0, "Ebmaj7")], [(0, "Ebm6")], [(0, "Bb6")], [(0, "G7")], [(0, "C7")], [(0, "C7")], [(0, "Cm7")], [(0, "F7")]]
TAG = [[(0, "Gb7")], [(0, "F7")], [(0, "Bb6")], [(0, "Bb6")]]
VAMP = [[(0, "Bb6")], [(0, "G7")], [(0, "Cm7")], [(0, "F7")]]
BARS = A_BARS + A_TURN + BRIDGE + A_BARS + A_BARS + A_BARS + TAG + VAMP
assert len(BARS) == END_BAR - 1
CHORD = {
    "Bb6": ["Bb", "D", "F", "G"], "Bdim7": ["B", "D", "F", "Ab"], "Cm7": ["C", "Eb", "G", "Bb"], "F7": ["F", "A", "C", "Eb"],
    "D7": ["D", "F#", "A", "C"], "Gm7": ["G", "Bb", "D", "F"], "C7": ["C", "E", "G", "Bb"], "Bb7": ["Bb", "D", "F", "Ab"],
    "Ebmaj7": ["Eb", "G", "Bb", "D"], "Ebm6": ["Eb", "Gb", "Bb", "C"], "G7": ["G", "B", "D", "F"], "Gb7": ["Gb", "Bb", "Db", "E"],
}


def chord_at(n: int, beat) -> str:
    current = BARS[n - 1][0][1]
    for at, name in BARS[n - 1]:
        if beat >= at:
            current = name
    return current


def voicing(chord: str, low: str, count: int = 4) -> list[int]:
    out, floor = [], midi(low)
    for name in CHORD[chord][:count]:
        pitch = 12 * (floor // 12) + NOTE[name]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


def close(chord: str, low: str) -> list[int]:
    """The chord's four tones inside the octave above `low`."""
    floor = midi(low)
    return sorted(floor + (NOTE[name] - floor) % 12 for name in CHORD[chord])


def root(chord: str, low: str = "E1") -> int:
    pitch = 12 * (midi(low) // 12) + NOTE[CHORD[chord][0]]
    return pitch + 12 if pitch < midi(low) else pitch


# ---- Tunes (beats, written straight; play() swings them) -----------------------------------------------
HOOK = [
    [(0, 1.5, "F5"), (1.5, 0.5, "D5"), (2, 1, "G5"), (3, 1, "F5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "F5"), (1, 1, "Ab5"), (2, 2, "F5")],
    [(0, 1.5, "Eb5"), (1.5, 0.5, "C5"), (2, 1, "F5"), (3, 1, "Eb5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "Eb5"), (1, 0.5, "E5"), (1.5, 2.5, "F5")],
    [(0, 1.5, "Bb5"), (1.5, 0.5, "G5"), (2, 1, "D6"), (3, 1, "C6")],
    [(0, 1.5, "C6"), (1.5, 0.5, "A5"), (2, 1, "F#5"), (3, 1, "A5")],
    [(0, 1, "Bb5"), (1, 1, "G5"), (2, 1, "E5"), (3, 0.5, "G5"), (3.5, 0.5, "Bb5")],
    [(0, 1, "G5"), (1, 1, "Eb5"), (2, 1, "C5"), (3, 1, "A4")],
]
HOOK_TURN = HOOK[:7] + [[(0, 0.5, "D5"), (0.5, 0.5, "F5"), (1, 2, "Bb5"), (3, 1, "Ab5")]]
HOOK_HOME = HOOK[:7] + [[(0, 1, "G5"), (1, 1, "Eb5"), (2, 0.5, "C5"), (2.5, 1.5, "A4")]]
BRIDGE_TUNE = [
    [(0, 1.5, "G5"), (1.5, 0.5, "Bb5"), (2, 2, "D6")],
    [(0, 1.5, "C6"), (1.5, 0.5, "Bb5"), (2, 2, "Gb5")],
    [(0, 1, "F5"), (1, 0.5, "G5"), (1.5, 0.5, "F5"), (2, 2, "D5")],
    [(0, 1, "B4"), (1, 1, "D5"), (2, 1, "F5"), (3, 1, "Ab5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "E5"), (2, 1, "G5"), (3, 1, "Bb5")],
    [(0, 0.5, "A5"), (0.5, 0.5, "Bb5"), (1, 0.5, "A5"), (1.5, 0.5, "G5"), (2, 2, "E5")],
    [(0, 1.5, "Eb5"), (1.5, 0.5, "F5"), (2, 1, "G5"), (3, 1, "Bb5")],
    [(0, 1, "A5"), (1, 1, "C6"), (2, 2, "Eb6")],
]
#: The trombone under the bridge, a half step at a time, like a set sagging.
MELT = ["G3", "Gb3", "F3", "F3", "E3", "E3", "Eb3", "Eb3"]

clarinet = Clip(0.004, 4)
trumpets = Clip(0.004, 4)
stabs = Clip(0.003, 3)
trombone = Clip(0.004, 3)
piano = Clip(0.003, 5)
banjo = Clip(0.003, 5)
bass = Clip(0.003, 4)
kit = Clip(0.003, 5)
tap = Clip(0.006, 8)
xylo = Clip(0.002, 3)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + sw(pos), swdur(pos, dur) * legato, name, vel + (6 if pos == 0 else 0), shift)


def answer(first_bar: int, vel: int, low: str = "Bb4"):
    """Clarinet triplets down the chord on beats three and four of every second bar."""
    for k in range(1, 8, 2):
        n = first_bar + k
        tones = [p for p in voicing(chord_at(n, 2), low, 4)] + [p + 12 for p in voicing(chord_at(n, 2), low, 4)]
        run = sorted(tones, reverse=True)[1:7]
        for i, pitch in enumerate(run):
            clarinet.note(T(n) + 2 + F(i, 3), F(1, 3) * F(9, 10), pitch, vel - 2 * i)


play(HOOK, 1, clarinet, 90)
play(HOOK_TURN, 9, trumpets, 94)
answer(9, 78)
play(BRIDGE_TUNE, 17, clarinet, 92)
for k, name in enumerate(MELT):
    trombone.note(T(17 + k), F(39, 10), name, 74)
play(HOOK_HOME, 25, trumpets, 98)
play(HOOK_HOME, 25, trombone, 84, -12)
play(HOOK, 41, trumpets, 106)
play(HOOK, 41, trombone, 94, -12)
answer(41, 90)

# Trumpet stabs: the next chord pushed in on the swung "and" of four, into bars 2, 4, 6 and 8 of an A.
for first in (1, 25, 41):
    for k in (0, 2, 4, 6):
        n = first + k
        stabs.note(T(n) + 3 + SWING, F(1, 4), close(chord_at(n + 1, 0), "F4"), 88 if first == 1 else 96)

# ---- The break: hits on one, the tap shoes in between, the fall, the climb ---------------------------
TAPS = [  # triplet slots 0-11 of a bar; the band owns slot 0
    [2, 3, 5, 6, 8, 9, 11], [3, 5, 6, 8, 9, 10, 11], [2, 3, 5, 6, 8, 9, 11], [3, 4, 5, 6, 9, 10, 11],
    [2, 3, 5, 6, 8, 9, 11], [1, 2, 3, 5, 6, 7, 8, 9, 10, 11],
]
for k in range(6):
    n = 33 + k
    chord = chord_at(n, 0)
    stabs.note(T(n), F(1, 3), close(chord, "F4"), 100)
    clarinet.note(T(n), F(1, 3), voicing(chord, "D5", 3)[-1], 92)
    trombone.note(T(n), F(1, 3), root(chord, "Bb2") + 12, 92)
    piano.note(T(n), F(1, 3), [root(chord, "E2")] + close(chord, "D3"), 96)
    banjo.note(T(n), F(1, 3), close(chord, "D3"), 96)
    bass.note(T(n), F(1, 2), root(chord), 100)
    kit.note(T(n), F(1, 3), KICK, 96)
    kit.note(T(n), F(1, 3), CRASH if k == 0 else RIDE, 84 if k == 0 else 74)
    for slot in TAPS[k]:
        tap.note(T(n) + F(slot, 3), F(1, 6), TAP, 62 + (14 if slot % 3 == 0 else 0))
# Bar 39: the band is gone and the trombone falls, a half step at a time.
for k, name in enumerate(["Bb3", "A3", "Ab3"]):
    trombone.note(T(39) + k, F(9, 10), name, 92 - 4 * k)
trombone.note(T(39) + 3, F(3, 2), "G3", 80)
# Bar 40: the xylophone climbs an F7 back up while the snare builds.
run = [midi(n) for n in ("A3", "C4", "Eb4", "F4", "A4", "C5", "Eb5", "F5", "A5", "C6", "Eb6", "F6")]
for i, pitch in enumerate(run):
    xylo.note(T(40) + F(i, 3), F(1, 4), pitch, 70 + 3 * i)
for i in range(6, 12):
    kit.note(T(40) + F(i, 3), F(1, 6), SNARE, 50 + 6 * (i - 6))
bass.note(T(40) + 2, F(1, 2), "F2", 90)
bass.note(T(40) + 3, F(1, 2), "A2", 94)

# ---- The tag: a chord a half step too high, the right one, a button ----------------------------------
trumpets.note(T(49), F(39, 10), close("Gb7", "Bb4"), 96)
clarinet.note(T(49), F(39, 10), "Db6", 92)
trombone.note(T(49), F(39, 10), ["Gb3", "E4"], 88)
trumpets.note(T(50), F(39, 10), close("F7", "A4"), 92)
clarinet.note(T(50), F(39, 10), "C6", 88)
trombone.note(T(50), F(39, 10), ["F3", "Eb4"], 84)
for k, chord in ((0, "Gb7"), (1, "F7")):
    n = 49 + k
    for i in range(12):  # piano tremolo under the held chords
        piano.note(T(n) + F(i, 3), F(1, 3), close(chord, "Bb3")[i % 2::2], 62 + 2 * i)
    bass.note(T(n), F(39, 10), root(chord), 92)
    kit.note(T(n), F(4), RIDE if k else CRASH, 80)
    for i in range(12):
        kit.note(T(n) + F(i, 3), F(1, 6), SNARE, 34 + 3 * i + 8 * k)
for at, vel in ((F(0), 108), (SWING, 116)):  # the button: da-DAH
    stabs.note(T(51) + at, F(1, 3), close("Bb6", "F4"), vel)
    trumpets.note(T(51) + at, F(1, 3), "D6" if at else "Bb5", vel)
    clarinet.note(T(51) + at, F(1, 3), "F6" if at else "D6", vel - 10)
    trombone.note(T(51) + at, F(1, 3), ["Bb2", "F3"], vel - 6)
    piano.note(T(51) + at, F(1, 3), [midi("Bb1")] + close("Bb6", "D3"), vel)
    banjo.note(T(51) + at, F(1, 3), close("Bb6", "D3"), vel - 10)
    bass.note(T(51) + at, F(1, 3), "Bb1", vel)
    kit.note(T(51) + at, F(1, 3), KICK, vel)
kit.note(T(51) + SWING, F(2), CRASH, 110)
# Bar 52: only the hi-hat foot, then the snare picks the band back up.
for b in (1, 3):
    kit.note(T(52) + b, F(1, 4), PEDAL_HAT, 70)
for i in range(6, 12):
    kit.note(T(52) + F(i, 3), F(1, 6), SNARE, 56 + 5 * (i - 6))
for i, slot in enumerate([8, 9, 11]):
    tap.note(T(52) + F(slot, 3), F(1, 6), TAP, 72 + 6 * i)

# The vamp's clarinet doodle: low, lazy, between the chords.
DOODLE = [
    [(1, 0.5, "D5"), (1.5, 0.5, "F5"), (2, 1, "G5"), (3, 1, "F5")],
    [(0.5, 0.5, "B4"), (1, 0.5, "D5"), (1.5, 1.5, "F5")],
    [(1, 0.5, "Eb5"), (1.5, 0.5, "G5"), (2, 1, "Bb5"), (3, 1, "G5")],
    [(0, 1, "A5"), (1, 0.5, "F5"), (1.5, 0.5, "Eb5"), (2, 2, "C5")],
]
play(DOODLE, 53, clarinet, 74)

# ---- The rhythm section --------------------------------------------------------------------------------
TUNE_EVENTS = clarinet.events + trumpets.events


def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    """The comping chord without any tone a half step from a tune note sounding over it: the hook's
    chromatic creep (D, Eb, E, F) passes through the seventh of F7, and the tune wins."""
    sounding = {m % 12 for t, d, ms, _ in TUNE_EVENTS if t < at + dur and at < t + d for m in ms}
    kept = [p for p in pitches if not any((p - m) % 12 in (1, 11) for m in sounding)]
    return kept if len(kept) >= 2 else pitches


for n in range(1, END_BAR):
    section = SECTION[n]
    if section in ("brk", "tag"):
        continue
    t = T(n)
    walking = section in ("bridge", "shout")
    loud = {"a1": 0, "a2": 4, "bridge": 2, "a3": 6, "shout": 12, "vamp": 0}[section]
    next_root = root(chord_at(n + 1 if n + 1 < END_BAR else 1, 0))
    for beat in range(4):
        chord = chord_at(n, beat)
        r = root(chord)
        tones = voicing(chord, "E1", 4)
        # Upright bass: two-beat in the As (root, fifth), walking in the bridge and the shout.
        if walking:
            if beat == 3:
                pitch = next_root + (1 if (n + beat) % 2 else -1)  # a chromatic approach
            else:
                pitch = [r, tones[1] if tones[1] - r < 12 else tones[1] - 12, tones[2] if tones[2] - r < 12 else tones[2] - 12][beat]
            bass.note(t + beat, F(9, 10), pitch, 90 + loud // 2)
        elif beat in (0, 2):
            fifth = tones[2] if tones[2] - r < 12 else tones[2] - 12
            bass.note(t + beat, F(17, 10), r if beat == 0 or chord != chord_at(n, 0) else fifth, 92 + loud // 2)
        # Stride piano: a low note on one and three, the chord on two and four.
        if beat in (0, 2):
            low = root(chord, "E2")
            if beat == 2 and chord == chord_at(n, 0):  # the same chord again: its fifth (diminished on Bdim7)
                low = low + (NOTE[CHORD[chord][2]] - NOTE[CHORD[chord][0]]) % 12
                low -= 12 if low > midi("D3") else 0
            piano.note(t + beat, F(7, 10), [low, low - 12] if low - 12 >= midi("A1") else [low], 80 + loud)
        else:
            piano.note(t + beat, F(1, 2), clear_of_tune(t + beat, F(1, 2), close(chord, "E3")), 70 + loud)
        # Banjo: four to the bar, two and four leaning.
        banjo.note(t + beat, F(1, 3), clear_of_tune(t + beat, F(1, 3), close(chord, "D3")), (76 if beat % 2 else 64) + loud)
    # Kit: swung ride (ding, ding-a ding, ding-a), the hi-hat foot on two and four, the snare a brush on them.
    for pos, vel in ((0, 70), (1, 64), (1 + SWING, 52), (2, 70), (3, 64), (3 + SWING, 52)):
        kit.note(t + pos, F(1, 4), RIDE, vel + loud)
    for b in (1, 3):
        kit.note(t + b, F(1, 4), PEDAL_HAT, 66)
        kit.note(t + b, F(1, 4), SNARE, 50 + loud + (10 if section == "shout" else 0))
    for b in range(4):
        kit.note(t + b, F(1, 4), KICK, 50 + loud)  # feathered
    if section == "shout" and n in (41, 45):
        kit.note(t, F(2), CRASH, 104)
    # The tap dancer shuffles on, quietly, from the second A.
    if section in ("a2", "a3", "shout", "vamp"):
        for slot in (2, 3, 8, 9) if n % 2 else (2, 3, 5, 8, 9, 11):
            tap.note(t + F(slot, 3), F(1, 6), TAP, 48 + loud + (10 if slot % 3 == 0 else 0))

for clip in (clarinet, trumpets, stabs, trombone, piano, banjo, bass, kit, tap, xylo):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"clarinet": 4.0, "trumpets": 8.0, "stabs": 14.0, "trombone": 0.0, "piano": -6.5, "banjo": 8.5, "bass": -3.0,
        "kit": 13.5, "tap": 18.0, "xylo": 4.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.9 if name in ('shout', 'tag') else 0.7}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


#: Groups whose attacks spike far above their body: the staccato trumpet samples and the woodblock
#: peaked 31-34 dB over their RMS and set the master's normalisation for the whole cue.
SQUASH = {"stabs": -34, "tap": -40, "kit": -36, "banjo": -42}


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    squash = (f"        - {{processor: compressor, threshold_db: {SQUASH[group]}, ratio: 4.0, attack_ms: 1.0, release_ms: 80.0, makeup_db: 0.0, knee_db: 6.0}}\n"
              if group in SQUASH else "")
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + squash
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: everything_is_fine_please_dance
title: Everything Is Fine, Please Dance
description: >-
  The amphitheatre's pit band: a swung vaudeville two-beat that keeps grinning
  while the show goes wrong. Clarinet and trumpets trade the hook over stride
  piano, banjo and upright bass; in the stop-time break the tap dancer carries
  the number alone, the trombone falls, the xylophone climbs, and the band
  comes back louder. A fake ending drops into the vamp that loops. Bb major,
  176 BPM. Generated by dev/compose_everything_is_fine_please_dance.py: edit
  that, not this file.
notes:
  - 'Form: a1 1-8, a2 9-16, bridge 17-24, a3 25-32, stop-time break 33-40, shout 41-48, tag 49-52, vamp 53-56; the vamp runs into bar 1 under the hook.'
  - 'Every melody here is original. The first version is scores/archive/everything_is_fine_please_dance_v1.music.yaml.'
  - 'Swing is written into the event times: an offbeat eighth sits two thirds of the way through its beat.'
seed: 1927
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
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 100, pan: 50, expression: 104, controls: {{1: 100}}, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 100, pan: 72, expression: 104, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: stabs, group: stabs, program: trumpet, volume: 100, pan: 76, expression: 104, {sfz("orchestra.trumpets_staccato")}}}
  - {{name: trombone, group: trombone, program: trombone, volume: 100, pan: 76, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: piano, group: piano, program: honky_tonk_piano, volume: 104, pan: 58, expression: 106, {sfz("freepats.upright_piano_kw")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 104, pan: 46, expression: 106, {sfz("folk.banjo")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {sfz("drums.naked")}}}
  - {{name: tap, group: tap, is_drum: true, volume: 100, pan: 62, expression: 104, {vcsl("Idiophones/Struck Idiophones/Woodblock")}}}
  - {{name: xylo, group: xylo, program: xylophone, volume: 100, pan: 70, expression: 104, {vcsl("Idiophones/Struck Idiophones/Xylophone - Hard Mallets")}}}
parts:
{part("clarinet_part", "clarinet", clarinet)}
{part("trumpets_part", "trumpets", trumpets)}
{part("stabs_part", "stabs", stabs)}
{part("trombone_part", "trombone", trombone)}
{part("piano_part", "piano", piano)}
{part("banjo_part", "banjo", banjo)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("tap_part", "tap", tap)}
{part("xylo_part", "xylo", xylo)}
processing:
  groups:
{chain("clarinet", 140, 0.14, 1.2)}
{chain("trumpets", 160, 0.14, 1.2)}
{chain("stabs", 160, 0.12, 1.0)}
{chain("trombone", 70, 0.14, 1.2)}
{chain("piano", 60, 0.1, 1.0)}
{chain("banjo", 150, 0.08, 0.8)}
{chain("bass", 35, 0, 0)}
{chain("kit", 30, 0.1, 0.9)}
{chain("tap", 200, 0.12, 0.9)}
{chain("xylo", 200, 0.16, 1.2)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.2, attack_ms: 12.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -2.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, banjo, bass, kit, tap]
    tune: [clarinet, trumpets, stabs, trombone, xylo]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
