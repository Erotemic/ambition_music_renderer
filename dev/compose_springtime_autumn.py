"""The basement of Springtime's State Gallery. Writes its MusicIR v3 score:

    python3 dev/compose_springtime_autumn.py scores/active/springtime_autumn.music.yaml

Springtime for Führer (`compose_springtime_for_fuhrer.py`) cuts itself off each
time its harmony leans to the minor: the city does not allow autumn. Under the
gallery, with the pictures that are not allowed, one clarinet plays the same
waltz and lets it finish. It is the only player in the city who breathes: it is
late, it waits, it hurries a little, and it leaves notes out. An upright piano
keeps it company and sometimes stops to listen.

108 quarter notes a minute, 3/4. The tune starts in F major and goes home to
D minor. 40 bars, 1:07.
  asks      1-8    the city's first strain, and in bar 8 the minor comes
  answers   9-16   what the city never plays
  wanders  17-24   low, the middle strain
  tells    25-32   the tune in the minor from the start
  rests    33-40   half of the tune, and room; bar 40 leads to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM, BAR, END = 108, F(3), 41
OUT = Path(sys.argv[1])
rng = random.Random(1031)
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
CHORD = {"F": "F A C", "Dm": "D F A", "Gm": "G Bb D", "C7": "C E G Bb", "A7": "A C# E G", "Bb": "Bb D F", "Bbm": "Bb Db F",
         "Am": "A C E", "Em7b5": "E G Bb D", "D7": "D F# A C"}
PROG = ("F F F Dm Gm C7 A7 Dm  Gm Gm Dm Dm Em7b5 A7 Dm Dm  Bb Bb F F Gm Gm A7 A7"
        "  Dm Dm Dm Gm Gm Dm A7 Dm  F F Dm Dm Gm A7 Dm C7").split()
assert len(PROG) == END - 1


def midi(name):
    return 12 * (int(name[-1]) + 1) + NOTE[name[:-1]]


TUNE = ("C5:1.5 D5:.5 C5:1 | A5:2 G5:1 | F5:1.5 E5:.5 F5:1 | D5:3 | D5:1.5 E5:.5 D5:1 | Bb5:2 A5:1 | G5:1.5 F5:.5 E5:1 | D5:3 |"
        "-:1 D5:.5 E5:.5 F5:1 | G5:2 Bb5:1 | A5:3 | F5:1 E5:1 D5:1 | E5:1.5 F5:.5 G5:1 | C#5:2 E5:1 | D5:3 | -:3 |"
        "D4:3 | F4:2 D4:1 | C4:3 | A3:1 C4:1 F4:1 | D4:2 G4:1 | Bb4:2 G4:1 | A4:2 G4:1 | E4:1 C#4:1 -:1 |"
        "A4:1.5 Bb4:.5 A4:1 | F5:2 E5:1 | D5:1.5 C#5:.5 D5:1 | Bb4:3 | Bb4:1.5 A4:.5 G4:1 | A4:2 F4:1 | E4:1.5 F4:.5 G4:1 | D4:3 |"
        "-:3 | C5:1.5 D5:.5 C5:1 | A5:3 | -:1 F5:1 E5:1 | D5:2 Bb4:1 | A4:2 C#5:1 | D5:3 | -:2 Bb4:1")


class Clip:
    def __init__(self):
        self.events = []

    def note(self, at, dur, pitches, vel):
        at = max(F(0), F(at).limit_denominator(960))
        keys = [pitches] if isinstance(pitches, int) else list(pitches)
        dur = min(F(dur).limit_denominator(960), BAR * (END - 1) - at)
        if dur > 0:
            self.events.append((at, dur, keys, max(1, min(127, int(vel)))))

    def yaml(self, cid):
        def frac(b):
            v = F(round(F(b) * 960), 3840)
            return f"{v.numerator}/{v.denominator}"
        rows = [f"          - id: {cid}", "            at: {bar: 1, beat: 1}", "            events:"]
        for at, dur, keys, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = keys[0] if len(keys) == 1 else "[" + ", ".join(map(str, keys)) + "]"
            rows.append(f"              - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(rows)


clarinet, piano = Clip(), Clip()
bars = [[w.split(":") for w in bar.split()] for bar in TUNE.split("|")]
assert len(bars) == END - 1
for n, bar in enumerate(bars):
    at, phrase = BAR * n, n % 8
    # Late into a phrase, a little ahead in its middle, and slow to leave it.
    lean = {0: .10, 1: .05, 2: -.03, 3: 0, 4: .08, 5: -.04, 6: .06, 7: .12}[phrase]
    assert sum(F(b) for _, b in bar) == BAR, bar
    for name, beats in bar:
        beats = F(beats)
        if name != "-":
            first = at == 0
            late = 0 if first else lean + rng.uniform(-.025, .035)
            swell = (0, 6, 8, 2, 4, 10, 2, -6)[phrase]
            clarinet.note(at + F(late).limit_denominator(960), beats * F(94, 100), midi(name), 74 + swell + rng.randint(-4, 4))
        at += beats

#: The bars where the piano stops and listens.
SILENT = {8, 16, 24, 33, 36, 39}
for n, chord in enumerate(PROG, 1):
    names = CHORD[chord].split()
    classes = {NOTE[x] for x in names}
    t = BAR * (n - 1)
    root = next(p for p in range(midi("A1"), midi("A1") + 12) if p % 12 == NOTE[names[0]])
    piano.note(t, F(5, 2), root, 50 + rng.randint(-3, 3))
    if n in SILENT:
        continue
    mid = [p for p in range(midi("A3"), midi("A4")) if p % 12 in classes][:3]
    drag = F(rng.randint(10, 60), 960)
    piano.note(t + 1 + drag, F(4, 5), mid, 42 + rng.randint(-4, 4))
    if n % 4 != 0:
        piano.note(t + 2 + drag, F(3, 5), mid[1:], 36 + rng.randint(-4, 4))

FORM = [("asks", 1, 9), ("answers", 9, 17), ("wanders", 17, 25), ("tells", 25, 33), ("rests", 33, 41)]
nl = "\n"
score = f"""schema: ambition.musicir.v3
id: springtime_autumn
title: The Autumn Left In
description: >-
  The basement under Springtime's State Gallery. One clarinet and an upright
  piano play the waltz of Springtime for Führer, out of time, and let it go to
  the minor, which the city always cuts off. 3/4 at {BPM}. Written by
  dev/compose_springtime_autumn.py. Edit that file, not this one.
notes:
  - 'Jon, 2026-12-25: "I guess I will try the clarinet version in the unacceptable art basement."'
  - 'The tune is the A and B strains of springtime_for_fuhrer. Bar 8 is the D minor that the city plays as C major.'
seed: 1031
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: D minor
end: {{bar: {END}, beat: 1}}
form:
{nl.join(f"  - {{id: {n}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: 0.35, density: 0.3, loopable: true, role: '{n}'}}" for n, a, b in FORM)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: clarinet, group: clarinet, volume: 100, pan: 58, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: vpo.clarinet_solo_perf}}}}
  - {{name: piano, group: piano, volume: 100, pan: 76, expression: 100, instrument_backend: {{kind: sfz, optional: false, library_ref: freepats.upright_piano_kw}}}}
parts:
{nl.join(nl.join([f"  - id: {n}_part", f"    instrument: {n}", "    voices:", f"      - id: {n}_main", "        clips:", c.yaml(n + "_all")]) for n, c in (("clarinet", clarinet), ("piano", piano)))}
processing:
  groups:
    # A low brick room.
    clarinet:
      chain:
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: reverb, wet: 0.30, decay_seconds: 1.5}}
        - {{processor: gain, gain_db: 20.5}}
    piano:
      chain:
        - {{processor: highpass, cutoff_hz: 45}}
        - {{processor: lowpass, cutoff_hz: 4500}}
        - {{processor: reverb, wet: 0.26, decay_seconds: 1.5}}
        - {{processor: gain, gain_db: 14.5}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -20.0, ratio: 1.6, attack_ms: 20.0, release_ms: 200.0, makeup_db: 0.0, knee_db: 6.0}}
      - {{processor: limiter, target_peak_db: -5.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    clarinet: [clarinet]
    piano: [piano]
  sections:
    - {{id: basement, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END - 1} bars, {(END - 1) * 180 / BPM:.1f} s")
