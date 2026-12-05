"""The Distance Starts Losing: the Super Smash Siblings grand symphony. Writes its MusicIR v3 score:

    python3 dev/compose_super_smash_siblings_grand_symphony.py scores/active/super_smash_siblings_grand_symphony.music.yaml

The first version (scores/archive/super_smash_siblings_grand_symphony_v1.music.yaml,
a General MIDI loop) was a spacious symphonic rewrite whose long lines had
drifted away from the family's tune; Jon gave it 4.9: "Noticeably worse than
the other smash tunes." This one is built on the main theme's sibling call
(D-A-C-D, then a falling answer, from super_smash_siblings_theme) and on
the one thing siblings do best, which is try to top each other.

The second version
(scores/archive/super_smash_siblings_grand_symphony_v2.music.yaml) was shaped
like a concert piece: a four-bar intro, a summit that broke into D major with
the choir and a bass drum on every beat, and a louder finale. A stage track
loops for as long as the match lasts, so this one is a cycle. It stays in D
minor at one tempo and one level, starts straight on the call, and varies by
who carries the tune.

D minor, 4/4 at 152, for a full orchestra: galloping staccato violins and
celli, brass, timpani, a marching snare, cymbals, a choir in the half-speed
section.
  theme     1-8    the call in trumpets and horns and a soaring reply, twice
  relay     9-16   the violins and the xylophone run the relay (on F, C, Dm, Bb)
  rivalry  17-24   the siblings top each other: the call's head climbs a step
                   at a time, trumpets against violins, then a unison run
  broad    25-32   the call at half speed in D minor, the choir under it
  swap     33-40   the call and reply again with the parts swapped: violins
                   call, trumpets reply, trombones underneath; a timpani roll
                   runs into bar 1
40 bars, about 63 s.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 152
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120516)
E, S = F(1, 2), F(1, 4)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "Bb": 10, "B": 11}
HIT = 60


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float, vel_jitter: int, lo: int, hi: int):
        self.events: list[tuple] = []
        self.drift, self.vel_jitter, self.lo, self.hi = drift, vel_jitter, lo, hi

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        keys = [pitches] if isinstance(pitches, int) else [p if isinstance(p, int) else midi(p) for p in pitches]
        for k in keys:
            if not self.lo <= k <= self.hi:
                raise ValueError(f"key {k} at beat {float(at)} is outside {self.lo}-{self.hi}")
        if keys:
            self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n) -> F:
    return F(BEATS) * (F(n) - 1)


FORM = [("theme", 1, 9), ("relay", 9, 17), ("rivalry", 17, 25), ("broad", 25, 33), ("swap", 33, 41)]
END_BAR = 41  # bars 41-42 are the silent ring the loop's tail fills
RING_END = 43
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
CALL_REPLY = ["Dm", "Gm", "Bb", "A"] * 2
#: One chord per half bar; a bar written as "X|Y" changes on beat 3.
BARS = {"theme": CALL_REPLY, "relay": ["F", "C", "Dm", "Bb", "F", "C", "Bb", "A"],
        "rivalry": ["Dm", "F", "Gm", "A7", "Bb", "C", "A", "A"],
        "broad": ["Dm|C", "Dm|F", "Gm|Bb", "Gm", "Gm", "A", "Dm|Bb", "A"], "swap": CALL_REPLY}
HALVES = []
for name, _, _ in FORM:
    for bar in BARS[name]:
        first, _, second = bar.partition("|")
        HALVES += [first, second or first]
assert len(HALVES) == 2 * (END_BAR - 1)
CHORD = {"Dm": ("D", "F", "A"), "Gm": ("G", "Bb", "D"), "Bb": ("Bb", "D", "F"), "A": ("A", "C#", "E"),
         "A7": ("A", "C#", "E", "G"), "F": ("F", "A", "C"), "C": ("C", "E", "G"), "D": ("D", "F#", "A"),
         "G": ("G", "B", "D"), "Bm": ("B", "D", "F#")}
MINOR_SCALE = ["D", "E", "F", "G", "A", "Bb", "C"]


def chord_at(n: int, beat=0) -> str:
    return HALVES[2 * (n - 1) + (1 if F(beat) >= 2 else 0)]


#: The sibling call from the main theme: two bars, over Dm then Gm. (bar, beat, beats, note)
CALL = [(0, 0, E, "D4"), (0, E, E, "A4"), (0, 1, 1, "C5"), (0, 2, E, "D5"), (0, F(5, 2), E, "C5"), (0, 3, 1, "A4"),
        (1, 0, E, "G4"), (1, E, E, "F4"), (1, 1, 1, "D4"), (1, 2, E, "Bb4"), (1, F(5, 2), E, "G4"), (1, 3, 1, "D4")]
#: The reply, over Bb then A: it soars and lands on the dominant.
REPLY = [(0, 0, 1, "D5"), (0, 1, E, "C5"), (0, F(3, 2), E, "Bb4"), (0, 2, 2, "F5"),
         (1, 0, F(3, 2), "E5"), (1, F(3, 2), E, "C#5"), (1, 2, 2, "A4")]
RELAY = [
    [(0, E, "F5"), (E, E, "G5"), (1, E, "A5"), (F(3, 2), E, "C6"), (2, 1, "A5"), (3, 1, "F5")],
    [(0, E, "E5"), (E, E, "F5"), (1, E, "G5"), (F(3, 2), E, "C6"), (2, 2, "G5")],
    [(0, E, "F5"), (E, E, "E5"), (1, E, "D5"), (F(3, 2), E, "F5"), (2, 1, "A5"), (3, E, "G5"), (F(7, 2), E, "F5")],
    [(0, F(3, 2), "D5"), (F(3, 2), E, "F5"), (2, 2, "Bb5")],
    [(0, E, "F5"), (E, E, "G5"), (1, E, "A5"), (F(3, 2), E, "C6"), (2, 1, "A5"), (3, 1, "F5")],
    [(0, E, "E5"), (E, E, "G5"), (1, E, "C6"), (F(3, 2), E, "E6"), (2, 2, "C6")],
    [(0, E, "D6"), (E, E, "C6"), (1, E, "Bb5"), (F(3, 2), E, "A5"), (2, 1, "G5"), (3, 1, "F5")],
    [(0, 1, "E5"), (1, 1, "C#5"), (2, 2, "A4")],
]
BROAD_CADENCE = [(0, 0, 1, "Bb4"), (0, 1, 1, "D5"), (0, 2, 2, "G5"),
                 (1, 0, F(3, 2), "A5"), (1, F(3, 2), E, "E5"), (1, 2, 2, "C#5"),
                 (2, 0, F(3, 2), "F5"), (2, F(3, 2), E, "D5"), (2, 2, 2, "Bb4"),
                 (3, 0, 2, "C#5"), (3, 2, 1, "E5"), (3, 3, 1, "A5")]
#: The call at half speed, still in D minor.
BROAD_CALL = [(bar * 2 + int(beat * 2) // BEATS, (beat * 2) % BEATS, length * 2, name) for bar, beat, length, name in CALL]

trumpets = Clip(0.003, 4, midi("F#3"), midi("D6"))
horns = Clip(0.004, 4, midi("A2"), midi("F5"))
trombones = Clip(0.004, 4, midi("E2"), midi("F4"))
tuba = Clip(0.004, 3, midi("D1"), midi("F3"))
violins = Clip(0.003, 4, midi("G3"), midi("E7"))
gallop = Clip(0.002, 5, midi("G3"), midi("E7"))
chops = Clip(0.003, 4, midi("G3"), midi("E6"))
celli = Clip(0.002, 4, midi("C2"), midi("A4"))
basses = Clip(0.003, 3, midi("C1"), midi("G3"))
choir = Clip(0.004, 3, midi("A2"), midi("A5"))
xylo = Clip(0.0, 4, midi("G3"), midi("C8"))
timp = Clip(0.002, 4, midi("D2"), midi("A3"))
snare = Clip(0.002, 6, HIT, HIT)
cym = Clip(0.0, 3, HIT, HIT)
bd = Clip(0.0, 3, HIT, HIT)

SUNG: dict[tuple[int, int], set[int]] = {}


def play(clip: Clip, a: int, notes, vel: int, shift: int = 0, legato=F(9, 10), mark=True):
    """A tune of (bar, beat, beats, note) from bar a, marking the notes a beat or longer by half bar."""
    for bar, beat, length, name in notes:
        key = midi(name) + shift
        at = T(a + bar) + beat
        accent = 8 if F(beat) in (0, 2) else 0
        clip.note(at, F(length) * legato, key, vel + accent)
        if mark and length >= 1:
            for h in range(int((at) // 2), int((at + length - F(1, 100)) // 2) + 1):
                SUNG.setdefault((h // 2 + 1, h % 2), set()).add(key)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_in(chord: str, lo: str, hi: str) -> int:
    return next(p for p in range(midi(lo), midi(hi) + 1) if p % 12 == NOTE[CHORD[chord][0]])


def clear(voicing: list[int], n: int, half: int) -> list[int]:
    sung = SUNG.get((n, half), set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


def bar_tune(notes_by_bar):
    return [(k, beat, length, name) for k, bar in enumerate(notes_by_bar) for beat, length, name in bar]


def head(chord_root: str, octave: int) -> list[tuple]:
    """The call's first bar, built diatonically on any degree of D minor: root, fifth, seventh, octave."""
    i = MINOR_SCALE.index(chord_root)
    base = midi(f"{chord_root}{octave}")

    def up(steps: int) -> int:
        return base + (NOTE[MINOR_SCALE[(i + steps) % 7]] - NOTE[chord_root]) % 12

    root, fifth, seventh, octave_up = base, up(4), up(6), base + 12
    if chord_root == "A":  # the dominant takes its leading tone's chord, A major with G on top
        fifth, seventh = base + 7, base + 10
    return [(0, 0, E, root), (0, E, E, fifth), (0, 1, 1, seventh), (0, 2, E, octave_up), (0, F(5, 2), E, seventh),
            (0, 3, 1, fifth)]


def play_keys(clip: Clip, a: int, notes, vel: int, legato=F(9, 10)):
    for bar, beat, length, key in notes:
        at = T(a + bar) + beat
        clip.note(at, F(length) * legato, key, vel + (8 if F(beat) in (0, 2) else 0))
        if length >= 1:
            for h in range(int(at // 2), int((at + length - F(1, 100)) // 2) + 1):
                SUNG.setdefault((h // 2 + 1, h % 2), set()).add(key)


# ---- The tunes -------------------------------------------------------------------------------------
a = START["theme"]
play(trumpets, a, CALL, 98)
play(horns, a, CALL, 92)
play(violins, a + 2, REPLY, 94)
play(horns, a + 2, REPLY, 86, shift=-12)
play(violins, a + 4, CALL, 96, shift=12)
play(trombones, a + 4, CALL, 90, shift=-12)
play(trumpets, a + 6, REPLY, 100)
play(violins, a + 6, REPLY, 90, shift=12)
a = START["swap"]  # the same, the parts swapped
play(violins, a, CALL, 96, shift=12)
play(trombones, a, CALL, 88, shift=-12)
play(trumpets, a + 2, REPLY, 98)
play(horns, a + 2, REPLY, 88)
play(trumpets, a + 4, CALL, 96)
play(xylo, a + 4, CALL, 76, shift=12, mark=False)
play(violins, a + 6, REPLY, 94, shift=12)
play(horns, a + 6, REPLY, 86, shift=-12)

a = START["relay"]
play(violins, a, bar_tune(RELAY), 94)
play(xylo, a, bar_tune(RELAY), 80, mark=False)

a = START["rivalry"]
for k, (root, octave, clip) in enumerate([("D", 4, trumpets), ("F", 4, violins), ("G", 4, trumpets), ("A", 4, violins),
                                          ("Bb", 4, trumpets), ("C", 5, violins)]):
    play_keys(clip, a + k, head(root, octave), 96 + 2 * k)
RUN = ["A3", "Bb3", "C#4", "D4", "E4", "F4", "G4", "A4", "Bb4", "C#5", "D5", "E5", "F5", "G5"]
for i, name in enumerate(RUN):
    for clip, shift, vel in ((trumpets, 0, 92), (violins, 12, 90), (xylo, 12, 78)):
        clip.note(T(a + 6) + i * E, E * F(9, 10), midi(name) + shift, vel + i)
for clip, shift, vel in ((trumpets, 0, 110), (violins, 12, 104), (horns, -12, 100)):
    play(clip, a + 6, [(1, 3, 1, "A5")], vel, shift=shift)

a = START["broad"]
play(trumpets, a, BROAD_CALL, 92)
play(horns, a, BROAD_CALL, 84)
play(violins, a, BROAD_CALL, 86, shift=12)
play(trumpets, a + 4, BROAD_CADENCE, 92)
play(violins, a + 4, BROAD_CADENCE, 86, shift=12)
play(horns, a + 4, BROAD_CADENCE, 80, shift=-12)

# ---- The orchestra ---------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    k = n - START[section]
    big = section != "relay"
    for half in (0, 1):
        chord = chord_at(n, 2 * half)
        h = t + 2 * half
        root_low = root_in(chord, "C2", "B2")
        # Basses and tuba: the root, held.
        basses.note(h, F(19, 10), root_low - 12 if root_low - 12 >= midi("C1") else root_low, 92 if big else 80)
        if big:
            tuba.note(h, F(19, 10), root_low if root_low <= midi("F2") else root_low - 12, 90)
        # Celli: driving staccato eighths, the root with an octave kick.
        for i in range(4):
            celli.note(h + i * E, E * F(4, 5), root_low + (12 if i == 2 else 0), 92 if i == 0 else 80)
        # The violins' gallop (eighth and two sixteenths) on chord tones, above the brass.
        if section != "relay" and n not in (START["rivalry"] + 6, START["rivalry"] + 7):
            pool = clear(tones(chord, midi("A4"), midi("A5")), n, half) or tones(chord, midi("A4"), midi("A5"))[:2]
            top, mid = pool[-1], pool[0]
            for beat in (0, 1):
                hi = top if beat == 0 else (pool[-2] if len(pool) > 1 else top)
                gallop.note(h + beat, E * F(9, 10), hi, 88 if beat == 0 else 80)
                gallop.note(h + beat + E, S * F(9, 10), mid, 72)
                gallop.note(h + beat + E + S, S * F(9, 10), mid, 72)
        elif section == "relay":
            v = clear(tones(chord, midi("D4"), midi("A4")), n, half)
            for beat in (E, 1 + E):
                chops.note(h + beat, S, v, 74)
        # Pads: horns in the relay, trombones under the tune, the choir in the broad section.
        if section == "relay":
            horns.note(h, F(19, 10), clear(tones(chord, midi("A3"), midi("F4")), n, half)[:3], 70)
        if section in ("theme", "swap", "broad") and not (section != "broad" and k in (4, 5)) \
                and not (section == "swap" and k in (0, 1)):
            trombones.note(h, F(9, 5), clear(tones(chord, midi("A2"), midi("D4")), n, half)[:3], 80)
        if section == "broad":
            choir.note(h, F(19, 10), clear(tones(chord, midi("A3"), midi("A4")), n, half), 74)
    # Timpani: the root (or nearest tonic or dominant) on the downbeat; boom-boom into the next bar.
    chord = chord_at(n)
    tp = min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == NOTE[CHORD[chord][0]]), default=midi("D2"))
    if section != "relay" or k % 2 == 0:
        timp.note(t, F(1), tp, 104 if big else 86)
    if big:
        late = CHORD[chord_at(n, 2)][0]
        tp2 = min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == NOTE[late]), default=tp)
        timp.note(t + 3, E, tp2, 88)
        timp.note(t + F(7, 2), E, tp2, 96)
    if n in (START["rivalry"] - 1, START["broad"] - 1, END_BAR - 1):
        for i in range(8):
            timp.note(t + 2 + i * S, S, midi("A2"), 80 + 3 * i)
    # Snare: a march in the relay and the rivalry, the backbeat elsewhere, a fill at each eight-bar seam.
    if section in ("relay", "rivalry"):
        for i, (beat, vel) in enumerate(((0, 96), (E + S, 70), (1, 80), (2, 90), (2 + E, 72), (2 + E + S, 72), (3, 84), (3 + E, 70))):
            snare.note(t + beat, S, HIT, vel)
    elif big:
        for beat in (1, 3):
            snare.note(t + beat, S, HIT, 92)
    if n in (START["relay"] - 1, START["broad"] - 1, START["swap"] - 1, END_BAR - 1):
        for i in range(16):
            snare.note(t + 2 + i * F(1, 8), F(1, 8), HIT, 72 + i)
    # Bass drum and cymbals.
    if big:
        for beat in (0, 2):
            bd.note(t + beat, F(1), HIT, 100 if beat == 0 else 88)
    if k == 0:
        cym.note(t, F(2), HIT, 100)

ALL = {"trumpets": trumpets, "horns": horns, "trombones": trombones, "tuba": tuba, "violins": violins,
       "gallop": gallop, "chops": chops, "celli": celli, "basses": basses, "choir": choir, "xylo": xylo,
       "timp": timp, "snare": snare, "cym": cym, "bd": bd}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


def vcsl(path: str) -> str:
    return glob(f"**/VCSL-1.2.2-RC/{path}.sfz")


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"trumpets": 12.0, "horns": 5.0, "trombones": 3.0, "tuba": 2.0, "violins": 8.0, "gallop": 4.0, "chops": 2.0,
        "celli": 3.0, "basses": 2.0, "choir": 0.0, "xylo": 4.0, "timp": 3.0, "snare": 9.0, "cym": 10.0, "bd": 5.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"theme": 0.85, "relay": 0.8, "rivalry": 0.85, "broad": 0.85, "swap": 0.85}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM) + (
    f"\n  - {{id: ring, from: {{bar: {END_BAR}, beat: 1}}, to: {{bar: {RING_END}, beat: 1}}, energy: 0.1, density: 0.0,"
    " role: 'silence: the loop tail, the reverb rings into it and is added onto bar 1'}")
harmony = "\n".join(f"    - {{bar: {i // 2 + 1}, beat: {1 + 2 * (i % 2)}, chord: '{c}'}}"
                    for i, c in enumerate(HALVES) if i == 0 or c != HALVES[i - 1] or i % 2 == 0)

score = f"""schema: ambition.musicir.v3
id: super_smash_siblings_grand_symphony
title: The Distance Starts Losing - Grand Symphony
description: >-
  The Super Smash Siblings grand symphony, built on the main theme's
  sibling call: D minor at 152 for a full orchestra, a steady stage loop.
  The call and a soaring reply in the brass over galloping strings; a
  relay for violins and xylophone; a rivalry where trumpets and violins top
  each other a step at a time; the call at half speed with the choir under
  it; the call and reply again with the parts swapped. Generated by
  dev/compose_super_smash_siblings_grand_symphony.py: edit that, not this file.
notes:
  - 'Form: theme 1-8, relay 9-16, rivalry 17-24, broad 25-32, swap 33-40, ring 41-42 (the silent loop tail).'
  - 'The sibling call comes from super_smash_siblings_theme; every other melody is original.'
seed: 2026120516
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: D, mode: minor}}
end: {{bar: {RING_END}, beat: 1}}
form:
{form}
harmony:
  events:
{harmony}
instruments:
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 104, pan: 72, expression: 108, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 100, pan: 58, expression: 104, {sfz("orchestra.horns_sustain")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 100, pan: 80, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 100, pan: 76, expression: 104, {sfz("orchestra.tuba_sustain")}}}
  - {{name: violins, group: violins, program: violin, volume: 104, pan: 40, expression: 108, {sfz("strings.violins_1")}}}
  - {{name: gallop, group: gallop, program: string_ensemble_1, volume: 100, pan: 36, expression: 104, {sfz("strings.violins_1_staccato")}}}
  - {{name: chops, group: chops, program: string_ensemble_1, volume: 100, pan: 54, expression: 104, {sfz("strings.violins_2_staccato")}}}
  - {{name: celli, group: celli, program: cello, volume: 104, pan: 66, expression: 106, {sfz("strings.celli_staccato")}}}
  - {{name: basses, group: basses, program: contrabass, volume: 104, pan: 70, expression: 106, {sfz("strings.basses")}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 100, pan: 64, expression: 104, {sfz("vpo.choir")}}}
  - {{name: xylo, group: xylo, program: xylophone, volume: 96, pan: 30, expression: 100, {glob("**/VSCO-2-CE-SFZ/Xylophone.sfz")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 106, {sfz("vpo.timpani_hit")}}}
  - {{name: snare, group: snare, is_drum: true, volume: 100, pan: 58, expression: 104, {vcsl("Membranophones/Struck Membranophones/Legacy Snares - drum3_marching")}}}
  - {{name: cym, group: cym, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Idiophones/Struck Idiophones/Clash Cymbals 1")}}}
  - {{name: bd, group: bd, is_drum: true, volume: 104, pan: 64, expression: 106, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("trumpets", 150, 0.22, 2.0, 11000, 0.25)}
{chain("horns", 90, 0.26, 2.2, 5000, 0.1)}
{chain("trombones", 70, 0.24, 2.2, 5000, 0.35)}
{chain("tuba", 30, 0.18, 2.0, 2500, 0.2)}
{chain("violins", 200, 0.26, 2.2, 10000, -0.3)}
{chain("gallop", 200, 0.2, 1.8, 10000, -0.4)}
{chain("chops", 200, 0.2, 1.8, 7000, -0.1)}
{chain("celli", 60, 0.2, 1.8, 4000, 0.2)}
{chain("basses", 30, 0.2, 2.0, 2500, 0.25)}
{chain("choir", 150, 0.32, 2.6, 7000, 0.0)}
{chain("xylo", 400, 0.24, 1.8, 10000, -0.5)}
{chain("timp", 40, 0.22, 2.2, 4000, 0.0)}
{chain("snare", 150, 0.18, 1.6, 10000, -0.1)}
{chain("cym", 300, 0.24, 2.4, 12000, 0.0)}
{chain("bd", 25, 0.22, 2.0, 2500, 0.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3000, q: 0.8, db: -3.0}}
          - {{type: peak, hz: 7500, q: 0.7, db: 2.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.2, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [gallop, chops, celli, basses, tuba, trombones, timp, snare, cym, bd]
    tune: [trumpets, horns, violins, choir, xylo]
  sections:
    - {{id: symphony, form: [{", ".join(n for n, _, _ in FORM)}], loop: true, tail: ring}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
