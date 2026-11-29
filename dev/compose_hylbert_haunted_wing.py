"""The Haunted Wing: the haunted floors of Hylbert's Hotel in the Math
dimension. Writes its MusicIR v3 score:

    python3 dev/compose_hylbert_haunted_wing.py scores/active/hylbert_haunted_wing.music.yaml

The hotel's haunted wing (the eigen gallery, the shifted suites, the service
landing, the spectral treasury, landing and gap, and the Gram Reaper's room)
played math_town_night, the town's night cue. That cue is now a warm bossa
for a peaceful street, so the wing gets its own: the hotel's ballroom band
of 1931, still playing for nobody. A swung foxtrot in D minor with a stride
piano, a walking upright bass and brushes, a clarinet with the tune, and a
theremin (a sine, gliding and wavering on pitch bends) that answers it like
a guest who never checked out; a celesta drops ghostly chimes. It is spooky
the way a haunted house ride is spooky, not the way a funeral is. In the
bridge the clarinet climbs while the theremin falls, two lines kept at
right angles: the Gram Reaper's trade (orthogonalising) heard early.
Every melody is original.

112 BPM, 4/4, swung eighths. D minor. 48 bars, about 1:43. The piano, bass
and brushes run the whole file; bars 41-48 and 1-8 are one stretch of the
band vamping, so the loop point sits inside it.
  vamp      1-8    the band, a celesta chime now and then
  tune      9-16   the clarinet
  guest    17-24   the theremin answers
  bridge   25-32   F major: clarinet up, theremin down, at right angles
  together 33-40   the tune, clarinet and theremin an octave apart
  vamp2    41-48   the band, into the vamp at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 112
OUT = Path(sys.argv[1])
rng = random.Random(1931)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8,
        "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: General MIDI drums, as the Naked kit maps them.
KICK, SIDE, SNARE, HAT, PEDAL_HAT, RIDE = 36, 37, 38, 42, 44, 51
#: Pitch-bend units a cent: Surge bends two semitones.
BEND_PER_CENT = 8192 / 200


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
        self.bends: list[tuple] = []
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
        if self.bends:
            lines.append(f"{indent}  automation:")
            seen = {}
            for when, value in sorted(self.bends):
                seen[frac(when)] = value
            for i, (when, value) in enumerate(seen.items()):
                lines.append(f"{indent}    - {{id: {clip_id}_bend_{i:04d}, at: {when}, pitch_bend: {value}}}")
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


def sw(pos) -> F:
    """Swing: an offbeat eighth lands two thirds of the way through its beat."""
    pos = F(pos).limit_denominator(16)
    whole, part = divmod(pos, 1)
    return whole + (F(2, 3) if part == F(1, 2) else part)


FORM = [("vamp", 1, 9), ("tune", 9, 17), ("guest", 17, 25), ("bridge", 25, 33), ("together", 33, 41),
        ("vamp2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

VAMP_PROG = ["Dm", "Bb7", "Gm", "A7"] * 2
TUNE_PROG = ["Dm", "Dm", "Gm", "A7", "Dm", "Bb7", "A7", "Dm"]
BRIDGE_PROG = ["F", "F", "C7", "C7", "Bb", "Bb", "E7", "A7"]
PROG = VAMP_PROG + TUNE_PROG + TUNE_PROG + BRIDGE_PROG + TUNE_PROG + VAMP_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Dm": ["D", "F", "A"], "Bb7": ["Bb", "D", "F", "Ab"], "Gm": ["G", "Bb", "D"], "A7": ["A", "C#", "E", "G"],
         "F": ["F", "A", "C"], "C7": ["C", "E", "G", "Bb"], "Bb": ["Bb", "D", "F"], "E7": ["E", "G#", "B", "D"]}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


# ---- Tunes (beat, length, note) ---------------------------------------------------------------------
TUNE = [
    [(0, 1, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "A5"), (2, 0.5, "G#5"), (2.5, 1.5, "A5")],
    [(0, 1, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 2, "A4")],
    [(0, 0.5, "Bb4"), (0.5, 0.5, "D5"), (1, 1, "G5"), (2, 0.5, "F5"), (2.5, 0.5, "E5"), (3, 1, "D5")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "E5"), (2, 1, "G5"), (3, 1, "A5")],
    [(0, 1, "D5"), (1, 0.5, "F5"), (1.5, 0.5, "A5"), (2, 1.5, "D6"), (3.5, 0.5, "C6")],
    [(0, 1, "Bb5"), (1, 0.5, "Ab5"), (1.5, 0.5, "F5"), (2, 2, "D5")],
    [(0, 0.5, "E5"), (0.5, 0.5, "G5"), (1, 1, "C#6"), (2, 0.5, "A5"), (2.5, 0.5, "G5"), (3, 1, "E5")],
    [(0, 3, "D5")],
]
GUEST = [
    [(0, 2, "A5"), (2, 2, "F5")],
    [(0, 4, "D6")],
    [(0, 2, "Bb5"), (2, 2, "G5")],
    [(0, 2, "C#6"), (2, 2, "A5")],
    [(0, 2, "F5"), (2, 2, "A5")],
    [(0, 4, "Ab5")],
    [(0, 2, "G5"), (2, 2, "E5")],
    [(0, 4, "D5")],
]

clarinet = Clip(0.004, 3, 50, 94)       # VPO clarinet: D3 to Bb6
theremin = Clip(0.0, 2, midi("C4"), midi("C7"))
celesta = Clip(0.002, 3, 60, 108)       # Sonatina celeste
piano = Clip(0.003, 4, midi("A0"), midi("C8"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
kit = Clip(0.004, 5)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + sw(pos), F(dur).limit_denominator(12) * legato, midi(name) + shift,
                      vel + (5 if pos == 0 else 0))


def waver(clip: Clip, at: F, dur: F, scoop: int = 0):
    """A theremin's note: a glide up into it, then a slow, uneven vibrato."""
    if scoop:
        clip.bends.append((at - F(1, 64), -scoop * BEND_PER_CENT))
        clip.bends.append((at + F(1, 4), 0))
    steps = int(dur * 4)
    for i in range(2 if scoop else 0, steps):
        cents = 22 * (1 if i % 2 else -1) * (0.6 + 0.4 * ((i * 7) % 5) / 4)
        clip.bends.append((at + F(i, 4), round(cents * BEND_PER_CENT)))
    clip.bends.append((at + dur, 0))


def theremin_line(tune, first_bar: int, vel: int, shift: int = 0):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            at = T(first_bar + k) + sw(pos)
            theremin.note(at, F(dur).limit_denominator(12) * F(19, 20), midi(name) + shift, vel)
            waver(theremin, at, F(dur).limit_denominator(12), scoop=120 if dur >= 2 else 0)


play(TUNE, 9, clarinet, 92)
theremin_line(GUEST, 17, 90)
play(TUNE, 33, clarinet, 92)
theremin_line([[(pos, dur, name)] for bar in TUNE for pos, dur, name in bar[:1]], 33, 84, 12)

# The bridge: the clarinet climbs and the theremin falls, a chord tone each half bar, at right angles.
# Each line follows an even ramp across one octave, taking the chord tone nearest the ramp that never turns back.
up, down = midi("G4"), midi("G6")
for k, chord in enumerate(BRIDGE_PROG):
    n = 25 + k
    for half in (0, 2):
        step = 2 * k + half // 2 + 1
        aim_up, aim_down = midi("A4") + 12 * step / 16, midi("F6") - 12 * step / 16
        up = min((p for p in range(up, up + 13) if is_tone(p, chord)), key=lambda p: abs(p - aim_up))
        down = min((p for p in range(down, down - 13, -1) if is_tone(p, chord)), key=lambda p: abs(p - aim_down))
        at = T(n) + half
        clarinet.note(at, F(2) * F(9, 10), up, 88 + k)
        theremin.note(at, F(2) * F(19, 20), down, 86)
        waver(theremin, at, F(2), scoop=0)

# ---- Celesta: ghost chimes in the vamps ----------------------------------------------------------------
for n in (3, 6, 8, 43, 46, 48):
    chord = PROG[n - 1]
    top = tones(chord, "D6", "D7")
    for k, pitch in enumerate(reversed(top[:3])):
        celesta.note(T(n) + 2 + F(k, 2), F(3, 2), pitch, 62 - 4 * k)

# ---- The band: stride piano, walking bass, brushes ----------------------------------------------------
def clear_of_tune(chord_pitches: list[int], at: F, dur: F) -> list[int]:
    """The comp drops any tone a step or half step from a tune note sounding with it."""
    tune = {p % 12 for clip in (clarinet, theremin) for t, d, ps, _ in clip.events if t < at + dur and at < t + d
            for p in ps}
    return [p for p in chord_pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]



for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    r = root(chord)
    # Stride: a low root (or fifth) on one and three, a chord on two and four.
    for beat in range(4):
        if beat % 2 == 0:
            low = r + (0 if beat == 0 else 7)
            low = low if low >= midi("E1") else low + 12
            piano.note(t + beat, F(2, 3), low + 12, 74)
        else:
            comp = clear_of_tune(tones(chord, "F3", "E4")[:4], t + beat, F(1, 2))
            if comp:
                piano.note(t + beat, F(1, 2), comp, 62)
    # The walking bass: root, a chord tone, another, and a step into the next chord.
    nxt = root(PROG[n % len(PROG)])
    chord_tones = [p for p in tones(chord, "E1", "G2") if p != r]
    # The step into the next chord: the nearest neighbour of its root that is a tone of this one.
    approach = next((nxt + d for d in (-1, 1, -2, 2, -3, 3, -4, 4, 7, -5) if is_tone(nxt + d, chord)), nxt + 7)
    walk = [r, chord_tones[0] if chord_tones else r + 7, chord_tones[1] if len(chord_tones) > 1 else r + 12, approach]
    for beat, pitch in enumerate(walk):
        bass.note(t + beat, F(4, 5), max(midi("E1"), min(pitch, midi("G3"))), 84 if beat == 0 else 76)
    # Brushes: the side stick on two and four, the hat swung, the ride's spang-a-lang in the tune sections.
    for beat in (1, 3):
        kit.note(t + beat, F(1, 8), SIDE, 64)
        kit.note(t + beat, F(1, 8), PEDAL_HAT, 50)
    cymbal = RIDE if SECTION[n] in ("tune", "guest", "together") else HAT
    for beat in range(4):
        kit.note(t + beat, F(1, 8), cymbal, 54)
        if beat % 2 == 1:
            kit.note(t + sw(beat + 0.5), F(1, 8), cymbal, 42)
    kit.note(t, F(1, 8), KICK, 50)

for clip in (clarinet, theremin, celesta, piano, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
    clip.bends = [(t, round(v)) for t, v in clip.bends if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


CELESTE = "instrument_backend: {kind: sfz, optional: false, sfz: '/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/sso-4.0/Sonatina Symphonic Orchestra/Percussion/Celeste.sfz'}"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"clarinet": 7.0, "theremin": -12.0, "celesta": 8.0, "piano": 4.0, "bass": 2.0, "kit": 15.0}
ENERGY = {"vamp": 0.5, "tune": 0.6, "guest": 0.6, "bridge": 0.65, "together": 0.7, "vamp2": 0.5}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


#: A 1931 ballroom band through an empty hall: the top rolled off, a long room.
OLD_ROOM = "        - {processor: lowpass, cutoff_hz: 6500}\n"

score = f"""schema: ambition.musicir.v3
id: hylbert_haunted_wing
title: The Haunted Wing
description: >-
  The haunted floors of Hylbert's Hotel: the ballroom band of 1931, still
  playing for nobody. A swung foxtrot in D minor with stride piano, walking
  upright bass and brushes, a clarinet with the tune, and a theremin that
  glides and wavers in answer like a guest who never checked out; a celesta
  drops ghostly chimes. In the bridge the clarinet climbs while the theremin
  falls, at right angles. 112 BPM. Generated by
  dev/compose_hylbert_haunted_wing.py: edit that, not this file.
notes:
  - 'The haunted wing''s rooms (math_hotel_eigen_gallery, shifted_suites, service_landing, spectral_treasury, spectral_landing, spectral_gap, gram_reaper) played math_town_night, which is now a warm bossa for the peaceful town; this is their own cue.'
  - 'Form: vamp 1-8, tune 9-16, guest 17-24, bridge 25-32, together 33-40, vamp2 41-48. Piano, bass and brushes run the whole file; 41-48 and 1-8 are one stretch of the vamp.'
  - 'The theremin is Surge''s plain sine with pitch-bend glides and vibrato. Every melody is original.'
seed: 1931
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
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 52, expression: 108, modulation: 90, {sfz("vpo.clarinet_solo_perf")}}}
  - {{name: theremin, group: theremin, program: lead_calliope, volume: 96, pan: 78, expression: 100, {surge("Templates/Init Sine")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 96, pan: 70, expression: 100, {CELESTE}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 44, expression: 104, {sfz("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: drums.naked, settings: {{render_timeout_s: 900}}}}}}
parts:
{part("clarinet_part", "clarinet", clarinet)}
{part("theremin_part", "theremin", theremin)}
{part("celesta_part", "celesta", celesta)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("clarinet", 150, 0.3, 2.2, OLD_ROOM)}
{chain("theremin", 200, 0.36, 2.6, OLD_ROOM)}
{chain("celesta", 300, 0.4, 2.8)}
{chain("piano", 60, 0.28, 2.2, OLD_ROOM)}
{chain("bass", 35, 0.12, 1.6)}
{chain("kit", 60, 0.24, 1.8, OLD_ROOM)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.1}}
      - {{processor: limiter, target_peak_db: -4.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, bass, kit, celesta]
    tune: [clarinet, theremin]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
