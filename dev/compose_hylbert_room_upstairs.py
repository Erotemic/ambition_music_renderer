"""There's Always Room Upstairs: the lift of Hylbert's Hotel. Writes its
MusicIR v3 score:

    python3 dev/compose_hylbert_room_upstairs.py scores/active/hylbert_room_upstairs.music.yaml

Hylbert's Hotel has infinitely many floors, so there is always room one
floor up. This is the haunted wing's ballroom band (hylbert_haunted_wing) in
the lift: a swung foxtrot that climbs a minor third every sixteen bars, G
minor, Bb minor, C# minor, E minor, and then climbs once more, into G minor
at bar 1. Four floors make an octave, so the loop never stops going up. The
bass and the stride piano fold each new key back into their own register;
the tune passes between clarinet and alto sax and drops an octave where the
climb would take it out of reach, so no voice ever runs out of floors.

Each floor is sixteen bars: the door-knock tune (knock-knock, KNOCK, then a
leap) for eight, then eight of the theremin answering in long gliding notes
while the celesta knocks on doors down the corridor. The last chord of each
floor is the seventh on the flattened seventh degree, which is the dominant
of the key a minor third up: the lift's own cadence. The theremin holds its
last note there and slides up into the next floor; a celesta chime marks the
arrival. Every melody is original.

120 BPM, 4/4, swung eighths. 64 bars, about 2:08.
  floor1   1-16   G minor, the clarinet
  floor2  17-32   Bb minor, the alto sax, low
  floor3  33-48   C# minor, the clarinet, high
  floor4  49-64   E minor, sax and clarinet an octave apart; up into bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import (CELESTE, KIT, OLD_ROOM, SNARE, T, Clip, brushes, chain, clear_of, form_yaml, library, midi,
                          part, root, sfz_file, stride, surge, swing, theremin_note, tones, transpose, walk)
from score_record import write_score

BPM = 120
OUT = Path(sys.argv[1])
rng = random.Random(1933)

# ---- The floors -------------------------------------------------------------------------------------
#: (name, first bar, key offset from G minor, lead, octave shift for the lead)
FLOORS = [("floor1", 1, 0, "clarinet", 0), ("floor2", 17, 3, "sax", -12), ("floor3", 33, 6, "clarinet", 0),
          ("floor4", 49, 9, "both", -12)]
KEYS = {0: "G minor", 3: "Bb minor", 6: "C# minor", 9: "E minor"}
END_BAR = 65
FORM = [(name, a, a + 16) for name, a, _, _, _ in FLOORS]

TUNE_PROG = ["Gm", "Gm", "Cm", "D7", "Gm", "Eb7", "D7", "Gm"]
#: The answer ends on F7: in G minor the flattened seventh, in Bb minor the dominant.
ANSWER_PROG = ["Bb", "Bb", "Eb", "D7", "Gm", "Cm", "D7", "F7"]
PROG = [transpose(c, off) for _, _, off, _, _ in FLOORS for c in TUNE_PROG + ANSWER_PROG]
assert len(PROG) == END_BAR - 1

# The door-knock tune, in G minor: (beat, length, note).
TUNE = [
    [(0, 0.5, "D5"), (0.5, 0.5, "D5"), (1, 1, "D5"), (2, 1, "G5"), (3, 1, "F#5")],
    [(0, 0.5, "Eb5"), (0.5, 0.5, "D5"), (1, 2, "Bb4"), (3, 1, "A4")],
    [(0, 0.5, "C5"), (0.5, 0.5, "C5"), (1, 1, "C5"), (2, 1, "G5"), (3, 1, "F5")],
    [(0, 0.5, "Eb5"), (0.5, 0.5, "D5"), (1, 1, "C5"), (2, 1, "F#4"), (3, 1, "A4")],
    [(0, 0.5, "G5"), (0.5, 0.5, "G5"), (1, 1, "G5"), (2, 1, "Bb5"), (3, 1, "A5")],
    [(0, 1, "G5"), (1, 0.5, "F5"), (1.5, 0.5, "Eb5"), (2, 2, "Db5")],
    [(0, 0.5, "C5"), (0.5, 0.5, "Eb5"), (1, 1, "F#5"), (2, 0.5, "A5"), (2.5, 0.5, "F#5"), (3, 1, "D5")],
    [(0, 3, "G4")],
]
# The theremin's answer, in G minor.
ANSWER = [
    [(0, 2, "D5"), (2, 2, "F5")],
    [(0, 3, "Bb5"), (3, 1, "A5")],
    [(0, 2, "G5"), (2, 2, "Eb5")],
    [(0, 2, "F#5"), (2, 2, "C5")],
    [(0, 2, "D5"), (2, 2, "G5")],
    [(0, 4, "Eb5")],
    [(0, 2, "D5"), (2, 2, "F#5")],
    [(0, 4, "A5")],
]

clarinet = Clip(rng, 0.004, 3, 50, 94)          # VPO clarinet: D3 to Bb6
sax = Clip(rng, 0.004, 3, midi("C#3"), midi("G#5"))
theremin = Clip(rng, 0.0, 2, midi("C4"), midi("C7"))
celesta = Clip(rng, 0.002, 3, 60, 108)
piano = Clip(rng, 0.003, 4, midi("A0"), midi("C8"))
bass = Clip(rng, 0.003, 3, midi("E1"), midi("G3"))
kit = Clip(rng, 0.004, 5)
TUNE_CLIPS = [clarinet, sax, theremin]


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int, legato=F(9, 10)):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            clip.note(T(first_bar + k) + swing(pos), F(dur).limit_denominator(12) * legato, midi(name) + shift,
                      vel + (5 if pos == 0 else 0))


for name, first, off, lead, octave in FLOORS:
    # The tune: eight bars of door knocks.
    if lead in ("clarinet", "both"):
        play(TUNE, first, clarinet, 90 + off // 3, off + (octave + 12 if lead == "both" else octave))
    if lead in ("sax", "both"):
        play(TUNE, first, sax, 92, off + octave)
    # The answer: the theremin's long notes; the last one slides up into the next floor.
    for k, bar in enumerate(ANSWER):
        for pos, dur, note in bar:
            at, length = T(first + 8 + k) + pos, F(dur)
            pitch = midi(note) + off
            if k == 7:
                theremin.note(at, length - F(1, 8), pitch, 88)
                theremin.bends += [(at + i * F(1, 4), round(6 * i * 8192 / 200)) for i in range(17)]
                theremin.bends.append((at + length, 0))
            else:
                theremin_note(theremin, at, length, pitch, 86, scoop=120 if dur >= 3 else 0)
    # Knocks on doors down the corridor, in the answer: three repeated chord tones, high.
    for k in (1, 3, 5):
        n = first + 8 + k
        # A chord tone clear of the theremin, which is still sounding as the celesta rings on.
        pool = clear_of([theremin], tones(PROG[n - 1], "C6", "C7"), T(n) + 2, F(3))
        if not pool:
            continue
        top = pool[1] if len(pool) > 1 else pool[0]
        for pos, dur in ((2, 0.5), (2.5, 0.5), (3, 1)):
            celesta.note(T(n) + swing(pos), F(dur) * F(4, 5), top, 58 if pos < 3 else 64)
    # The floor's chime: the new key's fifth and then its root, an octave apart.
    home = root(PROG[first - 1], "F5")
    celesta.note(T(first), F(3, 2), home + 7, 70)
    celesta.note(T(first) + F(1, 2), F(5, 2), home + 12, 74)

# ---- The band ----------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    chord, at = PROG[n - 1], T(n)
    in_answer = (n - 1) % 16 >= 8
    stride(piano, at, chord, TUNE_CLIPS, 72 if in_answer else 74, 60)
    walk(bass, at, chord, PROG[n % len(PROG)])
    brushes(kit, at, ride=not in_answer)
    # The lift moves: a brush crescendo up into each new floor.
    if n % 16 == 0:
        for i in range(6):
            kit.note(at + 2 + F(i, 3), F(1, 8), SNARE, 40 + 6 * i)

for clip in (clarinet, sax, theremin, celesta, piano, bass, kit):
    clip.trim(T(END_BAR))

GAIN = {"clarinet": 7.0, "sax": 3.0, "theremin": -12.0, "celesta": 8.0, "piano": 4.0, "bass": 2.0, "kit": 15.0}
ENERGY = {"floor1": 0.55, "floor2": 0.6, "floor3": 0.65, "floor4": 0.7}

score = f"""schema: ambition.musicir.v3
id: hylbert_room_upstairs
title: There's Always Room Upstairs
description: >-
  The lift of Hylbert's Hotel: the haunted wing's ballroom band, climbing.
  A swung foxtrot that rises a minor third every sixteen bars, G minor, Bb
  minor, C# minor, E minor, and into G minor again at the loop, so it never
  stops going up. A door-knock tune in clarinet and alto sax, a theremin
  answering in long gliding notes, a celesta chime at every floor. 120 BPM.
  Generated by dev/compose_hylbert_room_upstairs.py: edit that, not this file.
notes:
  - 'Not yet placed in any room. Kin to hylbert_haunted_wing: the same band and rooms.'
  - 'Form: floor1 1-16 (G minor), floor2 17-32 (Bb minor), floor3 33-48 (C# minor), floor4 49-64 (E minor). Each floor ends on the dominant of the next; bar 64 leads into bar 1.'
  - 'Every melody is original.'
seed: 1933
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: G minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form_yaml(FORM, ENERGY, 0.6)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 52, expression: 108, modulation: 90, {library("vpo.clarinet_solo_perf")}}}
  - {{name: sax, group: sax, program: alto_sax, volume: 102, pan: 58, expression: 106, {library("winds.alto_sax")}}}
  - {{name: theremin, group: theremin, program: lead_calliope, volume: 96, pan: 78, expression: 100, {surge("Templates/Init Sine")}}}
  - {{name: celesta, group: celesta, program: celesta, volume: 96, pan: 70, expression: 100, {sfz_file(CELESTE)}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 44, expression: 104, {library("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 108, pan: 64, expression: 110, {library("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 104, {KIT}}}
parts:
{part("clarinet_part", "clarinet", clarinet)}
{part("sax_part", "sax", sax)}
{part("theremin_part", "theremin", theremin)}
{part("celesta_part", "celesta", celesta)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("clarinet", GAIN["clarinet"], 150, 0.3, 2.2, OLD_ROOM)}
{chain("sax", GAIN["sax"], 120, 0.3, 2.2, OLD_ROOM)}
{chain("theremin", GAIN["theremin"], 200, 0.36, 2.6, OLD_ROOM)}
{chain("celesta", GAIN["celesta"], 300, 0.4, 2.8)}
{chain("piano", GAIN["piano"], 60, 0.28, 2.2, OLD_ROOM)}
{chain("bass", GAIN["bass"], 35, 0.12, 1.6)}
{chain("kit", GAIN["kit"], 60, 0.24, 1.8, OLD_ROOM)}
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
    tune: [clarinet, sax, theremin]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
