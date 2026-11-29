"""The Barrow: the old king's barrow under the hills outside Hobford, in the
intro. Writes its MusicIR v3 score:

    python3 dev/compose_hobford_barrow.py scores/active/hobford_barrow.music.yaml

The barrow's chambers (the passage, the votive, the watch crypt, the tally
vault, the wheelworks, the reliquary, the royal tomb, and the practice copy
of the king's tomb) played vault_in_the_dark, a dark synth cue for a modern
secret that also serves the science mines and the evil crypts. The barrow is
rural low-magic fantasy: scavengers in an old king's grave, a counterweight
and a sluice, a crown key. So it gets a folk dungeon crawl, uneasy but
game for it, not a dirge: a tagelharpa holds an A pedal, a male choir hums,
a frame drum treads in 6/8, water drips on a glockenspiel; a low cello
carries the tune over a harp, a flute takes it up in the vault, and at the
king's tomb a chime tolls. Every melody is original.

96 quarter notes a minute, 6/8 (a bar is three quarter-note beats). A minor.
48 bars, 1:30. Bars 41-48 and 1-8 are one stretch of the pedal, the choir and
the drips, so the loop point sits inside it. The pedal sections use only
chords that hold an A (Am, Dm, F), so the drone never rubs.
  door      1-8    pedal, choir, drips, the tread
  delve     9-24   the cello tune over the harp
  vault    25-32   the flute takes it up
  tomb     33-40   the king's tomb: chime, timpani, the flute falling
  door2    41-48   pedal, choir, drips, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 96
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


FORM = [("door", 1, 9), ("delve", 9, 25), ("vault", 25, 33), ("tomb", 33, 41), ("door2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
PEDAL_PROG = ["Am", "Am", "Dm", "Am", "F", "Am", "Dm", "Am"]
DELVE_PROG = ["Am", "Am", "G", "Am", "F", "G", "Am", "Am", "Am", "C", "G", "Am", "F", "Dm", "E", "Am"]
VAULT_PROG = ["Am", "Am", "G", "Am", "F", "G", "E", "Am"]
TOMB_PROG = ["Am", "Dm", "Am", "F", "Am", "Dm", "F", "Am"]
PROG = PEDAL_PROG + DELVE_PROG + VAULT_PROG + TOMB_PROG + PEDAL_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Am": ["A", "C", "E"], "G": ["G", "B", "D"], "F": ["F", "A", "C"], "C": ["C", "E", "G"],
         "Dm": ["D", "F", "A"], "E": ["E", "G#", "B"]}
PEDAL = {"door", "tomb", "door2"}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


# ---- Tunes (quarter-note beats in a bar of three) ------------------------------------------------------
TUNE = [
    [(0, 1.5, "A3"), (1.5, 0.5, "C4"), (2, 0.5, "B3"), (2.5, 0.5, "A3")],
    [(0, 1, "E4"), (1, 0.5, "D4"), (1.5, 1.5, "C4")],
    [(0, 1, "B3"), (1, 0.5, "D4"), (1.5, 1.5, "G4")],
    [(0, 3, "E4")],
    [(0, 1, "F4"), (1, 0.5, "E4"), (1.5, 1.5, "C4")],
    [(0, 1, "D4"), (1, 0.5, "B3"), (1.5, 1.5, "G3")],
    [(0, 0.5, "A3"), (0.5, 0.5, "B3"), (1, 0.5, "C4"), (1.5, 1.5, "E4")],
    [(0, 2.5, "A3")],
    [(0, 1.5, "A4"), (1.5, 0.5, "G4"), (2, 1, "E4")],
    [(0, 1, "G4"), (1, 0.5, "E4"), (1.5, 1.5, "C4")],
    [(0, 0.5, "D4"), (0.5, 0.5, "G4"), (1, 0.5, "B4"), (1.5, 0.5, "A4"), (2, 1, "G4")],
    [(0, 3, "E4")],
    [(0, 1.5, "A4"), (1.5, 1.5, "F4")],
    [(0, 1, "D4"), (1, 0.5, "F4"), (1.5, 1.5, "A4")],
    [(0, 1.5, "G#4"), (1.5, 0.5, "B4"), (2, 0.5, "G#4"), (2.5, 0.5, "E4")],
    [(0, 2.5, "A4")],
]
VAULT_TUNE = [[(p, d, n) for p, d, n in bar] for bar in TUNE[:6]] + [TUNE[14], TUNE[15]]
VAULT_SHIFT = [12] * 6 + [0, 0]
TOMB_LINE = [[(0, 3, "E5")], [(0, 3, "F5")], [(0, 3, "E5")], [(0, 3, "C5")],
             [(0, 1.5, "A5"), (1.5, 1.5, "E5")], [(0, 3, "D5")], [(0, 3, "C5")], [(0, 2.5, "A4")]]

cello = Clip(0.004, 4, midi("C2"), midi("A5"))
flute = Clip(0.004, 3, midi("C4"), midi("C7"))
harp = Clip(0.003, 3, 28, 102)
choir = Clip(0.0, 2, midi("E2"), midi("E4"))
drone = Clip(0.0, 0, 45, 53)          # tagelharpa, held in the low register it sounds best in
drips = Clip(0.0, 6, midi("C5"), midi("C6"))
chime = Clip(0.0, 3, midi("C3"), midi("C6"))
timp = Clip(0.002, 3, midi("D2"), midi("A3"))
drum = Clip(0.004, 5, 60, 65)


def play(tune, first_bar: int, clip: Clip, vel: int, shifts=None, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        shift = shifts[k] if shifts else 0
        for pos, dur, name in bar:
            at = T(first_bar + k) + F(pos).limit_denominator(12)
            clip.note(at, F(dur).limit_denominator(12) * legato, midi(name) + shift, vel + (8 if pos in (0, 1.5) else 0))


play(TUNE, 9, cello, 88)
play(VAULT_TUNE, 25, flute, 84, VAULT_SHIFT)
play([[(p, d, n) for p, d, n in bar] for bar in TUNE[:6]] + [TUNE[14], TUNE[15]], 25, cello, 70,
     [-12 if midi(bar[0][2]) - 12 >= midi("C2") else 0 for bar in TUNE[:6]] + [-12, -12])
play(TOMB_LINE, 33, flute, 80, legato=F(19, 20))


def clear_of_tune(pitches: list[int], at: F, dur: F) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (cello, flute) for t, d, ps, _ in clip.events if t < at + dur and at < t + d
            for p in ps if clip is flute or p >= midi("G3")}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


# ---- Harp: a 6/8 ostinato in the delve and the vault, each note clipped at its bar's end -----------------
for n in range(9, 33):
    chord, t = PROG[n - 1], T(n)
    low = tones(chord, "E2", "D3")[0]
    shape = [low, low + 7, low + 12, low + 12 + (3 if "m" in chord else 4), low + 12, low + 7]
    for i, pitch in enumerate(shape):
        if not is_tone(pitch, chord):
            continue
        at = t + F(i, 2)
        ring = min(F(1), t + BAR - at)
        if clear_of_tune([pitch], at, ring):
            harp.note(at, ring, pitch, 70 + (8 if i in (0, 3) else 0))

# ---- Choir: a hummed chord each bar, clear of the tune ---------------------------------------------------
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    voicing = clear_of_tune(tones(chord, "E3", "D4")[:3], t, BAR)
    if voicing:
        choir.note(t, BAR * F(19, 20), voicing, 64 if SECTION[n] in PEDAL else 54)

# ---- The pedal: the tagelharpa's low A, two bars a bow --------------------------------------------------
for n in range(1, END_BAR, 2):
    if SECTION[n] in PEDAL:
        drone.note(T(n), BAR * 2 * F(19, 20), midi("A2"), 74)

# ---- Drips: a drop or two of water a bar in the pedal sections, chord tones high up -----------------------
for n in range(1, END_BAR):
    if SECTION[n] not in PEDAL or SECTION[n] == "tomb":
        continue
    chord = PROG[n - 1]
    high = tones(chord, "C5", "C6")
    for _ in range(rng.choice([1, 1, 2])):
        at = T(n) + F(rng.choice(range(6)), 2) + F(rng.choice([0, 1]), 4)
        drips.note(at, F(1, 2), rng.choice(high), rng.randint(40, 58))

# ---- The tomb: the chime tolls, the timpani answers ----------------------------------------------------
for n in range(33, 41):
    chord, t = PROG[n - 1], T(n)
    if n % 2 == 1:
        chime.note(t, F(3), [midi("A3"), midi("E4")] if chord == "Am" else midi("A3"), 78)
    root = {"Am": "A2", "Dm": "D3", "F": "F2"}[chord]
    timp.note(t, F(3, 2), midi(root), 84)
    timp.note(t + F(3, 2), F(1, 2), midi(root), 60)

# ---- The tread: a frame drum, a heartbeat at the door and a walk inside ----------------------------------
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    if section in ("door", "door2"):
        drum.note(t, F(1, 2), BODH_OPEN, 70)
        drum.note(t + F(1, 2), F(1, 2), BODH_MUTE, 46)
    else:
        drum.note(t, F(1, 2), BODH_OPEN, 86)
        drum.note(t + F(3, 2), F(1, 2), BODH_MUTE, 68)
        drum.note(t + F(5, 2), F(1, 2), BODH_SMALL, 52 if section != "tomb" else 40)

for clip in (cello, flute, harp, choir, drone, drips, chime, timp, drum):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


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
GAIN = {"cello": 6.0, "flute": 10.0, "harp": 6.0, "choir": 0.0, "drone": 0.0, "drips": 9.0, "chime": 0.0,
        "timp": 0.0, "drum": 2.0}
ENERGY = {"door": 0.3, "delve": 0.5, "vault": 0.55, "tomb": 0.6, "door2": 0.3}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.5, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: hobford_barrow
title: The Barrow
description: >-
  The old king's barrow under the hills outside Hobford: a folk dungeon
  crawl, uneasy but game for it. A tagelharpa holds an A pedal, a male
  choir hums, a frame drum treads in 6/8 and water drips on a glockenspiel;
  a low cello carries the tune over a harp, a flute takes it up in the
  vault, and at the king's tomb a chime tolls. A minor, 96 quarter notes a
  minute. Generated by dev/compose_hobford_barrow.py: edit that, not this
  file.
notes:
  - 'The barrow chambers (intro_barrow and its votive, watch crypt, tally vault, wheelworks, reliquary, royal tomb; hall_barrow_king_tomb) played vault_in_the_dark, which also serves the science mines and the evil crypts; this is their own cue.'
  - 'Form: door 1-8, delve 9-24, vault 25-32, tomb 33-40, door2 41-48; 41-48 and 1-8 are one stretch of the pedal. Pedal sections use only chords holding an A.'
  - 'Every melody is original.'
seed: 1240
timebase: {{ppq: 960}}
meter: 6/8
tempo: {BPM}
key: A minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: cello, group: cello, program: cello, volume: 106, pan: 52, expression: 108, {sfz("strings.cello")}}}
  - {{name: flute, group: flute, program: flute, volume: 100, pan: 76, expression: 104, {sfz("vpo.flute_solo_perf")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 40, expression: 104, {sfz("folk.harp")}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 92, pan: 64, expression: 96, {sfz("vpo.choir_male")}}}
  - {{name: drone, group: drone, program: cello, volume: 100, pan: 64, expression: 100, {sfz("folk.bass_tagelharpa")}}}
  - {{name: drips, group: drips, program: glockenspiel, volume: 90, pan: 90, expression: 96, {sonatina("Glockenspiel")}}}
  - {{name: chime, group: chime, program: tubular_bells, volume: 96, pan: 70, expression: 100, {sonatina("Chimes")}}}
  - {{name: timp, group: timp, program: timpani, volume: 100, pan: 60, expression: 104, {sfz("vpo.timpani_hit")}}}
  - {{name: drum, group: drum, is_drum: true, volume: 104, pan: 58, expression: 106, {vcsl("Membranophones/Struck Membranophones/Frame Drum")}}}
parts:
{part("cello_part", "cello", cello)}
{part("flute_part", "flute", flute)}
{part("harp_part", "harp", harp)}
{part("choir_part", "choir", choir)}
{part("drone_part", "drone", drone)}
{part("drips_part", "drips", drips)}
{part("chime_part", "chime", chime)}
{part("timp_part", "timp", timp)}
{part("drum_part", "drum", drum)}
processing:
  groups:
{chain("cello", 50, 0.3, 2.6)}
{chain("flute", 200, 0.36, 3.0)}
{chain("harp", 60, 0.3, 2.6)}
{chain("choir", 80, 0.45, 3.4)}
{chain("drone", 35, 0.3, 3.0)}
{chain("drips", 400, 0.6, 4.0)}
{chain("chime", 120, 0.5, 4.0)}
{chain("timp", 35, 0.3, 2.8)}
{chain("drum", 40, 0.25, 2.0)}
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
    bed: [drone, choir, drum, drips, harp, timp, chime]
    tune: [cello, flute]
  sections:
    - {{id: barrow, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 3 * 60 / BPM:.0f} s")
