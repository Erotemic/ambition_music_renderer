"""Event Horizon Waltz: the Physicists Guild's theme, a waltz that falls into a black hole.
Writes its MusicIR v3 score:

    python3 dev/compose_physicists_guild_event_horizon_waltz.py scores/active/physicists_guild_event_horizon_waltz.music.yaml

The first version (3.6) was a cosmic 11/8 pulse on General MIDI pads with a
theremin-like lead. The title says waltz, so this is one, an elegant D minor
waltz in orbit, and then it falls in.

A theremin (Surge's sine lead, its vibrato written as pitch bend) sings the
waltz over an oom-pah-pah of upright bass and staccato second violins, with a
vibraphone working out equations in eighths and a horn under it. Then the
horizon: gravitational time dilation. The band's clock runs on, but the
theremin's tune, seen from outside, slows to half speed, and its last note
reddens: it bends down a whole tone as it fades from view. Spaghettification
pulls the waltz's first chord apart to the top and bottom of the orchestra.
Then, out of the dark, Hawking radiation: single celesta particles, escaping
one at a time, until the oom-pah-pah finds its feet and the waltz comes back
whole. The orbit it began in is the loop. Every melody is original.

3/4 at 168 BPM, D minor, 56 bars, about 1:00.
  orbit       1-4    the oom-pah-pah and the vibraphone's equations
  theme       5-12   the theremin's waltz; a horn under it
  theme2     13-20   the horns take the waltz; the theremin above; strings
  horizon    21-28   time dilation: the tune at half speed; the redshift
  spaghetti  29-32   the first chord stretched to the orchestra's ends
  hawking    33-40   radiation: particles escape; the waltz re-forms
  theme3     41-48   the waltz whole, everyone
  orbit2     49-56   the oom-pah-pah and the equations, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 168
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1974)  # the year Hawking showed black holes radiate

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
SEMI = 4096  # pitch-bend units per semitone at Surge's default range of two semitones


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

    def note(self, at, dur, pitches, vel, shift: int = 0, vibrato: bool = False, redshift: bool = False):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [(p if isinstance(p, int) else midi(p)) + shift for p in pitches], vel))
        if vibrato and dur >= 1:
            # A theremin's vibrato: a sixth of a semitone either way, about five and a half times a second.
            t, k = at + F(1, 3), 0
            end = at + dur - F(1, 8)
            while t < end:
                depth = int(SEMI / 6)
                drop = int(-2 * SEMI * float((t - at) / dur)) if redshift else 0
                self.bends.append((t, drop + (depth if k % 2 else -depth)))
                t += F(1, 4)
                k += 1
            self.bends.append((at + dur, -2 * SEMI if redshift else 0))
            if redshift:
                self.bends.append((at + dur + F(1, 4), 0))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        if self.bends:
            lines.append(f"{indent}  automation:")
            seen = {}
            for when, value in sorted(self.bends, key=lambda b: b[0]):
                seen[frac(when)] = max(-8192, min(8191, value))
            for i, (when, value) in enumerate(seen.items()):
                lines.append(f"{indent}    - {{id: {clip_id}_bend_{i:05d}, at: {when}, pitch_bend: {value}}}")
        return "\n".join(lines)


def T(n: int) -> F:
    return (n - 1) * BAR


FORM = [("orbit", 1, 5), ("theme", 5, 13), ("theme2", 13, 21), ("horizon", 21, 29), ("spaghetti", 29, 33),
        ("hawking", 33, 41), ("theme3", 41, 49), ("orbit2", 49, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

ORBIT = ["Dm", "Dm", "Gm", "A7"]
THEME = ["Dm", "A7", "Dm", "D7", "Gm", "Dm", "E7", "A7"]
HORIZON = ["Dm", "Dm", "A7", "A7", "Dm", "Dm", "D7", "D7"]
SPAGHETTI = ["Dm", "Dm", "Bb", "A7"]
HAWKING = ["Dm", "Dm", "Gm", "Gm", "Dm", "Dm", "A7", "A7"]
PROG = ORBIT + THEME + THEME + HORIZON + SPAGHETTI + HAWKING + THEME + ORBIT + ORBIT
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ["D", "F", "A"], "Gm": ["G", "Bb", "D"], "A7": ["A", "C#", "E", "G"], "D7": ["D", "F#", "A", "C"],
         "E7": ["E", "G#", "B", "D"], "Bb": ["Bb", "D", "F"]}


def close(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[name] - floor) % 12 for name in CHORD[chord])


def root(chord: str, low: str) -> int:
    name = chord[:2] if len(chord) > 1 and chord[1] in "b#" else chord[0]
    pitch = 12 * (midi(low) // 12) + NOTE[name]
    return pitch + 12 if pitch < midi(low) else pitch


# ---- The waltz (beats; three to a bar) --------------------------------------------------------------------
WALTZ = [
    [(0, 2, "A4"), (2, 1, "D5")], [(0, 2, "C#5"), (2, 1, "E5")], [(0, 1, "F5"), (1, 1, "E5"), (2, 1, "D5")],
    [(0, 2, "A5"), (2, 1, "C6")], [(0, 2, "Bb5"), (2, 1, "G5")], [(0, 1, "F5"), (1, 1, "A5"), (2, 1, "D6")],
    [(0, 1.5, "D6"), (1.5, 0.5, "B5"), (2, 1, "G#5")], [(0, 3, "A5")],
]
HORN_GUIDES = ["F4", "E4", "D4", "F#4", "G4", "F4", "G#4", "G4"]
DESCANT = ["D6", "C#6", "D6", "C6", "Bb5", "A5", "B5", "A5"]

theremin = Clip(0.002, 2)
horns = Clip(0.004, 3)
vibes = Clip(0.002, 3)
celesta = Clip(0.0, 6)
pah = Clip(0.003, 4)
pad = Clip(0.004, 2)
basses = Clip(0.004, 3)
bass = Clip(0.003, 3)
timpani = Clip(0.002, 3)


def waltz(first_bar: int, clip: Clip, vel: int, shift: int = 0, stretch: int = 1, bars=WALTZ, theremin_: bool = False):
    last = len(bars) - 1
    for k, bar in enumerate(bars):
        for j, (pos, dur, name) in enumerate(bar):
            at = T(first_bar) + (k * BAR + F(pos)) * stretch
            final = theremin_ and stretch > 1 and k == last and j == len(bar) - 1
            clip.note(at, F(dur) * stretch * F(19, 20), name, vel + (6 if pos == 0 else 0), shift,
                      vibrato=theremin_, redshift=final)


waltz(5, theremin, 96, theremin_=True)
for k, name in enumerate(HORN_GUIDES):
    horns.note(T(5 + k), BAR - F(1, 8), name, 70)
waltz(13, horns, 92, -12)
for k, name in enumerate(DESCANT):
    theremin.note(T(13 + k), BAR - F(1, 8), name, 76, vibrato=True)
# The horizon: the first half of the waltz at half speed, the last note reddening as it goes.
waltz(21, theremin, 92, stretch=2, bars=WALTZ[:4], theremin_=True)
waltz(41, theremin, 102, theremin_=True)
waltz(41, horns, 96, -12)

# Spaghettification: the first chord pulled to the orchestra's ends, a bar further each bar.
for k in range(4):
    n = 29 + k
    chord = PROG[n - 1]
    top = close(chord, "A5")[0] + 12 * (k // 2)
    pad.note(T(n), BAR - F(1, 8), [top, top + 12 if k >= 2 else top + 7], 70 + 4 * k)
    basses.note(T(n), BAR - F(1, 8), root(chord, "D2") - (12 if k >= 2 else 0) if root(chord, "D2") - 12 >= midi("E1") else root(chord, "D2"), 84 + 4 * k)
    for i in range(12):
        timpani.note(T(n) + F(i, 4), F(1, 4), "D3" if chord != "A7" else "A2", 56 + 3 * i + 6 * k)

# Hawking radiation: one particle at a time escapes, more as the waltz returns.
PENTATONIC = [2, 5, 7, 9, 0]
for k in range(8):
    n = 33 + k
    for _ in range(1 + k // 2):
        pc = rng.choice(PENTATONIC)
        pitch = 12 * rng.choice((6, 7)) + pc
        pitch = min(pitch, midi("C7"))
        at = T(n) + F(rng.randrange(6), 2)
        celesta.note(at, F(1, 3), pitch, 60 + rng.randint(0, 20))

# ---- The band: oom-pah-pah, equations, pad -------------------------------------------------------------
def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    """A chord without any tone a half step from a theremin or horn note sounding over it."""
    sounding = {m % 12 for t, d, ms, _ in theremin.events + horns.events if t < at + dur and at < t + d for m in ms}
    kept = [p for p in pitches if not any((p - m) % 12 in (1, 11) for m in sounding)]
    return kept if len(kept) >= 2 else pitches


for n in range(1, END_BAR):
    section, t = SECTION[n], T(n)
    chord = PROG[n - 1]
    if section == "spaghetti" or (section == "hawking" and n < 37):
        continue
    lift = {"orbit": 0, "theme": 2, "theme2": 4, "horizon": -2, "hawking": -8, "theme3": 10, "orbit2": 0}[section]
    bass.note(t, F(9, 10), root(chord, "E1") + 12, 90 + lift)
    for beat in (1, 2):
        pah.note(t + beat, F(2, 5), clear_of_tune(t + beat, F(2, 5), close(chord, "F4")), 72 + lift)
    if section in ("orbit", "theme", "horizon", "theme3", "orbit2"):  # the vibraphone's equations: eighths round the chord
        tones = close(chord, "D4") + close(chord, "D5")
        line = tones[:3] + tones[3:6][::-1] if section != "horizon" else tones[:3] + tones[:3]
        step = 1 if section != "horizon" else 2  # in the horizon the equations, too, slow down
        for i in range(0, 6, step):
            vibes.note(t + F(i, 2), F(step, 2), line[i], 62 + (8 if i == 0 else 0))
    if section in ("theme2", "theme3"):
        for at in (F(0), F(1), F(2)):  # a beat at a time, so a passing note only thins its own beat
            pad.note(t + at, F(15, 16), clear_of_tune(t + at, F(1), close(chord, "A3")), 56 if section == "theme2" else 62)
        basses.note(t, BAR - F(1, 8), root(chord, "D2"), 70)
    if section == "theme3" and n in (41, 45):
        timpani.note(t, F(1), "D3", 96)

for clip in (theremin, horns, vibes, celesta, pah, pad, basses, bass, timpani):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
    clip.bends = [(t, v) for t, v in clip.bends if t <= T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"theremin": -16.0, "horns": 0.0, "vibes": 0.0, "celesta": 8.0, "pah": 0.0, "pad": 0.0, "basses": -2.0, "bass": 0.0,
        "timpani": -5.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.85 if name == 'theme3' else 0.55}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: physicists_guild_event_horizon_waltz
title: Event Horizon Waltz - Physicists Guild Theme
description: >-
  A D minor waltz that falls into a black hole. A theremin sings it over an
  oom-pah-pah and a vibraphone's equations; at the horizon the band's clock
  runs on while the tune slows to half speed and its last note redshifts a
  whole tone; spaghettification stretches the first chord to the orchestra's
  ends; Hawking radiation lets celesta particles escape one by one until the
  waltz re-forms. 3/4, 168 BPM. Generated by
  dev/compose_physicists_guild_event_horizon_waltz.py: edit that, not this
  file.
notes:
  - 'Form: orbit 1-4, theme 5-12, theme2 13-20, horizon 21-28, spaghetti 29-32, hawking 33-40, theme3 41-48, orbit2 49-56; orbit2 is the orbit, so the loop runs inside the oom-pah-pah.'
  - 'Every melody here is original. The first version is scores/archive/physicists_guild_event_horizon_waltz_v1.music.yaml.'
  - 'The theremin is Surge Leads/Sine Lead with its vibrato and redshift written as pitch bend (two semitones of range).'
seed: 1974
timebase: {{ppq: 960}}
meter: 3/4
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
  - {{name: theremin, group: theremin, program: lead_voice, volume: 100, pan: 66, expression: 104, {surge("Leads/Sine Lead")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 100, pan: 54, expression: 104, {sfz("orchestra.horns_sustain")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 60, expression: 104, {vcsl("Idiophones/Struck Idiophones/Vibraphone - Soft Mallets")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 100, pan: 64, expression: 104, {sfz("celeste")}}}
  - {{name: pah, group: pah, program: string_ensemble_2, volume: 100, pan: 60, expression: 104, {sfz("strings.violins_2_staccato")}}}
  - {{name: pad, group: pad, program: string_ensemble_1, volume: 100, pan: 62, expression: 104, {sfz("strings.violins_1")}}}
  - {{name: basses, group: basses, program: contrabass, volume: 100, pan: 66, expression: 104, {sfz("strings.basses")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 106, pan: 64, expression: 108, {sfz("bass.upright")}}}
  - {{name: timpani, group: timpani, program: timpani, volume: 104, pan: 60, expression: 106, {sfz("orchestra.timpani")}}}
parts:
{part("theremin_part", "theremin", theremin)}
{part("horns_part", "horns", horns)}
{part("vibes_part", "vibes", vibes)}
{part("celesta_part", "celesta", celesta)}
{part("pah_part", "pah", pah)}
{part("pad_part", "pad", pad)}
{part("basses_part", "basses", basses)}
{part("bass_part", "bass", bass)}
{part("timpani_part", "timpani", timpani)}
processing:
  groups:
{chain("theremin", 150, 0.22, 2.2)}
{chain("horns", 80, 0.2, 2.0)}
{chain("vibes", 150, 0.24, 2.2)}
{chain("celesta", 300, 0.36, 3.2)}
{chain("pah", 150, 0.16, 1.6)}
{chain("pad", 120, 0.26, 2.6)}
{chain("basses", 35, 0.2, 2.2)}
{chain("bass", 35, 0.06, 1.0)}
{chain("timpani", 35, 0.24, 2.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -20.0, ratio: 2.0, attack_ms: 12.0, release_ms: 160.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -5.2, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [vibes, celesta, pah, pad, basses, bass, timpani]
    tune: [theremin, horns]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {float((END_BAR - 1) * BAR * 60 / BPM):.0f} s")
