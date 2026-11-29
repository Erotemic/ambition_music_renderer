"""Static Has a Favorite Song: a radio cue. Writes its MusicIR v3 score:

    python3 dev/compose_static_has_a_favorite_song.py scores/active/static_has_a_favorite_song.music.yaml

The old cue of this name (reviewed 1.0, "Bad", 2026-08-16) left no score.
This one takes its title at its word: the static between stations keeps
landing on one song, and it is a good one. Boogie city pop: a Rhodes on
major sevenths, a cutting clean guitar with its own riff, a slap bass in
octaves, a four-on-the-floor kit, a bright synth lead with the tunes and
staccato trumpets answering the hook. In the middle the dial drifts: the
band drops to a kick, the song comes through a weak AM signal in pieces
(the same Rhodes and lead, band-limited and crushed), Surge's Radio Noise
swells in the gaps, then the static rises and the station locks back in on
the chorus. Every melody is original.

116 BPM, 4/4, D major; the bridge borrows Bbmaj7 and C9. 64 bars, 2:12.
Bars 57-64 and 1-8 are the same groove, so the loop point sits inside it;
the big gesture (the dial) is mid-loop.
  groove    1-8    drums, bass, Rhodes, the guitar riff
  verse     9-16   the lead
  chorus   17-24   the hook, trumpets answering
  dial     25-32   the song through the static
  tuned    33-40   the hook, locked in
  bridge   41-48   lead and trumpets trade over borrowed chords
  chorus2  49-56   the hook with a harmony under it
  groove2  57-64   the groove, into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 116
BAR = F(4)
OUT = Path(sys.argv[1])
rng = random.Random(1906)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10,
        "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, SIDE, HAT, PEDAL_HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 37, 42, 44, 46, 49, 51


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
    return BAR * (n - 1)


FORM = [("groove", 1, 9), ("verse", 9, 17), ("chorus", 17, 25), ("dial", 25, 33), ("tuned", 33, 41),
        ("bridge", 41, 49), ("chorus2", 49, 57), ("groove2", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
GROOVE = ["Gmaj7", "F#m7", "Em7", "A7"] * 2
VERSE = ["Dmaj7", "Bm7", "Gmaj7", "A7", "Dmaj7", "Bm7", "Em7", "A7"]
CHORUS = ["Gmaj7", "A7", "F#m7", "Bm7", "Em7", "A7", "Dmaj7"]
#: The dial's fragments keep the chords of what they quote: the hook's first
#: two bars, static, the verse's first two, static, the hook's fifth and sixth.
DIAL = ["Gmaj7", "A7", "A7", "Dmaj7", "Bm7", "Bm7", "Em7", "A7"]
BRIDGE = ["Bbmaj7", "C9", "Dmaj7", "Bm7", "Em9", "F#m7", "Gmaj7", "A7"]
# The first chorus turns to the dial's G on D7, the locked-in one to the
# bridge's Bb on A7, the last to the groove's G on A7.
PROG = GROOVE + VERSE + CHORUS + ["D7"] + DIAL + CHORUS + ["A7"] + BRIDGE + CHORUS + ["A7"] + GROOVE
assert len(PROG) == END_BAR - 1
CHORD = {"Gmaj7": ["G", "B", "D", "F#"], "F#m7": ["F#", "A", "C#", "E"], "Em7": ["E", "G", "B", "D"],
         "A7": ["A", "C#", "E", "G"], "Dmaj7": ["D", "F#", "A", "C#"], "Bm7": ["B", "D", "F#", "A"],
         "D7": ["D", "F#", "A", "C"], "Bbmaj7": ["Bb", "D", "F", "A"], "C9": ["C", "E", "G", "Bb", "D"],
         "Em9": ["E", "G", "B", "D", "F#"]}


def is_tone(pitch: int, chord: str) -> bool:
    return pitch % 12 in {NOTE[n] for n in CHORD[chord]}


def tones(chord: str, low: str, high: str) -> list[int]:
    return [p for p in range(midi(low), midi(high) + 1) if is_tone(p, chord)]


def voiced(chord: str, low: str, high: str) -> list[int]:
    """``tones`` without a tone a half step above another (a major seventh
    chord's root, which the bass plays): no minor seconds in a comp."""
    classes = {NOTE[n] for n in CHORD[chord]}
    return [p for p in tones(chord, low, high) if (p - 1) % 12 not in classes]


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


# ---- The tunes: (beat in the bar, length in beats, note) -----------------------------------------------
VERSE_TUNE = [
    [(1.5, 0.5, "F#5"), (2, 0.5, "A5"), (2.5, 1, "C#6"), (3.5, 0.5, "A5")],
    [(0, 1, "B5"), (1, 0.5, "A5"), (1.5, 0.5, "F#5"), (2.5, 1.5, "D5")],
    [(0.5, 0.5, "E5"), (1, 0.5, "F#5"), (1.5, 0.5, "G5"), (2, 1, "B5"), (3, 0.5, "A5"), (3.5, 0.5, "G5")],
    [(0, 1.5, "F#5"), (1.5, 0.5, "E5"), (2, 2, "G5")],
    [(1.5, 0.5, "F#5"), (2, 0.5, "A5"), (2.5, 0.5, "C#6"), (3, 1, "E6")],
    [(0, 0.5, "D6"), (0.5, 0.5, "C#6"), (1, 1, "B5"), (2, 0.5, "A5"), (2.5, 1.5, "F#5")],
    [(0, 0.5, "G5"), (0.5, 0.5, "F#5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 1, "E5"), (3, 1, "B4")],
    [(0, 1, "C#5"), (1, 0.5, "E5"), (1.5, 0.5, "G5"), (2, 2, "A5")],
]
#: The hook: a dotted turn back to where it started, then a leap up through
#: the chord to its seventh; answered a bar later by a fall to a held note.
HOOK = [
    [(0, 0.75, "B5"), (0.75, 0.75, "A5"), (1.5, 0.5, "B5"), (2, 0.5, "D6"), (2.5, 1.5, "F#6")],
    [(0, 0.5, "E6"), (0.5, 0.5, "C#6"), (1, 1, "A5"), (2.5, 0.5, "G5"), (3, 1, "A5")],
    [(0, 0.75, "A5"), (0.75, 0.75, "F#5"), (1.5, 0.5, "A5"), (2, 0.5, "C#6"), (2.5, 1.5, "E6")],
    [(0, 0.5, "D6"), (0.5, 0.5, "B5"), (1, 1, "F#5"), (2.5, 0.5, "E5"), (3, 1, "F#5")],
    [(0, 0.75, "G5"), (0.75, 0.75, "F#5"), (1.5, 0.5, "G5"), (2, 0.5, "B5"), (2.5, 1.5, "D6")],
    [(0, 0.5, "E6"), (0.5, 0.5, "D6"), (1, 0.5, "C#6"), (1.5, 0.5, "D6"), (2, 2, "E6")],
    [(0, 0.75, "F#6"), (0.75, 0.75, "E6"), (1.5, 0.5, "C#6"), (2, 2, "D6")],
]
#: The bridge: the lead sings on the odd bars, the trumpets answer on the even.
BRIDGE_TUNE = [
    [(0, 1, "D6"), (1, 0.5, "C6"), (1.5, 0.5, "A5"), (2, 2, "F5")],
    [(2.5, 0.5, "G5"), (3, 1, "Bb5")],
    [(0, 1, "A5"), (1, 0.5, "C#6"), (1.5, 2.5, "F#6")],
    [(2.5, 0.5, "D6"), (3, 1, "B5")],
    [(0, 1, "F#6"), (1, 0.5, "E6"), (1.5, 0.5, "D6"), (2, 2, "B5")],
    [(2.5, 0.5, "C#6"), (3, 1, "A5")],
    [(0, 0.5, "B5"), (0.5, 0.5, "D6"), (1, 0.5, "F#6"), (1.5, 0.5, "E6"), (2, 2, "D6")],
    [(0, 1, "E6"), (1, 1, "C#6"), (2, 2, "A5")],
]
#: The guitar's riff in the grooves: down through the chord and back, the same
#: shape on each of the four chords.
RIFF = {
    "Gmaj7": [(0, 0.5, "D5"), (0.5, 0.25, "F#5"), (1, 0.5, "B4"), (1.75, 0.25, "D5"), (2.5, 0.5, "A4"), (3, 0.5, "B4")],
    "F#m7": [(0, 0.5, "C#5"), (0.5, 0.25, "E5"), (1, 0.5, "A4"), (1.75, 0.25, "C#5"), (2.5, 0.5, "F#4"), (3, 0.5, "A4")],
    "Em7": [(0, 0.5, "B4"), (0.5, 0.25, "D5"), (1, 0.5, "G4"), (1.75, 0.25, "B4"), (2.5, 0.5, "E4"), (3, 0.5, "G4")],
    "A7": [(0, 0.5, "C#5"), (0.5, 0.25, "E5"), (1, 0.5, "G5"), (1.75, 0.25, "E5"), (2.5, 0.5, "C#5"), (3, 0.5, "A4")],
}

lead = Clip(0.003, 3, midi("G4"), midi("A6"))
keys = Clip(0.004, 4, midi("E3"), midi("E6"))
guitar = Clip(0.003, 4, midi("E3"), midi("B5"))
bass = Clip(0.002, 3, midi("E1"), midi("G3"))
brass = Clip(0.002, 3, midi("E4"), midi("C6"))
kit = Clip(0.002, 4)
radio_lead = Clip(0.0, 2, midi("G4"), midi("A6"))
radio_keys = Clip(0.0, 2, midi("E3"), midi("E6"))
static = Clip(0.0, 0)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + F(pos), F(dur) * legato, midi(name) + shift, vel + (8 if pos == 0 else 0))


def harmony_under(tune, first_bar: int, clip: Clip, vel: int):
    """A second line under the tune: the nearest chord tone a third or more below each note."""
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            top = midi(name)
            under = next(p for p in range(top - 3, top - 10, -1) if is_tone(p, chord))
            if under >= clip.lo:
                clip.note(T(first_bar + k) + F(pos), F(dur) * F(9, 10), under, vel + (6 if pos == 0 else 0))


play(VERSE_TUNE, 9, lead, 84)
play(HOOK, 17, lead, 94)
play(HOOK, 33, lead, 98)
play(BRIDGE_TUNE, 41, lead, 90)
play(HOOK, 49, lead, 98)
harmony_under(HOOK, 49, lead, 80)

#: The dial: which bars of the song come through, and from where.
DIAL_FRAGMENTS = [(25, HOOK[0:2]), (28, VERSE_TUNE[0:2]), (31, HOOK[4:6])]
for first, tune in DIAL_FRAGMENTS:
    play(tune, first, radio_lead, 92)


def sounding(clips, at: F, dur: F) -> set[int]:
    return {p % 12 for clip in clips for t, d, ps, _ in clip.events if t < at + dur and at < t + d for p in ps}


def clear_of_tune(pitches: list[int], at: F, dur: F, clips=(lead, brass)) -> list[int]:
    """Drop any tone a step or half step from a tune note sounding with it."""
    tune = sounding(clips, at, dur)
    return [p for p in pitches if not any((p - q) % 12 in (1, 2, 10, 11) for q in tune)]


# ---- Trumpets: the answer at the end of each hook, stabs on the and of 2 and 4, the bridge's replies ----
def stab(at: F, dur: F, chord: str, vel: int):
    voicing = clear_of_tune(voiced(chord, "A4", "E5")[-3:], at, dur, clips=(lead,))
    if voicing:
        brass.note(at, dur, voicing, vel)


for first in (17, 33, 49):
    for k in range(7):
        n = first + k
        for beat in (F(3, 2), F(7, 2)):
            stab(T(n) + beat, F(1, 4), PROG[n - 1], 78)
    answer = first + 7
    for pos, dur in ((0, F(1, 4)), (F(1, 2), F(1, 4)), (F(3, 2), F(1, 2)), (F(5, 2), F(1, 4)), (3, F(3, 4))):
        stab(T(answer) + pos, dur, PROG[answer - 1], 92 if pos == 0 else 86)
for n in (42, 44, 46, 48):
    for pos, dur in ((0, F(1, 4)), (F(3, 4), F(1, 4)), (F(3, 2), F(1, 2))):
        stab(T(n) + pos, dur, PROG[n - 1], 88)

# ---- Rhodes: a syncopated comp, voiced clear of the tune --------------------------------------------------
COMP = [(0, F(3, 4), 74), (F(3, 2), F(1, 2), 66), (F(11, 4), F(3, 4), 70)]


def comp(clip: Clip, n: int, vel_shift: int = 0, tune_clips=(lead, brass)):
    chord, t = PROG[n - 1], T(n)
    for pos, dur, vel in COMP:
        voicing = clear_of_tune(voiced(chord, "A3", "E5")[:4], t + pos, dur, clips=tune_clips)
        if voicing:
            clip.note(t + pos, dur, voicing, vel + vel_shift)


for n in range(1, END_BAR):
    if SECTION[n] != "dial":
        comp(keys, n, 4 if SECTION[n] in ("groove", "groove2") else 0)

# ---- The dial: the Rhodes through the radio under each fragment; static between --------------------------
for first, tune in DIAL_FRAGMENTS:
    for n in (first, first + 1):
        comp(radio_keys, n, 6, tune_clips=(radio_lead,))
#: Radio Noise sounds the same on any key (it is marked a drum so the
#: harmony checks do not read its key as a pitch); its level is its velocity,
#: about 0.14 dB a step. A bed
#: of hiss under the weak signal, a swell where the station is lost, a
#: rising sweep into bar 33, and a crackle at the end of each chorus.
for n in range(25, 33):
    lost = n in (27, 30)
    if lost:
        for k in range(8):
            static.note(T(n) + F(k, 2), F(1, 2), 60, 70 + 6 * k)
    else:
        static.note(T(n), BAR, 60, 48)
for k in range(8):
    static.note(T(32) + 2 + F(k, 4), F(1, 4), 60, 64 + 7 * k)
for n in (24, 40, 56):
    static.note(T(n) + F(7, 2), F(1, 4), 60, 66)
    static.note(T(n) + F(15, 4), F(1, 8), 60, 58)

# ---- Guitar: the riff in the grooves, sixteenth-note cuts elsewhere, out in the dial ----------------------
CUTS = [F(1, 2), F(5, 4), F(3, 2), F(5, 2), F(13, 4), F(7, 2)]
for n in range(1, END_BAR):
    chord, t, section = PROG[n - 1], T(n), SECTION[n]
    if section in ("groove", "groove2"):
        for pos, dur, name in RIFF[chord]:
            guitar.note(t + F(pos), F(dur) * F(9, 10), name, 82 + (6 if pos == 0 else 0))
    elif section != "dial":
        for pos in CUTS:
            voicing = clear_of_tune(voiced(chord, "D4", "B4")[-3:], t + pos, F(1, 8))
            if voicing:
                guitar.note(t + pos, F(1, 8), voicing, 70 + (6 if pos in (F(1, 2), F(5, 2)) else 0))

# ---- Bass: slap octaves; in the dial only the root on one --------------------------------------------------
BOOGIE = [(0, F(2, 5), 0, 96), (F(3, 4), F(1, 5), 0, 84), (1, F(3, 10), 12, 92), (F(3, 2), F(2, 5), 7, 86),
          (F(5, 2), F(2, 5), 0, 90), (3, F(3, 10), 12, 92), (F(7, 2), F(2, 5), 10, 84)]
for n in range(1, END_BAR):
    chord, t = PROG[n - 1], T(n)
    r = root(chord)
    if SECTION[n] == "dial":
        bass.note(t, F(3, 2), r, 70)
        continue
    for pos, dur, step, vel in BOOGIE:
        pitch = r + step
        if step == 10 and not is_tone(pitch, chord):
            pitch = r + 7
        if step == 7 and not is_tone(pitch, chord):
            pitch = r + 12
        bass.note(t + pos, dur, pitch, vel)

# ---- Drums: four on the floor, snare on 2 and 4, sixteenth hats, an open hat on the and of 4 --------------
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    if section == "dial":
        for b in range(4):
            kit.note(t + b, F(1, 2), KICK, 70 if b % 2 == 0 else 60)
        if n == 32:
            for s in range(8, 16):
                kit.note(t + F(s, 4), F(1, 4), SNARE, 58 + 5 * (s - 8))
        continue
    loud = 96 if section in ("chorus", "tuned", "chorus2") else 88
    for b in range(4):
        kit.note(t + b, F(1, 2), KICK, loud)
    kit.note(t + 1, F(1, 2), SNARE, loud + 4)
    kit.note(t + 3, F(1, 2), SNARE, loud + 6)
    for s in range(16):
        if s == 14:
            kit.note(t + F(s, 4), F(1, 4), OPEN_HAT, loud - 22)
        elif s != 15:
            kit.note(t + F(s, 4), F(1, 8), HAT, loud - 30 + (10 if s % 2 == 0 else 0))
    if n in (17, 33, 41, 49):
        kit.note(t, F(2), CRASH, loud + 6)
    if n in (16, 48):
        for s in (12, 13, 14, 15):
            kit.note(t + F(s, 4), F(1, 4), SNARE, loud - 12 + 4 * (s - 12))

for clip in (lead, keys, guitar, bass, brass, kit, radio_lead, radio_keys, static):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"keys": 0.0, "guitar": 5.5, "bass": 4.0, "lead": -13.0, "brass": 6.0, "drums": 0.0, "radio": -16.0,
        "static": 5.0}
ENERGY = {"groove": 0.55, "verse": 0.6, "chorus": 0.75, "dial": 0.35, "tuned": 0.8, "bridge": 0.65,
          "chorus2": 0.8, "groove2": 0.55}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    reverb = f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + reverb
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: static_has_a_favorite_song
title: Static Has a Favorite Song
description: >-
  A radio cue: the static between stations keeps landing on one song.
  Boogie city pop on a Rhodes, a cutting guitar with its own riff, slap bass,
  a bright synth lead and staccato trumpets; in the middle the dial drifts,
  the song comes through a weak AM signal in pieces between swells of
  static, and the station locks back in on the chorus. D major, 116 BPM.
  Generated by dev/compose_static_has_a_favorite_song.py: edit that, not
  this file.
notes:
  - 'The old cue of this name (reviewed 1.0, "Bad") left no score; this is a new composition under its id.'
  - 'Form: groove 1-8, verse 9-16, chorus 17-24, dial 25-32, tuned 33-40, bridge 41-48, chorus2 49-56, groove2 57-64; 57-64 and 1-8 are the same groove.'
  - 'The radio group is the Rhodes and the lead again, band-limited and crushed; the static is Surge FX/Radio Noise.'
  - 'Every melody is original.'
seed: 1906
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: D major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: keys, group: keys, program: electric_piano_1, volume: 104, pan: 72, expression: 106, {sfz("epiano.rhodes")}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 98, pan: 46, expression: 102, controls: {{100: 126}}, {sfz("guitar.clean")}}}
  - {{name: bass, group: bass, program: slap_bass_1, volume: 114, pan: 64, expression: 114, tuning_correction: {{mode: global, cents: -9.0}}, {sfz("bass.swag")}}}
  - {{name: lead, group: lead, program: lead_square, volume: 100, pan: 64, expression: 104, tuning_correction: {{mode: global, cents: 9.8}}, {surge("Leads/Classic Lead 2")}}}
  - {{name: brass, group: brass, program: brass_section, volume: 104, pan: 80, expression: 108, tuning_correction: {{mode: curve, interpolation: linear, max_abs_cents: 50, points: {{55: 0, 60: 10, 61: 10, 62: 10, 63: 6, 64: 8, 65: 9, 67: 4, 74: 7, 79: 0}}}}, {sfz("orchestra.trumpets_staccato")}}}
  - {{name: kit, group: drums, is_drum: true, volume: 116, pan: 64, expression: 114, {sfz("drums.muldjord")}}}
  - {{name: radio_keys, group: radio, program: electric_piano_1, volume: 104, pan: 64, expression: 106, {sfz("epiano.rhodes")}}}
  - {{name: radio_lead, group: radio, program: lead_square, volume: 100, pan: 64, expression: 104, tuning_correction: {{mode: global, cents: 9.8}}, {surge("Leads/Classic Lead 2")}}}
  - {{name: static, group: static, is_drum: true, volume: 100, pan: 64, expression: 100, {surge("FX/Radio Noise")}}}
parts:
{part("lead_part", "lead", lead)}
{part("keys_part", "keys", keys)}
{part("guitar_part", "guitar", guitar)}
{part("bass_part", "bass", bass)}
{part("brass_part", "brass", brass)}
{part("kit_part", "kit", kit)}
{part("radio_lead_part", "radio_lead", radio_lead)}
{part("radio_keys_part", "radio_keys", radio_keys)}
{part("static_part", "static", static)}
processing:
  groups:
{chain("keys", 110, 0.18, 1.6)}
{chain("guitar", 240, 0, 0)}
{chain("bass", 35, 0, 0)}
{chain("lead", 200, 0.22, 1.8)}
{chain("brass", 140, 0.16, 1.2)}
{chain("drums", 30, 0.1, 1.0)}
    radio:
      chain:
        - {{processor: highpass, cutoff_hz: 450}}
        - {{processor: lowpass, cutoff_hz: 3000}}
        - processor: pedalboard
          effects:
            - {{effect: resample, target_sample_rate: 11025}}
            - {{effect: distortion, drive_db: 8.0}}
        - {{processor: lowpass, cutoff_hz: 3400}}
        - {{processor: gain, gain_db: {GAIN["radio"]}}}
    static:
      chain:
        - {{processor: highpass, cutoff_hz: 1200}}
        - {{processor: lowpass, cutoff_hz: 9000}}
        - {{processor: gain, gain_db: {GAIN["static"]}}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 110.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.15}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [keys, guitar, bass, drums, static]
    tune: [lead, brass, radio]
  sections:
    - {{id: radio, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
