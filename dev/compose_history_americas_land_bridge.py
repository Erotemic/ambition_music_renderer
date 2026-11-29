"""Over the Land Bridge: the Americas floor of the History dimension.
Writes its MusicIR v3 score:

    python3 dev/compose_history_americas_land_bridge.py scores/active/history_americas_land_bridge.music.yaml

It plays in the rooms of the ancient Americas, from Beringia to First Maize,
the Olmec, the Maya, the Taino islands, the Andes, Caral and Amazonia. The
cue is chicha: the Andean cumbia of Peru, named for the maize beer the Andes
have brewed for thousands of years, so the room where people first made
maize plays the music named after what they made of it. Twangy guitars in
parallel thirds carry a hook that steps down a chord at a time, an organ
chops the offbeats, a guiro scrapes and the bass rolls on one and three.
The clay ocarina of the first version stays as the place's own voice: it
answers the guitars and has the second tune. Every melody is original.

100 BPM, 4/4, straight eighths. A minor, with a C major second tune.
48 bars, about 1:55. The groove never stops, so the loop has no seam: bar
48's E7 turns around to bar 1's A minor as every eight-bar A phrase does.
  hook       1-8    the hook on the guitars in thirds
  answer     9-16   the hook again; the ocarina sings a falling line over it
  maize     17-24   the C major tune on the ocarina; the guitars chop
  huayno    25-32   the break: sixteenth-note runs in thirds, the drums busier
  hook2     33-40   the hook with the ocarina doubling it
  maize2    41-48   the C major tune on the guitars; E7 back to bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 100
OUT = Path(sys.argv[1])
rng = random.Random(7000)  # roughly how many years ago maize was domesticated

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
#: General MIDI drum notes, as the Muldjord kit maps them.
KICK, SIDE, HAT, OPEN_HAT, CRASH = 36, 37, 42, 46, 49
#: VCSL Guiro: a fast scrape, a short hit, a medium scrape.
GUIRO_HIT, GUIRO_MED = 61, 62
#: VCSL Conga: conga muted/open, quinto muted/open, tumba muted/open.
CONGA_M, CONGA_O, QUINTO_M, QUINTO_O, TUMBA_M, TUMBA_O = 60, 61, 62, 63, 64, 65


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0):
        self.events: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, F(dur), [p if isinstance(p, int) else midi(p) for p in pitches], vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    """The first beat of bar n, in beats."""
    return F((n - 1) * 4)


FORM = [("hook", 1, 9), ("answer", 9, 17), ("maize", 17, 25), ("huayno", 25, 33), ("hook2", 33, 41), ("maize2", 41, 49)]
END_BAR = 49
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

A_PROG = ["Am", "Am", "G", "G", "F", "F", "E7", "E7"]
B_PROG = ["C", "G", "Am", "Em", "F", "C", "Dm", "E7"]
PROG = A_PROG * 2 + B_PROG + A_PROG * 2 + B_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"Am": ["A", "C", "E"], "G": ["G", "B", "D"], "F": ["F", "A", "C"], "E7": ["E", "G#", "B", "D"],
         "C": ["C", "E", "G"], "Em": ["E", "G", "B"], "Dm": ["D", "F", "A"]}


def diatonic(note: str, steps: int, chord: str) -> int:
    """`note` moved `steps` scale steps in A minor; on an E7 bar the G becomes G#."""
    name, octave = note[:-1].replace("#", ""), int(note[-1])
    # Letters C..B form an octave in MIDI naming, so count steps on a C-based line.
    c_line = ["C", "D", "E", "F", "G", "A", "B"]
    step = octave * 7 + c_line.index(name) + steps
    letter, octv = c_line[step % 7], step // 7
    pitch = midi(f"{letter}{octv}")
    if letter == "G" and chord == "E7":
        pitch += 1
    return pitch


def harmony_below(pitch: int, chord: str, dur) -> int:
    """The second guitar's note under `pitch`: the diatonic third, except that under a held
    note (half a beat or more) a third outside the chord gives way to the nearest chord tone
    at least a minor third down, so it never rubs against the organ's chord."""
    third = third_below(pitch, chord)
    tones = {NOTE[name] for name in CHORD[chord]}
    if F(dur) < F(1, 2) or third % 12 in tones:
        return third
    candidate = pitch - 3
    while candidate % 12 not in tones:
        candidate -= 1
    return candidate


def third_below(pitch: int, chord: str) -> int:
    """The diatonic third under `pitch` (A minor; G# on an E7 bar)."""
    names = {v: k for k, v in NOTE.items() if len(k) == 1}
    pc = pitch % 12
    if pc == 8:  # G#
        pc = 7
    name = names[pc]
    return diatonic(f"{name}{pitch // 12 - 1}", -2, chord)


# ---- The tunes ------------------------------------------------------------------------------------------
#: The hook over A_PROG, in (beat, length, note): a two-bar figure that steps down a chord at a time.
HOOK = [
    [(0, 0.5, "E5"), (0.5, 0.5, "A5"), (1, 0.5, "G5"), (1.5, 0.5, "E5"), (2, 1, "D5"), (3, 0.5, "E5"), (3.5, 0.5, "G5")],
    [(0, 1.5, "A5"), (1.5, 0.5, "G5"), (2, 0.5, "E5"), (2.5, 0.5, "D5"), (3, 1, "C5")],
    [(0, 0.5, "D5"), (0.5, 0.5, "G5"), (1, 0.5, "F5"), (1.5, 0.5, "D5"), (2, 1, "B4"), (3, 0.5, "D5"), (3.5, 0.5, "F5")],
    [(0, 1.5, "G5"), (1.5, 0.5, "F5"), (2, 0.5, "D5"), (2.5, 0.5, "B4"), (3, 1, "G4")],
    [(0, 0.5, "C5"), (0.5, 0.5, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "C5"), (2, 1, "A4"), (3, 0.5, "C5"), (3.5, 0.5, "E5")],
    [(0, 1, "F5"), (1, 0.5, "E5"), (1.5, 0.5, "D5"), (2, 0.5, "C5"), (2.5, 0.5, "A4"), (3, 1, "C5")],
    [(0, 0.5, "B4"), (0.5, 0.5, "E5"), (1, 0.5, "G#5"), (1.5, 0.5, "B5"), (2, 1, "A5"), (3, 0.5, "G#5"), (3.5, 0.5, "F5")],
    [(0, 1, "E5"), (1, 0.5, "D5"), (1.5, 0.5, "B4"), (2, 0.5, "G#4"), (2.5, 0.5, "B4"), (3, 1, "D5")],
]
#: The ocarina's falling line over the second hook: long notes, a step down each bar pair.
ANSWER = [
    [(0, 4, "C6")], [(0, 2, "B5"), (2, 2, "A5")], [(0, 4, "B5")], [(0, 2, "A5"), (2, 2, "G5")],
    [(0, 4, "A5")], [(0, 2, "G5"), (2, 2, "F5")], [(0, 2, "B5"), (2, 2, "D6")], [(0, 4, "B5")],
]
#: The maize tune over B_PROG, inside the ocarina's sampled range (A4-D6).
MAIZE = [
    [(0, 1, "E5"), (1, 1, "G5"), (2, 1.5, "C6"), (3.5, 0.5, "B5")],
    [(0, 1.5, "D6"), (1.5, 0.5, "B5"), (2, 2, "G5")],
    [(0, 1, "A5"), (1, 1, "C6"), (2, 1.5, "E5"), (3.5, 0.5, "G5")],
    [(0, 1.5, "B5"), (1.5, 0.5, "G5"), (2, 2, "E5")],
    [(0, 1, "F5"), (1, 1, "A5"), (2, 1.5, "C6"), (3.5, 0.5, "D6")],
    [(0, 1.5, "C6"), (1.5, 0.5, "B5"), (2, 2, "G5")],
    [(0, 1, "D6"), (1, 0.5, "C6"), (1.5, 0.5, "A5"), (2, 1, "F5"), (3, 1, "A5")],
    [(0, 2, "B5"), (2, 1, "G#5"), (3, 1, "E5")],
]
#: The huayno run: two bars on A minor, then the same a step lower for each chord.
RUN = [
    [(0, 0.25, "A5"), (0.25, 0.25, "G5"), (0.5, 0.25, "E5"), (0.75, 0.25, "D5"), (1, 0.25, "E5"), (1.25, 0.25, "D5"),
     (1.5, 0.25, "C5"), (1.75, 0.25, "A4"), (2, 0.25, "C5"), (2.25, 0.25, "D5"), (2.5, 0.25, "E5"), (2.75, 0.25, "G5"), (3, 1, "A5")],
    [(0, 0.5, "E5"), (0.5, 0.5, "E5"), (1, 0.5, "A5"), (1.5, 0.5, "G5"), (2, 2, "E5")],
]

lead = Clip(0.003, 4)       # green twang guitar
second = Clip(0.004, 4)     # black twang guitar, a third under
ocarina = Clip(0.006, 4)
organ = Clip(0.002, 3)
bass = Clip(0.003, 3)
kit = Clip(0.003, 5)
guiro = Clip(0.002, 4)
congas = Clip(0.004, 5)


def play(tune, first_bar: int, vel: int, *, clip=None, thirds=True, shift=0, legato=F(9, 10)):
    """Play `tune` from `first_bar` on `clip` (the lead by default), with the second guitar a third under."""
    clip = clip or lead
    for k, bar in enumerate(tune):
        chord = PROG[first_bar + k - 1]
        for pos, dur, name in bar:
            p = midi(name) + shift
            at = T(first_bar + k) + F(pos)
            clip.note(at, F(dur) * legato, p, vel + (6 if pos == 0 else 0))
            if thirds:
                second.note(at, F(dur) * legato, harmony_below(p, chord, dur), vel - 6)


play(HOOK, 1, 90)
play(HOOK, 9, 90)
play(ANSWER, 9, 84, clip=ocarina, thirds=False, legato=F(19, 20))
play(MAIZE, 17, 92, clip=ocarina, thirds=False)
play(HOOK, 33, 94)
# The ocarina doubles the hook; its two notes under A4, the bottom of its samples, go up an octave.
for k, bar in enumerate(HOOK):
    for pos, dur, name in bar:
        p = midi(name) + (12 if midi(name) < midi("A4") else 0)
        ocarina.note(T(33 + k) + F(pos), F(dur) * F(9, 10), p, 84)
play(MAIZE, 41, 100, shift=-12)  # an octave under the ocarina, so a little harder
# The huayno break: the run in thirds, a step lower for each chord pair.
for pair, steps in zip(range(4), (0, -1, -2, -3)):
    for k, bar in enumerate(RUN):
        n = 25 + 2 * pair + k
        chord = PROG[n - 1]
        for pos, dur, name in bar:
            p = diatonic(name, steps, chord)
            lead.note(T(n) + F(pos), F(dur) * F(9, 10), p, 92 + (6 if pos % 1 == 0 else 0))
            second.note(T(n) + F(pos), F(dur) * F(9, 10), third_below(p, chord), 86)

# ---- The rhythm section: it never stops ---------------------------------------------------------------
def voicing(chord: str, low: str) -> list[int]:
    out, floor = [], midi(low)
    for name in CHORD[chord]:
        pitch = 12 * (floor // 12) + NOTE[name]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


def root(chord: str) -> int:
    """The bass root, between E1 and D#2."""
    pitch = midi(f"{CHORD[chord][0]}1")
    return pitch + 12 if pitch < midi("E1") else pitch


for n in range(1, END_BAR):
    chord, section, t = PROG[n - 1], SECTION[n], T(n)
    nxt = PROG[n % (END_BAR - 1)]
    busy = section == "huayno"
    # Organ: the chord chopped on every offbeat (laid out in the huayno, which belongs to the guitars).
    if not busy:
        for k in range(4):
            organ.note(t + k + F(1, 2), F(7, 20), voicing(chord, "E4"), 72 if k % 2 else 66)
    # The second guitar chops the offbeats when the ocarina has the tune.
    if section == "maize":
        for k in range(4):
            second.note(t + k + F(1, 2), F(1, 5), voicing(chord, "G4"), 56)
    # Cumbia bass: root on one, fifth on three, a pickup into each.
    r = root(chord)
    fifth = r + 7
    target = root(nxt)
    approach = target - 1 if target - 1 not in (r, fifth) else target + 2
    for pos, dur, pitch, vel in ((0, 1, r, 96), (1.5, 0.5, r, 80), (2, 1, fifth, 90), (3, 0.5, fifth, 74), (3.5, 0.5, approach, 82)):
        bass.note(t + F(pos), F(dur) * F(9, 10), pitch, vel)
    # Kit: kick on one and three, side stick on two and four, soft eighth hats.
    kit.note(t, F(1, 2), KICK, 92)
    kit.note(t + 2, F(1, 2), KICK, 86)
    if busy:
        kit.note(t + F(5, 2), F(1, 2), KICK, 78)
    kit.note(t + 1, F(1, 4), SIDE, 84)
    kit.note(t + 3, F(1, 4), SIDE, 88)
    for k in range(8):
        kit.note(t + F(k, 2), F(1, 4), OPEN_HAT if (busy and k % 2) else HAT, 60 if k % 2 else 50)
    # Guiro: a long scrape on each beat and two short hits after it.
    for b in range(4):
        guiro.note(t + b, F(1, 2), GUIRO_MED, 78)
        guiro.note(t + b + F(1, 2), F(1, 4), GUIRO_HIT, 66)
        guiro.note(t + b + F(3, 4), F(1, 4), GUIRO_HIT, 62)
    # Congas: muted strokes, an open tone on the "and" of two, the tumba on four and its "and".
    for pos, drum, vel in ((0, CONGA_M, 64), (1, CONGA_M, 60), (1.5, CONGA_O, 82), (2, CONGA_M, 62),
                           (3, TUMBA_M, 66), (3.5, TUMBA_O, 84), (3.75, TUMBA_O, 76)):
        congas.note(t + F(pos), F(1, 4), drum, vel)
    if busy:
        for pos in (0.5, 2.5, 2.75):
            congas.note(t + F(pos), F(1, 4), QUINTO_O, 80)
for n in (1, 9, 17, 25, 33, 41):
    kit.note(T(n), F(2), CRASH, 88)

# Nothing rings past the end of the loop.
for clip in (lead, second, ocarina, organ, bass, kit, guiro, congas):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def twang(program: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: guitar.hollowbody, sfz: '**/{program}.sfz'}}"


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"guitars": 21.0, "ocarina": 13.0, "organ": -7.0, "bass": 12.0, "kit": 12.0, "guiro": 29.0, "congas": 13.0}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {e}, density: {d}, loopable: true, role: '{role}'}}"
    for (name, a, b), e, d, role in zip(FORM, (0.75, 0.8, 0.7, 0.95, 0.9, 0.8), (0.7, 0.75, 0.65, 0.95, 0.85, 0.75), (
        "the hook on the guitars in thirds", "the hook, the ocarina falling over it", "the C major tune on the ocarina",
        "the break: runs in thirds", "the hook with the ocarina doubling it", "the C major tune on the guitars, back to bar 1")))


def chain(group: str, hp: int, wet: float, decay: float) -> str:
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n"
            + (f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n" if wet else "")
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}")


score = f"""schema: ambition.musicir.v3
id: history_americas_land_bridge
title: Over the Land Bridge
description: >-
  The ancient Americas of the History dimension, from Beringia to First
  Maize: chicha, the Andean cumbia named for the maize beer of the Andes.
  Twangy guitars in parallel thirds carry a hook that steps down a chord at
  a time, an organ chops the offbeats, a guiro scrapes and the bass rolls;
  the clay ocarina answers and has the C major tune. A minor, 100 BPM.
  Generated by dev/compose_history_americas_land_bridge.py: edit that, not
  this file.
notes:
  - 'Form: hook 1-8, answer 9-16, maize 17-24, huayno 25-32, hook2 33-40, maize2 41-48; bar 48 E7 turns to bar 1 as every A phrase does.'
  - 'Every melody here is original. The previous ocarina-and-drone cue is scores/archive/history_americas_land_bridge_v1.music.yaml.'
seed: 7000
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: A minor
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: lead, group: guitars, program: clean_guitar, volume: 108, pan: 54, expression: 110, {twang("04-green_twang")}}}
  - {{name: second, group: guitars, program: clean_guitar, volume: 104, pan: 76, expression: 106, {twang("07-black_twang")}}}
  - {{name: ocarina, group: ocarina, program: ocarina, volume: 108, pan: 60, expression: 110, {vcsl("Aerophones/Edge-blown Aerophones/Ocarina, Typical - Sus")}}}
  - {{name: organ, group: organ, program: drawbar_organ, volume: 96, pan: 40, expression: 100, {surge("Keys/Organ 1")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {sfz("bass.fashion")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
  - {{name: guiro, group: guiro, is_drum: true, volume: 104, pan: 84, expression: 106, {vcsl("Idiophones/Struck Idiophones/Guiro")}}}
  - {{name: congas, group: congas, is_drum: true, volume: 104, pan: 48, expression: 106, {vcsl("Membranophones/Struck Membranophones/Conga")}}}
parts:
{part("lead_part", "lead", lead)}
{part("second_part", "second", second)}
{part("ocarina_part", "ocarina", ocarina)}
{part("organ_part", "organ", organ)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("guiro_part", "guiro", guiro)}
{part("congas_part", "congas", congas)}
processing:
  groups:
{chain("guitars", 100, 0.22, 1.3)}
{chain("ocarina", 300, 0.2, 1.4)}
{chain("organ", 150, 0.12, 1.0)}
{chain("bass", 40, 0, 0)}
{chain("kit", 30, 0.08, 0.8)}
{chain("guiro", 400, 0.1, 0.8)}
{chain("congas", 80, 0.1, 0.9)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -16.0, ratio: 2.5, attack_ms: 10.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [organ, bass, kit, guiro, congas]
    tune: [guitars, ocarina]
  sections:
    - {{id: song, form: [hook, answer, maize, huayno, hook2, maize2], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
