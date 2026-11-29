"""Solo Soar: a southern-rock ballad that takes off into a long guitar flight.
Writes either cut of the song as a MusicIR v3 score:

    python3 dev/compose_solo_soar.py short scores/examples/solo_soar.music.yaml
    python3 dev/compose_solo_soar.py long  scores/examples/solo_soar_9m08_loud.music.yaml

The old form of the great southern-rock epics: a slow ballad with a slide
guitar singing over organ and piano, a lift, and then the band locks into a
fast jam and the guitars take off. Both cuts share every phrase. The short cut
is the radio single; the long cut lets the flight run, with a second solo,
the guitars trading phrases, a breakdown and a build before the twin-lead
finale.

The solos are not runs of scale notes. They are built from hand-written
licks (a bend that sings, a call and its answer, the repeating sixteenth
lick, falling triplets, a scream at the top), chosen by how far into the
solo the band is: the first choruses breathe, the last ones burn. Over the
C chord every F# and B moves up to G and C, so the lick fits the chord. The
lead guitar bends and shakes its long notes (the Emily guitar follows pitch
bend over 1200 cents); the second guitar answers and harmonises in thirds.
Every melody is original, and the chords are not borrowed from any one song.

132 BPM throughout, 4/4: the ballad is played in half time, so it breathes
at 66. D major; the jam is D C G D, D Mixolydian.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

CUT = sys.argv[1]
OUT = Path(sys.argv[2])
assert CUT in ("short", "long")
BPM = 132
rng = random.Random(1973 if CUT == "short" else 1974)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE, TOM_HI, TOM_LO = 36, 38, 42, 46, 49, 51, 48, 45
#: The Emily guitar bends over +-1200 cents: one semitone is 8192 / 12 of the wheel.
SEMI = 8192 / 12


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
        self.bends: list[tuple[F, int]] = []

    def note(self, at, dur, pitches, vel, bend: float = 0.0, vibrato: bool = False, slide: bool = False):
        at = F(at).limit_denominator(960)
        if self.drift and at > 0:
            at += F(rng.uniform(-self.drift, self.drift)).limit_denominator(960)
        at = max(F(0), at)
        dur = F(dur)
        vel = max(1, min(127, int(vel + (rng.randint(-self.vel_jitter, self.vel_jitter) if self.vel_jitter else 0))))
        if isinstance(pitches, (int, str)):
            pitches = [pitches]
        self.events.append((at, dur, [p if isinstance(p, int) else midi(p) for p in pitches], vel))
        # Pitch: a bend rises to `bend` semitones over the first quarter beat; a slide comes up a
        # whole step into the note; a long note shakes a quarter tone at about five and a half hertz.
        if bend or vibrato or slide or self.bends:
            self.bends.append((at, int(-2 * SEMI) if slide else 0))
        if slide:
            self.bends.append((at + min(F(1, 4), dur / 2), 0))
        if bend:
            self.bends.append((at + min(F(1, 4), dur / 2), int(bend * SEMI)))
        if vibrato and dur >= 1:
            base = int(bend * SEMI)
            step = F(1, 10)  # a tenth of a beat at 132 BPM: about 5.5 Hz per two steps
            t, k = at + F(1, 2), 0
            while t < at + dur - F(1, 8):
                self.bends.append((t, base + (int(SEMI / 4) if k % 2 else -int(SEMI / 4))))
                t += step
                k += 1
            self.bends.append((at + dur - F(1, 16), base))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        if self.bends:
            lines.append(f"{indent}  automation:")
            seen = {}
            for when, value in sorted(self.bends, key=lambda b: b[0]):
                seen[frac(when)] = max(-8192, min(8191, value))
            for i, (when, value) in enumerate(seen.items()):
                lines.append(f"{indent}    - {{id: {clip_id}_bend_{i:05d}, at: {when}, pitch_bend: {value}}}")
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


# ---- Form -------------------------------------------------------------------------------------------------
BALLAD = ["D", "A/C#", "Bm", "G", "Em", "A", "D", "A"]
JAM = ["D", "C", "G", "D"]
if CUT == "short":
    FORM = [("ballad", 16), ("lift", 4), ("solo", 16), ("trade", 8), ("twin", 8), ("landing", 4)]
else:
    FORM = [("ballad", 16), ("ballad2", 16), ("lift", 4), ("solo", 32), ("solo2", 32), ("trade", 32), ("twin", 16),
            ("breakdown", 16), ("build", 16), ("dual", 32), ("twin2", 16), ("landing", 4)]
SECTION, PROG, FORM_RANGES = {}, [], []
bar_no = 1
for name, length in FORM:
    FORM_RANGES.append((name, bar_no, bar_no + length))
    for k in range(length):
        SECTION[bar_no + k] = name
        if name.startswith("ballad"):
            PROG.append(BALLAD[k % 8])
        elif name == "lift":
            PROG.append(["A", "A", "C", "C"][k])
        elif name == "landing":
            PROG.append(["D", "C", "G", "D"][k])
        else:
            PROG.append(JAM[k % 4])
    bar_no += length
END_BAR = bar_no
SECTION_START = {name: a for name, a, _ in FORM_RANGES}
END_LIFT = next(b for name, _, b in FORM_RANGES if name == "lift")
CHORD = {"D": ["D", "F#", "A"], "A/C#": ["A", "C#", "E"], "Bm": ["B", "D", "F#"], "G": ["G", "B", "D"],
         "Em": ["E", "G", "B"], "A": ["A", "C#", "E"], "C": ["C", "E", "G"]}
BASS_ROOT = {"A/C#": "C#"}

# ---- Instruments ---------------------------------------------------------------------------------------
lead = Clip(0.003, 3)       # Emily: the slide in the ballad, the first solo voice
second = Clip(0.004, 3)     # Black and Green: answers and harmony
arp = Clip(0.002, 4)        # Shinyguitar electric_five: the ballad's clean arpeggio
crunch = Clip(0.002, 4)     # Black and Green green: the jam's rhythm guitar
organ = Clip(0.002, 3)
piano = Clip(0.003, 4)
bass = Clip(0.002, 3)
kit = Clip(0.003, 5)


def voicing(chord: str, low: str) -> list[int]:
    out, floor = [], midi(low)
    for name in CHORD[chord]:
        pitch = 12 * (floor // 12) + NOTE[name]
        while pitch < floor or (out and pitch <= out[-1]):
            pitch += 12
        out.append(pitch)
    return out


def root_of(chord: str, octave: int) -> int:
    return midi(f"{BASS_ROOT.get(chord, CHORD[chord][0])}{octave}")


# ---- The ballad: the slide guitar sings -------------------------------------------------------------------
BALLAD_TUNE = [
    [(0, 1, "F#4"), (1, 1, "A4"), (2, 2, "D5")],
    [(0, 1.5, "E5"), (1.5, 0.5, "D5"), (2, 2, "C#5")],
    [(0, 1, "B4"), (1, 1, "D5"), (2, 1.5, "F#5"), (3.5, 0.5, "E5")],
    [(0, 3, "D5"), (3, 1, "B4")],
    [(0, 1, "G4"), (1, 1, "B4"), (2, 2, "E5")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "D5"), (2, 2, "E5")],
    [(0, 1, "F#5"), (1, 1, "E5"), (2, 1, "D5"), (3, 1, "A4")],
    [(0, 4, "A4")],
]
#: The answer the second time through: higher, and it climbs at the end toward the lift.
BALLAD_TUNE_2 = BALLAD_TUNE[:6] + [
    [(0, 1, "F#5"), (1, 1, "A5"), (2, 1, "F#5"), (3, 1, "D5")],
    [(0, 2, "E5"), (2, 1, "F#5"), (3, 1, "G#5")],
]

# ---- The licks: (beat, length, note, bend in semitones, vibrato) in D major pentatonic -------------------
LICKS_CALM = [
    [(0, 1, "B4", 2, True), (1, 0.5, "A4", 0, False), (1.5, 0.5, "F#4", 0, False), (2, 2, "A4", 0, True)],
    [(0, 0.5, "A4", 0, False), (0.5, 0.5, "B4", 0, False), (1, 1.5, "C5", 2, True), (2.5, 0.5, "B4", 0, False), (3, 1, "A4", 0, False)],
    [(0, 0.5, "D5", 0, False), (0.5, 0.5, "B4", 0, False), (1, 0.5, "A4", 0, False), (1.5, 0.5, "F#4", 0, False),
     (2, 0.5, "A4", 0, False), (2.5, 0.5, "B4", 0, False), (3, 1, "D5", 0, True)],
    [(0, 2, "E5", 2, True), (2, 0.5, "D5", 0, False), (2.5, 0.5, "B4", 0, False), (3, 1, "A4", 0, False)],
]
LICKS_HOT = [
    [(k / 3, 1 / 3, n, 0, False) for k, n in enumerate(["E5", "D5", "B4", "D5", "B4", "A4", "B4", "A4", "F#4", "A4", "F#4", "E4"])],
    [(k / 4, 1 / 4, n, 0, False) for k, n in enumerate(["D5", "E5", "F#5", "E5"] * 3)] + [(3, 1, "D5", 0, True)],
    [(0, 2, "G5", 2, True), (2, 0.5, "F#5", 0, False), (2.5, 0.5, "E5", 0, False), (3, 1, "D5", 0, False)],
    [(k / 4, 1 / 4, n, 0, False) for k, n in enumerate(["F#5", "A5", "B5", "A5", "F#5", "E5", "D5", "E5", "F#5", "A5", "B5", "D6"])] + [(3, 1, "B5", 2, True)],
    [(0, 1, "A5", 0, True), (1, 0.5, "B5", 0, False), (1.5, 0.5, "A5", 0, False), (2, 0.5, "F#5", 0, False), (2.5, 0.5, "E5", 0, False), (3, 1, "D5", 0, True)],
]


def fit(name: str, chord: str) -> int:
    """A lick note, moved to fit the chord: over C, F# and B go up to G and C."""
    pitch = midi(name)
    if chord == "C" and pitch % 12 in (NOTE["F#"], NOTE["B"]):
        pitch += 1
    return pitch


def solo_bar(clip: Clip, n: int, heat: float, vel: int, bends=True):
    """One bar of solo: a calm lick or a hot one, more often hot as `heat` rises."""
    chord = PROG[n - 1]
    pool = LICKS_HOT if rng.random() < heat else LICKS_CALM
    lick = pool[rng.randrange(len(pool))]
    for pos, dur, name, bend, vib in lick:
        p = fit(name, chord)
        b = bend if bends else 0
        # A bend over C must land on a chord tone too: a whole step from D reaches E, from A reaches B -> C.
        if b and chord == "C" and (p + b) % 12 not in (0, 4, 7):
            b = 1 if (p + 1) % 12 in (0, 4, 7) else 0
        clip.note(T(n) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * F(19, 20), p, vel + (6 if pos == 0 else 0),
                  bend=b, vibrato=vib and bends)


#: The twin-lead line over two choruses of D C G D: composed, played in thirds.
TWIN = [
    [(0, 0.5, "A4"), (0.5, 0.5, "B4"), (1, 0.5, "D5"), (1.5, 0.5, "E5"), (2, 1, "F#5"), (3, 0.5, "E5"), (3.5, 0.5, "D5")],
    [(0, 1, "E5"), (1, 0.5, "G5"), (1.5, 0.5, "E5"), (2, 1, "C5"), (3, 0.5, "D5"), (3.5, 0.5, "E5")],
    [(0, 1.5, "D5"), (1.5, 0.5, "B4"), (2, 0.5, "D5"), (2.5, 0.5, "G5"), (3, 1, "B5")],
    [(0, 2, "A5"), (2, 0.5, "F#5"), (2.5, 0.5, "E5"), (3, 1, "D5")],
    [(0, 0.5, "F#5"), (0.5, 0.5, "A5"), (1, 0.5, "B5"), (1.5, 0.5, "A5"), (2, 0.5, "F#5"), (2.5, 0.5, "A5"), (3, 1, "D6")],
    [(0, 0.5, "C6"), (0.5, 0.5, "A5"), (1, 0.5, "G5"), (1.5, 0.5, "E5"), (2, 0.5, "G5"), (2.5, 0.5, "A5"), (3, 1, "C6")],
    [(0, 0.5, "B5"), (0.5, 0.5, "A5"), (1, 0.5, "G5"), (1.5, 0.5, "D5"), (2, 0.5, "B4"), (2.5, 0.5, "D5"), (3, 1, "G5")],
    [(0, 3, "F#5"), (3, 0.5, "E5"), (3.5, 0.5, "D5")],
]


def third_below(pitch: int, chord: str) -> int:
    """A diatonic third under `pitch`: the second scale tone below it, in D major, or in
    D Mixolydian (C natural for C#) over the C chord."""
    if chord == "C":
        # D Mixolydian still has F# and B, which rub the C chord: take its nearest chord tone
        # at least a minor third down instead.
        q = pitch - 3
        while q % 12 not in (0, 4, 7):
            q -= 1
        return q
    pcs = {NOTE[n] for n in ("D", "E", "F#", "G", "A", "B", "C#")}
    found, q = 0, pitch - 1
    while True:
        if q % 12 in pcs:
            found += 1
            if found == 2:
                return q
        q -= 1


def twin_line(first_bar: int, vel: int):
    for k, bar in enumerate(TWIN):
        n = first_bar + k
        chord = PROG[n - 1]
        for pos, dur, name in bar:
            p = fit(name, chord)
            lead.note(T(n) + F(pos), F(dur) * F(19, 20), p, vel + (6 if pos == 0 else 0), vibrato=dur >= 2)
            second.note(T(n) + F(pos), F(dur) * F(19, 20), third_below(p, chord), vel - 4)


# ---- Write the parts, section by section ------------------------------------------------------------------
for name, a, b in FORM_RANGES:
    length = b - a
    if name.startswith("ballad"):
        tune = BALLAD_TUNE if name == "ballad" else BALLAD_TUNE_2
        for k in range(length):
            for pos, dur, note_name in tune[k % 8]:
                lead.note(T(a + k) + F(pos), F(dur) * F(19, 20), note_name, 84 + (6 if pos == 0 else 0),
                          slide=dur >= 2, vibrato=dur >= 2)
    elif name in ("solo", "solo2"):
        clip = lead if name == "solo" else second
        for k in range(length):
            solo_bar(clip, a + k, heat=0.15 + 0.8 * k / length, vel=90 + k * 12 // length, bends=clip is lead)
    elif name == "trade":
        for k in range(length):
            clip = lead if (k // 2) % 2 == 0 else second
            solo_bar(clip, a + k, heat=0.55 + 0.4 * k / length, vel=96, bends=clip is lead)
    elif name in ("twin", "twin2"):
        for k in range(0, length, 8):
            twin_line(a + k, 100 if name == "twin" else 106)
    elif name == "breakdown":
        for k in range(0, length, 2):
            solo_bar(lead, a + k, heat=0.1, vel=78)
    elif name == "build":
        for k in range(length):
            solo_bar(lead, a + k, heat=0.3 + 0.7 * k / length, vel=86 + k)
    elif name == "dual":
        for k in range(length):
            solo_bar(lead, a + k, heat=0.6 + 0.4 * k / length, vel=100)
            if k % 2 == 1:
                chord = PROG[a + k - 1]
                second.note(T(a + k), F(4), voicing(chord, "D4")[:2], 72)
    elif name == "lift":
        # The slide climbs into the jam.
        for k, (note_name, dur) in enumerate([("A4", 4), ("C#5", 4), ("E5", 4), ("G5", 3)]):
            lead.note(T(a + k), F(dur) * F(19, 20), note_name, 92, slide=True, vibrato=True)
        for k, pitch in enumerate([midi("A5"), midi("B5"), midi("C6"), midi("C#6")]):
            lead.note(T(a + 3) + 3 + F(k, 4), F(1, 5), pitch, 96)
    elif name == "landing":
        lead.note(T(a + 3), F(4) - F(1, 8), "D5", 104, bend=0, vibrato=True)

# ---- The band -------------------------------------------------------------------------------------------
for n in range(1, END_BAR):
    chord, section, t = PROG[n - 1], SECTION[n], T(n)
    ballad = section.startswith("ballad")
    r2 = root_of(chord, 2)
    if r2 > midi("E2") + 7:
        r2 -= 12
    #: Power chords sit on the guitar's own strings: rooted from E2 up (the sampled bottom).
    pr = r2 if r2 >= midi("E2") else r2 + 12
    if ballad:
        # Clean arpeggio guitar, an eighth at a time; organ holds; piano on one and three.
        tones = voicing(chord, "D4")
        pattern = [r2 + 12, tones[0], tones[1], tones[2], tones[1], tones[0], tones[1], tones[2]]
        for e, pitch in enumerate(pattern):
            arp.note(t + F(e, 2), F(9, 10), pitch, 66 if e % 2 else 74)
        organ.note(t, F(4), voicing(chord, "A3"), 62 if section == "ballad" else 70)
        piano.note(t, F(2), [r2 + 12] + voicing(chord, "D4"), 64)
        piano.note(t + 2, F(2), voicing(chord, "D4"), 56)
        bass.note(t, F(2) * F(9, 10), r2, 84)
        bass.note(t + 2, F(2) * F(9, 10), r2 + 7 if r2 + 7 < midi("E3") else r2, 76)
        # Half time: kick on one, snare on three, quarter hats; the second ballad adds a little.
        kit.note(t, F(1, 2), KICK, 82)
        if section == "ballad2":
            kit.note(t + F(5, 2), F(1, 2), KICK, 72)
        kit.note(t + 2, F(1, 4), SNARE, 84)
        for q in range(4):
            kit.note(t + q, F(1, 4), HAT, 58 if q % 2 else 64)
        continue
    if section == "lift":
        organ.note(t, F(4), voicing(chord, "A3"), 80)
        for e in range(8):
            crunch.note(t + F(e, 2), F(2, 5), [pr, pr + 7, pr + 12], 80 + 2 * (n - SECTION_START["lift"]) * 2)
            bass.note(t + F(e, 2), F(2, 5), r2, 88)
        kit.note(t, F(1, 2), KICK, 96)
        for k in range(8 if n < END_LIFT - 1 else 16):
            kit.note(t + F(k, 2 if n < END_LIFT - 1 else 4), F(1, 8), SNARE, 70 + 3 * k)
        continue
    if section == "landing":
        # The last chorus, then one long chord.
        if n < END_BAR - 1:
            for e in range(8):
                crunch.note(t + F(e, 2), F(2, 5), [pr, pr + 7, pr + 12], 96)
                bass.note(t + F(e, 2), F(2, 5), r2, 96)
            kit.note(t, F(1, 2), KICK, 104)
            kit.note(t + 1, F(1, 4), SNARE, 100)
            kit.note(t + 2, F(1, 2), KICK, 100)
            kit.note(t + 3, F(1, 4), SNARE, 104)
            for k in range(4):
                kit.note(t + 2 + F(k, 2), F(1, 8), TOM_HI if k < 2 else TOM_LO, 100)
        else:
            crunch.note(t, F(4) - F(1, 8), [pr, pr + 7, pr + 12, pr + 16], 104)
            bass.note(t, F(4) - F(1, 8), r2, 104)
            organ.note(t, F(4) - F(1, 8), voicing(chord, "A3"), 90)
            kit.note(t, F(3), CRASH, 112)
            kit.note(t, F(1, 2), KICK, 112)
        continue
    # The jam: chugging power chords, driving bass, organ, piano eighths in the build.
    hard = {"solo": 92, "solo2": 92, "trade": 96, "twin": 100, "breakdown": 80, "build": 90, "dual": 100, "twin2": 104}[section]
    if section != "breakdown":
        for e in range(8):
            crunch.note(t + F(e, 2), F(2, 5), [pr, pr + 7, pr + 12], hard - (8 if e % 2 else 0))
    for e in range(8):
        bass.note(t + F(e, 2), F(2, 5), r2 if e != 7 else r2 + 12, hard - 4 - (6 if e % 2 else 0))
    organ.note(t, F(4), voicing(chord, "A3"), 70 if section != "breakdown" else 80)
    if section in ("build", "dual", "twin", "twin2"):
        for e in range(8):
            piano.note(t + F(e, 2), F(2, 5), voicing(chord, "D4"), 60 if e % 2 else 68)
    kit.note(t, F(1, 2), KICK, hard + 4)
    kit.note(t + F(3, 2), F(1, 2), KICK, hard - 6)
    kit.note(t + 2, F(1, 2), KICK, hard)
    kit.note(t + 1, F(1, 4), SNARE, hard)
    kit.note(t + 3, F(1, 4), SNARE, hard + 4)
    cymbal = RIDE if section in ("solo", "solo2", "breakdown") else HAT
    for e in range(8):
        kit.note(t + F(e, 2), F(1, 4), cymbal, hard - (24 if e % 2 else 14))
    if n in SECTION_START.values():
        kit.note(t, F(2), CRASH, hard + 10)

# Nothing rings past the end of the file.
for clip in (lead, second, arp, crunch, organ, piano, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]
for clip in (lead, second):
    clip.bends = [(t, v) for t, v in clip.bends if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def glob_sfz(path: str, controls: str = "") -> str:
    return (f"{controls}instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}")


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def surge(patch: str) -> str:
    return f"instrument_backend: {{kind: surge, patch: '{patch}'}}"


#: The guitar chains of Dinosaur Liberators (rated 8.0), whose southern-rock guitars are proven.
DRIVE = ("{processor: pedalboard, effects: [{effect: gain, gain_db: 12.0}, {effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 8.0, release_ms: 110.0}]}",
         "{processor: lv2, plugin_uri: 'http://guitarix.sourceforge.net/plugins/gxts9#ts9sim', binary: lv2apply, channel_mode: dual_mono, wet_mix: 0.52, params: {fslider0_: -4.0, fslider1_: 680.0, fslider2_: 0.68, BYPASS: 1.0}}",
         "{processor: lv2, plugin_uri: 'http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st', binary: lv2apply, wet_mix: 0.58, params: {P6v: 0.74, Middle: 0.68, Bass: 0.48, Treble: 0.6, WET_DRY: 60.0, GAIN: -2.0}}",
         "{processor: highpass, cutoff_hz: 110}",
         "{processor: parametric_eq, bands: [{type: peak, hz: 4130, q: 3.0, db: -3.0}, {type: peak, hz: 4920, q: 3.0, db: -3.0}, {type: peak, hz: 6200, q: 3.5, db: -4.0}, {type: peak, hz: 3000, q: 0.8, db: -2.5}]}",
         "{processor: lowpass, cutoff_hz: 6200}",
         "{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 7.0, release_ms: 90.0}",
         "{processor: pedalboard, effects: [{effect: delay, delay_ms: 455, feedback: 0.2, mix: 0.14}]}")
CRUNCH = ("{processor: pedalboard, effects: [{effect: gain, gain_db: 8.0}, {effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 8.0, release_ms: 110.0}]}",
          "{processor: lv2, plugin_uri: 'http://guitarix.sourceforge.net/plugins/gxts9#ts9sim', binary: lv2apply, channel_mode: dual_mono, wet_mix: 0.48, params: {fslider0_: -5.0, fslider1_: 640.0, fslider2_: 0.62, BYPASS: 1.0}}",
          "{processor: lv2, plugin_uri: 'http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st', binary: lv2apply, wet_mix: 0.52, params: {P6v: 0.68, Middle: 0.64, Bass: 0.52, Treble: 0.58, WET_DRY: 58.0, GAIN: -3.0}}",
          "{processor: highpass, cutoff_hz: 75}",
          "{processor: parametric_eq, bands: [{type: peak, hz: 260, q: 0.9, db: -1.2}, {type: peak, hz: 3200, q: 1.0, db: 0.7}]}",
          "{processor: lowpass, cutoff_hz: 9800}",
          "{processor: compressor, threshold_db: -22.0, ratio: 2.1, attack_ms: 8.0, release_ms: 90.0}")
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"lead": 5.0, "second": 6.0, "arp": -4.0, "crunch": 1.0, "organ": -8.0, "piano": 8.0, "bass": 12.0, "kit": 5.0}
BAL = {"lead": -0.1, "second": 0.35, "crunch": 0.6, "arp": -0.4}


def chain(group: str, stages, wet: float = 0.0, decay: float = 1.2) -> str:
    rows = list(stages)
    if wet:
        rows.append(f"{{processor: reverb, wet: {wet}, decay_seconds: {decay}}}")
    if group in BAL:
        rows.append(f"{{processor: balance, position: {BAL[group]}}}")
    rows.append(f"{{processor: gain, gain_db: {GAIN[group]}}}")
    return f"    {group}:\n      chain:\n" + "\n".join(f"        - {r}" for r in rows)


form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {0.35 if name.startswith('ballad') else 0.9}, density: {0.35 if name.startswith('ballad') else 0.85}, loopable: true, role: '{name}'}}"
    for name, a, b in FORM_RANGES)
cue_id = "solo_soar" if CUT == "short" else "solo_soar_9m08_loud"
title = "Solo Soar" if CUT == "short" else "Solo Soar - The Long Flight"
seconds = (END_BAR - 1) * 4 * 60 / BPM
score = f"""schema: ambition.musicir.v3
id: {cue_id}
title: {title}
description: >-
  A southern-rock ballad that takes off: a slide guitar sings over a clean
  arpeggio, organ and piano in half time, the band lifts into a fast D C G D
  jam, and the guitars take flight on hand-written licks that bend and shake,
  trade phrases, and close on a twin-lead line in thirds. The {CUT} cut,
  {seconds / 60:.0f} minutes. D major, 132 BPM. Generated by
  dev/compose_solo_soar.py {CUT}: edit that, not this file.
notes:
  - 'Form: {", ".join(f"{n} {a}-{b - 1}" for n, a, b in FORM_RANGES)}.'
  - 'Every melody here is original; the chords are not borrowed from any one song. The previous General MIDI version is scores/archive/{cue_id}_v1.music.yaml.'
seed: {1973 if CUT == "short" else 1974}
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
  progression: [{", ".join("A" if p == "A/C#" else p for p in PROG)}]
instruments:
  - {{name: lead, group: lead, program: clean_guitar, volume: 108, pan: 60, expression: 112, {glob_sfz("**/Emilyguitar/Emilyguitar/emily_basic.sfz")}}}
  - {{name: second, group: second, program: clean_guitar, volume: 106, pan: 70, expression: 110, {glob_sfz("**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz", "controls: {111: 0, 114: 52, 116: 20}, ")}}}
  - {{name: arp, group: arp, program: clean_guitar, volume: 100, pan: 50, expression: 104, {glob_sfz("**/Shinyguitar/Shinyguitar/Programs/electric_five.sfz", "controls: {100: 0, 107: 127}, ")}}}
  - {{name: crunch, group: crunch, program: overdrive_guitar, volume: 104, pan: 76, expression: 106, {glob_sfz("**/BlackAndGreenGuitars/Programs/01-green_keyswitch.sfz")}}}
  - {{name: organ, group: organ, program: drawbar_organ, volume: 96, pan: 40, expression: 100, {surge("Luna/Organs/Leslied Organ")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 46, expression: 104, {sfz("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 112, {glob_sfz("**/Swagbass/Swagbass/swagbass_clean.sfz")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 116, pan: 64, expression: 116, {sfz("drums.muldjord")}}}
parts:
{part("lead_part", "lead", lead)}
{part("second_part", "second", second)}
{part("arp_part", "arp", arp)}
{part("crunch_part", "crunch", crunch)}
{part("organ_part", "organ", organ)}
{part("piano_part", "piano", piano)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
{chain("lead", DRIVE)}
{chain("second", DRIVE)}
{chain("arp", ("{processor: highpass, cutoff_hz: 120}",), 0.2, 1.6)}
{chain("crunch", CRUNCH)}
{chain("organ", ("{processor: highpass, cutoff_hz: 120}",), 0.14, 1.2)}
{chain("piano", ("{processor: highpass, cutoff_hz: 80}",), 0.16, 1.4)}
{chain("bass", ("{processor: highpass, cutoff_hz: 40}",))}
{chain("kit", ("{processor: highpass, cutoff_hz: 30}",), 0.08, 0.9)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 36}}
      - {{processor: parametric_eq, bands: [{{type: peak, hz: 420, q: 0.8, db: -1.5}}]}}
      - {{processor: compressor, threshold_db: -17.5, ratio: 3.0, attack_ms: 12.0, release_ms: 100.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: reverb, wet: 0.05, decay_seconds: 1.3}}
      - {{processor: stereo_width, amount: 0.08}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.92, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [arp, crunch, organ, piano, bass, kit]
    tune: [lead, second]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM_RANGES)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {seconds:.0f} s")
