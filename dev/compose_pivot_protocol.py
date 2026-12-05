"""Pivot Protocol: the keynote funk of a startup that pivots without changing. Writes its MusicIR v3 score:

    python3 dev/compose_pivot_protocol.py scores/active/pivot_protocol.music.yaml

Jon gave the first version 2.2 ("Has that weird llm-y melody") and the
second, electroclash on Surge synths that modulated into a new key every
eight bars (scores/archive/pivot_protocol_v2.music.yaml), 2.3: "I don't
like the instruments used. It doesn't feel good at all. It's still bleh,
moves around to much." So this one stays put and plays real instruments:
the slick funk a startup walks on stage to, A Dorian at 108, an alto sax
hook doubled by trumpets, chicken-scratch guitar, a Rhodes, a syncopated
bass, a tight kit. The pivot is now one joke, once: after the bridge the
whole band stops dead for a bar (the company announces its pivot), and then
plays exactly the same groove again.

108 BPM, 4/4. A Dorian. 40 bars, 1:29; the whole file loops.
  intro    1-4    guitar and kit
  deck     5-12   the hook on sax, the vamp on A minor and D
  traction 13-20  the hook, brass stabs answering
  roadmap  21-28  the bridge: F, G, E minor, A minor, the sax singing
  pivot    29     the band stops; one honk
  deck2    30-37  the same groove, with trumpets on the hook
  tag      38-40  the vamp, back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 108
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120509)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, CRASH = 36, 38, 42, 46, 49
TOMS = (48, 47, 45, 41)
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


FORM = [("intro", 1, 5), ("deck", 5, 13), ("traction", 13, 21), ("roadmap", 21, 29), ("pivot", 29, 30),
        ("deck2", 30, 38), ("tag", 38, 41)]
END_BAR = 41
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
VAMP = ["Am7", "D9"] * 4
HARMONY = {"intro": ["Am7", "D9", "Am7", "D9"], "deck": VAMP, "traction": VAMP,
           "roadmap": ["Fmaj7", "G6", "Em7", "Am7", "Fmaj7", "G6", "Bm7b5", "E7"], "pivot": ["E7"],
           "deck2": VAMP, "tag": ["Am7", "D9", "E7"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Am7": ("A", "C", "E", "G"), "D9": ("D", "F#", "A", "C", "E"), "Fmaj7": ("F", "A", "C", "E"),
         "G6": ("G", "B", "D", "E"), "Em7": ("E", "G", "B", "D"), "Bm7b5": ("B", "D", "F", "A"),
         "E7": ("E", "G#", "B", "D")}

#: The hook (four bars) over the vamp. (bar, beat, beats, note)
HOOK = [
    (0, 0, F(1, 2), "E4"), (0, F(1, 2), F(1, 4), "G4"), (0, F(3, 4), F(3, 4), "A4"), (0, F(3, 2), F(1, 2), "G4"),
    (0, 2, F(1, 2), "E4"), (0, F(5, 2), F(1, 2), "D4"), (0, 3, F(3, 4), "E4"), (0, F(15, 4), F(1, 4), "G4"),
    (1, 0, F(1, 2), "F#4"), (1, F(1, 2), F(1, 2), "A4"), (1, 1, F(1, 2), "C5"), (1, F(3, 2), 1, "B4"),
    (1, F(5, 2), F(1, 2), "A4"), (1, 3, 1, "F#4"),
    (2, 0, F(1, 2), "E4"), (2, F(1, 2), F(1, 4), "G4"), (2, F(3, 4), F(3, 4), "A4"), (2, F(3, 2), F(1, 2), "G4"),
    (2, 2, F(1, 2), "E4"), (2, F(5, 2), F(1, 2), "D4"), (2, 3, F(3, 4), "E4"), (2, F(15, 4), F(1, 4), "G4"),
    (3, 0, F(1, 2), "F#4"), (3, F(1, 2), F(1, 2), "A4"), (3, 1, F(1, 2), "C5"), (3, F(3, 2), F(1, 2), "D5"), (3, 2, 2, "E5"),
]
#: The roadmap (eight bars), sung on the sax.
ROADMAP = [
    (0, 0, F(3, 2), "A4"), (0, F(3, 2), F(1, 2), "C5"), (0, 2, 2, "E5"),
    (1, 0, F(3, 2), "D5"), (1, F(3, 2), F(1, 2), "B4"), (1, 2, 2, "G4"),
    (2, 0, 1, "B4"), (2, 1, F(1, 2), "D5"), (2, F(3, 2), F(1, 2), "E5"), (2, 2, 2, "G5"),
    (3, 0, 3, "E5"), (3, 3, 1, "C5"),
    (4, 0, F(3, 2), "C5"), (4, F(3, 2), F(1, 2), "E5"), (4, 2, 2, "A5"),
    (5, 0, F(3, 2), "B4"), (5, F(3, 2), F(1, 2), "D5"), (5, 2, 2, "E5"),
    (6, 0, 2, "D5"), (6, 2, 2, "F5"),
    (7, 0, 2, "G#4"), (7, 2, 1, "B4"), (7, 3, 1, "D5"),
]

sax = Clip(0.004, 3, midi("A2"), midi("C6"))
trumpets = Clip(0.003, 3, midi("E4"), midi("E6"))
trombones = Clip(0.004, 3, midi("E2"), midi("F4"))
guitar = Clip(0.003, 3, midi("E3"), midi("A5"))
rhodes = Clip(0.004, 3, midi("C3"), midi("C6"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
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


def clear(voicing: list[int], n: int) -> list[int]:
    sung = SUNG.get(n, set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


def shell(chord: str, lo: str, hi: str, count: int = 3) -> list[int]:
    out: list[int] = []
    for p in tones(chord, midi(lo), midi(hi)):
        if p % 12 != NOTE[CHORD[chord][0]] and p % 12 not in {q % 12 for q in out}:
            out.append(p)
    return out[:count]


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("deck", "traction", "deck2"):
        for k in (0, 4):
            melody(sax, a + k, HOOK, 96)
            if name == "deck2":
                melody(trumpets, a + k, HOOK, 88, 12, F(4, 5), mark=False)
            if name == "traction":  # the brass answers the hook's held bars
                for bar in (1, 3):
                    chord = PROG[a + k + bar - 1]
                    for beat in (F(5, 2), F(7, 2)):
                        trumpets.note(T(a + k + bar) + beat, F(1, 4), shell(chord, "F4", "F5"), 94)
                        trombones.note(T(a + k + bar) + beat, F(1, 4), shell(chord, "G2", "G3"), 90)
    if name == "roadmap":
        melody(sax, a, ROADMAP, 92, legato=F(19, 20))
        for k in range(8):
            trombones.note(T(a + k), F(39, 10), shell(PROG[a + k - 1], "G2", "G3"), 64)
    if name == "pivot":
        sax.note(T(a), F(3, 4), midi("E4"), 110)
        trumpets.note(T(a), F(1, 2), [midi("G#4"), midi("B4"), midi("D5")], 100)
        trombones.note(T(a), F(1, 2), [midi("E2"), midi("B2"), midi("D3")], 100)

# ---- The band --------------------------------------------------------------------------------------
BASS_RIFF = [(0, F(3, 4), 0), (F(3, 4), F(1, 4), 0), (F(3, 2), F(1, 2), 7), (2, F(1, 4), 10), (F(5, 2), F(1, 2), 12),
             (3, F(1, 2), 10), (F(7, 2), F(1, 2), 7)]
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E1")
    r = r + 12 if r < midi("A1") else r
    if section == "pivot":
        bass.note(t, F(1, 2), root_at("E7", "E1") + 12, 104)
        guitar.note(t, F(1, 4), shell("E7", "E3", "D4"), 96)
        kit.note(t, F(1, 2), KICK, 110)
        kit.note(t, F(2), CRASH, 104)
        for i, tom in enumerate(TOMS):  # and back in
            kit.note(t + 3 + F(i, 4), F(1, 4), tom, 90 + 4 * i)
        continue
    vamp = chord in ("Am7", "D9")
    # The guitar: chicken-scratch sixteenths, the chord on the accents.
    if section != "intro" or k >= 0:
        v = clear(shell(chord, "E3", "E4"), n)
        for s in range(16):
            pos = F(s, 4)
            accent = s in (0, 3, 6, 10, 13)
            guitar.note(t + pos, F(1, 8) if not accent else F(1, 5), v, 84 if accent else 46)
    if section == "intro" and k < 2:
        pass
    elif vamp or section == "tag":
        for beat, length, semis in BASS_RIFF:
            key = r + semis
            if semis == 10 and chord == "E7":
                key = r + 10
            bass.note(t + beat, length, key, 98 if beat == 0 else 84)
    else:
        for i in range(8):
            bass.note(t + F(i, 2), F(2, 5), r + (7 if i in (3, 7) else 0), 94 if i % 2 == 0 else 80)
    # The Rhodes: a stab on one and a push on the "and" of two; held in the bridge.
    if section in ("deck", "traction", "deck2", "tag") or (section == "intro" and k >= 2):
        rv = clear(shell(chord, "G3", "G4", 4), n)
        rhodes.note(t, F(1, 2), rv, 74)
        rhodes.note(t + F(3, 2), F(3, 4), rv, 68)
    elif section == "roadmap":
        rhodes.note(t, F(39, 10), clear(shell(chord, "G3", "G4", 4), n), 66)

    # ---- The kit ----
    for s in range(16):
        pos = F(s, 4)
        vel = 74 if s % 4 == 0 else (60 if s % 2 == 0 else 44)
        kit.note(t + pos, F(1, 6), OPEN_HAT if s == 14 else HAT, vel)
    if section == "intro" and k < 2:
        kit.note(t, F(1, 2), KICK, 90)
        kit.note(t + 2, F(1, 2), KICK, 84)
        continue
    for pos in (0, F(3, 4), F(5, 2)):
        kit.note(t + pos, F(1, 2), KICK, 100 if pos == 0 else 86)
    for pos in (1, 3):
        kit.note(t + pos, F(1, 2), SNARE, 100)
    for pos in (F(7, 4), F(13, 4), F(15, 4)):
        kit.note(t + pos, F(1, 6), SNARE, 40)
    if section in ("traction", "deck2"):
        for pos in (1, 3):
            claps.note(t + pos + F(1, 48), F(1, 2), CLAP if pos == 1 else CLAP_2, 88)
    if k == 0 and section != "intro":
        kit.note(t, F(2), CRASH, 96)

ALL = {"sax": sax, "trumpets": trumpets, "trombones": trombones, "guitar": guitar, "rhodes": rhodes, "bass": bass,
       "kit": kit, "claps": claps}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


SHINY = glob("**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz")
BABY_BLUE = glob("**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz")
CLAPS = glob("**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Claps.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"sax": 4.0, "trumpets": 7.0, "trombones": 6.0, "guitar": 2.5, "rhodes": -1.0, "bass": 2.0, "kit": 4.5,
        "claps": 12.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


SAX_CHAIN = f"""    sax:
      chain:
        - {{processor: highpass, cutoff_hz: 140}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 3000, q: 0.7, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 2.5, attack_ms: 8.0, release_ms: 120.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.18, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["sax"]}}}
        - {{processor: balance, position: 0.05}}"""

GUITAR_CHAIN = f"""    guitar:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.3, Tone: 0.55, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 160}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2600, q: 0.8, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 3.0, attack_ms: 4.0, release_ms: 80.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.0}}
        - {{processor: gain, gain_db: {GAIN["guitar"]}}}
        - {{processor: balance, position: -0.4}}"""

CLAPS_CHAIN = f"""    claps:
      chain:
        - {{processor: highpass, cutoff_hz: 200}}
        - {{processor: compressor, threshold_db: -26.0, ratio: 6.0, attack_ms: 0.5, release_ms: 60.0, makeup_db: 0.0}}
        - {{processor: reverb, wet: 0.22, decay_seconds: 1.3}}
        - {{processor: gain, gain_db: {GAIN["claps"]}}}"""

ENERGY = {"intro": 0.5, "deck": 0.75, "traction": 0.85, "roadmap": 0.65, "pivot": 0.2, "deck2": 0.95, "tag": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: pivot_protocol
title: Pivot Protocol
description: >-
  The keynote funk of a startup that pivots without changing: A Dorian at
  108 BPM, an alto sax hook doubled by trumpets, chicken-scratch guitar, a
  Rhodes, a syncopated bass, a tight kit and claps; a bridge on F, G and E
  minor, then the band stops dead for one bar (the pivot) and plays exactly
  the same groove again. Generated by dev/compose_pivot_protocol.py: edit
  that, not this file.
notes:
  - 'Form: intro 1-4, deck 5-12, traction 13-20, roadmap 21-28, pivot 29, deck2 30-37, tag 38-40; the whole file loops.'
  - 'Every melody here is original. The earlier versions are scores/archive/pivot_protocol_v1.music.yaml and _v2.'
seed: 2026120509
timebase: {{ppq: 960}}
meter: 4/4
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
  - {{name: sax, group: sax, program: alto_sax, volume: 104, pan: 66, expression: 110, {sfz("winds.tenor_sax")}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 98, pan: 76, expression: 104, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 98, pan: 52, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 100, pan: 36, expression: 104, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 98, pan: 80, expression: 102, {sfz("epiano.rhodes")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 110, pan: 64, expression: 112, {BABY_BLUE}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: claps, group: claps, is_drum: true, volume: 100, pan: 58, expression: 104, {CLAPS}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{SAX_CHAIN}
{chain("trumpets", 250, 0.18, 1.4, 7000, 0.3)}
{chain("trombones", 80, 0.18, 1.4, 4500, -0.2)}
{GUITAR_CHAIN}
{chain("rhodes", 120, 0.16, 1.4, 6000, 0.3)}
{chain("bass", 35, 0.04, 1.0, 3500)}
{chain("kit", 30, 0.1, 1.0, 9000)}
{CLAPS_CHAIN}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -2.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.0, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, rhodes, bass, kit, claps]
    tune: [sax, trumpets, trombones]
  sections:
    - {{id: keynote, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
