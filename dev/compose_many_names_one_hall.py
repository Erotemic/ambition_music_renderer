"""Every Pedestal Talks Back: the Hall of Characters, taking roll. Writes its MusicIR v3 score:

    python3 dev/compose_many_names_one_hall.py scores/active/many_names_one_hall.music.yaml

The first version (scores/archive/many_names_one_hall_v1.music.yaml, a
General MIDI loop) was a pizzicato gallery stroll; Jon gave it 5.2. The
Hall of Characters is a huge inhabited gallery where every exhibit is
somebody: monsters, animals, scientists, fighters. So this one takes roll.
A curator's clarinet asks a one-bar question over a strutting pizzicato
march, and each pedestal answers it in its own voice: a tuba monster, a
xylophone skeleton, a banjo cowboy, a Game Boy robot, a trumpet fighter, a
cello professor, a timpani giant, a glockenspiel fairy.

The second version (scores/archive/many_names_one_hall_v2.music.yaml) told a
story (a march-in, everyone talking at once, the curator shushing them, the
answers speeding up). The player walks this hall for minutes, so this one is a
cycle: no gags, no speed-ups, the strut and the brushed kit never stop, and
the variety is who is playing. The tune's last bar sits on C, the dominant,
and runs straight into the first question.

4/4, quarter = 112. F major. 40 bars, about 86 s, all of it the loop.
  roll       1-16   eight questions, eight answers (one bar each)
  tune      17-24   the curator's whole tune on the clarinet, the cello under it
  duets     25-32   four questions, each answered by a low and a high pedestal together
  tune2     33-40   the tune on the trumpet, the clarinet above it, the banjo strumming
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 112
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120521)
E, S = F(1, 2), F(1, 4)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT = 36, 38, 42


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


FORM = [("roll", 1, 17), ("tune", 17, 25), ("duets", 25, 33), ("tune2", 33, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
#: Question over F, answer over the next chord; the roll walks around the key.
ROLL = ["F", "Bb", "F", "Dm", "F", "Gm", "F", "C", "F", "Bb", "F", "Am", "F", "Gm", "C", "F"]
TUNE_CHORDS = ["F", "Bb", "C", "F", "Dm", "Gm", "C", "C"]
DUETS = ["F", "Dm", "F", "Bb", "F", "Am", "F", "C"]
PROG = ROLL + TUNE_CHORDS + DUETS + TUNE_CHORDS
assert len(PROG) == END_BAR - 1, len(PROG)
CHORD = {"F": ("F", "A", "C"), "Bb": ("Bb", "D", "F"), "C": ("C", "E", "G"), "Dm": ("D", "F", "A"),
         "Gm": ("G", "Bb", "D"), "Am": ("A", "C", "E")}

#: The curator's question: one bar, ending up on the fifth, "and you are...?"
QUESTION = [(0, E, "F4"), (E, E, "A4"), (1, E, "C5"), (F(3, 2), E, "A4"), (2, E, "Bb4"), (F(5, 2), E, "G4"), (3, 1, "C5")]
#: The curator's whole tune (eight bars).
TUNE = [
    [(0, E, "F4"), (E, E, "A4"), (1, E, "C5"), (F(3, 2), E, "A4"), (2, E, "Bb4"), (F(5, 2), E, "G4"), (3, 1, "C5")],
    [(0, F(3, 2), "D5"), (F(3, 2), E, "C5"), (2, E, "Bb4"), (F(5, 2), E, "A4"), (3, 1, "F4")],
    [(0, E, "E4"), (E, E, "G4"), (1, E, "C5"), (F(3, 2), E, "E5"), (2, 1, "D5"), (3, 1, "Bb4")],
    [(0, 2, "A4"), (2, E, "G4"), (F(5, 2), E, "A4"), (3, 1, "C5")],
    [(0, E, "D5"), (E, E, "C5"), (1, E, "A4"), (F(3, 2), E, "F4"), (2, 1, "A4"), (3, 1, "D5")],
    [(0, F(3, 2), "Bb4"), (F(3, 2), E, "A4"), (2, 1, "G4"), (3, 1, "D5")],
    [(0, E, "C5"), (E, E, "Bb4"), (1, E, "A4"), (F(3, 2), E, "G4"), (2, E, "E4"), (F(5, 2), E, "F4"), (3, 1, "G4")],
    [(0, 2, "C5"), (2, 2, "E4")],
]

clarinet = Clip(0.003, 4, midi("D3"), midi("A6"))
bassoon = Clip(0.004, 4, midi("Bb1"), midi("D5"))
pizz_hi = Clip(0.002, 5, midi("G3"), midi("E7"))
pizz_lo = Clip(0.002, 5, midi("C2"), midi("A4"))
bass = Clip(0.003, 4, midi("E1"), midi("G3"))
tuba = Clip(0.004, 4, midi("D#1"), midi("D3"))
xylo = Clip(0.0, 4, midi("G3"), midi("C8"))
banjo = Clip(0.002, 5, midi("D2"), midi("C5"))
robot = Clip(0.0, 3, midi("C2"), midi("C7"))
trumpet = Clip(0.003, 4, midi("F#3"), midi("D6"))
cello = Clip(0.004, 4, midi("C2"), midi("A4"))
timp = Clip(0.002, 4, midi("D2"), midi("A3"))
glock = Clip(0.0, 3, midi("C5"), midi("C8"))
kit = Clip(0.003, 5, 36, 51)


def put(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10), at0=F(0), speed=F(1)):
    for at, length, name in notes:
        key = (name if isinstance(name, int) else midi(name)) + shift
        clip.note(T(n) + at0 + F(at) * speed, F(length) * speed * legato, key, vel + (8 if F(at) in (0, 2) else 0))


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_in(chord: str, lo: str) -> int:
    base = midi(lo)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def answer(who: str, chord: str):
    """Each pedestal's one-bar answer over its chord, in its own manner: (clip, notes, vel, shift)."""
    r = NOTE[CHORD[chord][0]]
    tri = CHORD[chord]
    if who == "monster":  # the tuba: a slow growl down the chord and a stomp
        lo = tones(chord, midi("F1"), midi("C3"))
        return tuba, [(0, 1, lo[-1]), (1, 1, lo[-2]), (2, 2, lo[0])], 104
    if who == "skeleton":  # the xylophone: rattling repeated notes, up and down
        hi = tones(chord, midi("C5"), midi("C6"))
        return xylo, [(i * S, S, hi[[0, 1, 2, 1, 0, 1, 2, 3][i % 8] % len(hi)]) for i in range(12)] + [(3, 1, hi[0])], 88
    if who == "cowboy":  # the banjo: a forward roll and a yee-haw slide up to the top
        pool = tones(chord, midi("G3"), midi("C5"))
        notes = [(i * E, F(3, 4), pool[[0, 1, 2, 0, 1, 2][i] % len(pool)]) for i in range(6)]
        return banjo, notes + [(3, 1, pool[-1])], 92
    if who == "robot":  # the Game Boy: square arpeggios at machine speed, then a beep
        hi = tones(chord, midi("C5"), midi("C6"))
        return robot, [(i * F(1, 8), F(1, 8), hi[i % len(hi)]) for i in range(16)] + [(2, 1, hi[0] + 12), (3, 1, hi[0])], 84
    if who == "fighter":  # the trumpet: a fanfare challenge
        hi = tones(chord, midi("C4"), midi("C5"))
        return trumpet, [(0, E, hi[0]), (E, E, hi[0]), (1, E, hi[1]), (F(3, 2), E, hi[2]), (2, 2, hi[-1])], 100
    if who == "professor":  # the cello: a learned, slightly pompous line, ending on a question
        lo = tones(chord, midi("C3"), midi("C4"))
        return cello, [(0, F(3, 2), lo[0]), (F(3, 2), E, lo[1]), (2, 1, lo[2]), (3, 1, lo[1])], 92
    if who == "giant":  # the timpani: two enormous footsteps
        tp = min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == r), default=midi("F2"))
        return timp, [(0, 1, tp), (2, 1, tp), (F(7, 2), E, tp)], 110
    if who == "fairy":  # the glockenspiel: a sparkle up and away
        hi = tones(chord, midi("C6"), midi("C7"))
        return glock, [(i * S, F(1, 2), hi[i % len(hi)]) for i in range(8)] + [(2, 2, hi[-1])], 80
    raise KeyError(who)


CAST = ["monster", "skeleton", "cowboy", "robot", "fighter", "professor", "giant", "fairy"]

# ---- The roll ---------------------------------------------------------------------------------------
for k, who in enumerate(CAST):
    q = START["roll"] + 2 * k
    put(clarinet, q, QUESTION, 92)
    clip, notes, vel = answer(who, PROG[q])  # the answer's bar is q + 1
    put(clip, q + 1, notes, vel)

# ---- The duets: a low pedestal and a high one answer each question together -----------------------
for k, (low_who, high_who) in enumerate((("monster", "fairy"), ("professor", "skeleton"), ("giant", "robot"),
                                         ("cowboy", "fighter"))):
    q = START["duets"] + 2 * k
    put(clarinet, q, QUESTION, 92)
    for who, drop in ((low_who, 4), (high_who, 8)):
        clip, notes, vel = answer(who, PROG[q])
        put(clip, q + 1, notes, vel - drop)


def counterline(clip: Clip, a: int, lo: int, hi: int, vel: int, shift: int = 0):
    """Half notes on chord tones under (or over) the curator's tune, moving to the nearest tone that
    makes no minor second or major seventh with the tune notes sounding at the time."""
    prev = None
    for k, bar in enumerate(TUNE):
        chord = PROG[a + k - 1]
        for half in (0, 2):
            sounding = [midi(name) + shift for at, length, name in bar if F(at) < half + 2 and F(at) + F(length) > half]
            pool = [p for p in tones(chord, lo, hi)
                    if all((p - s) % 12 not in (1, 11, 2, 10) and p != s for s in sounding)] or tones(chord, lo, hi)
            pick = min(pool, key=lambda p: abs(p - (prev if prev is not None else (lo + hi) // 2)))
            clip.note(T(a + k) + half, F(19, 10), pick, vel + (6 if half == 0 else 0))
            prev = pick


# ---- The tune, twice, in two dresses ------------------------------------------------------------------
a = START["tune"]
for k, bar in enumerate(TUNE):
    put(clarinet, a + k, bar, 94)
counterline(cello, a, midi("C3"), midi("A3"), 80)
a = START["tune2"]
for k, bar in enumerate(TUNE):
    put(trumpet, a + k, bar, 90)
counterline(clarinet, a, midi("A5"), midi("F6"), 74)
for k in range(8):  # the cowboy strums a forward roll through each bar, below the tune's lowest note (E4)
    chord = PROG[a + k - 1]
    pool = tones(chord, midi("G3"), midi("D4"))
    for i in range(8):
        banjo.note(T(a + k) + i * E, F(3, 4) if i < 7 else E, pool[[0, 2, 1, 2, 0, 2, 1, 2][i] % len(pool)], 70 + (8 if i % 4 == 0 else 0))

# ---- The march underneath ----------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    low = root_in(chord, "F1")
    fifth = low + 7
    # Bass and low pizzicato: the root and the fifth, the strut.
    bass.note(t, F(9, 10), low, 90)
    bass.note(t + 2, F(9, 10), fifth if fifth <= midi("G3") else low, 82)
    pizz_lo.note(t, F(1, 2), low + 12, 84)
    pizz_lo.note(t + 2, F(1, 2), fifth + 12 if fifth + 12 <= midi("A4") else low + 12, 78)
    # High pizzicato: chord chops on two and four.
    chop = tones(chord, midi("A4"), midi("F5"))[:3]
    for beat in (1, 3):
        pizz_hi.note(t + beat, F(1, 3), chop, 70)
    # The bassoon walks under the duets and the trumpet's tune.
    if section in ("duets", "tune2"):
        walk = [low + 12, low + 16 if CHORD[chord][1] in ("A", "D", "E") else low + 15, low + 19, low + 16]
        for i, p in enumerate(walk):
            if midi("Bb1") <= p <= midi("D5"):
                bassoon.note(t + i, F(9, 10), p, 80)
    # A brushed strut: kick on one and three, snare on two and four, the hat in eighths.
    kit.note(t, F(1, 2), KICK, 80)
    kit.note(t + 2, F(1, 2), KICK, 72)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 2), SNARE, 70)
    for i in range(8):
        kit.note(t + i * E, F(1, 4), HAT, 58 if i % 2 else 66)

ALL = {"clarinet": clarinet, "bassoon": bassoon, "pizz_hi": pizz_hi, "pizz_lo": pizz_lo, "bass": bass, "tuba": tuba,
       "xylo": xylo, "banjo": banjo, "robot": robot, "trumpet": trumpet, "cello": cello, "timp": timp, "glock": glock,
       "kit": kit}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


def vcsl(path: str) -> str:
    return glob(f"**/VCSL-1.2.2-RC/{path}.sfz")


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"clarinet": 14.0, "bassoon": 8.0, "pizz_hi": 4.0, "pizz_lo": 4.0, "bass": 2.0, "tuba": 4.0, "xylo": 5.0,
        "banjo": 8.0, "robot": -8.0, "trumpet": 8.0, "cello": 6.0, "timp": 3.0, "glock": 12.0, "kit": -2.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"roll": 0.65, "tune": 0.65, "duets": 0.7, "tune2": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: many_names_one_hall
title: Every Pedestal Talks Back
description: >-
  The Hall of Characters takes roll: a curator's clarinet asks a one-bar
  question over a strutting pizzicato march and each pedestal answers in
  its own voice (a tuba monster, a xylophone skeleton, a banjo cowboy, a
  Game Boy robot, a trumpet fighter, a cello professor, a timpani giant, a
  glockenspiel fairy); then the curator's whole tune on the clarinet,
  the pedestals answering in pairs, and the tune again on the trumpet.
  A steady cycle with no gags or speed-ups. Generated by
  dev/compose_many_names_one_hall.py: edit that, not this file.
notes:
  - 'Form: roll 1-16, tune 17-24, duets 25-32, tune2 33-40; the whole file loops.'
  - 'Every melody is original.'
seed: 2026120521
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: F, mode: major}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 60, expression: 108, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: bassoon, group: bassoon, program: bassoon, volume: 100, pan: 50, expression: 104, {glob("**/Virtual-Playing-Orchestra3/Woodwinds/bassoon-SOLO-PERF.sfz")}}}
  - {{name: pizz_hi, group: pizz_hi, program: pizzicato_strings, volume: 100, pan: 40, expression: 104, {glob("**/Virtual-Playing-Orchestra3/Strings/1st-violin-SEC-pizzicato.sfz")}}}
  - {{name: pizz_lo, group: pizz_lo, program: pizzicato_strings, volume: 100, pan: 72, expression: 104, {glob("**/Virtual-Playing-Orchestra3/Strings/cello-SEC-pizzicato.sfz")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 108, {sfz("bass.upright")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 104, pan: 70, expression: 106, {glob("**/WarTuba/War_tuba/Programs/2-solo-poly.sfz")}}}
  - {{name: xylo, group: xylo, program: xylophone, volume: 96, pan: 30, expression: 100, {glob("**/VSCO-2-CE-SFZ/Xylophone.sfz")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 84, expression: 104, {sfz("folk.banjo")}}}
  - {{name: robot, group: robot, program: lead_square, volume: 90, pan: 20, expression: 96, instrument_backend: {{kind: surge, patch: 'Luna/Leads/Gameboy'}}}}
  - {{name: trumpet, group: trumpet, program: trumpet, volume: 104, pan: 76, expression: 108, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: cello, group: cello, program: cello, volume: 100, pan: 44, expression: 104, {sfz("strings.celli")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 106, {sfz("vpo.timpani_hit")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 88, expression: 100, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 96, pan: 64, expression: 100, {sfz("drums.muldjord")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("clarinet", 150, 0.18, 1.6, 7000, 0.0)}
{chain("bassoon", 60, 0.2, 1.6, 5000, -0.1)}
{chain("pizz_hi", 200, 0.22, 1.6, 8000, -0.35)}
{chain("pizz_lo", 60, 0.2, 1.6, 5000, 0.3)}
{chain("bass", 35, 0.06, 1.0, 3000)}
{chain("tuba", 30, 0.2, 1.8, 3000, 0.25)}
{chain("xylo", 400, 0.22, 1.6, 9000, -0.5)}
{chain("banjo", 150, 0.14, 1.3, 9000, 0.5)}
{chain("robot", 150, 0.12, 1.0, 5000, -0.6)}
{chain("trumpet", 150, 0.22, 2.0, 9000, 0.4)}
{chain("cello", 60, 0.22, 1.8, 4000, -0.2)}
{chain("timp", 40, 0.22, 2.2, 4000, 0.0)}
{chain("glock", 600, 0.26, 2.0, 8000, 0.6)}
{chain("kit", 30, 0.12, 1.2, 10000, 0.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: 0.0}}
          - {{type: peak, hz: 6500, q: 0.7, db: 3.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.3, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [bassoon, pizz_hi, pizz_lo, bass, kit]
    tune: [clarinet, tuba, xylo, banjo, robot, trumpet, cello, timp, glock]
  sections:
    - {{id: hall, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
