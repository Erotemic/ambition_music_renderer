"""Bronze and Rain: the Southeast Asia floor of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_southeast_asia_bronze_and_rain.py scores/active/history_southeast_asia_bronze_and_rain.music.yaml

The floor runs from the cave painters of Sulawesi and the Austronesian
sailors through the bronze drums of Dong Son to Srivijaya, Borobudur and
Angkor. Jon on the first version (5.1): "The standard self-serious history
dimension music issue. It doesn't feel like game music." It was a slow
gamelan study with a recorder.

This version is surf-garage rock, the sound Phnom Penh's bands made their
own in the sixties, with the bronze kept in the middle of it: a crunchy
lead guitar that tremolo-picks its long notes, a clean guitar chopping the
offbeats, a combo organ with the chorus tune and a solo, a driving bass,
and a kit that pounds the floor tom. The bridge is a gamelan: the big gong
closes each four-bar cycle, a vibraphone plays the core melody a note to a
beat, and two glockenspiels interlock above it into one fast line (polos
on the beats, sangsih between them), over the toms. The tunes lean on the
pelog-like notes E F G B C, so a Phrygian F colours the E minor.
Every melody is original.

152 BPM, 4/4. E minor. 64 bars, about 1:41. The riff runs across the loop
point: bars 57-64 and 1-8 are one sixteen-bar stretch of it.
  riff      1-8    the surf riff, tremolo-picked, organ stabs
  verse     9-16   the guitar's tune over the chopping clean guitar
  chorus   17-24   the organ's tune, the guitar a third under
  solo     25-32   the organ solo over the riff
  gamelan  33-40   gong, vibraphone core, interlocking glockenspiels, toms
  verse2   41-48   the guitar's tune
  chorus2  49-56   the organ's tune
  riff3    57-64   the riff, into the riff at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 152
OUT = Path(sys.argv[1])
rng = random.Random(802)  # Jayavarman II proclaims himself universal monarch at Phnom Kulen

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
        "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 42, 46, 49, 51
TOM1, TOM2, TOM3, FLOOR = 48, 47, 45, 41
#: VCSL Gong 1: 60 the big gong, 61 a smaller one.
GONG, KEMPUL = 60, 61
#: The pelog-like set the tunes lean on.
PELOG = [4, 5, 7, 11, 0]  # E F G B C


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
    return F((n - 1) * 4)


FORM = [("riff", 1, 9), ("verse", 9, 17), ("chorus", 17, 25), ("solo", 25, 33), ("gamelan", 33, 41),
        ("verse2", 41, 49), ("chorus2", 49, 57), ("riff3", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

RIFF_PROG = ["Em", "G", "Am", "Em"] * 2
VERSE_PROG = ["Em", "G", "Am", "Em", "C", "D", "Em", "Em"]
CHORUS_PROG = ["C", "D", "G", "Em", "C", "D", "Em", "Em"]
GAMELAN_PROG = ["Am", "Em", "F", "Em"] * 2
PROG = RIFF_PROG + VERSE_PROG + CHORUS_PROG + RIFF_PROG + GAMELAN_PROG + VERSE_PROG + CHORUS_PROG + RIFF_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Em": ["E", "G", "B"], "G": ["G", "B", "D"], "Am": ["A", "C", "E"], "C": ["C", "E", "G"],
         "D": ["D", "F#", "A"], "F": ["F", "A", "C"]}


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def triad(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[n] - floor) % 12 for n in CHORD[chord])


def sixteenths(start, names):
    return [(start + k / 4, 0.25, n) for k, n in enumerate(names)]


# ---- Tunes ---------------------------------------------------------------------------------------------
RIFF = [
    [(0, 0.5, "E3"), (0.5, 0.25, "E3"), (0.75, 0.25, "E3"), (1, 0.5, "G3"), (1.5, 0.5, "A3"), (2, 1, "B3"),
     (3, 0.5, "D4"), (3.5, 0.5, "B3")],
    [(0, 0.5, "D4"), (0.5, 0.25, "D4"), (0.75, 0.25, "D4"), (1, 0.5, "B3"), (1.5, 0.5, "A3"), (2, 1, "G3"),
     (3, 1, "B3")],
    [(0, 0.5, "A3"), (0.5, 0.25, "A3"), (0.75, 0.25, "A3"), (1, 0.5, "C4"), (1.5, 0.5, "D4"), (2, 1, "E4"),
     (3, 0.5, "G4"), (3.5, 0.5, "E4")],
    [(0, 0.5, "D4"), (0.5, 0.5, "B3"), (1, 0.5, "A3"), (1.5, 0.5, "G3"), (2, 1.5, "E3"), (3.5, 0.5, "F3")],
]
VERSE = [
    [(0, 1.5, "B4"), (1.5, 0.5, "A4"), (2, 0.5, "G4"), (2.5, 0.5, "E4"), (3, 1, "G4")],
    [(0, 1.5, "D5"), (1.5, 0.5, "B4"), (2, 1, "A4"), (3, 1, "G4")],
    [(0, 1, "C5"), (1, 1, "E5"), (2, 0.5, "D5"), (2.5, 0.5, "C5"), (3, 1, "A4")],
    [(0, 3, "B4"), (3, 1, "G4")],
    [(0, 0.5, "G4"), (0.5, 0.5, "A4"), (1, 1, "C5"), (2, 1.5, "E5"), (3.5, 0.5, "D5")],
    [(0, 1.5, "D5"), (1.5, 0.5, "B4"), (2, 1, "A4"), (3, 1, "F#4")],
    [(0, 1, "G4"), (1, 1, "B4"), (2, 1, "E5"), (3, 0.5, "F5"), (3.5, 0.5, "E5")],
    [(0, 2, "E5"), (2, 1, "B4"), (3, 1, "G4")],
]
CHORUS = [
    [(0, 1, "E5"), (1, 1, "G5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "C5")],
    [(0, 1, "D5"), (1, 1, "F#5"), (2, 1.5, "A5"), (3.5, 0.5, "F#5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "F#5"), (2, 1, "D5"), (3, 1, "B4")],
    [(0, 3, "E5"), (3, 1, "B4")],
    [(0, 1, "E5"), (1, 1, "G5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "C5")],
    [(0, 1, "D5"), (1, 1, "F#5"), (2, 1, "A5"), (3, 1, "B5")],
    [(0, 1, "G5"), (1, 1, "E5"), (2, 1, "B4"), (3, 1, "D5")],
    [(0, 2, "E5"), (2, 1, "B4"), (3, 1, "G4")],
]
SOLO = [
    sixteenths(0, ["E5", "G5", "A5", "B5"]) + [(1, 1, "D6"), (2, 0.5, "B5"), (2.5, 0.5, "A5"), (3, 1, "G5")],
    [(0, 0.5, "B5"), (0.5, 0.5, "A5"), (1, 0.5, "G5"), (1.5, 0.5, "E5"), (2, 2, "D5")],
    sixteenths(0, ["A4", "C5", "D5", "E5"]) + [(1, 1, "G5")] + sixteenths(2, ["A5", "G5", "E5", "D5"]) + [(3, 1, "C5")],
    [(0, 1.5, "B4"), (1.5, 0.5, "D5"), (2, 1, "E5"), (3, 0.5, "F5"), (3.5, 0.5, "E5")],
    [(k / 3, 1 / 3, n) for k, n in enumerate(["B5", "A5", "G5", "A5", "G5", "E5", "G5", "E5", "D5", "E5", "D5", "B4"])],
    sixteenths(0, ["D5", "E5", "G5", "A5"]) + [(1, 1, "B5")] + sixteenths(2, ["B5", "D6", "B5", "A5"]) + [(3, 1, "G5")],
    [(0, 1.5, "A5"), (1.5, 0.5, "G5"), (2, 1, "E5"), (3, 1, "C5")],
    [(0, 0.5, "B4"), (0.5, 0.5, "D5"), (1, 0.5, "E5"), (1.5, 0.5, "G5"), (2, 2, "B5")],
]

GUITAR = (midi("E2"), midi("E6"))
lead = Clip(0.002, 3, *GUITAR)          # Emily guitar through a TS9: crunch
chop = Clip(0.002, 4, *GUITAR)          # Shinyguitar electric, clean
organ = Clip(0.002, 3, midi("C3"), midi("C7"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
kit = Clip(0.002, 4)
vibes = Clip(0.003, 3, 53, 89)          # VCSL Vibraphone, soft mallets
polos = Clip(0.002, 3, 67, 97)          # VCSL Glockenspiel
sangsih = Clip(0.002, 3, 67, 97)
gong = Clip(0.0, 2, 60, 61)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10), tremolo=False):
    """Long notes on the lead are tremolo-picked: sixteenths, the way surf guitar sustains."""
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            at = T(first_bar + k) + F(pos).limit_denominator(12)
            pitch = midi(name) + shift
            accent = vel + (6 if pos == 0 else 0)
            if tremolo and dur >= 1:
                for i in range(int(dur * 4)):
                    clip.note(at + F(i, 4), F(1, 5), pitch, accent - (0 if i == 0 else 10 + (i % 2) * 4))
            else:
                clip.note(at, F(dur).limit_denominator(12) * legato, pitch, accent)


def harmony_under(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0):
    """A second part under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord))
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * F(9, 10),
                      under + shift, vel + (6 if pos == 0 else 0))


for first in (1, 25, 57):
    play(RIFF * 2, first, lead, 94, tremolo=True)
for first in (9, 41):
    play(VERSE, first, lead, 98, 0, tremolo=True)
for first in (17, 49):
    play(CHORUS, first, organ, 96)
    harmony_under(CHORUS, first, lead, 86, 0)
play(SOLO, 25, organ, 98)

def clear_of_tune(at, dur, pitches: list[int], tunes) -> list[int]:
    """A chord without any tone a step or half step from a tune note sounding over it."""
    sounding = {m % 12 for clip in tunes for t, d, ms, _ in clip.events if t < at + dur and at < t + d for m in ms}
    return [p for p in pitches if not any((p - m) % 12 in (1, 2, 10, 11) for m in sounding)]


# ---- The organ: offbeat stabs under the riff and verses -------------------------------------------------
TUNE_CLIPS = (lead,)
for n in range(1, END_BAR):
    section, chord = SECTION[n], PROG[n - 1]
    if section in ("riff", "riff3", "verse", "verse2"):
        for beat in range(4):
            at = T(n) + beat + F(1, 2)
            kept = clear_of_tune(at, F(1, 4), triad(chord, "G4"), TUNE_CLIPS)
            if kept:
                organ.note(at, F(1, 4), kept, 60 if beat % 2 else 66)


# ---- The clean guitar: chops on the offbeat in the verses and choruses ----------------------------------
for n in range(1, END_BAR):
    section, chord = SECTION[n], PROG[n - 1]
    if section in ("verse", "verse2", "chorus", "chorus2", "solo"):
        tunes = (lead, organ) if section.startswith("chorus") or section == "solo" else (lead,)
        for beat in range(4):
            at = T(n) + beat + F(1, 2)
            kept = clear_of_tune(at, F(1, 5), triad(chord, "E4"), tunes)
            if kept:
                chop.note(at, F(1, 5), kept, 82 if beat % 2 else 76)

# ---- The gamelan ------------------------------------------------------------------------------------------
#: The core melody, a note a beat; the strong beats are chord tones.
CORE = [["E4", "C4", "E4", "A4"], ["G4", "B4", "E4", "G4"], ["F4", "C5", "A4", "C5"], ["B4", "G4", "E4", "B4"],
        ["C5", "A4", "E4", "C5"], ["B4", "E5", "G4", "B4"], ["A4", "F4", "C5", "F4"], ["E4", "G4", "B4", "E4"]]
PELOG_KEYS = [p for p in range(67, 98) if p % 12 in PELOG]
for k, bar in enumerate(CORE):
    n = 33 + k
    t = T(n)
    for beat, name in enumerate(bar):
        vibes.note(t + beat, F(9, 10), midi(name) + 12, 86 if beat in (0, 2) else 76)
        # The interlocking pair: four sixteenths from the core note an octave up, climbing the pelog set and back.
        home = midi(name) + 24
        i = min(range(len(PELOG_KEYS)), key=lambda j: abs(PELOG_KEYS[j] - home))
        i = min(i, len(PELOG_KEYS) - 3)
        figure = [PELOG_KEYS[i], PELOG_KEYS[i + 1], PELOG_KEYS[i + 2], PELOG_KEYS[i + 1]]
        for s, pitch in enumerate(figure):
            (polos if s % 2 == 0 else sangsih).note(t + beat + F(s, 4), F(1, 5), pitch, 80 - (6 if s % 2 else 0))
for n in (33, 37):
    gong.note(T(n), F(8), GONG, 104)
    gong.note(T(n + 2), F(4), KEMPUL, 88)
gong.note(T(41), F(6), GONG, 96)  # the gong that closes the last cycle is the downbeat of the verse

# ---- Bass ----------------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    r = root(chord)
    if section == "gamelan":
        for pos, step, vel in ((0, 0, 100), (1.5, 7, 84), (2, 12, 90), (3, 7, 84)):
            bass.note(t + F(pos), F(2, 5), r + step, vel)
        continue
    for k in range(8):
        step = (0, 0, 7, 0, 12, 0, 7, 10 if chord.endswith("m") else 9)[k] if section.startswith("riff") else (0, 0, 0, 0, 7, 7, 12, 7)[k]
        bass.note(t + F(k, 2), F(2, 5), r + step, 100 if k == 0 else (92 if k % 2 == 0 else 84))

# ---- Kit ------------------------------------------------------------------------------------------------
FILL = [(2, SNARE), (2.25, SNARE), (2.5, TOM1), (2.75, TOM1), (3, TOM2), (3.25, TOM3), (3.5, FLOOR), (3.75, FLOOR)]
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    first_of_section = any(n == a for _, a, _ in FORM)
    if section == "gamelan":
        for pos, drum, vel in ((0, FLOOR, 88), (1, TOM3, 72), (1.5, TOM3, 66), (2, FLOOR, 84), (3, TOM2, 72),
                               (3.5, TOM1, 68)):
            kit.note(t + F(pos), F(1, 8), drum, vel)
        kit.note(t, F(1, 8), KICK, 100)
        continue
    loud = 92 if section.startswith("chorus") or section == "solo" else 86
    if first_of_section and section != "verse2":
        kit.note(t, F(2), CRASH, loud + 22)
    for pos in (0, 1.5, 2):
        kit.note(t + F(pos), F(1, 8), KICK, loud + (12 if pos == 0 else 4))
    fill = n % 8 == 0
    kit.note(t + 1, F(1, 8), SNARE, loud + 14)
    if not fill:
        kit.note(t + 3, F(1, 8), SNARE, loud + 16)
    # The riff pounds the floor tom in eighths; elsewhere the ride.
    pulse = FLOOR if section.startswith("riff") else (RIDE if section.startswith("chorus") or section == "solo" else HAT)
    for k in range(8):
        if fill and k >= 4:
            break
        if first_of_section and k == 0:
            continue
        kit.note(t + F(k, 2), F(1, 8), pulse, loud - (14 if k % 2 else 4) - (8 if pulse == FLOOR else 0))
    if fill:
        for pos, drum in FILL:
            kit.note(t + F(pos), F(1, 8), drum, loud + 2 + int(pos * 3))

for clip in (lead, chop, organ, bass, kit, vibes, polos, sangsih, gong):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


STRUCK = "Idiophones/Struck Idiophones"
EMILY = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
SHINY = "controls: {100: 0, 107: 0}, instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": -7.0, "chop": 4.0, "organ": -5.0, "bass": 6.0, "kit": 4.0, "vibes": 6.0, "glock": 10.0, "gong": 4.0}
ENERGY = {"riff": 0.85, "verse": 0.8, "chorus": 0.9, "solo": 0.9, "gamelan": 0.65, "verse2": 0.8, "chorus2": 0.95,
          "riff3": 0.85}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.8, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


#: The lead's crunch: The Iron Toccata's TS9 alone, no preamp, then a slapback.
CRUNCH = """        - processor: pedalboard
          effects:
            - {effect: gain, gain_db: 8.0}
            - {effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.7
          params: {fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.6, BYPASS: 1.0}
        - {processor: lowpass, cutoff_hz: 6000}
        - processor: pedalboard
          effects:
            - {effect: delay, delay_ms: 110, feedback: 0.1, mix: 0.16}
"""
PERC_COMP = "        - {processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 2.0, release_ms: 80.0, makeup_db: 0.0, knee_db: 4.0}\n"

score = f"""schema: ambition.musicir.v3
id: history_southeast_asia_bronze_and_rain
title: Bronze and Rain
description: >-
  The Southeast Asia floor of the History dimension, from Sulawesi and Dong
  Son to Srivijaya and Angkor: surf-garage rock as Phnom Penh's sixties bands
  played it, with a gamelan in the middle. A crunchy tremolo-picked lead
  guitar, a clean guitar on the offbeats, a combo organ with the chorus and a
  solo, a driving bass and a floor-tom kit; the bridge is a big gong, a
  vibraphone core and two interlocking glockenspiels. E minor with a pelog F,
  152 BPM. Generated by dev/compose_history_southeast_asia_bronze_and_rain.py:
  edit that, not this file.
notes:
  - 'Jon, 2026-11-03: "I also think we will want new music for different locations in the history dimension." This cue plays on the Southeast Asia floor.'
  - 'Form: riff 1-8, verse 9-16, chorus 17-24, solo 25-32, gamelan 33-40, verse2 41-48, chorus2 49-56, riff3 57-64. The riff runs across the loop point (57-64 then 1-8).'
  - 'Every melody is original. The first version (a slow gamelan study with a recorder) is scores/archive/history_southeast_asia_bronze_and_rain_v1.music.yaml.'
seed: 802
timebase: {{ppq: 960}}
meter: 4/4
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
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 106, pan: 50, expression: 110, {EMILY}}}
  - {{name: chop, group: chop, program: clean_guitar, volume: 100, pan: 84, expression: 104, {SHINY}}}
  - {{name: organ, group: organ, program: drawbar_organ, volume: 96, pan: 42, expression: 100, {surge("Luna/Organs/Leslied Organ")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: vibes, group: vibes, program: vibraphone, volume: 100, pan: 70, expression: 104, {vcsl(STRUCK + "/Vibraphone - Soft Mallets")}}}
  - {{name: polos, group: glock, program: glockenspiel, volume: 96, pan: 40, expression: 100, {vcsl(STRUCK + "/Glockenspiel")}}}
  - {{name: sangsih, group: glock, program: glockenspiel, volume: 96, pan: 88, expression: 100, {vcsl(STRUCK + "/Glockenspiel")}}}
  - {{name: gong, group: gong, is_drum: true, volume: 104, pan: 64, expression: 106, {vcsl(STRUCK + "/Gong 1")}}}
parts:
{part("lead_part", "lead", lead)}
{part("chop_part", "chop", chop)}
{part("organ_part", "organ", organ)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("vibes_part", "vibes", vibes)}
{part("polos_part", "polos", polos)}
{part("sangsih_part", "sangsih", sangsih)}
{part("gong_part", "gong", gong)}
processing:
  groups:
{chain("lead", 100, 0.22, 1.6, CRUNCH)}
{chain("chop", 150, 0.24, 1.6)}
{chain("organ", 120, 0.12, 1.2)}
{chain("bass", 35, 0, 0)}
{chain("kit", 30, 0.1, 1.0)}
{chain("vibes", 150, 0.2, 1.6)}
{chain("glock", 300, 0.16, 1.4, PERC_COMP)}
{chain("gong", 30, 0.12, 2.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -2.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [chop, bass, kit, gong]
    tune: [lead, organ, vibes, glock]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
