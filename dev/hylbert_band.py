"""The ballroom band of Hylbert's Hotel: what its cues share.

The hotel's haunted floors have a house band from 1931 that never stopped
playing: stride piano, walking upright bass, brushes, and a theremin that
answers the tune like a guest who never checked out. hylbert_haunted_wing
and gram_reaper_boss wrote this band out in full; the hotel's later cues
(dev/compose_hylbert_*.py) build on this module instead, so the band sounds
the same in every room and each composer holds only its own music.

Times are in beats from bar 1. Chords are symbols the renderer's harmony
reader understands: a root, then '', 'm', '7', 'm7', 'm6', 'maj7' or 'dim7'.
"""

from __future__ import annotations

import random
from fractions import Fraction as F

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11, "Cb": 11}
#: Pitch-class names for transposed chords.
NAME = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
QUALITY = {"": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10], "m7": [0, 3, 7, 10], "m6": [0, 3, 7, 9],
           "maj7": [0, 4, 7, 11], "dim7": [0, 3, 6, 9]}
#: General MIDI drums, as the Naked kit maps them.
KICK, SIDE, SNARE, HAT, PEDAL_HAT, RIDE, CRASH = 36, 37, 38, 42, 44, 51, 49
#: Pitch-bend units a cent: Surge bends two semitones.
BEND_PER_CENT = 8192 / 200

CELESTE = "/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/sso-4.0/Sonatina Symphonic Orchestra/Percussion/Celeste.sfz"
VIBRAPHONE = "/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/sso-4.0/Sonatina Symphonic Orchestra/Percussion/Vibraphone.sfz"
XYLOPHONE = "/data/audio-tools/sfz/Sonatina/SymphonicOrchestra/sso-4.0/Sonatina Symphonic Orchestra/Percussion/Xylophone.sfz"
#: A 1931 band through an empty hall: the top rolled off.
OLD_ROOM = "        - {processor: lowpass, cutoff_hz: 6500}\n"


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


def T(n: int, beats_per_bar: int = 4) -> F:
    """The first beat of bar `n`."""
    return F((n - 1) * beats_per_bar)


def swing(pos, late=F(2, 3)) -> F:
    """An offbeat eighth lands `late` of the way through its beat."""
    pos = F(pos).limit_denominator(16)
    whole, part = divmod(pos, 1)
    return whole + (late if part == F(1, 2) else part)


# ---- Chords ------------------------------------------------------------------------------------------
def parse(chord: str) -> tuple[int, list[int]]:
    root = chord[:2] if len(chord) > 1 and chord[1] in "#b" else chord[:1]
    return NOTE[root], QUALITY[chord[len(root):]]


def transpose(chord: str, semitones: int) -> str:
    root = chord[:2] if len(chord) > 1 and chord[1] in "#b" else chord[:1]
    return NAME[(NOTE[root] + semitones) % 12] + chord[len(root):]


def pitch_classes(chord: str) -> set[int]:
    root, intervals = parse(chord)
    return {(root + i) % 12 for i in intervals}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in pitch_classes(chord)


def tones(chord: str, low, high) -> list[int]:
    low = low if isinstance(low, int) else midi(low)
    high = high if isinstance(high, int) else midi(high)
    return [p for p in range(low, high + 1) if is_tone(p, chord)]


def root(chord: str, low: str = "E1") -> int:
    """The chord's root in the octave from `low` up."""
    base = midi(low)
    return base + (parse(chord)[0] - base) % 12


def nearest_tone(aim: float, chord: str, lo: int, hi: int) -> int:
    return min((p for p in range(lo, hi + 1) if is_tone(p, chord)), key=lambda p: (abs(p - aim), p))


def approach(next_root: int, chord: str) -> int:
    """The step into the next chord: the nearest neighbour of its root that is a tone of this one."""
    return next((next_root + d for d in (-1, 1, -2, 2, -3, 3, -4, 4, 7, -5) if is_tone(next_root + d, chord)),
                next_root + 7)


# ---- Clips -------------------------------------------------------------------------------------------
class Clip:
    def __init__(self, rng: random.Random, drift: float = 0.0, vel_jitter: int = 0, lo: int = 0, hi: int = 127):
        self.events: list[tuple] = []
        self.bends: list[tuple] = []
        self.rng = rng
        self.drift = drift
        self.vel_jitter = vel_jitter
        self.lo, self.hi = lo, hi

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(self.rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        jitter = self.rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0
        vel = max(1, min(127, int(vel + jitter)))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        keys = [p if isinstance(p, int) else midi(p) for p in pitches]
        for k in keys:
            if not self.lo <= k <= self.hi:
                raise ValueError(f"key {k} at beat {float(at)} is outside {self.lo}-{self.hi}")
        self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def sounding(self, at, dur) -> set[int]:
        return {p for t, d, ps, _ in self.events if t < at + dur and at < t + d for p in ps}

    def trim(self, end: F):
        self.events = [(t, min(d, end - t), ps, v) for t, d, ps, v in self.events if t < end]
        self.bends = [(t, round(v)) for t, v in self.bends if t < end]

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


def clear_of(tune: list[Clip], pitches: list[int], at, dur) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    heard = {p % 12 for clip in tune for p in clip.sounding(at, dur)}
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in heard)]


# ---- The theremin ------------------------------------------------------------------------------------
def waver(clip: Clip, at: F, dur: F, scoop: int = 0, per_beat: int = 4, depth: float = 22):
    """A theremin's note: a glide up into it, then an uneven vibrato."""
    if scoop:
        clip.bends.append((at - F(1, 64), -scoop * BEND_PER_CENT))
        clip.bends.append((at + F(1, 4), 0))
    steps = int(dur * per_beat)
    for i in range(2 if scoop else 0, steps):
        cents = depth * (1 if i % 2 else -1) * (0.6 + 0.4 * ((i * 7) % 5) / 4)
        clip.bends.append((at + F(i, per_beat), round(cents * BEND_PER_CENT)))
    clip.bends.append((at + dur, 0))


def theremin_note(clip: Clip, at: F, dur: F, pitch: int, vel: int, scoop: int = 0, **kw):
    clip.note(at, dur * F(19, 20), pitch, vel)
    waver(clip, at, dur, scoop, **kw)


# ---- The band ----------------------------------------------------------------------------------------
def walk(bass: Clip, at: F, chord: str, next_chord: str, vel: int = 76, low: str = "E1", high: str = "G3"):
    """A bar of walking bass: root, two chord tones, and a step into the next chord."""
    r = root(chord, low)
    others = [p for p in tones(chord, low, "G2") if p != r]
    line = [r, others[0] if others else r + 7, others[1] if len(others) > 1 else r + 12,
            approach(root(next_chord, low), chord)]
    for beat, pitch in enumerate(line):
        # Out of range moves an octave, never to a neighbouring note.
        pitch = pitch + 12 if pitch < midi(low) else pitch - 12 if pitch > midi(high) else pitch
        bass.note(at + beat, F(4, 5), pitch, vel + (8 if beat == 0 else 0))


def stride(piano: Clip, at: F, chord: str, tune: list[Clip], low_vel: int = 74, comp_vel: int = 62):
    """A bar of stride: a low root (then fifth) on one and three, a chord clear of the tune on two and four."""
    r = root(chord)
    for beat in range(4):
        if beat % 2 == 0:
            piano.note(at + beat, F(2, 3), r + 12 + (0 if beat == 0 else 7), low_vel)
        else:
            comp = clear_of(tune, tones(chord, "F3", "E4")[:4], at + beat, F(1, 2))
            if comp:
                piano.note(at + beat, F(1, 2), comp, comp_vel)


def brushes(kit: Clip, at: F, ride: bool, vel: int = 54, late=F(2, 3)):
    """A bar of brushes: side stick on two and four, the cymbal swung, a soft kick on one."""
    cymbal = RIDE if ride else HAT
    for beat in range(4):
        kit.note(at + beat, F(1, 8), cymbal, vel)
        if beat % 2 == 1:
            kit.note(at + beat, F(1, 8), SIDE, vel + 10)
            kit.note(at + beat, F(1, 8), PEDAL_HAT, vel - 4)
            kit.note(at + beat + late, F(1, 8), cymbal, vel - 12)
    kit.note(at, F(1, 8), KICK, vel - 4)


# ---- Score text --------------------------------------------------------------------------------------
def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def library(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def sfz_file(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz: '{path}'}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


KIT = "instrument_backend: {kind: sfz, optional: false, library_ref: drums.naked, settings: {render_timeout_s: 900}}"


def chain(group: str, gain_db: float, hp: int, wet: float, decay: float, extra: str = "") -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + extra
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {gain_db}}}")


def form_yaml(form: list[tuple[str, int, int]], energy: dict[str, float], density: float) -> str:
    return "\n".join(
        f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {energy[name]}, "
        f"density: {density}, loopable: true, role: '{name}'}}"
        for name, a, b in form)
