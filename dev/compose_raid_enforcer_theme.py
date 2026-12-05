"""Black Pennant March: the Raid Enforcer's theme. Writes its MusicIR v3 score:

    python3 dev/compose_raid_enforcer_theme.py scores/active/raid_enforcer_theme.music.yaml

An invented villain march, cold and coercive rather than triumphant. The
first version (scores/archive/raid_enforcer_theme_v1.music.yaml, a General
MIDI score) had the material: a hook that leans on the flat second and the
flat fifth (D Eb A Ab F Eb D C#), a barked order call that circles a note
by half steps, a string counter that cuts down an octave, and a harmony
of Dm against Eb, C#dim, Fm and A7. Jon (5.7): "There's something very
good here. The locrian works well. Needs major polish." It was one 32-bar
loop with every layer on at once, and its five-beat hook spilled its C#
onto the next bar's Eb. Here the hook is one bar, answered by the brass
in the bars between; the order call and the knives get a phrase of their
own; and the march has a form, a field snare, a bass drum, timpani, and a
palm-muted guitar under the brass from the second phrase on.

104 BPM, 4/4. D, Phrygian and Locrian colours over a minor march. 44 bars,
1:42; the whole file loops (the last bar's held D hands to the snare).
  intro     1-4    snare, bass drum, tuba, the bell
  march    5-12    the hook in the trombones and horns, string ostinato
  orders  13-20    the order call in the horns, the knives in the violins
  march2  21-28    the march tutti: choir, timpani, guitar
  break   29-36    the knives over snare and tuba; a roll builds
  march3  37-44    the march, all of it
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 104
OUT = Path(sys.argv[1])
rng = random.Random(2026051601)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "Fb": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
        "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
SNARE = 62  # orchestra.snare_march sounds on D4
BASS_DRUM = 60  # VCSL Bass Drum 1 maps every hit to key 60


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
    return F(4 * (n - 1))


FORM = [("intro", 1, 5), ("march", 5, 13), ("orders", 13, 21), ("march2", 21, 29), ("break", 29, 37),
        ("march3", 37, 45)]
END_BAR = 45
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
PH_A = ["Dm", "Eb", "Dm", "C#dim", "Dm", "Bb", "A7", "Dm"]
PH_B = ["Gm", "Dm/A", "Eb", "A7", "Dm", "Fm", "Ebdim", "A7"]
BREAK = ["Dm", "Fm", "Eb", "C#dim", "Dm", "Bb", "Gm", "A7"]
HARMONY = {"intro": ["Dm", "Eb", "Dm", "C#dim"], "march": PH_A, "orders": PH_B, "march2": PH_A, "break": BREAK,
           "march3": PH_A}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
#: Root, third and fifth of each chord; Dm/A keeps D as its root and puts A in the bass.
CHORD = {"Dm": ("D", "F", "A"), "Eb": ("Eb", "G", "Bb"), "C#dim": ("C#", "E", "G"), "Bb": ("Bb", "D", "F"),
         "A7": ("A", "C#", "E"), "Gm": ("G", "Bb", "D"), "Dm/A": ("D", "F", "A"), "Fm": ("F", "Ab", "C"),
         "Ebdim": ("Eb", "Gb", "A")}
BASS_NOTE = {"Dm/A": "A"}

# ---- The tunes: (beat, length, note) per bar -------------------------------------------------------
#: The hook, one bar: up a half step, a leap to the fifth, down through the flat fifth, the leading tone.
HOOK = [(0, F(1, 2), "D3"), (F(1, 2), F(1, 2), "Eb3"), (1, F(3, 4), "A3"), (F(7, 4), F(1, 4), "Ab3"),
        (2, F(1, 2), "F3"), (F(5, 2), F(1, 2), "Eb3"), (3, F(1, 2), "D3"), (F(7, 2), F(1, 2), "C#3")]
#: The march phrase: the hook on the Dm bars, the brass answering on the others.
MARCH = [
    HOOK,
    [(0, F(3, 2), "Eb3"), (F(3, 2), F(1, 2), "D3"), (2, 1, "Bb2"), (3, 1, "G2")],
    HOOK,
    [(0, F(3, 2), "C#3"), (F(3, 2), F(1, 2), "E3"), (2, 1, "G3"), (3, 1, "Bb3")],
    HOOK,
    [(0, F(3, 2), "D3"), (F(3, 2), F(1, 2), "F3"), (2, 2, "Bb3")],
    [(0, 1, "A3"), (1, F(1, 2), "G3"), (F(3, 2), F(1, 2), "E3"), (2, 1, "C#3"), (3, 1, "E3")],
    [(0, 3, "D3")],
]
#: The order call: a note circled by half steps, barked on the odd bars of the orders phrase.
ORDER = {
    1: [(0, F(3, 4), "D4"), (F(3, 4), F(1, 4), "F4"), (1, F(1, 2), "Eb4"), (F(3, 2), F(1, 2), "D4"), (2, 1, "C#4"),
        (3, 1, "D4")],
    3: [(0, F(3, 4), "G4"), (F(3, 4), F(1, 4), "Bb4"), (1, F(1, 2), "Ab4"), (F(3, 2), F(1, 2), "G4"), (2, 1, "F#4"),
        (3, 1, "G4")],
    5: [(0, F(3, 4), "A4"), (F(3, 4), F(1, 4), "C5"), (1, F(1, 2), "Bb4"), (F(3, 2), F(1, 2), "A4"), (2, 1, "G#4"),
        (3, 1, "A4")],
    7: [(0, F(3, 4), "A4"), (F(3, 4), F(1, 4), "C5"), (1, F(1, 2), "Bb4"), (F(3, 2), F(1, 2), "A4"), (2, 1, "G#4"),
        (3, 1, "A4")],
}
#: The knives: eighths cutting down an octave through the flat fifth and the flat second.
KNIFE_D = ["D5", "C5", "A4", "Ab4", "A4", "F4", "Eb4", "D4"]
KNIFE_F = ["F5", "Eb5", "C5", "B4", "C5", "Ab4", "Gb4", "F4"]

trombones = Clip(0.004, 3, midi("E2"), midi("F4"))
horns = Clip(0.004, 3, midi("F2"), midi("F5"))
violins = Clip(0.003, 3, midi("G3"), midi("C7"))
celli = Clip(0.003, 3, midi("C2"), midi("A4"))
tuba = Clip(0.003, 3, midi("D1"), midi("F3"))
choir = Clip(0.006, 2, midi("C3"), midi("E4"))
guitar = Clip(0.003, 4, midi("E2"), midi("E4"))
bells = Clip(0.0, 2, midi("C4"), midi("C6"))
timp = Clip(0.002, 3, midi("D2"), midi("A3"))
snare = Clip(0.002, 5, SNARE, SNARE)
cymbals = Clip(0.0, 3, 49, 57)
CRASH, CRASH_2 = 49, 57
drum = Clip(0.002, 3, BASS_DRUM, BASS_DRUM)


def pc(name: str) -> int:
    return NOTE[name]


def at_or_above(name: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == pc(name))


def play(clip: Clip, n: int, bar, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in bar:
        clip.note(T(n) + beat, length * legato, midi(name) + shift, vel + (8 if beat == 0 else 0))


# ---- The tunes --------------------------------------------------------------------------------------
for name, a, _ in FORM:
    if name in ("march", "march2", "march3"):
        loud = {"march": 0, "march2": 6, "march3": 10}[name]
        for k, bar in enumerate(MARCH):
            play(trombones, a + k, bar, 90 + loud)
            play(horns, a + k, bar, 82 + loud, shift=12)
    if name == "orders":
        for k, bar in ORDER.items():
            play(horns, a + k - 1, bar, 92)
        for k, line in ((2, KNIFE_D), (6, KNIFE_F)):
            for i, note in enumerate(line):
                violins.note(T(a + k - 1) + F(i, 2), F(2, 5), midi(note), 80 + (8 if i % 4 == 0 else 0))
        # The answer to the last order: the brass hits the A7 on one and the and of two.
        for at in (0, F(3, 2)):
            trombones.note(T(a + 7) + at, F(1, 2), [midi("A2"), midi("E3"), midi("C#4")], 104)
    if name == "break":
        for k in range(8):
            line = KNIFE_F if PROG[a + k - 1] == "Fm" else KNIFE_D if PROG[a + k - 1] == "Dm" else None
            if line:
                for i, note in enumerate(line):
                    violins.note(T(a + k) + F(i, 2), F(2, 5), midi(note), 76 + (8 if i % 4 == 0 else 0) + 2 * k)

# ---- The band ---------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    root, third, fifth = CHORD[chord]
    bass_name = BASS_NOTE.get(chord, root)
    k = n - next(a for nm, a, _ in FORM if nm == section)
    full = section in ("march2", "march3")
    hook_bar = section in ("march", "march2", "march3") and MARCH[k] is HOOK
    # The boots: the tuba on one and two, the fifth on three, and on four the root, or the half step
    # above it when that is where the next chord stands.
    b = at_or_above(bass_name, "D1") + (12 if at_or_above(bass_name, "D1") < midi("G1") else 0)
    fifth_key = at_or_above(fifth, "D1")
    while fifth_key <= b:
        fifth_key += 12
    if fifth_key > midi("F3"):
        fifth_key -= 12
    nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
    lean = pc(BASS_NOTE.get(nxt, CHORD[nxt][0])) == (b + 1) % 12
    boots = [(0, b), (1, b), (2, fifth_key), (3, b + 1 if lean else b)]
    for beat, key in boots:
        tuba.note(t + beat, F(11, 20), key, 96 if beat in (0, 2) else 84)
    # The ostinato: the root's eighths with the flat second, the fifth and the third, in the strings.
    if section in ("march", "orders", "march2", "march3"):
        r4 = at_or_above(root, "D4")
        th, fi = at_or_above(third, "D4"), at_or_above(fifth, "D4")
        th = th if th > r4 else th + 12
        fi = fi if fi > r4 else fi + 12
        for i, key in enumerate([r4, r4 + 1, r4, fi, r4, th, r4 + 1, r4]):
            if section != "orders":  # under the orders the violins keep to the knives
                # Under the hook its own flat second is enough: the violins keep to the root there.
                vk = r4 if hook_bar and key == r4 + 1 else key
                violins.note(t + F(i, 2), F(1, 3), vk + 12, 58 + (8 if i % 4 == 0 else 0))  # above the horns
            if key not in (r4 + 1,):  # the flat second stays up in the violins
                celli.note(t + F(i, 2), F(1, 3), key - 24, 66 + (8 if i % 4 == 0 else 0))
    # The choir: a low held chord under the orders, and in the marches on the answering bars.
    if (full and not hook_bar) or section == "orders":
        voices = sorted({at_or_above(x, "D3") for x in (root, third, fifth)})
        choir.note(t, F(39, 10), voices, 64 if section == "orders" else 72)
    # The guitar: palm-muted power chords, the accents on one and the and of two; under the hook,
    # only the accents, which fall between its passing tones.
    if full or section == "orders":
        g = at_or_above(bass_name, "E2")
        # The power chord's upper note is the chord's own: a flat fifth on the diminished chords,
        # the root over a slash bass.
        upper = next(g + i for i in (7, 6, 5) if (g + i) % 12 in {pc(x) for x in CHORD[chord]})
        for i in range(8):
            accent = i in (0, 3, 4)
            if accent or not hook_bar:
                length = F(1, 4) if hook_bar and i == 3 else F(9, 20) if accent else F(1, 3)
                guitar.note(t + F(i, 2), length, [g, upper], 92 if accent else 70)
    # The kit of a march: bass drum on one and three, the field snare's cadence, timpani in the tutti.
    for beat in (0, 2):
        drum.note(t + beat, F(1), BASS_DRUM, 104 if beat == 0 else 94)
    cadence = [(0, 92), (1, 80), (F(3, 2), 70), (2, 84), (F(5, 2), 60), (3, 86), (F(13, 4), 64), (F(7, 2), 72),
               (F(15, 4), 66)]
    if section == "break" and k >= 4:
        # The roll: sixteenths, louder each bar, into the last march.
        for i in range(16):
            snare.note(t + F(i, 4), F(1, 5), SNARE, 50 + 10 * (k - 4) + i)
    else:
        for at, vel in cadence:
            snare.note(t + at, F(1, 5), SNARE, vel - (14 if section in ("intro", "break") else 0))
    if full:
        tk = at_or_above(bass_name, "D2")
        fk = at_or_above(fifth, "D2")
        timp.note(t, F(1), tk if tk <= midi("A3") else tk - 12, 104)
        timp.note(t + 2, F(1), fk if fk <= midi("A3") else fk - 12, 92)
    if k == 0:
        bells.note(t, F(4), midi("D5"), 76 if section != "intro" else 68)
    # The cymbals of a march: a crash at the head of each phrase, and every fourth bar in the last one.
    if section != "intro" and (k == 0 or (section == "march3" and k == 4)):
        cymbals.note(t, F(4), CRASH if k == 0 else CRASH_2, 100 if full else 88)
    if section == "intro" and k == 2:
        bells.note(t, F(4), midi("A4"), 64)

for clip in (trombones, horns, violins, celli, tuba, choir, guitar, bells, timp, snare, drum, cymbals):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


BLACK = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"trombones": 6.0, "horns": 4.0, "violins": 6.0, "celli": 2.0, "tuba": -1.0, "choir": 0.0, "guitar": -7.0,
        "bells": 4.0, "timp": 0.0, "snare": 13.0, "drum": 0.0, "cymbals": 10.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


GUITAR_CHAIN = f"""    guitar:
      chain:
        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 6.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.6
          params: {{fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.64
          params: {{P6v: 0.8, Middle: 0.5, Bass: 0.55, Treble: 0.5, WET_DRY: 64.0, GAIN: -1.0}}
        - {{processor: highpass, cutoff_hz: 80}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 3400, q: 1.2, db: -4.0}}
        - {{processor: lowpass, cutoff_hz: 5200}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["guitar"]}}}"""

ENERGY = {"intro": 0.55, "march": 0.7, "orders": 0.75, "march2": 0.85, "break": 0.6, "march3": 0.95}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: raid_enforcer_theme
title: Black Pennant March - Raid Enforcer Theme
description: >-
  The Raid Enforcer's theme: an invented villain march in D, cold and
  coercive. A one-bar hook that leans on the flat second and the flat fifth,
  answered by the brass; a barked order call and a string counter that cuts
  down an octave; a field snare, bass drum, tuba boots, timpani and a
  palm-muted guitar. 104 BPM. Generated by dev/compose_raid_enforcer_theme.py:
  edit that, not this file.
notes:
  - 'Fictional: not based on any real-world anthem or propaganda song.'
  - 'Form: intro 1-4, march 5-12, orders 13-20, march2 21-28, break 29-36, march3 37-44; the whole file loops.'
  - 'The hook, the order call, the knives and the harmony are the first version''s; every melody is original.'
seed: 2026051601
timebase: {{ppq: 960}}
meter: 4/4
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
  - {{name: trombones, group: trombones, program: trombone, volume: 104, pan: 52, expression: 108, {sfz("orchestra.trombones_sustain")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 102, pan: 40, expression: 106, {sfz("orchestra.horns_sustain")}}}
  - {{name: violins, group: violins, program: violin, volume: 100, pan: 80, expression: 104, {sfz("strings.violins_1_staccato")}}}
  - {{name: celli, group: celli, program: cello, volume: 100, pan: 44, expression: 104, {sfz("strings.celli_staccato")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 106, pan: 64, expression: 108, {sfz("orchestra.tuba_sustain")}}}
  - {{name: choir, group: choir, program: choir_aahs, volume: 96, pan: 64, expression: 100, {sfz("vpo.choir_male")}}}
  - {{name: guitar, group: guitar, program: distortion_guitar, volume: 104, pan: 22, expression: 108, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: bells, group: bells, program: tubular_bells, volume: 96, pan: 72, expression: 100, {vcsl("Idiophones/Struck Idiophones/Tubular Bells 1")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 108, {sfz("vpo.timpani_hit")}}}
  - {{name: snare, group: snare, is_drum: true, volume: 104, pan: 58, expression: 106, {sfz("orchestra.snare_march")}}}
  - {{name: drum, group: drum, is_drum: true, volume: 108, pan: 64, expression: 108, {sfz("orchestra.bass_drum")}}}
  - {{name: cymbals, group: cymbals, is_drum: true, volume: 100, pan: 70, expression: 100, {sfz("drums.muldjord")}}}
parts:
{part("trombones_part", "trombones", trombones)}
{part("horns_part", "horns", horns)}
{part("violins_part", "violins", violins)}
{part("celli_part", "celli", celli)}
{part("tuba_part", "tuba", tuba)}
{part("choir_part", "choir", choir)}
{part("guitar_part", "guitar", guitar)}
{part("bells_part", "bells", bells)}
{part("timp_part", "timp", timp)}
{part("snare_part", "snare", snare)}
{part("drum_part", "drum", drum)}
{part("cymbals_part", "cymbals", cymbals)}
processing:
  groups:
{chain("trombones", 60, 0.22, 2.0)}
{chain("horns", 80, 0.24, 2.2)}
{chain("violins", 200, 0.22, 1.8)}
        - {{processor: high_shelf, hz: 5000, gain_db: 3.0}}
{chain("celli", 50, 0.2, 1.8)}
{chain("tuba", 30, 0.16, 1.8)}
{chain("choir", 90, 0.3, 2.6, 6000)}
{GUITAR_CHAIN}
{chain("bells", 150, 0.34, 3.4, 6500)}
{chain("timp", 35, 0.26, 2.4)}
{chain("snare", 120, 0.2, 1.6)}
        - {{processor: high_shelf, hz: 5000, gain_db: 4.0}}
{chain("cymbals", 300, 0.3, 2.4)}
{chain("drum", 30, 0.24, 2.2)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 12.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [tuba, celli, snare, drum, cymbals, timp, guitar]
    tune: [trombones, horns, violins]
    colour: [choir, bells]
  sections:
    - {{id: march, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
