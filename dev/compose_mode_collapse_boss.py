"""Mode Collapse: the boss fight of the summoner that floods its arena with
identical copies. Writes its MusicIR v3 score:

    python3 dev/compose_mode_collapse_boss.py scores/active/mode_collapse_boss.music.yaml

Ruling Q148 (2026-10-04, docs/planning/game/bosses.md, "Mode Collapse
music"): the boss wants a bespoke track, "a loop that degenerates", in place
of the borrowed crooked_ascent_boss. Mode collapse is what happens when a
generative model stops exploring and gives the same answer every time. So
the cue is trained, collapses and is trained again, once per loop:

  - DIVERSE (1-16): a synthwave boss theme with everything a theme has: a
    lead that goes where it likes over E minor, C, G, D, A minor and B, a
    plucked arpeggio that changes its shape every bar, a pad, a bass that
    moves, a full kit.
  - REPEATING (17-32): the progression shrinks to E minor and C, then to E
    minor alone; the lead
    repeats its first two bars, then its first bar, then a four-note cell;
    and every four bars another instrument gives up its own part to copy the
    lead: the pluck, then a supersaw, then the pad, then the bass.
  - COLLAPSED (33-48): one chord; the lead and all its copies play two
    notes, E and G, in octaves.
  - ONE MODE (49-60): every voice plays E in sixteenths, louder and denser.
  - RE-INITIALISED (61-64): the sixteenths stutter, the lead drops like a
    stopped tape, a beat of silence, and a riser climbs back into bar 1.

The restart at the loop point is the subject here, not an accident: Q148
asked for a loop that degenerates, and the re-initialisation is that loop's
seam, made on purpose (a riser and a hit on bar 1, as at a drop).
Every melody is original.

140 BPM, 4/4. E minor. 64 bars, about 1:50.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 140
OUT = Path(sys.argv[1])
rng = random.Random(2014)  # the year the generative adversarial network was published

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: Surge's kick and snare patches sound at these keys; the Muldjord kit gives the hats and the crash.
SURGE_KICK, SURGE_SNARE = 36, 38
HAT, OPEN_HAT, CRASH = 42, 46, 49
#: Pitch-bend units a cent: Surge bends two semitones.
BEND_PER_CENT = 8192 / 200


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
        self.bends: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur).limit_denominator(960), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        if self.bends:
            lines.append(f"{indent}  automation:")
            seen = {}
            for when, value in sorted(self.bends):
                seen[frac(when)] = value
            for i, (when, value) in enumerate(seen.items()):
                lines.append(f"{indent}    - {{id: {clip_id}_bend_{i:04d}, at: {when}, pitch_bend: {value}}}")
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


FORM = [("diverse", 1, 17), ("repeating", 17, 33), ("collapsed", 33, 49), ("one_mode", 49, 61),
        ("reinit", 61, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

THEME_PROG = ["Em", "C", "G", "D", "Am", "Em", "C", "B"]
PROG = THEME_PROG * 2 + ["Em", "C"] * 2 + ["Em"] * 44
assert len(PROG) == END_BAR - 1
CHORD = {"Em": ["E", "G", "B"], "C": ["C", "E", "G"], "G": ["G", "B", "D"], "D": ["D", "F#", "A"],
         "Am": ["A", "C", "E"], "B": ["B", "D#", "F#"]}


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def triad(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[n] - floor) % 12 for n in CHORD[chord])


# ---- The theme ----------------------------------------------------------------------------------------
THEME = [
    [(0, 0.5, "E5"), (0.5, 0.5, "G5"), (1, 0.5, "B5"), (1.5, 0.25, "A5"), (1.75, 0.25, "G5"), (2, 1, "F#5"),
     (3, 0.5, "D5"), (3.5, 0.5, "E5")],
    [(0, 1, "G5"), (1, 0.5, "E5"), (1.5, 0.5, "C5"), (2, 0.5, "D5"), (2.5, 0.5, "E5"), (3, 1, "G5")],
    [(0, 0.75, "B5"), (0.75, 0.25, "A5"), (1, 0.5, "G5"), (1.5, 0.5, "D5"), (2, 1, "B4"), (3, 0.5, "D5"),
     (3.5, 0.5, "G5")],
    [(0, 1.5, "A5"), (1.5, 0.5, "F#5"), (2, 0.5, "D5"), (2.5, 0.5, "E5"), (3, 1, "F#5")],
    [(0, 0.5, "E6"), (0.5, 0.5, "C6"), (1, 0.5, "A5"), (1.5, 0.5, "B5"), (2, 1, "C6"), (3, 0.5, "B5"),
     (3.5, 0.5, "A5")],
    [(0, 1, "G5"), (1, 0.5, "B5"), (1.5, 0.5, "E6"), (2, 1, "D6"), (3, 1, "B5")],
    [(0, 0.5, "C6"), (0.5, 0.5, "B5"), (1, 0.5, "G5"), (1.5, 0.5, "E5"), (2, 0.5, "G5"), (2.5, 0.5, "A5"),
     (3, 1, "B5")],
    [(0, 0.5, "F#5"), (0.5, 0.5, "A5"), (1, 1, "B5"), (2, 0.5, "A5"), (2.5, 0.5, "F#5"), (3, 1, "D#5")],
]
CELL = [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "B5"), (3, 1, "G5")]
TWO = [(k / 2, 0.5, "E5" if k % 2 == 0 else "G5") for k in range(8)]
TWO_FAST = [(k / 4, 0.25, "E5" if k % 2 == 0 else "G5") for k in range(16)]
ONE = [(k / 4, 0.25, "E5") for k in range(16)]

#: What the lead plays in each bar: the theme, then fewer and fewer of its ideas.
LEAD = {}
for k in range(16):
    LEAD[1 + k] = THEME[k % 8]
for k in range(4):
    LEAD[17 + k] = THEME[k % 2]                 # the first two bars, over and over
for k in range(4):
    LEAD[21 + k] = THEME[0]                     # the first bar
for k in range(4):
    LEAD[25 + k] = CELL                         # four notes
for k in range(4):
    LEAD[29 + k] = TWO[:4] * 2 if k < 2 else TWO
for n in range(33, 41):
    LEAD[n] = TWO
for n in range(41, 49):
    LEAD[n] = TWO_FAST
for n in range(49, 61):
    LEAD[n] = ONE

lead = Clip(0.002, 3)
pluck = Clip(0.002, 3)
saw = Clip(0.002, 3)
pad = Clip(0.002, 2)
bass = Clip(0.002, 3)
kick = Clip(0.0, 2)
snare = Clip(0.0, 3)
kit = Clip(0.002, 4)


def lay(clip: Clip, n: int, bar, shift: int, vel: int, legato=F(9, 10)):
    for pos, dur, name in bar:
        clip.note(T(n) + F(pos).limit_denominator(16), F(dur).limit_denominator(16) * legato, midi(name) + shift,
                  vel + (6 if pos == 0 else 0))


#: The bar each instrument gives up its own part to copy the lead, and the octave it copies in.
COPY_FROM = {"pluck": (21, 0), "saw": (25, -12), "pad": (29, -12), "bass": (33, -36)}

for n, bar in LEAD.items():
    lead_vel = 96 if n < 49 else 84 + (n - 49) * 2
    lay(lead, n, bar, 0, lead_vel)
    for name, (start, shift) in COPY_FROM.items():
        if n >= start:
            clip = {"pluck": pluck, "saw": saw, "pad": pad, "bass": bass}[name]
            lay(clip, n, bar, shift, (78 if n < 49 else 74 + (n - 49) * 2) + (6 if name == "bass" else 0))

# ---- Each instrument's own part, while it still has one ----------------------------------------------------
ARPS = [(0, 1, 2, 1), (0, 2, 1, 2), (2, 1, 0, 1), (0, 1, 2, 3), (3, 2, 1, 0), (0, 2, 3, 2), (1, 0, 2, 0), (0, 3, 1, 2)]
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    tones = triad(chord, "E4") + [triad(chord, "E4")[0] + 12]
    if n < COPY_FROM["pluck"][0]:
        shape = ARPS[(n - 1) % 8] if n <= 16 else ARPS[0]   # the arpeggio changes every bar, then stops changing
        for k in range(16):
            pluck.note(t + F(k, 4), F(1, 5), tones[shape[k % 4]], 74 if k % 4 == 0 else 62)
    if n < COPY_FROM["saw"][0] and n >= 9:
        # The supersaw's own part: stabs on the offbeats in the second half of the theme.
        for beat in range(4):
            saw.note(t + beat + F(1, 2), F(1, 4), triad(chord, "G4"), 70)
    if n < COPY_FROM["pad"][0]:
        pad.note(t, F(4) - F(1, 8), triad(chord, "B3"), 60)
    if n < COPY_FROM["bass"][0]:
        r = root(chord)
        for k in range(8):
            bass.note(t + F(k, 2), F(2, 5), r + (12 if k % 2 else 0), 96 if k % 2 == 0 else 84)

# ---- Drums -------------------------------------------------------------------------------------------
for n in range(1, 61):
    section, t = SECTION[n], T(n)
    loud = 96 if section != "one_mode" else 92 + (n - 49)
    kicks = range(4) if section != "one_mode" else [F(k, 2) for k in range(8)]
    for pos in kicks:
        kick.note(t + F(pos), F(1, 4), SURGE_KICK, loud + 10)
    for beat in (1, 3):
        snare.note(t + beat, F(1, 4), SURGE_SNARE, loud + 6)
    if section == "diverse":
        for k in range(16):
            kit.note(t + F(k, 4), F(1, 8), OPEN_HAT if k % 4 == 2 else HAT, loud - (14 if k % 2 else 4))
    elif section == "repeating":
        for k in range(8):
            kit.note(t + F(k, 2), F(1, 8), HAT, loud - 8)
    elif section == "collapsed":
        for k in range(4):
            kit.note(t + k + F(1, 2), F(1, 8), OPEN_HAT, loud - 10)
    if n in (1, 17, 33, 49):
        kit.note(t, F(2), CRASH, 116)

# ---- Re-initialisation (61-64): stutter, a stopped tape, a beat of silence, a riser ------------------------
STUTTER = [1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1]
for n in (61, 62):
    t = T(n)
    for k, on in enumerate(STUTTER if n == 61 else STUTTER[::-1]):
        if on:
            for clip, shift in ((lead, 0), (pluck, 0), (saw, -12), (bass, -36)):
                clip.note(t + F(k, 4), F(1, 5), midi("E5") + shift, 100)
            kick.note(t + F(k, 4), F(1, 5), SURGE_KICK, 96)
t63 = T(63)
lead.note(t63, F(2), "E5", 104)
for i in range(9):  # the tape stops: down an octave's worth of bend in two beats (Surge bends two semitones,
    lead.bends.append((t63 + F(i, 4), -round(8191 * i / 8)))  # so the drop is two semitones, and slowing)
lead.bends.append((t63 + F(5, 2), 0))
# A beat of silence on beat three of bar 63, then the riser: sixteenths up the E minor scale into bar 1.
SCALE = [p for p in range(midi("E4"), midi("E6") + 1) if p % 12 in {4, 6, 7, 9, 11, 0, 2}]
for k in range(4 + 16):
    at = t63 + 3 + F(k, 4)
    pitch = SCALE[min(k, len(SCALE) - 1)]
    saw.note(at, F(1, 5), pitch, 70 + 2 * k)
    snare.note(at, F(1, 8), SURGE_SNARE, 60 + 3 * k)

for clip in (lead, pluck, saw, pad, bass, kick, snare, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
    clip.bends = [(t, v) for t, v in clip.bends if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 1.0, "pluck": -2.0, "saw": 2.0, "pad": -6.0, "bass": -2.0, "kick": -1.0, "snare": 4.0, "kit": 8.0}
ENERGY = {"diverse": 0.85, "repeating": 0.85, "collapsed": 0.9, "one_mode": 1.0, "reinit": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.85, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: mode_collapse_boss
title: Mode Collapse
description: >-
  The boss fight of Mode Collapse, the summoner that floods its arena with
  identical copies: a synthwave boss theme that degenerates. It starts with
  everything a theme has; then its progression shrinks, its lead repeats
  itself, and one by one the pluck, the supersaw, the pad and the bass give up
  their own parts to copy the lead; then every voice plays two notes, then
  one; then it stutters, drops like a stopped tape, and a riser re-initialises
  it at bar 1. E minor, 140 BPM. Generated by dev/compose_mode_collapse_boss.py:
  edit that, not this file.
notes:
  - 'Ruling Q148 (2026-10-04): Mode Collapse wants a bespoke track, "a loop that degenerates", in place of the borrowed crooked_ascent_boss.'
  - 'Form: diverse 1-16, repeating 17-32, collapsed 33-48, one_mode 49-60, reinit 61-64. The restart at the loop point is the subject (the model re-initialised), made as a riser into a hit on bar 1.'
  - 'Every melody is original.'
seed: 2014
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: E minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: lead, program: lead_saw, volume: 100, pan: 60, expression: 104, {surge("Luna/Leads/Genesis-y Lead")}}}
  - {{name: pluck, group: pluck, program: lead_square, volume: 96, pan: 44, expression: 100, {surge("Plucks/Nice Pluck 1")}}}
  - {{name: saw, group: saw, program: lead_saw, volume: 96, pan: 80, expression: 100, {surge("Luna/Leads/JP8K Supersaw")}}}
  - {{name: pad, group: pad, program: synth_strings_1, volume: 96, pan: 64, expression: 100, {surge("Luna/Strings/Somewhat Rather Silky")}}}
  - {{name: bass, group: bass, program: synth_bass_1, volume: 104, pan: 64, expression: 106, {surge("Luna/Basses/Chonky Analog Bass 2")}}}
  - {{name: kick, group: kick, program: synth_drum, volume: 110, pan: 64, expression: 110, {surge("Percussion/Kick 909ish")}}}
  - {{name: snare, group: snare, program: synth_drum, volume: 104, pan: 62, expression: 106, {surge("Percussion/Snare Tight")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("pluck_part", "pluck", pluck)}
{part("saw_part", "saw", saw)}
{part("pad_part", "pad", pad)}
{part("bass_part", "bass", bass)}
{part("kick_part", "kick", kick)}
{part("snare_part", "snare", snare)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("lead", 150, 0.14, 1.2)}
{chain("pluck", 200, 0.18, 1.2)}
{chain("saw", 150, 0.16, 1.3)}
{chain("pad", 120, 0.24, 1.8)}
{chain("bass", 35, 0, 0)}
{chain("kick", 30, 0, 0)}
{chain("snare", 120, 0.12, 0.9)}
{chain("kit", 300, 0.08, 0.8)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -5.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [pad, bass, kick, snare, kit]
    tune: [lead, pluck, saw]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
