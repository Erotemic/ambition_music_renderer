"""Support Theme (Swing): the swing-band Support Theme, kept as its own radio cue. Writes its MusicIR v3 score:

    python3 dev/compose_support_theme_swing.py scores/active/support_theme_swing.music.yaml

It was Mary-O's level music from 2026-12-17 until 2026-12-18. Jon: "It sounds cool and all, but
it doesn't fit with the rest of the mary-o game"; keep it "as something else". The level theme is
now dev/compose_support_theme.py (electric guitar and Salamander piano).

The first version (scores/archive/support_theme_v1.music.yaml, a General MIDI
score) had one good cell, the motto: a triplet run up a major triad into
swung arpeggios, two bars a phrase, with a reply over IV and V. But every bar
of its 32 was that same rhythm on two square waves and a synth bass. Jon:
it "still sounds like it", and asked for the You Are Too Slow treatment, not
ska. Auditions on 2026-12-17 chose a swing band with a synth lead (Butter,
steadied; see dev/mary_o_band.py), and the cue is written as game music:

- It loops invisibly: the last bar is the F7 that every phrase ends on, and
  bar 1 is the band's vamp on Bb with the horns' riff, so the seam is a
  cadence in time with no drop in the band.
- The hook comes in at bar 3 and is heard three times, each time dressed
  differently (alone; over backgrounds with its reply in the horns; with the
  band shouting and the horns doubling the reply).
- A bridge with a new tune in long notes is the contrast the old cue lacked.
- The synth lead sits from F4 to C6; crashes only start sections; the coin
  turn comes twice a loop.

144 BPM, swung, 4/4. Bb major. 34 bars, about 57 s; the whole file loops.
  vamp      1-2    Bb Gm7: the horns' riff over the band, a push into the tune
  a         3-10   the motto on the synth
  a2       11-18   the motto over clarinet and tenor-sax backgrounds; the reply in the horns
  bridge   19-26   Eb Eb Cm7 Cm7 F7 F7 Bb F7: a long-note tune, the horns answering; the bass in two
  a3       27-34   the motto with shout comping; the reply on synth and horns; the coin turn
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from mary_o_swing_band import (
    CRASH, GROUPS, INSTRUMENTS, MASTER, Band, T, form_yaml, guide_tones, midi, walk,
)
from score_record import write_score

BPM = 144
OUT = Path(sys.argv[1])
band = Band(random.Random(2026121702))

FORM = [("vamp", 1, 3), ("a", 3, 11), ("a2", 11, 19), ("bridge", 19, 27), ("a3", 27, 35)]
END_BAR = 35
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
MOTTO_CHORDS = ["Bb", "Bb", "Eb", "F7", "Bb", "Gm7", "Eb", "F7"]
HARMONY = {"vamp": ["Bb", "Gm7"], "a": MOTTO_CHORDS, "a2": MOTTO_CHORDS,
           "bridge": ["Eb", "Eb", "Cm7", "Cm7", "F7", "F7", "Bb", "F7"], "a3": MOTTO_CHORDS}
PROG = [c for name, _, _ in FORM for c in HARMONY[name]]
assert len(PROG) == END_BAR - 1

#: The motto, from the first version, moved from C to Bb: four 2-bar phrases of 8 notes a bar.
#: The last phrase is its reply over IV and V.
MOTTO = [
    ["Bb4", "D5", "F5", "Bb5", "F5", "D5", "Bb4", "D5"], ["F5", "D5", "Bb4", "F4", "Bb4", "D5", "F5", "Bb5"],
    ["G5", "Eb5", "Bb5", "G5", "Eb5", "Bb4", "G4", "Bb4"], ["A4", "C5", "F5", "A5", "C6", "A5", "F5", "C5"],
    ["F5", "D5", "Bb4", "D5", "F5", "Bb5", "F5", "D5"], ["G5", "D5", "Bb4", "G4", "Bb4", "D5", "G5", "D5"],
    ["Bb4", "Eb5", "G5", "Bb5", "G5", "Eb5", "Bb4", "G4"], ["A4", "C5", "F5", "A5", "C6", "A5", "F5", "C5"],
]
#: Its rhythm, swung: a triplet run in, then swung eighths, the last note anticipating the next bar...
MID_BAR = [(F(0), F(1, 3)), (F(1, 3), F(1, 3)), (F(2, 3), F(1, 3)), (F(1), F(2, 3)), (F(5, 3), F(1, 3)),
           (F(2), F(2, 3)), (F(8, 3), F(1)), (F(11, 3), F(1, 3))]
#: ...and a phrase's second bar lands its last note on four and holds it.
END_BAR_RHYTHM = MID_BAR[:6] + [(F(8, 3), F(1, 3)), (F(3), F(1))]

#: The bridge tune: long notes in a sequence, (bar in the bridge, beat, length, note).
BRIDGE = [
    (0, 0, 2, "G5"), (0, 2, 1, "Bb5"), (0, 3, F(2, 3), "G5"), (0, F(11, 3), F(1, 3), "F5"),
    (1, 0, 2, "Eb5"),
    (2, 0, 2, "G5"), (2, 2, 1, "Eb5"), (2, 3, F(2, 3), "F5"), (2, F(11, 3), F(1, 3), "G5"),
    (3, 0, 2, "Bb5"),
    (4, 0, 2, "A5"), (4, 2, 1, "C6"), (4, 3, F(2, 3), "A5"), (4, F(11, 3), F(1, 3), "G5"),
    (5, 0, 2, "F5"),
    (6, 0, 1, "D5"), (6, 1, 1, "F5"), (6, 2, 2, "Bb5"),
    (7, 0, 1, "A5"), (7, 1, F(2, 3), "G5"), (7, F(5, 3), F(1, 3), "F5"), (7, 2, 1, "Eb5"), (7, 3, 1, "C5"),
]
#: The vamp's riff, clarinet over tenor sax: it carries the loop's seam into the motto.
#: (bar in the vamp, beat, length, clarinet note, sax note)
VAMP_RIFF = [
    (0, 0, F(2, 3), "F5", "D4"), (0, F(5, 3), F(1, 3), "D5", "Bb3"), (0, 2, F(2, 3), "F5", "D4"),
    (0, F(8, 3), F(4, 3), "G5", "D4"),
    (1, 1, F(2, 3), "F5", "D4"), (1, F(5, 3), F(1, 3), "D5", "Bb3"), (1, 2, F(2, 3), "Bb4", "G3"),
    (1, F(8, 3), F(1, 3), "C5", "A3"),
]
#: The horns' answer in the bridge's held bars: four swung eighths up the chord, clarinet over the sax an octave down.
ANSWERS = {1: ["Bb4", "C5", "Eb5", "G5"], 3: ["G4", "Bb4", "C5", "Eb5"], 5: ["A4", "C5", "Eb5", "F5"]}


def motto_phrase(clip, bar: int, rows: list[list[str]], vel: int, octave: int = 0):
    for i, notes in enumerate(rows):
        rhythm = END_BAR_RHYTHM if i % 2 else MID_BAR
        for (at, dur), name in zip(rhythm, notes):
            accent = 10 if at in (0, 1, 2, 3) else (6 if at % 1 == F(2, 3) else 0)
            clip.note(T(bar + i) + at, dur * F(9, 10), midi(name) + octave, vel + accent)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, _ in FORM:
    if name in ("a", "a2", "a3"):
        melody = MOTTO if name != "a2" else MOTTO[:6]
        motto_phrase(band.lead, a, melody, {"a": 82, "a2": 84, "a3": 90}[name])
        if name == "a2":
            # The reply goes to the horns: clarinet at pitch, tenor sax an octave under.
            motto_phrase(band.clarinet, a + 6, MOTTO[6:], 88)
            motto_phrase(band.sax, a + 6, MOTTO[6:], 82, octave=-12)
        if name == "a3":
            motto_phrase(band.clarinet, a + 6, MOTTO[6:], 80)
            motto_phrase(band.sax, a + 6, MOTTO[6:], 74, octave=-12)
    if name == "vamp":
        for k, beat, length, high, low in VAMP_RIFF:
            band.clarinet.note(T(a + k) + beat, length * F(9, 10), midi(high), 94 if beat % 1 == 0 else 86)
            band.sax.note(T(a + k) + beat, length * F(9, 10), midi(low), 88 if beat % 1 == 0 else 80)
    if name == "bridge":
        for k, beat, length, note in BRIDGE:
            band.lead.note(T(a + k) + beat, F(length) * F(9, 10), midi(note), 88 if beat == 0 else 82)
        for k, line in ANSWERS.items():
            for j, note in enumerate(line):
                at = T(a + k) + [F(2), F(8, 3), F(3), F(11, 3)][j]
                length = F(1, 3) if j == 3 else F(2, 3) if j % 2 == 0 else F(1, 3)
                band.clarinet.note(at, length * F(9, 10), midi(note), 96 + (6 if j % 2 == 0 else 0))
                band.sax.note(at, length * F(9, 10), midi(note) - 12, 90 + (6 if j % 2 == 0 else 0))

# The backgrounds in a2: tenor sax and clarinet hold the chords' guide tones under the motto.
voices = None
for n in range(11, 17):
    voices = guide_tones(PROG[n - 1], voices)
    band.sax.note(T(n), F(15, 4), voices[0], 58)
    band.clarinet.note(T(n), F(15, 4), voices[1], 54)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    at, chord, section = T(n), PROG[n - 1], SECTION[n]
    nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
    k = n - next(a for nm, a, _ in FORM if nm == section)
    # The bass walks, except for the bridge's first half, which is in two.
    if section == "bridge" and k < 4:
        band.two_feel(at, chord)
    else:
        walk(band.bass, at, chord, nxt, vel=84)
    # The piano: Charleston, held chords in the bridge's first half, shout comping in a3.
    style = "whole" if section == "bridge" and k < 4 else "shout" if section == "a3" else "charleston"
    band.comp(at, chord, style, 66 if section == "vamp" else 72)
    # The kit: the ride, the hat in the bridge's first half; a crash only where a section starts.
    band.ride(at, 80 if section in ("a3", "vamp") else 74, hat=section == "bridge" and k < 4)
    if k == 0 and section != "vamp":
        band.kit.note(at, F(2), CRASH, 92 if section == "a3" else 84)
    # Pushes into every phrase of the motto, and into the bridge and the return.
    last_of_section = any(b == n + 1 for _, _, b in FORM)
    if section != "bridge" and (k % 2 == 1 or last_of_section):
        band.push(at, nxt, 98 if section == "a3" else 92, horns=section == "a3" and not k >= 6)
    elif section == "bridge" and k == 7:
        band.push(at, nxt, 98, horns=True)
    if last_of_section and section in ("vamp", "a2"):
        band.fill(at, 64)

# The coin turn: at the end of a, and over the loop's last held note.
band.coin_turn(T(10), "F")
band.coin_turn(T(34), "F")

band.trim(T(END_BAR))

ENERGY = {"vamp": 0.6, "a": 0.7, "a2": 0.75, "bridge": 0.65, "a3": 0.85}
score = f"""schema: ambition.musicir.v3
id: support_theme_swing
title: Support Theme (Swing)
description: >-
  A swing band with a synth lead, Bb major at 144 BPM.
  The first version's motto, a triplet run into swung arpeggios, on a
  steadied Surge Butter lead over walking upright bass, piano comping and a
  swung ride; trombone pushes into every phrase; clarinet and tenor-sax
  backgrounds and answers; a long-note bridge; a xylophone coin turn.
  Generated by dev/compose_support_theme_swing.py: edit that, not this file.
notes:
  - 'Form: vamp 1-2, a 3-10, a2 11-18, bridge 19-26, a3 27-34; the whole file loops (F7 into the Bb vamp).'
  - 'The motto and its reply are the first version''s cells; the bridge tune and every other part are new.'
seed: 2026121702
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: Bb major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.7)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
{INSTRUMENTS}
parts:
{band.parts()}
processing:
  groups:
{GROUPS}
{MASTER}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano, bass, kit]
    tune: [lead, sax, clarinet, xylophone, bones]
  sections:
    - {{id: level, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
