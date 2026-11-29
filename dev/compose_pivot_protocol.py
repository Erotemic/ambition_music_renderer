"""Pivot Protocol: one pitch deck, four keys. A tech-bro banger for the radio.
Writes its MusicIR v3 score:

    python3 dev/compose_pivot_protocol.py scores/active/pivot_protocol.music.yaml

Jon on the first version (2.2): "Has that weird llm-y melody." It was 7/4
electroclash whose lead noodled stepwise without saying anything. This one
has a riff: a two-bar figure with a hole in it, answered by a talking synth.

The joke is a music-theory pun. A pivot chord is a chord that belongs to two
keys, the hinge a modulation turns on. The startup never changes its deck:
the same riff and answer come round five times, and every eight bars a pivot
chord swings them into a new key with a new pitch.
  core     1-8    A minor: the riff, the talking answer
  rebrand  9-16   C major: the same deck, every note moved up a third, sunnier
  hype    17-24   E flat major: a supersaw arpeggio, synth brass, more of everything
  burn    25-32   C minor: half time, the riff on a lonely electric piano
  core2   33-40   A minor again, "back to our core business", with a counter-riff
Pivots: Dm7-G7 (iv of A minor, ii of C), Fm7-Bb7 (iv of C borrowed, ii of
E flat), Fm7-G7 (ii of E flat, iv of C minor), and Ab-E7, whose hinge is one
note, A flat being G sharp. Bar 40 (F, E7) turns into bar 1 the way bar 32
turns into bar 33. Every melody here is original.

126 BPM, 4/4, straight sixteenths, 40 bars, about 1:16.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 126
OUT = Path(sys.argv[1])
rng = random.Random(2008)  # the year every company found it had always been a platform

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE = 36, 38  # the notes the Surge drum patches are voiced at (as in the earnings call)
HAT, OPEN_HAT, CRASH = 42, 46, 49
CLAP = 60


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def frac_beats(beats) -> str:
    v = F(beats).limit_denominator(960)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0):
        self.events: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter
        self.cc: list[tuple[F, int]] = []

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
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}"]
        if self.cc:
            points = dict(self.cc)
            pts = ", ".join(f"[{{beats: {frac_beats(t)}}}, {v}]" for t, v in sorted(points.items()))
            lines += [f"{indent}  automation:",
                      f"{indent}    - {{id: {clip_id}_cc1, cc: 1, interpolation: linear, resolution: 1/16, points: [{pts}]}}"]
        lines.append(f"{indent}  events:")
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


FORM = [("core", 1, 9), ("rebrand", 9, 17), ("hype", 17, 25), ("burn", 25, 33), ("core2", 33, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

# Chords per bar: a list of (beat, chord).
BARS = [
    [(0, "Am")], [(0, "Am")], [(0, "Fmaj7")], [(0, "G")], [(0, "Am")], [(0, "Am")], [(0, "Fmaj7")], [(0, "Dm7"), (2, "G7")],
    [(0, "C")], [(0, "C")], [(0, "Fmaj7")], [(0, "F/G")], [(0, "C")], [(0, "C")], [(0, "Fmaj7")], [(0, "Fm7"), (2, "Bb7")],
    [(0, "Eb")], [(0, "Eb")], [(0, "Abmaj7")], [(0, "Ab/Bb")], [(0, "Eb")], [(0, "Eb")], [(0, "Abmaj7")], [(0, "Fm7"), (2, "G7")],
    [(0, "Cm")], [(0, "Cm")], [(0, "Abmaj7")], [(0, "Bb")], [(0, "Cm")], [(0, "Cm")], [(0, "Abmaj7")], [(0, "Ab"), (2, "E7")],
    [(0, "Am")], [(0, "Am")], [(0, "Fmaj7")], [(0, "G")], [(0, "Am")], [(0, "Am")], [(0, "Fmaj7")], [(0, "F"), (2, "E7")],
]
assert len(BARS) == END_BAR - 1
CHORD = {
    "Am": ["A", "C", "E"], "Fmaj7": ["F", "A", "C", "E"], "G": ["G", "B", "D"], "Dm7": ["D", "F", "A", "C"], "G7": ["G", "B", "D", "F"],
    "C": ["C", "E", "G"], "Am7": ["A", "C", "E", "G"], "Fm7": ["F", "Ab", "C", "Eb"], "Bb7": ["Bb", "D", "F", "Ab"],
    "Eb": ["Eb", "G", "Bb"], "Cm7": ["C", "Eb", "G", "Bb"], "Bb": ["Bb", "D", "F"], "Cm": ["C", "Eb", "G"],
    "Abmaj7": ["Ab", "C", "Eb", "G"], "Ab": ["Ab", "C", "Eb"], "E7": ["E", "G#", "B", "D"], "F": ["F", "A", "C"],
    # The riff moved up a third holds the tonic over the fifth: a triad over the fifth in the bass.
    "F/G": ["F", "A", "C"], "Ab/Bb": ["Ab", "C", "Eb"],
}
#: Where each section's riff sits, as (semitones, diatonic thirds up) from the A minor original.
#: C major is A minor with every note moved up a scale third: the same deck, rebranded.
KEY = {"core": (0, 0), "rebrand": (0, 1), "hype": (3, 1), "burn": (3, 0), "core2": (0, 0)}
A_MINOR = [9, 11, 0, 2, 4, 5, 7]


def up_a_third(pitch: int) -> int:
    """The note two steps up the A minor scale (every riff note is in it)."""
    octave, pc = divmod(pitch, 12)
    i = A_MINOR.index(pc)
    target = A_MINOR[(i + 2) % 7]
    out = 12 * octave + target
    return out + 12 if out < pitch else out


def place(pitch: int, section: str) -> int:
    semis, thirds = KEY[section]
    for _ in range(thirds):
        pitch = up_a_third(pitch)
    return pitch + semis


def chord_at(n: int, beat) -> str:
    current = BARS[n - 1][0][1]
    for at, name in BARS[n - 1]:
        if beat >= at:
            current = name
    return current


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[name] - floor) % 12 for name in CHORD[chord])


def root(chord: str, low: str = "E1") -> int:
    chord = chord.split("/")[-1]
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name]
    return pitch + 12 if pitch < midi(low) else pitch


# ---- The deck ------------------------------------------------------------------------------------------
#: The riff: a pickup jab, a hole on beat two, a climb, and a fall onto the seventh.
RIFF = [
    [(0, 0.5, "A4"), (0.75, 0.25, "A4"), (1.5, 0.5, "C5"), (2, 0.5, "E5"), (2.75, 0.75, "D5"), (3.5, 0.5, "C5")],
    [(0, 0.75, "D5"), (0.75, 0.75, "C5"), (1.5, 0.5, "A4"), (2, 2, "G4")],
    [(0, 0.5, "A4"), (0.75, 0.25, "A4"), (1.5, 0.5, "C5"), (2, 0.5, "E5"), (2.75, 0.75, "D5"), (3.5, 0.5, "C5")],
    [(0, 0.75, "D5"), (0.75, 0.75, "E5"), (1.5, 0.5, "G5"), (2, 2, "A5")],
]
#: The talking synth's answer, a word per note.
ANSWER = [
    [(0, 0.5, "E5"), (0.5, 0.5, "E5"), (1, 0.5, "D5"), (1.5, 1, "C5"), (2.5, 0.5, "D5"), (3, 1, "E5")],
    [(0, 0.75, "A5"), (0.75, 0.75, "G5"), (1.5, 2.5, "E5")],
    [(0, 0.5, "C5"), (0.5, 0.5, "C5"), (1, 0.5, "A4"), (1.5, 1, "C5"), (2.5, 0.5, "E5"), (3, 1, "A5")],
]
#: The counter-riff in the last section: high, sparse, on the riff's holes.
COUNTER = [
    [(1, 0.5, "E6"), (3, 0.5, "G6")], [(1, 0.5, "E6"), (2.5, 1.5, "C6")],
    [(1, 0.5, "E6"), (3, 0.5, "A6")], [(1, 0.5, "B5"), (2.5, 1.5, "D6")],
]

lead = Clip(0.002, 3)
talk = Clip(0.002, 2)
keys = Clip(0.003, 4)
arp = Clip(0.0, 3)
brass = Clip(0.002, 3)
stabs = Clip(0.002, 4)
bass = Clip(0.002, 3)
kick = Clip(0.0, 2)
snare = Clip(0.002, 3)
claps = Clip(0.003, 5)
hats = Clip(0.002, 6)


def play(tune, first_bar: int, clip: Clip, vel: int, section: str, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, place(midi(name), section) + shift,
                      vel + (6 if pos == 0 else 0))


def talk_phrase(tune, first_bar: int, section: str, vel: int):
    """The answer, each note opening its mouth: CC1 swept up across the note and shut after it."""
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            at = T(first_bar + k) + F(pos)
            talk.note(at, F(dur) * F(9, 10), place(midi(name), section), vel + (6 if pos == 0 else 0))
            talk.cc += [(at, 18), (at + F(dur) * F(3, 5), 104), (at + F(dur) * F(19, 20), 30)]


def pivot_bar(n: int, clip: Clip, vel: int, low: str):
    """The pivot bar's tune: the third of each of its two chords, held, so the hinge is heard."""
    for beat in (0, 2):
        chord = chord_at(n, beat)
        third = midi(low) + (NOTE[CHORD[chord][1]] - midi(low)) % 12
        clip.note(T(n) + beat, F(19, 10), third, vel + (4 if beat == 0 else 8))
        talk.cc += [(T(n) + beat, 18), (T(n) + beat + F(6, 5), 110), (T(n) + beat + F(19, 10), 30)]


for name, a, _ in FORM:
    if name == "burn":
        play(RIFF, a, keys, 84, name)
        play(ANSWER, a + 4, keys, 78, name)
    else:
        play(RIFF, a, lead, 96 if name != "core2" else 102, name)
        talk_phrase(ANSWER, a + 4, name, 94)
    pivot_bar(a + 7, keys if name == "burn" else talk, 84, "A4" if name != "burn" else "E4")
play(COUNTER, 33, lead, 78, "core2")
play(COUNTER, 37, lead, 74, "core2")
# The hype: synth brass doubles the riff an octave down (the JX-10 sounds an octave below the
# written note, so it is written at the riff's octave), and a supersaw arpeggio runs sixteenths.
play(RIFF, 17, brass, 90, "hype")
for n in range(17, 25):
    for i in range(16):
        beat = F(i, 4)
        chord = chord_at(n, beat)
        tones = close(chord, "Eb5")
        seq = [tones[0], tones[1], tones[-1], tones[1], tones[0] + 12, tones[-1], tones[1], tones[-1]]
        arp.note(T(n) + beat, F(1, 5), seq[i % 8], 70 + (10 if i % 4 == 0 else 0))

# ---- The rhythm section --------------------------------------------------------------------------------
for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    pivot = len(BARS[n - 1]) > 1 and n % 8 == 0
    half = section == "burn"
    lift = {"core": 0, "rebrand": 4, "hype": 8, "burn": -6, "core2": 8}[section]
    # Bass: eighths bouncing an octave, the root on the beat; the burn holds roots in half time.
    for i in range(8):
        beat = F(i, 2)
        r = root(chord_at(n, beat), "E1")
        if half:
            if i in (0, 4):
                bass.note(t + beat, F(17, 10), r, 96)
            continue
        pitch = r + (12 if i % 2 else 0)
        if i == 7 and not pivot and "/" not in chord_at(n, beat):  # the last eighth: the fifth, a spring
            pitch = r + 7
        bass.note(t + beat, F(2, 5), pitch, (96 if i % 2 == 0 else 84) + lift // 2)
    # Offbeat chord stabs (not in the burn: the electric piano is alone with it).
    if not half:
        for pos in (F(1, 2), F(3, 2), F(5, 2), F(7, 2)):
            stabs.note(t + pos, F(1, 5), close(chord_at(n, pos), "E4"), 76 + lift)
    else:
        keys.note(t, F(31, 8), close(chord_at(n, 0), "C3"), 58)
    # Drums.
    if half:
        for pos in (0, F(5, 2)):
            kick.note(t + pos, F(1, 4), KICK, 104)
        snare.note(t + 2, F(1, 4), SNARE, 96)
        claps.note(t + 2, F(1, 4), CLAP, 92)
        for i in range(4):
            hats.note(t + i + F(1, 2), F(1, 4), OPEN_HAT, 54)
        continue
    for b in range(4):
        kick.note(t + b, F(1, 4), KICK, 112 if b == 0 else 104)
    for b in (1, 3):
        snare.note(t + b, F(1, 4), SNARE, 100 + lift // 2)
        claps.note(t + b, F(1, 4), CLAP, 96 + lift // 2)
    for i in range(16):
        if i % 4 == 2:
            hats.note(t + F(i, 4), F(1, 4), OPEN_HAT, 70 + lift)
        elif i % 4 != 0 or section in ("hype", "core2"):
            hats.note(t + F(i, 4), F(1, 8), HAT, (58 if i % 2 else 50) + lift)
    if pivot:  # the hinge: a snare run up the last two beats
        for i in range(8):
            snare.note(t + 2 + F(i, 4), F(1, 8), SNARE, 60 + 6 * i)
    if n in (1, 9, 17, 33):
        hats.note(t, F(2), CRASH, 96)

for clip in (lead, talk, keys, arp, brass, stabs, bass, kick, snare, claps, hats):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
talk.cc = [(t, v) for t, v in talk.cc if t <= T(END_BAR)]
talk.cc.insert(0, (F(0), 18))


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 5.0, "talk": 0.0, "keys": 5.0, "arp": -4.0, "brass": 1.0, "stabs": -2.0, "bass": -2.0, "kick": -1.0,
        "snare": 0.0, "claps": 12.0, "hats": 6.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.5 if name == 'burn' else 0.85}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: pivot_protocol
title: Pivot Protocol
description: >-
  Electroclash for a startup that never changes its pitch deck: one riff and
  a talking-synth answer come round five times, and every eight bars a pivot
  chord swings them into a new key (A minor, C major, E flat major, C minor,
  and back to the core business). 126 BPM. Generated by
  dev/compose_pivot_protocol.py: edit that, not this file.
notes:
  - 'Form: core 1-8 (A minor), rebrand 9-16 (C major), hype 17-24 (E flat major), burn 25-32 (C minor, half time), core2 33-40 (A minor); the pivot chords sit in bars 8, 16, 24, 32 and 40.'
  - 'Every melody here is original. The first version is scores/archive/pivot_protocol_v1.music.yaml.'
  - 'The JX-10 brass sounds an octave below the written note.'
seed: 2008
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: A minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(bar[0][1] for bar in BARS)}]
instruments:
  - {{name: lead, group: lead, program: lead_square, volume: 100, pan: 60, expression: 104, {surge("Luna/Leads/Moogy Staccato")}}}
  - {{name: talk, group: talk, program: lead_voice, volume: 100, pan: 68, expression: 104, {surge("Leads/Talky 1 MW")}}}
  - {{name: keys, group: keys, program: electric_piano_1, volume: 104, pan: 56, expression: 106, {sfz("epiano.rhodes")}}}
  - {{name: arp, group: arp, program: lead_saw, volume: 96, pan: 74, expression: 100, {surge("Luna/Leads/JP8K Supersaw")}}}
  - {{name: brass, group: brass, program: synth_brass_1, volume: 100, pan: 52, expression: 104, {surge("Brass/JX-10 Double Brass")}}}
  - {{name: stabs, group: stabs, program: clavinet, volume: 100, pan: 44, expression: 104, {surge("Luna/Keys/Clavish")}}}
  - {{name: bass, group: bass, program: synth_bass_1, volume: 108, pan: 64, expression: 110, {surge("Luna/Basses/Chonky Analog Bass 2")}}}
  - {{name: kick, group: kick, program: synth_drum, volume: 110, pan: 64, expression: 110, {surge("Percussion/Kick 909ish")}}}
  - {{name: snare, group: snare, program: synth_drum, volume: 104, pan: 62, expression: 106, {surge("Percussion/Snare Tight")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 66, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claps")}}}
  - {{name: hats, group: hats, is_drum: true, volume: 100, pan: 88, expression: 104, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("talk_part", "talk", talk)}
{part("keys_part", "keys", keys)}
{part("arp_part", "arp", arp)}
{part("brass_part", "brass", brass)}
{part("stabs_part", "stabs", stabs)}
{part("bass_part", "bass", bass)}
{part("kick_part", "kick", kick)}
{part("snare_part", "snare", snare)}
{part("claps_part", "claps", claps)}
{part("hats_part", "hats", hats)}
processing:
  groups:
{chain("lead", 150, 0.12, 1.0)}
{chain("talk", 150, 0.14, 1.2)}
{chain("keys", 90, 0.22, 1.8)}
{chain("arp", 250, 0.18, 1.2)}
{chain("brass", 140, 0.12, 1.0)}
{chain("stabs", 200, 0.08, 0.8)}
{chain("bass", 35, 0, 0)}
{chain("kick", 30, 0, 0)}
{chain("snare", 120, 0.1, 0.8)}
{chain("claps", 200, 0.12, 0.9)}
{chain("hats", 400, 0.06, 0.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [stabs, bass, kick, snare, claps, hats]
    tune: [lead, talk, keys, arp, brass]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
