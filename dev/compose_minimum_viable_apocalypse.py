"""Minimum Viable Apocalypse: the end of the world, shipped early. Writes its MusicIR v3 score:

    python3 dev/compose_minimum_viable_apocalypse.py scores/active/minimum_viable_apocalypse.music.yaml

The first version (scores/archive/minimum_viable_apocalypse_v1.music.yaml, a
General MIDI score) was slow 6/8 industrial sludge on organ and doom bass;
Jon gave it 4.0: "Pretty bleh. The Eq levels are way off I think." The
title is a startup joke, so the cue tells it: the apocalypse ships first as
a minimum viable product, a doom motif on a Game Boy with a chip kick and
snare, eight bars of prototype. Then v1.0 launches and the real thing
crashes in on the same motif: a down-tuned riff, a growling bass, a kit,
a men's choir, timpani, and the Game Boy still playing on top because
nobody removed it. It scales (the women's choir, trombones, a Neapolitan
E-flat), has an outage (everything drops but the chip and a stuck chord),
and closes with a post-mortem in which the band lands, for once, on D major:
lessons were learned.

132 BPM, 4/4. D minor. 36 bars, 1:05; the whole file loops.
  mvp         1-8    the prototype: Game Boy motif, chip kick and snare
  launch      9-16   v1.0: the riff, bass, kit, men's choir, timpani; the chip stays
  scale      17-24   women's choir, trombones, double kick; the Neapolitan
  outage     25-28   only the chip and a stuck chord, then a fill
  postmortem 29-36   everyone; it ends on D major, back to the prototype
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
rng = random.Random(2026120511)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, RIDE, CRASH, CHINA = 36, 38, 42, 46, 51, 49, 52
TOMS = (48, 47, 45, 41)
CHIP_KICK, CHIP_SNARE = 36, 38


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


FORM = [("mvp", 1, 9), ("launch", 9, 17), ("scale", 17, 25), ("outage", 25, 29), ("postmortem", 29, 37)]
END_BAR = 37
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
CYCLE = ["Dm", "Bb", "Gm", "A7"]
HARMONY = {"mvp": CYCLE * 2, "launch": CYCLE * 2, "scale": CYCLE + ["Bb", "Gm", "Eb", "A7"],
           "outage": ["Dm", "Dm", "Dm", "A7"], "postmortem": CYCLE + ["Dm", "Bb", "A7", "D"]}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ("D", "F", "A"), "Bb": ("Bb", "D", "F"), "Gm": ("G", "Bb", "D"), "A7": ("A", "C#", "E", "G"),
         "Eb": ("Eb", "G", "Bb"), "D": ("D", "F#", "A")}
DOOM = [(0, 1), (1, F(1, 2)), (F(3, 2), F(1, 2)), (2, 1), (3, 1)]  # DUM da-da DUM DUM
#: The motif: a bell on D over each chord, then the chord answering. (note per DOOM slot)
MOTIF = {"Dm": ["D5", "D5", "F5", "A5", "F5"], "Bb": ["D5", "D5", "F5", "Bb5", "F5"],
         "Gm": ["D5", "D5", "G5", "Bb5", "G5"], "Eb": ["Bb4", "Bb4", "Eb5", "G5", "Eb5"],
         "D": ["D5", "D5", "F#5", "A5", "D6"]}
A7_RUN = [(0, F(1, 2), "C#5"), (F(1, 2), F(1, 2), "E5"), (1, F(1, 2), "G5"), (F(3, 2), F(1, 2), "E5"), (2, 1, "A5"), (3, 1, "C#5")]

chip = Clip(0.0, 2, midi("C4"), midi("C7"))
chip_late = Clip(0.0, 2, midi("C4"), midi("C7"))  # the same Game Boy after launch: nobody removed it, but it is quieter
chip_kick = Clip(0.0, 2, 36, 36)
chip_snare = Clip(0.0, 2, 38, 38)
riff = Clip(0.003, 4, midi("E2"), midi("E4"))
bass = Clip(0.003, 3, midi("D1"), midi("G3"))
men = Clip(0.004, 3, midi("C3"), midi("E4"))
women = Clip(0.004, 3, midi("A3"), midi("A5"))
bones = Clip(0.004, 3, midi("E2"), midi("F4"))
timp = Clip(0.0, 4, midi("C2"), midi("C4"))
kit = Clip(0.003, 4, 35, 59)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_at(chord: str, floor: str) -> int:
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def motif(clip: Clip, n: int, chord: str, vel: int, shift: int = 0, legato=F(4, 5)):
    if chord == "A7":
        for beat, length, nm in A7_RUN:
            clip.note(T(n) + beat, F(length) * legato, midi(nm) + shift, vel + (6 if F(beat) % 1 == 0 else 0))
        return
    for (beat, length), nm in zip(DOOM, MOTIF[chord]):
        clip.note(T(n) + beat, F(length) * legato, midi(nm) + shift, vel + (8 if beat == 0 else 0))


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    for k in range(b - a):
        n, chord = a + k, PROG[a + k - 1]
        if name in ("mvp", "launch", "scale", "postmortem") or (name == "outage" and k < 3):
            if name == "outage":  # the chip keeps going; the band is down
                motif(chip_late, n, "Dm", 84)
            else:
                motif(chip if name == "mvp" else chip_late, n, chord, 92 if name == "mvp" else 80)
        if name in ("launch", "scale", "postmortem"):
            men.note(T(n), F(39, 10), tones(chord, midi("D3"), midi("D4"))[:3], 84 if name == "launch" else 92)
        if name in ("scale", "postmortem"):  # the women's choir sings the motif's top notes, held
            top = MOTIF.get(chord, ["E5"] * 5)[3] if chord != "A7" else "G5"
            women.note(T(n), F(19, 10), midi(top) - 12, 86)
            women.note(T(n) + 2, F(19, 10), midi(top) - 12 if chord != "D" else midi("F#4"), 82)
            bones.note(T(n), F(39, 10), tones(chord, midi("D3"), midi("D4"))[:3], 82)
        if name == "postmortem" and k == 7:
            women.note(T(n), F(39, 10), [midi("D4"), midi("F#4"), midi("A4")], 96)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    k = n - START[section]
    r = root_at(chord, "E2")
    power = [r, r + 7, r + 12]
    b0 = root_at(chord, "D1")
    if section == "mvp":
        for beat in (0, 2, F(5, 2)):
            chip_kick.note(t + beat, F(1, 4), CHIP_KICK, 110)
        for beat in (1, 3):
            chip_snare.note(t + beat, F(1, 4), CHIP_SNARE, 104)
        continue
    if section == "outage":
        if k < 3:  # a stuck chord, stuttering
            for s in range(0, 16, 2 if k < 2 else 1):
                riff.note(t + F(s, 4), F(1, 8), [root_at("Dm", "E2") + 7, root_at("Dm", "E2") + 12], 70 - 2 * s)
        else:
            for i in range(8):
                kit.note(t + 2 + F(i, 4), F(1, 4), TOMS[i // 2], 88 + 3 * i)
            for i in range(12):
                timp.note(t + F(i, 3), F(1, 3), midi("A2"), 64 + 4 * i)
        continue
    # The riff: power chords in the doom rhythm, palm-muted roots between.
    for beat, length in DOOM:
        riff.note(t + beat, length * F(9, 10), power, 104 if beat in (0, 2) else 94)
    for beat in (F(5, 2), F(7, 2)):
        riff.note(t + beat, F(1, 4), [r, r + 7], 72)
    for beat, length in DOOM:
        bass.note(t + beat, length * F(9, 10), b0, 100 if beat in (0, 2) else 90)
    # The kit: half-time heavy, double kick when it scales.
    double = section == "scale" or (section == "postmortem" and k >= 4)
    for e in range(8):
        kit.note(t + F(e, 2), F(1, 4), RIDE if section != "launch" else HAT, 74 if e % 2 == 0 else 56)
    if double:
        for s in range(16):
            kit.note(t + F(s, 4), F(1, 6), KICK, 88 if s % 4 == 0 else 74)
    else:
        for beat in (0, F(3, 2), F(5, 2)):
            kit.note(t + beat, F(1, 2), KICK, 102)
    kit.note(t + 2, F(1, 2), SNARE, 108)
    if k == 0 or k == 4:
        kit.note(t, F(2), CRASH if k == 0 else CHINA, 102)
        timp.note(t, F(2), root_at(chord, "C2"), 112)
    if section == "postmortem" and k == 7:
        kit.note(t, F(4), CRASH, 110)
        timp.note(t, F(4), midi("D2"), 116)

ALL = {"chip": chip, "chip_late": chip_late, "chip_kick": chip_kick, "chip_snare": chip_snare, "riff": riff, "bass": bass, "men": men,
       "women": women, "bones": bones, "timp": timp, "kit": kit}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


BLACK = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"chip": 2.0, "chip_late": -5.0, "chip_kick": 5.5, "chip_snare": 5.5, "riff": -2.0, "bass": 5.0, "men": 3.0,
        "women": 4.0, "bones": 4.0, "timp": 0.0, "kit": 5.0}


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
          wet_mix: 0.7
          params: {{fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.9, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.7
          params: {{P6v: 0.8, Middle: 0.5, Bass: 0.6, Treble: 0.5, WET_DRY: 70.0, GAIN: 0.0}}
        - {{processor: highpass, cutoff_hz: 80}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -3.0}}
            - {{type: peak, hz: 3400, q: 1.2, db: -4.0}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5500}}
        - {{processor: reverb, wet: 0.1, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: {GAIN["riff"]}}}
        - {{processor: balance, position: -0.3}}"""

CHIP_CHAIN = f"""    chip:
      chain:
        - {{processor: highpass, cutoff_hz: 200}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 3000, q: 0.7, db: -5.0}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: reverb, wet: 0.16, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: {GAIN["chip"]}}}
        - {{processor: balance, position: 0.3}}"""

ENERGY = {"mvp": 0.4, "launch": 0.85, "scale": 1.0, "outage": 0.35, "postmortem": 0.95}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.75, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: minimum_viable_apocalypse
title: Minimum Viable Apocalypse
description: >-
  The end of the world, shipped early: D minor at 132 BPM. A doom motif
  first as a minimum viable product on a Game Boy with a chip kick and
  snare, then v1.0 launches and the real thing crashes in on the same
  motif (down-tuned riff, bass, kit, men's choir, timpani) with the chip
  still on top; it scales (women's choir, trombones, a Neapolitan E-flat),
  has an outage, and ends its post-mortem on D major. Generated by
  dev/compose_minimum_viable_apocalypse.py: edit that, not this file.
notes:
  - 'Form: mvp 1-8, launch 9-16, scale 17-24, outage 25-28, postmortem 29-36; the whole file loops.'
  - 'Every melody here is original.'
seed: 2026120511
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
  - {{name: chip, group: chip, program: lead_square, volume: 96, pan: 70, expression: 100, {surge("Luna/Leads/Gameboy")}}}
  - {{name: chip_late, group: chip_late, program: lead_square, volume: 96, pan: 80, expression: 100, {surge("Luna/Leads/Gameboy")}}}
  - {{name: chip_kick, group: chip_kick, program: synth_drum, volume: 106, pan: 64, expression: 108, {surge("Luna/Drums/NES Kick")}}}
  - {{name: chip_snare, group: chip_snare, program: synth_drum, volume: 100, pan: 62, expression: 104, {surge("Luna/Drums/Noise Snare 1")}}}
  - {{name: riff, group: riff, program: distortion_guitar, volume: 104, pan: 30, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 110, pan: 64, expression: 112, {sfz("bass.growly")}}}
  - {{name: men, group: men, program: choir_aahs, volume: 104, pan: 56, expression: 108, {sfz("vpo.choir_male")}}}
  - {{name: women, group: women, program: choir_aahs, volume: 100, pan: 72, expression: 104, {sfz("vpo.choir")}}}
  - {{name: bones, group: bones, program: trombone, volume: 100, pan: 48, expression: 104, {sfz("orchestra.trombones_sustain")}}}
  - {{name: timp, group: timp, program: timpani, volume: 106, pan: 64, expression: 110, {sfz("vpo.timpani_hit")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 110, pan: 64, expression: 108, {sfz("drums.muldjord")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{CHIP_CHAIN}
{CHIP_CHAIN.replace("chip:", "chip_late:", 1).replace(f"gain_db: {GAIN['chip']}", f"gain_db: {GAIN['chip_late']}")}
{chain("chip_kick", 30, 0.05, 0.8, 8000)}
{chain("chip_snare", 150, 0.08, 0.8, 8000, 0.1)}
{RIFF_CHAIN}
{chain("bass", 30, 0.04, 1.0, 3000)}
{chain("men", 100, 0.3, 2.4, 5000, -0.15)}
{chain("women", 200, 0.3, 2.4, 7000, 0.25)}
{chain("bones", 60, 0.22, 1.8, 4500, -0.25)}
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
    bed: [chip_kick, chip_snare, riff, bass, timp, kit]
    tune: [chip, chip_late, men, women, bones]
  sections:
    - {{id: launch, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
