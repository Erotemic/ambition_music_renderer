"""Liberated Dinosaur Stomp: the Libertarian faction's theme. Writes its MusicIR v3 score:

    python3 dev/compose_liberated_dinosaur_libertarians.py scores/active/liberated_dinosaur_libertarians.music.yaml

The first version (scores/archive/liberated_dinosaur_libertarians_v1.music.yaml,
a General MIDI loop) was a polite southern-rock vamp with a fiddle hook on
the A minor pentatonic; Jon gave it 4.0. This one is the swamp-rock anthem
the name promises: a shuffle in E at 104 with a crunching riff, a fiddle and
a guitar in twin thirds for the chorus, a harmonica that answers every line,
a barrelhouse piano, and dinosaur feet: a bass drum and the floor tom on
the stomp, with a roar (low brass and a timpani roll) when the band drops to
half time.

104 BPM, 4/4, swung. E. 52 bars, 1:58; the whole file loops.
  intro     1-4    the feet, the harmonica's wail; the riff comes in alone
  riff      5-12   the band on the riff
  verse    13-24   a twelve-bar blues: the fiddle sings, the harmonica answers
  chorus   25-32   C, D, E: the fiddle and the guitar in thirds, claps
  stomp    33-40   half time on E: the roar, the harmonica takes a solo
  chorus2  41-48   the chorus with everyone
  tag      49-52   the riff, back to the feet
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 104
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120502)
SWING = F(2, 3)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, PEDAL_HAT, OPEN_HAT, RIDE, CRASH, CRASH2, FLOOR_TOM = 36, 38, 42, 44, 46, 51, 49, 57, 41
TOMS = (48, 47, 45, 41)
CLAP, CLAP_2 = 60, 61
BIG_DRUM = 60


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def sw(beat) -> F:
    """An eighth position moved to its swung place."""
    b = F(beat)
    whole = b.numerator // b.denominator
    part = b - whole
    return whole + (SWING if part == F(1, 2) else part)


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


FORM = [("intro", 1, 5), ("riff", 5, 13), ("verse", 13, 25), ("chorus", 25, 33), ("stomp", 33, 41),
        ("chorus2", 41, 49), ("tag", 49, 53)]
END_BAR = 53
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
CHORUS = ["C", "D", "E", "E", "C", "D", "A", "B7"]
HARMONY = {
    "intro": ["E5"] * 4,
    "riff": ["E7", "E7", "A7", "E7", "E7", "E7", "B7", "E7"],
    "verse": ["E7", "A7", "E7", "E7", "A7", "A7", "E7", "E7", "B7", "A7", "E7", "B7"],
    "chorus": CHORUS,
    "stomp": ["E7"] * 8,
    "chorus2": CHORUS,
    "tag": ["E7", "A7", "B7", "E7"],
}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"E5": ("E", "B"), "E7": ("E", "G#", "B", "D"), "A7": ("A", "C#", "E", "G"), "B7": ("B", "D#", "F#", "A"),
         "C": ("C", "E", "G"), "D": ("D", "F#", "A"), "E": ("E", "G#", "B"), "A": ("A", "C#", "E")}

#: The riff, from the chord's root, two bars: stabs, then the boogie lick. (beat, beats, semitones)
RIFF_A = [(0, F(9, 20), [0, 7, 12]), (F(1, 2), F(1, 4), [0, 7, 12]), (F(3, 2), F(2, 5), [0, 7, 12]),
          (F(5, 2), F(1, 4), [3]), (3, F(1, 4), [4]), (F(7, 2), F(1, 4), [7])]
RIFF_B = [(0, F(2, 5), [9]), (F(1, 2), F(1, 4), [10]), (1, F(2, 5), [9]), (F(3, 2), F(1, 4), [7]),
          (2, F(2, 5), [3]), (F(5, 2), F(1, 4), [4]), (3, F(9, 10), [0, 7, 12])]

#: The verse tune: twelve bars of fiddle (AAB, the second line a fourth up). (beat, beats, note)
VERSE = [
    [(0, F(3, 2), "B4"), (F(3, 2), F(1, 2), "C#5"), (2, F(1, 2), "B4"), (F(5, 2), F(1, 2), "G#4"), (3, 1, "E4")],
    [(0, F(3, 2), "C#5"), (F(3, 2), F(1, 2), "E5"), (2, 1, "G5"), (3, 1, "E5")],
    [(0, F(1, 2), "D5"), (F(1, 2), F(1, 2), "B4"), (1, 2, "G#4"), (3, F(1, 2), "F#4"), (F(7, 2), F(1, 2), "E4")],
    [(0, 2, "E4")],
    [(0, F(3, 2), "E5"), (F(3, 2), F(1, 2), "F#5"), (2, F(1, 2), "E5"), (F(5, 2), F(1, 2), "C#5"), (3, 1, "A4")],
    [(0, F(3, 2), "F#5"), (F(3, 2), F(1, 2), "A5"), (2, 1, "G5"), (3, 1, "E5")],
    [(0, F(1, 2), "D5"), (F(1, 2), F(1, 2), "B4"), (1, 2, "G#4"), (3, F(1, 2), "F#4"), (F(7, 2), F(1, 2), "E4")],
    [(0, 2, "E4")],
    [(0, 1, "F#5"), (1, F(1, 2), "D#5"), (F(3, 2), F(1, 2), "F#5"), (2, 2, "A5")],
    [(0, 1, "G5"), (1, F(1, 2), "E5"), (F(3, 2), F(1, 2), "C#5"), (2, 2, "E5")],
    [(0, F(1, 2), "B4"), (F(1, 2), F(1, 2), "C#5"), (1, 1, "B4"), (2, 1, "G#4"), (3, 1, "E4")],
    [(0, 2, "F#4"), (2, F(1, 2), "A4"), (F(5, 2), F(1, 2), "B4"), (3, 1, "D#5")],
]
#: The chorus tune: the fiddle on top, the guitar a third under.
CHORUS_TUNE = [
    [(0, 1, "G5"), (1, 1, "E5"), (2, 2, "G5")],
    [(0, 1, "A5"), (1, 1, "F#5"), (2, 2, "A5")],
    [(0, F(3, 2), "B5"), (F(3, 2), F(1, 2), "G#5"), (2, 1, "E5"), (3, 1, "F#5")],
    [(0, 4, "G#5")],
    [(0, 1, "G5"), (1, 1, "E5"), (2, 2, "G5")],
    [(0, 1, "A5"), (1, 1, "F#5"), (2, 1, "A5"), (3, 1, "D6")],
    [(0, 3, "C#6"), (3, 1, "B5")],
    [(0, 2, "A5"), (2, 2, "F#5")],
]
#: Harmonica answers: the end of each verse line, and the riff bars' last beats.
FILL = [(2, F(1, 4), "G5"), (F(5, 2), F(1, 4), "G#5"), (3, F(1, 2), "E5"), (F(7, 2), F(1, 2), "D5")]
FILL_LOW = [(2, F(1, 2), "B4"), (F(5, 2), F(1, 4), "D5"), (3, F(1, 4), "E5"), (F(7, 2), F(1, 2), "G5")]
#: The stomp solo: eight bars of harmonica over E7, blue notes on the strong beats only where they bite.
SOLO = [
    [(0, 2, "B4"), (2, F(1, 2), "D5"), (F(5, 2), F(1, 2), "E5"), (3, 1, "G5")],
    [(0, F(1, 2), "G#5"), (F(1, 2), F(1, 2), "E5"), (1, 2, "D5"), (3, 1, "B4")],
    [(0, F(3, 2), "E5"), (F(3, 2), F(1, 2), "D5"), (2, F(1, 2), "B4"), (F(5, 2), F(1, 2), "A4"), (3, 1, "G#4")],
    [(0, 3, "E4")],
    [(0, F(1, 2), "E5"), (F(1, 2), F(1, 2), "G5"), (1, F(1, 2), "A5"), (F(3, 2), F(1, 2), "B5"), (2, 2, "D6")],
    [(0, F(1, 2), "B5"), (F(1, 2), F(1, 2), "G#5"), (1, 1, "B5"), (2, F(1, 2), "G#5"), (F(5, 2), F(1, 2), "E5"), (3, 1, "D5")],
    [(0, 1, "E5"), (1, F(1, 2), "D5"), (F(3, 2), F(1, 2), "B4"), (2, 1, "G#4"), (3, 1, "B4")],
    [(0, 2, "E5")],
]

riff = Clip(0.004, 4, midi("E2"), midi("E4"))
lead = Clip(0.004, 3, midi("E3"), midi("A5"))
fiddle = Clip(0.003, 3, midi("G3"), midi("E6"))
harp = Clip(0.003, 4, midi("C3"), midi("C#7"))
piano = Clip(0.005, 4, midi("A1"), midi("C7"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
roar = Clip(0.0, 3, midi("E1"), midi("E4"))
timp = Clip(0.0, 4, midi("C2"), midi("C4"))
kit = Clip(0.003, 4, 35, 59)
claps = Clip(0.004, 6, 60, 61)
feet = Clip(0.0, 3, 60, 60)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in notes:
        clip.note(T(n) + sw(beat), F(length) * legato, midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))


def third_below(key: int, chord: str) -> int:
    """The guitar's twin note: a chord tone a third (or a fourth) under the fiddle."""
    pcs = {NOTE[x] for x in CHORD[chord]}
    for gap in (3, 4, 5, 7):
        if (key - gap) % 12 in pcs:
            return key - gap
    return key - 3


SUNG: dict[int, set[int]] = {}


def sing(n: int, notes):
    for beat, length, name in notes:
        if length >= F(1, 2):
            SUNG.setdefault(n, set()).add(midi(name))


def play_riff(n: int, chord: str, vel: int, stabs_only: bool = False):
    r = root_at(chord, "E2")
    cell = RIFF_A if (n - 1) % 2 == 0 else RIFF_B
    for beat, length, semis in cell:
        if stabs_only and len(semis) == 1:  # under a sung line the lick's blue third would rub
            continue
        riff.note(T(n) + sw(beat), length, [r + s for s in semis], vel + (8 if beat == 0 else 0))


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name == "intro":
        harp.note(T(a), F(7, 2), midi("B4"), 88)
        harp.note(T(a) + sw(F(7, 2)), F(1, 4), midi("D5"), 80)
        harp.note(T(a + 1), F(3), midi("E5"), 96)
        for k in (2, 3):
            play_riff(a + k, "E7", 96)
    if name == "riff":
        for k in range(8):
            if k in (3, 7):
                tune(harp, a + k, FILL, 92)
    if name == "verse":
        for k in range(12):
            tune(fiddle, a + k, VERSE[k], 92)
            sing(a + k, VERSE[k])
            if k in (3, 7):
                tune(harp, a + k, FILL if k == 3 else FILL_LOW, 94)
            if k == 11:
                harp.note(T(a + k), F(2), midi("F#4"), 70)
    if name in ("chorus", "chorus2"):
        for k in range(8):
            notes = CHORUS_TUNE[k]
            tune(fiddle, a + k, notes, 100 if name == "chorus2" else 94)
            sing(a + k, notes)
            for beat, length, nm in notes:
                lead.note(T(a + k) + sw(beat), F(length) * F(9, 10), third_below(midi(nm), CHORUS[k]),
                          92 if name == "chorus2" else 86)
            if name == "chorus2" and k in (3, 7):
                harp.note(T(a + k) + 2, F(7, 4), midi("B5") if k == 3 else midi("D#6"), 84)
    if name == "stomp":
        for k in range(8):
            tune(harp, a + k, SOLO[k], 96)
            sing(a + k, SOLO[k])
            if k in (0, 4):  # the roar
                roar.note(T(a + k), F(3, 2), [midi("E2"), midi("B2"), midi("E3"), midi("G3")], 112)
                for i in range(12):
                    timp.note(T(a + k) - F(1) + F(i, 12), F(1, 12), midi("B2"), 60 + 4 * i)
                timp.note(T(a + k), F(2), midi("E2"), 118)
    if name == "tag":
        for k in range(4):
            if k == 3:
                tune(harp, a + k, FILL, 90)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E1")
    # The riff and its bass.
    if section in ("riff", "tag") or (section == "verse" and chord in ("E7", "A7", "B7")):
        play_riff(n, chord, 92 if section != "verse" else 82, stabs_only=section == "verse")
    if section == "stomp":
        riff.note(t, F(3, 2), [root_at("E7", "E2"), root_at("E7", "E2") + 7, root_at("E7", "E2") + 12], 104)
        riff.note(t + 2, F(3, 2), [root_at("E7", "E2"), root_at("E7", "E2") + 7, root_at("E7", "E2") + 12], 98)
    if section in ("chorus", "chorus2"):  # the rhythm guitar holds the chorus chords in power fifths
        g = root_at(chord, "E2")
        riff.note(t, F(3, 2), [g, g + 7, g + 12], 96)
        riff.note(t + sw(F(3, 2)), F(1, 4), [g, g + 7, g + 12], 80)
        riff.note(t + 2, F(7, 4), [g, g + 7, g + 12], 90)
    if section == "intro":
        if k >= 2:
            bass.note(t, F(3, 2), r, 92)
        continue
    # The bass: the riff's root and a boogie walk.
    if section in ("riff", "tag", "stomp"):
        for beat, semis in ((0, 0), (F(3, 2), 0), (3, 0)):
            bass.note(t + sw(beat), F(2, 5), r + semis, 98 if beat == 0 else 84)
    else:
        walk = (0, 4, 7, 9, 10, 9, 7, 4) if chord.endswith("7") else (0, 4, 7, 12, 7, 4, 0, 7)
        if chord in ("C", "D"):
            walk = (0, 0, 7, 7, 12, 12, 7, 7)
        for i, semis in enumerate(walk):
            bass.note(t + sw(F(i, 2)), F(2, 5), r + semis, 96 if i % 2 == 0 else 80)
    # The piano: barrelhouse chords on the offbeats of two and four, a fill on the last bar of a line.
    if section in ("verse", "chorus", "chorus2", "riff", "tag"):
        voicing = []
        for p in tones(chord, midi("E4"), midi("E5")):
            if p % 12 not in {q % 12 for q in voicing}:
                voicing.append(p)
        sung = SUNG.get(n, set())
        voicing = [p for p in voicing if all(abs(p - s) > 2 or p == s for s in sung)
                   and all(min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]
        for beat in (1, 3):
            piano.note(t + beat, F(1, 4), voicing, 74)
            piano.note(t + sw(beat + F(1, 2)), F(1, 4), voicing, 64)
        piano.note(t, F(1, 2), [r + 24, r + 36] if r + 36 <= midi("C7") else [r + 24], 70)

    # ---- The kit, the claps, the feet ----
    if section == "stomp":
        for beat in (0, 2):
            feet.note(t + beat, F(1), BIG_DRUM, 116)
            kit.note(t + beat, F(1, 2), FLOOR_TOM, 104)
            kit.note(t + beat, F(1, 2), KICK, 108)
        kit.note(t + 2, F(1, 2), SNARE, 104)
        for beat in (1, 3):
            claps.note(t + beat + F(1, 24), F(1, 2), CLAP if beat == 1 else CLAP_2, 92)
        for e in range(4):
            kit.note(t + e, F(1, 4), HAT, 62)
        if k == 0:
            kit.note(t, F(2), CRASH, 100)
        continue
    for e in range(8):
        pos = sw(F(e, 2))
        cymbal = RIDE if section in ("chorus", "chorus2") else HAT
        kit.note(t + pos, F(1, 4), cymbal, 76 if e % 2 == 0 else 56)
    for beat in (0, F(5, 2)):
        kit.note(t + sw(beat), F(1, 2), KICK, 100 if beat == 0 else 88)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 2), SNARE, 100)
    if section in ("chorus", "chorus2"):
        for beat in (1, 3):
            claps.note(t + beat + F(1, 24), F(1, 2), CLAP if beat == 1 else CLAP_2, 88)
        feet.note(t, F(1), BIG_DRUM, 96)
    if k == 0 or (section in ("chorus", "chorus2") and k == 4):
        kit.note(t, F(2), CRASH if k == 0 else CRASH2, 98)
    if (section == "riff" and k == 7) or (section == "verse" and k == 11) or (section == "chorus" and k == 7):
        for i, tom in enumerate(TOMS):
            kit.note(t + 2 + sw(F(i, 2)), F(1, 4), tom, 90 + 3 * i)

# The intro's feet: a bass drum and the floor tom, slow, getting nearer.
for k in range(4):
    for beat in (0, 2):
        feet.note(T(1 + k) + beat, F(1), BIG_DRUM, 84 + 8 * k)
        kit.note(T(1 + k) + beat, F(1, 2), FLOOR_TOM, 72 + 8 * k)

ALL = {"riff": riff, "lead": lead, "fiddle": fiddle, "harp": harp, "piano": piano, "bass": bass, "roar": roar,
       "timp": timp, "kit": kit, "claps": claps, "feet": feet}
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
HARP = glob("**/VCSL-1.2.2-RC/Aerophones/Free Aerophones/Harmonica-Hohner-Super64 - Accented.sfz")
CLAPS = glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Claps.sfz")
BABY_BLUE = glob("**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"riff": -2.0, "lead": -3.0, "fiddle": 20.0, "harp": 15.0, "piano": 1.0, "bass": 1.0, "roar": 2.0,
        "timp": 0.0, "kit": 5.0, "claps": 12.0, "feet": 2.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


RIFF_CHAIN = f"""    riff:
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
          wet_mix: 0.6
          params: {{P6v: 0.8, Middle: 0.6, Bass: 0.5, Treble: 0.5, WET_DRY: 60.0, GAIN: -2.0}}
        - {{processor: highpass, cutoff_hz: 90}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 3400, q: 1.2, db: -3.5}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 6000}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["riff"]}}}
        - {{processor: balance, position: -0.3}}"""

LEAD_CHAIN = f"""    lead:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.5
          params: {{fslider0_: -6.0, fslider1_: 1000.0, fslider2_: 0.5, BYPASS: 1.0}}
        - {{processor: highpass, cutoff_hz: 180}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2800, q: 0.9, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5200}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.5, attack_ms: 6.0, release_ms: 100.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.22, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {GAIN["lead"]}}}
        - {{processor: balance, position: 0.35}}"""

CLAPS_CHAIN = f"""    claps:
      chain:
        - {{processor: highpass, cutoff_hz: 200}}
        - {{processor: compressor, threshold_db: -26.0, ratio: 6.0, attack_ms: 0.5, release_ms: 60.0, makeup_db: 0.0}}
        - {{processor: reverb, wet: 0.24, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["claps"]}}}"""

ENERGY = {"intro": 0.4, "riff": 0.75, "verse": 0.7, "chorus": 0.9, "stomp": 0.8, "chorus2": 1.0, "tag": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: liberated_dinosaur_libertarians
title: Liberated Dinosaur Stomp
description: >-
  The Libertarian faction of the liberated dinosaurs: a swamp-rock shuffle
  in E at 104 BPM. A crunching riff, a twelve-bar verse on the fiddle with
  harmonica answers, a C-D-E chorus with the fiddle and a guitar in twin
  thirds, a barrelhouse piano, claps, and dinosaur feet (bass drum and floor
  tom); a half-time stomp with a roar of low brass and timpani and a
  harmonica solo. Generated by dev/compose_liberated_dinosaur_libertarians.py:
  edit that, not this file.
notes:
  - 'Form: intro 1-4, riff 5-12, verse 13-24, chorus 25-32, stomp 33-40, chorus2 41-48, tag 49-52; the whole file loops.'
  - 'Every melody and the riff are original.'
seed: 2026120502
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: E major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: riff, group: riff, program: overdrive_guitar, volume: 104, pan: 30, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 100, pan: 90, expression: 106, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 100, pan: 76, expression: 106, {sfz("vpo.violin_solo_perf")}}}
  - {{name: harp, group: harp, program: 22, volume: 100, pan: 56, expression: 104, {HARP}}}
  - {{name: piano, group: piano, program: honky_tonk_piano, volume: 96, pan: 44, expression: 100, {sfz("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {BABY_BLUE}}}
  - {{name: roar, group: roar, program: trombone, volume: 110, pan: 64, expression: 112, {sfz("orchestra.trombones_sustain")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 64, expression: 108, {sfz("vpo.timpani_hit")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 58, expression: 104, {CLAPS}}}
  - {{name: feet, group: feet, is_drum: true, volume: 108, pan: 64, expression: 110, {sfz("orchestra.bass_drum")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{RIFF_CHAIN}
{LEAD_CHAIN}
{chain("fiddle", 200, 0.2, 1.6, 8000, 0.4)}
{chain("harp", 180, 0.2, 1.4, 7000, 0.1)}
{chain("piano", 100, 0.16, 1.4, 7000, -0.2)}
{chain("bass", 35, 0.04, 1.0, 3500)}
{chain("roar", 40, 0.25, 2.2, 3000)}
{chain("timp", 40, 0.25, 2.0, 5000)}
{chain("kit", 30, 0.12, 1.2, 9000)}
{CLAPS_CHAIN}
{chain("feet", 25, 0.2, 1.6, 2500)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -2.0}}
          - {{type: peak, hz: 7500, q: 0.7, db: -3.5}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.25, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [riff, piano, bass, kit, claps, feet]
    tune: [lead, fiddle, harp, roar, timp]
  sections:
    - {{id: stomp, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
