"""Countably Many Stars: the night music of the Math dimension's central town.
Writes its MusicIR v3 score:

    python3 dev/compose_math_town_night.py scores/active/math_town_night.music.yaml

Jon, 2026-10-15: the town gets a day/night cycle, "so music for morning,
daytime, evening, and nighttime is a good idea." Jon on the night cue,
2026-11-18: "the song is good, but it's not a good peaceful town night
music. It feels more forboding than it should." The first fix moved its
notes from D Dorian to F Lydian; his review of that (5.9): "way too dark and
sombre, feels foreboding in a bad way that a tune in a peaceful zone should
not feel." So this is a new composition, and a warm one: a bossa nova on a
quiet street after dark. An acoustic guitar plays the bossa pattern, an
upright bass walks in two, a soft kit keeps the side-stick clave with a
shaker, a Rhodes holds warm chords, a vibraphone sings the tune, a flute
answers from an open window, and a celesta counts the stars as they come
out: 1, 1, 2, 3, 5, 8 of them. Major key throughout, no minor tonic, no
held dissonance; the chords drop any tone a step from the tune.

The four town cues share the Euclid Street motif, scale degrees 1 5 4 3 |
2 3 5, a premise and its conclusion. In Bb: Bb F Eb D | C D F. The vibes open
the tune with it; the flute states it to close its answer.
Every melody is original.

76 BPM, 4/4, straight eighths. Bb major. 48 bars, about 2:32. The guitar,
the bass and the kit run the whole file, and bars 41-48 and 1-8 are one
sixteen-bar stretch of the same groove, so the loop point sits inside it.
  evening    1-8    the groove: guitar, bass, side stick, Rhodes; first stars
  song       9-16   the vibraphone's tune, opening on the motif
  window    17-24   the flute answers from an open window
  stars     25-32   the Rhodes sings softly; the celesta counts the stars
  song2     33-40   the tune again, the flute a third under
  lamps     41-48   the groove, into the groove at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 76
OUT = Path(sys.argv[1])
rng = random.Random(1874)  # Cantor: the reals are uncountable; the stars, mercifully, are not

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: General MIDI drums, as the Naked kit maps them.
KICK, SIDE, HAT, PEDAL_HAT = 36, 37, 42, 44
#: VCSL Shaker, Small: 66 and 67 are the low fast shakes.
SHAKE_A, SHAKE_B = 66, 67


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
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


FORM = [("evening", 1, 9), ("song", 9, 17), ("window", 17, 25), ("stars", 25, 33), ("song2", 33, 41),
        ("lamps", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

GROOVE_PROG = ["Bb", "Gm", "Cm", "F"] * 2
SONG_PROG = ["Bb", "Dm", "Eb", "F", "Bb", "Gm", "Cm", "F"]
WINDOW_PROG = ["Eb", "F", "Dm", "Gm", "Eb", "F", "Bb", "Bb"]
STARS_PROG = ["Gm", "Eb", "Bb", "F"] * 2
PROG = GROOVE_PROG + SONG_PROG + WINDOW_PROG + STARS_PROG + SONG_PROG + GROOVE_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Bb": ["Bb", "D", "F"], "Gm": ["G", "Bb", "D"], "Cm": ["C", "Eb", "G"], "F": ["F", "A", "C"],
         "Dm": ["D", "F", "A"], "Eb": ["Eb", "G", "Bb"]}
#: The colour each chord's Rhodes voicing adds: a ninth on the major chords, the minor seventh on the minor
#: ones (a ninth there sits a half step under the minor third), never a major seventh.
COLOUR = {"Bb": ["C"], "Gm": ["F"], "Cm": ["Bb"], "F": ["G"], "Dm": ["C"], "Eb": ["F"]}


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def voicing(chord: str, low: str, colour: bool = True) -> list[int]:
    names = CHORD[chord][1:] + CHORD[chord][:1] + (COLOUR[chord] if colour else [])
    out, floor = [], midi(low)
    for name in names:
        pitch = 12 * (floor // 12) + NOTE[name]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


# ---- Tunes ---------------------------------------------------------------------------------------------
SONG = [
    [(0, 1, "Bb4"), (1, 1, "F5"), (2, 1, "Eb5"), (3, 1, "D5")],          # the premise: 1 5 4 3
    [(0, 1, "C5"), (1, 1, "D5"), (2, 2, "F5")],                          # the conclusion: 2 3 5
    [(0, 1.5, "G5"), (1.5, 0.5, "F5"), (2, 1, "Eb5"), (3, 1, "Bb4")],
    [(0, 2, "C5"), (2, 1, "A4"), (3, 1, "C5")],
    [(0, 1, "D5"), (1, 1, "F5"), (2, 2, "Bb5")],
    [(0, 2, "G5"), (2, 1, "D5"), (3, 1, "Bb4")],
    [(0, 1, "Eb5"), (1, 0.5, "D5"), (1.5, 0.5, "C5"), (2, 1, "G4"), (3, 1, "Bb4")],
    [(0, 1, "A4"), (1, 1, "C5"), (2, 2, "F5")],
]
WINDOW = [
    [(0, 1, "G5"), (1, 1, "Bb5"), (2, 1, "G5"), (3, 1, "Eb5")],
    [(0, 1, "F5"), (1, 1, "A5"), (2, 2, "C6")],
    [(0, 1.5, "D6"), (1.5, 0.5, "C6"), (2, 1, "A5"), (3, 1, "F5")],
    [(0, 3, "G5"), (3, 1, "D5")],
    [(0, 1, "Eb5"), (1, 1, "G5"), (2, 1.5, "Bb5"), (3.5, 0.5, "G5")],
    [(0, 1, "A5"), (1, 1, "C6"), (2, 1, "A5"), (3, 1, "F5")],
    [(0, 1, "Bb5"), (1, 1, "F5"), (2, 1, "Eb5"), (3, 1, "D5")],          # the premise, an octave up
    [(0, 1, "C5"), (1, 1, "D5"), (2, 2, "F5")],                          # and its conclusion
]
STARS = [
    [(0, 2, "D5"), (2, 1, "Bb4"), (3, 1, "G4")],
    [(0, 1, "G4"), (1, 1, "Bb4"), (2, 2, "Eb5")],
    [(0, 1.5, "D5"), (1.5, 0.5, "C5"), (2, 2, "Bb4")],
    [(0, 2, "A4"), (2, 2, "C5")],
    [(0, 1, "Bb4"), (1, 1, "D5"), (2, 2, "G5")],
    [(0, 1, "G5"), (1, 1, "F5"), (2, 2, "Eb5")],
    [(0, 1.5, "F5"), (1.5, 0.5, "D5"), (2, 2, "Bb4")],
    [(0, 2, "C5"), (2, 2, "A4")],
]

vibes = Clip(0.003, 3, 53, 89)          # VCSL Vibraphone, soft mallets
flute = Clip(0.004, 3, midi("C4"), midi("C7"))
rhodes = Clip(0.002, 3, midi("E2"), midi("C6"))
rhodes_tune = Clip(0.003, 3, midi("E2"), midi("C6"))
celesta = Clip(0.002, 3, 60, 108)       # Sonatina celeste: C4 to C8
guitar = Clip(0.0, 3, midi("E2"), midi("E6"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
kit = Clip(0.003, 4)
shaker = Clip(0.004, 5, 60, 70)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * legato,
                      midi(name) + shift, vel + (5 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int):
    """A second part under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord))
            if under >= clip.lo:
                clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * F(9, 10),
                          under, vel)


play(SONG, 9, vibes, 92)
play(WINDOW, 17, flute, 88)
play(STARS, 25, rhodes_tune, 84)
play(SONG, 33, vibes, 94)
harmony_under(SONG, 33, flute, 74)
TUNES = (vibes, flute, rhodes_tune)


def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    """A chord without any tone a step or half step from a tune note sounding with it."""
    sounding = {m % 12 for clip in TUNES for t, d, ms, _ in clip.events if t < at + dur and at < t + d for m in ms}
    return [p for p in pitches if not any((p - m) % 12 in (1, 2, 10, 11) for m in sounding)]


# ---- Rhodes: warm chords, two to a bar ----------------------------------------------------------------
for n in range(1, END_BAR):
    chord = PROG[n - 1]
    low = "D3" if SECTION[n] != "stars" else "A2"
    for half in (0, 2):
        at = T(n) + half
        kept = clear_of_tune(at, F(2), voicing(chord, low))
        if kept:
            rhodes.note(at, F(2) - F(1, 8), kept, 62 if half == 0 else 56)

# ---- Guitar: the bossa pattern (thumb on one and three, chords syncopated over two bars) ---------------
GSHAPE = {"Bb": ["Bb2", "F3", "Bb3", "D4"], "Gm": ["G2", "D3", "G3", "Bb3", "D4"], "Cm": ["C3", "G3", "C4", "Eb4"],
          "F": ["F2", "C3", "F3", "A3", "C4"], "Dm": ["D3", "A3", "D4", "F4"], "Eb": ["Eb3", "Bb3", "Eb4", "G4"]}
BOSSA = [[0, 1.5, 2.5], [0.5, 2, 3]]
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    shape = [midi(x) for x in GSHAPE[chord]]
    for beat in (0, 2):
        guitar.note(t + beat, F(1), shape[0], 70)
    for pos in BOSSA[(n - 1) % 2]:
        at = t + F(pos).limit_denominator(4)
        kept = clear_of_tune(at, F(1, 2), shape[1:])
        for s, pitch in enumerate(kept):
            guitar.note(at + F(s, 160), min(F(1, 2), t + 4 - at), pitch, 60)

# ---- Bass, kit and shaker -----------------------------------------------------------------------------
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    r = root(chord)
    bass.note(t, F(3, 2), r, 84)
    bass.note(t + F(3, 2), F(1, 2), r + 7, 70)
    bass.note(t + 2, F(3, 2), r + 7 if chord != "F" else r - 5 + 12, 78)
    bass.note(t + F(7, 2), F(1, 2), r, 68)
    # The side stick plays the bossa clave across two bars; the kick is soft on one and the "and" of two.
    clave = [0, 1.5, 3] if n % 2 == 1 else [1, 2.5]
    for pos in clave:
        kit.note(t + F(pos).limit_denominator(4), F(1, 8), SIDE, 66)
    kit.note(t, F(1, 8), KICK, 64)
    kit.note(t + F(3, 2), F(1, 8), KICK, 52)
    kit.note(t + 2, F(1, 8), KICK, 58)
    for k in range(8):
        shaker.note(t + F(k, 2), F(1, 4), SHAKE_A if k % 2 == 0 else SHAKE_B, 40 if k % 2 == 0 else 30)

# ---- The celesta counts the stars: 1, 1, 2, 3, 5, 8 of them, high on the chord ------------------------
COUNTS = {3: 1, 4: 1, 5: 2, 6: 3, 7: 5, 8: 8}                 # the first stars, in the evening groove
COUNTS.update({25 + k: c for k, c in enumerate((1, 1, 2, 3, 5, 8, 5, 3))})
COUNTS.update({43: 1, 44: 1, 45: 2, 46: 3, 47: 5, 48: 8})       # again before the loop: the evening comes round
for n, count in COUNTS.items():
    chord = PROG[n - 1]
    stars = [p for p in range(midi("F5"), midi("F7") + 1) if is_tone(p, chord)]
    span = F(4, count) if count <= 4 else F(1, 2)
    for k in range(count):
        at = T(n) + span * k
        pitch = stars[(k * 2 + n) % len(stars)]
        if clear_of_tune(at, F(1, 2), [pitch]):
            celesta.note(at, F(3, 4), pitch, 58 + (4 if k == 0 else 0))

for clip in (vibes, flute, rhodes, rhodes_tune, celesta, guitar, bass, kit, shaker):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


CELESTE = "instrument_backend: {kind: sfz, optional: false, sfz: '/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/sso-4.0/Sonatina Symphonic Orchestra/Percussion/Celeste.sfz'}"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"vibes": 6.0, "flute": 13.0, "rhodes": 0.0, "celesta": 3.0, "guitar": 0.0, "bass": 4.0, "kit": 10.0,
        "shaker": 16.0}
ENERGY = {"evening": 0.5, "song": 0.55, "window": 0.55, "stars": 0.45, "song2": 0.6, "lamps": 0.5}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.5, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: math_town_night
title: Countably Many Stars
description: >-
  The night music of the central town of the Math dimension: a bossa nova on a
  quiet street after dark. Acoustic guitar in the bossa pattern, upright bass,
  a soft side-stick clave and a shaker, warm Rhodes chords, the tune on a
  vibraphone, a flute answering from an open window, and a celesta counting
  the stars as they come out (1, 1, 2, 3, 5, 8). Bb major, 76 BPM. One of four
  cues for the day and night of the town; it opens its tune on their shared
  Euclid Street motif. Generated by dev/compose_math_town_night.py: edit that,
  not this file.
notes:
  - 'Jon, 2026-10-15: the central town of the Math dimension gets a day/night cycle, "so music for morning, daytime, evening, and nighttime is a good idea." This is the night cue.'
  - 'Jon, 2026-11-18 and on the revision (5.9): "way too dark and sombre, feels foreboding in a bad way that a tune in a peaceful zone should not feel." This is a new composition in a major key: no minor tonic, and the chords drop any tone a step from the tune. The revised version is scores/archive/math_town_night_v1.music.yaml.'
  - 'The family motif (Euclid Street): scale degrees 1 5 4 3 | 2 3 5. In Bb: Bb F Eb D | C D F, on the vibraphone in bars 9-10 and 33-34 and on the flute in bars 23-24.'
  - 'Form: evening 1-8, song 9-16, window 17-24, stars 25-32, song2 33-40, lamps 41-48. Guitar, bass and kit run the whole file; 41-48 and 1-8 are one stretch of the groove.'
  - 'Every melody is original. The acoustic guitar is silent unless CC100 is up; it is set to 126.'
seed: 1874
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: Bb major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 56, expression: 104, {vcsl("Idiophones/Struck Idiophones/Vibraphone - Soft Mallets")}}}
  - {{name: flute, group: flute, program: flute, volume: 100, pan: 80, expression: 104, modulation: 64, {sfz("vpo.flute_solo_perf")}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 100, pan: 46, expression: 104, {sfz("epiano.rhodes")}}}
  - {{name: rhodes_tune, group: rhodes, program: electric_piano_1, volume: 104, pan: 52, expression: 108, {sfz("epiano.rhodes")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 96, pan: 74, expression: 100, {CELESTE}}}
  - {{name: guitar, group: guitar, program: nylon_guitar, volume: 104, pan: 34, expression: 106, controls: {{100: 126}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
  - {{name: shaker, group: shaker, is_drum: true, volume: 96, pan: 84, expression: 100, {vcsl("Idiophones/Struck Idiophones/Shaker, Small")}}}
parts:
{part("vibes_part", "vibes", vibes)}
{part("flute_part", "flute", flute)}
{part("rhodes_part", "rhodes", rhodes)}
{part("rhodes_tune_part", "rhodes_tune", rhodes_tune)}
{part("celesta_part", "celesta", celesta)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("shaker_part", "shaker", shaker)}
processing:
  groups:
{chain("vibes", 120, 0.22, 1.8)}
{chain("flute", 200, 0.24, 2.0)}
{chain("rhodes", 80, 0.18, 1.6)}
{chain("celesta", 300, 0.3, 2.2)}
{chain("guitar", 90, 0.14, 1.4)}
{chain("bass", 35, 0.04, 0.8)}
{chain("kit", 40, 0.12, 1.2)}
{chain("shaker", 300, 0.1, 1.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhodes, guitar, bass, kit, shaker]
    tune: [vibes, flute, celesta]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
