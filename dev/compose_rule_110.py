"""Rule 110: an arena stomp for the Automaton dimension, in 7/8. Brass, big
drums and String Cyborgs in B-flat Mixolydian. Writes its MusicIR v3 score:

    python3 dev/compose_rule_110.py scores/active/rule_110.music.yaml

Jon, 2026-12-04: Glider Gun and Busy Beaver "are really good automaton
dimension songs, and we need to build more songs for the automaton
dimension with these sort of vibes", and the songs can go to whatever
places or situations want them. Like those two, a driving beat, a riff the
machine repeats, a hook, and the rule writes the riff.

Rule 110 is the elementary automaton that is Turing-complete. On a ring of
fourteen cells its background (the "ether") is a pattern fourteen cells
wide that comes back every seven generations:

    ..x..xx.xxxxx.
    .xx.xxxxx...x.
    xxxxx...x..xx.
    x...x..xx.xxxx
    x..xx.xxxxx...
    x.xxxxx...x..x
    xxx...x..xx.xx

Fourteen cells are fourteen sixteenths, a bar of 7/8; seven generations are
seven bars. The riff is the ether. A live cell's note is chosen by the rule's
own case for it, its two neighbours: alone, the root; a live neighbour on
the right, the fifth; on the left, the third; both, the octave. String
Cyborgs play every live cell; the brass and the bass hit where a run of live
cells begins. The eighth bar of each phrase is a fill, so the phrases are
eight bars long and the ether starts each one from its first row.

The bridge is a different cycle of the same rule on the same ring, fourteen
generations long, whose live cells come and go in waves (ten, six, ten):
the drums go to half time under it.

The hook (original): two quarters that climb a third, then three eighths
that fall back; the 2+2+3 of the bar is in its rhythm.

Form, 7/8 at 152 quarter notes a minute (2+2+3 eighths):
  intro    1-8    the ether on the strings; the drums come in at 5.
  ether    9-24   the brass on the ether's runs. (loop start)
  hook     25-40  the hook on trumpets, horns an octave under.
  waves    41-56  the second cycle; half time; the horns hold a line.
  anthem   57-72  the hook again, all in; the last fill leads to bar 9.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 152
BEATS = 3.5  # quarter notes in a bar of 7/8
OUT = Path(sys.argv[1])
rng = random.Random(110)

NOTE = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


TOP = midi("A5")
CHORD_PCS = {"Bb": [10, 2, 5], "Ab": [8, 0, 3], "Eb": [3, 7, 10], "F": [5, 9, 0], "Gm": [7, 10, 2], "Cm": [0, 3, 7]}
ROOTS = {"Bb": "Bb1", "Ab": "Ab1", "Eb": "Eb2", "F": "F1", "Gm": "G1", "Cm": "C2"}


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
    return (n - 1) * BEATS


cyborg = Clip(jitter_ms=1, vel_jitter=3)
trumpets = Clip(jitter_ms=3, vel_jitter=4)
trombones = Clip(jitter_ms=3, vel_jitter=4)
melody = Clip(jitter_ms=2, vel_jitter=3)
horns = Clip(jitter_ms=3, vel_jitter=3)
bass = Clip(jitter_ms=3, vel_jitter=3)
timpani = Clip(jitter_ms=2, vel_jitter=3)
kit = Clip(jitter_ms=2, vel_jitter=4)

# ---- The rule ------------------------------------------------------------------------------
CELLS = 14


def rule110(row: list[int]) -> list[int]:
    n = len(row)
    return [(110 >> (row[(i - 1) % n] * 4 + row[i] * 2 + row[(i + 1) % n])) & 1 for i in range(n)]


def cycle(seed: str, length: int) -> list[list[int]]:
    rows = [[1 if ch == "x" else 0 for ch in seed]]
    for _ in range(length - 1):
        rows.append(rule110(rows[-1]))
    assert rule110(rows[-1]) == rows[0], f"{seed} comes back after {length}"
    return rows


ETHER = cycle("..x..xx.xxxxx.", 7)
WAVES = cycle("x..xxxxx..xxxx", 14)


def cells(row: list[int]):
    """Each live cell: its column, the index of its note (alone 0, a right
    neighbour 1, a left neighbour 2, both 3), and whether a run starts there."""
    out = []
    for c, live in enumerate(row):
        if live:
            left, right = row[(c - 1) % CELLS], row[(c + 1) % CELLS]
            out.append((c, {(0, 0): 0, (0, 1): 1, (1, 0): 2, (1, 1): 3}[(left, right)], not left))
    return out


def tones(chord: str, low: str) -> list[int]:
    """The chord's root, fifth, third (a tenth up) and octave above `low`:
    the four notes a live cell can take, in the order of `cells`."""
    pcs = CHORD_PCS[chord]
    root = midi(low)
    while root % 12 != pcs[0]:
        root += 1
    return [root, root + 7, root + 16 if pcs[1] - pcs[0] in (4, -8) else root + 15, root + 12]


harmony: dict[int, str] = {}

# ---- Drums (GM keys of the Big Rusty kit) ------------------------------------------------------
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 51, 41, 45, 48


def groove(n: int, style="stomp", crash=False):
    """2+2+3: kick on the first of each group, the snare on the last eighth of
    the bar's twos and of its three."""
    t = bar(n)
    s = 0.25  # a sixteenth
    if style == "stomp":
        for c, v in ((0, 110), (8, 104), (10, 92)):
            kit.note(t + s * c, 0.1, KICK, v)
        for c in (4, 12):
            kit.note(t + s * c, 0.12, SNARE, 118)
        for c in range(0, 14, 2):
            kit.note(t + s * c, 0.08, HAT, 70 if c in (0, 4, 8) else 52)
    elif style == "anthem":
        for c in (0, 4, 8, 10):
            kit.note(t + s * c, 0.1, KICK, 108 if c in (0, 8) else 96)
        for c in (4, 12):
            kit.note(t + s * c, 0.12, SNARE, 120)
        for c in range(0, 14, 2):
            kit.note(t + s * c, 0.2, RIDE if c not in (0, 8) else OPEN_HAT, 76 if c in (0, 4, 8) else 60)
    elif style == "half":
        kit.note(t, 0.1, KICK, 104)
        kit.note(t + s * 8, 0.12, SNARE, 112)
        for c in range(0, 14, 4):
            kit.note(t + s * c, 0.2, RIDE, 64)
    elif style == "pulse":  # the intro: the hat on the groups
        for c in (0, 4, 8):
            kit.note(t + s * c, 0.08, HAT, 62)
    if crash:
        kit.note(t, 0.6, CRASH, 114)
        kit.note(t, 0.1, KICK, 116)


def fill(n: int, chord: str, brass=True):
    """The eighth bar of a phrase: toms down the 2+2+3, and the brass on each group."""
    t = bar(n)
    toms = [SNARE, SNARE, HIGH, HIGH, MID, MID, MID, FLOOR, FLOOR, FLOOR, SNARE, SNARE, SNARE, SNARE]
    for c in range(14):
        kit.note(t + 0.25 * c, 0.1, toms[c], 90 + 2 * c)
        if c in (0, 4, 8, 11):
            kit.note(t + 0.25 * c, 0.08, KICK, 100)
    if brass:
        root = midi(ROOTS[chord]) + 24
        for c, add in ((0, 0), (4, 4), (8, 7), (11, 12)):
            trumpets.note(t + 0.25 * c, 0.45, [root + 12 + add], 104 + c)
            trombones.note(t + 0.25 * c, 0.45, [root + add - 12, root + add], 100 + c)
        bass.note(t, 0.9, root - 24, 100)
        bass.note(t + 2, 0.9, root - 24, 100)
    timpani.note(t + 2.75, 0.7, midi(ROOTS[chord]) + 12, 96)


def ether_bar(n: int, row: list[int], chord: str, *, strings=True, brass=True, vel=96):
    t = bar(n)
    harmony[n] = chord
    string_tones = tones(chord, "Bb3")
    root = midi(ROOTS[chord])
    for c, k, starts in cells(row):
        at = t + 0.25 * c
        if strings:
            cyborg.note(at, 0.22, string_tones[k], 76 + (10 if starts else 0))
        if starts:
            bass.note(at, 0.4, root + (12 if k == 3 else 0), 104)
            if brass:
                stab = tones(chord, "Bb3")[k]
                trumpets.note(at, 0.22, [stab + 12], vel)
                trombones.note(at, 0.22, [root + 12, root + 19], vel - 4)


PHRASE = ["Bb", "Bb", "Ab", "Eb", "Bb", "Ab", "F", "F"]


def ether_phrase(n0: int, *, brass=True, style="stomp", strings=True, fill_brass=True):
    for g in range(7):
        ether_bar(n0 + g, ETHER[g], PHRASE[g], brass=brass, strings=strings)
        groove(n0 + g, style, crash=g == 0)
    harmony[n0 + 7] = PHRASE[7]
    fill(n0 + 7, PHRASE[7], brass=fill_brass)


# ---- The hook ------------------------------------------------------------------------------
HOOK = [
    [("D5", 1), ("F5", 1), ("Eb5", 0.5), ("D5", 0.5), ("Bb4", 0.5)],
    [("C5", 1), ("D5", 1), ("F5", 1.5)],
    [("Eb5", 1), ("C5", 1), ("Ab4", 0.5), ("C5", 0.5), ("Eb5", 0.5)],
    [("G5", 1), ("F5", 1), ("Eb5", 1.5)],
    [("D5", 1), ("F5", 1), ("Ab5", 0.5), ("G5", 0.5), ("F5", 0.5)],
    [("Eb5", 1), ("Ab5", 1), ("G5", 0.5), ("F5", 0.5), ("Eb5", 0.5)],
    [("F5", 1), ("C5", 1), ("A4", 1.5)],
]
assert all(abs(sum(d for _, d in b) - BEATS) < 1e-9 for b in HOOK), "every bar of the hook is a bar of 7/8"


def hook_phrase(n0: int, vel=100):
    for g, b in enumerate(HOOK):
        beat = 0.0
        for note, dur in b:
            p = midi(note)
            accent = 8 if beat in (0, 1, 2) else 0
            melody.note(bar(n0 + g) + beat, dur * 0.94, p, vel + accent)
            horns.note(bar(n0 + g) + beat, dur * 0.94, p - 12, vel - 6 + accent)
            beat += dur


# ---- Intro, bars 1-8: the ether on the strings ---------------------------------------------------
for g in range(7):
    ether_bar(1 + g, ETHER[g], PHRASE[g], brass=False, vel=84)
    if g >= 4:
        groove(1 + g, "stomp", crash=g == 4)
    else:
        groove(1 + g, "pulse")
harmony[8] = "F"
fill(8, "F")

# ---- Ether, bars 9-24 ----------------------------------------------------------------------------
ether_phrase(9)
ether_phrase(17)

# ---- Hook, bars 25-40 -------------------------------------------------------------------------------
ether_phrase(25, brass=False)
hook_phrase(25)
ether_phrase(33, brass=False)
hook_phrase(33, vel=104)

# ---- Waves, bars 41-56: the second cycle, half time ----------------------------------------------
WAVE_CHORDS = ["Gm", "Gm", "Eb", "Eb", "Cm", "Cm", "F"]
LINE = [("D5", 2 * BEATS), ("Eb5", 2 * BEATS), ("C5", 2 * BEATS), ("C5", BEATS)]
for half in (0, 1):
    n0 = 41 + 8 * half
    for g in range(7):
        n = n0 + g
        chord = WAVE_CHORDS[g]
        row = WAVES[(7 * half + g) % 14]
        harmony[n] = chord
        string_tones = tones(chord, "G3")
        root = midi(ROOTS[chord])
        for c, k, starts in cells(row):
            cyborg.note(bar(n) + 0.25 * c, 0.22, string_tones[k], 72 + (8 if starts else 0))
            if starts:
                timpani.note(bar(n) + 0.25 * c, 0.3, root + 12 if chord != "Eb" else root, 78)
        bass.note(bar(n), BEATS - 0.1, root, 96)
        groove(n, "half", crash=g == 0)
    at = bar(n0)
    for note, dur in LINE:
        p = midi(note)
        horns.note(at, dur - 0.1, p - 12, 84 + 6 * half)
        trombones.note(at, dur - 0.1, [p - 24], 74 + 6 * half)
        at += dur
    harmony[n0 + 7] = "F"
    fill(n0 + 7, "F", brass=half == 1)

# ---- Anthem, bars 57-72: the hook again, all in --------------------------------------------------
ether_phrase(57, style="anthem")
hook_phrase(57, vel=104)
ether_phrase(65, style="anthem")
hook_phrase(65, vel=106)

END_BAR = 73
progression = [harmony[n] for n in range(1, END_BAR)]
assert max(max(p) for _, _, p, _ in melody.events) <= TOP, "no melody note above A5"


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


score = f"""schema: ambition.musicir.v3
id: rule_110
title: Rule 110
description: >-
  An arena stomp for the Automaton dimension. Brass, big drums and String
  Cyborgs in B-flat Mixolydian, 7/8 at 152 (2+2+3). The riff is written by
  rule 110: its ether on a ring of fourteen cells is a bar of fourteen
  sixteenths and comes back every seven bars. A live cell's note is the
  rule's case for it (alone, a neighbour right, left, or both); the strings
  play every live cell, the brass and the bass the start of each run. A
  fill makes each phrase eight bars. The hook on trumpets over horns; a
  half-time bridge on a second cycle of the rule; the hook again, all in.
  Generated by dev/compose_rule_110.py: edit that, not this file.
notes:
  - 'B-flat Mixolydian: Bb C D Eb F G Ab; the F major chord borrows A.'
  - 'The intro is the ether on the strings and plays once; the loop is bars 9-72, and its last fill leads into bar 9 as the intro''s does.'
seed: 110
timebase: {{ppq: 960}}
meter: 7/8
tempo: {BPM}
key: {{tonic: Bb, mode: mixolydian}}
end: {{bar: {END_BAR}, beat: 1}}
form:
  - {{id: intro, from: {{bar: 1, beat: 1}}, to: {{bar: 9, beat: 1}}, energy: 0.5, density: 0.45, role: 'the ether on the strings'}}
  - {{id: ether, from: {{bar: 9, beat: 1}}, to: {{bar: 25, beat: 1}}, energy: 0.85, density: 0.8, loopable: true, role: 'the brass on the ether'}}
  - {{id: hook, from: {{bar: 25, beat: 1}}, to: {{bar: 41, beat: 1}}, energy: 0.9, density: 0.85, loopable: true, role: 'the hook on trumpets and horns'}}
  - {{id: waves, from: {{bar: 41, beat: 1}}, to: {{bar: 57, beat: 1}}, energy: 0.6, density: 0.55, loopable: true, role: 'a second cycle of the rule; half time'}}
  - {{id: anthem, from: {{bar: 57, beat: 1}}, to: {{bar: 73, beat: 1}}, energy: 1.0, density: 0.95, loopable: true, role: 'the hook again, all in'}}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(progression)}]
instruments:
  - {{name: cyborg, group: cyborg, program: string_ensemble_2, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: strings.cyborg}}}}
  - {{name: trumpets, group: brass, program: trumpet, volume: 104, pan: 64, expression: 110, instrument_backend: {{kind: sfz, optional: false, library_ref: orchestra.trumpets_staccato}}}}
  - {{name: trombones, group: brass, program: trombone, volume: 104, pan: 64, expression: 110, instrument_backend: {{kind: sfz, optional: false, library_ref: orchestra.trombones_staccato}}}}
  - {{name: melody, group: melody, program: trumpet, volume: 104, pan: 64, expression: 112, instrument_backend: {{kind: sfz, optional: false, library_ref: orchestra.trumpets_sustain}}}}
  - {{name: horns, group: horns, program: french_horn, volume: 104, pan: 64, expression: 110, instrument_backend: {{kind: sfz, optional: false, library_ref: orchestra.horns_sustain}}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, mix_gain_db: 4.0, instrument_backend: {{kind: sfz, optional: false, library_ref: bass.growly}}}}
  - {{name: timpani, group: timpani, program: timpani, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: orchestra.timpani}}}}
  - {{name: kit, group: drums, volume: 124, pan: 64, expression: 120, is_drum: true, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.big_rusty}}}}
parts:
{part("cyborg_part", "cyborg", cyborg)}
{part("trumpets_part", "trumpets", trumpets)}
{part("trombones_part", "trombones", trombones)}
{part("melody_part", "melody", melody)}
{part("horns_part", "horns", horns)}
{part("bass_part", "bass", bass)}
{part("timpani_part", "timpani", timpani)}
{part("kit_part", "kit", kit)}
processing:
  groups:
    cyborg:
      chain:
        - {{processor: highpass, cutoff_hz: 110}}
        - {{processor: lowpass, cutoff_hz: 7500}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 6.0, release_ms: 90.0, makeup_db: 1.5}}
        - {{processor: reverb, wet: 0.18, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: 2.0}}
        - {{processor: balance, position: -0.25}}
    brass:
      chain:
        - {{processor: highpass, cutoff_hz: 90}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 1400, q: 0.9, db: 1.5}}
        - {{processor: lowpass, cutoff_hz: 7500}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 4.0, release_ms: 90.0, makeup_db: 3.0}}
        - {{processor: reverb, wet: 0.16, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: 0.0}}
        - {{processor: balance, position: 0.25}}
    melody:
      chain:
        - {{processor: highpass, cutoff_hz: 150}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 1200, q: 0.9, db: 1.5}}
            - {{type: peak, hz: 3200, q: 1.0, db: -2.0}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 10.0, release_ms: 110.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: 2.0}}
    horns:
      chain:
        - {{processor: highpass, cutoff_hz: 80}}
        - {{processor: lowpass, cutoff_hz: 6000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.2, attack_ms: 12.0, release_ms: 110.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.22, decay_seconds: 2.0}}
        - {{processor: gain, gain_db: 1.0}}
        - {{processor: balance, position: -0.15}}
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
    timpani:
      chain:
        - {{processor: highpass, cutoff_hz: 40}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: 0.0}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 70, q: 1.0, db: 2.0}}
            - {{type: peak, hz: 400, q: 1.0, db: -2.0}}
            - {{type: peak, hz: 3500, q: 1.0, db: 1.0}}
        - {{processor: lowpass, cutoff_hz: 12000}}
        - {{processor: compressor, threshold_db: -18.0, ratio: 3.0, attack_ms: 10.0, release_ms: 80.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: -1.0}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 380, q: 0.8, db: -1.5}}
      - {{processor: compressor, threshold_db: -20.0, ratio: 3.0, attack_ms: 10.0, release_ms: 100.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: reverb, wet: 0.04, decay_seconds: 1.3}}
      - {{processor: stereo_width, amount: 0.06}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.94, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    band: [bass, drums, timpani]
    keys: [cyborg, brass]
    lead: [melody, horns]
  sections:
    - {{id: intro, form: [intro]}}
    - {{id: song, form: [ether, hook, waves, anthem], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
