"""Doves of the Commons: the theme of the common folk.
Writes its MusicIR v3 score:

    python3 dev/compose_doves_of_the_commons.py scores/active/doves_of_the_commons.music.yaml

It plays in Hobford, the farming village of the intro, safe inside its walls
with danger on the hills around it, and in the back rooms of Castle Godwin
where the castle's own common folk work: the kitchens, the workshop, the
complaints office, the cells and the guild room. It is a village tune:
warm, bouncy, and easy to hum on the way past.

The fiddle has the hook, and the hook starts with a dove: a short note that
leaps to a long one, then three repeated notes, the way a dove calls. A
banjo rolls under it and has a tune of its own, an acoustic guitar strums,
an upright bass walks in two. A recorder answers the fiddle, and in the
middle of the loop the village gathers: claps on the backbeat, fiddle and
recorder trading the dove call. Hobford was put on the gate network last
year, so a little of the network's sound gets in: a synth pluck glints over
the banjo tune and doubles the last hook high up. Every melody is original.

116 BPM, 4/4, straight eighths. G major. 48 bars, about 1:39. The groove never
stops, so the loop has no seam: bar 48's D7 turns to bar 1 as every eight-bar
hook phrase turns to the next.
  hook      1-8    the fiddle hook; banjo rolls, guitar, bass, kit
  hook2     9-16   the hook with the recorder; claps join
  banjo    17-24   the banjo tune; the fiddle holds double stops; the synth glints
  gather   25-32   the dove call traded between fiddle and recorder, then together
  hook3    33-40   the hook with the recorder and the synth an octave up
  banjo2   41-48   the banjo tune with the fiddle; D7 back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 116
OUT = Path(sys.argv[1])
rng = random.Random(1649)  # the year the Diggers dug the common at St George's Hill

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
#: General MIDI drum notes, as the Muldjord kit maps them.
KICK, SNARE, HAT, OPEN_HAT, CRASH = 36, 38, 42, 46, 49
#: VCSL Claps.
CLAP = 60
#: The banjo's fifth string, the high drone a roll keeps coming back to.
DRONE = "G4"


def drone(chord: str) -> str:
    """The fifth string, fretted up to A on a chord without G (D, D7, A7, Am), as a picker would,
    so it never rubs a semitone against the guitar's F#."""
    return DRONE if "G" in CHORD[chord] else "A4"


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
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    """The first beat of bar n, in beats."""
    return F((n - 1) * 4)


FORM = [("hook", 1, 9), ("hook2", 9, 17), ("banjo", 17, 25), ("gather", 25, 33), ("hook3", 33, 41), ("banjo2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

A_PROG = ["G", "C", "G", "D", "Em", "C", "D", "D7"]
B_PROG = ["C", "G", "Am", "Em", "C", "G", "A7", "D7"]
G_PROG = ["Em", "C", "G", "D", "Em", "C", "D", "D7"]
PROG = A_PROG * 2 + B_PROG + G_PROG + A_PROG + B_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"G": ["G", "B", "D"], "C": ["C", "E", "G"], "D": ["D", "F#", "A"], "D7": ["D", "F#", "A", "C"],
         "Em": ["E", "G", "B"], "Am": ["A", "C", "E"], "A7": ["A", "C#", "E", "G"]}
G_MAJOR = ["C", "D", "E", "F#", "G", "A", "B"]


def third(pitch: int, up: bool) -> int:
    """The diatonic third above or below `pitch` in G major."""
    names = {NOTE[n]: n for n in G_MAJOR}
    name = names.get(pitch % 12)
    if name is None:  # a chromatic note (the C# of A7): a plain minor third
        return pitch + (3 if up else -3)
    step = G_MAJOR.index(name) + (2 if up else -2)
    target = NOTE[G_MAJOR[step % 7]]
    out = pitch + (1 if up else -1)
    while out % 12 != target:
        out += 1 if up else -1
    return out


# ---- The tunes ------------------------------------------------------------------------------------------
#: The hook over A_PROG, in (beat, length, note). Bars 1, 3 and 5 open with the dove's call.
HOOK = [
    [(0, 0.5, "D5"), (0.5, 1, "G5"), (1.5, 0.5, "E5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "B4")],
    [(0, 0.5, "C5"), (0.5, 0.5, "E5"), (1, 1, "G5"), (2, 0.5, "A5"), (2.5, 0.5, "G5"), (3, 1, "E5")],
    [(0, 0.5, "D5"), (0.5, 1, "G5"), (1.5, 0.5, "E5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "G5")],
    [(0, 1.5, "A5"), (1.5, 0.5, "G5"), (2, 1, "F#5"), (3, 1, "D5")],
    [(0, 0.5, "B4"), (0.5, 1, "E5"), (1.5, 0.5, "G5"), (2, 0.5, "G5"), (2.5, 0.5, "F#5"), (3, 1, "E5")],
    [(0, 0.5, "E5"), (0.5, 0.5, "G5"), (1, 1, "C6"), (2, 0.5, "B5"), (2.5, 0.5, "A5"), (3, 1, "G5")],
    [(0, 0.5, "F#5"), (0.5, 0.5, "G5"), (1, 1, "A5"), (2, 0.5, "D5"), (2.5, 0.5, "E5"), (3, 1, "F#5")],
    [(0, 1.5, "A5"), (1.5, 0.5, "F#5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 0.5, "C5"), (3.5, 0.5, "A4")],
]
#: The banjo's tune over B_PROG, under the Ganjo's top note (C5).
BANJO_TUNE = [
    [(0, 0.5, "E4"), (0.5, 0.5, "G4"), (1, 0.5, "E4"), (1.5, 0.5, "C4"), (2, 1, "G3"), (3, 0.5, "A3"), (3.5, 0.5, "C4")],
    [(0, 1, "D4"), (1, 0.5, "B3"), (1.5, 0.5, "G3"), (2, 1, "D4"), (3, 1, "B3")],
    [(0, 0.5, "C4"), (0.5, 0.5, "E4"), (1, 0.5, "A4"), (1.5, 0.5, "G4"), (2, 1, "E4"), (3, 0.5, "C4"), (3.5, 0.5, "E4")],
    [(0, 1, "G4"), (1, 0.5, "E4"), (1.5, 0.5, "B3"), (2, 2, "E4")],
    [(0, 0.5, "E4"), (0.5, 0.5, "G4"), (1, 0.5, "E4"), (1.5, 0.5, "C4"), (2, 1, "G3"), (3, 0.5, "A3"), (3.5, 0.5, "C4")],
    [(0, 0.5, "D4"), (0.5, 0.5, "G4"), (1, 0.5, "B4"), (1.5, 0.5, "G4"), (2, 1, "D4"), (3, 1, "G4")],
    [(0, 1, "E4"), (1, 0.5, "C#4"), (1.5, 0.5, "E4"), (2, 1, "G4"), (3, 1, "A4")],
    [(0, 1.5, "F#4"), (1.5, 0.5, "E4"), (2, 0.5, "D4"), (2.5, 0.5, "C4"), (3, 1, "A3")],
]
#: The gathering over G_PROG: the fiddle calls (odd bars), the recorder answers (even bars);
#: from bar 29 they play together, the recorder a third above.
CALLS = {
    25: [(0, 0.5, "B4"), (0.5, 1, "E5"), (1.5, 0.5, "G5"), (2, 0.5, "G5"), (2.5, 0.5, "F#5"), (3, 1, "E5")],
    27: [(0, 0.5, "D5"), (0.5, 1, "G5"), (1.5, 0.5, "B5"), (2, 0.5, "B5"), (2.5, 0.5, "A5"), (3, 1, "G5")],
}
ANSWERS = {
    26: [(0, 1, "G5"), (1, 0.5, "E5"), (1.5, 0.5, "C5"), (2, 2, "E5")],
    28: [(0, 1, "A5"), (1, 0.5, "F#5"), (1.5, 0.5, "D5"), (2, 2, "F#5")],
}
TOGETHER = [
    CALLS[25], ANSWERS[26],
    [(0, 0.5, "F#5"), (0.5, 0.5, "G5"), (1, 0.5, "A5"), (1.5, 0.5, "B5"), (2, 1, "C6"), (3, 1, "A5")],
    [(0, 1, "D6"), (1, 0.5, "C6"), (1.5, 0.5, "A5"), (2, 0.5, "F#5"), (2.5, 0.5, "E5"), (3, 0.5, "D5"), (3.5, 0.5, "C5")],
]

fiddle = Clip(0.004, 4)
recorder = Clip(0.005, 4)
banjo = Clip(0.002, 5)
guitar = Clip(0.002, 4)
bass = Clip(0.003, 3)
kit = Clip(0.003, 5)
claps = Clip(0.006, 6)
glint = Clip(0.0, 3)        # the gate network's synth pluck


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (6 if pos == 0 else 0))


play(HOOK, 1, fiddle, 92)
play(HOOK, 9, fiddle, 94)
play(HOOK, 9, recorder, 82)
play(HOOK, 33, fiddle, 98)
play(HOOK, 33, recorder, 86)
play(HOOK, 33, glint, 58, shift=12)
for n, notes in CALLS.items():
    play([notes], n, fiddle, 94)
for n, notes in ANSWERS.items():
    play([notes], n, recorder, 90)
for k, bar in enumerate(TOGETHER):
    for pos, dur, name in bar:
        at, length = T(29 + k) + F(pos), F(dur) * F(9, 10)
        fiddle.note(at, length, name, 96 + (6 if pos == 0 else 0))
        # A third above for the dove call and its answer, then in unison for the run home.
        recorder.note(at, length, third(midi(name), True) if k < 2 else midi(name), 88)


def banjo_tune(first_bar: int, vel: int):
    """The banjo's tune, every eighth filled the way a picker fills it: the drone string or a
    chord tone on the eighths the tune leaves empty."""
    for k, bar in enumerate(BANJO_TUNE):
        n = first_bar + k
        chord = PROG[n - 1]
        taken = set()
        for pos, dur, name in bar:
            banjo.note(T(n) + F(pos), F(dur), name, vel + (6 if pos == 0 else 0))
            taken.add(F(pos))
        tones = voicing(chord, "G3")
        for e in range(8):
            pos = F(e, 2)
            if pos in taken:
                continue
            filler = drone(chord) if e % 2 else tones[(e // 2) % len(tones)]
            banjo.note(T(n) + pos, F(1, 2), filler, vel - 22)


def voicing(chord: str, low: str, count: int = 3) -> list[int]:
    out, floor = [], midi(low)
    for name in CHORD[chord][:count] if len(CHORD[chord]) <= count else CHORD[chord][1:count + 1]:
        pitch = 12 * (floor // 12) + NOTE[name]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


banjo_tune(17, 92)
banjo_tune(41, 96)
# The fiddle under the banjo tune: double stops, a bar each, soft.
for n in list(range(17, 25)) + list(range(41, 49)):
    fiddle.note(T(n), F(39, 10), voicing(PROG[n - 1], "B4", 2), 38 if n < 41 else 44)
# The synth glints over the first banjo tune: the chord broken high, every eighth.
for n in range(17, 25):
    tones = voicing(PROG[n - 1], "G5")
    for e in range(8):
        glint.note(T(n) + F(e, 2), F(1, 4), tones[[0, 1, 2, 1][e % 4]], 52 if e % 2 else 60)

# ---- The rhythm section: it never stops ---------------------------------------------------------------
STRUM = [(0, "down", 0), (1, "down", -4), (1.5, "up", -14), (2.5, "up", -10), (3, "down", -4), (3.5, "up", -14)]


def guitar_voicing(chord: str) -> list[int]:
    """Five strings of an open-position shape: the root low, then the chord stacked from G3."""
    low = midi(f"{CHORD[chord][0]}2")
    if low < midi("E2"):
        low += 12
    upper = voicing(chord, "G3", 3) + [voicing(chord, "G3", 3)[0] + 12]
    return [low] + upper


for n in range(1, END_BAR):
    chord, section, t = PROG[n - 1], SECTION[n], T(n)
    nxt = PROG[n % (END_BAR - 1)]
    # Banjo rolls under the fiddle (the banjo sections play the tune instead).
    if section not in ("banjo", "banjo2"):
        tones = voicing(chord, "G3")
        d = midi(drone(chord))
        roll = [tones[0], tones[1], d, tones[2], tones[1], d, tones[0], d]
        for e, pitch in enumerate(roll):
            banjo.note(t + F(e, 2), F(1, 2), pitch, (74 if e % 2 == 0 else 64) + (4 if section == "gather" else 0))
    # Guitar: down, down-up, up, down-up; each stroke spread across the strings.
    shape = guitar_voicing(chord)
    for pos, way, dv in STRUM:
        strings = shape if way == "down" else shape[::-1][:3]
        for s, pitch in enumerate(strings):
            guitar.note(t + F(pos) + F(s, 100), F(1, 2) if way == "up" else F(9, 10), pitch, 78 + dv)
    # Upright bass in two, with a walk into the next phrase at the end of every fourth bar.
    r = midi(f"{CHORD[chord][0]}2")
    fifth = r + 7 if r + 7 <= midi("D3") else r - 5
    bass.note(t, F(9, 5), r, 92)
    bass.note(t + 2, F(9, 5), fifth, 86)
    if n % 4 == 0:
        target = midi(f"{CHORD[nxt][0]}2")
        if target > midi("B2"):
            target -= 12
        walk = [target - 2 if target - 2 > midi("E1") else target + 2, target - 1]
        bass.events[-1] = (bass.events[-1][0], F(9, 10), bass.events[-1][2], bass.events[-1][3])
        bass.note(t + 3, F(9, 20), walk[0], 80)
        bass.note(t + F(7, 2), F(9, 20), walk[1], 82)
    # Kit: kick on one and three, snare on two and four, eighth hats; claps join the village.
    loud = {"hook": 70, "hook2": 74, "banjo": 70, "gather": 80, "hook3": 80, "banjo2": 74}[section]
    kit.note(t, F(1, 2), KICK, loud + 14)
    kit.note(t + 2, F(1, 2), KICK, loud + 8)
    kit.note(t + 1, F(1, 4), SNARE, loud + 4)
    kit.note(t + 3, F(1, 4), SNARE, loud + 8)
    for e in range(8):
        kit.note(t + F(e, 2), F(1, 4), OPEN_HAT if (section == "gather" and e % 4 == 3) else HAT, loud - (14 if e % 2 else 6))
    if section in ("hook2", "gather", "hook3"):
        claps.note(t + 1, F(1, 4), CLAP, 88)
        claps.note(t + 3, F(1, 4), CLAP, 92)
for n in (1, 17, 25, 33, 41):
    kit.note(T(n), F(2), CRASH, 84)

# Nothing rings past the end of the loop.
for clip in (fiddle, recorder, banjo, guitar, bass, kit, claps, glint):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str, extra: str = "") -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}{extra}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"fiddle": 19.0, "recorder": 15.0, "banjo": 13.0, "guitar": 3.0, "bass": 10.0, "kit": 12.0, "claps": 18.0, "glint": 2.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: {d}, loopable: true, role: '{role}'}}"
    for (name, a, b), e, d, role in zip(FORM, (0.6, 0.7, 0.6, 0.85, 0.85, 0.7), (0.6, 0.7, 0.6, 0.85, 0.85, 0.7), (
        "the fiddle hook", "the hook with the recorder and claps", "the banjo tune",
        "the dove call traded, then together", "the hook with the synth high", "the banjo tune, back to bar 1")))


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: doves_of_the_commons
title: Doves of the Commons
description: >-
  The theme of the common folk, for Hobford and for Castle Godwin's back
  rooms: a bouncy village tune. The fiddle's hook opens with a dove's call;
  a banjo rolls under it and has its own tune; an acoustic guitar strums and
  an upright bass walks; a recorder answers, and mid-loop the village claps
  along while fiddle and recorder trade the call. A synth pluck from the gate
  network glints through. G major, 116 BPM. Generated by
  dev/compose_doves_of_the_commons.py: edit that, not this file.
notes:
  - 'Form: hook 1-8, hook2 9-16, banjo 17-24, gather 25-32, hook3 33-40, banjo2 41-48; bar 48 D7 turns to bar 1 as every hook phrase does.'
  - 'Every melody here is original. The previous General MIDI protest-folk loop is scores/archive/doves_of_the_commons_v1.music.yaml.'
  - 'The acoustic guitar is silent unless CC100 is up; it is set to 126.'
seed: 1649
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: G major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 108, pan: 58, expression: 110, {sfz("strings.violin_solo")}}}
  - {{name: recorder, group: recorder, program: recorder, volume: 104, pan: 74, expression: 106, {vcsl("Aerophones/Edge-blown Aerophones/Baroque Alto Recorder - Sustain")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 108, pan: 44, expression: 110, {sfz("folk.banjo")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 104, pan: 80, expression: 106, controls: {{100: 126}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {sfz("drums.muldjord")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 60, expression: 104, {vcsl("Idiophones/Struck Idiophones/Claps")}}}
  - {{name: glint, group: glint, program: fx_crystal, volume: 92, pan: 70, expression: 96, {surge("Plucks/Nice Pluck 1")}}}
parts:
{part("fiddle_part", "fiddle", fiddle)}
{part("recorder_part", "recorder", recorder)}
{part("banjo_part", "banjo", banjo)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("claps_part", "claps", claps)}
{part("glint_part", "glint", glint)}
processing:
  groups:
{chain("fiddle", 180, 0.18, 1.3)}
{chain("recorder", 300, 0.2, 1.4)}
{chain("banjo", 120, 0.12, 1.0)}
{chain("guitar", 90, 0.12, 1.1)}
{chain("bass", 40, 0, 0)}
{chain("kit", 30, 0.08, 0.8)}
{chain("claps", 200, 0.16, 1.0)}
{chain("glint", 400, 0.22, 1.6)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [banjo, guitar, bass, kit]
    tune: [fiddle, recorder]
    village: [claps, glint]
  sections:
    - {{id: song, form: [hook, hook2, banjo, gather, hook3, banjo2], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
