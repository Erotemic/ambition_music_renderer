"""Series A Bloodbath: a tango for the Business dimension's city, Capital.
Writes its MusicIR v3 score:

    python3 dev/compose_series_a_bloodbath.py scores/active/series_a_bloodbath.music.yaml

The first version (2.9) was a venture-capital boss fight in 7/8 on General
MIDI pads. The cue now plays in every room of Capital, where everyone is doing
business and cruelty is "only business". A tango is a negotiation danced as a
knife fight in formal clothes, so this is one: tango nuevo, in suits.

Strings stab the 3-3-2 marcato, a piano chops four to the bar against it and
the upright bass drags into every downbeat. A chromatic harmonica stands in for
the bandoneon and states the theme; the solo violin takes it an octave up while
the harmonica holds the guide tones under it. The bridge goes major, as a term
sheet does on its first page. Then the bloodbath: the low strings stab the
3-3-2 on a C pedal, a bass drum lands on every downbeat and the violin tears
through a variacion in sixteenths. The theme comes back with everyone, and the
marcato vamp it started on carries the loop.

116 BPM, 4/4, C minor, 48 bars, about 1:39.
  marcato  1-4    the 3-3-2 alone: strings, piano, bass
  a        5-12   the theme on harmonica
  a2      13-20   the theme on violin, an octave up; harmonica guide tones
  bridge  21-28   A flat major and down: the violin sings over held strings
  blood   29-36   the variacion over the stabbing pedal
  a3      37-44   the theme on violin and harmonica in octaves, tutti
  vamp    45-48   the marcato again, into bar 1
Every melody here is original.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 116
OUT = Path(sys.argv[1])
rng = random.Random(1974)  # the year a dance hall's music became tango nuevo's concert music

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
DRUM = 60  # the VCSL bass drum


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


FORM = [("marcato", 1, 5), ("a", 5, 13), ("a2", 13, 21), ("bridge", 21, 29), ("blood", 29, 37), ("a3", 37, 45),
        ("vamp", 45, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

VAMP = [[(0, "Cm")], [(0, "Cm")], [(0, "Ab7")], [(0, "G7")]]
A_PROG = [[(0, "Cm")], [(0, "Dm7b5"), (2, "G7")], [(0, "Cm")], [(0, "C7")], [(0, "Fm")], [(0, "Bb7")],
          [(0, "Ebmaj7"), (2, "Abmaj7")], [(0, "Dm7b5"), (2, "G7")]]
BRIDGE = [[(0, "Abmaj7")], [(0, "Gm7")], [(0, "Fm7")], [(0, "Ebmaj7")], [(0, "Dbmaj7")], [(0, "Cm")], [(0, "Ab7")], [(0, "G7")]]
BLOOD = [[(0, "Cm")], [(0, "Cm")], [(0, "Ab")], [(0, "G")], [(0, "Cm")], [(0, "Cm")], [(0, "Db")], [(0, "G7")]]
BARS = VAMP + A_PROG + A_PROG + BRIDGE + BLOOD + A_PROG + VAMP
assert len(BARS) == END_BAR - 1
CHORD = {
    "Cm": ["C", "Eb", "G"], "Ab7": ["Ab", "C", "Eb", "Gb"], "G7": ["G", "B", "D", "F"], "Dm7b5": ["D", "F", "Ab", "C"],
    "C7": ["C", "E", "G", "Bb"], "Fm": ["F", "Ab", "C"], "Bb7": ["Bb", "D", "F", "Ab"], "Ebmaj7": ["Eb", "G", "Bb", "D"],
    "Abmaj7": ["Ab", "C", "Eb", "G"], "Gm7": ["G", "Bb", "D", "F"], "Fm7": ["F", "Ab", "C", "Eb"],
    "Dbmaj7": ["Db", "F", "Ab", "C"], "Ab": ["Ab", "C", "Eb"], "G": ["G", "B", "D"], "Db": ["Db", "F", "Ab"],
}
#: Guide tones under the violin's theme: the harmonica holds a third or seventh a chord.
GUIDE = {"Cm": "Eb4", "Dm7b5": "F4", "G7": "F4", "C7": "E4", "Fm": "Ab4", "Bb7": "Ab4", "Ebmaj7": "G4", "Abmaj7": "G4"}


def chord_at(n: int, beat) -> str:
    current = BARS[n - 1][0][1]
    for at, name in BARS[n - 1]:
        if beat >= at:
            current = name
    return current


def close(chord: str, low: str) -> list[int]:
    """The chord inside the octave above `low`, without a major seventh: packed that close it
    sits a half step under the root and the stab sours."""
    floor = midi(low)
    names = CHORD[chord][:3] if chord.endswith("maj7") else CHORD[chord]
    return sorted(floor + (NOTE[name] - floor) % 12 for name in names)


def until_change(n: int, at) -> F:
    """Beats from `at` to the bar's next chord change (or its end)."""
    later = [F(b) for b, _ in BARS[n - 1] if F(b) > at]
    return (later[0] if later else F(4)) - at


def root(chord: str, low: str = "E1") -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name]
    return pitch + 12 if pitch < midi(low) else pitch


# ---- The theme ------------------------------------------------------------------------------------------
#: Its rhythm is the 3-3-2 itself: three eighths, three eighths, two.
THEME = [
    [(0, 1.5, "G4"), (1.5, 1.5, "C5"), (3, 1, "Eb5")],
    [(0, 0.25, "F5"), (0.25, 0.25, "Eb5"), (0.5, 1, "D5"), (1.5, 0.5, "C5"), (2, 1, "B4"), (3, 1, "D5")],
    [(0, 1.5, "C5"), (1.5, 1.5, "G5"), (3, 0.5, "F5"), (3.5, 0.5, "Eb5")],
    [(0, 2, "E5"), (2, 0.5, "F5"), (2.5, 0.5, "G5"), (3, 1, "Bb5")],
    [(0, 1.5, "Ab5"), (1.5, 0.5, "G5"), (2, 0.5, "F5"), (2.5, 0.5, "Eb5"), (3, 1, "C5")],
    [(0, 1.5, "D5"), (1.5, 1.5, "F5"), (3, 1, "Ab5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "F5"), (2, 1.5, "Eb5"), (3.5, 0.5, "D5")],
    [(0, 1, "C5"), (1, 1, "Ab4"), (2, 1.5, "B4"), (3.5, 0.5, "D5")],
]
BRIDGE_TUNE = [
    [(0, 1.5, "Eb5"), (1.5, 1.5, "Ab5"), (3, 1, "C6")],
    [(0, 3, "Bb5"), (3, 1, "G5")],
    [(0, 1.5, "Ab5"), (1.5, 1.5, "C6"), (3, 1, "Eb6")],
    [(0, 3, "D6"), (3, 1, "Bb5")],
    [(0, 1.5, "F5"), (1.5, 1.5, "Ab5"), (3, 1, "C6")],
    [(0, 2, "Eb6"), (2, 1, "D6"), (3, 1, "C6")],
    [(0, 1.5, "C6"), (1.5, 1.5, "Gb5"), (3, 1, "Eb5")],
    [(0, 2, "D5"), (2, 1, "F5"), (3, 1, "B5")],
]

harmonica = Clip(0.004, 4)
violin = Clip(0.004, 4)
marcato = Clip(0.003, 5)  # violins and violas, short
celli = Clip(0.003, 5)
basses = Clip(0.003, 4)
legato = Clip(0.004, 3)  # held strings in the bridge
piano = Clip(0.003, 5)
bass = Clip(0.003, 4)
drum = Clip(0.002, 4)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato_=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato_, name, vel + (8 if pos in (0, 1.5, 3) else 0), shift)


play(THEME, 5, harmonica, 88)
play(THEME, 13, violin, 90, 12)
for n in range(13, 21):
    for at, chord in BARS[n - 1]:
        span = 2 if len(BARS[n - 1]) > 1 else 4
        harmonica.note(T(n) + at, F(span) - F(1, 8), GUIDE[chord], 70)
play(BRIDGE_TUNE, 21, violin, 88, legato_=F(19, 20))
play(THEME, 37, violin, 100, 12)
play(THEME, 37, harmonica, 96)

# The variacion: sixteenths round the chord, each chord tone turned through the scale note below it.
HARMONIC_MINOR = [0, 2, 3, 5, 7, 8, 11]  # C harmonic minor: the B natural is the bite


def below(pitch: int) -> int:
    pitch -= 1
    while pitch % 12 not in HARMONIC_MINOR:
        pitch -= 1
    return pitch


for k in range(8):
    n = 29 + k
    tones = close(chord_at(n, 0), "G4")
    tones = tones + [p + 12 for p in tones] + [tones[0] + 24]
    line = []
    for b in range(4):
        p, q = (tones[b], tones[b + 1]) if k % 2 == 0 else (tones[5 - b], tones[4 - b])
        line += [p, below(p), p, q]
    for i, pitch in enumerate(line):
        violin.note(T(n) + F(i, 4), F(1, 5), pitch, 88 + (10 if i % 4 == 0 else 0))
# The harmonica wails the theme's first bar high over the last four bars of the bloodbath.
harmonica.note(T(33), F(3, 2), "G5", 96)
harmonica.note(T(33) + F(3, 2), F(3, 2), "C6", 100)
harmonica.note(T(33) + 3, F(4), "Eb6", 104)
harmonica.note(T(35), F(3), "F6", 100)
harmonica.note(T(36), F(2), "D6", 96)
harmonica.note(T(36) + 2, F(2), "B5", 104)

# ---- The band -------------------------------------------------------------------------------------------
THREE_THREE_TWO = (F(0), F(3, 2), F(3))
for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    lift = {"marcato": 0, "a": 0, "a2": 4, "bridge": -6, "blood": 10, "a3": 12, "vamp": 0}[section]
    # Strings: the 3-3-2 stabbed, except in the bridge where they hold.
    if section == "bridge":
        chord = chord_at(n, 0)
        legato.note(t, F(31, 8), close(chord, "G3") + [close(chord, "C5")[0]], 66)
        celli.note(t, F(31, 8), root(chord, "C2"), 64)
    else:
        for at in THREE_THREE_TWO:
            chord = chord_at(n, at)
            vel = 92 + lift + (8 if at == 0 else 0)
            marcato.note(t + at, F(1, 3), close(chord, "G4" if section in ("blood", "a3") else "C4"), vel)
            celli.note(t + at, F(1, 3), root(chord, "C2") + (0 if at != F(3) else 12), vel - 4)
            basses.note(t + at, F(1, 3), root(chord, "C1") + 12, vel - 6)
        if section == "blood":  # the pedal: every eighth on C in the low strings between the stabs
            for i in range(8):
                if F(i, 2) not in THREE_THREE_TWO:
                    celli.note(t + F(i, 2), F(1, 5), "C3", 74)
            drum.note(t, F(1), DRUM, 104)
            drum.note(t + 3, F(1, 2), DRUM, 84)
    # Piano: four to the bar against the 3-3-2, octaves low on one and three.
    for beat in range(4):
        chord = chord_at(n, beat)
        if beat in (0, 2):
            low = root(chord, "C2")
            piano.note(t + beat, F(1, 2), [low, low + 12], 82 + lift)
        else:
            piano.note(t + beat, F(1, 3), close(chord, "Eb4"), 70 + lift)
    # Upright bass: root, fifth, octave on the 3-3-2, and the arrastre: a drag up into the next downbeat.
    nxt = root(chord_at(n + 1 if n + 1 < END_BAR else 1, 0), "E1")
    for at in THREE_THREE_TWO:
        chord = chord_at(n, at)
        r = root(chord, "E1")
        fifth = r + (NOTE[CHORD[chord][2]] - NOTE[CHORD[chord][0]]) % 12
        pitch = {F(0): r, F(3, 2): fifth, F(3): r + 12}[at]
        bass.note(t + at, min(F(5, 4) if at < 3 else F(1, 2), until_change(n, at)), pitch, 94 + lift // 2)
    for i, step in enumerate((-3, -2, -1)):
        bass.note(t + F(7, 2) + F(i, 6), F(1, 7), nxt + 12 + step if nxt + step < midi("E1") else nxt + step, 70 + 8 * i)
    if n in (5, 13, 37):
        drum.note(t, F(1), DRUM, 96)

for clip in (harmonica, violin, marcato, celli, basses, legato, piano, bass, drum):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"harmonica": 3.0, "violin": 5.0, "marcato": 0.0, "celli": 2.0, "basses": 4.5, "legato": -1.5, "piano": 0.0,
        "bass": -3.5, "drum": 3.5}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.95 if name in ('blood', 'a3') else 0.75}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


#: Jon, 2026-11-30: "Too shrill ... Loss pass might help." The violin and the
#: harmonica put 8 dB more of the mix between 2 and 5 kHz than his favourite
#: cues do, so the lead groups lose their bite there and everything above
#: their tone; the marcato strings lose their top.
TAME = {
    "harmonica": (4300, -6.0, 2900),
    "violin": (4600, -6.0, 3100),
    "marcato": (6500, -2.5, 3000),
    "legato": (6500, -2.0, 3000),
}


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    tame = ""
    if group in TAME:
        lp, cut, hz = TAME[group]
        tame = (f"        - processor: parametric_eq\n          bands:\n"
                f"            - {{type: peak, hz: {hz}, q: 0.6, db: {cut}}}\n"
                f"            - {{type: high_shelf, hz: 6000, q: 0.7, db: -3.0}}\n"
                f"        - {{processor: lowpass, cutoff_hz: {lp}}}\n")
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + tame
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: series_a_bloodbath
title: Series A Bloodbath
description: >-
  A tango for Capital, the Business dimension's city: a negotiation danced as
  a knife fight in formal clothes. Strings stab the 3-3-2, piano and upright
  bass drive it, a chromatic harmonica plays the bandoneon's theme and the
  solo violin takes it up; the bloodbath is a violin variacion over a stabbing
  C pedal. C minor, 116 BPM. Generated by dev/compose_series_a_bloodbath.py:
  edit that, not this file.
notes:
  - 'Form: marcato 1-4, a 5-12 (harmonica), a2 13-20 (violin), bridge 21-28, blood 29-36 (variacion), a3 37-44 (tutti), vamp 45-48; the vamp is the marcato that opens the cue, so the loop runs inside the 3-3-2.'
  - 'Every melody here is original. The first version is scores/archive/series_a_bloodbath_v1.music.yaml.'
seed: 1974
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: C minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(bar[0][1] for bar in BARS)}]
instruments:
  - {{name: harmonica, group: harmonica, program: accordion, volume: 100, pan: 48, expression: 104, {vcsl("Aerophones/Free Aerophones/Harmonica-Hohner-Super64 - Normal")}}}
  - {{name: violin, group: violin, program: violin, volume: 108, pan: 72, expression: 110, controls: {{1: 100}}, {sfz("vpo.violin_solo_perf")}}}
  - {{name: marcato, group: marcato, program: string_ensemble_1, volume: 104, pan: 58, expression: 106, {sfz("strings.violins_1_marcato")}}}
  - {{name: celli, group: celli, program: cello, volume: 104, pan: 76, expression: 106, {sfz("strings.celli_staccato")}}}
  - {{name: basses, group: basses, program: contrabass, volume: 104, pan: 80, expression: 106, {sfz("strings.basses")}}}
  - {{name: legato, group: legato, program: string_ensemble_1, volume: 100, pan: 60, expression: 104, {sfz("strings.violins_1")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 104, pan: 52, expression: 106, {sfz("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 66, expression: 110, {sfz("bass.upright")}}}
  - {{name: drum, group: drum, is_drum: true, volume: 100, pan: 64, expression: 104, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
parts:
{part("harmonica_part", "harmonica", harmonica)}
{part("violin_part", "violin", violin)}
{part("marcato_part", "marcato", marcato)}
{part("celli_part", "celli", celli)}
{part("basses_part", "basses", basses)}
{part("legato_part", "legato", legato)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("drum_part", "drum", drum)}
processing:
  groups:
{chain("harmonica", 150, 0.14, 1.3)}
{chain("violin", 180, 0.16, 1.5)}
{chain("marcato", 150, 0.14, 1.3)}
{chain("celli", 50, 0.12, 1.3)}
{chain("basses", 35, 0.1, 1.3)}
{chain("legato", 120, 0.2, 1.8)}
{chain("piano", 50, 0.12, 1.3)}
{chain("bass", 35, 0, 0)}
{chain("drum", 30, 0.16, 1.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 10.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [marcato, celli, basses, legato, piano, bass, drum]
    tune: [harmonica, violin]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
