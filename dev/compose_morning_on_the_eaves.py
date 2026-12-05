"""Morning on the Eaves: the ninja zone at sunrise. Writes its MusicIR v3 score:

    python3 dev/compose_morning_on_the_eaves.py scores/active/morning_on_the_eaves.music.yaml

The first version (scores/archive/morning_on_the_eaves_v1.music.yaml) was a
spacious 100 BPM ambience of koto, strings and a distant shakuhachi, a
companion to The Last Lantern ("kinda a downer"); Jon gave it 5.1. The
rising D-major pentatonic of its koto hook was the right idea, so here it
is a morning you want to run across: a dan tranh (the koto's cousin) has a
hook that climbs the pentatonic, a Rhodes comps sunny major sevenths, a
slap bass keeps busy, a light kit and two taiko strokes mark each phrase;
a synth lead sings the chorus with the zither under it, a shamisen takes
the bridge in E minor, and sparrows (a piccolo) chirp on the roof tiles.
The tunes stay on the pentatonic (no C-sharp, no G), so the harmony can be
any of the sunny chords under them.

120 BPM, 4/4. D major. 40 bars, 1:20; the whole file loops.
  intro    1-4    sparrows, the zither's first climb, the Rhodes
  hook     5-12   the zither hook over the band
  chorus  13-20   the synth sings, the zither an octave under
  bridge  21-28   E minor and C: the shamisen riff, the zither answering
  hook2   29-36   the hook with the synth on top
  outro   37-40   the climb again, the sparrows, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 120
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120505)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, STICK, SNARE, HAT, PEDAL_HAT, OPEN_HAT, RIDE, CRASH = 36, 37, 38, 42, 44, 46, 51, 49
TAIKO = 60  # VCSL Bass Drum 1 maps only key 60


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


FORM = [("intro", 1, 5), ("hook", 5, 13), ("chorus", 13, 21), ("bridge", 21, 29), ("hook2", 29, 37), ("outro", 37, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
HOOK_CH = ["Dmaj7", "Bm7", "Gmaj7", "A7sus4", "Dmaj7", "Em7", "Gmaj7", "A7sus4"]
CHORUS_CH = ["Gmaj7", "A7sus4", "F#m7", "Bm7", "Gmaj7", "A7sus4", "Dmaj7", "Dmaj7"]
BRIDGE_CH = ["Em7", "Em7", "Cmaj7", "Cmaj7", "Em7", "Em7", "Cmaj7", "A7sus4"]
EDGE = ["Dmaj7", "Gmaj7", "Dmaj7", "A7sus4"]
HARMONY = {"intro": EDGE, "hook": HOOK_CH, "chorus": CHORUS_CH, "bridge": BRIDGE_CH, "hook2": HOOK_CH, "outro": EDGE}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Dmaj7": ("D", "F#", "A", "C#"), "Bm7": ("B", "D", "F#", "A"), "Gmaj7": ("G", "B", "D", "F#"),
         "A7sus4": ("A", "D", "E", "G"), "Em7": ("E", "G", "B", "D"), "F#m7": ("F#", "A", "C#", "E"),
         "Cmaj7": ("C", "E", "G", "B")}

#: The zither's hook (eight bars), climbing the D-major pentatonic. (bar, beat, beats, note)
HOOK = [
    (0, 0, F(1, 2), "A4"), (0, F(1, 2), F(1, 2), "B4"), (0, 1, F(1, 2), "D5"), (0, F(3, 2), 1, "E5"),
    (0, F(5, 2), F(1, 2), "F#5"), (0, 3, 1, "A5"),
    (1, 0, F(3, 4), "B5"), (1, F(3, 4), F(3, 4), "A5"), (1, F(3, 2), F(1, 2), "F#5"), (1, 2, 1, "E5"),
    (1, 3, F(1, 2), "D5"), (1, F(7, 2), F(1, 2), "E5"),
    (2, 0, F(3, 2), "F#5"), (2, F(3, 2), F(1, 2), "D5"), (2, 2, 1, "B4"), (2, 3, F(1, 2), "A4"), (2, F(7, 2), F(1, 2), "B4"),
    (3, 0, 2, "D5"), (3, 2, F(1, 2), "E5"), (3, F(5, 2), F(3, 2), "A4"),
    (4, 0, F(1, 2), "D5"), (4, F(1, 2), F(1, 2), "F#5"), (4, 1, F(1, 2), "A5"), (4, F(3, 2), 1, "B5"),
    (4, F(5, 2), F(1, 2), "A5"), (4, 3, 1, "F#5"),
    (5, 0, F(3, 4), "B5"), (5, F(3, 4), F(3, 4), "A5"), (5, F(3, 2), F(1, 2), "E5"), (5, 2, 2, "F#5"),
    (6, 0, F(1, 2), "D5"), (6, F(1, 2), F(1, 2), "E5"), (6, 1, F(1, 2), "F#5"), (6, F(3, 2), F(1, 2), "A5"),
    (6, 2, 1, "B5"), (6, 3, 1, "A5"),
    (7, 0, 3, "E5"), (7, 3, 1, "D5"),
]
#: The chorus (eight bars) for the synth.
CHORUS = [
    (0, 0, F(3, 4), "B5"), (0, F(3, 4), F(3, 4), "A5"), (0, F(3, 2), 1, "B5"), (0, F(5, 2), F(1, 2), "D6"), (0, 3, 1, "B5"),
    (1, 0, F(3, 2), "A5"), (1, F(3, 2), F(1, 2), "E5"), (1, 2, 2, "D5"),
    (2, 0, F(3, 4), "A5"), (2, F(3, 4), F(3, 4), "F#5"), (2, F(3, 2), 1, "E5"), (2, F(5, 2), F(1, 2), "F#5"), (2, 3, 1, "A5"),
    (3, 0, 2, "B5"), (3, 2, 1, "A5"), (3, 3, 1, "F#5"),
    (4, 0, F(3, 4), "B5"), (4, F(3, 4), F(3, 4), "A5"), (4, F(3, 2), 1, "B5"), (4, F(5, 2), F(1, 2), "D6"), (4, 3, 1, "B5"),
    (5, 0, F(3, 4), "D6"), (5, F(3, 4), F(3, 4), "E6"), (5, F(3, 2), F(5, 2), "D6"),
    (6, 0, F(1, 2), "A5"), (6, F(1, 2), F(1, 2), "F#5"), (6, 1, 1, "E5"), (6, 2, 2, "D5"),
    (7, 0, 3, "D5"),
]
#: The shamisen's bridge riff (two bars) in E minor pentatonic, which sits on E minor and C alike.
RIFF = [
    [(0, F(1, 2), "E4"), (F(1, 2), F(1, 4), "E4"), (F(3, 4), F(1, 4), "G4"), (1, F(1, 2), "A4"), (F(3, 2), F(1, 2), "B4"),
     (2, F(1, 2), "D5"), (F(5, 2), F(1, 2), "B4"), (3, F(1, 2), "A4"), (F(7, 2), F(1, 2), "G4")],
    [(0, F(1, 2), "B4"), (F(1, 2), F(1, 2), "A4"), (1, F(1, 2), "G4"), (F(3, 2), F(1, 2), "E4"), (2, 1, "D4"),
     (3, F(1, 2), "E4"), (F(7, 2), F(1, 2), "G4")],
]
#: The zither's answers in the bridge: a climb on each held bar.
ANSWER = [(2, F(1, 4), "E5"), (F(9, 4), F(1, 4), "G5"), (F(5, 2), F(1, 4), "A5"), (F(11, 4), F(1, 4), "B5"), (3, 1, "D6")]

zither = Clip(0.003, 4, midi("B2"), midi("D6"))
synth = Clip(0.002, 3, midi("C4"), midi("G6"))
shamisen = Clip(0.003, 4, midi("C3"), midi("C6"))
rhodes = Clip(0.004, 3, midi("C3"), midi("C6"))
bass = Clip(0.003, 4, midi("E1"), midi("G3"))
birds = Clip(0.0, 6, midi("D5"), midi("C8"))
kit = Clip(0.003, 4, 35, 59)
taiko = Clip(0.002, 4, 60, 60)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


SUNG: dict[int, set[int]] = {}


def melody(clip: Clip, a: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for bar, beat, length, name in notes:
        clip.note(T(a + bar) + beat, F(length) * legato, midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))
        if length >= F(1, 2):
            SUNG.setdefault(a + bar, set()).add(midi(name) + shift)


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0):
    for beat, length, name in notes:
        clip.note(T(n) + beat, F(length) * F(9, 10), midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))


def chirp(at, vel: int = 80):
    """A sparrow: a grace note and its landing, high."""
    grace, top = rng.choice([("A6", "B6"), ("B6", "D7"), ("D7", "E7"), ("F#6", "A6"), ("E7", "D7")])
    birds.note(at, F(1, 16), midi(grace), vel - 10)
    birds.note(at + F(1, 12), F(1, 8), midi(top), vel)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("intro", "outro"):
        melody(zither, a + 2, HOOK[:6], 80)  # the first climb
        for k in range(4):
            for at in (F(5, 2), F(7, 2)) if k % 2 == 0 else (F(3, 2),):
                chirp(T(a + k) + at, 78)
            if k % 2 == 1:
                chirp(T(a + k) + F(3), 72)
    if name in ("hook", "hook2"):
        melody(zither, a, HOOK, 92)
        if name == "hook2":  # the synth on top, an octave up, only where the hook holds
            for bar, beat, length, nm in HOOK:
                if length >= 1 and midi(nm) + 12 <= midi("G6"):
                    synth.note(T(a + bar) + beat, F(length) * F(9, 10), midi(nm) + 12, 72)
    if name == "chorus":
        melody(synth, a, CHORUS, 90)
        melody(zither, a, CHORUS, 80, -12)
    if name == "bridge":
        for k in range(8):
            tune(shamisen, a + k, RIFF[k % 2], 96)
            for beat, length, nm in RIFF[k % 2]:
                if length >= F(1, 2):
                    SUNG.setdefault(a + k, set()).add(midi(nm))
            if k % 2 == 1 and k < 7:
                tune(zither, a + k, ANSWER, 86)
        chirp(T(b - 1) + F(13, 4), 76)

# ---- The band --------------------------------------------------------------------------------------


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E1")
    nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
    # The Rhodes: rootless voicings, pushed on the sixteenths.
    voicing = []
    for p in tones(chord, midi("E3"), midi("E4")):
        if p % 12 != NOTE[CHORD[chord][0]] and p % 12 not in {q % 12 for q in voicing}:
            voicing.append(p)
    voicing = clear(voicing[:3], n)
    if section in ("intro", "outro"):
        rhodes.note(t, F(39, 10), voicing, 62)
    else:
        for beat, length, vel in ((0, F(3, 4), 74), (F(7, 4), F(1, 2), 66), (F(5, 2), F(5, 4), 70)):
            rhodes.note(t + beat, length, voicing, vel)
    if section == "intro" and k < 2:
        continue
    # The slap bass: the root, the octave pop, the fifth, and a step into the next chord.
    fifth = next(iter(tones(chord, r + 6, r + 8)), r + 7)
    target = root_at(nxt, "E1")
    step = target - 5 if target - 5 >= midi("E1") else target + 7  # the next chord's fifth, below it
    pattern = ((0, F(2, 5), r, 100), (F(3, 4), F(1, 5), r, 70), (1, F(1, 5), r + 12, 92), (F(3, 2), F(2, 5), fifth, 82),
               (F(5, 2), F(1, 5), r, 80), (F(11, 4), F(1, 5), r + 12, 90), (3, F(2, 5), fifth, 80), (F(7, 2), F(2, 5), step, 78))
    for beat, length, key, vel in pattern if section not in ("intro", "outro") else pattern[:1]:
        bass.note(t + beat, length if section not in ("intro", "outro") else F(39, 10), key, vel)

    # ---- The kit and the taiko ----
    if section in ("intro", "outro"):
        for e in range(8):
            kit.note(t + F(e, 2), F(1, 4), HAT, 56 if e % 2 == 0 else 42)
        kit.note(t, F(1, 2), KICK, 76)
        kit.note(t + 2, F(1, 2), STICK, 62)
        continue
    for s in range(16):
        pos = F(s, 4)
        vel = 72 if s % 4 == 0 else (58 if s % 2 == 0 else 44)
        kit.note(t + pos, F(1, 6), OPEN_HAT if (section == "chorus" and s == 14) else HAT, vel)
    for pos in (0, F(7, 4), F(5, 2)):
        kit.note(t + pos, F(1, 2), KICK, 96 if pos == 0 else 84)
    for pos in (1, 3):
        kit.note(t + pos, F(1, 2), SNARE if section != "bridge" else STICK, 94 if section != "bridge" else 80)
    if k == 0:
        kit.note(t, F(2), CRASH, 92)
    if k % 4 == 3:  # two taiko strokes close every phrase
        taiko.note(t + 3, F(1, 2), TAIKO, 104)
        taiko.note(t + F(7, 2), F(1, 2), TAIKO, 112)
        taiko.note(t + F(13, 4), F(1, 4), TAIKO, 64)

ALL = {"zither": zither, "synth": synth, "shamisen": shamisen, "rhodes": rhodes, "bass": bass, "birds": birds,
       "kit": kit, "taiko": taiko}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def curve(points: dict[int, float]) -> str:
    body = ", ".join(f"{k}: {v}" for k, v in sorted(points.items()))
    return f"tuning_correction: {{mode: curve, interpolation: linear, max_abs_cents: 50, points: {{{body}}}}}, "


#: The Dan Tranh's measured tuning, the same curve history_east_asia_ink_and_silk uses.
ZITHER_TUNING = {47: 0, 49: 0, 50: -16, 51: 0, 56: 0, 57: -7, 58: 0, 61: 0, 62: -39, 63: 0, 64: -10, 65: 0, 66: 0,
                 67: 8, 68: 0, 84: 0}

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"zither": 15.0, "synth": -12.0, "shamisen": -18.0, "rhodes": -2.0, "bass": 8.0, "birds": 8.0, "kit": 1.0,
        "taiko": 2.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ZITHER_CHAIN = f"""    zither:
      chain:
        - {{processor: highpass, cutoff_hz: 150}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 3600, q: 0.8, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {GAIN["zither"]}}}
        - {{processor: balance, position: -0.1}}"""

ENERGY = {"intro": 0.4, "hook": 0.7, "chorus": 0.85, "bridge": 0.7, "hook2": 0.85, "outro": 0.45}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.65, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: morning_on_the_eaves
title: Morning on the Eaves
description: >-
  The ninja zone at sunrise, D major at 120 BPM. A dan tranh hook climbs the
  D-major pentatonic over sunny Rhodes sevenths, a slap bass and a light kit
  with two taiko strokes on every phrase end; a synth lead sings the chorus
  over the zither, a shamisen riff takes the E-minor bridge, and a piccolo
  sparrow chirps on the roof tiles. Generated by
  dev/compose_morning_on_the_eaves.py: edit that, not this file.
notes:
  - 'Form: intro 1-4, hook 5-12, chorus 13-20, bridge 21-28, hook2 29-36, outro 37-40; the whole file loops.'
  - 'The rising pentatonic hook keeps the first version''s idea; every melody is original. The dan tranh stands in for a koto.'
seed: 2026120505
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: D major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: zither, group: zither, program: koto, volume: 108, pan: 54, expression: 110, {curve(ZITHER_TUNING)}{vcsl("Chordophones/Zithers/Dan Tranh - Normal")}}}
  - {{name: synth, group: synth, program: lead_square, volume: 100, pan: 70, expression: 104, tuning_correction: {{mode: global, cents: 9.8}}, instrument_backend: {{kind: surge, patch: 'Leads/Classic Lead 2'}}}}
  - {{name: shamisen, group: shamisen, program: shamisen, volume: 108, pan: 74, expression: 110, instrument_backend: {{kind: soundfont, renderer: fluidsynth-cli, library_ref: japan.shamisen}}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 100, pan: 40, expression: 104, {sfz("epiano.rhodes")}}}
  - {{name: bass, group: bass, program: slap_bass_1, volume: 112, pan: 64, expression: 112, tuning_correction: {{mode: global, cents: -9.0}}, {sfz("bass.swag")}}}
  - {{name: birds, group: birds, program: piccolo, volume: 96, pan: 96, expression: 100, {sfz("vpo.piccolo_solo_perf")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: taiko, group: taiko, is_drum: true, volume: 108, pan: 60, expression: 110, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{ZITHER_CHAIN}
{chain("synth", 200, 0.22, 1.8, 7000, 0.15)}
{chain("shamisen", 150, 0.2, 1.6, 7000, 0.3)}
{chain("rhodes", 110, 0.18, 1.6, 6000, -0.3)}
{chain("bass", 35, 0.04, 1.0, 4000)}
{chain("birds", 600, 0.3, 2.0, 10000, 0.6)}
{chain("kit", 30, 0.1, 1.0, 9000)}
{chain("taiko", 30, 0.25, 1.8, 3000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -3.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.15, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhodes, bass, kit, taiko]
    tune: [zither, synth, shamisen, birds]
  sections:
    - {{id: eaves, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
