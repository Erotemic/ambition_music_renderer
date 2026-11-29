"""The Gram Reaper: the boss of the haunted floors of Hylbert's Hotel in the
Math dimension. Writes its MusicIR v3 score:

    python3 dev/compose_gram_reaper_boss.py scores/active/gram_reaper_boss.music.yaml

The fight played fast_paced_violin_boss, a stand-in. The Reaper is a hooded
executioner who severs connections in an inner-product space, and he haunts
the wing whose ballroom band (hylbert_haunted_wing) still plays. So his cue
is that band gone hot: a danse macabre foxtrot at 160, D minor, swung, a
xylophone for the bones, the wing's motif (D F A G# A) turned into a riff in
piano and bass octaves, a screaming clarinet, staccato trumpet stabs and the
theremin. The middle is the Reaper's trade, Gram-Schmidt heard: clarinet,
theremin and xylophone start on one line in unison, then the theremin splits
off into the mirror image (contrary motion, every note a chord tone), the
xylophone turns into a third line of its own, and the trumpets a fourth;
each new voice is made to stand at right angles to the ones before it.
Every melody is original.

160 BPM, 4/4, swung eighths. D minor. 64 bars, about 1:36. Bars 57-64 and
1-8 are the same riff, so the loop point sits inside it.
  riff      1-8    the motif riff, piano and bass in octaves, xylophone
  tune      9-24   the clarinet
  split    25-40   one line, then two, three, four: orthogonalised
  tune2    41-56   clarinet and theremin, trumpet stabs, xylophone runs
  riff2    57-64   the riff, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 160
OUT = Path(sys.argv[1])
rng = random.Random(1932)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: General MIDI drums, as the Naked kit maps them.
KICK, SIDE, SNARE, HAT, PEDAL_HAT, RIDE = 36, 37, 38, 42, 44, 51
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
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0, lo: int = 0, hi: int = 127):
        self.events: list[tuple] = []
        self.bends: list[tuple] = []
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


def sw(pos) -> F:
    """Swing: an offbeat eighth lands two thirds of the way through its beat."""
    pos = F(pos).limit_denominator(16)
    whole, part = divmod(pos, 1)
    return whole + (F(2, 3) if part == F(1, 2) else part)



FORM = [("riff", 1, 9), ("tune", 9, 25), ("split", 25, 41), ("tune2", 41, 57), ("riff2", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

RIFF_PROG = ["Dm", "A7", "Dm", "A7", "Gm", "Gm", "A7", "A7"]
TUNE_PROG = ["Dm", "A7", "Gm", "A7", "Dm", "Bb7", "A7", "Dm"]
SPLIT_PROG = ["Dm", "Gm", "C7", "F", "Bb", "Gm", "E7", "A7"]
PROG = RIFF_PROG + TUNE_PROG * 2 + SPLIT_PROG * 2 + TUNE_PROG * 2 + RIFF_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ["D", "F", "A"], "Bb7": ["Bb", "D", "F", "Ab"], "Gm": ["G", "Bb", "D"], "A7": ["A", "C#", "E", "G"],
         "F": ["F", "A", "C"], "C7": ["C", "E", "G", "Bb"], "Bb": ["Bb", "D", "F"], "E7": ["E", "G#", "B", "D"]}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def nearest_tone(aim: float, chord: str, lo: int, hi: int) -> int:
    return min((p for p in range(lo, hi + 1) if is_tone(p, chord)), key=lambda p: (abs(p - aim), p))


#: The wing's motif as a riff, in eighths from D3 (Dm) and from A2 (A7); Gm is the Dm bar up a fourth.
RIFF = {"Dm": ["D3", "F3", "A3", "F3", "G#3", "A3", "F3", "D3"],
        "A7": ["C#3", "E3", "G3", "E3", "Bb3", "A3", "G3", "E3"]}
RIFF["Gm"] = [midi(n) + 5 for n in RIFF["Dm"]]

TUNE = [
    [(0, 0.5, "D5"), (0.5, 0.5, "F5"), (1, 0.5, "A5"), (1.5, 0.5, "G#5"), (2, 1, "A5"), (3, 1, "F5")],
    [(0, 0.5, "E5"), (0.5, 0.5, "D5"), (1, 0.5, "C#5"), (1.5, 0.5, "E5"), (2, 2, "A4")],
    [(0, 0.5, "Bb4"), (0.5, 0.5, "D5"), (1, 0.5, "G5"), (1.5, 0.5, "F#5"), (2, 1, "G5"), (3, 1, "D5")],
    [(0, 0.5, "C#5"), (0.5, 0.5, "E5"), (1, 0.5, "G5"), (1.5, 0.5, "Bb5"), (2, 1.5, "A5"), (3.5, 0.5, "G5")],
    [(0, 0.5, "F5"), (0.5, 0.5, "A5"), (1, 0.5, "D6"), (1.5, 0.5, "C#6"), (2, 1, "D6"), (3, 1, "A5")],
    [(0, 0.5, "Ab5"), (0.5, 0.5, "F5"), (1, 0.5, "D5"), (1.5, 0.5, "F5"), (2, 2, "Bb4")],
    [(0, 0.5, "E5"), (0.5, 0.5, "G5"), (1, 0.5, "C#6"), (1.5, 0.5, "Bb5"), (2, 0.5, "A5"), (2.5, 0.5, "G5"), (3, 1, "E5")],
    [(0, 2, "D5"), (2, 0.5, "A4"), (2.5, 0.5, "C#5"), (3, 1, "D5")],
]
TUNE_B = TUNE[:7] + [[(0, 3.5, "D6")]]

clarinet = Clip(0.003, 3, 50, 94)
theremin = Clip(0.0, 2, midi("C4"), midi("C7"))
xylo = Clip(0.002, 4, midi("G3"), midi("A#5"))
stabs = Clip(0.003, 4, midi("G3"), midi("D5"))
piano = Clip(0.003, 4, midi("A0"), midi("C8"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
kit = Clip(0.003, 5)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(17, 20)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + sw(pos), F(dur).limit_denominator(12) * legato, midi(name) + shift,
                      vel + (6 if pos == 0 else 0))


def waver(clip: Clip, at: F, dur: F, scoop: int = 0):
    """A theremin's note: a glide up into it, then a fast, nervous vibrato."""
    if scoop:
        clip.bends.append((at - F(1, 64), -scoop * BEND_PER_CENT))
        clip.bends.append((at + F(1, 4), 0))
    steps = int(dur * 6)
    for i in range(2 if scoop else 0, steps):
        cents = 26 * (1 if i % 2 else -1) * (0.6 + 0.4 * ((i * 7) % 5) / 4)
        clip.bends.append((at + F(i, 6), round(cents * BEND_PER_CENT)))
    clip.bends.append((at + dur, 0))


def theremin_note(at: F, dur: F, pitch: int, vel: int, scoop: int = 0):
    theremin.note(at, dur * F(19, 20), pitch, vel)
    waver(theremin, at, dur, scoop)


def riff_bar(n: int, vel: int):
    chord, t = PROG[n - 1], T(n)
    notes = [p if isinstance(p, int) else midi(p) for p in RIFF[chord]]
    for i, pitch in enumerate(notes):
        at, accent = t + sw(F(i, 2)), (10 if i in (0, 4) else 0)
        piano.note(at, F(1, 3), [pitch, pitch + 12], vel + accent)
        bass.note(at, F(1, 3), pitch - 12, vel - 6 + accent)
        if i % 2 == 0 and pitch + 24 <= midi("A#5"):
            xylo.note(at, F(1, 4), pitch + 24, vel - 6 + accent)
    if n % 2 == 0:
        stabs.note(t + 3, F(1, 4), tones(chord, "A3", "C#5")[-3:], 96)


def clear_of_tune(pitches: list[int], at: F, dur: F) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (clarinet, theremin) for t, d, ps, _ in clip.events if t < at + dur and at < t + d
            for p in ps}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


def stab(at: F, chord: str, vel: int):
    voicing = clear_of_tune(tones(chord, "A3", "C#5")[-3:], at, F(1, 4))
    if voicing:
        stabs.note(at, F(1, 4), voicing, vel)


def bone(at: F, pitch: int, vel: int):
    if clear_of_tune([pitch], at, F(1, 4)):
        xylo.note(at, F(1, 4), pitch, vel)


# ---- The riff, and the tunes --------------------------------------------------------------------------
for n in list(range(1, 9)) + list(range(57, 65)):
    riff_bar(n, 84)
play(TUNE, 9, clarinet, 92)
play(TUNE_B, 17, clarinet, 96)
play(TUNE, 41, clarinet, 96)
play(TUNE_B, 49, clarinet, 100)
for first in (41, 49):
    for k, bar in enumerate(TUNE if first == 41 else TUNE_B):
        pos, dur, name = max(bar, key=lambda e: e[1])
        theremin_note(T(first + k) + sw(pos), F(dur).limit_denominator(12), midi(name) - (12 if midi(name) - 12 >= midi("C4") else 0), 88, scoop=140)

# ---- The split: one line, then orthogonal lines one by one ------------------------------------------
AXIS = midi("D5")
for k in range(16):
    n = 25 + k
    chord, t = PROG[n - 1], T(n)
    for beat in range(4):
        step = 4 * k + beat
        # The seed: a chord tone nearest a rise-and-fall about the axis.
        aim = AXIS + 7 * [0, 0.5, 1, 0.5, 0, -0.5, -1, -0.5][(step // 2) % 8]
        seed = nearest_tone(aim, chord, midi("A4"), midi("A5"))
        mirror = nearest_tone(2 * AXIS - seed, chord, midi("A4"), midi("A5"))
        at = t + beat
        clarinet.note(at, F(4, 5), seed, 90 + (6 if beat == 0 else 0))
        if k < 4:
            theremin_note(at, F(1), seed, 84)
            xylo.note(at, F(1, 4), seed - 12 if seed - 12 >= midi("G3") else seed, 84)
        else:
            theremin_note(at, F(1), mirror, 86)
    if 4 <= k < 8:
        xylo.note(t, F(1, 4), seed - 12, 84)
    if k >= 8:
        # The third line: the xylophone's own eighth-note arpeggio, rising where the others turn.
        arp = tones(chord, "G3", "A#5")
        arp = [p for p in arp if midi("D4") <= p <= midi("D5")][:4]
        for i in range(8):
            xylo.note(t + sw(F(i, 2)), F(1, 4), arp[i % len(arp)], 80 + (8 if i % 4 == 0 else 0))
    if k >= 12:
        # The fourth: trumpets on the offbeats.
        for beat in (1, 3):
            stab(t + sw(beat + F(1, 2)), chord, 94)

# ---- Trumpet stabs and xylophone answers in the tunes ---------------------------------------------


for n in range(9, 25):
    chord, t = PROG[n - 1], T(n)
    if n % 2 == 0:
        for i, pitch in enumerate(sorted(tones(chord, "D4", "A#5"))[-2:][::-1] + sorted(tones(chord, "D4", "A#5"))[-3:-2]):
            bone(t + 2 + sw(F(2 * i + 1, 2)), pitch, 78)
for n in range(41, 57):
    chord, t = PROG[n - 1], T(n)
    for beat in (0, sw(F(3, 2))):
        stab(t + beat, chord, 92)
    arp = [p for p in tones(chord, "G4", "A#5")][:5]
    for i in range(4, 8):
        bone(t + sw(F(i, 2)), arp[i % len(arp)], 76)

# ---- The band: stride piano, walking bass, a hot kit ---------------------------------------------------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    r = root(chord)
    if section not in ("riff", "riff2"):
        for beat in range(4):
            if beat % 2 == 0:
                piano.note(t + beat, F(1, 2), r + 12 + (0 if beat == 0 else 7), 80)
            else:
                piano.note(t + beat, F(1, 3), tones(chord, "F3", "E4")[:4], 70)
        nxt = root(PROG[n % len(PROG)])
        chord_tones = [p for p in tones(chord, "E1", "G2") if p != r]
        # The step into the next chord: the nearest neighbour of its root that is a tone of this one.
        approach = next((nxt + d for d in (-1, 1, -2, 2, -3, 3, -4, 4, 7, -5) if is_tone(nxt + d, chord)), nxt + 7)
        walk = [r, chord_tones[0] if chord_tones else r + 7, chord_tones[1] if len(chord_tones) > 1 else r + 12,
                approach]
        for beat, pitch in enumerate(walk):
            bass.note(t + beat, F(3, 4), max(midi("E1"), min(pitch, midi("G3"))), 90 if beat == 0 else 82)
    # The kit: the ride spangs every beat with its swung skip, the snare cracks two and four.
    for beat in range(4):
        kit.note(t + beat, F(1, 8), RIDE, 70 if beat % 2 else 62)
        if beat % 2 == 1:
            kit.note(t + sw(beat + F(1, 2)), F(1, 8), RIDE, 50)
            kit.note(t + beat, F(1, 8), SNARE if section in ("riff", "riff2", "tune2") else SIDE, 78)
            kit.note(t + beat, F(1, 8), PEDAL_HAT, 56)
        kit.note(t + beat, F(1, 8), KICK, 64 if beat % 2 == 0 else 46)
    # A snare-triplet pickup at the end of every section but the last.
    if n + 1 in {a for _, a, _ in FORM} or n == END_BAR - 1:
        for i in range(6):
            kit.note(t + 2 + F(i, 3), F(1, 8), SNARE, 60 + 5 * i)
    if n in {a for _, a, _ in FORM}:
        kit.note(t, F(1, 2), 49, 92)

for clip in (clarinet, theremin, xylo, stabs, piano, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
    clip.bends = [(t, round(v)) for t, v in clip.bends if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


XYLOPHONE = "instrument_backend: {kind: sfz, optional: false, sfz: '/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/sso-4.0/Sonatina Symphonic Orchestra/Percussion/Xylophone.sfz'}"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"clarinet": 8.0, "theremin": -10.0, "xylo": 4.0, "stabs": 0.0, "piano": 0.0, "bass": 3.0, "kit": 8.0}
ENERGY = {"riff": 0.75, "tune": 0.8, "split": 0.85, "tune2": 0.9, "riff2": 0.75}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: gram_reaper_boss
title: The Gram Reaper (Boss)
description: >-
  The Gram Reaper's fight: the haunted wing's ballroom band gone hot. A danse
  macabre foxtrot at 160 in D minor: a xylophone for the bones, the wing's
  motif as a riff in piano and bass octaves, a screaming clarinet, trumpet
  stabs and a theremin. In the middle one line splits into two, three and
  four, each at right angles to the last: Gram-Schmidt. Generated by
  dev/compose_gram_reaper_boss.py: edit that, not this file.
notes:
  - 'Replaces fast_paced_violin_boss, the stand-in, in gram_reaper_boss.ron. Kin to hylbert_haunted_wing (same key and motif).'
  - 'Form: riff 1-8, tune 9-24, split 25-40, tune2 41-56, riff2 57-64; 57-64 and 1-8 are the same riff.'
  - 'Every melody is original.'
seed: 1932
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: D minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 106, pan: 50, expression: 110, modulation: 90, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: theremin, group: theremin, program: lead_calliope, volume: 96, pan: 80, expression: 100, {surge("Templates/Init Sine")}}}
  - {{name: xylo, group: xylo, program: xylophone, volume: 100, pan: 84, expression: 104, {XYLOPHONE}}}
  - {{name: stabs, group: stabs, program: trumpet, volume: 100, pan: 38, expression: 104, {sfz("orchestra.trumpets_staccato")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 104, pan: 44, expression: 106, {sfz("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 64, expression: 112, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
parts:
{part("clarinet_part", "clarinet", clarinet)}
{part("theremin_part", "theremin", theremin)}
{part("xylo_part", "xylo", xylo)}
{part("stabs_part", "stabs", stabs)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("clarinet", 150, 0.2, 1.6)}
{chain("theremin", 200, 0.3, 2.0)}
{chain("xylo", 200, 0.2, 1.4)}
{chain("stabs", 120, 0.22, 1.6)}
{chain("piano", 50, 0.18, 1.6)}
{chain("bass", 35, 0.08, 1.2)}
{chain("kit", 50, 0.16, 1.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.5, drive: 0.95, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, bass, kit, xylo, stabs]
    tune: [clarinet, theremin]
  sections:
    - {{id: fight, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
