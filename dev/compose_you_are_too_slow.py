"""You Are Too Slow: Sanic's speedway, act 1. Writes its MusicIR v3 score:

    python3 dev/compose_you_are_too_slow.py scores/active/you_are_too_slow.music.yaml

Fast, bright fusion rock for a hedgehog who will not wait. The first version
(scores/archive/you_are_too_slow_v1.music.yaml, a General MIDI score) had
two good cells, the dash hook (an E major arch that turns on F# and leaps to
B) and the taunt reply (up a fourth and back, then to the octave), but it
was one 16-bar loop of E B A B with square and calliope leads. Jon (4.4):
"Its a song. I wouldn't ship it or write home about it." Here the cells
are the tune of a form with somewhere to go: an overdriven guitar on the
hook, a brass section that answers it and hits the springs, clean funk
chops, a slap-busy bass on the old root, octave and fifth pattern, a
glockenspiel turn at the phrase ends, and a bridge in C# minor before the
hook comes back twinned in thirds.

160 BPM, 4/4. E major. 44 bars, 1:06; the whole file loops.
  intro      1-4    kit fill, bass run, brass hits
  dash       5-20   the hook on guitar, the taunt in the brass, funk chops
  bridge    21-28   C#m A B G#m, C#m A F# B: the taunt traded with the brass
  dash2     29-44   the hook twinned, brass punches, the crash on every four
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 160
OUT = Path(sys.argv[1])
rng = random.Random(2026070602)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, FLOOR, MID, HIGH, SPLASH = 36, 38, 42, 46, 49, 51, 41, 45, 48, 55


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
        keys = [pitches] if isinstance(pitches, int) else list(pitches)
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


FORM = [("intro", 1, 5), ("dash", 5, 21), ("bridge", 21, 29), ("dash2", 29, 45)]
END_BAR = 45
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
DASH = ["E", "B", "A", "B"] * 4
HARMONY = {"intro": ["E", "E", "A", "B"], "dash": DASH, "bridge": ["C#m", "A", "B", "G#m", "C#m", "A", "F#", "B"],
           "dash2": DASH[:12] + ["A", "B", "E", "E"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"E": ("E", "G#", "B"), "B": ("B", "D#", "F#"), "A": ("A", "C#", "E"), "C#m": ("C#", "E", "G#"),
         "G#m": ("G#", "B", "D#"), "F#": ("F#", "A#", "C#")}
E_MAJOR = [NOTE[n] for n in ("E", "F#", "G#", "A", "B", "C#", "D#")]

#: The dash hook, from E4: an arch that turns on F# and leaps to B for the next bar. (semitones, beats)
HOOK = list(zip([0, 4, 7, 9, 7, 4, 2, 4, 7, 4, 2, 7],
                [F(1, 4), F(1, 4), F(1, 2), F(1, 4), F(1, 4), F(1, 2), F(1, 4), F(1, 4), F(1, 2), F(1, 2), F(1, 2),
                 F(1, 2)]))
#: The taunt reply, from B3: up a fourth and back, then up to the octave.
TAUNT = list(zip([0, 2, 5, 7, 5, 2, 0, -2, 0, 5, 7, 12],
                 [F(1, 4), F(1, 4), F(1, 2), F(1, 2), F(1, 4), F(1, 4), F(1, 2), F(1, 2), F(1, 4), F(1, 4), F(1, 2),
                  F(1, 2)]))
#: The glockenspiel's turn at a phrase end, from E6.
TURN = list(zip([0, 7, 12, 7, 14, 12, 7, 4], [F(1, 8), F(1, 8), F(3, 16), F(3, 16), F(1, 8), F(1, 8), F(3, 16),
                                              F(5, 16)]))
#: The bass pattern: root, octave and fifth in a sprint. (offset, beat, length)
BASS_RUN = [(0, 0, F(1, 4)), (0, F(1, 2), F(1, 6)), (12, F(3, 4), F(1, 6)), (7, 1, F(1, 4)), (0, F(3, 2), F(1, 4)),
            (12, 2, F(1, 6)), (7, F(9, 4), F(1, 6)), (12, F(5, 2), F(1, 4)), (7, 3, F(1, 4)), (12, F(7, 2), F(1, 4))]

lead = Clip(0.002, 3, midi("E3"), midi("A5"))
twin = Clip(0.002, 3, midi("E3"), midi("A5"))
chops = Clip(0.002, 4, midi("E3"), midi("E5"))
trumpets = Clip(0.003, 3, midi("E4"), midi("C6"))
bones = Clip(0.003, 3, midi("E2"), midi("F4"))
glock = Clip(0.0, 2, midi("G5"), midi("C8"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
kit = Clip(0.002, 4, 35, 59)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def run(clip: Clip, start: F, cell, base: int, vel: int, gate=F(3, 4), twin_clip: Clip | None = None):
    at = start
    for iv, length in cell:
        pitch = base + iv
        clip.note(at, length * gate, pitch, vel + (8 if (at - start) % 1 == 0 else 0))
        if twin_clip is not None:
            below = pitch - 1
            steps = 0
            while steps < 2:  # the diatonic third below, in E major
                if below % 12 in E_MAJOR:
                    steps += 1
                    if steps == 2:
                        break
                below -= 1
            twin_clip.note(at, length * gate, below, vel - 10)
        at += length


def stab(n: int, at, chord: str, vel: int, length=F(1, 3)):
    """The brass section's hit: trumpets on the top three tones, trombones on the root and fifth."""
    top = tones(chord, midi("G#4"), midi("B5"))[:3]
    trumpets.note(T(n) + at, length, top, vel)
    low = tones(chord, midi("E2"), midi("E4"))
    root = next(p for p in low if p % 12 == NOTE[CHORD[chord][0]])
    bones.note(T(n) + at, length, [root, root + 7], vel - 6)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name in ("dash", "dash2"):
        for k in range(0, b - a, 4):
            n = a + k
            run(lead, T(n), HOOK, midi("E4"), 96 if name == "dash2" else 90,
                twin_clip=twin if name == "dash2" else None)
            run(trumpets, T(n + 2), TAUNT, midi("B4"), 82 if name == "dash" else 88, gate=F(2, 3))
            if k % 8 == 4:
                run(glock, T(n + 3) + 3, TURN, midi("E6"), 70)
    if name == "bridge":
        # The taunt traded: the guitar asks from C# (the shape stays inside E major), the brass answers;
        # then the guitar alone into the B. The guitar's taunt stops short of the bar line, clear of the stab.
        run(lead, T(a), TAUNT[:-1], midi("C#4"), 90)
        run(trumpets, T(a + 2), TAUNT, midi("B4"), 84, gate=F(2, 3))
        run(lead, T(a + 4), TAUNT[:-1], midi("C#4"), 94)
        run(lead, T(a + 6), HOOK[:8], midi("F#4"), 96)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    root_name = CHORD[chord][0]
    r = next(p for p in range(midi("E1"), midi("E1") + 12) if p % 12 == NOTE[root_name])
    if r < midi("G1"):
        r += 12
    last_bar = any(b == n + 1 for _, _, b in FORM)
    # The bass sprint; in the intro it climbs the first two bars on roots alone.
    for off, at, length in BASS_RUN:
        if section == "intro" and n <= 2 and off != 0:
            continue
        key = r + off
        if key > midi("G3"):
            key -= 12
        bass.note(t + at, length, key, 96 if at % 1 == 0 else 84)
    # The funk chops: a triad on the off-sixteenths, from the dash on.
    if section != "intro":
        nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
        for at, vel in ((F(1, 2), 76), (F(5, 4), 68), (F(5, 2), 78), (F(13, 4), 68), (F(15, 4), 72)):
            # The last chop pushes: it is the next bar's chord, with the brass and the hook's pickup.
            triad = tones(nxt if at == F(15, 4) else chord, midi("G#3"), midi("E5"))[:3]
            chops.note(t + at, F(1, 6), triad, vel)
    # The springs: brass hits on the and of four into the turn of a phrase, and stabs in the bridge.
    if section == "intro":
        if n in (3, 4):
            for at in (0, F(3, 2), 3):
                stab(n, at, chord, 96)
    elif section == "bridge":
        stab(n, 0, chord, 92)
        if k % 2 == 1:
            stab(n, F(3, 2), chord, 86)
    elif k % 4 == 3:
        stab(n, F(7, 2), PROG[n] if n < END_BAR - 1 else PROG[0], 98, F(1, 2))
    if section == "dash2" and k % 4 == 1:
        stab(n, 2, chord, 90)
    # The kit: a sprint groove, kick pushes, snare on two and four, sixteenth hats in the bridge.
    if section == "intro" and n <= 2:
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), HAT, 70 if i % 2 == 0 else 54)
        kit.note(t, F(1, 2), KICK, 100)
        if n == 2:
            for j, drum in enumerate([SNARE, SNARE, HIGH, HIGH, MID, MID, FLOOR, FLOOR]):
                kit.note(t + 2 + F(j, 4), F(1, 4), drum, 82 + 4 * j)
        continue
    for at in (0, F(3, 4), F(3, 2), 2, F(11, 4), F(7, 2)):
        kit.note(t + at, F(1, 2), KICK, 108 if at == 0 else 92)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 2), SNARE, 104)
    if section == "bridge":
        for i in range(16):
            kit.note(t + F(i, 4), F(1, 8), HAT, 72 if i % 4 == 0 else 52)
    else:
        for i in range(8):
            kit.note(t + F(i, 2), F(1, 4), RIDE if section == "dash2" else HAT, 76 if i % 2 == 0 else 58)
        kit.note(t + F(7, 4), F(1, 4), OPEN_HAT, 64)
    if k == 0 or (section == "dash2" and k % 4 == 0):
        kit.note(t, F(2), CRASH, 104)
    if last_bar:
        for j, drum in enumerate([SNARE, SNARE, SNARE, HIGH, MID, MID, FLOOR, FLOOR]):
            kit.note(t + 2 + F(j, 4), F(1, 4), drum, 84 + 4 * j)

for clip in (lead, twin, chops, trumpets, bones, glock, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
BLACK = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"
GLOCK = "instrument_backend: {kind: sfz, sfz_glob: '**/Virtual-Playing-Orchestra3/Percussion/glockenspiel.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 9.0, "twin": 5.0, "chops": -2.0, "trumpets": 3.0, "bones": 4.0, "glock": 7.0, "bass": 0.0, "kit": -4.0}

HIGH_GAIN = """        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 6.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.62
          params: {{fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.66
          params: {{P6v: 0.82, Middle: 0.6, Bass: 0.5, Treble: 0.56, WET_DRY: 66.0, GAIN: -1.0}}
        - {{processor: highpass, cutoff_hz: 120}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 3000, q: 0.8, db: -5.5}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 4400}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 7.0, release_ms: 90.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 281, feedback: 0.16, mix: 0.1}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

CLEAN = """        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.3, Tone: 0.6, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 200}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2800, q: 0.8, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5500}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 3.0, attack_ms: 4.0, release_ms: 80.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.1, decay_seconds: 1.0}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""


def plain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: 0.8, loopable: true, role: '{name}'}}"
    for (name, a, b), e in zip(FORM, (0.75, 0.85, 0.8, 0.95)))

score = f"""schema: ambition.musicir.v3
id: you_are_too_slow
title: You Are Too Slow
description: >-
  Sanic's speedway: fast, bright fusion rock in E major at 160 BPM. The dash
  hook on an overdriven guitar, the taunt reply in a brass section that also
  hits the springs, clean funk chops, a sprinting bass, a glockenspiel turn
  at the phrase ends, a bridge in C# minor, and the hook back twinned in
  thirds. Generated by dev/compose_you_are_too_slow.py: edit that, not this
  file.
notes:
  - 'Form: intro 1-4, dash 5-20, bridge 21-28, dash2 29-44; the whole file loops.'
  - 'The dash hook and the taunt reply are the first version''s cells; every melody is original.'
seed: 2026070602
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
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 104, pan: 58, expression: 112, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: twin, group: twin, program: overdrive_guitar, volume: 104, pan: 74, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: chops, group: chops, program: clean_guitar, volume: 102, pan: 30, expression: 108, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 104, pan: 80, expression: 108, {sfz("orchestra.trumpets_staccato")}}}
  - {{name: bones, group: bones, program: trombone, volume: 102, pan: 44, expression: 106, {sfz("orchestra.trombones_staccato")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 88, expression: 100, {GLOCK}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 114, pan: 64, expression: 114, {sfz("bass.growly")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 116, pan: 64, expression: 114, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("twin_part", "twin", twin)}
{part("chops_part", "chops", chops)}
{part("trumpets_part", "trumpets", trumpets)}
{part("bones_part", "bones", bones)}
{part("glock_part", "glock", glock)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
    lead:
      chain:
{HIGH_GAIN.format(gain=GAIN["lead"], pos=-0.05)}
    twin:
      chain:
{HIGH_GAIN.format(gain=GAIN["twin"], pos=0.4)}
    chops:
      chain:
{CLEAN.format(gain=GAIN["chops"], pos=-0.45)}
{plain("trumpets", 250, 0.18, 1.6, 4200, 0.3)}
{plain("bones", 70, 0.16, 1.6, 0, -0.25)}
{plain("glock", 400, 0.3, 2.2, 8000, 0.5)}
{plain("bass", 35, 0.04, 1.0, 4000)}
{plain("kit", 30, 0.1, 1.2, 11000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 12.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [chops, bass, kit]
    tune: [lead, twin, trumpets, bones, glock]
  sections:
    - {{id: speedway, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
