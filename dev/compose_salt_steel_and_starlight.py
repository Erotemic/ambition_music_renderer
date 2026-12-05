"""Salt, Steel, and Starlight: a pirate-metal jig. Writes its MusicIR v3 score:

    python3 dev/compose_salt_steel_and_starlight.py scores/active/salt_steel_and_starlight.music.yaml

The first version (scores/archive/salt_steel_and_starlight_v1.music.yaml) was
a 3:14 cinematic 6/8 cue in six scenes on folk instruments and orchestra;
Jon gave it 5.0: "Sloppy. Needs a major composition pass." The pirate cues
that came before it were "self-serious" or "nothing inspiring", so this one
is a pirate song that is having fun: the steel is two electric guitars
galloping in 6/8, the salt is a fiddle and a squeezebox playing a jig over
them, and the crew shouts with the chorus. The starlight is eight bars of
calm on deck (a clean guitar, a flute), then a broadside: the fiddle and
the lead guitar trade licks while the cannons (a bass drum and timpani) go
off on the downbeats.

6/8 at a dotted quarter of 108 (162 quarter notes). E minor. 84 bars, 1:33.
  intro       1-4    the fiddle alone, then the band lands
  deck        5-20   the jig on fiddle and squeezebox over the gallop
  chorus     21-36   C, D, G: the anthem on lead guitar and squeezebox, the crew shouting
  starlight  37-44   calm: a clean guitar rocking, a flute
  build      45-48   the drums wake the deck
  broadside  49-64   fiddle and guitar trade licks; cannons
  chorus2    65-80   the anthem with everything
  tag        81-84   the jig's last line, back to the fiddle alone
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 162  # quarter notes; a 6/8 bar is three of them
BEATS = 3
OUT = Path(sys.argv[1])
rng = random.Random(2026120504)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, RIDE, RIDE_BELL, CRASH, CRASH2, CHINA = 36, 38, 42, 46, 51, 53, 49, 57, 52
TOMS = (48, 47, 45, 41)
BOOM = 60
E = F(1, 2)  # an eighth note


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


FORM = [("intro", 1, 5), ("deck", 5, 21), ("chorus", 21, 37), ("starlight", 37, 45), ("build", 45, 49),
        ("broadside", 49, 65), ("chorus2", 65, 81), ("tag", 81, 85)]
END_BAR = 85
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
DECK = ["Em", "D", "C", "B7", "Em", "D", "Am", "B7"]
CHORUS = ["C", "D", "G", "Em", "C", "D", "B7", "Em"]
HARMONY = {
    "intro": ["Em", "Em", "Em", "B7"],
    "deck": DECK * 2,
    "chorus": CHORUS * 2,
    "starlight": ["Em", "Cmaj7", "G", "D", "Em", "Cmaj7", "Am", "B7"],
    "build": ["C", "C", "D", "B7"],
    "broadside": ["Em", "Em", "C", "D"] * 4,
    "chorus2": CHORUS * 2,
    "tag": ["Em", "D", "Am", "B7"],
}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Em": ("E", "G", "B"), "D": ("D", "F#", "A"), "C": ("C", "E", "G"), "B7": ("B", "D#", "F#", "A"),
         "Am": ("A", "C", "E"), "G": ("G", "B", "D"), "Cmaj7": ("C", "E", "G", "B")}

#: The jig (eight bars, fiddle). (beat, beats, note); an eighth is half a beat.
JIG = [
    [(0, E, "B4"), (E, E, "E5"), (1, E, "E5"), (F(3, 2), 1, "G5"), (F(5, 2), E, "F#5")],
    [(0, 1, "F#5"), (1, E, "D5"), (F(3, 2), E, "A4"), (2, E, "D5"), (F(5, 2), E, "F#5")],
    [(0, 1, "G5"), (1, E, "E5"), (F(3, 2), E, "C5"), (2, E, "E5"), (F(5, 2), E, "G5")],
    [(0, 1, "F#5"), (1, E, "D#5"), (F(3, 2), E, "B4"), (2, E, "D#5"), (F(5, 2), E, "F#5")],
    [(0, E, "G5"), (E, E, "F#5"), (1, E, "E5"), (F(3, 2), 1, "B5"), (F(5, 2), E, "A5")],
    [(0, E, "F#5"), (E, E, "E5"), (1, E, "D5"), (F(3, 2), 1, "A5"), (F(5, 2), E, "F#5")],
    [(0, E, "E5"), (E, E, "C5"), (1, E, "A4"), (F(3, 2), E, "C5"), (2, E, "E5"), (F(5, 2), E, "A5")],
    [(0, F(3, 2), "B5"), (F(3, 2), 1, "F#5"), (F(5, 2), E, "D#5")],
]
#: The anthem (eight bars): the crew's chorus.
ANTHEM = [
    [(0, F(3, 2), "E5"), (F(3, 2), 1, "G5"), (F(5, 2), E, "E5")],
    [(0, F(3, 2), "F#5"), (F(3, 2), 1, "A5"), (F(5, 2), E, "F#5")],
    [(0, 1, "G5"), (1, E, "B5"), (F(3, 2), F(3, 2), "D6")],
    [(0, F(3, 2), "B5"), (F(3, 2), F(3, 2), "G5")],
    [(0, F(3, 2), "E5"), (F(3, 2), 1, "G5"), (F(5, 2), E, "C6")],
    [(0, F(3, 2), "A5"), (F(3, 2), 1, "F#5"), (F(5, 2), E, "D5")],
    [(0, 1, "D#5"), (1, E, "F#5"), (F(3, 2), F(3, 2), "B5")],
    [(0, 3, "E5")],
]
#: Starlight (eight bars, flute).
STARS = [
    [(0, 2, "B5"), (2, 1, "G5")], [(0, F(3, 2), "E5"), (F(3, 2), F(3, 2), "B5")],
    [(0, 2, "D6"), (2, 1, "B5")], [(0, 3, "A5")],
    [(0, 2, "G5"), (2, 1, "F#5")], [(0, F(3, 2), "E5"), (F(3, 2), F(3, 2), "G5")],
    [(0, F(3, 2), "A5"), (F(3, 2), F(3, 2), "C6")], [(0, 3, "B5")],
]
#: The broadside's licks: the fiddle over E minor, the guitar over C and D (two bars each, running eighths).
FIDDLE_LICK = [["E5", "F#5", "G5", "A5", "B5", "G5"], ["E6", "D6", "B5", "G5", "F#5", "E5"]]
GUITAR_LICK = [["C5", "D5", "E5", "G5", "E5", "D5"], ["D5", "F#5", "A5", "F#5", "D5", "A4"]]

fiddle = Clip(0.003, 3, midi("G3"), midi("E7"))
squeeze = Clip(0.003, 3, midi("A2"), midi("C6"))
lead = Clip(0.003, 3, midi("E3"), midi("A5"))
rhythm = Clip(0.003, 4, midi("E2"), midi("E4"))
clean = Clip(0.004, 3, midi("E3"), midi("E5"))
flute = Clip(0.003, 3, midi("C4"), midi("D7"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
crew = Clip(0.004, 3, midi("C3"), midi("E4"))
timp = Clip(0.0, 4, midi("C2"), midi("C4"))
cannon = Clip(0.0, 3, 60, 60)
kit = Clip(0.003, 4, 35, 59)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in notes:
        accent = 8 if F(beat) in (0, F(3, 2)) else 0
        clip.note(T(n) + beat, F(length) * legato, midi(name) + shift, vel + accent)


SUNG: dict[int, set[int]] = {}


def sing(n: int, notes, shift: int = 0):
    for beat, length, name in notes:
        if length >= 1:
            SUNG.setdefault(n, set()).add(midi(name) + shift)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name == "intro":  # the fiddle alone: the jig's first line, slow-bowed, then the band lands on bar 4
        tune(fiddle, a, [(0, F(3, 2), "B4"), (F(3, 2), F(3, 2), "E5")], 80, legato=F(19, 20))
        tune(fiddle, a + 1, [(0, F(3, 2), "G5"), (F(3, 2), F(3, 2), "F#5")], 84, legato=F(19, 20))
        tune(fiddle, a + 2, JIG[0], 88)
        tune(fiddle, a + 3, JIG[7], 92)
    if name in ("deck", "tag"):
        for k in range(b - a):
            line = JIG[k % 8] if name == "deck" else JIG[4 + k]
            tune(fiddle, a + k, line, 92)
            if name == "deck" and k >= 8 or name == "tag":
                tune(squeeze, a + k, line, 84, -12)
            sing(a + k, line)
    if name in ("chorus", "chorus2"):
        for k in range(16):
            line = ANTHEM[k % 8]
            tune(lead, a + k, line, 94, -12)
            tune(squeeze, a + k, line, 86, -12)
            if name == "chorus2" or k >= 8:
                tune(fiddle, a + k, line, 88)
            sing(a + k, line)
            sing(a + k, line, -12)
            if k % 2 == 0:  # the crew shouts on the downbeat of every other bar
                chord = CHORUS[k % 8]
                crew.note(T(a + k), F(3, 4), tones(chord, midi("C3"), midi("D4"))[:3], 112)
            if k % 8 == 7:
                crew.note(T(a + k) + F(3, 2), F(3, 2), [midi("E3"), midi("B3")], 104)
    if name == "starlight":
        for k in range(8):
            tune(flute, a + k, STARS[k], 84, legato=F(19, 20))
            sing(a + k, STARS[k])
    if name == "broadside":
        for k in range(16):
            rnd = k // 4
            if k % 4 < 2:
                notes = FIDDLE_LICK[k % 2]
                for i, nm in enumerate(notes):
                    fiddle.note(T(a + k) + i * E, E * F(9, 10), midi(nm) + (12 if rnd == 3 and k % 2 == 0 else 0), 94 + (8 if i in (0, 3) else 0))
            else:
                notes = GUITAR_LICK[k % 2]
                for i, nm in enumerate(notes):
                    lead.note(T(a + k) + i * E, E * F(9, 10), midi(nm) - (12 if rnd % 2 == 1 else 0), 96 + (8 if i in (0, 3) else 0))
            if k % 2 == 0:  # the broadside: a cannon on the downbeat of every other bar
                cannon.note(T(a + k), F(2), BOOM, 118)
                timp.note(T(a + k), F(2), midi("E2") if PROG[a + k - 1] == "Em" else midi("C2"), 116)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E2")
    power = [r, r + 7, r + 12]
    heavy = section in ("deck", "chorus", "broadside", "chorus2", "tag") or (section == "intro" and k == 3)
    if section == "intro" and k < 3:
        continue
    # The gallop: power chords on the two big beats, palm-muted roots between.
    if heavy:
        for i in range(6):
            at = t + i * E
            if i in (0, 3):
                rhythm.note(at, E * F(9, 10), power, 104)
            else:
                rhythm.note(at, E * F(1, 2), [r, r + 7], 74)
        b0 = root_at(chord, "E1")
        for i in range(6):
            bass.note(t + i * E, E * F(4, 5), b0 if i not in (2, 5) else b0 + (12 if section == "broadside" else 0), 96 if i in (0, 3) else 80)
    if section == "starlight":  # a clean guitar rocking on the chord, the bass in dotted quarters
        shape = []
        for p in tones(chord, midi("E3"), midi("E5")):
            if p % 12 not in {q % 12 for q in shape}:
                shape.append(p)
        order = [0, 1, 2, 3 if len(shape) > 3 else 1, 2, 1]
        for i, idx in enumerate(order):
            clean.note(t + i * E, E * 2, shape[idx], 74 if i in (0, 3) else 62)
        b0 = root_at(chord, "E1")
        bass.note(t, F(3, 2) * F(9, 10), b0, 82)
        bass.note(t + F(3, 2), F(3, 2) * F(9, 10), b0 + 7 if chord != "B7" else b0 + 7, 72)
    if section == "build":
        b0 = root_at(chord, "E1")
        for i in range(6):
            bass.note(t + i * E, E * F(4, 5), b0, 70 + 4 * k)
            rhythm.note(t + i * E, E * F(1, 2), [r, r + 7], 64 + 8 * k)

    # ---- The kit ----
    if section == "starlight":
        for i in range(6):
            kit.note(t + i * E, F(1, 4), RIDE, 50 if i not in (0, 3) else 60)
        kit.note(t, F(1, 2), KICK, 62)
        continue
    if section == "build":
        for i in range(6):
            kit.note(t + i * E, F(1, 4), TOMS[(i + k) % 4] if k < 3 else SNARE, 70 + 8 * k + 2 * i)
            kit.note(t + i * E, F(1, 4), KICK, 60 + 8 * k)
        if k == 3:
            for i in range(6):
                kit.note(t + i * E + F(1, 4), F(1, 4), SNARE, 90 + 3 * i)
        continue
    cymbal = RIDE if section in ("chorus", "chorus2") else HAT
    for i in range(6):
        kit.note(t + i * E, F(1, 4), cymbal, 80 if i in (0, 3) else 58)
    if section == "broadside":
        for i in range(6):
            kit.note(t + i * E, F(1, 4), KICK, 92 if i in (0, 3) else 78)
    else:
        for at in (0, 1, F(5, 2)):
            kit.note(t + at, F(1, 2), KICK, 100 if at == 0 else 86)
    kit.note(t + F(3, 2), F(1, 2), SNARE, 104)
    if section in ("chorus", "chorus2"):
        kit.note(t + F(5, 2), F(1, 4), SNARE, 70)
    if k == 0 or (section in ("chorus", "chorus2") and k % 4 == 0):
        kit.note(t, F(2), CRASH if k % 8 == 0 else CRASH2, 100)
    if section == "broadside" and k % 4 == 0:
        kit.note(t, F(2), CHINA, 92)
    if (section == "deck" and k == 15) or (section == "chorus2" and k == 15) or (section == "broadside" and k == 15):
        for i in range(6):
            kit.note(t + i * E, F(1, 4), TOMS[i % 4], 92 + 2 * i)

# The last bar's cannon, which on the loop leaves the fiddle alone in the lantern light.
cannon.note(T(END_BAR - 1) + F(3, 2), F(3, 2), BOOM, 108)
timp.note(T(END_BAR - 1) + F(3, 2), F(3, 2), midi("B2"), 104)

ALL = {"fiddle": fiddle, "squeeze": squeeze, "lead": lead, "rhythm": rhythm, "clean": clean, "flute": flute,
       "bass": bass, "crew": crew, "timp": timp, "cannon": cannon, "kit": kit}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


BLACK = glob("**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz")
SHINY = glob("**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz")
SQUEEZE = glob("**/Weresax/Weresax/Programs/saxcordion.sfz")
GROWLY = sfz("bass.growly")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"fiddle": 21.0, "squeeze": -1.0, "lead": -1.0, "rhythm": -3.5, "clean": 6.0, "flute": 14.0, "bass": 3.0,
        "crew": 2.0, "timp": 0.0, "cannon": 2.0, "kit": 4.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


RHYTHM_CHAIN = f"""    rhythm:
      chain:
        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 6.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.7
          params: {{fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.9, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.7
          params: {{P6v: 0.8, Middle: 0.55, Bass: 0.55, Treble: 0.55, WET_DRY: 70.0, GAIN: 0.0}}
        - {{processor: highpass, cutoff_hz: 90}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -3.0}}
            - {{type: peak, hz: 3400, q: 1.2, db: -3.5}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 6000}}
        - {{processor: reverb, wet: 0.1, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: {GAIN["rhythm"]}}}
        - {{processor: balance, position: -0.35}}"""

LEAD_CHAIN = f"""    lead:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.6
          params: {{fslider0_: -4.0, fslider1_: 1000.0, fslider2_: 0.7, BYPASS: 1.0}}
        - {{processor: highpass, cutoff_hz: 180}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2800, q: 0.9, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5200}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.5, attack_ms: 6.0, release_ms: 100.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.22, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {GAIN["lead"]}}}
        - {{processor: balance, position: 0.35}}"""

CLEAN_CHAIN = f"""    clean:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.22, Tone: 0.45, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: reverb, wet: 0.3, decay_seconds: 2.4}}
        - {{processor: gain, gain_db: {GAIN["clean"]}}}
        - {{processor: balance, position: -0.2}}"""

ENERGY = {"intro": 0.4, "deck": 0.8, "chorus": 0.95, "starlight": 0.35, "build": 0.7, "broadside": 1.0,
          "chorus2": 1.0, "tag": 0.8}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: salt_steel_and_starlight
title: Salt, Steel, and Starlight
description: >-
  A pirate-metal jig in E minor, 6/8 at a dotted quarter of 108. Two
  electric guitars gallop, a fiddle and a squeezebox play the jig, the
  chorus is an anthem on lead guitar with the crew shouting on the
  downbeats; eight bars of starlight (clean guitar and flute) and a
  broadside where fiddle and guitar trade licks over cannon fire.
  Generated by dev/compose_salt_steel_and_starlight.py: edit that, not this file.
notes:
  - 'Form: intro 1-4, deck 5-20, chorus 21-36, starlight 37-44, build 45-48, broadside 49-64, chorus2 65-80, tag 81-84; the whole file loops.'
  - 'Every melody is original.'
seed: 2026120504
timebase: {{ppq: 960}}
meter: 6/8
tempo: {BPM}
key: E minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 104, pan: 80, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: squeeze, group: squeeze, program: accordion, volume: 100, pan: 50, expression: 104, controls: {{1: 120}}, {SQUEEZE}}}
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 100, pan: 88, expression: 106, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: rhythm, group: rhythm, program: distortion_guitar, volume: 104, pan: 30, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: clean, group: clean, program: clean_guitar, volume: 100, pan: 40, expression: 104, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: flute, group: flute, program: flute, volume: 100, pan: 72, expression: 104, {sfz("vpo.flute_solo_perf")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {GROWLY}}}
  - {{name: crew, group: crew, program: choir_aahs, volume: 108, pan: 64, expression: 112, {sfz("vpo.choir_male")}}}
  - {{name: timp, group: timp, program: timpani, volume: 106, pan: 64, expression: 110, {sfz("vpo.timpani_hit")}}}
  - {{name: cannon, group: cannon, is_drum: true, volume: 110, pan: 64, expression: 112, {sfz("orchestra.bass_drum")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("fiddle", 200, 0.18, 1.5, 8000, 0.4)}
{chain("squeeze", 150, 0.16, 1.3, 6500, -0.15)}
{LEAD_CHAIN}
{RHYTHM_CHAIN}
{CLEAN_CHAIN}
{chain("flute", 250, 0.3, 2.4, 9000, 0.2)}
{chain("bass", 35, 0.04, 1.0, 3500)}
{chain("crew", 120, 0.3, 2.0, 6000)}
{chain("timp", 40, 0.25, 2.0, 5000)}
{chain("cannon", 25, 0.25, 2.0, 2500)}
{chain("kit", 30, 0.12, 1.2, 9000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -2.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.1, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [rhythm, clean, bass, kit, timp, cannon]
    tune: [fiddle, squeeze, lead, flute, crew]
  sections:
    - {{id: voyage, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
