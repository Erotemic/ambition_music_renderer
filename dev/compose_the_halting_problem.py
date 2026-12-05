"""The Halting Problem: the Tape Room of the Automaton dimension, where the
Head runs on its rail over the tape. Piano-led hard rock in C minor. Writes
its MusicIR v3 score:

    python3 dev/compose_the_halting_problem.py scores/active/the_halting_problem.music.yaml

Jon, 2026-12-04: Glider Gun and Busy Beaver "are really good automaton
dimension songs, and we need to build more songs for the automaton
dimension with these sort of vibes." So: a driving tempo, a riff that
repeats like a machine, a hook, and a machine that writes the riff.

The machine is the four-state busy beaver (Brady's champion):

    A0 -> 1RB   A1 -> 1LB   B0 -> 1LA   B1 -> 0LC
    C0 -> 1R halt   C1 -> 1LD   D0 -> 1RD   D1 -> 0RA

From a blank tape it takes 107 steps, writes thirteen ones and halts. One
step is one sixteenth. The piano's right hand is the Head: where it stands
on the tape is the note (a cell to the right is a step up the scale, cell 0
is C5). A step that writes a new mark is accented, and the guitars hit a
power chord with the kick; a step that rubs a mark out is a ghost note. So
the run is seven bars, and it halts on the last sixteenth but five of the
seventh: the band stops with it. Then the eighth bar reads the tape out,
left to right, a sixteenth a cell: one, a blank, and twelve ones, which is
a fill. Eight bars: the riff. Every run of the machine is the same, so the
riff repeats exactly, "without one bad step".

The bridge is a machine that never halts: a binary counter, whose carries
make rhythms of their own. The band decides for it.

The hook (original) rises a sixth by the chord and steps down to rest; its
fourth bar is the Head parked on C.

Form, 4/4 at 152 BPM:
  intro       1-8    the run on the piano alone; the band joins on the readout.
  run         9-24   the machine's riff twice, all in. (loop start)
  table       25-40  the hook on the lead, twin under it the second time;
                     String Cyborgs tick the chord.
  run again   41-56  the riff twice, the lead holding a line over it.
  undecidable 57-64  the counter on the piano, half time; it is cut off.
  last run    65-72  the riff, double kick; its readout leads back to bar 9.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 152
OUT = Path(sys.argv[1])
rng = random.Random(107)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


#: Jon hears high lead guitar as piercing: no lead note above A5.
TOP = midi("A5")

CHORD_PCS = {"Cm": {0, 3, 7}, "Ab": {8, 0, 3}, "Fm": {5, 8, 0}, "G": {7, 11, 2}, "Bb": {10, 2, 5}, "Eb": {3, 7, 10}}
ROOTS = {"Cm": "C2", "Ab": "Ab1", "Fm": "F2", "G": "G1", "Bb": "Bb1", "Eb": "Eb2"}
#: C natural minor. Over G the B is natural (harmonic minor); over Ab the D
#: is flat, so the Head never sounds D against the guitars' E-flat.
MINOR = [0, 2, 3, 5, 7, 8, 10]


def scale_for(chord: str) -> list[int]:
    if chord == "G":
        return [11 if pc == 10 else pc for pc in MINOR]
    if chord == "Ab":
        return [1 if pc == 2 else pc for pc in MINOR]
    return MINOR


def degree(pitch: int, steps: int, chord: str) -> int:
    """`steps` scale steps from `pitch` (C5 is a step of the scale)."""
    scale = scale_for(chord)
    direction = 1 if steps > 0 else -1
    for _ in range(abs(steps)):
        pitch += direction
        while pitch % 12 not in scale:
            pitch += direction
    return pitch


def frac(beats) -> str:
    """Beats as a fraction of a whole note on whole ticks of ppq 960."""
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
        self.events.append((at, F(dur), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def bar(n: int) -> float:
    return (n - 1) * 4.0


piano_rh = Clip(jitter_ms=3, vel_jitter=4)
piano_lh = Clip(jitter_ms=3, vel_jitter=3)
rhythm_l = Clip(jitter_ms=4, vel_jitter=4)
rhythm_r = Clip(jitter_ms=4, vel_jitter=4)
lead = Clip(jitter_ms=2, vel_jitter=3)
twin = Clip(jitter_ms=3, vel_jitter=3)
bass = Clip(jitter_ms=3, vel_jitter=3)
cyborg = Clip(jitter_ms=1, vel_jitter=3)
kit = Clip(jitter_ms=2, vel_jitter=4)
rhythms = (rhythm_l, rhythm_r)


def both(at, dur, pitches, vel):
    for r in rhythms:
        r.note(at, dur, pitches, vel)


def power(root: int) -> list[int]:
    return [root, root + 7, root + 12]


# ---- The machine ---------------------------------------------------------------------------
TABLE = {("A", 0): (1, 1, "B"), ("A", 1): (1, -1, "B"), ("B", 0): (1, -1, "A"), ("B", 1): (0, -1, "C"),
         ("C", 0): (1, 1, "H"), ("C", 1): (1, -1, "D"), ("D", 0): (1, 1, "D"), ("D", 1): (0, 1, "A")}


def run_machine():
    tape, pos, state, trace = {}, 0, "A", []
    while state != "H":
        read = tape.get(pos, 0)
        write, move, state = TABLE[(state, read)]
        trace.append((pos, read, write))
        tape[pos] = write
        pos += move
    return trace, tape


TRACE, TAPE = run_machine()
assert len(TRACE) == 107 and sum(TAPE.values()) == 13, "the four-state busy beaver: 107 steps, thirteen ones"
CELLS = sorted(TAPE)
READOUT = [TAPE[c] for c in CELLS]
#: The phrase's chords, a bar each; the eighth bar is the readout.
PHRASE = ["Cm", "Cm", "Ab", "Ab", "Fm", "Fm", "G", "G"]

# ---- Drums (GM keys of the Muldjord kit) ---------------------------------------------------
KICK, SNARE, HAT, OPEN_HAT, CRASH, CHINA, RIDE, RIDE_BELL, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 52, 51, 53, 41, 45, 48


def backbeat(n: int, ride=True):
    t = bar(n)
    for beat in (1, 3):
        kit.note(t + beat, 0.12, SNARE, 118)
    for i in range(8):
        if ride:
            kit.note(t + 0.5 * i, 0.08, RIDE_BELL if i % 4 == 0 else RIDE, 78 if i % 2 == 0 else 60)
        else:
            kit.note(t + 0.5 * i, 0.08, HAT, 72 if i % 2 == 0 else 52)


def fill(n: int, start=3.0):
    t = bar(n)
    toms = [SNARE, SNARE, HIGH, HIGH, MID, MID, FLOOR, FLOOR]
    count = int((4 - start) / 0.25)
    for i in range(count):
        kit.note(t + start + 0.25 * i, 0.1, toms[min(7, i * 8 // count)], 96 + 3 * i)


def machine_phrase(n0: int, band: bool, vel=96, double=False):
    """The machine's run as eight bars from bar `n0`: seven bars of steps,
    the halt, and the readout bar."""
    for k, chord in enumerate(PHRASE):
        n = n0 + k
        harmony[n] = chord
        root = midi(ROOTS[chord])
        # The left hand: the root in octaves on one and three (not in the readout bar).
        if k < 7:
            for beat in (0, 2):
                piano_lh.note(bar(n) + beat, 1.9, [root + 12, root + 24], 82 if beat == 0 else 74)
        if band and k < 7:
            backbeat(n, ride=not double)
            if double:
                for i in range(16):
                    kit.note(bar(n) + 0.25 * i, 0.07, KICK, 98 if i % 2 == 0 else 84)
        if k == 0 and band:
            kit.note(bar(n), 0.6, CRASH, 116)
    for i, (pos, read, write) in enumerate(TRACE):
        n = n0 + i // 16
        chord = PHRASE[i // 16]
        at = bar(n0) + 0.25 * i
        pitch = degree(midi("C5"), pos, chord) if pos else midi("C5")
        if read == 0 and write == 1:      # a new mark
            piano_rh.note(at, 0.24, pitch, vel + 8)
        elif read == 1 and write == 1:    # a mark kept
            piano_rh.note(at, 0.2, pitch, vel - 8)
        else:                             # a mark rubbed out
            piano_rh.note(at, 0.12, pitch, vel - 30)
        if band:
            root = midi(ROOTS[chord]) + 12
            if read == 0:
                both(at, 0.22, power(root), 108 if i % 4 == 0 else 100)
                bass.note(at, 0.22, root - 12, 104)
                if not double:
                    kit.note(at, 0.07, KICK, 100 if i % 4 == 0 else 90)
            elif i % 2 == 0:
                both(at, 0.14, [root], 80)
                bass.note(at, 0.18, root - 12, 88)
    # The halt: one stab with everything, and four sixteenths of nothing.
    halt = bar(n0) + 0.25 * len(TRACE)
    g = midi(ROOTS["G"]) + 12
    piano_rh.note(halt, 0.5, [midi("G4"), midi("B4"), midi("D5"), midi("G5")], 112)
    piano_lh.note(halt, 0.5, [g, g + 12], 108)
    if band:
        both(halt, 0.4, power(g), 120)
        bass.note(halt, 0.4, g - 12, 112)
        kit.note(halt, 0.5, CHINA, 116)
        kit.note(halt, 0.12, KICK, 120)
    # The readout: the tape left to right, a cell a sixteenth; a one is a hit.
    t = bar(n0 + 7)
    for j, cell in enumerate(READOUT):
        if cell:
            at = t + 0.25 * j
            piano_lh.note(at, 0.2, [g, g + 12], 96 + j)
            piano_rh.note(at, 0.2, [midi("B4"), midi("D5"), midi("G5")], 90 + j)
            if band:
                both(at, 0.2, power(g), 104 + j)
                bass.note(at, 0.2, g - 12, 100)
                kit.note(at, 0.1, SNARE if j % 2 else FLOOR, 96 + 2 * j)
                kit.note(at, 0.07, KICK, 100)
    kit.note(t + 3.5, 0.1, SNARE, 112)
    kit.note(t + 3.75, 0.1, SNARE, 120)


harmony: dict[int, str] = {}

# ---- Intro, bars 1-8: the run on the piano; the band joins on the readout -------------------
for n in range(1, 8):
    for i in range(8):
        kit.note(bar(n) + 0.5 * i, 0.06, HAT, 60 if i % 2 == 0 else 42)
machine_phrase(1, band=False)
g = midi(ROOTS["G"]) + 12
for j, cell in enumerate(READOUT):  # the band's first notes are the readout
    if cell:
        at = bar(8) + 0.25 * j
        both(at, 0.2, power(g), 100 + j)
        bass.note(at, 0.2, g - 12, 98)
        kit.note(at, 0.1, SNARE if j % 2 else FLOOR, 94 + 2 * j)

# ---- Run, bars 9-24 --------------------------------------------------------------------------
machine_phrase(9, band=True)
machine_phrase(17, band=True)

# ---- The table, bars 25-40: the hook --------------------------------------------------------
HOOK = [
    [("C5", 0.75), ("Eb5", 0.25), ("Ab5", 1), ("G5", 0.5), ("Eb5", 0.5), ("C5", 1)],
    [("D5", 0.75), ("F5", 0.25), ("Ab5", 1), ("G5", 0.5), ("F5", 0.5), ("D5", 1)],
    [("G5", 1.5), ("F5", 0.25), ("Eb5", 0.25), ("Bb4", 1), ("Eb5", 1)],
    [("D5", 0.5), ("Eb5", 0.5), ("C5", 3)],
    [("Ab4", 0.5), ("C5", 0.5), ("F5", 0.75), ("G5", 0.25), ("Ab5", 1), ("F5", 1)],
    [("G5", 0.75), ("F5", 0.25), ("D5", 0.5), ("B4", 0.5), ("D5", 1), ("F5", 1)],
    [("Eb5", 1.5), ("D5", 0.5), ("C5", 0.5), ("B4", 0.5), ("C5", 1)],
    [("G4", 0.5), (None, 3.5)],
]
HOOK_2 = HOOK[:5] + [
    [("G5", 0.75), ("F5", 0.25), ("D5", 0.5), ("B4", 0.5), ("D5", 1), ("F5", 1)],
    [("Eb5", 1.5), ("F5", 0.5), ("G5", 2)],
    [("B4", 1.5), ("D5", 0.5), ("F5", 1), ("G5", 1)],
]
HOOK_CHORDS = ["Ab", "Bb", "Eb", "Cm", "Fm", "G", "Cm", "Cm"]
HOOK_2_CHORDS = ["Ab", "Bb", "Eb", "Cm", "Fm", "G", "Ab", "G"]
for b in HOOK + HOOK_2:
    assert abs(sum(d for _, d in b) - 4) < 1e-9, "every bar of the hook is four beats"


def twin_under(pitch: int, chord: str) -> int:
    """A chord tone a third to a fifth below."""
    for below in range(pitch - 3, pitch - 8, -1):
        if below % 12 in CHORD_PCS[chord]:
            return below
    return pitch - 5


def table(n0: int, bars, chords, with_twin: bool):
    for k, (b, chord) in enumerate(zip(bars, chords)):
        n = n0 + k
        harmony[n] = chord
        root = midi(ROOTS[chord]) + 12
        t = bar(n)
        # Guitars and bass: the anthem, accents on 1, the and of 2, and 4.
        for j in range(8):
            accent = j in (0, 3, 6)
            both(t + 0.5 * j, 0.4 if accent else 0.18, power(root) if accent else power(root)[:2], 106 if accent else 92)
            bass.note(t + 0.5 * j, 0.45, root - 12, 100 if accent else 88)
        # The piano: chords on the offbeats; the left hand on the accents.
        tones = sorted(p for p in range(midi("G4"), midi("G5")) if p % 12 in CHORD_PCS[chord])
        for j in range(8):
            if j % 2:
                piano_rh.note(t + 0.5 * j, 0.3, tones, 80)
        for o in (0, 1.5, 3):
            piano_lh.note(t + o, 0.45, [root, root + 12], 86)
        # The cyborgs tick the chord in sixteenths, a cell missing each beat.
        ticks = sorted(p for p in range(midi("C4"), midi("C5") + 1) if p % 12 in CHORD_PCS[chord])
        for i in range(16):
            if i % 4 != 3:
                cyborg.note(t + 0.25 * i, 0.2, ticks[i % len(ticks)], 74)
        for i in range(8):
            kit.note(t + 0.5 * i, 0.08, KICK if i % 2 == 0 else HAT, 104 if i % 2 == 0 else 70)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 118)
        if k % 4 == 0:
            kit.note(t, 0.6, CRASH, 112)
        beat = 0.0
        for note, dur in b:
            if note:
                p = midi(note)
                accent = 8 if beat == 0 else 0
                lead.note(t + beat, dur * 0.95, p, 100 + accent)
                if with_twin:
                    twin.note(t + beat, dur * 0.95, twin_under(p, chord), 94 + accent)
            beat += dur


table(25, HOOK, HOOK_CHORDS, with_twin=False)
fill(32, 3.0)
table(33, HOOK_2, HOOK_2_CHORDS, with_twin=True)
fill(40, 3.0)

# ---- Run again, bars 41-56: the lead holds a line above the Head -----------------------------
machine_phrase(41, band=True)
machine_phrase(49, band=True)
#: Above everything the Head plays (F5 at most), so nothing it passes grinds a half step under it.
LINE = [("G5", 8), ("Ab5", 8), ("Ab5", 4), ("F5", 4), ("G5", 4)]
for start in (41, 49):
    at = bar(start)
    for note, dur in LINE:
        lead.note(at, dur * 0.95, midi(note), 94 if start == 41 else 100)
        at += dur

# ---- Undecidable, bars 57-64: a counter that never halts --------------------------------------
COUNTER_CHORDS = ["Ab", "Ab", "Fm", "Fm", "Ab", "Ab", "G", "G"]


def counter_trace(steps: int, cells: int = 6):
    """A binary counter: from the low end, rub out ones going left until a
    blank, mark it, and walk back. Each step is a write and a move."""
    tape, pos, trace, going_back = [0] * cells, cells - 1, [], False
    while len(trace) < steps:
        if going_back:
            trace.append((pos, tape[pos], tape[pos]))
            if pos == cells - 1:
                going_back = False
            else:
                pos += 1
        elif tape[pos]:
            trace.append((pos, 1, 0))
            tape[pos] = 0
            pos -= 1
        else:
            trace.append((pos, 0, 1))
            tape[pos] = 1
            if pos < cells - 1:
                going_back = True
                pos += 1
    return trace


for i, (pos, read, write) in enumerate(counter_trace(128 - 6)):
    n = 57 + i // 16
    chord = COUNTER_CHORDS[i // 16]
    tones = sorted(p for p in range(midi("C4"), midi("C6")) if p % 12 in CHORD_PCS[chord])
    pitch = tones[pos]
    vel = 96 if (read, write) == (0, 1) else (78 if read == write else 58)
    piano_rh.note(bar(57) + 0.25 * i, 0.2, pitch, vel)
for k, chord in enumerate(COUNTER_CHORDS):
    n = 57 + k
    harmony[n] = chord
    root = midi(ROOTS[chord]) + 12
    piano_lh.note(bar(n), 3.8, [root, root + 12], 74)
    bass.note(bar(n), 3.8, root - 12, 92)
    cyborg.note(bar(n), 3.8, sorted(p for p in range(midi("Eb4"), midi("Eb5")) if p % 12 in CHORD_PCS[chord]), 66 + 2 * k)
    kit.note(bar(n), 0.1, KICK, 100)
    kit.note(bar(n) + 2, 0.12, SNARE, 110)
    for i in range(4):
        kit.note(bar(n) + i, 0.2, RIDE, 66)
# The band decides: it cuts the counter off with the last six sixteenths.
cut = bar(64) + 2.5
for j in range(6):
    both(cut + 0.25 * j, 0.2, power(midi("G2")), 104 + 3 * j)
    kit.note(cut + 0.25 * j, 0.1, SNARE if j % 2 else FLOOR, 100 + 3 * j)

# ---- Last run, bars 65-72: double kick; the readout leads back to bar 9 ------------------------
machine_phrase(65, band=True, double=True)

END_BAR = 73
progression = [harmony[n] for n in range(1, END_BAR)]
for clip in (lead, twin):
    assert max(max(p) for _, _, p, _ in clip.events) <= TOP, "no lead note above A5"


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


# The guitars' chains are The Iron Toccata's, as in Glider Gun.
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
        - {{processor: gain, gain_db: -3.0}}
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
            - {{effect: delay, delay_ms: 296, feedback: 0.2, mix: 0.14}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

GUITAR = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
PIANO = "instrument_backend: {kind: sfz, optional: false, library_ref: freepats.salamander_grand}"

score = f"""schema: ambition.musicir.v3
id: the_halting_problem
title: The Halting Problem
description: >-
  The Tape Room of the Automaton dimension. Piano-led hard rock in C minor
  at 152 BPM. The riff is written by the four-state busy beaver: a step a
  sixteenth, the Head's place on the tape is the piano's note, a new mark is
  a guitar hit and a kick. It runs 107 steps and halts; the band stops with
  it, then reads the thirteen ones off the tape as a fill. Eight bars, every
  run the same. A hook on the lead with String Cyborgs ticking under it; the
  riff again under a held lead line; a binary counter that never halts,
  which the band cuts off; the last run on double kick. Generated by
  dev/compose_the_halting_problem.py: edit that, not this file.
notes:
  - 'C minor; over G the B is natural (harmonic minor).'
  - 'The intro is the run on the piano alone and its readout with the band; the loop is bars 9-72, and its last readout leads into the run at bar 9 as the intro''s does.'
  - 'The piano''s right hand is the busy beaver''s Head: cell 0 of the tape is C5, a cell to the right a step of the scale up. Its passing notes are the machine''s, not wrong notes.'
seed: 107
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: C, mode: minor}}
end: {{bar: {END_BAR}, beat: 1}}
form:
  - {{id: intro, from: {{bar: 1, beat: 1}}, to: {{bar: 9, beat: 1}}, energy: 0.45, density: 0.45, role: 'the machine runs on the piano alone'}}
  - {{id: run, from: {{bar: 9, beat: 1}}, to: {{bar: 25, beat: 1}}, energy: 0.85, density: 0.85, loopable: true, role: 'the machine writes the riff'}}
  - {{id: table, from: {{bar: 25, beat: 1}}, to: {{bar: 41, beat: 1}}, energy: 0.9, density: 0.85, loopable: true, role: 'the hook'}}
  - {{id: run_again, from: {{bar: 41, beat: 1}}, to: {{bar: 57, beat: 1}}, energy: 0.9, density: 0.9, loopable: true, role: 'the riff under a held lead line'}}
  - {{id: undecidable, from: {{bar: 57, beat: 1}}, to: {{bar: 65, beat: 1}}, energy: 0.6, density: 0.55, loopable: true, role: 'a counter that never halts'}}
  - {{id: last_run, from: {{bar: 65, beat: 1}}, to: {{bar: 73, beat: 1}}, energy: 1.0, density: 0.95, loopable: true, role: 'the riff on double kick'}}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(progression)}]
instruments:
  - {{name: piano_rh, group: piano, program: acoustic_grand_piano, volume: 112, pan: 64, expression: 116, {PIANO}}}
  - {{name: piano_lh, group: piano, program: acoustic_grand_piano, volume: 104, pan: 64, expression: 110, {PIANO}}}
  - {{name: rhythm_l, group: rhythm_l, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: rhythm_r, group: rhythm_r, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: lead, group: lead, program: distortion_guitar, volume: 104, pan: 64, expression: 112, {GUITAR}}}
  - {{name: twin, group: twin, program: distortion_guitar, volume: 100, pan: 64, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {{fold_to_range: false}}}}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, mix_gain_db: 6.0, instrument_backend: {{kind: sfz, optional: false, library_ref: bass.growly}}}}
  - {{name: cyborg, group: cyborg, program: string_ensemble_2, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: strings.cyborg}}}}
  - {{name: kit, group: drums, volume: 124, pan: 64, expression: 120, is_drum: true, mix_gain_db: 1.0, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.muldjord}}}}
parts:
{part("piano_rh_part", "piano_rh", piano_rh)}
{part("piano_lh_part", "piano_lh", piano_lh)}
{part("rhythm_l_part", "rhythm_l", rhythm_l)}
{part("rhythm_r_part", "rhythm_r", rhythm_r)}
{part("lead_part", "lead", lead)}
{part("twin_part", "twin", twin)}
{part("bass_part", "bass", bass)}
{part("cyborg_part", "cyborg", cyborg)}
{part("kit_part", "kit", kit)}
processing:
  groups:
    piano:
      chain:
        - {{processor: highpass, cutoff_hz: 60}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 250, q: 0.9, db: -2.0}}
            - {{type: peak, hz: 2500, q: 0.9, db: 2.0}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0, makeup_db: 2.5}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.3}}
        - {{processor: gain, gain_db: 3.0}}
    rhythm_l:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(pos=-0.85)}
    rhythm_r:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(pos=0.85)}
    lead:
      chain:
{HIGH_GAIN % {"pre": "12.0"}}
{LEAD_TAIL.format(gain=2.0, pos=-0.3)}
    twin:
      chain:
{HIGH_GAIN % {"pre": "12.0"}}
{LEAD_TAIL.format(gain=0.0, pos=0.3)}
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
    cyborg:
      chain:
        - {{processor: highpass, cutoff_hz: 110}}
        - {{processor: lowpass, cutoff_hz: 7500}}
        - {{processor: reverb, wet: 0.18, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: 1.0}}
        - {{processor: balance, position: -0.2}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 70, q: 1.0, db: 2.0}}
            - {{type: peak, hz: 400, q: 1.0, db: -2.0}}
            - {{type: peak, hz: 3500, q: 1.0, db: 1.5}}
        - {{processor: lowpass, cutoff_hz: 12500}}
        - {{processor: compressor, threshold_db: -16.0, ratio: 2.4, attack_ms: 12.0, release_ms: 80.0, makeup_db: 1.5}}
        - {{processor: gain, gain_db: -3.5}}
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
    band: [rhythm_l, rhythm_r, bass, drums]
    keys: [piano, cyborg]
    lead: [lead, twin]
  sections:
    - {{id: intro, form: [intro]}}
    - {{id: song, form: [run, table, run_again, undecidable, last_run], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
