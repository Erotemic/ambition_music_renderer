"""Allez, Quison!: the cooking contest in the Kitchen Arena. Writes its MusicIR v3 score:

    python3 dev/compose_allez_quison.py scores/active/allez_quison.music.yaml

Jon, 2026-12-26: "Maybe we need some custom music for Kitchen Arena." The
title is mine: it is what Chairman Quison shouts to start a contest.

Kitchen funk in D Dorian at 126 BPM, straight time. A shamisen has the tune
and a small horn section answers it, as a cook and a panel of judges do. The
kitchen is in the band: a knife on a board (woodblock), a struck pan (brake
drum) and a shaker for the sizzle. It is a parody of a television contest's
mood, not of any show's music. Every melody here is original.

The hook is a cut of the knife. Its rhythm is chop, chop, chop, then three
quick ones, then a rest: 3+3+2 sixteenths and a run. The board plays the
same rhythm under it. The B natural (the Dorian sixth) keeps it cheerful.

One cycle of 40 bars, 76 seconds, with no intro and no ending. The groove
runs through every bar; the last bar runs up into bar 1.
  hook      1-8    the shamisen, the horns in its rests
  hook_2    9-16   the tenor sax joins below; a second ending
  walk     17-24   the horns take a tune built from the hook, round the fifths,
                   over a ride cymbal and longer clavinet chords
  orders   25-32   the board and the shamisen trade bars with the horns, which climb
  hook_3   33-40   the trumpets cut with the shamisen, the sax sings a slow line
                   under them, then the run home
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 126
OUT = Path(sys.argv[1])
rng = random.Random(1993)

NOTE = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap.
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, TOM_LO, TOM_MID, TOM_HI = 36, 38, 42, 46, 49, 51, 41, 45, 48


def midi(name: str) -> int:
    return 12 * (int(name[-1]) + 1) + NOTE[name[:-1]]


def frac(beats) -> str:
    value = F(round(F(beats) * 960), 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, jitter: int = 0):
        self.events: list[tuple] = []
        self.drift = drift
        self.jitter = jitter

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at = max(F(0), at + F(rng.uniform(-self.drift, self.drift)).limit_denominator(960))
        vel = max(1, min(127, int(vel + rng.randint(-self.jitter, self.jitter))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur).limit_denominator(960), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def line(self, first_bar, bars, vel, octave=0, short=1.0):
        """Bars of (beat, length, note) rows."""
        for i, row in enumerate(bars):
            for at, dur, name in row:
                self.note(bar(first_bar + i) + at, dur * short, midi(name) + 12 * octave, vel + (6 if at == 0 else 0))

    def yaml(self) -> str:
        rows = []
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(map(str, pitches)) + "]"
            rows.append(f"              - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(rows)


def bar(n: int) -> float:
    return (n - 1) * 4.0


shamisen = Clip(0.004, 4)
sax = Clip(0.005, 3)
trumpets = Clip(0.004, 3)
bones = Clip(0.004, 3)
clav = Clip(0.004, 6)
bass = Clip(0.003, 4)
kit = Clip(0.003, 4)
board = Clip(0.003, 7)
pan = Clip(0.003, 5)
sizzle = Clip(0.005, 8)
gong = Clip()

# ---- Harmony -----------------------------------------------------------------------
HOOK = ["Dm7", "Dm7", "G7", "G7", "Dm7", "Dm7", "Bb7", "A7"]
WALK = ["Gm7", "C7", "Fmaj7", "Bbmaj7", "Em7b5", "A7", "Dm7", "A7"]
ORDERS = ["Dm7", "Dm7", "F7", "F7", "G7", "G7", "Bb7", "A7"]
#: The second hook ends on a D7, which is the way into the walk.
CHORDS = HOOK + HOOK[:7] + ["D7"] + WALK + ORDERS + HOOK
#: The clavinet's grip: thirds and sevenths, close together, below the shamisen.
GRIP = {"Dm7": ["F3", "A3", "C4"], "G7": ["F3", "B3", "D4"], "Bb7": ["F3", "Ab3", "D4"], "A7": ["G3", "C#4", "E4"],
        "Gm7": ["F3", "Bb3", "D4"], "C7": ["E3", "Bb3", "C4"], "Fmaj7": ["E3", "A3", "C4"], "Bbmaj7": ["F3", "A3", "D4"],
        "Em7b5": ["G3", "Bb3", "D4"], "F7": ["Eb3", "A3", "C4"], "D7": ["F#3", "A3", "C4"]}
#: root, fifth, octave approach
ROOT = {"Dm7": "D2", "G7": "G1", "Bb7": "Bb1", "A7": "A1", "Gm7": "G1", "C7": "C2", "Fmaj7": "F1", "Bbmaj7": "Bb1",
        "Em7b5": "E1", "F7": "F1", "D7": "D2"}
FIFTH = {"Em7b5": 6}
SEVENTH = {"Fmaj7": 11, "Bbmaj7": 11}

# ---- The hook ----------------------------------------------------------------------
#: The knife: chop, chop, chop, then a quick three, then the rest.
KNIFE = (0.0, 0.75, 1.5, 2.0, 2.25, 2.5)


def cut(*names):
    lengths = (0.7, 0.7, 0.45, 0.23, 0.23, 0.6)
    return [(at, dur, n) for at, dur, n in zip(KNIFE, lengths, names)]


HOOK_TUNE = [
    cut("A4", "C5", "D5", "C5", "B4", "A4"),
    [(1.0, 0.45, "G4"), (1.5, 0.95, "A4"), (2.5, 0.45, "F4"), (3.0, 0.9, "D4")],
    cut("B4", "D5", "F5", "E5", "D5", "B4"),
    [(1.0, 0.45, "A4"), (1.5, 0.95, "B4"), (2.5, 0.45, "D5"), (3.0, 0.9, "G4")],
    cut("A4", "C5", "D5", "C5", "D5", "F5"),
    [(1.0, 0.45, "E5"), (1.5, 0.95, "D5"), (2.5, 0.45, "C5"), (3.0, 0.9, "A4")],
    cut("Bb4", "D5", "F5", "D5", "C5", "Ab4"),
    [(0.0, 0.7, "G4"), (0.75, 0.7, "A4"), (1.5, 1.4, "C#5"), (3.0, 0.45, "E5"), (3.5, 0.45, "C#5")],
]
#: The second time it comes home on D before the horns take over.
HOOK_HOME = [
    cut("Bb4", "D5", "F5", "D5", "C5", "Ab4"),
    [(0.0, 0.7, "A4"), (0.75, 0.7, "C5"), (1.5, 1.4, "D5")],
]
#: The last bar of the cycle: a run up the A7 that lands on bar 1.
HOOK_RUN = [
    cut("Bb4", "D5", "F5", "D5", "C5", "Ab4"),
    [(0.0, 0.7, "G4"), (0.75, 0.7, "A4"), (1.5, 0.45, "C#5"), (2.0, 0.45, "E5"), (2.5, 0.23, "D5"), (2.75, 0.23, "C#5"),
     (3.0, 0.45, "E4"), (3.5, 0.23, "F4"), (3.75, 0.23, "G4")],
]

shamisen.line(1, HOOK_TUNE, 100)
shamisen.line(9, HOOK_TUNE[:6] + HOOK_HOME, 102)
shamisen.line(33, HOOK_TUNE[:6] + HOOK_RUN, 104)
sax.line(9, HOOK_TUNE[:6] + HOOK_HOME, 84, octave=-1)
#: The third time the sax leaves the tune and sings a slow line of its own under it.
SAX_UNDER = [
    [(0.0, 1.9, "D4"), (2.0, 1.9, "C4")], [(0.0, 2.9, "A3"), (3.0, 0.9, "C4")],
    [(0.0, 1.9, "B3"), (2.0, 1.9, "D4")], [(0.0, 2.9, "F4"), (3.0, 0.9, "D4")],
    [(0.0, 1.9, "F4"), (2.0, 1.9, "D4")], [(0.0, 2.9, "C4"), (3.0, 0.9, "A3")],
    [(0.0, 1.9, "D4"), (2.0, 1.9, "Ab3")], [(0.0, 1.9, "G3"), (2.0, 1.4, "C#4")],
]
sax.line(33, SAX_UNDER, 92)

# ---- The horns ----------------------------------------------------------------------
STAB = {"Dm7": (["A4", "D5"], ["F3", "C4"]), "G7": (["B4", "D5"], ["F3", "G3"]), "Bb7": (["Bb4", "D5"], ["F3", "Ab3"]),
        "A7": (["A4", "C#5"], ["E3", "G3"]), "F7": (["A4", "C5"], ["F3", "Eb4"])}


def stab(n, beats, vel=92, dur=0.2):
    high, low = STAB[CHORDS[n - 1]]
    for at in beats:
        trumpets.note(bar(n) + at, dur, high, vel)
        bones.note(bar(n) + at, dur, low, vel - 4)


# In the hook the judges nod in the rest that ends each cut, and once at the start of the reply.
for start in (1, 9, 33):
    for i in (0, 2, 4, 6):
        stab(start + i, (3.25, 3.5), 88 if start == 1 else 94)
    for i in (1, 3, 5):
        stab(start + i, (0.0,), 86 if start == 1 else 92)
# The last time the trumpets cut with the shamisen.
for i in (0, 2, 4, 6):
    trumpets.line(33 + i, [HOOK_TUNE[i]], 82, short=0.6)

#: The walk: the hook's rise of a third and a step, stretched and carried down the fifths.
WALK_TUNE = [
    [(0.0, 0.95, "Bb4"), (1.0, 0.45, "D5"), (1.5, 1.4, "F5"), (3.0, 0.45, "D5"), (3.5, 0.45, "C5")],
    [(0.0, 0.7, "E5"), (0.75, 0.7, "D5"), (1.5, 1.4, "C5"), (3.0, 0.45, "Bb4"), (3.5, 0.45, "G4")],
    [(0.0, 0.95, "A4"), (1.0, 0.45, "C5"), (1.5, 1.4, "E5"), (3.0, 0.45, "C5"), (3.5, 0.45, "A4")],
    [(0.0, 0.7, "D5"), (0.75, 0.7, "C5"), (1.5, 1.4, "A4"), (3.0, 0.45, "F4"), (3.5, 0.45, "A4")],
    [(0.0, 0.95, "G4"), (1.0, 0.45, "Bb4"), (1.5, 1.4, "D5"), (3.0, 0.45, "Bb4"), (3.5, 0.45, "D5")],
    [(0.0, 0.7, "C#5"), (0.75, 0.7, "E5"), (1.5, 1.4, "G5"), (3.0, 0.45, "E5"), (3.5, 0.45, "C#5")],
    [(0.0, 0.7, "D5"), (0.75, 0.7, "F5"), (1.5, 0.95, "A5"), (2.5, 0.45, "F5"), (3.0, 0.9, "D5")],
    [(0.0, 0.7, "C#5"), (0.75, 0.7, "B4"), (1.5, 1.4, "A4")],
]
horn_lead = Clip(0.005, 3)
horn_lead.line(17, WALK_TUNE, 92)
sax.line(17, WALK_TUNE, 88, octave=-1)
# The shamisen keeps chopping behind them, on two notes of each chord.
for i, name in enumerate(WALK):
    n = 17 + i
    low, high = midi(GRIP[name][1]) + 12, midi(GRIP[name][2]) + 12
    for at in ((2.0, 2.25, 2.5) if i % 2 == 0 else (2.0, 2.25, 2.5, 3.25, 3.5)):
        shamisen.note(bar(n) + at, 0.2, high if at in (2.25, 3.5) else low, 76)

# The orders: a bar of knife work, then a bar of horns shouting the next one.
ORDER_LICKS = {
    25: [(0.0, 0.23, "D5"), (0.25, 0.23, "C5"), (0.5, 0.45, "A4"), (1.0, 0.23, "D5"), (1.25, 0.23, "C5"), (1.5, 0.45, "A4"),
         (2.0, 0.45, "G4"), (2.5, 0.45, "A4"), (3.0, 0.7, "D4")],
    27: [(0.0, 0.23, "C5"), (0.25, 0.23, "A4"), (0.5, 0.45, "F4"), (1.0, 0.23, "Eb5"), (1.25, 0.23, "C5"), (1.5, 0.45, "A4"),
         (2.0, 0.45, "C5"), (2.5, 0.45, "Eb5"), (3.0, 0.7, "F5")],
    29: [(0.0, 0.23, "D5"), (0.25, 0.23, "B4"), (0.5, 0.45, "G4"), (1.0, 0.23, "F5"), (1.25, 0.23, "D5"), (1.5, 0.45, "B4"),
         (2.0, 0.45, "D5"), (2.5, 0.45, "E5"), (3.0, 0.7, "F5")],
}
for n, row in ORDER_LICKS.items():
    shamisen.line(n, [row], 100)
for n in (26, 28, 30):
    stab(n, (0.0, 0.75), 98, 0.3)
# Then they shout the order back, each time a step higher.
for n, names in ((26, ("A4", "C5", "D5", "C5", "D5")), (28, ("C5", "Eb5", "F5", "Eb5", "F5")), (30, ("D5", "F5", "G5", "F5", "G5"))):
    for at, dur, name in zip((1.5, 2.0, 2.25, 2.5, 3.25), (0.4, 0.2, 0.2, 0.6, 0.5), names):
        trumpets.note(bar(n) + at, dur, name, 100)
        bones.note(bar(n) + at, dur, midi(name) - 12, 94)
for i in (31, 32):
    stab(i, (0.0, 0.75, 1.5, 2.5, 3.0) if i == 31 else (0.0, 0.75, 1.5), 100, 0.28)
shamisen.line(31, [cut("Bb4", "D5", "F5", "D5", "F5", "Ab5")], 102)
shamisen.line(32, [[(0.0, 0.7, "G5"), (0.75, 0.7, "E5"), (1.5, 0.95, "C#5"), (2.5, 0.23, "B4"), (2.75, 0.23, "C#5"),
                    (3.0, 0.45, "E4"), (3.5, 0.23, "F4"), (3.75, 0.23, "G4")]], 102)
gong.note(bar(25), 4.0, 60, 70)

# ---- The rhythm section -------------------------------------------------------------
for n in range(1, 41):
    t = bar(n)
    name = CHORDS[n - 1]
    after = CHORDS[n % 40]
    root = midi(ROOT[name])
    fifth = root + FIFTH.get(name, 7)
    seventh = root + SEVENTH.get(name, 10)
    even = n % 2 == 0
    # Bass: the one, a sixteenth push, and an octave pop; the last beat steps to the next root.
    bass.note(t, 0.6, root, 108)
    bass.note(t + 0.75, 0.2, root, 88)
    bass.note(t + 1.5, 0.3, root + 12, 100)
    bass.note(t + 2.25, 0.2, seventh, 90)
    bass.note(t + 2.5, 0.4, fifth, 98)
    target = midi(ROOT[after])
    if n % 4 == 0:
        way = 1 if target > root else -1
        for i in range(4):
            bass.note(t + 3 + i / 4, 0.2, target - way * (4 - i) if i else fifth, 88 + 4 * i)
    elif target == root:
        bass.note(t + 3.25, 0.2, seventh, 88)
        bass.note(t + 3.5, 0.4, root + 12, 98)
    else:
        step = 1 if target < root else -1
        bass.note(t + 3.0, 0.4, fifth, 92)
        bass.note(t + 3.5, 0.4, target + step * (1 if even else 2), 96)
    # Clavinet: sixteenths around the backbeat, with the one left open.
    # In the walk it comps longer chords off the beat; in the orders it leaves the horns their bars.
    walking, trading = 17 <= n <= 24, 25 <= n <= 32
    if walking:
        for at, dur, vel in ((0.5, 0.4, 82), (1.75, 0.7, 86), (3.25, 0.2, 70), (3.5, 0.35, 78)):
            clav.note(t + at, dur, GRIP[name], vel)
    else:
        for at, vel in ((0.5, 80), (0.75, 60), (1.25, 72), (1.75, 84), (2.75, 78), (3.25, 62), (3.75, 74)):
            if even and (at == 0.75 or trading and at in (1.75, 2.75, 3.25)):
                continue
            clav.note(t + at, 0.18, GRIP[name], vel)
    # Kit.
    for at in (0.0, 0.75, 2.5) if not even else (0.0, 1.75, 2.5, 3.25):
        kit.note(t + at, 0.2, KICK, 108 if at == 0 else 94)
    kit.note(t + 1, 0.2, SNARE, 106)
    kit.note(t + 3, 0.2, SNARE, 108)
    for at in (1.75, 2.25) if not even else (0.75, 2.25):
        kit.note(t + at, 0.1, SNARE, 34)
    for i in range(8):
        at = i / 2
        if even and i == 7:
            kit.note(t + at, 0.4, OPEN_HAT, 78)
        else:
            kit.note(t + at, 0.1, RIDE if walking else HAT, (78 if i % 2 == 0 else 58) if walking else 88 if i % 2 == 0 else 70)
    # The sizzle: a shaker in sixteenths.
    for i in range(16):
        sizzle.note(t + i / 4, 0.12, 60, (74, 44, 60, 50)[i % 4])
    # The board plays the knife's rhythm, and fills the rests with finer cuts.
    # In the replies it follows the reply; behind the walk it minces in even eighths.
    if walking:
        for i in range(8):
            board.note(t + i / 2, 0.1, 62 if i % 2 else 60, 78 if i % 4 == 0 else 60)
    else:
        for at in KNIFE if not even or n in (8, 16, 32, 40) else (0.0, 1.0, 1.5, 2.5, 3.0):
            board.note(t + at, 0.1, 60 if at < 2 else 62, 92 if at < 2 else 80)
    if n % 4 == 0 or 25 <= n <= 31 and not even:
        for i in range(4):
            board.note(t + 3 + i / 4, 0.1, 62 if i % 2 else 60, 66 + 8 * i)
    # The pan: the "and" of four, and a flourish at the end of a phrase.
    pan.note(t + 3.5, 0.3, 60, 76)
    if n % 4 == 2:
        pan.note(t + 0.5, 0.3, 61, 64)
for n in (1, 17, 25, 33):
    kit.note(bar(n), 1.0, CRASH, 84)
for n in (8, 16, 24, 32, 40):
    for i, (drum, vel) in enumerate(((TOM_HI, 84), (TOM_HI, 74), (TOM_MID, 90), (TOM_LO, 98))):
        kit.note(bar(n) + 3 + i / 4, 0.2, drum, vel)

# ---- The score ----------------------------------------------------------------------
VCSL = "'**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/%s.sfz'"


def sfz(source: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, {source}}}"


SWAG = ("tuning_correction: {mode: curve, interpolation: linear, points: {E1: 0, F1: 4, A1: -2, C2: -11, D2: -14, E2: -13, D3: -12}}, "
        + sfz("sfz_glob: '**/Swagbass/Swagbass/swagbass_clean.sfz', settings: {fold_to_range: false}"))
#: Set from each group's measured level: the tune in front, then the drums and bass, the kitchen inside the kit.
GAIN = {"shamisen": 5.0, "sax": 10.0, "horn_lead": 20.0, "stabs": 14.0, "clav": 0.0, "bass": 21.0, "drums": 14.0, "board": 20.0,
        "pan": 24.0, "sizzle": 14.0, "gong": 22.0}
#: The sampled shamisen is flat, and each string by its own amount: measured note by note in a render.
SHAMISEN_TUNING = ("tuning_correction: {mode: curve, interpolation: linear, max_abs_cents: 50, points: {62: 25, 64: -5, 65: 20, 67: 25, 68: 25, "
                   "69: 10, 70: 10, 71: 5, 72: 27, 73: 25, 74: 35, 75: 42, 76: -17, 77: -5, 79: 25, 80: 25}}, ")
CLIPS = [
    ("shamisen", "shamisen", "program: shamisen", SHAMISEN_TUNING + "instrument_backend: {kind: soundfont, renderer: fluidsynth-cli, library_ref: japan.shamisen}", shamisen),
    ("sax", "sax", "program: tenor_sax", sfz("library_ref: winds.tenor_sax"), sax),
    ("horn_lead", "horn_lead", "program: trumpet", sfz("library_ref: orchestra.trumpets_sustain"), horn_lead),
    ("trumpets", "stabs", "program: trumpet", sfz("library_ref: orchestra.trumpets_staccato"), trumpets),
    ("bones", "stabs", "program: trombone", sfz("library_ref: orchestra.trombones_staccato"), bones),
    ("clav", "clav", "program: clavinet", "instrument_backend: {kind: surge, patch: 'Luna/Keys/Clavish'}", clav),
    ("bass", "bass", "program: fingered_bass", SWAG, bass),
    ("kit", "drums", "is_drum: true", sfz("library_ref: drums.muldjord, settings: {render_timeout_s: 900}"), kit),
    ("board", "board", "is_drum: true", sfz("sfz_glob: " + VCSL % "Woodblock"), board),
    ("pan", "pan", "is_drum: true", sfz("sfz_glob: " + VCSL % "Brake Drum"), pan),
    ("sizzle", "sizzle", "is_drum: true", sfz("sfz_glob: " + VCSL % "Shaker, Large"), sizzle),
    ("gong", "gong", "is_drum: true", sfz("sfz_glob: " + VCSL % "Gong 1"), gong),
]
instruments = "\n".join(f"  - {{name: {n}, group: {g}, {p}, volume: 104, pan: 64, expression: 110, {b}}}" for n, g, p, b, _ in CLIPS)
parts = "\n".join(f"  - id: {n}_part\n    instrument: {n}\n    voices:\n      - id: {n}_main\n        clips:\n"
                  f"          - id: {n}_all\n            at: {{bar: 1, beat: 1}}\n            events:\n{c.yaml()}" for n, *_, c in CLIPS)
FAST = "{processor: compressor, threshold_db: -26.0, ratio: 5.0, attack_ms: 0.5, release_ms: 60.0}"
CHAIN = {
    "shamisen": ["{processor: highpass, cutoff_hz: 140}", "{processor: parametric_eq, bands: [{type: peak, hz: 3200, q: 0.9, db: -2.5}]}",
                 "{processor: compressor, threshold_db: -24.0, ratio: 2.6, attack_ms: 4.0, release_ms: 110.0}",
                 "{processor: reverb, wet: 0.12, decay_seconds: 1.1}"],
    "sax": ["{processor: highpass, cutoff_hz: 110}", "{processor: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 8.0, release_ms: 110.0}",
            "{processor: reverb, wet: 0.14, decay_seconds: 1.1}"],
    "horn_lead": ["{processor: highpass, cutoff_hz: 160}", "{processor: lowpass, cutoff_hz: 7000}", "{processor: reverb, wet: 0.16, decay_seconds: 1.2}"],
    "stabs": ["{processor: highpass, cutoff_hz: 130}", "{processor: lowpass, cutoff_hz: 7500}",
              "{processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 3.0, release_ms: 80.0}", "{processor: reverb, wet: 0.16, decay_seconds: 1.2}"],
    "clav": ["{processor: highpass, cutoff_hz: 180}", "{processor: lowpass, cutoff_hz: 5200}", "{processor: reverb, wet: 0.07, decay_seconds: 0.7}"],
    "bass": ["{processor: highpass, cutoff_hz: 34}", "{processor: compressor, threshold_db: -24.0, ratio: 3.2, attack_ms: 12.0, release_ms: 100.0}"],
    "drums": ["{processor: highpass, cutoff_hz: 35}", "{processor: compressor, threshold_db: -20.0, ratio: 3.0, attack_ms: 10.0, release_ms: 80.0}",
              "{processor: reverb, wet: 0.08, decay_seconds: 0.8}"],
    "board": ["{processor: highpass, cutoff_hz: 250}", FAST, "{processor: reverb, wet: 0.1, decay_seconds: 0.7}"],
    "pan": ["{processor: highpass, cutoff_hz: 300}", FAST, "{processor: lowpass, cutoff_hz: 6500}", "{processor: reverb, wet: 0.14, decay_seconds: 1.0}"],
    "sizzle": ["{processor: highpass, cutoff_hz: 1500}", FAST],
    "gong": ["{processor: highpass, cutoff_hz: 60}", "{processor: reverb, wet: 0.15, decay_seconds: 2.0}"],
}
PLACE = {"shamisen": -0.1, "sax": 0.15, "stabs": 0.3, "horn_lead": 0.12, "clav": -0.4, "board": 0.45, "pan": -0.5, "sizzle": 0.35}
groups = "\n".join(f"    {g}:\n      chain:\n" + "".join(f"        - {step}\n" for step in chain)
                   + f"        - {{processor: gain, gain_db: {GAIN[g]}}}"
                   + (f"\n        - {{processor: balance, position: {PLACE[g]}}}" if g in PLACE else "") for g, chain in CHAIN.items())
write_score(OUT, f"""schema: ambition.musicir.v3
id: allez_quison
title: Allez, Quison!
description: >-
  Kitchen funk for the Kitchen Arena's cooking contests: D Dorian at 126 BPM.
  A shamisen has the hook and a horn section answers it; a knife on a board, a
  struck pan and a shaker play in the band. One cycle of 40 bars with no intro
  or ending. Generated by dev/compose_allez_quison.py: edit that, not this file.
notes:
  - 'The whole file loops: the last bar runs up into bar 1.'
seed: 1993
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: D minor
end: {{bar: 41, beat: 1}}
form:
  - {{id: hook, from: {{bar: 1, beat: 1}}, to: {{bar: 9, beat: 1}}, energy: 0.7, density: 0.65, loopable: true, role: 'the shamisen hook, the horns in its rests'}}
  - {{id: hook_2, from: {{bar: 9, beat: 1}}, to: {{bar: 17, beat: 1}}, energy: 0.75, density: 0.7, loopable: true, role: 'the hook with the tenor sax'}}
  - {{id: walk, from: {{bar: 17, beat: 1}}, to: {{bar: 25, beat: 1}}, energy: 0.75, density: 0.7, loopable: true, role: 'the horns, round the fifths'}}
  - {{id: orders, from: {{bar: 25, beat: 1}}, to: {{bar: 33, beat: 1}}, energy: 0.8, density: 0.7, loopable: true, role: 'the knife and the horns trade bars'}}
  - {{id: hook_3, from: {{bar: 33, beat: 1}}, to: {{bar: 41, beat: 1}}, energy: 0.8, density: 0.75, loopable: true, role: 'the hook, and the run into bar 1'}}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(CHORDS)}]
instruments:
{instruments}
parts:
{parts}
processing:
  groups:
{groups}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 28}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 20.0, release_ms: 150.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
""")
print(f"wrote {OUT}: 40 bars, {160 * 60 / BPM:.0f} s")
