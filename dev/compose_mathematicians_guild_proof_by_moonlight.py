"""Proof by Moonlight: the Mathematicians Guild, proving a tune by induction. Writes its MusicIR v3 score:

    python3 dev/compose_mathematicians_guild_proof_by_moonlight.py scores/active/mathematicians_guild_proof_by_moonlight.music.yaml

The first version (scores/archive/mathematicians_guild_proof_by_moonlight_v1.music.yaml,
a General MIDI loop) was 5/4 chamber music; Jon gave it 4.4. This one keeps
the 5/4 and makes the proof literal: a cool-jazz quartet (clarinet, vibes,
piano, upright bass, ride) in F major, a dotted swing at 168.

The theorem is an eight-note tune whose first five notes fill one 5/4 bar
and end on Bb, a question. Base case: the clarinet states those five. Each
inductive step states the theorem again with one more note (A, then G),
and the vibes check the work: the same notes at double speed, twice, so the
check fills one more beat each round. The fourth round adds the last note,
F, the harmony lands home and the check fills its two bars exactly. The
lemma turns the theorem over: the vibes play it inverted (rising), the
clarinet plays it backwards, then both at once. The clarinet works the
problem out over the changes, then the theorem in octaves, a stop, and a
single woodblock: the tombstone, QED. A corollary vamp carries back to bar 1.

5/4, quarter = 168. F major. 44 bars, about 79 s.
  intro       1-4    piano and bass, the ride from bar 3
  induction   5-20   four rounds of four bars: statement (2) and check (2)
  lemma      21-28   inversion, retrograde, both, a trade
  working    29-36   the clarinet solo
  qed        37-40   the theorem in octaves, the stop, the woodblock, a walk-up
  corollary  41-44   the vamp, the vibes' base case once more
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 168
BEATS = 5
OUT = Path(sys.argv[1])
rng = random.Random(2026120515)
E = F(1, 2)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, STICK, RIDE, BELL, HAT, CRASH = 36, 37, 51, 53, 42, 49
WOOD = 60


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def sw(at: F) -> F:
    """Swing: an offbeat eighth lands two thirds of the way through its beat."""
    at = F(at)
    whole = at.numerator // at.denominator
    return whole + F(2, 3) if at - whole == E else at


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


FORM = [("intro", 1, 5), ("induction", 5, 21), ("lemma", 21, 29), ("working", 29, 37), ("qed", 37, 41),
        ("corollary", 41, 45)]
END_BAR = 45
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
VAMP = ["F6", "Bbmaj7", "F6", "C7"]
OPEN_ROUND = ["Bbmaj7", "C7", "Bbmaj7", "C7"]
LAST_ROUND = ["Bbmaj7", "F6", "Bbmaj7", "F6"]
HARMONY = {"intro": VAMP, "induction": OPEN_ROUND * 3 + LAST_ROUND,
           "lemma": ["C7", "Am7", "Dm7", "Bbmaj7", "Gm7", "C7", "Bbmaj7", "C7"],
           "working": ["F6", "Bbmaj7", "Am7", "D7", "Gm7", "C7", "F6", "C7"],
           "qed": ["Bbmaj7", "F6", "F6", "C7"], "corollary": VAMP}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"F6": ("F", "A", "C", "D"), "Bbmaj7": ("Bb", "D", "F", "A"), "C7": ("C", "E", "G", "Bb"),
         "Am7": ("A", "C", "E", "G"), "Dm7": ("D", "F", "A", "C"), "Gm7": ("G", "Bb", "D", "F"),
         "D7": ("D", "F#", "A", "C")}
F_MAJOR = {NOTE[x] for x in ("F", "G", "A", "Bb", "C", "D", "E")}
SCALE = {c: F_MAJOR for c in CHORD} | {"D7": {NOTE[x] for x in ("D", "E", "F#", "G", "A", "Bb", "C")}}

#: The theorem: (beat offset over two bars, beats, note). Its first five notes fill one bar.
THEOREM = [(0, 1, "C5"), (1, E, "F5"), (F(3, 2), E, "E5"), (2, 1, "D5"), (3, 2, "Bb4"), (5, 1, "A4"), (6, 1, "G4"),
           (7, 3, "F4")]
LADDER = [midi(f"{p}{o}") for o in (3, 4, 5, 6) for p in ("C", "D", "E", "F", "G", "A", "Bb")]
LADDER.sort()


def invert(name: str) -> int:
    """The diatonic mirror of a note around C5."""
    axis = LADDER.index(midi("C5"))
    return LADDER[2 * axis - LADDER.index(midi(name))]


INVERSION = [(at, length, invert(name)) for at, length, name in THEOREM]
RETROGRADE = []
_at = F(0)
for _, length, name in reversed(THEOREM):
    RETROGRADE.append((_at, length, midi(name)))
    _at += length

clarinet = Clip(0.004, 4, midi("D3"), midi("A6"))
vibes = Clip(0.002, 4, midi("F3"), midi("F6"))
piano = Clip(0.004, 5, midi("C2"), midi("C6"))
bass = Clip(0.003, 4, midi("E1"), midi("G3"))
kit = Clip(0.003, 6, 36, 57)
wood = Clip(0.0, 0, 60, 62)

SUNG: dict[int, set[int]] = {}


def play(clip: Clip, a: int, notes, vel: int, shift: int = 0, legato=F(9, 10), swing=True, mark=True):
    """Put a tune (offsets in beats from the downbeat of bar a) on a clip, marking the long notes."""
    for at, length, pitch in notes:
        key = (pitch if isinstance(pitch, int) else midi(pitch)) + shift
        onset = sw(at) if swing else F(at)
        accent = 8 if F(at) % BEATS in (0, 3) else 0
        clip.note(T(a) + onset, F(length) * legato, key, vel + accent)
        if mark and length >= 1:
            for b in range(int(F(at) // BEATS), int((F(at) + length - F(1, 100)) // BEATS) + 1):
                SUNG.setdefault(a + b, set()).add(key)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


# ---- The tunes -------------------------------------------------------------------------------------
a0 = START["induction"]
for r in range(1, 5):
    a = a0 + 4 * (r - 1)
    stated = THEOREM[:4 + r]
    if r < 4:  # an unproven step holds its last note, a little puzzled
        at, length, name = stated[-1]
        stated = stated[:-1] + [(at, max(length, 2), name)]
    play(clarinet, a, stated, 90 + 2 * r)
    total = THEOREM[3 + r][0] + THEOREM[3 + r][1]
    quick = [(at / 2, length / 2, midi(name) + 12) for at, length, name in THEOREM[:4 + r]]
    check = quick + [(at + total / 2, length, p) for at, length, p in quick]
    play(vibes, a + 2, check, 78 + 2 * r, swing=False, legato=F(1), mark=False)

a = START["lemma"]
play(vibes, a, INVERSION, 86, legato=F(1))
play(clarinet, a + 2, RETROGRADE, 90)
play(vibes, a + 4, INVERSION, 82, legato=F(1))
play(clarinet, a + 4, RETROGRADE, 88)
play(vibes, a + 6, INVERSION[:5], 84, legato=F(1))
play(clarinet, a + 6, [(at, length, p) for at, length, p in RETROGRADE if at >= 5], 90)

a = START["qed"]
play(clarinet, a, THEOREM, 100)
play(vibes, a, THEOREM, 88, shift=12, legato=F(1), mark=False)
play(vibes, START["corollary"] + 1, THEOREM[:5], 74, shift=12, legato=F(1), mark=False)

# The working: swung eighths and quarters over the chord scales, chord tones on beats 1 and 4.
RHYTHMS = [
    [0, E, 1, F(3, 2), 2, F(5, 2), 3, 4],
    [0, 1, F(3, 2), 2, 3, F(7, 2), 4, F(9, 2)],
    [E, 1, F(3, 2), 2, F(5, 2), 3, F(7, 2)],
    [0, E, 1, 2, F(5, 2), 3, F(7, 2), 4, F(9, 2)],
]
lo, hi = midi("F4"), midi("C6")
pitch, direction = midi("A4"), 1
for k in range(8):
    n = START["working"] + k
    chord = PROG[n - 1]
    scale = [p for p in range(lo, hi + 1) if p % 12 in SCALE[chord]]
    chordal = tones(chord, lo, hi)
    onsets = RHYTHMS[k % 4] if k != 7 else [0, E, 1, F(3, 2), 2, 3]
    for i, at in enumerate(onsets):
        if at in (0, 3):
            pitch = min(chordal, key=lambda p: (abs(p - pitch - direction * 2), p))
        else:
            options = [p for p in scale if 0 < (p - pitch) * direction <= 2] or [p for p in scale if 0 < (pitch - p) * direction <= 2]
            if not options:
                direction = -direction
                continue
            pitch = options[0] if direction > 0 else options[-1]
        if pitch >= hi - 2:
            direction = -1
        elif pitch <= lo + 2:
            direction = 1
        elif rng.random() < 0.18:
            direction = -direction
        nxt = onsets[i + 1] if i + 1 < len(onsets) else F(BEATS)
        clarinet.note(T(n) + sw(at), (sw(nxt) - sw(at)) * F(9, 10), pitch, 88 + (8 if at in (0, 3) else 0))
    if k == 7:  # the last bar of the working lands on the fifth and lets it hang
        clarinet.note(T(n) + 4, F(9, 10), midi("C5"), 92)

# ---- The rhythm section ----------------------------------------------------------------------------
COMPS = [[(0, F(7, 5)), (3, F(6, 5))],
         [(0, F(3, 5)), (F(3, 2), 1), (3, F(3, 5)), (F(9, 2), F(3, 10))],
         [(E, 1), (3, F(7, 5))],
         [(0, F(6, 5)), (F(5, 2), F(1, 2)), (4, F(4, 5))]]
STOP = START["qed"] + 2
WALK_UP = START["qed"] + 3

for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    nxt = PROG[n % (END_BAR - 1)]
    # Piano: rootless voicings below the tune, swung 3+2 comping.
    voicing = [p for p in tones(chord, midi("D3"), midi("C5")) if p % 12 != NOTE[CHORD[chord][0]]][:4]
    voicing = clear(voicing, n) or voicing[:2]
    if n == STOP:
        piano.note(t, F(4, 5), clear(tones(chord, midi("C3"), midi("A4")), n), 92)
        bass.note(t, F(4, 5), midi("F2"), 100)
        kit.note(t, F(1), CRASH, 104)
        kit.note(t, F(1), KICK, 96)
        wood.note(t + 3, F(1), WOOD, 120)
        continue
    if n == WALK_UP:
        for i, name in enumerate(("C2", "D2", "E2", "G2", "E2")):
            bass.note(t + i, F(9, 10), midi(name), 92 + 2 * i)
        for beat in (2, 3, 4):
            kit.note(t + beat, F(1, 2), RIDE, 64 + 4 * beat)
        piano.note(t + 4, F(9, 10), voicing, 74)
        continue
    for beat, length in COMPS[(n * 3 + k) % 4]:
        piano.note(t + sw(beat), length, voicing, 70 if section in ("intro", "corollary") else 76)
    # Bass: a walking line, the root on one, a chord tone nearest the next root on five.
    ladder = tones(chord, midi("G1"), midi("D3"))
    root = next(p for p in ladder if p % 12 == NOTE[CHORD[chord][0]])
    i = ladder.index(root)
    step = 1 if i + 3 < len(ladder) and (n % 2 or i < 2) else -1
    line = [root] + [ladder[max(0, min(len(ladder) - 1, i + step * j))] for j in (1, 2, 3)]
    target = next(p for p in tones(nxt, midi("G1"), midi("D3")) if p % 12 == NOTE[CHORD[nxt][0]])
    last = min((p for p in ladder if p % 12 != target % 12), key=lambda p: abs(p - target))
    for j, p in enumerate(line + [last]):
        bass.note(t + j, F(9, 10), p, 96 if j in (0, 3) else 86)
    # Drums: the ride's spang-a-lang in five, the hat on two and four, the stick on four; more each round.
    if section == "intro" and k < 2:
        continue
    lift = (k // 4 + 1) if section == "induction" else {"lemma": 2, "working": 4, "qed": 4, "corollary": 1, "intro": 1}[section]
    for beat in range(5):
        kit.note(t + beat, F(1, 2), RIDE, 78 if beat in (0, 3) else 70)
    for beat in (1, 4):
        kit.note(t + beat + F(2, 3), F(1, 3), RIDE, 60)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 4), HAT, 66)
    if lift >= 2:
        kit.note(t + 3, F(1, 4), STICK, 80)
    if lift >= 3:
        kit.note(t, F(1, 4), KICK, 64)
        kit.note(t + 3, F(1, 4), KICK, 58)
    if lift >= 4 and k % 2 == 1:
        kit.note(t + F(4) + F(2, 3), F(1, 3), STICK, 72)
    if k == 0 and section in ("induction", "lemma", "working", "qed"):
        kit.note(t, F(1), CRASH, 88)

ALL = {"clarinet": clarinet, "vibes": vibes, "piano": piano, "bass": bass, "kit": kit, "wood": wood}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


VIBES = glob("**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz")
WOODBLOCK = glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Woodblock.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"clarinet": 20.0, "vibes": 2.0, "piano": 5.0, "bass": 3.0, "kit": 7.0, "wood": 9.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"intro": 0.4, "induction": 0.65, "lemma": 0.7, "working": 0.8, "qed": 0.85, "corollary": 0.45}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: mathematicians_guild_proof_by_moonlight
title: Proof by Moonlight
description: >-
  The Mathematicians Guild proves a tune by induction: a 5/4 cool-jazz
  quartet (clarinet, vibraphone, piano, upright bass, ride) in F major at
  168. The clarinet states a theorem that grows by one note each round
  while the vibes check it at double speed; a lemma plays it inverted and
  backwards; the clarinet works it out; a stop and a woodblock close the
  proof. Generated by dev/compose_mathematicians_guild_proof_by_moonlight.py:
  edit that, not this file.
notes:
  - 'Form: intro 1-4, induction 5-20, lemma 21-28, working 29-36, qed 37-40, corollary 41-44; the whole file loops.'
  - 'Every melody is original.'
seed: 2026120515
timebase: {{ppq: 960}}
meter: 5/4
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
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 72, expression: 108, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 40, expression: 104, {VIBES}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 56, expression: 104, {sfz("piano.acoustic")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 62, expression: 110, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 100, {sfz("drums.muldjord")}}}
  - {{name: wood, group: wood, is_drum: true, volume: 110, pan: 64, expression: 110, {WOODBLOCK}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("clarinet", 150, 0.2, 1.8, 7000, 0.25)}
{chain("vibes", 200, 0.24, 2.0, 9000, -0.35)}
{chain("piano", 90, 0.18, 1.6, 8000, -0.1)}
{chain("bass", 35, 0.06, 1.0, 3000, 0.05)}
{chain("kit", 30, 0.14, 1.3, 11000, 0.0)}
{chain("wood", 300, 0.2, 1.6, 10000, 0.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: 2.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.3, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, bass, kit]
    tune: [clarinet, vibes, wood]
  sections:
    - {{id: proof, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
