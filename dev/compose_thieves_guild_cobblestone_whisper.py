"""Cobblestone Whisper: the Thieves Guild's theme. Stealth jazz for the radio.
Writes its MusicIR v3 score:

    python3 dev/compose_thieves_guild_cobblestone_whisper.py scores/active/thieves_guild_cobblestone_whisper.music.yaml

The first version (3.0, "major polish") was 7/8 stealth jazz on General MIDI
pizzicato strings, muted trumpet and vibraphone. This one is a small band in a
dark street, sampled: an upright bass walking on tiptoe, a drummer with a
feathered ride and a side-stick, a piano that comps out of the way, a
vibraphone holding the streetlamp's chords, a breathy tenor saxophone with the
tune and a low clarinet calling from an alley. In the middle the band freezes
on a hit, the way thieves do when a lantern turns, and only the bass keeps
tiptoeing. The loop is the tiptoe it starts on. Every melody is original.

4/4 swung, 118 BPM, F minor, 48 bars, about 1:38.
  tiptoe  1-8    the bass on tiptoe, side-stick, streetlamp vibes; the clarinet's call at 5
  head    9-16   the saxophone's tune, piano comping
  head2  17-24   the tune again, the vibraphone on guide tones above
  bridge 25-32   D flat and away: saxophone and vibraphone trade two bars each
  freeze 33-40   stop time: a hit, silence, the bass alone; the band creeps back at 39
  head3  41-48   the tune with the clarinet a third below, into the tiptoe
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 118
OUT = Path(sys.argv[1])
rng = random.Random(1924)  # a year of stealing bread loaves in silent films

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11, "Cb": 11}
KICK, SIDE, PEDAL_HAT, RIDE = 36, 37, 44, 51
SWING = F(2, 3)
F_MINOR = [5, 7, 8, 10, 0, 1, 3]  # F aeolian


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    value = 12 * (octave + 1) + NOTE[pitch]
    return value - 12 if pitch == "Cb" else value


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def sw(pos) -> F:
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


FORM = [("tiptoe", 1, 9), ("head", 9, 17), ("head2", 17, 25), ("bridge", 25, 33), ("freeze", 33, 41), ("head3", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

TIPTOE = [[(0, "Fm7")], [(0, "Fm7")], [(0, "Fm7")], [(0, "Fm7")], [(0, "Db7")], [(0, "Db7")], [(0, "C7")], [(0, "C7")]]
HEAD = [[(0, "Fm7")], [(0, "Fm7")], [(0, "Bbm7")], [(0, "Bbm7")], [(0, "Fm7")], [(0, "Db7")], [(0, "Gm7b5"), (2, "C7")],
        [(0, "Fm7")]]
BRIDGE = [[(0, "Dbmaj7")], [(0, "Gb7")], [(0, "Fm7")], [(0, "Bb7")], [(0, "Ebmaj7")], [(0, "Ab7")], [(0, "Gm7b5")], [(0, "C7")]]
BARS = TIPTOE + HEAD + HEAD + BRIDGE + TIPTOE + HEAD
assert len(BARS) == END_BAR - 1
CHORD = {
    "Fm7": ["F", "Ab", "C", "Eb"], "Db7": ["Db", "F", "Ab", "Cb"], "C7": ["C", "E", "G", "Bb"], "Bbm7": ["Bb", "Db", "F", "Ab"],
    "Gm7b5": ["G", "Bb", "Db", "F"], "Dbmaj7": ["Db", "F", "Ab", "C"], "Gb7": ["Gb", "Bb", "Db", "E"], "Bb7": ["Bb", "D", "F", "Ab"],
    "Ebmaj7": ["Eb", "G", "Bb", "D"], "Ab7": ["Ab", "C", "Eb", "Gb"],
}


def chord_at(n: int, beat) -> str:
    current = BARS[n - 1][0][1]
    for at, name in BARS[n - 1]:
        if beat >= at:
            current = name
    return current


def pc(name: str) -> int:
    return NOTE[name] % 12


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (pc(name) - floor) % 12 for name in CHORD[chord])


def rootless(chord: str, low: str) -> list[int]:
    """Third, seventh and the fifth above: a voicing that leaves the root to the bass."""
    floor = midi(low)
    tones = CHORD[chord]
    return sorted(floor + (pc(name) - floor) % 12 for name in (tones[1], tones[3], tones[2]))


def root(chord: str, low: str = "E1") -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name] % 12
    return pitch + 12 if pitch < midi(low) else pitch


def third_below(pitch: int) -> int:
    steps, p = 0, pitch
    while steps < 2:
        p -= 1
        if p % 12 in F_MINOR:
            steps += 1
    return p


# ---- Tunes (written straight; play() swings them) --------------------------------------------------------
TUNE = [
    [(0, 1.5, "C4"), (1.5, 0.5, "Eb4"), (2, 0.5, "F4"), (2.5, 0.5, "Ab4"), (3, 1, "G4")],
    [(0, 0.5, "F4"), (0.5, 0.5, "Eb4"), (1, 2, "C4"), (3, 0.5, "Bb3"), (3.5, 0.5, "C4")],
    [(0, 1.5, "Db4"), (1.5, 0.5, "F4"), (2, 0.5, "Ab4"), (2.5, 0.5, "Bb4"), (3, 1, "Ab4")],
    [(0, 0.5, "F4"), (0.5, 0.5, "E4"), (1, 0.5, "Eb4"), (1.5, 0.5, "Db4"), (2, 2, "Bb3")],
    [(0, 1.5, "C4"), (1.5, 0.5, "Eb4"), (2, 0.5, "F4"), (2.5, 0.5, "Ab4"), (3, 1, "C5")],
    [(0, 0.5, "Cb5"), (0.5, 0.5, "Ab4"), (1, 0.5, "F4"), (1.5, 0.5, "Eb4"), (2, 2, "F4")],
    [(0, 1, "F4"), (1, 1, "Db4"), (2, 1, "E4"), (3, 1, "G4")],
    [(0, 2.5, "F4")],
]
GUIDES = ["Ab5", "G5", "Ab5", "Ab5", "Ab5", "F5", "F5", "Ab5"]  # the vibraphone over the second head
TRADE = {
    25: ("sax", [(0, 0.5, "Ab4"), (0.5, 0.5, "C5"), (1, 1.5, "F5"), (2.5, 0.5, "Eb5"), (3, 1, "C5")]),
    26: ("sax", [(0, 1.5, "Bb4"), (1.5, 0.5, "Ab4"), (2, 2, "E4")]),
    27: ("vibes", [(0, 0.5, "Ab5"), (0.5, 0.5, "G5"), (1, 0.5, "F5"), (1.5, 0.5, "Eb5"), (2, 1, "C5"), (3, 1, "Eb5")]),
    28: ("vibes", [(0, 1, "D5"), (1, 1, "F5"), (2, 2, "Ab5")]),
    29: ("sax", [(0, 0.5, "G4"), (0.5, 0.5, "Bb4"), (1, 1, "D5"), (2, 0.5, "C5"), (2.5, 0.5, "Bb4"), (3, 1, "G4")]),
    30: ("sax", [(0, 1.5, "C5"), (1.5, 0.5, "Eb5"), (2, 2, "Gb4")]),
    31: ("vibes", [(0, 0.5, "F5"), (0.5, 0.5, "Db5"), (1, 0.5, "Bb4"), (1.5, 0.5, "G4"), (2, 2, "Bb4")]),
    32: ("vibes", [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "Bb5"), (3, 1, "C6")]),
}
CALL = [[(0, 2, "F4"), (2, 2, "Cb4")], [(0, 4, "Ab3")], [(0, 2, "E4"), (2, 2, "G3")], [(0, 4, "Bb3")]]

sax = Clip(0.006, 4)
clarinet = Clip(0.005, 4)
second = Clip(0.005, 4)  # the clarinet's harmony under the last head, its own level
vibes = Clip(0.003, 4)
piano = Clip(0.004, 5)
bass = Clip(0.004, 4)
kit = Clip(0.004, 4)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, harmony=None, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            pitch = midi(name) + shift
            if harmony:
                pitch = harmony(pitch)
            clip.note(T(first_bar + k) + sw(pos), swdur(pos, dur) * legato, pitch, vel + (6 if pos == 0 else 0))


play(CALL, 5, clarinet, 80)
play(TUNE, 9, sax, 92)
play(TUNE, 17, sax, 94)
for k, name in enumerate(GUIDES):
    vibes.note(T(17 + k), F(31, 8), name, 64)
for n, (who, bar) in TRADE.items():
    play([bar], n, sax if who == "sax" else vibes, 94 if who == "sax" else 84)
play(TUNE, 41, sax, 96)
play(TUNE, 41, second, 78, harmony=third_below)

# ---- The freeze: a hit, then nothing but the bass on tiptoe --------------------------------------------
for n in (33, 35, 37):
    chord = chord_at(n, 0)
    piano.note(T(n), F(1, 3), [root(chord, "F2")] + rootless(chord, "Bb3"), 96)
    vibes.note(T(n), F(2), close(chord, "F4"), 90)
    kit.note(T(n), F(1, 3), KICK, 84)
    kit.note(T(n), F(1, 3), SIDE, 96)
for n in (34, 36):  # the clarinet trembles low, a half step, under the silence
    for i in range(16):
        clarinet.note(T(n) + F(i, 4), F(1, 4), "F3" if i % 2 == 0 else "Gb3", 50 + (i % 4))

# ---- The rhythm section --------------------------------------------------------------------------------
TUNE_EVENTS = sax.events + clarinet.events + second.events + vibes.events


def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    sounding = {m % 12 for t, d, ms, _ in TUNE_EVENTS if t < at + dur and at < t + d for m in ms}
    kept = [p for p in pitches if not any((p - m) % 12 in (1, 11) for m in sounding)]
    return kept if len(kept) >= 2 else pitches


for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    tiptoe = section in ("tiptoe", "freeze")
    nxt = root(chord_at(n + 1 if n + 1 < END_BAR else 1, 0))
    # Bass: walking, staccato on tiptoe, legato under the tune.
    for beat in range(4):
        chord = chord_at(n, beat)
        r = root(chord)
        if beat == 3:
            pitch = nxt + (1 if (n % 2) else -1)
        elif beat == 0:
            pitch = r
        else:
            pitch = r + (pc(CHORD[chord][beat]) - r) % 12
        bass.note(t + beat, F(9, 20) if tiptoe else F(9, 10), pitch, (78 if tiptoe else 88) + (6 if beat == 0 else 0))
    if section == "freeze" and n < 39:
        continue
    # Drums: feathered ride (not on tiptoe), the hi-hat foot on two and four, a side-stick on four.
    if not tiptoe:
        for pos, vel in ((0, 62), (1, 58), (1 + SWING, 46), (2, 62), (3, 58), (3 + SWING, 46)):
            kit.note(t + pos, F(1, 4), RIDE, vel)
    for b in (1, 3):
        kit.note(t + b, F(1, 4), PEDAL_HAT, 62)
    kit.note(t + 3, F(1, 4), SIDE, 74 if tiptoe else 80)
    kit.note(t, F(1, 4), KICK, 46)
    # Piano: rootless voicings on one and the swung "and" of two, out of the tune's way.
    if not tiptoe:
        for pos, dur in ((F(0), F(3, 4)), (1 + SWING, F(1, 2))):
            chord = chord_at(n, pos)
            piano.note(t + pos, dur, clear_of_tune(t + pos, dur, rootless(chord, "Bb3")), 70)
    # Vibraphone: the streetlamp, a chord held every second bar while the band tiptoes.
    if section == "tiptoe" and n % 2 == 1:
        vibes.note(t, F(15, 2), close(chord_at(n, 0), "F4"), 60)

for clip in (sax, clarinet, second, vibes, piano, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"sax": 0.0, "clarinet": 10.0, "second": 6.0, "vibes": 5.0, "piano": 3.0, "bass": -2.0, "kit": 14.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.4 if name in ('tiptoe', 'freeze') else 0.6}, density: 0.5, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: thieves_guild_cobblestone_whisper
title: Cobblestone Whisper
description: >-
  The Thieves Guild's theme: stealth jazz from a small band in a dark street.
  An upright bass walks on tiptoe, a feathered ride and side-stick, piano
  comping out of the way, vibraphone streetlamp chords, a breathy tenor
  saxophone with the tune and a low clarinet calling from an alley; in the
  middle the band freezes on a hit and only the bass keeps tiptoeing. F minor,
  swung, 118 BPM. Generated by dev/compose_thieves_guild_cobblestone_whisper.py:
  edit that, not this file.
notes:
  - 'Form: tiptoe 1-8, head 9-16, head2 17-24, bridge 25-32, freeze 33-40, head3 41-48; the loop runs from the last head into the tiptoe it began on.'
  - 'Every melody here is original. The first version is scores/archive/thieves_guild_cobblestone_whisper_v1.music.yaml.'
  - 'Swing is written into the event times: an offbeat eighth sits two thirds of the way through its beat.'
seed: 1924
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: F minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(bar[0][1] for bar in BARS)}]
instruments:
  - {{name: sax, group: sax, program: tenor_sax, volume: 104, pan: 58, expression: 106, instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/Reed Aerophones/Tenor Saxophone - Vibrato.sfz', settings: {{fold_to_range: false}}}}}}
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 100, pan: 72, expression: 104, controls: {{1: 90}}, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: second, group: second, program: clarinet, volume: 100, pan: 76, expression: 104, controls: {{1: 90}}, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 56, expression: 104, {vcsl("Idiophones/Struck Idiophones/Vibraphone - Soft Mallets")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 62, expression: 104, {sfz("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 106, pan: 66, expression: 108, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {sfz("drums.naked")}}}
parts:
{part("sax_part", "sax", sax)}
{part("clarinet_part", "clarinet", clarinet)}
{part("second_part", "second", second)}
{part("vibes_part", "vibes", vibes)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("sax", 90, 0.18, 1.6)}
{chain("clarinet", 120, 0.2, 1.8)}
{chain("second", 120, 0.2, 1.8)}
{chain("vibes", 150, 0.22, 2.0)}
{chain("piano", 70, 0.16, 1.6)}
{chain("bass", 35, 0.06, 1.0)}
{chain("kit", 40, 0.14, 1.2)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -20.0, ratio: 2.0, attack_ms: 12.0, release_ms: 160.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, bass, kit, vibes]
    tune: [sax, clarinet, second]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
