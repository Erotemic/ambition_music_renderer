"""Terms and Conditions: the Authority's compliance lounge. Writes its MusicIR
v3 score:

    python3 dev/compose_terms_and_conditions.py scores/active/terms_and_conditions.music.yaml

A lounge where you sign things: noir in 5/4, every bar 3+2. The first
version (scores/archive/terms_and_conditions_v1.music.yaml, a General MIDI
score) was a satirical clavinet lounge; Jon (4.9): "Has the llmy melody and
sour notes, could turn it into a good forboding song." So: foreboding, and
a new tune. The tune is a clause: a repeated note, the half step above it,
and a fall, always starting a beat late, like a voice reading terms you
did not ask for; its sigh is the flat sixth falling to the fifth. Under it
a pizzicato bass walks the 3+2, a piano stabs the accents, the strings
creep down a chromatic line inside D minor (D, C#, C, B), a vibraphone
doubles the clauses, and a Harmon-muted trumpet reads them aloud. The fine
print, in the middle, is the same clause in G minor on a low clarinet,
with the Neapolitan Eb before the dominant.

112 BPM, 5/4 (3+2). D minor. 28 bars, 1:15; the whole file loops.
  intro       1-4    bass ostinato, rim, the strings' creeping line
  clause      5-12   the clause on the trumpet; the vibes join its repeat
  fine_print 13-20   G minor, the clause on a low clarinet, Eb before A
  clause2    21-28   the clause, everyone, the timpani under the sigh
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 112
BEATS = 5
OUT = Path(sys.argv[1])
rng = random.Random(2026062033)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "A#": 10, "Bb": 10, "B": 11}
KICK, STICK, SNARE, HAT, PEDAL_HAT, RIDE, CRASH = 36, 37, 38, 42, 44, 51, 49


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
        self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return F(BEATS * (n - 1))


FORM = [("intro", 1, 5), ("clause", 5, 13), ("fine_print", 13, 21), ("clause2", 21, 29)]
END_BAR = 29
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
#: D minor with the strings' line creeping down inside it, then the turn to the dominant.
CLAUSE_CH = ["Dm", "Dm/C#", "Dm/C", "Dm/B", "Bbmaj7", "Gm", "Eb", "A"]
FINE_CH = ["Gm", "Gm/F#", "Gm/F", "Gm/E", "Ebmaj7", "Cm", "Eb", "A"]
HARMONY = {"intro": ["Dm", "Dm/C#", "Dm/C", "Dm/B"], "clause": CLAUSE_CH, "fine_print": FINE_CH,
           "clause2": CLAUSE_CH}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
#: Each chord: its tones for the piano and strings, and the creeping line's note.
CHORD = {
    "Dm": (["D", "F", "A"], "D"), "Dm/C#": (["D", "F", "A"], "C#"), "Dm/C": (["D", "F", "A"], "C"),
    "Dm/B": (["D", "F", "A"], "B"), "Bbmaj7": (["Bb", "D", "F", "A"], "Bb"), "Gm": (["G", "Bb", "D"], "G"),
    "Eb": (["Eb", "G", "Bb"], "Eb"), "A": (["A", "C#", "E"], "A"), "Gm/F#": (["G", "Bb", "D"], "F#"),
    "Gm/F": (["G", "Bb", "D"], "F"), "Gm/E": (["G", "Bb", "D"], "E"), "Ebmaj7": (["Eb", "G", "Bb", "D"], "Eb"),
    "Cm": (["C", "Eb", "G"], "C"),
}

# ---- The clause: (beat, length, note), always entering a beat late -------------------------------
CLAUSE = [
    [(1, F(1, 2), "A4"), (F(3, 2), F(1, 2), "A4"), (2, 1, "Bb4"), (3, 2, "A4")],
    [(1, F(1, 2), "G4"), (F(3, 2), F(1, 2), "F4"), (2, 1, "E4"), (3, 2, "F4")],
    [(1, F(1, 2), "A4"), (F(3, 2), F(1, 2), "A4"), (2, 1, "Bb4"), (3, 1, "A4"), (4, 1, "G4")],
    [(1, F(1, 2), "F4"), (F(3, 2), F(1, 2), "E4"), (2, 3, "D4")],
    [(1, F(1, 2), "D5"), (F(3, 2), F(1, 2), "D5"), (2, 1, "Eb5"), (3, 2, "D5")],
    [(1, F(1, 2), "Bb4"), (F(3, 2), F(1, 2), "A4"), (2, 1, "G4"), (3, 2, "D4")],
    [(1, F(1, 2), "G4"), (F(3, 2), F(1, 2), "G4"), (2, 1, "Ab4"), (3, 2, "G4")],
    [(1, F(1, 2), "E4"), (F(3, 2), F(1, 2), "F4"), (2, 1, "G4"), (3, 2, "C#4")],
]


def transpose(bar, semis: int):
    out = []
    for beat, length, name in bar:
        out.append((beat, length, midi(name) + semis))
    return out


trumpet = Clip(0.004, 3, midi("E3"), midi("C6"))
clarinet = Clip(0.004, 3, midi("D3"), midi("C6"))
vibes = Clip(0.0, 3, midi("F3"), midi("F6"))
piano = Clip(0.003, 3, midi("A0"), midi("C7"))
strings = Clip(0.004, 2, midi("C2"), midi("C6"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
timp = Clip(0.002, 3, midi("D2"), midi("A3"))
kit = Clip(0.003, 4, 35, 59)


def pc(name: str) -> int:
    return NOTE[name]


def at_or_above(name: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == pc(name))


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("clause", "clause2"):
        for k, bar in enumerate(CLAUSE):
            n = a + k
            for beat, length, note in bar:
                key = midi(note)
                trumpet.note(T(n) + beat, length * F(9, 10), key, (86 if name == "clause" else 94) + (6 if length >= 2 else 0))
                if name == "clause2" or k >= 4:
                    vibes.note(T(n) + beat, min(length, F(3, 2)), key + 12, 64)
    if name == "fine_print":
        # The fine print: the clause a fifth down (G minor) on a low clarinet; the Neapolitan bar keeps
        # its own notes, and the last bar turns to A.
        for k, bar in enumerate(CLAUSE):
            n = a + k
            notes = transpose(bar, -7) if k < 6 else [(be, le, midi(no)) for be, le, no in bar]
            for beat, length, key in notes:
                clarinet.note(T(n) + beat, length * F(19, 20), key, 84 + (6 if length >= 2 else 0))

# ---- The band --------------------------------------------------------------------------------------
#: The bass's 3+2: the root long, a pickup to the fifth, the line's note on the 2.
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    tones, line = CHORD[chord]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    root = at_or_above(tones[0], "E1")
    if root < midi("A1"):
        root += 12
    fifth = root + 7
    lowline = at_or_above(line, "E1")
    if lowline < midi("A1"):
        lowline += 12
    bass_root = lowline if "/" in chord else root
    # The pickup is the next chord tone up from the bass note: over a slash bass, a tone of the chord,
    # never a fifth above the line.
    pickup = fifth if "/" not in chord else next(p for p in range(bass_root + 3, bass_root + 10)
                                                    if p % 12 in {pc(x) for x in tones})
    top = bass_root + 12 if bass_root + 12 <= midi("G3") else bass_root
    for beat, length, key, vel in ((0, F(3, 2), bass_root, 98), (F(3, 2), F(1, 2), pickup, 80), (2, F(1, 2), bass_root, 84),
                                   (3, 1, top, 92), (4, F(1, 2), pickup, 80)):
        bass.note(t + beat, length * F(9, 10), key, vel)
    # The strings: a low held chord with the creeping line on top of the low voice.
    voicing = sorted({at_or_above(x, "F3") for x in tones} | {at_or_above(line, "A2")})  # the line under the chord
    strings.note(t, F(49, 10), voicing, 56 if section == "intro" else 62 if section != "clause2" else 68)
    # The piano: stabs on the 3+2's accents, low and dry.
    if section != "intro":
        stab = sorted(at_or_above(x, "F3") for x in tones)
        piano.note(t, F(3, 4), [bass_root + 12] + stab, 78)
        piano.note(t + 3, F(1, 2), stab, 70)
        if section == "clause2" and k % 2 == 1:
            piano.note(t + F(9, 2), F(1, 3), stab, 64)
    # The kit: kick on the 3 and the 2, the rim on beat three and five, the ride swinging eighths.
    kit.note(t, F(1, 2), KICK, 96)
    kit.note(t + 3, F(1, 2), KICK, 88)
    for beat in (2, 4):
        kit.note(t + beat, F(1, 2), STICK if section != "clause2" else SNARE, 84 if section != "clause2" else 80)
    if section != "intro":
        for i in range(10):
            swing = F(2, 3) if i % 2 == 1 else 0
            kit.note(t + i // 2 + swing, F(1, 4), RIDE, 64 if i % 2 == 0 else 48)
    else:
        for beat in range(5):
            kit.note(t + beat, F(1, 4), PEDAL_HAT, 50)
    if k == 0 and section != "intro":
        kit.note(t, F(2), CRASH, 80)
    # The timpani: the sigh's floor, in the last clause.
    if section == "clause2" and k in (0, 4, 7):
        timp.note(t, F(2), at_or_above(tones[0], "D2"), 96)

for clip in (trumpet, clarinet, vibes, piano, strings, bass, timp, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"trumpet": 21.0, "clarinet": 11.0, "vibes": 0.0, "piano": 3.0, "strings": 0.0, "bass": -4.0, "timp": 0.0,
        "kit": 2.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"intro": 0.45, "clause": 0.6, "fine_print": 0.55, "clause2": 0.75}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: terms_and_conditions
title: Terms and Conditions
description: >-
  The Authority's compliance lounge: noir in 5/4 (3+2), D minor, 112 BPM. A
  clause of a tune, a repeated note, the half step above and a fall, read by
  a Harmon-muted trumpet a beat late; a pizzicato bass walking the 3+2,
  piano stabs, strings creeping down D C# C B, a vibraphone, and the fine
  print in G minor on a low clarinet with the Neapolitan Eb before the
  dominant. Generated by dev/compose_terms_and_conditions.py: edit that, not
  this file.
notes:
  - 'Form: intro 1-4, clause 5-12, fine_print 13-20, clause2 21-28; the whole file loops.'
  - 'Every melody is original.'
seed: 2026062033
timebase: {{ppq: 960}}
meter: 5/4
tempo: {BPM}
key: D minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: trumpet, group: trumpet, program: muted_trumpet, volume: 104, pan: 58, expression: 108, {glob("**/VSCO-2-CE-SFZ/TrumpetHarmonMuteSus.sfz")}}}
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 50, expression: 108, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 96, pan: 84, expression: 100, {glob("**/Virtual-Playing-Orchestra3/Percussion/vibraphone-auto-damp.sfz")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 40, expression: 104, {sfz("freepats.salamander_grand")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 64, expression: 104, {sfz("vpo.strings")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 112, pan: 60, expression: 112, {sfz("bass.meatbass_pizz")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 104, {sfz("vpo.timpani_hit")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 108, {sfz("drums.muldjord")}}}
parts:
{part("trumpet_part", "trumpet", trumpet)}
{part("clarinet_part", "clarinet", clarinet)}
{part("vibes_part", "vibes", vibes)}
{part("piano_part", "piano", piano)}
{part("strings_part", "strings", strings)}
{part("bass_part", "bass", bass)}
{part("timp_part", "timp", timp)}
{part("kit_part", "kit", kit)}
processing:
  groups:
    trumpet:
      chain:
        - {{processor: highpass, cutoff_hz: 250}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 1100, q: 0.8, db: 2.0}}
            - {{type: peak, hz: 2700, q: 0.5, db: -10.0}}
            - {{type: peak, hz: 5200, q: 1.0, db: -4.0}}
        - {{processor: lowpass, cutoff_hz: 4200}}
        - {{processor: reverb, wet: 0.24, decay_seconds: 2.2}}
        - {{processor: gain, gain_db: {GAIN["trumpet"]}}}
        - {{processor: balance, position: 0.1}}
{chain("clarinet", 120, 0.22, 2.2, 6000, -0.1)}
{chain("vibes", 200, 0.3, 2.6, 7000, 0.4)}
{chain("piano", 60, 0.18, 1.8, 6000, -0.3)}
{chain("strings", 50, 0.3, 2.8, 5500)}
{chain("bass", 35, 0.1, 1.4, 3500)}
{chain("timp", 35, 0.3, 2.6)}
{chain("kit", 30, 0.16, 1.6, 10000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, strings, bass, timp, kit]
    tune: [trumpet, clarinet, vibes]
  sections:
    - {{id: lounge, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
