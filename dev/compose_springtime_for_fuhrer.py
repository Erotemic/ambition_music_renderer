"""Springtime, the capital of the Evil dimension. Writes its MusicIR v3 score:

    python3 dev/compose_springtime_for_fuhrer.py scores/active/springtime_for_fuhrer.music.yaml

Jon, 2026-12-25: "it's like you're dancing and having a good time, but you
know the army's behind the door"; "it should work completely on its own as a
waltz, completely on its own as a march", and the game moves the ratio.

So this is two pieces on one set of chords. A bar has six eighths. The waltz
feels them in three (3/4), and the march feels them in two (6/8). Each has its
own tune, bass and accompaniment, and the tunes are counterpoint.

The waltz is in F major and the march is in D minor, which has the same notes.
The march has its own chords (`UNDER`), a third below the waltz's, so the two
agree, and more march turns the happy tune sad with no change to it. Jon,
2026-12-25, on a first march in F: "does not feel sinister at all. It feels
like triumphant". So there is no skipping rhythm, no oom-pah and no high brass:
the bass stays on one note, the tune is low and narrow, and the cellos grind.

The city does not allow autumn. In the eighth bar of each strain, and at the
turn before its end, the harmony leans to the minor, and the next bar is
bright again before the minor can come.

156 quarter notes a minute: the march is at 104 steps. F major. 64 bars, 1:14.
  a1    1-16   the violins have the tune
  a2   17-32   the clarinet has it
  b    33-48   the violins sing low, in B flat
  a3   49-64   violins and clarinet; the last bar leads into bar 1

Every melody is original.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 156
BAR = F(3)
OUT = Path(sys.argv[1])
rng = random.Random(1225)
SNARE, DRUM = 62, 60

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
CHORD = {"F": "F A C", "F7": "F A C Eb", "Dm": "D F A", "Gm": "G Bb D", "C7": "C E G Bb", "A7": "A C# E G",
         "Bb": "Bb D F", "Bbm": "Bb Db F", "Am": "A C E"}
A = "F F F Dm Gm C7 A7 C7 F F7 Bb Bbm C7 C7 F F".split()
A3 = A[:15] + ["C7"]
B = "Bb Bb F F Gm Gm C7 C7 Am Dm Gm C7 A7 Dm Gm C7".split()
PROG = A + A + B + A3
END = 65
assert len(PROG) == END - 1


def midi(name):
    return 12 * (int(name[-1]) + 1) + NOTE[name[:-1]]


def T(bar):
    return BAR * (bar - 1)


def tones(chord, low, high):
    classes = {NOTE[n] for n in CHORD[chord].split()}
    return [p for p in range(midi(low), midi(high) + 1) if p % 12 in classes]


def root(chord, low="E1"):
    return next(p for p in range(midi(low), midi(low) + 12) if p % 12 == NOTE[CHORD[chord].split()[0]])


class Clip:
    def __init__(self, drift=0.0, jitter=3):
        self.events, self.drift, self.jitter = [], drift, jitter

    def note(self, at, dur, pitches, vel):
        at = F(at)
        if self.drift and at > 0:
            at = max(F(0), at + F(rng.uniform(-self.drift, self.drift)).limit_denominator(960))
        keys = [pitches] if isinstance(pitches, int) else list(pitches)
        dur = min(F(dur), T(END) - at)
        self.events.append((at, dur, keys, max(1, min(127, int(vel + rng.randint(-self.jitter, self.jitter))))))

    def yaml(self, cid):
        def frac(b):
            v = F(round(F(b) * 960), 3840)
            return f"{v.numerator}/{v.denominator}"
        rows = [f"          - id: {cid}", "            at: {bar: 1, beat: 1}", "            events:"]
        for at, dur, keys, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = keys[0] if len(keys) == 1 else "[" + ", ".join(map(str, keys)) + "]"
            rows.append(f"              - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(rows)


def tune(text):
    """Bars split by `|`. A note is `name:beats`, and `-` is a rest."""
    bars = []
    for bar in text.split("|"):
        at, notes = F(0), []
        for word in bar.split():
            name, beats = word.split(":")
            if name != "-":
                notes.append((at, F(beats), midi(name)))
            at += F(beats)
        assert at == BAR, bar
        bars.append(notes)
    return bars


# The waltz.
WALTZ_A = tune("C5:1.5 D5:.5 C5:1 | A5:2 G5:1 | F5:1.5 E5:.5 F5:1 | D5:3 | D5:1.5 E5:.5 D5:1 | Bb5:2 A5:1 | G5:1.5 F5:.5 E5:1 | E5:1 G5:1 C6:1 |"
               "C5:1.5 D5:.5 C5:1 | C6:2 A5:1 | Bb5:1.5 A5:.5 Bb5:1 | Db6:2 Bb5:1 | C6:1 Bb5:1 G5:1 | E5:1 F5:1 G5:1 | F5:3 | F5:1 -:1 Bb4:1")
WALTZ_A3 = WALTZ_A[:15] + tune("G5:1 E5:1 Bb4:1")
WALTZ_B = tune("D5:3 | F5:2 D5:1 | C5:3 | A4:1 C5:1 F5:1 | D5:2 G5:1 | Bb5:2 G5:1 | E5:3 | G5:1 F5:1 E5:1 |"
               "E5:2 C5:1 | F5:2 D5:1 | G5:2 D5:1 | Bb5:2 G5:1 | A5:2 G5:1 | F5:2 A5:1 | Bb5:1 A5:1 G5:1 | G5:1 E5:1 D5:1")
# The march. It is felt in two, and each step is as heavy as the other.
MARCH_A = tune("D3:1.5 D3:1 E3:.5 | F3:1.5 D3:1.5 | D3:1.5 F3:1 G3:.5 | A3:3 | Bb3:1.5 A3:1 G3:.5 | G3:1.5 E3:1.5 | A3:1.5 G3:1 E3:.5 | E3:1.5 D3:1.5 |"
               "D3:1.5 D3:1 E3:.5 | F3:1.5 Eb3:1.5 | D3:1.5 F3:1 G3:.5 | F3:1.5 Db3:1.5 | E3:1.5 G3:1 E3:.5 | Bb3:1.5 G3:1 E3:.5 | D3:3 | D3:1.5 -:1.5")
MARCH_A3 = MARCH_A[:15] + tune("E3:1.5 E3:1.5")
MARCH_B = tune("G3:1.5 G3:1 A3:.5 | Bb3:1.5 G3:1.5 | F3:1.5 G3:1 A3:.5 | A3:1.5 F3:1.5 | G3:1.5 G3:1 A3:.5 | D4:1.5 Bb3:1.5 | G3:1.5 E3:1.5 | E3:1.5 F3:1 G3:.5 |"
               "A3:1.5 E3:1.5 | A3:1.5 F3:1.5 | Bb3:1.5 G3:1.5 | Bb3:1.5 G3:1.5 | C#4:1.5 A3:1.5 | D4:1.5 A3:1.5 | Bb3:1.5 G3:1.5 | G3:1.5 E3:1.5")
#: The march's bass and chord under each chord of the waltz.
UNDER = {"F": ("D", "D F A"), "F7": ("Eb", "A C Eb"), "Dm": ("D", "D F A"), "Gm": ("G", "G Bb D"), "C7": ("E", "E G Bb"),
         "A7": ("A", "A C# E G"), "Bb": ("G", "G Bb D"), "Bbm": ("Bb", "Bb Db F"), "Am": ("A", "A C E")}

violins, clarinet, waltz_strings, harp, waltz_bass, piano = Clip(.006), Clip(.008), Clip(.004), Clip(.004), Clip(.003), Clip(.003)
horns, trombones, trumpets, tuba, cellos = Clip(.002, 2), Clip(.002, 2), Clip(.002, 2), Clip(.001, 2), Clip(.001, 2)
# The boots do not drift.
snare, drum = Clip(0, 4), Clip(0, 2)


def play(bars, first, clip, vel, shift=0, legato=F(95, 100), strong=(F(0),)):
    for k, bar in enumerate(bars):
        # Each four bars breathe up and down.
        shape = (0, 4, 6, 1)[k % 4]
        for at, dur, key in bar:
            clip.note(T(first + k) + at, dur * legato, key + shift, vel + shape + (6 if at in strong else 0))


# Who has the waltz.
play(WALTZ_A, 1, violins, 76)
play(WALTZ_A, 17, clarinet, 80)
play(WALTZ_B, 33, violins, 80)
play(WALTZ_A3, 49, violins, 80)
play(WALTZ_A3, 49, clarinet, 72, -12)
# The violins answer the clarinet in the long notes, high and soft.
for bar, names in ((20, "A5 F5"), (24, "E5 G5"), (28, "F5 Db5"), (31, "A5 C6")):
    for i, name in enumerate(names.split()):
        violins.note(T(bar) + 1 + i, F(9, 10), midi(name), 56)
# The clarinet answers the violins in the middle strain.
for bar, names in ((35, "A4 C5 F5"), (39, "G4 Bb4 C5"), (43, "Bb4 D5 G4"), (46, "A4 D5 F4")):
    for i, name in enumerate(names.split()):
        clarinet.note(T(bar) + i, F(9, 10), midi(name), 60)

for bar in range(1, END):
    chord, t = PROG[bar - 1], T(bar)
    deep = root(chord)
    fifth = deep + 7 if (deep + 7) % 12 in {NOTE[n] for n in CHORD[chord].split()} else deep + 12
    # Waltz: a bass on one, the chord on two and three, the harp up the bar.
    waltz_bass.note(t, F(3, 4), deep + (0 if bar % 2 else fifth - deep), 82)
    mid = tones(chord, "E4" if chord not in ("Bb", "Bbm") else "D4", "C5")[:3]
    for beat in (1, 2):
        waltz_strings.note(t + beat, F(1, 2), mid, 60 if beat == 1 else 54)
        piano.note(t + beat, F(1, 2), [p - 12 for p in mid], 50)
    piano.note(t, F(3, 4), deep + 24, 56)
    run = tones(chord, "F3", "F5")
    if 33 <= bar < 49:
        for i in range(6):
            harp.note(t + F(i, 2), F(1), run[i % len(run)], 62 - i * 2)
    else:
        for i in range(3):
            harp.note(t + F(i, 10), F(2), run[i + 1], 60)
    # March: the bass does not move on the second step. The cellos grind on
    # one note, and the horns hold a dark chord.
    low, names = UNDER[chord]
    classes = {NOTE[n] for n in names.split()}
    floor = next(p for p in range(midi("Bb1"), midi("Bb1") + 12) if p % 12 == NOTE[low])
    tuba.note(t, F(5, 4), floor, 88)
    tuba.note(t + F(3, 2), F(5, 4), floor, 84)
    for i in range(6):
        cellos.note(t + F(i, 2), F(2, 5), floor + 12, 84 if i % 3 == 0 else 58)
    horns.note(t, F(14, 5), [p for p in range(midi("D3"), midi("D4")) if p % 12 in classes][:3], 60)
    # The snare: even taps, and a weight on each step. Near the end of each
    # strain it plays closer, then stands back.
    phrase = (bar - 1) % 16
    near = 6 if phrase in (13, 14) else 0
    pattern = {F(i, 2): (72 if i % 3 == 0 else 34) for i in range(6)}
    if phrase % 8 == 7:
        pattern = {F(i, 4): 30 + 3 * i for i in range(12)}
        pattern[F(0)], pattern[F(3, 2)] = 72, 72
    for at, vel in pattern.items():
        snare.note(t + at, F(1, 5), SNARE, vel + near)
    drum.note(t, F(1), DRUM, 92 + near)
    drum.note(t + F(3, 2), F(1), DRUM, 88 + near)

STEPS = (F(0), F(3, 2))
play(MARCH_A, 1, trombones, 78, 0, F(9, 10), STEPS)
play(MARCH_A, 17, trombones, 80, 0, F(9, 10), STEPS)
play(MARCH_B, 33, trombones, 82, 0, F(9, 10), STEPS)
play(MARCH_A3, 49, trombones, 84, 0, F(9, 10), STEPS)
# The trumpets are the war: cold, an octave over the trombones and no higher.
for bars, first in ((MARCH_A, 1), (MARCH_A, 17), (MARCH_B, 33), (MARCH_A3, 49)):
    play(bars, first, trumpets, 76, 12, F(9, 10), STEPS)

PARTS = {"violins": violins, "clarinet": clarinet, "strings": waltz_strings, "harp": harp, "bass": waltz_bass, "piano": piano,
         "horns": horns, "trombones": trombones, "trumpets": trumpets, "tuba": tuba, "cellos": cellos, "snare": snare, "drum": drum}
#: name: (library reference, pan, highpass, reverb, decay, gain in dB). The gains come from dev/measure_stems.py.
SOUND = {
    "violins": ("strings.violins_1", 50, 180, .28, 2.2, 13.0), "clarinet": ("vpo.clarinet_solo_perf", 76, 150, .24, 2.0, 17.0),
    "strings": ("vpo.strings", 58, 140, .26, 2.0, 14.5), "harp": ("folk.harp", 38, 90, .28, 2.2, 15.0),
    "bass": ("bass.meatbass_pizz", 64, 35, .12, 1.4, 6.5), "piano": ("freepats.upright_piano_kw", 84, 110, .18, 1.6, 3.5),
    "horns": ("orchestra.horns_sustain", 46, 90, .34, 2.8, 3.0), "trombones": ("orchestra.trombones_sustain", 72, 90, .26, 2.2, 12.0),
    "trumpets": ("orchestra.trumpets_sustain", 58, 160, .34, 2.8, 8.5), "tuba": ("orchestra.tuba_sustain", 66, 40, .16, 1.6, 9.0),
    "cellos": ("strings.celli_staccato", 54, 60, .22, 2.0, 10.0),
    "snare": ("orchestra.snare_march", 70, 160, .42, 3.0, 18.0), "drum": ("orchestra.bass_drum", 62, 30, .40, 3.2, 5.0),
}
gain = {k: v[5] for k, v in SOUND.items()}
#: The march is heard through a door: its brass and snare have no bright edge.
DARK = {n: f"\n        - {{processor: lowpass, cutoff_hz: {hz}}}" for n, hz in (("trombones", 2600), ("trumpets", 3600), ("horns", 2400), ("snare", 5000))}
FORM = [("a1", 1, 17), ("a2", 17, 33), ("b", 33, 49), ("a3", 49, 65)]
nl = "\n"
score = f"""schema: ambition.musicir.v3
id: springtime_for_fuhrer
title: Springtime for Führer
description: >-
  Springtime, the capital of the Evil dimension. A pretty waltz in 3/4 and an
  army's march in 6/8, in F major and D minor, in the same bars. Each is a whole
  piece alone, and the game moves the ratio. 156 quarters or 104
  steps a minute. Written by dev/compose_springtime_for_fuhrer.py. Edit that
  file, not this one.
notes:
  - 'Jon, 2026-12-25: like you are dancing and having a good time, but you know the army is behind the door.'
  - 'The harmony leans to the minor in bars 7 and 12 of a strain, and is made bright again before the minor comes.'
  - 'Every melody is original. The title is a joke about a famous show tune, and no part of that tune is here.'
seed: 1225
timebase: {{ppq: 960}}
meter: 3/4
tempo: {BPM}
key: F major
end: {{bar: {END}, beat: 1}}
form:
{nl.join(f"  - {{id: {n}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: 0.55, density: 0.6, loopable: true, role: '{n}'}}" for n, a, b in FORM)}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
{nl.join(f"  - {{name: {n}, group: {n}, {'is_drum: true, ' if n in ('snare', 'drum') else ''}volume: 100, pan: {s[1]}, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: {s[0]}}}}}" for n, s in SOUND.items())}
parts:
{nl.join(nl.join([f"  - id: {n}_part", f"    instrument: {n}", "    voices:", f"      - id: {n}_main", "        clips:", c.yaml(n + "_all")]) for n, c in PARTS.items())}
processing:
  groups:
{nl.join(f"    {n}:{nl}      chain:{nl}        - {{processor: highpass, cutoff_hz: {s[2]}}}{DARK.get(n, '')}{nl}        - {{processor: reverb, wet: {s[3]}, decay_seconds: {s[4]}}}{nl}        - {{processor: gain, gain_db: {gain[n]}}}" for n, s in SOUND.items())}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: limiter, target_peak_db: -2.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  # The game's ratio is the gains of these layers (`audio/music_cues.ron`).
  layers:
    waltz_tune: [violins, clarinet]
    waltz_band: [strings, harp, bass, piano]
    boots: [snare, drum]
    march_band: [horns, tuba, cellos]
    march_tune: [trombones]
    war: [trumpets]
  sections:
    - {{id: city, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
# The clashes between the two tunes: a minor second on a step that both feel.
bad = []
for wt, first in ((WALTZ_A, 1), (WALTZ_B, 33)):
    mt = MARCH_A if first == 1 else MARCH_B
    for k, (w, m) in enumerate(zip(wt, mt)):
        for at, d, p in w:
            for at2, d2, q in m:
                lap = min(at + d, at2 + d2) - max(at, at2)
                if lap >= F(1, 2) and (p - q) % 12 in (1, 11):
                    bad.append((first + k, float(max(at, at2)), float(lap), p, q))
print(f"wrote {OUT}: {END - 1} bars, {(END - 1) * 180 / BPM:.1f} s; semitone clashes {bad}")
