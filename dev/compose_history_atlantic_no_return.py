"""No Return: the sober cue of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_atlantic_no_return.py scores/active/history_atlantic_no_return.music.yaml

It plays in three rooms: the fort of the Door of No Return on the Gold Coast,
the Congo Free State, and Bikini. Each was an atrocity run as administration,
for profit or for policy, by people keeping books. The cue does not ask the
player for pity and it is not a lament. It is the machine and the refusal.

The ledger: a dry tick on every beat that never changes its speed or its
weight. The iron: a limping 5/4 (3 + 2) where the basses grind C against
D flat. Both run the whole loop, so the loop point sits inside steady music
and the cue never sounds like it starts over. Over them the weight: low brass
swells into D flat over C and is cut off, a recoil, not a cry. The call:
the horns play a rising line, then the horns an octave up with the
trombones. The collision: the trombones hammer the call against the
grinding chord until one stroke from everyone and a bar with only the tick;
then the iron goes on, because the trade went on, and a swell leads back to
bar 1 exactly as the swells inside the weight lead into each other. Nothing
resolves. Every melody here is original.

72 BPM, 5/4 (3 + 2), C Phrygian. 20 bars, about 1:23. The file loops:
  weight      1-4    four brass swells, a bar each, each cut off
  call        5-12   the call on horns, then horns and trombones; the field drum
  collision  13-16   the call hammered against the chord; the cut at bar 16
  aftermath  17-20   the iron again, then the swell that leads into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 72
BEATS = 5
OUT = Path(sys.argv[1])
rng = random.Random(1787)  # Cugoano's Thoughts and Sentiments on the Evil of Slavery

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
WOOD = 60
SNARE = 62  # orchestra.snare_march sounds on D4 (as Galvanic March plays it)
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


FORM = [("weight", 1, 5), ("call", 5, 13), ("collision", 13, 17), ("aftermath", 17, 21)]
END_BAR = 21
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

#: One chord a bar. "Db" bars sound over the basses' C: the grind. The aftermath ends on
#: the D flat swell that also ends the weight, so bar 20 leads into bar 1 as bar 4 leads into bar 5.
PROG = (["Cm", "Db", "Fm", "Db"]
        + ["Cm", "Db", "Fm", "Db", "Cm", "Db", "Fm", "Db"]
        + ["Db", "Db", "Db", "Cm"]
        + ["Cm", "Cm", "Cm", "Db"])
assert len(PROG) == END_BAR - 1

tick = Clip()                 # the ledger: no drift, no jitter, one weight
engine = Clip(0.003, 3)       # the staccato celli: the machine's eighths
field = Clip(0.002, 4)        # the field drum
basses = Clip(0.004, 3)
celli = Clip(0.004, 3)
timpani = Clip(0.0, 2)
drum = Clip(0.0, 2)
tuba = Clip(0.003, 2)
bones = Clip(0.003, 3)
horns = Clip(0.004, 3)

# ---- The ledger: every beat, the whole loop ---------------------------------------------------------------
for n in range(1, END_BAR):
    for b in range(BEATS):
        tick.note(T(n) + b, F(1, 4), WOOD, 100)  # above the pp layer (velocity 0-54)

# ---- The iron: C against D flat, three beats and two; it stops only for the cut ---------------------------
CUT_BAR = 16
for n in range(1, END_BAR):
    if n == CUT_BAR:
        continue
    loud = {"weight": 80, "call": 84, "collision": 96, "aftermath": 80}[SECTION[n]]
    basses.note(T(n), F(29, 10), "C2", loud)
    basses.note(T(n) + 3, F(19, 10), "Db2", loud - 4)
    if 5 <= n < CUT_BAR:
        celli.note(T(n), F(29, 10), "C3", loud - 6)
        celli.note(T(n) + 3, F(19, 10), "Db3", loud - 8)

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


# Jon, 2026-11-29: "the weight part lingers way too long": one bar a swell, not two.
for k, chord in enumerate(["Cm", "Db", "Fm", "Db"]):
    swell(1 + k, 1, chord, 88 + 3 * k)
    timpani.note(T(1 + k), F(2), "C3", 74 + 3 * k)
# The aftermath's last swell is the weight's last one, so bar 20 leads into bar 1 as bar 4 leads into bar 5.
swell(20, 1, "Db", 97)
timpani.note(T(20), F(2), "C3", 83)
# Under the call the low brass only breathes the chords each bar: tuba and trombones first, then
# the tuba alone when the trombones take the call (CC11 moves a whole channel).
for n in range(5, 13):
    swell(n, 1, PROG[n - 1], 72, floor=20, parts=("tuba", "bones") if n < 9 else ("tuba",))

# ---- The call: it rises --------------------------------------------------------------------------------------
CALL = [
    [(0, 1, "C3"), (1, 1, "G3"), (2, 2, "C4"), (4, 1, "Bb3")],
    [(0, 2, "Db4"), (2, 1, "C4"), (3, 1, "Bb3"), (4, 1, "G3")],
    [(0, 1, "C4"), (1, 1, "Eb4"), (2, 2, "F4"), (4, 1, "Eb4")],
    # It ends rising and open, never on the falling semitone of a lament.
    [(0, 1, "C4"), (1, 1, "Db4"), (2, 3, "F4")],
]


def play_call(clip: Clip, first_bar: int, vel: int, shift: int = 0, legato=F(19, 20)):
    for k, bar in enumerate(CALL):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + pos, F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


play_call(horns, 5, 94)
play_call(horns, 9, 100, 12)
play_call(bones, 9, 96)
horns.cc11 += [(T(5) - F(1, 8), 112)]
bones.cc11 += [(T(9) - F(1, 8), 112)]

# ---- The collision ----------------------------------------------------------------------------------------
# The trombones hammer the call; the tuba and horns hold D flat over C, louder to the cut.
for n in range(13, CUT_BAR):
    for pos, dur, name in CALL[0] if n % 2 else CALL[2]:
        bones.note(T(n) + pos, F(dur) * F(3, 5), [midi(name), midi(name) + 12], 110)
    drum.note(T(n), F(1), KICK, 96 + 6 * (n - 13))
    drum.note(T(n) + 3, F(1), KICK, 88 + 6 * (n - 13))
tuba.note(T(13), T(CUT_BAR) - T(13) - F(1, 4), "C2", 104)
horns.note(T(13), T(CUT_BAR) - T(13) - F(1, 4), ["Db3", "F3", "Ab3"], 104)
for clip in (horns, tuba):
    clip.cc11 += [(T(13), 60), (T(CUT_BAR) - F(1, 4), 127), (T(CUT_BAR) - F(1, 8), 20)]
bones.cc11 += [(T(13), 127)]

# ---- The machine: staccato celli in eighths, 3 + 2, the whole loop but the cut -----------------------------
# Jon, 2026-11-29: "still a bit too empty". The eighths keep the room moving under the
# swells: C on the three, D flat on the two, the first of each group accented.
for n in range(1, END_BAR):
    if n == CUT_BAR:
        continue
    loud = {"weight": 70, "call": 74, "collision": 86, "aftermath": 70}[SECTION[n]]
    for e in range(10):
        pitch = "C3" if e < 6 else "Db3"
        accent = e in (0, 6)
        engine.note(T(n) + F(e, 2), F(2, 5), pitch, loud + (14 if accent else 0))
# The field drum under the call and the collision: the three and the two, then rolls.
for n in range(5, CUT_BAR):
    loud = 60 if n < 9 else (70 if n < 13 else 82)
    for e in range(10):
        if e in (0, 3, 6, 8) or (n >= 13 and e % 2):
            field.note(T(n) + F(e, 2), F(1, 4), SNARE, loud + (14 if e in (0, 6) else 0))
# The bar before the cut: the timpani on every beat, then faster.
for b in range(3):
    timpani.note(T(CUT_BAR - 1) + b, F(1, 2), "C3", 90 + 3 * b)
for k in range(4):
    timpani.note(T(CUT_BAR - 1) + 3 + F(k, 2), F(1, 4), "C3", 100 + 3 * k)
# The cut: one stroke from everything, then only the tick until the iron starts again.
for clip, notes in ((bones, ["C3", "Db4"]), (tuba, ["C2"]), (horns, ["C4", "Db4"]), (basses, ["C2"]), (celli, ["C3", "Db3"])):
    clip.note(T(CUT_BAR), F(1, 2), notes, 112)
drum.note(T(CUT_BAR), F(2), KICK, 112)
timpani.note(T(CUT_BAR), F(2), "C3", 112)
for clip in (tuba, bones, horns):
    clip.cc11 += [(T(CUT_BAR), 127), (T(CUT_BAR) + F(1, 2), 28)]

# Nothing rings past the end of the loop.
for clip in (tick, engine, field, basses, celli, timpani, drum, tuba, bones, horns):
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
#: Jon, 2026-11-29, on the woodblock: "Maybe low the volume on it a bit": 10 dB was its gain.
GAIN = {"tick": 6.0, "low_strings": 0.0, "engine": 1.0, "brass": 4.0, "drums": 3.0, "field": 0.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: {d}, loopable: true, role: '{role}'}}"
    for (name, a, b), e, d, role in zip(FORM, (0.45, 0.6, 0.9, 0.35), (0.4, 0.55, 0.8, 0.3), (
        "the brass swells and is cut off", "the call on horns, then horns and trombones",
        "the call hammered against the chord; the cut", "the iron again, and the swell into bar 1")))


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
  cut off, and a rising call on horns and trombones; in the collision
  everything stops but the tick, then the iron goes on. The tick and the
  iron run the whole loop, so it has no seam. C Phrygian, 72 BPM. Generated
  by dev/compose_history_atlantic_no_return.py: edit that, not this file.
notes:
  - 'Form: weight 1-4, call 5-12, collision 13-16 (the cut at bar 16), aftermath 17-20; bar 20 leads into bar 1 as bar 4 leads into bar 5. Staccato celli run eighths in 3 + 2 through all of it but the cut.'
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
  - {{name: engine, group: engine, program: cello, volume: 104, pan: 52, expression: 104, {sfz("strings.celli_staccato")}}}
  - {{name: field, group: field, is_drum: true, volume: 100, pan: 72, expression: 100, {sfz("orchestra.snare_march")}}}
  - {{name: basses, group: low_strings, program: contrabass, volume: 108, pan: 64, expression: 108, {sfz("strings.basses")}}}
  - {{name: celli, group: low_strings, program: cello, volume: 104, pan: 58, expression: 104, {sfz("strings.celli")}}}
  - {{name: timpani, group: drums, program: timpani, volume: 104, pan: 64, expression: 106, {sfz("orchestra.timpani")}}}
  - {{name: drum, group: drums, is_drum: true, volume: 108, pan: 64, expression: 108, {sfz("orchestra.bass_drum")}}}
  - {{name: tuba, group: brass, program: tuba, volume: 104, pan: 66, expression: 127, {sfz("orchestra.tuba_sustain")}}}
  - {{name: bones, group: brass, program: trombone, volume: 104, pan: 72, expression: 127, {sfz("orchestra.trombones_sustain")}}}
  - {{name: horns, group: brass, program: french_horn, volume: 104, pan: 56, expression: 127, {sfz("orchestra.horns_sustain")}}}
parts:
{part("tick_part", "tick", tick)}
{part("engine_part", "engine", engine)}
{part("field_part", "field", field)}
{part("basses_part", "basses", basses)}
{part("celli_part", "celli", celli)}
{part("timpani_part", "timpani", timpani)}
{part("drum_part", "drum", drum)}
{part("tuba_part", "tuba", tuba)}
{part("bones_part", "bones", bones)}
{part("horns_part", "horns", horns)}
processing:
  groups:
{chain("tick", 300, 0.08, 0.6)}
{chain("low_strings", 40, 0.18, 2.0)}
{chain("engine", 60, 0.12, 1.2)}
{chain("field", 120, 0.14, 1.2)}
{chain("brass", 50, 0.2, 2.2)}
{chain("drums", 30, 0.2, 2.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 160.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    ledger: [tick]
    weight: [low_strings, engine, brass, drums, field]
  sections:
    - {{id: song, form: [weight, call, collision, aftermath], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars of 5/4, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
