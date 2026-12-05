"""The Algorithm Knows You're Lonely: the feed, at 3 AM. Writes its MusicIR v3 score:

    python3 dev/compose_the_algorithm_knows_youre_lonely.py scores/active/the_algorithm_knows_youre_lonely.music.yaml

The first version (scores/archive/the_algorithm_knows_youre_lonely_v1.music.yaml,
a General MIDI score) was a 6/8 lullaby for a machine on pads and a music
box; Jon gave it 5.4: "Not sure exactly where I would use this, but maybe
it fits somewhere." This one is a zone track for the neural world with the
title as its joke: a synth-pop song that optimises itself for you. A music
box boots it with the hook; then the feed plays the hook with a plain
ending (variant A), and every time it comes round again the algorithm has
learned what kept you listening: more drums, claps, a talking synth that
answers each line ("you might also like"), and the climbing ending
(variant B) that tested better. At 3 AM the feed thins to the music box,
the pads and the blinking arpeggio, and then it starts again.

112 BPM, 4/4. B minor. 40 bars, 1:26; the whole file loops.
  boot     1-4    the music box has the hook; the pads
  feed1    5-12   the hook on a synth lead, the arpeggio, bass and kick; ending A
  feed2   13-20   claps and the full kit, the talking synth answers; ending B
  3am     21-28   half time: the music box, the pads, the arpeggio blinking
  feed3   29-36   everything, ending B; the lead doubled
  sleep   37-40   the music box again, back to bar 1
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
rng = random.Random(2026120506)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, STICK, SNARE, HAT, OPEN_HAT, CRASH = 36, 37, 38, 42, 46, 49
CLAP, CLAP_2 = 60, 61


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


FORM = [("boot", 1, 5), ("feed1", 5, 13), ("feed2", 13, 21), ("3am", 21, 29), ("feed3", 29, 37), ("sleep", 37, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
HOOK_CH = ["Bm9", "Gmaj7", "D", "A", "Bm9", "Gmaj7", "Em7", "F#m7"]
NIGHT_CH = ["Gmaj7", "F#m7", "Em7", "D", "Gmaj7", "F#m7", "Em7", "A"]
EDGE = ["Bm9", "Gmaj7", "Bm9", "F#m7"]
HARMONY = {"boot": EDGE, "feed1": HOOK_CH, "feed2": HOOK_CH, "3am": NIGHT_CH, "feed3": HOOK_CH, "sleep": EDGE}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Bm9": ("B", "D", "F#", "A", "C#"), "Gmaj7": ("G", "B", "D", "F#"), "D": ("D", "F#", "A"),
         "A": ("A", "C#", "E"), "Em7": ("E", "G", "B", "D"), "F#m7": ("F#", "A", "C#", "E")}

#: The hook (seven bars and an ending). (bar, beat, beats, note)
HOOK = [
    (0, 0, F(3, 4), "B4"), (0, F(3, 4), F(3, 4), "D5"), (0, F(3, 2), F(1, 2), "F#5"), (0, 2, F(1, 2), "E5"),
    (0, F(5, 2), F(1, 2), "D5"), (0, 3, 1, "C#5"),
    (1, 0, F(3, 4), "B4"), (1, F(3, 4), F(3, 4), "D5"), (1, F(3, 2), F(1, 2), "F#5"), (1, 2, 1, "A5"), (1, 3, 1, "F#5"),
    (2, 0, F(3, 4), "A4"), (2, F(3, 4), F(3, 4), "D5"), (2, F(3, 2), F(1, 2), "F#5"), (2, 2, F(1, 2), "E5"),
    (2, F(5, 2), F(1, 2), "D5"), (2, 3, 1, "E5"),
    (3, 0, 2, "C#5"), (3, 2, F(1, 2), "E5"), (3, F(5, 2), F(3, 2), "A4"),
    (4, 0, F(3, 4), "B4"), (4, F(3, 4), F(3, 4), "D5"), (4, F(3, 2), F(1, 2), "F#5"), (4, 2, F(1, 2), "E5"),
    (4, F(5, 2), F(1, 2), "D5"), (4, 3, 1, "C#5"),
    (5, 0, F(3, 4), "B4"), (5, F(3, 4), F(3, 4), "D5"), (5, F(3, 2), F(1, 2), "F#5"), (5, 2, 1, "A5"), (5, 3, 1, "F#5"),
    (6, 0, F(3, 4), "G5"), (6, F(3, 4), F(3, 4), "F#5"), (6, F(3, 2), F(1, 2), "E5"), (6, 2, 1, "D5"), (6, 3, 1, "B4"),
]
ENDING_A = [(7, 0, 3, "C#5"), (7, 3, 1, "A4")]
ENDING_B = [(7, 0, F(1, 2), "C#5"), (7, F(1, 2), F(1, 2), "E5"), (7, 1, F(1, 2), "F#5"), (7, F(3, 2), F(1, 2), "A5"),
            (7, 2, 2, "C#6")]
#: The talking synth's answer: "you might also like".
ANSWER = [(2, F(1, 2), "A5"), (F(5, 2), F(1, 2), "F#5"), (3, F(1, 2), "E5"), (F(7, 2), F(1, 2), "C#5")]
#: 3 AM (eight bars), on the music box.
NIGHT = [
    (0, 0, 2, "B5"), (0, 2, 2, "F#5"), (1, 0, 2, "A5"), (1, 2, 2, "E5"),
    (2, 0, 2, "G5"), (2, 2, 1, "F#5"), (2, 3, 1, "E5"), (3, 0, 4, "F#5"),
    (4, 0, 2, "B5"), (4, 2, 2, "F#5"), (5, 0, 2, "A5"), (5, 2, 2, "C#6"),
    (6, 0, 2, "B5"), (6, 2, 1, "G5"), (6, 3, 1, "E5"), (7, 0, 2, "E5"), (7, 2, 2, "C#5"),
]

lead = Clip(0.002, 3, midi("C4"), midi("C7"))
double = Clip(0.002, 3, midi("C4"), midi("C#7"))
talky = Clip(0.002, 3, midi("C4"), midi("C7"))
box = Clip(0.0, 3, midi("C4"), midi("C8"))
arp = Clip(0.0, 4, midi("C3"), midi("C6"))
pad = Clip(0.0, 2, midi("C3"), midi("C6"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
kit = Clip(0.003, 4, 35, 59)
claps = Clip(0.004, 6, 60, 61)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


SUNG: dict[int, set[int]] = {}


def melody(clip: Clip, a: int, notes, vel: int, shift: int = 0, legato=F(9, 10), mark: bool = True):
    for bar, beat, length, name in notes:
        clip.note(T(a + bar) + beat, F(length) * legato, midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))
        if mark and length >= F(1, 2):
            SUNG.setdefault(a + bar, set()).add(midi(name) + shift)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("boot", "sleep"):  # the hook's first line on the music box, an octave up
        melody(box, a, HOOK[:11], 78, 12, F(19, 20))
        melody(box, a + 2, [(0, 0, 2, "B4"), (0, 2, 2, "D5"), (1, 0, 4, "C#5")], 72, 12, F(19, 20))
    if name in ("feed1", "feed2", "feed3"):
        ending = ENDING_A if name == "feed1" else ENDING_B
        melody(lead, a, HOOK + ending, 92 if name == "feed1" else 98)
        if name == "feed3":
            melody(double, a, HOOK + ending, 84, 12, mark=False)
        if name in ("feed2", "feed3"):
            for bar in (3,) if name == "feed2" else (3,):
                for beat, length, nm in ANSWER:
                    talky.note(T(a + bar) + beat, F(length) * F(9, 10), midi(nm), 92)
            if name == "feed3":  # by the third time round it answers the climb too, an octave down
                for beat, length, nm in ANSWER:
                    talky.note(T(a + 7) + beat, F(length) * F(9, 10), midi(nm) - 12, 84)
    if name == "3am":
        melody(box, a, NIGHT, 82, 0, F(19, 20))

# ---- The band --------------------------------------------------------------------------------------


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


ARP_ORDER = [0, 2, 1, 3, 2, 4, 3, 1]
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E1")
    feed = section.startswith("feed")
    # The pads: the chord held, voiced from G3 so the hook sits above it.
    voicing = []
    for p in tones(chord, midi("F#3"), midi("F#4")):
        if p % 12 not in {q % 12 for q in voicing}:
            voicing.append(p)
    pad.note(t, F(39, 10), clear(voicing[:4], n), 62 if feed else 56)
    # The arpeggio: the server's blinking lights, sixteenths in the feed and eighths at night.
    ladder = []
    for p in tones(chord, midi("B3"), midi("B5")):
        if p % 12 not in {q % 12 for q in ladder}:
            ladder.append(p)
    ladder = clear(ladder, n) or ladder
    if feed or section == "3am":
        step = F(1, 4) if feed else F(1, 2)
        for i in range(int(BEATS / step)):
            key = ladder[ARP_ORDER[i % 8] % len(ladder)]
            arp.note(t + i * step, step * F(4, 5), key, 70 if i % 4 == 0 else 56)
    if section == "boot" and k < 2:
        continue
    # The bass: eighths on the root, the octave on the offbeats; half notes at night.
    if feed:
        for i in range(8):
            bass.note(t + F(i, 2), F(2, 5), r + (12 if i % 2 == 1 else 0), 96 if i % 2 == 0 else 78)
    else:
        bass.note(t, F(19, 10), r, 84)
        bass.note(t + 2, F(19, 10), r, 76)

    # ---- The kit and the claps: the algorithm adds a little more every time ----
    if section in ("boot", "sleep"):
        kit.note(t, F(1, 2), KICK, 70)
        continue
    if section == "3am":
        kit.note(t, F(1, 2), KICK, 76)
        kit.note(t + 2, F(1, 4), STICK, 70)
        for e in range(4):
            kit.note(t + e + F(1, 2), F(1, 4), HAT, 48)
        continue
    for q in range(4):
        kit.note(t + q, F(1, 2), KICK, 96)
    for e in range(8):
        kit.note(t + F(e, 2) + (0 if e % 2 == 0 else 0), F(1, 4), HAT if not (section == "feed3" and e % 2 == 1) else OPEN_HAT,
                 66 if e % 2 == 1 else 50)
    if section in ("feed2", "feed3"):
        for q in (1, 3):
            kit.note(t + q, F(1, 2), SNARE, 92)
            claps.note(t + q + F(1, 48), F(1, 2), CLAP if q == 1 else CLAP_2, 90)
    if section == "feed3":
        for s in (F(3, 4), F(11, 4)):
            kit.note(t + s, F(1, 4), HAT, 44)
    if k == 0:
        kit.note(t, F(2), CRASH, 90)
    if k == 7 and section != "feed3":
        for i in range(4):
            kit.note(t + 3 + F(i, 4), F(1, 4), SNARE, 70 + 6 * i)

ALL = {"lead": lead, "double": double, "talky": talky, "box": box, "arp": arp, "pad": pad, "bass": bass, "kit": kit,
       "claps": claps}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


CELESTA = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Virtual-Playing-Orchestra3/Keys/celesta.sfz', settings: {fold_to_range: false}}"
CLAPS = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Claps.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": -11.0, "double": -18.0, "talky": -6.0, "box": 10.0, "arp": -11.0, "pad": -10.0, "bass": -8.0,
        "kit": 1.0, "claps": 14.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


def SYNTH(group: str, hp: int, wet: float, decay: float, pos: float) -> str:
    """A bright synth tamed: the square leads put their energy at 2-5 kHz."""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            f"        - processor: parametric_eq\n          bands:\n"
            f"            - {{type: peak, hz: 3000, q: 0.7, db: -6.0}}\n"
            f"        - {{processor: lowpass, cutoff_hz: 4500}}\n"
            f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            f"        - {{processor: balance, position: {pos}}}")


CLAPS_CHAIN = f"""    claps:
      chain:
        - {{processor: highpass, cutoff_hz: 200}}
        - {{processor: compressor, threshold_db: -26.0, ratio: 6.0, attack_ms: 0.5, release_ms: 60.0, makeup_db: 0.0}}
        - {{processor: reverb, wet: 0.24, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["claps"]}}}"""

ENERGY = {"boot": 0.3, "feed1": 0.6, "feed2": 0.75, "3am": 0.4, "feed3": 0.9, "sleep": 0.3}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: the_algorithm_knows_youre_lonely
title: The Algorithm Knows You're Lonely
description: >-
  The neural world's feed at 3 AM: synth-pop in B minor at 112 BPM that
  optimises itself for you. A music box boots the hook; each time the feed
  comes round it adds what kept you listening (claps, the full kit, a
  talking synth answering each line, the climbing ending that tested
  better); at 3 AM it thins to the music box, the pads and a blinking
  arpeggio. Generated by dev/compose_the_algorithm_knows_youre_lonely.py:
  edit that, not this file.
notes:
  - 'Form: boot 1-4, feed1 5-12, feed2 13-20, 3am 21-28, feed3 29-36, sleep 37-40; the whole file loops.'
  - 'The music box frame and the Bm9-Gmaj7 colour come from the first version; every melody is original.'
seed: 2026120506
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: B minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: lead, program: lead_square, volume: 100, pan: 64, expression: 104, tuning_correction: {{mode: global, cents: 9.8}}, {surge("Leads/Classic Lead 2")}}}
  - {{name: double, group: double, program: lead_saw, volume: 96, pan: 80, expression: 100, {surge("Luna/Leads/JP8K Supersaw")}}}
  - {{name: talky, group: talky, program: synth_voice, volume: 100, pan: 44, expression: 104, {surge("Leads/Talky 1 MW")}}}
  - {{name: box, group: box, program: celesta, volume: 100, pan: 72, expression: 104, {CELESTA}}}
  - {{name: arp, group: arp, program: lead_charang, volume: 96, pan: 30, expression: 100, {surge("Plucks/Nice Pluck 1")}}}
  - {{name: pad, group: pad, program: pad_warm, volume: 96, pan: 64, expression: 100, {surge("Luna/Strings/Somewhat Rather Silky")}}}
  - {{name: bass, group: bass, program: synth_bass_1, volume: 108, pan: 64, expression: 110, {surge("Luna/Basses/Chonky Analog Bass 2")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 60, expression: 104, {CLAPS}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{SYNTH("lead", 200, 0.22, 1.8, 0.0)}
{SYNTH("double", 300, 0.25, 2.0, 0.3)}
{SYNTH("talky", 200, 0.24, 1.8, -0.3)}
{chain("box", 300, 0.3, 2.4, 9000, 0.25)}
{SYNTH("arp", 200, 0.25, 1.8, -0.4)}
{chain("pad", 150, 0.3, 2.4, 6000, 0.0)}
{chain("bass", 30, 0.04, 1.0, 3000)}
{chain("kit", 30, 0.12, 1.2, 9000)}
{CLAPS_CHAIN}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -3.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.15}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.0, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [arp, pad, bass, kit, claps]
    tune: [lead, double, talky, box]
  sections:
    - {{id: feed, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
