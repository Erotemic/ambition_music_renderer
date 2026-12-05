"""Chiaroscuro: the Artists Guild of the art dimension. Writes its MusicIR v3 score:

    python3 dev/compose_artists_guild_chiaroscuro.py scores/active/artists_guild_chiaroscuro.music.yaml

A café jazz waltz for people with paint on their sleeves. The first version
(scores/archive/artists_guild_chiaroscuro_v1.music.yaml, a General MIDI
score) was a gentle 6/8 gallery theme on flute and oboe over harp and
pizzicato; Jon gave it 4.0. Its two tunes stay, the canvas hook (up to the
sixth and down the scale) and the gallery's smiling reply, and each is
exactly two bars of 3/4, so they swing here: a clean jazz guitar has the
hook, a vibraphone the reply, a Rhodes comps on two and three, an upright
bass walks, and a kit keeps the ride and the brushed snare. In the middle
the light goes the other way (chiaroscuro): A minor, the vibes leading and
the guitar answering low.

152 BPM, 3/4, swung. C major. 56 bars, 1:06; the whole file loops.
  intro      1-4    Rhodes and bass, the ride
  canvas     5-20   the hook on guitar, the reply on vibes
  shadow    21-36   A minor: the vibes lead, the guitar answers, the bass walks
  canvas2   37-52   the hook and reply, the vibes under the hook's long notes
  tag       53-56   the last reply, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 152
BEATS = 3
OUT = Path(sys.argv[1])
rng = random.Random(2026050977)
SWING = F(2, 3)  # the second eighth of a beat lands two thirds of the way

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, STICK, SNARE, HAT, PEDAL_HAT, RIDE, RIDE_BELL, CRASH = 36, 37, 38, 42, 44, 51, 53, 49


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def sw(beat) -> F:
    """An eighth position moved to its swung place."""
    b = F(beat)
    whole = b.numerator // b.denominator
    part = b - whole
    return whole + (SWING if part == F(1, 2) else part)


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
        self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return F(BEATS * (n - 1))


FORM = [("intro", 1, 5), ("canvas", 5, 21), ("shadow", 21, 37), ("canvas2", 37, 53), ("tag", 53, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
CANVAS = ["Cmaj7", "G6", "Am7", "Fmaj7", "Cmaj7", "G", "Fmaj7", "G6",
          "Cmaj7", "G6", "Fmaj7", "G", "Am7", "Fmaj7", "Dm7", "G6"]
SHADOW = ["Am7", "Em7", "Fmaj7", "E7", "Am7", "Dm7", "G7", "Cmaj7",
          "Fmaj7", "Em7", "Dm7", "Am7", "Fmaj7", "Bm7b5", "E7", "Am7"]
HARMONY = {"intro": ["Cmaj7", "Am7", "Dm7", "G7"], "canvas": CANVAS, "shadow": SHADOW, "canvas2": CANVAS,
           "tag": ["Cmaj7", "Am7", "Dm7", "G7"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Cmaj7": ("C", "E", "G", "B"), "G6": ("G", "B", "D", "E"), "G": ("G", "B", "D"), "G7": ("G", "B", "D", "F"),
         "Am7": ("A", "C", "E", "G"), "Fmaj7": ("F", "A", "C", "E"), "Em7": ("E", "G", "B", "D"),
         "Dm7": ("D", "F", "A", "C"), "E7": ("E", "G#", "B", "D"), "Bm7b5": ("B", "D", "F", "A")}

#: The canvas hook (two bars): up to the sixth, then down the scale. (beat, beats, note)
HOOK = [(0, F(1, 2), "C5"), (F(1, 2), F(1, 2), "D5"), (1, F(1, 2), "E5"), (F(3, 2), 1, "G5"),
        (F(5, 2), F(1, 2), "A5"), (3, F(1, 2), "G5"), (F(7, 2), F(3, 4), "F5"), (F(17, 4), F(1, 4), "E5"),
        (F(9, 2), F(1, 2), "D5"), (5, 1, "C5")]
#: The gallery's reply (two bars): up the scale from the fifth and home.
REPLY = [(0, F(1, 2), "G4"), (F(1, 2), F(1, 2), "A4"), (1, F(1, 2), "B4"), (F(3, 2), F(1, 2), "C5"),
         (2, F(3, 4), "D5"), (F(11, 4), F(1, 4), "C5"), (3, F(1, 2), "B4"), (F(7, 2), F(1, 2), "A4"),
         (4, 2, "G4")]
#: The shadow's tune (eight bars, played twice): the hook's leap and fall, in A minor.
SHADE = [
    [(0, F(1, 2), "A4"), (F(1, 2), F(1, 2), "B4"), (1, F(1, 2), "C5"), (F(3, 2), F(3, 2), "E5")],
    [(0, 1, "D5"), (1, 2, "B4")],
    [(0, F(1, 2), "A4"), (F(1, 2), F(1, 2), "C5"), (1, F(1, 2), "E5"), (F(3, 2), F(3, 2), "G5")],
    [(0, 1, "F5"), (1, 1, "E5"), (2, 1, "D5")],
    [(0, F(1, 2), "C5"), (F(1, 2), F(1, 2), "E5"), (1, F(1, 2), "A5"), (F(3, 2), F(3, 2), "G5")],
    [(0, 1, "F5"), (1, 2, "D5")],
    [(0, F(1, 2), "B4"), (F(1, 2), F(1, 2), "D5"), (1, F(1, 2), "F5"), (F(3, 2), F(3, 2), "E5")],
    [(0, 3, "C5")],
]

guitar = Clip(0.003, 3, midi("E3"), midi("A5"))
vibes = Clip(0.0, 3, midi("F3"), midi("F6"))
rhodes = Clip(0.004, 3, midi("C3"), midi("C6"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
kit = Clip(0.003, 4, 35, 59)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in notes:
        clip.note(T(n) + sw(beat), F(length) * legato, midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("canvas", "canvas2"):
        for k in range(0, 16, 4):
            tune(guitar, a + k, HOOK, 88 if name == "canvas" else 94)
            tune(vibes, a + k + 2, REPLY, 80)
            if name == "canvas2":  # together: the vibes shadow the hook a sixth under, the guitar the reply
                tune(vibes, a + k, [(b, l, x) for b, l, x in HOOK if l >= 1], 70, -8)  # G over B, C over E
    if name == "shadow":
        for k in range(16):
            tune(vibes, a + k, SHADE[k % 8], 84)
            if k % 8 in (1, 5):  # the guitar answers low in the held bars
                for i, key in enumerate(tones(PROG[a + k - 1], midi("E3"), midi("E4"))[:3]):
                    guitar.note(T(a + k) + 1 + sw(F(i, 2)), F(2, 5), key, 78)
    if name == "tag":
        tune(vibes, a + 2, REPLY, 76)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    r = root_at(chord, "E1")
    if r < midi("G1"):
        r += 12
    nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
    # The bass: a waltz's root and fifth, walking in the shadow.
    if section == "shadow":
        target = root_at(nxt, "E1") + (12 if root_at(nxt, "E1") < midi("G1") else 0)
        third = tones(chord, r + 1, r + 7)[0]
        approach = target - 1 if target - 1 > r else target + 1
        for beat, key in ((0, r), (1, third), (2, approach)):
            bass.note(t + beat, F(9, 10), key, 92 if beat == 0 else 82)
    else:
        bass.note(t, F(19, 10), r, 94)
        fifth = next(p for p in tones(chord, r + 5, r + 8)) if tones(chord, r + 5, r + 8) else r + 7
        bass.note(t + 2, F(9, 10), fifth, 80)
    # The Rhodes: rootless voicings on two and three.
    voicing = []
    for p in tones(chord, midi("E3"), midi("D5")):  # rootless, each pitch class once
        if p % 12 != NOTE[CHORD[chord][0]] and p % 12 not in {q % 12 for q in voicing}:
            voicing.append(p)
    voicing = voicing[:3]
    for beat, vel in ((1, 70), (2, 64)):
        rhodes.note(t + beat, F(3, 4), voicing, vel)
    # The kit: the ride in swung eighths, the brushed snare on three, the kick light on one.
    for beat in range(3):
        kit.note(t + beat, F(1, 4), RIDE, 70)
        if beat >= 1:
            kit.note(t + beat + SWING, F(1, 4), RIDE, 54)
    kit.note(t + 1, F(1, 4), PEDAL_HAT, 56)
    kit.note(t + 2, F(1, 2), STICK if section in ("intro", "shadow", "tag") else SNARE, 72)
    kit.note(t, F(1, 2), KICK, 80)
    if k == 0 and section in ("canvas", "shadow", "canvas2"):
        kit.note(t, F(2), CRASH, 84)

for clip in (guitar, vibes, rhodes, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
VIBES = "instrument_backend: {kind: sfz, sfz_glob: '**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"guitar": 11.0, "vibes": 1.0, "rhodes": 0.0, "bass": 0.0, "kit": 2.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


GUITAR_CHAIN = f"""    guitar:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.26, Tone: 0.42, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 120}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2600, q: 0.8, db: -3.5}}
        - {{processor: lowpass, cutoff_hz: 4500}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 6.0, release_ms: 100.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {GAIN["guitar"]}}}
        - {{processor: balance, position: -0.15}}"""

ENERGY = {"intro": 0.45, "canvas": 0.65, "shadow": 0.6, "canvas2": 0.75, "tag": 0.5}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: artists_guild_chiaroscuro
title: Chiaroscuro
description: >-
  The Artists Guild: a café jazz waltz in C, 3/4 at 152 BPM, swung. The
  canvas hook on a clean jazz guitar, the gallery's reply on a vibraphone,
  a Rhodes on two and three, an upright bass, a ride and a brushed snare;
  in the middle the light turns (A minor), the vibes lead and the bass
  walks. Generated by dev/compose_artists_guild_chiaroscuro.py: edit that,
  not this file.
notes:
  - 'Form: intro 1-4, canvas 5-20, shadow 21-36, canvas2 37-52, tag 53-56; the whole file loops.'
  - 'The canvas hook and the gallery reply are the first version''s tunes; every melody is original.'
seed: 2026050977
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: C major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: guitar, group: guitar, program: jazz_guitar, volume: 104, pan: 52, expression: 110, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 82, expression: 104, {VIBES}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 100, pan: 40, expression: 104, {sfz("epiano.rhodes")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 112, pan: 60, expression: 112, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
parts:
{part("guitar_part", "guitar", guitar)}
{part("vibes_part", "vibes", vibes)}
{part("rhodes_part", "rhodes", rhodes)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{GUITAR_CHAIN}
{chain("vibes", 200, 0.26, 2.2, 8000, 0.35)}
{chain("rhodes", 90, 0.2, 1.8, 6000, -0.3)}
{chain("bass", 35, 0.08, 1.2, 3500)}
{chain("kit", 30, 0.14, 1.4, 10000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhodes, bass, kit]
    tune: [guitar, vibes]
  sections:
    - {{id: guild, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
