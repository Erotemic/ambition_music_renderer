"""The Barrow: the old king's barrow under the hills outside Hobford, in the
intro. Writes its MusicIR v3 score:

    python3 dev/compose_hobford_barrow.py scores/active/hobford_barrow.music.yaml

The barrow is rural low-magic fantasy: scavengers in an old king's grave, a
counterweight and a sluice, a crown key. Jon on the first version (5.9):
"atmospheric, but doesn't make me want to play a game. Feels sad and gloomy,
not the feel I want in the game." It was a third drone and humming choir,
with a low cello tune at 96 in A minor (scores/archive/hobford_barrow_v1).

So this is the delvers' jig: Hobford's scavengers going down into the dark
because there is a crown key at the bottom. A fiddle has the tune, a banjo
answers it and takes the second strain, a frame drum drives the 6/8 with a
pizzicato bass and a harp under them. A minor turns Dorian (the F sharp) for
the climb out of each phrase; the second strain turns to E major at its end,
the barrow's one shiver. At the king's tomb the band drops to the cello, a
chime and timpani for eight bars, then the jig comes back with everyone. The
tagelharpa's low A and the drips of water are only the doorway. Every melody
is original.

120 quarter notes a minute, 6/8 (a bar is three quarter-note beats: two
dotted beats). A Dorian. 56 bars, 1:24. The doorway at the end leads into
the doorway at the start.
  door      1-4    the frame drum, the harp, the pedal and the drips
  delve     5-20   the fiddle's jig, then the banjo under it
  vault    21-28   the banjo's strain, the fiddle answering; E major at the end
  tomb     29-36   the king's tomb: cello, chime, timpani
  delve2   37-52   the jig with everyone, fiddle and banjo in thirds
  door2    53-56   the doorway again, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 120
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1240)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, CRASH, RIDE = 36, 38, 42, 49, 51
#: VCSL Frame Drum: 61 the large head open, 62 muted, 64 the small head.
BODH_OPEN, BODH_MUTE, BODH_SMALL = 61, 62, 64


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
    return BAR * (n - 1)


FORM = [("door", 1, 5), ("delve", 5, 21), ("vault", 21, 29), ("tomb", 29, 37), ("delve2", 37, 53), ("door2", 53, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
DOOR_PROG = ["Am", "Am", "G", "Am"]
JIG_PROG = ["Am", "Am", "G", "Am", "Am", "D", "Em", "Am"]
STRAIN_PROG = ["C", "G", "Am", "Em", "F", "G", "Am", "E"]
TOMB_PROG = ["Am", "F", "Am", "E", "Am", "F", "Dm", "E"]
PROG = DOOR_PROG + JIG_PROG * 2 + STRAIN_PROG + TOMB_PROG + JIG_PROG * 2 + DOOR_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Am": ["A", "C", "E"], "G": ["G", "B", "D"], "F": ["F", "A", "C"], "C": ["C", "E", "G"],
         "Dm": ["D", "F", "A"], "E": ["E", "G#", "B"], "D": ["D", "F#", "A"], "Em": ["E", "G", "B"]}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


# ---- Tunes (quarter-note beats; a bar of 6/8 is three) -----------------------------------------------
#: The jig: it starts up the A minor chord, turns on G, and climbs out through the Dorian F#.
JIG = [
    [(0, 0.5, "A4"), (0.5, 0.5, "B4"), (1, 0.5, "C5"), (1.5, 1, "E5"), (2.5, 0.5, "C5")],
    [(0, 0.5, "B4"), (0.5, 0.5, "A4"), (1, 0.5, "G4"), (1.5, 1.5, "A4")],
    [(0, 0.5, "B4"), (0.5, 0.5, "D5"), (1, 0.5, "G5"), (1.5, 0.5, "F#5"), (2, 0.5, "E5"), (2.5, 0.5, "D5")],
    [(0, 1, "E5"), (1, 0.5, "C5"), (1.5, 1.5, "A4")],
    [(0, 0.5, "A4"), (0.5, 0.5, "B4"), (1, 0.5, "C5"), (1.5, 1, "E5"), (2.5, 0.5, "F#5")],
    [(0, 1, "A5"), (1, 0.5, "F#5"), (1.5, 1, "D5"), (2.5, 0.5, "F#5")],
    [(0, 0.5, "G5"), (0.5, 0.5, "F#5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 0.5, "B4"), (2.5, 0.5, "G4")],
    [(0, 1.5, "A4"), (2, 0.5, "C5"), (2.5, 0.5, "D5")],
]
#: The second strain, on the banjo: C, G, A minor, then F and the shiver of E major.
STRAIN = [
    [(0, 0.5, "E5"), (0.5, 0.5, "D5"), (1, 0.5, "C5"), (1.5, 1, "G4"), (2.5, 0.5, "C5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "B4"), (1, 0.5, "G4"), (1.5, 1.5, "D5")],
    [(0, 0.5, "C5"), (0.5, 0.5, "B4"), (1, 0.5, "A4"), (1.5, 1, "E5"), (2.5, 0.5, "D5")],
    [(0, 1.5, "B4"), (1.5, 0.5, "E5"), (2, 0.5, "D5"), (2.5, 0.5, "B4")],
    [(0, 0.5, "A4"), (0.5, 0.5, "C5"), (1, 0.5, "F5"), (1.5, 1, "E5"), (2.5, 0.5, "C5")],
    [(0, 0.5, "B4"), (0.5, 0.5, "D5"), (1, 0.5, "G5"), (1.5, 1, "F5"), (2.5, 0.5, "D5")],
    [(0, 0.5, "C5"), (0.5, 0.5, "E5"), (1, 0.5, "A5"), (1.5, 0.5, "G5"), (2, 0.5, "E5"), (2.5, 0.5, "C5")],
    [(0, 1, "B4"), (1, 0.5, "G#4"), (1.5, 1.5, "E4")],
]
for tune in (JIG, STRAIN):
    assert all(pos + dur <= 3 for bar in tune for pos, dur, _ in bar), "every note ends inside its bar"
#: The tomb: the jig's head, slow, on the cello; the fiddle holds a line above.
TOMB_CELLO = [[(0, 1.5, "A3"), (1.5, 1.5, "C4")], [(0, 1.5, "A3"), (1.5, 1.5, "F3")], [(0, 1.5, "E3"), (1.5, 1.5, "A3")],
              [(0, 3, "G#3")], [(0, 1.5, "A3"), (1.5, 1.5, "C4")], [(0, 1.5, "F4"), (1.5, 1.5, "C4")],
              [(0, 1.5, "D4"), (1.5, 1.5, "F4")], [(0, 1.5, "E4"), (1.5, 1.5, "B3")]]
TOMB_FIDDLE = [[(0, 3, "E5")], [(0, 3, "F5")], [(0, 3, "E5")], [(0, 3, "D5")],
               [(0, 3, "E5")], [(0, 3, "A5")], [(0, 3, "F5")], [(0, 1.5, "E5"), (1.5, 1.5, "G#5")]]

fiddle = Clip(0.003, 4, midi("G3"), midi("A6"))
banjo = Clip(0.003, 4, midi("C3"), midi("C6"))
cello = Clip(0.004, 4, midi("C2"), midi("A5"))
harp = Clip(0.003, 3, 28, 102)
bass = Clip(0.003, 3, midi("E1"), midi("D3"))
drone = Clip(0.0, 0, 45, 53)          # tagelharpa, held in the low register it sounds best in
drips = Clip(0.0, 6, midi("C5"), midi("C6"))
chime = Clip(0.0, 3, midi("C3"), midi("C6"))
timp = Clip(0.002, 3, midi("D2"), midi("A3"))
drum = Clip(0.004, 5, 60, 65)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10), harmony=False):
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            at = T(first_bar + k) + F(pos).limit_denominator(12)
            p = midi(name) + shift
            if harmony:
                p = next((q for q in (p - 3, p - 4, p - 5) if is_tone(q, chord)), p - 3)
            clip.note(at, F(dur).limit_denominator(12) * legato, p, vel + (8 if pos in (0, 1.5) else 0))


play(JIG, 5, fiddle, 92)
play(JIG, 13, fiddle, 96)
play(JIG, 13, banjo, 84, harmony=True)
play(STRAIN, 21, banjo, 96)
# The fiddle answers the banjo's held notes in the strain, a sixth above them.
for k, bar in enumerate(STRAIN):
    pos, dur, name = max(bar, key=lambda x: x[1])
    if dur >= 1:
        chord = PROG[21 + k - 1]
        top = next((q for q in (midi(name) + 8, midi(name) + 9) if is_tone(q, chord)), midi(name) + 12)
        fiddle.note(T(21 + k) + F(pos).limit_denominator(12), F(dur) * F(9, 10), top, 80)
play(TOMB_CELLO, 29, cello, 90, legato=F(19, 20))
play(TOMB_FIDDLE, 29, fiddle, 74, legato=F(19, 20))
play(JIG, 37, fiddle, 100)
play(JIG, 37, banjo, 88, harmony=True)
play(JIG, 45, fiddle, 102)
play(JIG, 45, banjo, 90, harmony=True)
play(JIG, 45, cello, 78, shift=-12)


def clear_of_tune(pitches: list[int], at: F, dur: F) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (fiddle, banjo) for t, d, ps, _ in clip.events if t < at + dur and at < t + d for p in ps}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


# ---- Harp: a 6/8 ostinato everywhere but the tomb, each note clipped at its bar's end --------------------
for n in range(1, END_BAR):
    if SECTION[n] == "tomb":
        continue
    chord, t = PROG[n - 1], T(n)
    low = tones(chord, "E2", "D3")[0]
    shape = [low, low + 7, low + 12, low + 12 + (3 if "m" in chord else 4), low + 12, low + 7]
    for i, pitch in enumerate(shape):
        if not is_tone(pitch, chord):
            continue
        at = t + F(i, 2)
        ring = min(F(1), t + BAR - at)
        if clear_of_tune([pitch], at, ring):
            harp.note(at, ring, pitch, 66 + (8 if i in (0, 3) else 0))

# ---- Bass: pizzicato, the root on the first dotted beat and the fifth on the second -----------------------
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    root = tones(chord, "E1", "D#2")[0]
    if SECTION[n] == "tomb":
        bass.note(t, F(3) * F(9, 10), root, 84)
        continue
    bass.note(t, F(1), root, 92)
    bass.note(t + F(3, 2), F(1), root + 7 if root + 7 <= midi("D3") else root, 80)

# ---- The doorway: the tagelharpa's low A, and drips of water, chord tones high up ---------------------------
for n in (1, 3, 53, 55):
    drone.note(T(n), BAR * 2 * F(19, 20), midi("A2"), 70)
for n in list(range(1, 5)) + list(range(53, 57)):
    chord = PROG[n - 1]
    high = tones(chord, "C5", "C6")
    for _ in range(rng.choice([1, 2])):
        at = T(n) + F(rng.choice(range(6)), 2)
        drips.note(at, F(1, 2), rng.choice(high), rng.randint(40, 56))

# ---- The tomb: the chime tolls, the timpani answers -------------------------------------------------------
for n in range(29, 37):
    chord, t = PROG[n - 1], T(n)
    if n % 2 == 1:
        chime.note(t, F(3), [midi("A3"), midi("E4")] if chord == "Am" else midi("A3"), 78)
    root = {"Am": "A2", "Dm": "D3", "F": "F2", "E": "E2"}[chord]
    timp.note(t, F(3, 2), midi(root), 84)
    timp.note(t + F(3, 2), F(1, 2), midi(root), 62)

# ---- The frame drum: a jig, the big head on each dotted beat, the muted head between -----------------------
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    if section == "tomb":
        drum.note(t, F(1, 2), BODH_OPEN, 80)
        continue
    loud = {"door": 72, "delve": 84, "vault": 86, "delve2": 92, "door2": 72}[section]
    for i in range(6):
        if i in (0, 3):
            drum.note(t + F(i, 2), F(1, 2), BODH_OPEN, loud)
        else:
            drum.note(t + F(i, 2), F(1, 2), BODH_MUTE if i != 5 else BODH_SMALL, loud - 24 + (6 if i == 2 else 0))



def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def sonatina(name: str) -> str:
    return ("instrument_backend: {kind: sfz, optional: false, sfz: '/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/"
            f"sso-4.0/Sonatina Symphonic Orchestra/Percussion/{name}.sfz'}}")


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"fiddle": 16.0, "banjo": 6.0, "cello": 8.0, "harp": 7.0, "bass": -4.0, "drone": 0.0, "drips": 7.0,
        "chime": 0.0, "timp": 0.0, "drum": 4.0}
ENERGY = {"door": 0.4, "delve": 0.75, "vault": 0.8, "tomb": 0.55, "delve2": 0.9, "door2": 0.4}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: hobford_barrow
title: The Barrow
description: >-
  The old king's barrow under the hills outside Hobford: the delvers' jig.
  A fiddle has the tune and a banjo answers and takes the second strain,
  over a frame drum driving the 6/8, a pizzicato bass and a harp; at the
  king's tomb the band drops to cello, chime and timpani, then the jig
  comes back with everyone. A Dorian, 120 quarter notes a minute.
  Generated by dev/compose_hobford_barrow.py: edit that, not this file.
notes:
  - 'The barrow chambers (intro_barrow and its votive, watch crypt, tally vault, wheelworks, reliquary, royal tomb; hall_barrow_king_tomb) play this cue.'
  - 'Form: door 1-4, delve 5-20, vault 21-28, tomb 29-36, delve2 37-52, door2 53-56; the doorway at the end leads into the doorway at the start.'
  - 'Every melody is original. The first version (a drone, a humming choir and a cello tune, 96 BPM in A minor) is scores/archive/hobford_barrow_v1.music.yaml.'
seed: 1240
timebase: {{ppq: 960}}
meter: 6/8
tempo: {BPM}
key: A dorian
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: fiddle, group: fiddle, program: violin, volume: 104, pan: 70, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: banjo, group: banjo, program: banjo, volume: 104, pan: 44, expression: 108, {sfz("folk.banjo")}}}
  - {{name: cello, group: cello, program: cello, volume: 106, pan: 56, expression: 108, {sfz("strings.cello")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 30, expression: 104, {sfz("folk.harp")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 106, pan: 62, expression: 108, {sfz("bass.meatbass_pizz")}}}
  - {{name: drone, group: drone, program: cello, volume: 100, pan: 64, expression: 100, {sfz("folk.bass_tagelharpa")}}}
  - {{name: drips, group: drips, program: glockenspiel, volume: 90, pan: 90, expression: 96, {sonatina("Glockenspiel")}}}
  - {{name: chime, group: chime, program: tubular_bells, volume: 96, pan: 70, expression: 100, {sonatina("Chimes")}}}
  - {{name: timp, group: timp, program: timpani, volume: 100, pan: 60, expression: 104, {sfz("vpo.timpani_hit")}}}
  - {{name: drum, group: drum, is_drum: true, volume: 104, pan: 58, expression: 106, {vcsl("Membranophones/Struck Membranophones/Frame Drum")}}}
parts:
{part("fiddle_part", "fiddle", fiddle)}
{part("banjo_part", "banjo", banjo)}
{part("cello_part", "cello", cello)}
{part("harp_part", "harp", harp)}
{part("bass_part", "bass", bass)}
{part("drone_part", "drone", drone)}
{part("drips_part", "drips", drips)}
{part("chime_part", "chime", chime)}
{part("timp_part", "timp", timp)}
{part("drum_part", "drum", drum)}
processing:
  groups:
{chain("fiddle", 180, 0.22, 1.8)}
{chain("banjo", 120, 0.16, 1.4)}
{chain("cello", 50, 0.26, 2.2)}
{chain("harp", 60, 0.24, 2.0)}
{chain("bass", 35, 0.1, 1.2)}
{chain("drone", 35, 0.3, 3.0)}
{chain("drips", 400, 0.6, 4.0)}
{chain("chime", 120, 0.5, 4.0)}
{chain("timp", 35, 0.3, 2.8)}
{chain("drum", 40, 0.16, 1.4)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -20.0, ratio: 2.0, attack_ms: 20.0, release_ms: 200.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.15}}
      - {{processor: limiter, target_peak_db: -3.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [drone, drum, bass, drips, harp, timp, chime]
    tune: [fiddle, banjo, cello]
  sections:
    - {{id: barrow, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 3 * 60 / BPM:.0f} s")
