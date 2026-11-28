"""No Return: the sober cue of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_atlantic_no_return.py scores/active/history_atlantic_no_return.music.yaml

It plays in three rooms: the fort of the Door of No Return on the Gold Coast,
the Congo Free State, and Bikini. Each was an atrocity run as administration,
for profit or for policy, by people keeping books. The cue does not ask the
player for pity and it is not a lament. It is the machine and the refusal.

The ledger: a dry tick on every beat that never changes its speed or its
weight, from the first bar to the last and across the loop. Under it the
iron: a limping 5/4 (3 + 2) where the basses grind C against D flat and an
anvil marks each half. Over it the weight: low brass swells into D flat
over C and is cut off, a recoil, not a cry. Then the refusal: a male choir
sings a rising call, the horns join it under the women's held chords, and in the
collision the trombones hammer the call while the brass grinds; everything
stops at once except the tick, because the trade went on. Nothing resolves.
Every melody here is original.

66 BPM, 5/4 (3 + 2), C Phrygian: in C, the call peaks inside the male choir
samples, which stop at F#4. 28 bars, about 2:07. The file loops:
  ledger     1-4    the tick alone, then the iron
  weight     5-12   four brass swells, each cut off
  refusal   13-20   the call, then the call with the horns and the women's chords
  collision 21-24   the call on trombones against the grinding chord; the cut
  ledger    25-28   the tick and the iron, thinning back to the tick
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

BPM = 66
BEATS = 5
OUT = Path(sys.argv[1])
rng = random.Random(1787)  # Cugoano's Thoughts and Sentiments on the Evil of Slavery

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
WOOD, ANVIL = 60, 60
KICK = 60  # VCSL Bass Drum 1 maps every hit to key 60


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
        self.cc11: list[tuple[F, int]] = []

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}"]
        if self.cc11:
            points = dict(self.cc11)  # a later point at the same time wins
            pts = ", ".join(f"[{{beats: {frac_beats(t)}}}, {v}]" for t, v in sorted(points.items()))
            lines += [f"{indent}  automation:",
                      f"{indent}    - {{id: {clip_id}_cc11, cc: 11, interpolation: linear, resolution: 1/8, points: [{pts}]}}"]
        lines.append(f"{indent}  events:")
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    """The first beat of bar n, in beats."""
    return F((n - 1) * BEATS)


FORM = [("ledger", 1, 5), ("weight", 5, 13), ("refusal", 13, 21), ("collision", 21, 25), ("ledger_again", 25, 29)]
END_BAR = 29
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

#: One chord a bar. "Db" bars sound over the basses' C: the grind.
PROG = (["Cm"] * 4
        + ["Cm", "Cm", "Db", "Db", "Fm", "Fm", "Db", "Db"]
        + ["Cm", "Db", "Fm", "Db", "Cm", "Db", "Fm", "Db"]
        + ["Db", "Db", "Db", "Cm"]
        + ["Cm"] * 4)
assert len(PROG) == END_BAR - 1

tick = Clip()                 # the ledger: no drift, no jitter, one weight
anvil = Clip(0.0, 3)
basses = Clip(0.004, 3)
celli = Clip(0.004, 3)
timpani = Clip(0.0, 2)
drum = Clip(0.0, 2)
tuba = Clip(0.003, 2)
bones = Clip(0.003, 3)
horns = Clip(0.004, 3)
men = Clip(0.006, 3)
choir = Clip(0.006, 3)

# ---- The ledger -----------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    for b in range(BEATS):
        tick.note(T(n) + b, F(1, 4), WOOD, 100)  # above the pp layer (velocity 0-54)

# ---- The iron: C against D flat, three beats and two ----------------------------------------------------
IRON_BARS = [n for n in range(3, 24)] + [25, 26]
for n in IRON_BARS:
    loud = {"ledger": 74, "weight": 80, "refusal": 84, "collision": 96, "ledger_again": 70}[SECTION[n]]
    basses.note(T(n), F(29, 10), "C2", loud)
    basses.note(T(n) + 3, F(19, 10), "Db2", loud - 4)
    if n >= 13:
        celli.note(T(n), F(29, 10), "C3", loud - 6)
        celli.note(T(n) + 3, F(19, 10), "Db3", loud - 8)
for n in range(3, END_BAR):
    if n == 24:
        continue
    hard = 92 if SECTION[n] == "collision" else 66
    anvil.note(T(n), F(1, 2), ANVIL, hard)
    anvil.note(T(n) + 3, F(1, 2), ANVIL, hard - 8)

# ---- The weight: brass swells into the chord and is cut off ---------------------------------------------
VOICING = {
    "Cm": {"tuba": ["C2"], "bones": ["C3", "G3"], "horns": ["Eb3", "G3", "C4"]},
    "Db": {"tuba": ["C2"], "bones": ["Db3", "Ab3"], "horns": ["F3", "Ab3", "Db4"]},
    "Fm": {"tuba": ["C2"], "bones": ["F3", "C4"], "horns": ["Ab3", "C4", "F4"]},
}


def swell(first_bar: int, bars: int, chord: str, peak_vel: int, floor: int = 28, parts=("tuba", "bones", "horns")):
    """Hold the chord for `bars` bars, rising on CC11, and cut it a sixteenth before the next bar."""
    start, end = T(first_bar), T(first_bar + bars) - F(1, 4)
    for clip, part in ((tuba, "tuba"), (bones, "bones"), (horns, "horns")):
        if part not in parts:
            continue
        clip.note(start, end - start, VOICING[chord][part], peak_vel)
        clip.cc11 += [(start, floor), (end, 127), (end + F(1, 8), floor)]


for k, chord in enumerate(["Cm", "Db", "Fm", "Db"]):
    swell(5 + 2 * k, 2, chord, 84 + 4 * k)
    timpani.note(T(5 + 2 * k), F(2), "C3", 70 + 4 * k)
# Under the refusal the low brass only breathes the chords, quieter, each bar; the horns
# are kept for the tune (CC11 moves a whole channel).
for n in range(13, 21):
    swell(n, 1, PROG[n - 1], 72, floor=20, parts=("tuba", "bones"))

# ---- The refusal: a call that rises ----------------------------------------------------------------------
CALL = [
    [(0, 1, "C3"), (1, 1, "G3"), (2, 2, "C4"), (4, 1, "Bb3")],
    [(0, 2, "Db4"), (2, 1, "C4"), (3, 1, "Bb3"), (4, 1, "G3")],
    [(0, 1, "C4"), (1, 1, "Eb4"), (2, 2, "F4"), (4, 1, "Eb4")],
    # It ends rising and open, never on the falling semitone of a lament.
    [(0, 1, "C4"), (1, 1, "Db4"), (2, 3, "F4")],
]


def sing(clip: Clip, first_bar: int, vel: int, shift: int = 0, legato=F(19, 20)):
    for k, bar in enumerate(CALL):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + pos, F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


sing(men, 13, 92)
sing(men, 17, 98)
sing(horns, 17, 84)
# The women's choir is sampled from G4 up, so it holds the chords above the call.
for n, chord in zip(range(17, 21), (["G4", "C5", "Eb5"], ["Ab4", "Db5", "F5"], ["Ab4", "C5", "F5"], ["Ab4", "Db5", "F5"])):
    choir.note(T(n), F(BEATS) - F(1, 4), chord, 88)
horns.cc11 += [(T(17) - F(1, 8), 112)]

# ---- The collision ----------------------------------------------------------------------------------------
# The trombones hammer the call's first bar; the choir holds the grind; the tuba and horns hold D flat over C.
for n in range(21, 24):
    for pos, dur, name in CALL[0] if n % 2 else CALL[2]:
        bones.note(T(n) + pos, F(dur) * F(3, 5), [midi(name), midi(name) + 12], 110)
    drum.note(T(n), F(1), KICK, 96 + 6 * (n - 21))
    drum.note(T(n) + 3, F(1), KICK, 88 + 6 * (n - 21))
tuba.note(T(21), T(24) - T(21) - F(1, 4), "C2", 104)
horns.note(T(21), T(24) - T(21) - F(1, 4), ["Db3", "F3", "Ab3"], 104)  # under the voices, so the grind is a seventh
horns.cc11 += [(T(21), 60), (T(24) - F(1, 4), 127), (T(24) - F(1, 8), 20)]
tuba.cc11 += [(T(21), 60), (T(24) - F(1, 4), 127), (T(24) - F(1, 8), 20)]
bones.cc11 += [(T(21), 127)]
men.note(T(21), T(23) - T(21), "Db4", 104)
men.note(T(23), T(24) - T(23) - F(1, 4), "F4", 108)
choir.note(T(21), T(23) - T(21), ["Ab4", "Db5", "F5"], 100)
choir.note(T(23), T(24) - T(23) - F(1, 4), ["Ab4", "C5", "F5"], 104)
# Bar 23: the timpani beat every beat, faster in the last two.
for b in range(BEATS):
    timpani.note(T(23) + b, F(1, 2), "C3", 90 + 3 * b)
for k in range(4):
    timpani.note(T(23) + 3 + F(k, 2), F(1, 4), "C3", 100 + 3 * k)
# Bar 24, beat 1: one stroke from everything, then only the tick.
for clip, notes in ((bones, ["C3", "Db4"]), (tuba, ["C2"]), (horns, ["C4", "Db4"]), (basses, ["C2"]), (celli, ["C3", "Db3"])):
    clip.note(T(24), F(1, 2), notes, 112)
drum.note(T(24), F(2), KICK, 112)
timpani.note(T(24), F(2), "C3", 112)
for clip in (tuba, bones, horns):
    clip.cc11 += [(T(24), 127), (T(24) + F(1, 2), 28)]

# Nothing rings past the end of the loop.
for clip in (tick, anvil, basses, celli, timpani, drum, tuba, bones, horns, men, choir):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
for clip in (tuba, bones, horns):
    clip.cc11.insert(0, (F(0), 28))


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"tick": 10.0, "iron": 18.0, "low_strings": 0.0, "brass": 4.0, "drums": 3.0, "men": 2.0, "choir": 0.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: {d}, loopable: true, role: '{role}'}}"
    for (name, a, b), e, d, role in zip(FORM, (0.15, 0.45, 0.6, 0.9, 0.2), (0.15, 0.4, 0.55, 0.8, 0.2), (
        "the ledger, then the iron", "the brass swells and is cut off", "the call, then the call with the horns under held chords",
        "the call hammered against the chord; the cut", "the tick and the iron, back to the tick")))


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: history_atlantic_no_return
title: No Return
description: >-
  The sober cue of the History dimension, for the Door of No Return, the
  Congo Free State and Bikini: atrocities run as administration. Not a
  lament. A ledger tick that never changes, a limping 5/4 iron figure that
  grinds C against D flat, low brass that swells into D flat over C and is
  cut off, and a male choir's rising call that the horns join; in
  the collision everything stops but the tick. C Phrygian, 66 BPM. Generated
  by dev/compose_history_atlantic_no_return.py: edit that, not this file.
notes:
  - 'Form: ledger 1-4, weight 5-12, refusal 13-20, collision 21-24, ledger_again 25-28; the tick runs across the loop.'
  - 'Every melody here is original. The previous lament is scores/archive/history_atlantic_no_return_v1.music.yaml.'
  - 'The D flat chords over the C basses are the point; harmony audits will flag them.'
seed: 1787
timebase: {{ppq: 960}}
meter: 5/4
tempo: {BPM}
key: C phrygian
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: tick, group: tick, is_drum: true, volume: 100, pan: 70, expression: 100, {vcsl("Idiophones/Struck Idiophones/Woodblock")}}}
  - {{name: anvil, group: iron, is_drum: true, volume: 96, pan: 54, expression: 100, {vcsl("Idiophones/Struck Idiophones/Anvil")}}}
  - {{name: basses, group: low_strings, program: contrabass, volume: 108, pan: 64, expression: 108, {sfz("strings.basses")}}}
  - {{name: celli, group: low_strings, program: cello, volume: 104, pan: 58, expression: 104, {sfz("strings.celli")}}}
  - {{name: timpani, group: drums, program: timpani, volume: 104, pan: 64, expression: 106, {sfz("orchestra.timpani")}}}
  - {{name: drum, group: drums, is_drum: true, volume: 108, pan: 64, expression: 108, {sfz("orchestra.bass_drum")}}}
  - {{name: tuba, group: brass, program: tuba, volume: 104, pan: 66, expression: 127, {sfz("orchestra.tuba_sustain")}}}
  - {{name: bones, group: brass, program: trombone, volume: 104, pan: 72, expression: 127, {sfz("orchestra.trombones_sustain")}}}
  - {{name: horns, group: brass, program: french_horn, volume: 104, pan: 56, expression: 127, {sfz("orchestra.horns_sustain")}}}
  - {{name: men, group: men, program: choir_aahs, volume: 104, pan: 60, expression: 106, {sfz("vpo.choir_male")}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 100, pan: 68, expression: 104, {sfz("vpo.choir")}}}
parts:
{part("tick_part", "tick", tick)}
{part("anvil_part", "anvil", anvil)}
{part("basses_part", "basses", basses)}
{part("celli_part", "celli", celli)}
{part("timpani_part", "timpani", timpani)}
{part("drum_part", "drum", drum)}
{part("tuba_part", "tuba", tuba)}
{part("bones_part", "bones", bones)}
{part("horns_part", "horns", horns)}
{part("men_part", "men", men)}
{part("choir_part", "choir", choir)}
processing:
  groups:
{chain("tick", 300, 0.08, 0.6)}
{chain("iron", 150, 0.22, 1.8)}
{chain("low_strings", 40, 0.18, 2.0)}
{chain("brass", 50, 0.2, 2.2)}
{chain("drums", 30, 0.2, 2.4)}
{chain("men", 90, 0.22, 2.2)}
{chain("choir", 120, 0.24, 2.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 160.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    ledger: [tick, iron]
    weight: [low_strings, brass, drums]
    refusal: [men, choir]
  sections:
    - {{id: song, form: [ledger, weight, refusal, collision, ledger_again], loop: true}}
"""
OUT.write_text(score)
print(f"wrote {OUT}: {END_BAR - 1} bars of 5/4, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
