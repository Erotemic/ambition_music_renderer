"""A Possible Morning: setting out from Hobford. Writes its MusicIR v3 score:

    python3 dev/compose_a_possible_morning.py scores/active/a_possible_morning.music.yaml

The first version (scores/archive/a_possible_morning_v1.music.yaml) was
written as start-menu music, "soft, melancholy, futuristic ... only
slightly hopeful". It plays where the game starts: Hobford Lane, the High
Meadow and the Gate Clearing in the intro, and the Green Room of the boss
stage. Jon gave it 5.9: "a bit sad, I want to start the game on a more
upbeat note." This one is the morning you set out: a bright folk-orchestral
tune in D at 126, a galloping fiddle hook from the first bar, horns that
call toward the dangerous outskirts, and a lighter turn through the meadow.
No flute.

4/4, quarter = 126. D major. 44 bars, about 84 s.
  intro     1-2    the guitar and the frame drum, the harp climbing
  hook      3-10   the fiddle's hook over the band
  hook2    11-18   the hook again, the horns in thirds under it, the glockenspiel on the long notes
  outskirts 19-26  B minor: the horns call, the fiddle answers, the timpani drive
  meadow   27-34   G major: the glockenspiel and the harp take the hook, lighter
  home     35-42   the whole band on the hook
  tag      43-44   a turn back to the top
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 126
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120520)
E, S = F(1, 2), F(1, 4)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, CRASH, RIDE = 36, 38, 42, 49, 51
FRAME, FRAME_RIM = 60, 63
TAMB = (60, 61, 62)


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


FORM = [("intro", 1, 3), ("hook", 3, 11), ("hook2", 11, 19), ("outskirts", 19, 27), ("meadow", 27, 35),
        ("home", 35, 43), ("tag", 43, 45)]
END_BAR = 45
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}
HOOK_CHORDS = ["D", "G", "Em", "A", "D", "Bm", "G|A", "D"]
OUTSKIRTS = ["Bm", "G", "D", "A", "Bm", "G", "Em", "A"]
MEADOW = ["G", "C", "Am", "D", "G", "Em", "C|D", "G"]
BARS = {"intro": ["D", "D"], "hook": HOOK_CHORDS, "hook2": HOOK_CHORDS, "outskirts": OUTSKIRTS, "meadow": MEADOW,
        "home": HOOK_CHORDS, "tag": ["G", "A"]}
HALVES = []
for name, _, _ in FORM:
    for bar in BARS[name]:
        first, _, second = bar.partition("|")
        HALVES += [first, second or first]
assert len(HALVES) == 2 * (END_BAR - 1)
CHORD = {"D": ("D", "F#", "A"), "G": ("G", "B", "D"), "Em": ("E", "G", "B"), "A": ("A", "C#", "E"),
         "Bm": ("B", "D", "F#"), "C": ("C", "E", "G"), "Am": ("A", "C", "E")}


def chord_at(n: int, beat=0) -> str:
    return HALVES[2 * (n - 1) + (1 if F(beat) >= 2 else 0)]


#: The hook: (beat, beats, note) per bar, eight bars. The gallop is a dotted eighth and a sixteenth.
HOOK = [
    [(0, F(3, 4), "D5"), (F(3, 4), S, "A4"), (1, E, "D5"), (F(3, 2), E, "E5"), (2, 1, "F#5"), (3, E, "E5"), (F(7, 2), E, "D5")],
    [(0, 1, "B4"), (1, 1, "G5"), (2, E, "F#5"), (F(5, 2), E, "E5"), (3, 1, "D5")],
    [(0, F(3, 4), "E5"), (F(3, 4), S, "B4"), (1, E, "E5"), (F(3, 2), E, "F#5"), (2, 1, "G5"), (3, E, "A5"), (F(7, 2), E, "G5")],
    [(0, F(3, 2), "F#5"), (F(3, 2), E, "E5"), (2, 1, "C#5"), (3, 1, "A4")],
    [(0, F(3, 4), "D5"), (F(3, 4), S, "A4"), (1, E, "D5"), (F(3, 2), E, "E5"), (2, 1, "F#5"), (3, 1, "A5")],
    [(0, F(3, 2), "B5"), (F(3, 2), E, "A5"), (2, 1, "F#5"), (3, 1, "D5")],
    [(0, F(3, 4), "G5"), (F(3, 4), S, "F#5"), (1, E, "E5"), (F(3, 2), E, "D5"), (2, 1, "E5"), (3, 1, "C#5")],
    [(0, 2, "D5"), (2, E, "A4"), (F(5, 2), E, "B4"), (3, E, "C#5"), (F(7, 2), E, "A4")],
]
#: The horns' call toward the outskirts, and the fiddle's answering runs.
CALL = [
    [(0, 1, "F#4"), (1, E, "F#4"), (F(3, 2), E, "B4"), (2, 2, "D5")],
    [(0, F(3, 2), "B4"), (F(3, 2), E, "G4"), (2, 2, "D4")],
    [(0, 1, "A4"), (1, E, "A4"), (F(3, 2), E, "D5"), (2, 2, "F#4")],
    [(0, 2, "E4"), (2, 2, "C#4")],
    [(0, 1, "F#4"), (1, E, "F#4"), (F(3, 2), E, "B4"), (2, 2, "D5")],
    [(0, F(3, 2), "D5"), (F(3, 2), E, "B4"), (2, 2, "G4")],
    [(0, 1, "G4"), (1, 1, "B4"), (2, 2, "E4")],
    [(0, 2, "E4"), (2, 1, "A4"), (3, 1, "C#5")],
]

fiddle = Clip(0.003, 4, midi("G3"), midi("E7"))
horns = Clip(0.004, 4, midi("A2"), midi("F5"))
glock = Clip(0.0, 3, midi("C5"), midi("C8"))
harp = Clip(0.002, 4, midi("C2"), midi("C7"))
guitar = Clip(0.004, 5, midi("D2"), midi("E4"))
strings = Clip(0.004, 3, midi("G3"), midi("E6"))
celli = Clip(0.004, 3, midi("C2"), midi("A4"))
bass = Clip(0.003, 4, midi("E1"), midi("G3"))
kit = Clip(0.003, 5, 36, 51)
frame = Clip(0.002, 5, 60, 65)
tamb = Clip(0.002, 6, 60, 62)
timp = Clip(0.002, 4, midi("D2"), midi("A3"))

SUNG: dict[tuple[int, int], set[int]] = {}


def play(clip: Clip, a: int, bars, vel: int, shift: int = 0, legato=F(9, 10), mark=True, only_long=False):
    for k, bar in enumerate(bars):
        for at, length, name in bar:
            if only_long and length < 1:
                continue
            key = midi(name) + shift
            onset = T(a + k) + at
            clip.note(onset, F(length) * legato, key, vel + (8 if F(at) in (0, 2) else 0))
            if mark and length >= 1:
                for h in range(int(onset // 2), int((onset + length - F(1, 100)) // 2) + 1):
                    SUNG.setdefault((h // 2 + 1, h % 2), set()).add(key)


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def root_in(chord: str, lo: str) -> int:
    base = midi(lo)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[CHORD[chord][0]])


def clear(voicing: list[int], n: int, half: int) -> list[int]:
    sung = SUNG.get((n, half), set())
    return [p for p in voicing if all((p == s or abs(p - s) > 2) and min((p - s) % 12, (s - p) % 12) != 1 for s in sung)]


def thirds_below(bars, chords_by_bar):
    """A harmony a diatonic third under the tune (or a sixth, when a third would leave the chord)."""
    out = []
    scale = sorted(p for p in range(midi("A2"), midi("A6")) if p % 12 in {NOTE[x] for x in ("D", "E", "F#", "G", "A", "B", "C#")})
    for k, bar in enumerate(bars):
        row = []
        for at, length, name in bar:
            key = midi(name)
            i = scale.index(key)
            chord = chords_by_bar[k].split("|")[1 if F(at) >= 2 and "|" in chords_by_bar[k] else 0]
            low = scale[i - 2]
            if length >= 1 and low % 12 not in {NOTE[x] for x in CHORD[chord]}:
                low = scale[i - 5] if scale[i - 5] % 12 in {NOTE[x] for x in CHORD[chord]} else low
            row.append((at, length, low))
        out.append(row)
    return out


def horn_harmony(a: int, vel: int):
    """The horns hold the long notes of a harmony a third under the hook, an octave down."""
    for k, row in enumerate(thirds_below(HOOK, HOOK_CHORDS)):
        for at, length, key in row:
            if length < 1:
                continue
            onset = T(a + k) + at
            horns.note(onset, F(length) * F(19, 20), key - 12, vel + (6 if F(at) in (0, 2) else 0))
            for h in range(int(onset // 2), int((onset + length - F(1, 100)) // 2) + 1):
                SUNG.setdefault((h // 2 + 1, h % 2), set()).add(key - 12)


# ---- The tunes -------------------------------------------------------------------------------------
play(fiddle, START["hook"], HOOK, 92)
play(fiddle, START["hook2"], HOOK, 96)
horn_harmony(START["hook2"], 80)
play(glock, START["hook2"], HOOK, 70, 12, mark=False, only_long=True)
play(horns, START["outskirts"], CALL, 98)
for k in range(8):  # the fiddle answers each call with a run up the chord into the next bar
    n = START["outskirts"] + k
    chord = chord_at(n, 2)
    run = [p for p in tones(chord, midi("A5"), midi("A6"))][:3]
    run = clear(run, n, 1) or run
    for j, p in enumerate(run):
        fiddle.note(T(n) + 3 + j * F(1, 3), F(1, 3) * F(9, 10), p, 84 + 4 * j)
play(glock, START["meadow"], HOOK, 84, 5 + 12)
play(fiddle, START["home"], HOOK, 100)
play(strings, START["home"], HOOK, 84, -12, mark=False, only_long=True)
horn_harmony(START["home"], 88)
play(glock, START["home"], HOOK, 74, 12, mark=False, only_long=True)
# The tag: the gallop climbs back to the top.
for i, name in enumerate(("D5", "E5", "F#5", "G5", "A5", "B5", "C#6", "D6")):
    fiddle.note(T(43) + 2 + i * S if i < 4 else T(44) + (i - 4) * E, (S if i < 4 else E) * F(9, 10), midi(name), 84 + 3 * i)

# ---- The band --------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    k = n - START[section]
    full = section in ("hook2", "outskirts", "home")
    for half in (0, 1):
        chord = chord_at(n, 2 * half)
        h = t + 2 * half
        low = root_in(chord, "D2")
        fifth = low + 7 if low + 7 <= midi("E3") else low - 5
        # Guitar: a galloping strum, the bass string on the beat.
        strum = clear(tones(chord, midi("D3"), midi("E4"))[:5], n, half) or tones(chord, midi("D3"), midi("E4"))[:3]
        if section != "meadow":
            guitar.note(h, F(2, 5), low if half == 0 else fifth, 84)
            guitar.note(h + E, F(1, 4), strum, 70)
            guitar.note(h + F(3, 4), F(1, 4), strum, 66)
            guitar.note(h + 1, F(2, 5), strum, 78)
            guitar.note(h + F(3, 2), F(2, 5), strum, 68)
        # Bass: the root and the fifth.
        if section != "intro":
            bass.note(h, F(9, 10), low - 12 if low - 12 >= midi("E1") else low, 94)
            bass.note(h + 1, F(9, 10), (fifth - 12 if fifth - 12 >= midi("E1") else fifth), 82)
        # Harp: rising arpeggios in the intro and the meadow, quiet eighths elsewhere.
        shape = clear(tones(chord, midi("D3"), midi("D5")), n, half) or tones(chord, midi("D3"), midi("D5"))
        if section in ("intro", "meadow"):
            for i in range(4):
                harp.note(h + i * E, min(F(1), 2 - i * E), shape[(i + 2 * half + (2 * k if section == "intro" else 0)) % len(shape)], 74 if i == 0 else 62)
        # Pads: the strings hold the chord under the hook's second time and the outskirts; the celli the root.
        if section in ("hook2", "outskirts", "meadow"):
            pad = clear(tones(chord, midi("A3"), midi("A4")), n, half)
            if pad:
                strings.note(h, F(19, 10), pad, 64 if section != "outskirts" else 72)
            celli.note(h, F(19, 10), root_in(chord, "C3"), 70)
    # Drums: the frame drum and the tambourine from the start; a kit backbeat in the full sections.
    for beat in (0, 2):
        frame.note(t + beat, F(1, 2), FRAME, 92)
    for beat in (1, 3):
        frame.note(t + beat, F(1, 4), FRAME_RIM, 68)
    if section != "intro":
        for i in range(8):
            tamb.note(t + i * E, F(1, 4), TAMB[i % 3], 74 if i % 2 == 0 else 58)
    if full:
        kit.note(t, F(1, 2), KICK, 92)
        kit.note(t + F(5, 2), F(1, 2), KICK, 80)
        for beat in (1, 3):
            kit.note(t + beat, F(1, 2), SNARE, 84)
        if k == 0:
            kit.note(t, F(2), CRASH, 96)
    if section == "outskirts":
        r = root_in(chord_at(n), "D2")
        tp = min((p for p in range(midi("D2"), midi("A3") + 1) if p % 12 == r % 12), default=midi("D2"))
        timp.note(t, F(1), tp, 96)
        timp.note(t + F(7, 2), E, tp, 84)

ALL = {"fiddle": fiddle, "horns": horns, "glock": glock, "harp": harp, "guitar": guitar, "strings": strings,
       "celli": celli, "bass": bass, "kit": kit, "frame": frame, "tamb": tamb, "timp": timp}
for clip in ALL.values():
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"fiddle": 20.0, "horns": 4.0, "glock": 4.0, "harp": 8.0, "guitar": -1.0, "strings": 2.0, "celli": 2.0,
        "bass": 4.0, "kit": 0.0, "frame": 28.0, "tamb": 7.0, "timp": 3.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


ENERGY = {"intro": 0.5, "hook": 0.7, "hook2": 0.8, "outskirts": 0.85, "meadow": 0.6, "home": 0.95, "tag": 0.7}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)
harmony = "\n".join(f"    - {{bar: {i // 2 + 1}, beat: {1 + 2 * (i % 2)}, chord: '{c}'}}"
                    for i, c in enumerate(HALVES) if i % 2 == 0 or c != HALVES[i - 1])

score = f"""schema: ambition.musicir.v3
id: a_possible_morning
title: A Possible Morning
description: >-
  The morning you set out from Hobford: a bright folk-orchestral tune in D
  at 126. A galloping fiddle hook from the first bar over a strummed
  guitar, upright bass, harp, frame drum and tambourine; the horns join in
  thirds, call toward the outskirts in B minor, and the glockenspiel and
  harp carry the hook through the meadow before the whole band brings it
  home. Generated by dev/compose_a_possible_morning.py: edit that, not this file.
notes:
  - 'Form: intro 1-2, hook 3-10, hook2 11-18, outskirts 19-26, meadow 27-34, home 35-42, tag 43-44; the whole file loops.'
  - 'Every melody is original; no flute.'
seed: 2026120520
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: D, mode: major}}
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  events:
{harmony}
instruments:
  - {{name: fiddle, group: fiddle, program: fiddle, volume: 104, pan: 72, expression: 108, {sfz("vpo.violin_solo_perf")}}}
  - {{name: horns, group: horns, program: french_horn, volume: 100, pan: 56, expression: 104, {sfz("orchestra.horns_sustain")}}}
  - {{name: glock, group: glock, program: glockenspiel, volume: 96, pan: 82, expression: 100, {vcsl("Idiophones/Struck Idiophones/Glockenspiel")}}}
  - {{name: harp, group: harp, program: orchestral_harp, volume: 100, pan: 34, expression: 104, {sfz("folk.harp")}}}
  - {{name: guitar, group: guitar, program: steel_guitar, volume: 100, pan: 46, expression: 104, controls: {{100: 126, 107: 0}}, {sfz("guitar.acoustic")}}}
  - {{name: strings, group: strings, program: string_ensemble_1, volume: 100, pan: 50, expression: 100, {sfz("strings.violins_1")}}}
  - {{name: celli, group: celli, program: cello, volume: 100, pan: 66, expression: 100, {sfz("strings.celli")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 62, expression: 110, {sfz("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 100, pan: 64, expression: 100, {sfz("drums.muldjord")}}}
  - {{name: frame, group: frame, is_drum: true, volume: 100, pan: 58, expression: 104, {vcsl("Membranophones/Struck Membranophones/Frame Drum")}}}
  - {{name: tamb, group: tamb, is_drum: true, volume: 96, pan: 78, expression: 100, {vcsl("Idiophones/Struck Idiophones/Tambourine 1")}}}
  - {{name: timp, group: timp, program: timpani, volume: 104, pan: 60, expression: 106, {sfz("vpo.timpani_hit")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in ALL.items())}
processing:
  groups:
{chain("fiddle", 200, 0.2, 1.6, 6000, 0.3)}
{chain("horns", 90, 0.26, 2.2, 5000, 0.1)}
{chain("glock", 600, 0.26, 2.0, 7000, 0.5)}
{chain("harp", 120, 0.24, 2.0, 9000, -0.4)}
{chain("guitar", 90, 0.14, 1.3, 8000, -0.2)}
{chain("strings", 200, 0.28, 2.2, 7000, -0.1)}
{chain("celli", 60, 0.24, 2.0, 4000, 0.2)}
{chain("bass", 35, 0.06, 1.0, 3000)}
{chain("kit", 30, 0.14, 1.3, 10000, 0.0)}
{chain("frame", 60, 0.16, 1.2, 6000, -0.15)}
{chain("tamb", 400, 0.16, 1.2, 9000, 0.45)}
{chain("timp", 40, 0.22, 2.2, 4000, 0.0)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3200, q: 0.7, db: -4.0}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 1.3, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [guitar, bass, harp, strings, celli, kit, frame, tamb, timp]
    tune: [fiddle, horns, glock]
  sections:
    - {{id: morning, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
