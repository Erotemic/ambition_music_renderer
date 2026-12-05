"""Black Flag Jig: the Pirates Guild's loop. Writes its MusicIR v3 score:

    python3 dev/compose_pirates_guild_black_flag_jig.py scores/active/pirates_guild_black_flag_jig.music.yaml

The first version (scores/archive/pirates_guild_black_flag_jig_v1.music.yaml, a General MIDI loop)
was a swaggering 6/8 shanty-jig in D minor for squeezebox, fiddle, banjo, guitar, upright bass and a
rope-drum groove. Jon gave it 5.8: "Hey its a pirate jig. It does its job. Nothing inspiring
though." The second (archive v2) turned it into a tavern contest that sped up and collapsed; Jon,
5.8 again: "Needs to move much closer to what it originally was. We are getting too fancy with
changeups. You are writing these songs as if they have some sort of narrative behind them."

So this is the first version, polished: its tempo (a dotted quarter of 75), its key, its 32-bar
chord loop (here 64 bars of 6/8, one chord to two bars), its two motifs, its band and its groove,
played by sampled instruments and grown into a whole tune. It is a loop, not a song: one tempo, one
key, no breakdown and no ending. The passes differ only in who has the tune and what plays against
it, and the last bar runs into the first as any two bars do.

  - THE JIG (from the first version's `black_flag_jig` motif): two bars of eighths up the D minor
    scale from D to A and back down to D, the head of the A strain.
  - THE ANSWER (from `shanty_answer`): a lilting climb A C D E F and back, the head of the B strain.

64 bars of 6/8, about 1:43, the whole file loops:
  a1  1-16   the fiddle has the jig over squeezebox and banjo
  a2 17-32   the jig again over the second line of chords, the banjo doubling the fiddle
  b  33-48   the answer on the squeezebox, the fiddle under it in long notes, the crew humming
  a3 49-64   the jig on the fiddle with the squeezebox a third under it, everyone
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BEATS = 3  # quarter notes in a 6/8 bar
BPM = 112  # quarter notes: a dotted quarter of 75, the first version's tempo
OUT = Path(sys.argv[1])
rng = random.Random(2026050917)  # the first version's seed
E = F(1, 2)  # an eighth

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
BOOM = 60
TAMB = (60, 61, 62)
FRAME, FRAME_RIM = 60, 63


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


FORM = [("a1", 1, 17), ("a2", 17, 33), ("b", 33, 49), ("a3", 49, 65)]
END_BAR = 65
RING_END = 67  # bars 65-66: the silent ring the loop's tail fills
#: The first version's 32 chords, one to two bars of 6/8.
LOOP_CHORDS = ["Dm", "C", "Bb", "A7", "Dm", "F", "C", "Dm",
               "Gm", "Dm/A", "Bb", "A7", "Dm", "C", "A7", "Dm",
               "F", "C", "Dm", "Bb", "F/A", "Gm", "A7", "Dm",
               "Dm", "C", "Bb", "A7", "Gm", "Dm/A", "A7", "Dm"]
PROG = [c for c in LOOP_CHORDS for _ in range(2)]
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ("D", "F", "A"), "C": ("C", "E", "G"), "Bb": ("Bb", "D", "F"), "A7": ("A", "C#", "E", "G"),
         "Gm": ("G", "Bb", "D"), "F": ("F", "A", "C"), "Dm/A": ("D", "F", "A"), "F/A": ("F", "A", "C")}
BASS_NOTE = {"Dm": "D", "C": "C", "Bb": "Bb", "A7": "A", "Gm": "G", "F": "F", "Dm/A": "A", "F/A": "A"}


def bar(*notes):
    """One bar of the tune from (beat, beats, note) triples, beats in eighths for readability."""
    return [(F(at, 2), F(dur, 2), name) for at, dur, name in notes]


# ---- The tunes: one list per bar, (beat, beats, note) ----------------------------------------
JIG_HEAD = [bar((0, 1, "D5"), (1, 1, "E5"), (2, 1, "F5"), (3, 1, "G5"), (4, 1, "A5"), (5, 1, "G5")),
            bar((0, 1, "F5"), (1, 1, "E5"), (2, 1, "D5"), (3, 1, "C5"), (4, 2, "D5"))]
JIG_C = [bar((0, 2, "E5"), (2, 1, "C5"), (3, 2, "G5"), (5, 1, "E5")),
         bar((0, 1, "G5"), (1, 1, "E5"), (2, 1, "C5"), (3, 3, "E5"))]
JIG_BB = [bar((0, 1, "D5"), (1, 1, "F5"), (2, 1, "Bb5"), (3, 2, "F5"), (5, 1, "D5")),
          bar((0, 1, "F5"), (1, 1, "D5"), (2, 1, "Bb4"), (3, 1, "D5"), (4, 1, "F5"), (5, 1, "G5"))]
JIG_A7 = [bar((0, 2, "A5"), (2, 1, "G5"), (3, 1, "E5"), (4, 1, "C#5"), (5, 1, "E5")),
          bar((0, 3, "A4"), (3, 1, "A4"), (4, 1, "C#5"), (5, 1, "E5"))]
JIG_F = [bar((0, 2, "A5"), (2, 1, "F5"), (3, 2, "C6"), (5, 1, "A5")),
         bar((0, 1, "G5"), (1, 1, "F5"), (2, 1, "E5"), (3, 3, "F5"))]
JIG_C2 = [bar((0, 2, "G5"), (2, 1, "E5"), (3, 2, "C5"), (5, 1, "E5")),
          bar((0, 1, "G5"), (1, 1, "F5"), (2, 1, "E5"), (3, 1, "D5"), (4, 1, "C5"), (5, 1, "E5"))]
#: The landing on D, ending with a run into the next bar's chord: to Gm, or to the head on D.
LAND_TO_G = [bar((0, 3, "D5"), (3, 1, "F5"), (4, 1, "E5"), (5, 1, "D5")),
             bar((0, 2, "D5"), (2, 1, "A4"), (3, 1, "D5"), (4, 1, "F5"), (5, 1, "A5"))]
LAND_TO_D = [bar((0, 3, "D5"), (3, 1, "F5"), (4, 1, "E5"), (5, 1, "D5")),
             bar((0, 3, "A4"), (3, 1, "A4"), (4, 1, "C5"), (5, 1, "C#5"))]
JIG_GM = [bar((0, 1, "G5"), (1, 1, "A5"), (2, 1, "Bb5"), (3, 1, "A5"), (4, 1, "G5"), (5, 1, "D5")),
          bar((0, 1, "Bb4"), (1, 1, "C5"), (2, 1, "D5"), (3, 3, "G5"))]
JIG_HIGH = [bar((0, 1, "D5"), (1, 1, "F5"), (2, 1, "A5"), (3, 1, "D6"), (4, 1, "A5"), (5, 1, "F5")),
            bar((0, 1, "G5"), (1, 1, "F5"), (2, 1, "E5"), (3, 3, "D5"))]
JIG_A7_RUN = [bar((0, 1, "E5"), (1, 1, "C#5"), (2, 1, "A4"), (3, 1, "C#5"), (4, 1, "E5"), (5, 1, "G5")),
              bar((0, 2, "A5"), (2, 1, "G5"), (3, 1, "E5"), (4, 1, "C#5"), (5, 1, "E5"))]

#: The A strain over the first sixteen bars of chords (Dm C Bb A7 Dm F C Dm).
A_STRAIN = JIG_HEAD + JIG_C + JIG_BB + JIG_A7 + JIG_HEAD + JIG_F + JIG_C2 + LAND_TO_G
#: The jig over the second line (Gm Dm/A Bb A7 Dm C A7 Dm), landing into the answer's F.
A2_STRAIN = JIG_GM + JIG_HEAD + JIG_BB + JIG_A7 + JIG_HIGH + JIG_C2 + JIG_A7_RUN + LAND_TO_D
#: The answer over F C Dm Bb F/A Gm A7 Dm: long-short lilts climbing A C D E F and back.
B_STRAIN = [
    bar((0, 2, "A4"), (2, 1, "C5"), (3, 2, "D5"), (5, 1, "E5")), bar((0, 2, "F5"), (2, 1, "E5"), (3, 2, "D5"), (5, 1, "C5")),
    bar((0, 2, "G4"), (2, 1, "C5"), (3, 2, "E5"), (5, 1, "G5")), bar((0, 2, "E5"), (2, 1, "D5"), (3, 3, "C5")),
    bar((0, 2, "A4"), (2, 1, "C5"), (3, 2, "D5"), (5, 1, "E5")), bar((0, 2, "F5"), (2, 1, "E5"), (3, 2, "D5"), (5, 1, "A4")),
    bar((0, 2, "Bb4"), (2, 1, "D5"), (3, 2, "F5"), (5, 1, "G5")), bar((0, 3, "F5"), (3, 2, "D5"), (5, 1, "C5")),
    bar((0, 2, "C5"), (2, 1, "F5"), (3, 2, "A5"), (5, 1, "G5")), bar((0, 2, "F5"), (2, 1, "E5"), (3, 3, "C5")),
    bar((0, 2, "Bb4"), (2, 1, "D5"), (3, 2, "G5"), (5, 1, "F5")), bar((0, 2, "D5"), (2, 1, "Bb4"), (3, 3, "G4")),
    bar((0, 2, "A4"), (2, 1, "C#5"), (3, 2, "E5"), (5, 1, "G5")), bar((0, 2, "E5"), (2, 1, "C#5"), (3, 2, "A4"), (5, 1, "C#5")),
    bar((0, 3, "D5"), (3, 2, "F5"), (5, 1, "E5")), bar((0, 3, "D5"), (3, 1, "A4"), (4, 1, "C5"), (5, 1, "C#5")),
]
#: The last pass: the A strain over the last line (Dm C Bb A7 Gm Dm/A A7 Dm), back into bar 1.
A3_STRAIN = JIG_HEAD + JIG_C + JIG_BB + JIG_A7 + JIG_GM + JIG_HEAD + JIG_A7_RUN + LAND_TO_D
TUNE = A_STRAIN + A2_STRAIN + B_STRAIN + A3_STRAIN
assert len(TUNE) == END_BAR - 1

fiddle = Clip(0.003, 3, midi("G3"), midi("E7"))
squeeze = Clip(0.003, 3, midi("A2"), midi("C6"))
banjo = Clip(0.003, 4, midi("C3"), midi("C6"))
guitar = Clip(0.004, 4, midi("E2"), midi("E5"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
crew = Clip(0.004, 3, midi("C3"), midi("E4"))
feet = Clip(0.002, 4, 60, 60)
tamb = Clip(0.003, 6, 60, 62)
frame = Clip(0.002, 5, 60, 65)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def key_of(name: str, floor: str) -> int:
    """The lowest key of pitch class `name` at or above `floor`."""
    lo = midi(floor)
    return lo + (NOTE[name] - lo) % 12


D_MINOR = ["D", "E", "F", "G", "A", "Bb", "C"]


def third_under(key: int, chord: str) -> int:
    """The harmony under a tune note: the next chord tone at least a minor third down when the
    note is in the chord, else the diatonic third under it in D minor (C# under the A7)."""
    pc = key % 12
    chord_pcs = {NOTE[x] for x in CHORD[chord]}
    if pc in chord_pcs:
        k = key - 3
        while k % 12 not in chord_pcs:
            k -= 1
        return k
    names = {NOTE[n]: n for n in D_MINOR}
    names[NOTE["C#"]] = "C"  # C# sits on the C step
    step = D_MINOR.index(names[pc])
    below = D_MINOR[(step - 2) % 7]
    if chord == "A7" and below == "C":
        below = "C#"
    k = key - 1
    while k % 12 != NOTE[below]:
        k -= 1
    return k


def play_tune(clip: Clip, n: int, vel: int, shift: int = 0, under: Clip | None = None, under_vel: int = 0):
    for at, dur, name in TUNE[n - 1]:
        held = dur >= 1
        key = midi(name) + shift
        clip.note(T(n) + at, dur * (F(19, 20) if held else F(4, 5)), key, vel + (6 if at in (0, F(3, 2)) else 0))
        if under is not None:
            under.note(T(n) + at, dur * (F(19, 20) if held else F(4, 5)), third_under(midi(name), PROG[n - 1]), under_vel)


def accompany(n: int, chord: str, squeeze_on: bool, crew_on: bool, guitar_on: bool):
    t = T(n)
    root = key_of(BASS_NOTE[chord], "E2")
    other = CHORD[chord][2] if NOTE[CHORD[chord][2]] != root % 12 else CHORD[chord][0]
    fifth = key_of(other, "E2")
    if fifth < root:
        fifth = fifth + 12 if fifth + 12 <= midi("G3") else fifth
    # the bass on the two dotted beats, root then fifth (the first version's deck bass)
    bass.note(t, F(13, 10), root, 88)
    bass.note(t + F(3, 2), F(13, 10), fifth if n % 2 == 0 else root, 76)
    # the banjo chops the chord in eighths, the first version's 0 1 2 1 3 2 pattern
    ch = tones(chord, midi("D4"), midi("A5"))[:4]
    while len(ch) < 4:
        ch.append(ch[-1] + 12)
    for i, idx in enumerate((0, 1, 2, 1, 3, 2)):
        banjo.note(t + i * E, F(2, 5), ch[idx], 70 if i in (0, 3) else 56)
    if squeeze_on:  # "oom-pah-pah": the squeezebox on the second and third eighth of each dotted beat
        stab = tones(chord, midi("F3"), midi("E4"))[:3]
        for at in (E, 1, 2, F(5, 2)):
            squeeze.note(t + at, F(2, 5), stab, 62 if at in (1, F(5, 2)) else 54)
    if guitar_on:  # a strum on each dotted beat, low under the banjo
        strum = tones(chord, midi("E3"), midi("D4"))[:4]
        for at in (0, F(3, 2)):
            for j, k in enumerate(strum):
                guitar.note(t + at + F(j, 96), F(5, 4), k, 60 - 3 * j)
    if crew_on and n % 2 == 1:  # the crew hums the chord, two bars at a time
        hum = [key_of(BASS_NOTE[chord] if chord not in ("Dm/A", "F/A") else chord[0], "C3")]
        hum.append(key_of(CHORD[chord][1], "F3") if key_of(CHORD[chord][1], "F3") <= midi("E4") else key_of(CHORD[chord][1], "C3"))
        crew.note(t, T(3) - F(1, 4), sorted(set(hum)), 62)


def groove(n: int, full: bool):
    """The rope drums: the first version's kick on the bar, the snare on the fifth eighth, a
    tambourine on the third and sixth."""
    t = T(n)
    feet.note(t, E, BOOM, 96)
    if n % 2 == 0:
        feet.note(t + F(3, 2), E, BOOM, 70)
    frame.note(t + 2, E, FRAME, 88)
    for at, v in ((1, 58), (F(5, 2), 66)):
        tamb.note(t + at, F(1, 4), TAMB[(n + int(at)) % 3], v)
    if full:
        tamb.note(t + E, F(1, 4), TAMB[n % 3], 40)
        tamb.note(t + 2, F(1, 4), TAMB[(n + 1) % 3], 46)
        frame.note(t + F(3, 2), E, FRAME_RIM, 70)


# ---- The loop ---------------------------------------------------------------------------------
for name, a, b in FORM:
    for n in range(a, b):
        chord = PROG[n - 1]
        if name == "a1":
            play_tune(fiddle, n, 84)
            accompany(n, chord, squeeze_on=True, crew_on=False, guitar_on=False)
            groove(n, full=False)
        elif name == "a2":
            play_tune(fiddle, n, 86)
            play_tune(banjo, n, 64, shift=-12)
            accompany(n, chord, squeeze_on=True, crew_on=False, guitar_on=True)
            groove(n, full=True)
        elif name == "b":
            play_tune(squeeze, n, 82)
            # the fiddle under the answer: the chord's third, a long note to the bar
            low = [k for k in tones(chord, midi("A3"), midi("D5"))]
            fiddle.note(T(n), T(2) - F(1, 8), low[len(low) // 2], 66)
            accompany(n, chord, squeeze_on=False, crew_on=True, guitar_on=True)
            groove(n, full=False)
        else:
            play_tune(fiddle, n, 88, under=squeeze, under_vel=70)
            accompany(n, chord, squeeze_on=False, crew_on=True, guitar_on=True)
            groove(n, full=True)

ALL = {"fiddle": fiddle, "squeeze": squeeze, "banjo": banjo, "guitar": guitar, "bass": bass, "crew": crew,
       "feet": feet, "tamb": tamb, "frame": frame}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


SQUEEZE = glob("**/Weresax/Weresax/Programs/saxcordion.sfz")
TAMB_SFZ = glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Tambourine 1.sfz")
FRAME_SFZ = glob("**/VCSL-1.2.2-RC/Membranophones/Struck Membranophones/Frame Drum.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"fiddle": 20.0, "squeeze": -2.0, "banjo": 10.0, "guitar": 0.0, "bass": 6.0, "crew": 0.0, "feet": 3.0,
        "tamb": 14.0, "frame": 22.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ROLE = {"a1": "the fiddle has the jig over squeezebox and banjo",
        "a2": "the jig over the second line of chords, the banjo doubling the fiddle",
        "b": "the answer on the squeezebox, the fiddle under it, the crew humming",
        "a3": "the jig on the fiddle with the squeezebox a third under, everyone"}
ENERGY = {"a1": 0.65, "a2": 0.72, "b": 0.68, "a3": 0.78}
form_yaml = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: {ENERGY[name]}, loopable: true, role: '{ROLE[name]}'}}"
    for name, a, b in FORM)
form_yaml += f"\n  - {{id: ring, from: {{bar: {END_BAR}, beat: 1}}, to: {{bar: {RING_END}, beat: 1}}, energy: 0.1, density: 0.0, role: 'silence: the loop tail, added onto bar 1'}}"
progression = PROG + ["Dm"] * (RING_END - END_BAR)

score = f"""schema: ambition.musicir.v3
id: pirates_guild_black_flag_jig
title: Black Flag Jig - Pirates Guild Theme
description: >-
  The Pirates Guild's loop: a swaggering 6/8 shanty-jig in D minor at a dotted
  quarter of 75, for fiddle, squeezebox, banjo, guitar, upright bass, a humming
  crew and rope drums. The first version's tune, chords and groove, polished:
  the jig runs up the scale from D to A and back, the answer climbs A C D E F.
  One tempo, one key, no breakdown; the passes differ only in who has the
  tune, and the last bar runs into the first. Generated by
  dev/compose_pirates_guild_black_flag_jig.py: edit that, not this file.
notes:
  - 'Form: a1 1-16, a2 17-32, b 33-48, a3 49-64, ring 65-66 (the silent loop tail).'
  - 'The chords are the first version''s 32, one to two bars of 6/8.'
seed: 2026050917
timebase: {{ppq: 960}}
meter: 6/8
tempo:
  bpm: {BPM}
key: D minor
end: {{bar: {RING_END}, beat: 1}}
form:
{form_yaml}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(progression)}]
instruments:
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 104, pan: 78, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: squeeze, group: squeeze, program: accordion, volume: 100, pan: 46, expression: 104, controls: {{1: 120}}, {SQUEEZE}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 100, pan: 34, expression: 104, {sfz("folk.banjo")}}}
  - {{name: guitar, group: guitar, program: nylon_guitar, volume: 96, pan: 88, expression: 100, controls: {{100: 126, 107: 0}}, {sfz("guitar.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 60, expression: 110, {sfz("bass.upright")}}}
  - {{name: crew, group: crew, program: choir_aahs, volume: 104, pan: 64, expression: 108, {sfz("vpo.choir_male")}}}
  - {{name: feet, group: feet, is_drum: true, volume: 108, pan: 64, expression: 110, {sfz("orchestra.bass_drum")}}}
  - {{name: tamb, group: tamb, is_drum: true, volume: 96, pan: 74, expression: 100, {TAMB_SFZ}}}
  - {{name: frame, group: frame, is_drum: true, volume: 100, pan: 70, expression: 104, {FRAME_SFZ}}}
parts:
{chr(10).join(part(f"{name}_part", name, clip) for name, clip in ALL.items())}
processing:
  groups:
{chain("fiddle", 200, 0.18, 1.5, 5500, 0.35)}
{chain("squeeze", 150, 0.16, 1.3, 6500, -0.2)}
{chain("banjo", 150, 0.14, 1.2, 7000, -0.4)}
{chain("guitar", 90, 0.14, 1.2, 6000, 0.35)}
{chain("bass", 35, 0.06, 1.0, 3500, 0.0)}
{chain("crew", 120, 0.3, 2.0, 6000, 0.0)}
{chain("feet", 25, 0.2, 1.4, 2500, 0.0)}
{chain("tamb", 300, 0.18, 1.2, 0, 0.35)}
{chain("frame", 60, 0.16, 1.2, 6000, 0.2)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -6.0}}
          - {{type: low_shelf, hz: 150, q: 0.7, db: 2.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 1.5, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [banjo, guitar, bass, feet, tamb, frame]
    tune: [fiddle, squeeze, crew]
  sections:
    - {{id: jig, form: [a1, a2, b, a3], loop: true, tail: ring}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
