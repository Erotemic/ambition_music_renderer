"""Hunny's Lullaby: the Hunny Horror's boss fight, a music-box lullaby that
goes wrong. Writes its MusicIR v3 score:

    python3 dev/compose_hunny_horror_lullaby.py scores/active/hunny_horror_lullaby.music.yaml

The Hunny Horror (docs/planning/game/bosses.md) is a stuffed bear the size of
a door, sweet at rest and a monster when it attacks; the rule of the fight is
that his face is the tell. The encounter file asked for "a music-box lullaby
that goes wrong" in place of the borrowed crooked_ascent_boss. So the cue
has two faces too. The sweet face is a music box (a celesta and a
glockenspiel together) playing a lullaby in F major over pizzicato strings.
The monster's face is the same lullaby in F minor, slowed into long notes on
the low brass over a heavy waltz: high-gain guitars, a growling bass, a kit
with a double kick, strings hammering. Between the two the music box winds
down: each note sags flat as the spring runs out, and a heartbeat comes in.
In the monster's sections the music box keeps playing its major tune, out
of tune, over the minor band. The red balloon is a floating, held bar of
strings before the pounce.
Every melody is original.

3/4 at 168 BPM (a bar is about 1.07 s). F major / F minor. 64 bars, about
1:09. The loop point sits in the sweet face: bars 57-64 and 1-8 are one
stretch of the music box.
  sweet     1-8    the music box's lullaby over pizzicato strings
  wind      9-16   the music box winds down, flatter each bar; F minor
                   creeps in, a heartbeat, a low drone
  monster  17-32   the heavy waltz: the lullaby in minor on the brass and
                   guitars, the music box out of tune over it
  balloon  33-40   he floats: held strings, the music box high and slow,
                   a rising bend; the pounce on bar 40
  maul     41-56   the heavy waltz again, the lullaby twice as fast
  sweet2   57-64   his face is sweet again: the music box over the pizzicato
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
rng = random.Random(1926)  # the year the bear in the public domain was published

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "A#": 10, "Bb": 10, "B": 11, "Gb": 6}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, CRASH, RIDE = 36, 38, 42, 49, 51
TOM1, TOM2, TOM3, FLOOR = 48, 47, 45, 41
HEART = 60  # VCSL Bass Drum 1
#: Pitch-bend units a cent: SFZ instruments bend 200 cents unless they say otherwise.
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

    def bend(self, at, cents: float):
        self.bends.append((F(at).limit_denominator(960), max(-8191, min(8191, round(cents * BEND_PER_CENT)))))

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
    return BAR * (n - 1)


FORM = [("sweet", 1, 9), ("wind", 9, 17), ("monster", 17, 33), ("balloon", 33, 41), ("maul", 41, 57),
        ("sweet2", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

SWEET_PROG = ["F", "F", "Bb", "F", "Gm", "C", "C", "F"]
WIND_PROG = ["F", "F", "Bb", "F", "Fm", "Db", "C", "C"]
MONSTER_PROG = ["Fm", "Fm", "Db", "Db", "Bbm", "Bbm", "C", "C"] * 2
BALLOON_PROG = ["Db", "Db", "Bbm", "Bbm", "Gb", "Gb", "C", "C"]
PROG = SWEET_PROG + WIND_PROG + MONSTER_PROG + BALLOON_PROG + MONSTER_PROG + SWEET_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"F": ["F", "A", "C"], "Bb": ["Bb", "D", "F"], "Gm": ["G", "Bb", "D"], "C": ["C", "E", "G"],
         "Fm": ["F", "Ab", "C"], "Db": ["Db", "F", "Ab"], "Bbm": ["Bb", "Db", "F"], "Gb": ["Gb", "Bb", "Db"]}


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    name = CHORD[chord][0]
    pitch = midi(f"{name}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def triad(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[n] - floor) % 12 for n in CHORD[chord])


# ---- The lullaby (three beats a bar) ----------------------------------------------------------------------
LULLABY = [
    [(0, 1, "C6"), (1, 1, "A5"), (2, 1, "F5")],
    [(0, 1, "G5"), (1, 1, "A5"), (2, 1, "C6")],
    [(0, 1.5, "D6"), (1.5, 0.5, "C6"), (2, 1, "Bb5")],
    [(0, 3, "A5")],
    [(0, 1, "Bb5"), (1, 1, "A5"), (2, 1, "G5")],
    [(0, 1, "E5"), (1, 1, "G5"), (2, 1, "C6")],
    [(0, 1.5, "Bb5"), (1.5, 0.5, "A5"), (2, 1, "G5")],
    [(0, 3, "F5")],
]
#: The monster's lullaby: the same tune in F minor, a note to a bar, on the low brass.
MINOR = {"A": "Ab", "D": "Db", "E": "E"}


def to_minor(name: str, chord: str) -> str:
    """The note in F minor. E stays natural only over C, the dominant; elsewhere it is Eb."""
    pitch, octave = name[:-1], name[-1]
    if pitch == "E" and chord != "C":
        return "Eb" + octave
    return MINOR.get(pitch, pitch) + octave


celesta = Clip(0.002, 3, 60, 108)       # Sonatina celeste: the music box's body
glock = Clip(0.002, 3, 67, 97)          # VCSL Glockenspiel: its tines
pizz = Clip(0.004, 4, midi("G3"), midi("C7"))
low_strings = Clip(0.004, 3, midi("C2"), midi("C5"))
high_strings = Clip(0.004, 3, midi("G3"), midi("C7"))
brass = Clip(0.003, 3, midi("E2"), midi("F4"))
rhythm_l = Clip(0.002, 4, midi("E2"), midi("E6"))
rhythm_r = Clip(0.002, 4, midi("E2"), midi("E6"))
bass = Clip(0.002, 3, midi("B0"), midi("G3"))
kit = Clip(0.002, 4)
heart = Clip(0.0, 2, 60, 60)


def music_box(first_bar: int, tune, vel: int, shift: int = 0, sag=None, wobble: bool = False):
    """The lullaby on the music box. `sag(k)` gives a bar's flat bend in cents as the spring runs down;
    `wobble` puts it out of tune, swaying, as a broken box does."""
    for k, bar in enumerate(tune):
        t = T(first_bar + k)
        for pos, dur, name in bar:
            pitch = midi(name) + shift
            celesta.note(t + F(pos), F(dur), pitch, vel + (4 if pos == 0 else 0))
            glock.note(t + F(pos), F(dur) * F(2, 3), pitch, vel - 14)
        if sag is not None:
            for clip in (celesta, glock):
                clip.bend(t, sag(k))
                clip.bend(t + F(3, 2), sag(k) - 12)
        elif wobble:
            for clip in (celesta, glock):
                for i, cents in enumerate((-35, 25, -45, 15, -30, 30)):
                    clip.bend(t + F(i, 2), cents)
        else:
            for clip in (celesta, glock):
                clip.bend(t, 0)


music_box(1, LULLABY, 80)
music_box(9, LULLABY, 78, sag=lambda k: -4 * k * k)            # the spring runs down: flatter each bar, to a tone
music_box(17, LULLABY * 2, 66, wobble=True)
music_box(41, LULLABY * 2, 66, wobble=True)
music_box(57, LULLABY, 80)
# The balloon: the music box high and slow, a chord tone a bar, the pitch rising as he floats.
for k in range(8):
    t = T(33 + k)
    pitch = triad(PROG[32 + k], "F6")[k % 3]
    celesta.note(t, BAR, pitch, 70)
    glock.note(t, F(2), pitch, 58)
    for clip in (celesta, glock):
        clip.bend(t, 0)
        clip.bend(t + F(3, 2), 20 + 10 * k)

# ---- The monster's lullaby on the brass, a note to a bar, and doubled by the guitars an octave over ----------
for first in (17, 25, 41, 49):
    fast = first >= 41
    for k, bar in enumerate(LULLABY):
        t = T(first + k)
        notes = bar if fast else [(0, 3, bar[0][2])]
        for pos, dur, name in notes:
            pitch = midi(to_minor(name, PROG[first + k - 1])) - 24
            brass.note(t + F(pos), F(dur) * F(9, 10), pitch, 100 if pos == 0 else 92)

# ---- The sweet face: pizzicato oom-pah-pah ----------------------------------------------------------------
for n in range(1, END_BAR):
    section, t, chord = SECTION[n], T(n), PROG[n - 1]
    if section in ("sweet", "sweet2", "wind"):
        r = root(chord) + 24
        r += 12 if r < pizz.lo else 0  # the violins' lowest string is G3
        pizz.note(t, F(1, 2), r, 74)
        for beat in (1, 2):
            pizz.note(t + beat, F(1, 3), triad(chord, "A4"), 62)
    if section == "wind" and n >= 11:
        low_strings.note(t, BAR, [root(chord) + 12, root(chord) + 19], 56 + 3 * (n - 11))
        heart.note(t, F(1, 2), HEART, 70 + 3 * (n - 11))
        heart.note(t + F(1, 2), F(1, 2), HEART, 56 + 3 * (n - 11))
    if section == "sweet2" and n <= 60:
        heart.note(t, F(1, 2), HEART, 66 - 4 * (n - 57))  # his face is sweet; the heart calms, and is gone by bar 1

# ---- The balloon: held strings, then the pounce ----------------------------------------------------------
for n in range(33, 41):
    chord, t = PROG[n - 1], T(n)
    high_strings.note(t, BAR - F(1, 8), triad(chord, "F4"), 70)
    low_strings.note(t, BAR - F(1, 8), [root(chord) + 12], 64)
    if n == 40:
        for k in range(6):
            kit.note(t + F(k, 2), F(1, 8), SNARE, 70 + 8 * k)

# ---- The monster's face: a heavy waltz ------------------------------------------------------------------
def power(chord: str) -> list[int]:
    r = midi("E2") + (NOTE[CHORD[chord][0]] - 4) % 12
    return [r, r + 7, r + 12]


for n in range(1, END_BAR):
    section, t, chord = SECTION[n], T(n), PROG[n - 1]
    if section not in ("monster", "maul"):
        continue
    pc = power(chord)
    for r in (rhythm_l, rhythm_r):
        r.note(t, F(9, 10), pc, 118)
        for beat in (1, 2):
            r.note(t + beat, F(2, 5), pc, 104 + rng.randint(-4, 4))
            r.note(t + beat + F(1, 2), F(1, 5), pc[:1], 88)
    bass.note(t, F(9, 10), pc[0] - 12, 108)
    for beat in (1, 2):
        bass.note(t + beat, F(2, 5), pc[0] - 12, 94)
    # The kit: a double kick under one, the snare on two and three, the ride bell in eighths.
    for k in range(4):
        kit.note(t + F(k, 4), F(1, 8), KICK, 110 - 6 * k)
    for beat in (1, 2):
        kit.note(t + beat, F(1, 8), SNARE, 116 if beat == 1 else 104)
    for k in range(6):
        kit.note(t + F(k, 2), F(1, 8), RIDE, 82 if k % 2 == 0 else 66)
    if n in (17, 25, 41, 49):
        kit.note(t, F(2), CRASH, 120)
    if n % 8 == 0:
        for k, drum in enumerate((TOM1, TOM2, TOM3, FLOOR, FLOOR, SNARE)):
            kit.note(t + F(k, 2), F(1, 8), drum, 100 + 3 * k)
    # The strings hammer the chord in eighths, high, over the guitars.
    for k in range(6):
        high_strings.note(t + F(k, 2), F(2, 5), triad(chord, "C5"), 86 if k % 2 == 0 else 74)
    low_strings.note(t, BAR - F(1, 8), [root(chord) + 12], 90)

for clip in (celesta, glock, pizz, low_strings, high_strings, brass, rhythm_l, rhythm_r, bass, kit, heart):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
    clip.bends = [(t, v) for t, v in clip.bends if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


CELESTE = "instrument_backend: {kind: sfz, optional: false, sfz: '/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/sso-4.0/Sonatina Symphonic Orchestra/Percussion/Celeste.sfz'}"
PIZZ = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Virtual-Playing-Orchestra3/Strings/1st-violin-SEC-pizzicato.sfz', settings: {fold_to_range: false}}"
EMILY = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"

# The guitar rig is The Iron Toccata's (dev/compose_iron_toccata.py, reviewed 9.7).
HIGH_GAIN = """        - processor: pedalboard
          effects:
            - {effect: gain, gain_db: 14.0}
            - {effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.62
          params: {fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.66
          params: {P6v: 0.82, Middle: 0.56, Bass: 0.56, Treble: 0.6, WET_DRY: 66.0, GAIN: -1.0}"""

RHYTHM_TAIL = """        - {{processor: highpass, cutoff_hz: 85}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 1500, q: 0.9, db: 1.5}}
            - {{type: peak, hz: 3400, q: 1.2, db: -3.0}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 6800}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 2.5, attack_ms: 6.0, release_ms: 80.0}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"musicbox": 13.0, "pizz": 8.0, "strings": 0.0, "brass": 7.0, "rhythm": 0.0, "bass": -2.0, "drums": -2.0,
        "heart": 0.0}
ENERGY = {"sweet": 0.35, "wind": 0.5, "monster": 0.95, "balloon": 0.6, "maul": 1.0, "sweet2": 0.4}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: hunny_horror_lullaby
title: Hunny's Lullaby
description: >-
  The Hunny Horror's boss fight: a music-box lullaby that goes wrong. His
  sweet face is a music box (celesta and glockenspiel) playing a lullaby in F
  major over pizzicato strings; between faces the box winds down, flatter each
  bar, and a heartbeat comes in; his monster's face is the lullaby in F minor
  on low brass over a heavy waltz (high-gain guitars, growling bass, double
  kick, hammering strings) with the music box out of tune above it. The red
  balloon floats on held strings before the pounce. 3/4, 168 BPM. Generated by
  dev/compose_hunny_horror_lullaby.py: edit that, not this file.
notes:
  - 'The encounter (boss_encounters/hunny_horror_boss.ron) asked for "a music-box lullaby that goes wrong" in place of the borrowed crooked_ascent_boss.'
  - 'Form: sweet 1-8, wind 9-16, monster 17-32, balloon 33-40, maul 41-56, sweet2 57-64. The loop point sits in the sweet face: 57-64 and 1-8 are one stretch of the music box.'
  - 'The music box bends: it sags flat in the wind section (the spring running down) and sways out of tune over the monster. The major tune over the minor band is meant to be wrong.'
  - 'Every melody is original. The guitar rig is The Iron Toccata''s.'
seed: 1926
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: F major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: celesta, group: musicbox, program: music_box, volume: 100, pan: 60, expression: 104, {CELESTE}}}
  - {{name: glock, group: musicbox, program: glockenspiel, volume: 96, pan: 68, expression: 100, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: pizz, group: pizz, program: pizzicato_strings, volume: 100, pan: 50, expression: 104, {PIZZ}}}
  - {{name: low_strings, group: strings, program: cello, volume: 100, pan: 56, expression: 104, {sfz("strings.celli")}}}
  - {{name: high_strings, group: strings, program: string_ensemble_1, volume: 100, pan: 72, expression: 104, {sfz("strings.violins_1")}}}
  - {{name: brass, group: brass, program: trombone, volume: 108, pan: 64, expression: 112, {sfz("orchestra.trombones_sustain")}}}
  - {{name: rhythm_l, group: rhythm_l, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {EMILY}}}
  - {{name: rhythm_r, group: rhythm_r, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {EMILY}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, mix_gain_db: 6.0, {sfz("bass.growly")}}}
  - {{name: kit, group: drums, is_drum: true, volume: 120, pan: 64, expression: 118, {sfz("drums.muldjord")}}}
  - {{name: heart, group: heart, is_drum: true, volume: 104, pan: 64, expression: 106, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
parts:
{part("celesta_part", "celesta", celesta)}
{part("glock_part", "glock", glock)}
{part("pizz_part", "pizz", pizz)}
{part("low_strings_part", "low_strings", low_strings)}
{part("high_strings_part", "high_strings", high_strings)}
{part("brass_part", "brass", brass)}
{part("rhythm_l_part", "rhythm_l", rhythm_l)}
{part("rhythm_r_part", "rhythm_r", rhythm_r)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("heart_part", "heart", heart)}
processing:
  groups:
{chain("musicbox", 300, 0.26, 1.8)}
{chain("pizz", 150, 0.2, 1.4)}
{chain("strings", 60, 0.22, 1.8, "        - {processor: lowpass, cutoff_hz: 8000}" + chr(10))}
{chain("brass", 40, 0.18, 1.8)}
    rhythm_l:
      chain:
{HIGH_GAIN}
{RHYTHM_TAIL.format(gain=GAIN["rhythm"], pos=-0.85)}
    rhythm_r:
      chain:
{HIGH_GAIN}
{RHYTHM_TAIL.format(gain=GAIN["rhythm"], pos=0.85)}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 32}}
        - processor: pedalboard
          effects:
            - {{effect: distortion, drive_db: 4.0}}
        - {{processor: lowpass, cutoff_hz: 3200}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 15.0, release_ms: 110.0, makeup_db: 2.0}}
        - {{processor: gain, gain_db: {GAIN["bass"]}}}
{chain("drums", 30, 0.08, 0.9, "        - {processor: compressor, threshold_db: -16.0, ratio: 2.4, attack_ms: 12.0, release_ms: 80.0, makeup_db: 1.5}" + chr(10))}
{chain("heart", 30, 0.1, 1.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -17.0, ratio: 3.0, attack_ms: 10.0, release_ms: 90.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.08}}
      - {{processor: limiter, target_peak_db: -2.5, drive: 0.92, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    sweet: [musicbox, pizz, heart]
    monster: [strings, brass, rhythm_l, rhythm_r, bass, drums]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 3 * 60 / BPM:.0f} s")
