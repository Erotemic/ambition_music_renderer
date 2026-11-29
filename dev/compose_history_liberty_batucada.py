"""Liberty Batucada: the History dimension's rooms of the end of slavery in
the Americas. Writes its MusicIR v3 score:

    python3 dev/compose_history_liberty_batucada.py scores/active/history_liberty_batucada.music.yaml

Three rooms: the Haitian Revolution (Saint-Domingue, 1791-1804, the only
revolt of the enslaved that founded a state), Palmares (the free state in
the hills of Brazil, 1605-1694: Dandara, Zumbi, the palisade that beat off
expedition after expedition) and Rio, 13 May 1888 (the Golden Law: Brazil,
the last in the Americas to end slavery). They had played Over the Land
Bridge, the Beringia cue; they get their own. It is the music of people who
freed themselves, so it is a street of drums, not a lament: a samba
batucada (surdos, caixa, tamborim, agogo, ganza and the leader's whistle)
with a rara band's hocketing horns, a cavaquinho-style strum on the
acoustic guitar, a samba bass, a solo trumpet with the tune and a brass
section with the chorus.
Every melody is original.

104 BPM, 4/4, sixteenth-note samba feel. Bb major. 64 bars, about 2:28.
The drums, bass and guitar run the whole file (the horns and guitar rest
in the break), so the loop point is a chorus landing on the groove,
exactly as at bar 49.
  groove    1-8    the bateria, the strum, the bass; the horns hocket
  tune      9-16   the solo trumpet's tune
  chorus   17-24   the brass section, trombones under the trumpets
  chamada  25-32   the break: the whistle calls, the drums answer; the
                   caixa rolls into
  tune2    33-40   the tune, the hocket under it
  chorus2  41-48   the chorus
  groove2  49-56   the hocket, the trumpet answering in short phrases
  chorus3  57-64   the chorus, into the groove at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 104
OUT = Path(sys.argv[1])
rng = random.Random(1888)  # 13 May 1888, the Golden Law

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: The Muldjord kit's own keymap: the snare plays the caixa, the floor tom the second surdo.
SNARE, FLOOR, CRASH = 38, 41, 49
#: VCSL single objects: Bass Drum 1 (60) is the first surdo; Frame Drum 64 the tamborim; Agogo 60 high, 61 low;
#: Shaker, Large 61 and 62 are the down and up shakes of the ganza; Ball Whistle 60 long, 61 short.
SURDO, TAMBORIM, AGOGO_HI, AGOGO_LO, GANZA_D, GANZA_U = 60, 64, 60, 61, 61, 62
WHISTLE_LONG, WHISTLE_SHORT = 60, 61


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


FORM = [("groove", 1, 9), ("tune", 9, 17), ("chorus", 17, 25), ("chamada", 25, 33), ("tune2", 33, 41),
        ("chorus2", 41, 49), ("groove2", 49, 57), ("chorus3", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

GROOVE_PROG = ["Bb", "Bb", "Eb", "F"] * 2
TUNE_PROG = ["Bb", "Gm", "Eb", "F", "Bb", "Gm", "Cm", "F"]
CHORUS_PROG = ["Eb", "F", "Bb", "Gm", "Eb", "F", "Bb", "F"]
CHAMADA_PROG = ["Bb"] * 8
PROG = GROOVE_PROG + TUNE_PROG + CHORUS_PROG + CHAMADA_PROG + TUNE_PROG + CHORUS_PROG + GROOVE_PROG + CHORUS_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Bb": ["Bb", "D", "F"], "Gm": ["G", "Bb", "D"], "Eb": ["Eb", "G", "Bb"], "F": ["F", "A", "C"],
         "Cm": ["C", "Eb", "G"]}


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


# ---- Tunes ---------------------------------------------------------------------------------------------
TUNE = [
    [(0, 0.5, "F4"), (0.5, 0.5, "Bb4"), (1, 0.75, "D5"), (1.75, 0.75, "C5"), (2.5, 0.5, "D5"), (3, 1, "F5")],
    [(0, 1.5, "D5"), (1.5, 0.5, "C5"), (2, 0.75, "Bb4"), (2.75, 1.25, "G4")],
    [(0, 0.75, "Eb5"), (0.75, 0.25, "D5"), (1, 1, "C5"), (2, 0.75, "Bb4"), (2.75, 1.25, "G4")],
    [(0, 2, "A4"), (2, 1, "C5"), (3, 1, "F5")],
    [(0, 0.5, "F5"), (0.5, 0.5, "G5"), (1, 0.75, "F5"), (1.75, 0.75, "D5"), (2.5, 0.5, "Eb5"), (3, 1, "F5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "F5"), (2, 0.75, "D5"), (2.75, 1.25, "Bb4")],
    [(0, 0.75, "C5"), (0.75, 0.25, "Eb5"), (1, 1, "G5"), (2, 1, "F5"), (3, 1, "Eb5")],
    [(0, 2, "C5"), (2, 1, "A4"), (3, 1, "C5")],
]
CHORUS = [
    [(0, 1, "G5"), (1, 0.5, "G5"), (1.5, 0.5, "F5"), (2, 1, "Eb5"), (3, 1, "Bb4")],
    [(0, 1, "C5"), (1, 0.5, "C5"), (1.5, 0.5, "D5"), (2, 2, "F5")],
    [(0, 1, "F5"), (1, 0.5, "F5"), (1.5, 0.5, "G5"), (2, 1, "F5"), (3, 1, "D5")],
    [(0, 1.5, "Bb4"), (1.5, 0.5, "C5"), (2, 2, "D5")],
    [(0, 1, "G5"), (1, 0.5, "G5"), (1.5, 0.5, "Bb5"), (2, 1, "G5"), (3, 1, "Eb5")],
    [(0, 1, "F5"), (1, 1, "A5"), (2, 1, "G5"), (3, 1, "F5")],
    [(0, 1.5, "F5"), (1.5, 0.5, "D5"), (2, 2, "Bb4")],
    [(0, 1, "C5"), (1, 1, "D5"), (2, 1, "Eb5"), (3, 1, "C5")],
]
#: The trumpet's answers in the second groove, in the bars the hocket leaves open.
ANSWERS = {50: [(2, 0.5, "D5"), (2.5, 0.5, "F5"), (3, 0.75, "Bb5"), (3.75, 0.25, "A5")],
           52: [(2, 0.5, "Eb5"), (2.5, 0.5, "G5"), (3, 1, "F5")],
           54: [(2, 0.5, "D5"), (2.5, 0.5, "C5"), (3, 0.75, "D5"), (3.75, 0.25, "F5")],
           56: [(2, 0.5, "C5"), (2.5, 0.5, "Eb5"), (3, 1, "F5")]}

trumpet = Clip(0.003, 3, midi("E3"), midi("C6"))
trumpets = Clip(0.003, 3, midi("F#3"), midi("C6"))
trombones = Clip(0.003, 3, midi("E2"), midi("F4"))
hock_tpt = Clip(0.002, 3, midi("F#3"), midi("C6"))
hock_tbn = Clip(0.002, 3, midi("E2"), midi("F4"))
guitar = Clip(0.0, 3, midi("E2"), midi("E6"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
caixa = Clip(0.002, 4)
surdo = Clip(0.003, 3, 60, 60)
tamborim = Clip(0.002, 4, 60, 65)
agogo = Clip(0.002, 3, 60, 61)
ganza = Clip(0.002, 4, 60, 62)
whistle = Clip(0.0, 2, 60, 61)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos).limit_denominator(16), F(dur).limit_denominator(16) * legato,
                      midi(name) + shift, vel + (6 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0):
    """A second part under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord)) + shift
            if clip.lo <= under <= clip.hi:
                clip.note(T(first_bar + k) + F(pos).limit_denominator(16), F(dur).limit_denominator(16) * F(9, 10),
                          under, vel + (6 if pos == 0 else 0))


for first in (9, 33):
    play(TUNE, first, trumpet, 96)
for first in (17, 41, 57):
    play(CHORUS, first, trumpets, 96)
    harmony_under(CHORUS, first, trombones, 90, -12)
for n, bar in ANSWERS.items():
    play([bar], n, trumpet, 94)

# ---- The hocket: trombones and trumpets each play single notes that interlock into one riff --------------
HOCKET = [(0, "tbn", 0), (0.75, "tpt", 2), (1.5, "tbn", 1), (2, "tpt", 1), (2.75, "tbn", 0), (3.5, "tpt", 2)]
for n in range(1, END_BAR):
    if SECTION[n] not in ("groove", "groove2", "tune2"):
        continue
    chord = PROG[n - 1]
    low = tones(chord, "Bb2", "Bb3")
    high = tones(chord, "D4", "D5")
    soft = SECTION[n] == "tune2"
    for pos, who, idx in HOCKET:
        if who == "tbn":
            hock_tbn.note(T(n) + F(pos), F(1, 4), low[idx % len(low)], (78 if soft else 96))
        else:
            hock_tpt.note(T(n) + F(pos), F(1, 4), high[idx % len(high)], (74 if soft else 92))

# ---- The strum: a cavaquinho's partido-alto rhythm on the acoustic guitar ------------------------------
GSHAPE = {"Bb": ["Bb2", "F3", "Bb3", "D4", "F4"], "Gm": ["G2", "D3", "G3", "Bb3", "D4"],
          "Eb": ["Eb3", "Bb3", "Eb4", "G4"], "F": ["F2", "C3", "F3", "A3", "C4"], "Cm": ["C3", "G3", "C4", "Eb4"]}
STRUM = [(0, 76), (0.75, 66), (1, 70), (1.5, 64), (2, 74), (2.75, 66), (3, 70), (3.5, 64)]
TUNE_CLIPS = (trumpet, trumpets)


def clear_of_tune(at, dur, pitches: list[int]) -> list[int]:
    sounding = {m % 12 for clip in TUNE_CLIPS for t, d, ms, _ in clip.events if t < at + dur and at < t + d for m in ms}
    return [p for p in pitches if not any((p - m) % 12 in (1, 2, 10, 11) for m in sounding)]


for n in range(1, END_BAR):
    if SECTION[n] == "chamada":
        continue
    chord, t = PROG[n - 1], T(n)
    shape = [midi(x) for x in GSHAPE[chord]]
    for pos, vel in STRUM:
        at = t + F(pos)
        kept = clear_of_tune(at, F(1, 4), shape)
        for s, pitch in enumerate(kept):
            guitar.note(at + F(s, 200), F(1, 5), pitch, vel)

# ---- Bass: the samba line, root and the fifth below ------------------------------------------------------
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    r = root(chord)
    fifth = r - 5 if r - 5 >= midi("E1") else r + 7
    for pos, dur, pitch, vel in ((0, 0.7, r, 100), (0.75, 0.2, r, 78), (1, 0.7, fifth, 90), (1.75, 0.2, fifth, 76),
                                 (2, 0.7, r, 96), (2.75, 0.2, r, 78), (3, 0.7, fifth, 90), (3.75, 0.2, r, 80)):
        bass.note(t + F(pos), F(dur), pitch, vel)

# ---- The bateria ---------------------------------------------------------------------------------------
TELECO = [0, 0.5, 0.75, 1.25, 1.75]                        # the tamborim, over two beats
AGOGO = [(0, AGOGO_HI), (0.5, AGOGO_HI), (0.75, AGOGO_LO), (1.25, AGOGO_HI), (1.5, AGOGO_LO)]
CALL = {25: [(0, WHISTLE_SHORT), (0.5, WHISTLE_SHORT), (1, WHISTLE_LONG)],
        27: [(0, WHISTLE_SHORT), (0.75, WHISTLE_SHORT), (1.5, WHISTLE_SHORT), (2, WHISTLE_LONG)],
        29: [(0, WHISTLE_SHORT), (0.5, WHISTLE_SHORT), (1, WHISTLE_LONG)],
        31: [(0, WHISTLE_LONG)]}
ANSWER = [0, 0.75, 1.5, 2.25, 3]                           # the drums' unison answer to a call
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    chamada = section == "chamada"
    if n in CALL:
        for pos, key in CALL[n]:
            whistle.note(t + F(pos), F(1, 2) if key == WHISTLE_SHORT else F(3, 2), key, 96)
    answering = chamada and n in (26, 28, 30)
    if answering:
        for pos in ANSWER:
            surdo.note(t + F(pos), F(1, 2), SURDO, 112)
            caixa.note(t + F(pos), F(1, 4), SNARE, 112)
            tamborim.note(t + F(pos), F(1, 8), TAMBORIM, 104)
            agogo.note(t + F(pos), F(1, 4), AGOGO_HI, 96)
        continue
    calling = chamada and n in CALL
    # The surdos: the first (the bass drum) on the second beat of each half bar, the second (the floor tom)
    # on the first.
    for beat in (0, 2):
        caixa.note(t + beat, F(1, 2), FLOOR, 86 if not calling else 70)
        surdo.note(t + beat + 1, F(1, 2), SURDO, 110 if not calling else 90)
    if calling:
        continue
    # The caixa: sixteenths, accented on the "e" and the "a" (the swing of samba is in the accents).
    build = n in (31, 32)
    for k in range(16):
        accent = k % 4 in (1, 3)
        vel = (74 if accent else 50) + (k * 2 if build else 0) + (14 if n == 32 else 0)
        caixa.note(t + F(k, 4), F(1, 8), SNARE, vel)
    if chamada and not build:
        continue
    for half in (0, 2):
        for pos in TELECO:
            tamborim.note(t + half + F(pos), F(1, 8), TAMBORIM, 92 if pos == 0 else 80)
        for pos, key in AGOGO:
            agogo.note(t + half + F(pos), F(1, 4), key, 84 if pos == 0 else 74)
    for k in range(16):
        ganza.note(t + F(k, 4), F(1, 8), GANZA_D if k % 2 == 0 else GANZA_U, 66 if k % 4 == 0 else 50)
    if any(n == a for _, a, _ in FORM) and not chamada:
        caixa.note(t, F(2), CRASH, 100)

for clip in (trumpet, trumpets, trombones, hock_tpt, hock_tbn, guitar, bass, caixa, surdo, tamborim, agogo, ganza,
             whistle):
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


STRUCK = "Idiophones/Struck Idiophones"
HAND = "Membranophones/Struck Membranophones"
TRUMPET_SOLO = "controls: {1: 100}, instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Virtual-Playing-Orchestra3/Brass/trumpet-SOLO-PERF.sfz', settings: {fold_to_range: false}}"
#: Measured with `cue tuning_audit` (2026-11-04, dev/compose_history_pacific_island_reggae.py): the staccato
#: trumpets are 6 to 10 cents flat from C4 to F4; the staccato trombones' F#3 is 21 cents flat.
TRUMPET_TUNING = {55: 0, 60: 10, 61: 10, 62: 10, 63: 6, 64: 8, 65: 9, 67: 4, 74: 7, 79: 0}
BONES_TUNING = {52: 0, 54: 21, 55: 0}
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"trumpet": 6.0, "brass": 7.0, "hocket": 6.0, "guitar": 0.0, "bass": 6.0, "drums": 2.0, "surdo": 2.0,
        "hand": 7.0, "whistle": 2.0}
ENERGY = {"groove": 0.8, "tune": 0.8, "chorus": 0.9, "chamada": 0.7, "tune2": 0.85, "chorus2": 0.95, "groove2": 0.85,
          "chorus3": 0.9}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.85, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


#: Staccato brass and struck metal are very transient; a compressor keeps them from setting the master's peak.
PERC_COMP = "        - {processor: compressor, threshold_db: -26.0, ratio: 4.0, attack_ms: 1.0, release_ms: 70.0, makeup_db: 0.0, knee_db: 4.0}\n"
SOFT_TOP = "        - {processor: lowpass, cutoff_hz: 8000}\n"

score = f"""schema: ambition.musicir.v3
id: history_liberty_batucada
title: Liberty Batucada
description: >-
  The History dimension's rooms of the end of slavery in the Americas: the
  Haitian Revolution, Palmares and Rio on 13 May 1888. A street of drums: a
  samba batucada (surdos, caixa, tamborim, agogo, ganza and the leader's
  whistle) with a rara band's hocketing horns, a cavaquinho-style strum, a
  samba bass, a solo trumpet with the tune and a brass section with the
  chorus. Bb major, 104 BPM. Generated by
  dev/compose_history_liberty_batucada.py: edit that, not this file.
notes:
  - 'The three rooms (history_haitian_revolution, history_palmares, history_rio_1888) played Over the Land Bridge, the Beringia cue. This is their own: the music of people who freed themselves, so not a lament.'
  - 'Form: groove 1-8, tune 9-16, chorus 17-24, chamada 25-32 (the whistle calls, the drums answer), tune2 33-40, chorus2 41-48, groove2 49-56, chorus3 57-64; bar 64 lands on the groove as bar 48 does.'
  - 'Every melody is original. The acoustic guitar is silent unless CC100 is up; it is set to 126.'
seed: 1888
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
  - {{name: trumpet, group: trumpet, program: trumpet, volume: 108, pan: 60, expression: 112, {TRUMPET_SOLO}}}
  - {{name: trumpets, group: brass, program: trumpet, volume: 104, pan: 72, expression: 108, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: trombones, group: brass, program: trombone, volume: 104, pan: 52, expression: 108, {sfz("orchestra.trombones_sustain")}}}
  - {{name: hock_tpt, group: hocket, program: trumpet, volume: 104, pan: 80, expression: 108, {curve(TRUMPET_TUNING)}{sfz("orchestra.trumpets_staccato")}}}
  - {{name: hock_tbn, group: hocket, program: trombone, volume: 104, pan: 44, expression: 108, {curve(BONES_TUNING)}{sfz("orchestra.trombones_staccato")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 102, pan: 30, expression: 104, controls: {{100: 126}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: caixa, group: drums, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: surdo, group: surdo, is_drum: true, volume: 108, pan: 64, expression: 110, {vcsl(HAND + "/Bass Drum 1")}}}
  - {{name: tamborim, group: hand, is_drum: true, volume: 100, pan: 84, expression: 104, {vcsl(HAND + "/Frame Drum")}}}
  - {{name: agogo, group: hand, is_drum: true, volume: 96, pan: 40, expression: 100, {vcsl(STRUCK + "/Agogo Bells")}}}
  - {{name: ganza, group: hand, is_drum: true, volume: 96, pan: 92, expression: 100, {vcsl(STRUCK + "/Shaker, Large")}}}
  - {{name: whistle, group: whistle, is_drum: true, volume: 96, pan: 64, expression: 100, {vcsl("Aerophones/Edge-blown Aerophones/Ball Whistle")}}}
parts:
{part("trumpet_part", "trumpet", trumpet)}
{part("trumpets_part", "trumpets", trumpets)}
{part("trombones_part", "trombones", trombones)}
{part("hock_tpt_part", "hock_tpt", hock_tpt)}
{part("hock_tbn_part", "hock_tbn", hock_tbn)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("caixa_part", "caixa", caixa)}
{part("surdo_part", "surdo", surdo)}
{part("tamborim_part", "tamborim", tamborim)}
{part("agogo_part", "agogo", agogo)}
{part("ganza_part", "ganza", ganza)}
{part("whistle_part", "whistle", whistle)}
processing:
  groups:
{chain("trumpet", 150, 0.16, 1.4, SOFT_TOP)}
{chain("brass", 80, 0.16, 1.4, SOFT_TOP)}
{chain("hocket", 80, 0.1, 1.0, PERC_COMP)}
{chain("guitar", 120, 0.1, 1.0)}
{chain("bass", 35, 0, 0)}
{chain("drums", 40, 0.08, 0.9)}
{chain("surdo", 30, 0.08, 1.0)}
{chain("hand", 200, 0.1, 0.9, PERC_COMP)}
{chain("whistle", 400, 0.16, 1.2, SOFT_TOP)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -2.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, bass, drums, surdo, hand, hocket]
    tune: [trumpet, brass, whistle]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
