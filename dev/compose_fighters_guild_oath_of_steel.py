"""Oath of Steel: the Fighters Guild, as a training montage. Writes its MusicIR v3 score:

    python3 dev/compose_fighters_guild_oath_of_steel.py scores/active/fighters_guild_oath_of_steel.music.yaml

The first version (scores/archive/fighters_guild_oath_of_steel_v1.music.yaml,
a General MIDI loop) was a compact heroic march, a horn motto over low
strings and field drums; Jon gave it 5.6. Its own notes say what the guild
is: "disciplined mentorship, training halls, and reliable courage". In a
game that is a training montage, so this is one: a rock anthem in G Dorian
at 132. A crunching riff drills under practice swords (an anvil clanging
in pairs), the horns state the oath (a motto that climbs a fifth and a
sixth to the octave), the chorus lifts to B-flat on lead guitar and horns,
the sparring section trades guitar licks with brass, and the last chorus
does what every montage does: it goes up a step.

132 BPM, 4/4. G Dorian. 48 bars, 1:27; the whole file loops.
  intro     1-4    the drill: snare, anvil, the riff coming in
  drill     5-12   the riff, the swords on the backbeat
  oath     13-20   the horns' motto over the riff, trumpet stabs
  montage  21-28   B-flat: lead guitar and horns, the whole hall
  spar     29-36   half time: guitar licks and brass answers trade
  montage2 37-44   up a step to C: trumpets lead, everything
  tag      45-48   down through F and E-flat to D, back to the drill
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 132
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120507)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, RIDE, CRASH, CRASH2, CHINA = 36, 38, 42, 46, 51, 49, 57, 52
TOMS = (48, 47, 45, 41)
ANVIL, ANVIL_HORN = 60, 61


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


FORM = [("intro", 1, 5), ("drill", 5, 13), ("oath", 13, 21), ("montage", 21, 29), ("spar", 29, 37),
        ("montage2", 37, 45), ("tag", 45, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
MONTAGE = ["Eb", "F", "Bb", "Gm", "Eb", "F", "Gm", "D"]
UP = {"Eb": "F", "F": "G", "Bb": "C", "Gm": "Am", "D": "E"}
HARMONY = {
    "intro": ["Gm", "Gm", "Gm", "D"],
    "drill": ["Gm", "Gm", "F", "C", "Gm", "Gm", "Eb", "F"],
    "oath": ["Gm", "C", "Gm", "F", "Eb", "F", "Gm", "D"],
    "montage": MONTAGE,
    "spar": ["Gm", "Gm", "Gm", "Gm", "Eb", "F", "Gm", "D"],
    "montage2": [UP[c] for c in MONTAGE],
    "tag": ["F", "Eb", "C", "D"],
}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Gm": ("G", "Bb", "D"), "F": ("F", "A", "C"), "C": ("C", "E", "G"), "Eb": ("Eb", "G", "Bb"),
         "D": ("D", "F#", "A"), "Bb": ("Bb", "D", "F"), "G": ("G", "B", "D"), "Am": ("A", "C", "E"),
         "E": ("E", "G#", "B")}

#: The oath (eight bars), the horns' motto. (beat, beats, note)
OATH = [
    [(0, F(1, 2), "G4"), (F(1, 2), F(1, 2), "D5"), (1, F(1, 2), "E5"), (F(3, 2), F(3, 2), "G5"), (3, F(1, 2), "F5"), (F(7, 2), F(1, 2), "D5")],
    [(0, F(3, 2), "E5"), (F(3, 2), F(1, 2), "C5"), (2, 2, "G4")],
    [(0, F(1, 2), "G4"), (F(1, 2), F(1, 2), "D5"), (1, F(1, 2), "E5"), (F(3, 2), 1, "G5"), (F(5, 2), F(1, 2), "A5"), (3, 1, "Bb5")],
    [(0, 2, "A5"), (2, 1, "F5"), (3, 1, "C5")],
    [(0, F(3, 2), "G5"), (F(3, 2), F(1, 2), "F5"), (2, 1, "Eb5"), (3, 1, "Bb4")],
    [(0, F(3, 2), "A5"), (F(3, 2), F(1, 2), "G5"), (2, 1, "F5"), (3, 1, "C5")],
    [(0, 1, "D5"), (1, 1, "G5"), (2, 1, "Bb5"), (3, 1, "G5")],
    [(0, 3, "F#5"), (3, 1, "A5")],
]
#: The montage chorus (eight bars) in B-flat.
CHORUS = [
    [(0, F(1, 2), "Bb4"), (F(1, 2), F(1, 2), "Eb5"), (1, 1, "G5"), (2, F(3, 2), "F5"), (F(7, 2), F(1, 2), "Eb5")],
    [(0, F(3, 2), "F5"), (F(3, 2), F(1, 2), "C5"), (2, 2, "A4")],
    [(0, F(1, 2), "Bb4"), (F(1, 2), F(1, 2), "D5"), (1, 1, "F5"), (2, 1, "G5"), (3, 1, "F5")],
    [(0, 3, "D5"), (3, 1, "Bb4")],
    [(0, F(1, 2), "Bb4"), (F(1, 2), F(1, 2), "Eb5"), (1, 1, "G5"), (2, F(1, 2), "F5"), (F(5, 2), F(3, 2), "G5")],
    [(0, F(1, 2), "A5"), (F(1, 2), F(1, 2), "G5"), (1, 1, "F5"), (2, 1, "C5"), (3, 1, "F5")],
    [(0, F(3, 2), "G5"), (F(3, 2), F(1, 2), "F5"), (2, 1, "D5"), (3, 1, "Bb4")],
    [(0, 2, "F#5"), (2, 2, "A5")],
]
#: Sparring: the guitar's lick (one bar), then the brass answering it (one bar).
LICK = [(0, F(1, 4), "G4"), (F(1, 4), F(1, 4), "Bb4"), (F(1, 2), F(1, 4), "C5"), (F(3, 4), F(1, 4), "D5"),
        (1, F(1, 2), "F5"), (F(3, 2), F(1, 2), "D5"), (2, F(1, 4), "C5"), (F(9, 4), F(1, 4), "Bb4"), (F(5, 2), F(3, 2), "G4")]
PARRY = [(0, F(1, 2), "D5"), (F(1, 2), F(1, 2), "D5"), (1, 1, "G5"), (2, F(1, 2), "F5"), (F(5, 2), F(3, 2), "D5")]

horns = Clip(0.004, 3, midi("B1"), midi("F5"))
trumpets = Clip(0.003, 3, midi("E4"), midi("C6"))
lead = Clip(0.003, 3, midi("E3"), midi("A5"))
rhythm = Clip(0.003, 4, midi("E2"), midi("E4"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
anvil = Clip(0.003, 4, 60, 61)
timp = Clip(0.0, 4, midi("C2"), midi("C4"))
kit = Clip(0.003, 4, 35, 59)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in notes:
        clip.note(T(n) + beat, F(length) * legato, midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))


def under(key: int, chord: str) -> int:
    pcs = {NOTE[x] for x in CHORD[chord]}
    for gap in (3, 4, 5, 7):
        if (key - gap) % 12 in pcs:
            return key - gap
    return key - 5


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name == "oath":
        for k in range(8):
            tune(horns, a + k, OATH[k], 96, -12)
            for beat in (F(3, 2), F(7, 2)) if k % 2 == 1 else ():  # trumpet stabs in the held bars
                trumpets.note(T(a + k) + beat, F(1, 4), tones(PROG[a + k - 1], midi("G4"), midi("G5"))[:3], 92)
    if name in ("montage", "montage2"):
        shift = 0 if name == "montage" else 2
        for k in range(8):
            chord = PROG[a + k - 1]
            line = CHORUS[k]
            if name == "montage":
                tune(lead, a + k, line, 96)
                tune(horns, a + k, line, 90, -12)
            else:
                tune(trumpets, a + k, line, 98, shift)
                tune(horns, a + k, line, 92, shift - 12)
                for beat, length, nm in line:  # the guitar a third under the trumpets
                    lead.note(T(a + k) + beat, F(length) * F(9, 10), under(midi(nm) + shift, chord), 72)
    if name == "spar":
        for k in range(8):
            if k < 4:
                tune(lead, a + k, LICK, 96) if k % 2 == 0 else tune(horns, a + k, PARRY, 96, -12)
                if k % 2 == 1:
                    tune(trumpets, a + k, PARRY, 88)
            else:
                chord = PROG[a + k - 1]
                for beat in (0, F(3, 2), 3):
                    trumpets.note(T(a + k) + beat, F(1, 3), tones(chord, midi("F4"), midi("F5"))[:3], 96)
                horns.note(T(a + k), F(39, 10), tones(chord, midi("G2"), midi("G3"))[:3], 84)
    if name == "tag":
        for k in range(4):
            horns.note(T(a + k), F(39, 10), tones(PROG[a + k - 1], midi("A2"), midi("A3"))[:3], 78)

# ---- The band --------------------------------------------------------------------------------------
RIFF = [(0, F(9, 20), "P"), (F(1, 2), F(1, 5), "m"), (F(3, 4), F(1, 5), "m"), (1, F(9, 20), "P"), (F(3, 2), F(9, 20), "P-2"),
        (2, F(1, 5), "m"), (F(9, 4), F(1, 5), "m"), (F(5, 2), F(9, 20), "P"), (3, F(9, 10), "P")]
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E2")
    b0 = root_at(chord, "E1")
    if section == "intro" and k < 2:
        pass
    elif section in ("drill", "oath", "tag") or (section == "intro" and k >= 2):
        for beat, length, kind in RIFF:
            if kind == "m":
                rhythm.note(t + beat, length, [r, r + 7], 72)
            else:
                root = r + 3 if kind == "P-2" and chord == "Gm" else r  # B-flat over G minor, a minor third up
                root = root + 12 if root < midi("E2") else root
                rhythm.note(t + beat, length, [root, root + 7, root + 12], 102 if beat == 0 else 94)
        for i in range(8):
            bass.note(t + F(i, 2), F(2, 5), b0, 96 if i % 2 == 0 else 82)
    elif section in ("montage", "montage2"):
        for beat in (0, 2):
            rhythm.note(t + beat, F(19, 10) if beat == 0 else F(3, 2), [r, r + 7, r + 12], 100)
        rhythm.note(t + F(7, 2), F(2, 5), [r, r + 7, r + 12], 90)
        for i in range(8):
            bass.note(t + F(i, 2), F(2, 5), b0 + (12 if i in (3, 7) else 0), 98 if i % 2 == 0 else 84)
    elif section == "spar":
        rhythm.note(t, F(3, 2), [r, r + 7, r + 12], 104)
        rhythm.note(t + F(5, 2), F(1, 2), [r, r + 7, r + 12], 92)
        bass.note(t, F(3, 2), b0, 100)
        bass.note(t + F(5, 2), F(1, 2), b0, 90)

    # ---- The kit, the swords, the timpani ----
    if section == "intro":
        for i in range(16):
            kit.note(t + F(i, 4), F(1, 4), SNARE, 50 + 3 * i + 10 * k if k < 3 else 70 + 3 * i)
        if k >= 1:
            anvil.note(t + 3, F(1, 2), ANVIL, 84)
            anvil.note(t + F(7, 2), F(1, 2), ANVIL_HORN, 76)
        if k == 3:
            timp.note(t + 3, F(1), midi("D2"), 110)
        continue
    half = section == "spar"
    for e in range(8):
        cymbal = RIDE if section.startswith("montage") else HAT
        kit.note(t + F(e, 2), F(1, 4), cymbal, 76 if e % 2 == 0 else 58)
    if half:
        kit.note(t, F(1, 2), KICK, 104)
        kit.note(t + F(3, 2), F(1, 2), KICK, 88)
        kit.note(t + 2, F(1, 2), SNARE, 106)
        anvil.note(t + 2, F(1, 2), ANVIL, 90)
        if k % 2 == 1:
            timp.note(t, F(1), midi("G2") if chord == "Gm" else root_at(chord, "C2"), 106)
    else:
        for pos in (0, F(3, 4), 2, F(5, 2)):
            kit.note(t + pos, F(1, 2), KICK, 100 if pos in (0, 2) else 84)
        for pos in (1, 3):
            kit.note(t + pos, F(1, 2), SNARE, 102)
        # Practice swords: two clangs on the backbeat's tail.
        if section in ("drill", "oath", "tag"):
            anvil.note(t + 3, F(1, 2), ANVIL, 88)
            anvil.note(t + F(7, 2), F(1, 2), ANVIL_HORN, 78)
    if k == 0 or (section.startswith("montage") and k == 4):
        kit.note(t, F(2), CRASH if k == 0 else CRASH2, 100)
        timp.note(t, F(2), root_at(chord, "C2"), 108)
    if (section in ("drill", "oath", "spar") and k == 7) or (section == "montage" and k == 7):
        for i, tom in enumerate(TOMS):
            kit.note(t + 2 + F(i, 2), F(1, 4), tom, 92 + 3 * i)
        if section == "montage":  # the key change: a snare run into the step up
            for i in range(8):
                kit.note(t + 2 + F(i, 4), F(1, 4), SNARE, 80 + 4 * i)

ALL = {"horns": horns, "trumpets": trumpets, "lead": lead, "rhythm": rhythm, "bass": bass, "anvil": anvil,
       "timp": timp, "kit": kit}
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
ANVIL_SFZ = glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Anvil.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"horns": 5.0, "trumpets": 9.0, "lead": 1.0, "rhythm": -4.0, "bass": 2.0, "anvil": 14.0, "timp": 0.0, "kit": 3.0}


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

ENERGY = {"intro": 0.5, "drill": 0.75, "oath": 0.8, "montage": 0.95, "spar": 0.8, "montage2": 1.0, "tag": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: fighters_guild_oath_of_steel
title: Oath of Steel
description: >-
  The Fighters Guild as a training montage: a rock anthem in G Dorian at
  132 BPM. A crunching riff under practice swords (an anvil clanging in
  pairs), the horns' oath motto with trumpet stabs, a B-flat chorus on lead
  guitar and horns, a half-time sparring section where guitar licks and
  brass trade, and a last chorus that goes up a step. Generated by
  dev/compose_fighters_guild_oath_of_steel.py: edit that, not this file.
notes:
  - 'Form: intro 1-4, drill 5-12, oath 13-20, montage 21-28, spar 29-36, montage2 37-44, tag 45-48; the whole file loops.'
  - 'The horn motto climbs a fifth and a sixth to the octave, as the first version''s did; every melody is original.'
seed: 2026120507
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: G minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: horns, group: horns, program: french_horn, volume: 104, pan: 46, expression: 108, {sfz("orchestra.horns_sustain")}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 100, pan: 80, expression: 106, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 100, pan: 88, expression: 106, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: rhythm, group: rhythm, program: distortion_guitar, volume: 104, pan: 30, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 110, pan: 64, expression: 112, {sfz("bass.growly")}}}
  - {{name: anvil, group: anvil, is_drum: true, volume: 96, pan: 90, expression: 100, {ANVIL_SFZ}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 108, {sfz("vpo.timpani_hit")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 110, pan: 64, expression: 108, {sfz("drums.muldjord")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("horns", 80, 0.24, 2.0, 5000, -0.25)}
{chain("trumpets", 200, 0.2, 1.8, 7000, 0.3)}
{LEAD_CHAIN}
{RHYTHM_CHAIN}
{chain("bass", 35, 0.04, 1.0, 3500)}
{chain("anvil", 300, 0.18, 1.4, 9000, 0.5)}
{chain("timp", 40, 0.25, 2.0, 5000)}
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
    bed: [rhythm, bass, kit, anvil, timp]
    tune: [horns, trumpets, lead]
  sections:
    - {{id: guild, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
