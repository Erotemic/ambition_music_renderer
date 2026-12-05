"""Fable: the Tortoise and the Hare, told as a race. Writes its MusicIR v3 score:

    python3 dev/compose_fable.py scores/active/fable.music.yaml

The first version (scores/archive/fable_v1.music.yaml) was a 6/8 bedtime story
on upright piano, harp and celesta with a wolf in E minor; Jon gave it 5.2:
"Kinda peter and the wolf nursery school boring." This one tells a fable with
a literal musical trick, the way Glider Gun is a literal automaton: there is
one eight-note tune, and the whole cue is that tune at three speeds.

    the tune      1 5 4 3 5 8 6 5   (B-flat F E-flat D F B-flat G F)
    the narrator  an alto sax sings it as a two-bar hook
    the hare      a xylophone plays it in sixteenths, two beats a go
    the tortoise  a tuba plays it in half notes, four bars a go

The tortoise's tune is also the bass line: its eight notes are the eight
chords of the four-bar ground, so the tortoise is the floor everyone runs
on. The hare brags in the gaps of the hook, sprints through the race, and
falls asleep (a bass clarinet snores) while the tuba plods on; it wakes in a
panic, the band stops for the moral, and at the finish all three speeds play
together. The cue loops to an intro whose first bar carries a late xylophone
run: the hare crossing the line after the tortoise.

128 BPM, 4/4, B-flat major. 56 bars, 1:45; the whole file loops.
  intro    1-4    the tortoise alone on the ground, the starting clock
  bet      5-20   the hook; the hare brags, the tortoise answers
  race    21-28   tortoise in half notes, hare in sixteenths, the band at full tilt
  nap     29-32   the hare snores; the tortoise plods on
  wake    33-36   the hare panics up the octaves
  moral   37-44   half time, away from the ground: the sax tells the moral
  finish  45-56   the hook over the tortoise, the hare running too late
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 128
BEATS = 4
OUT = Path(sys.argv[1])
rng = random.Random(2026120501)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
KICK, STICK, SNARE, HAT, PEDAL_HAT, OPEN_HAT, RIDE, CRASH, CRASH2 = 36, 37, 38, 42, 44, 46, 51, 49, 57
TOMS = (48, 47, 45, 41)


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


FORM = [("intro", 1, 5), ("bet", 5, 21), ("race", 21, 29), ("nap", 29, 33), ("wake", 33, 37),
        ("moral", 37, 45), ("finish", 45, 57)]
END_BAR = 57
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
START = {name: a for name, a, _ in FORM}

SCALE = ["Bb", "C", "D", "Eb", "F", "G", "A"]
#: The tune, in steps of the B-flat major scale from wherever it starts.
TUNE = [0, 4, 3, 2, 4, 7, 5, 4]
#: The ground: the tortoise's tune as a bass line, one chord on each of its half notes.
GROUND = [("Bb", "Bb1"), ("F", "F2"), ("Eb", "Eb2"), ("Bb/D", "D2"), ("F", "F2"), ("Bb", "Bb2"), ("Gm7", "G2"), ("F", "F2")]
MORAL_CH = ["Ebmaj7", "Gm7", "Cm7", "F7", "Ebmaj7", "Cm7", "Abmaj7", "F7"]
CHORD = {"Bb": ("Bb", "D", "F"), "F": ("F", "A", "C"), "Eb": ("Eb", "G", "Bb"), "Bb/D": ("Bb", "D", "F"),
         "Gm7": ("G", "Bb", "D", "F"), "Ebmaj7": ("Eb", "G", "Bb", "D"), "Cm7": ("C", "Eb", "G", "Bb"),
         "F7": ("F", "A", "C", "Eb"), "Abmaj7": ("Ab", "C", "Eb", "G")}


def harmony_at(n: int, half: int) -> tuple[str, str | None]:
    """(chord, tortoise note) for bar n, half 0 or 1. The moral has a chord a bar and no tortoise."""
    if SECTION[n] == "moral":
        return MORAL_CH[n - START["moral"]], None
    return GROUND[((n - 1) % 4) * 2 + half]


EVENTS = []
for n in range(1, END_BAR):
    for half in (0, 1):
        chord, _ = harmony_at(n, half)
        if not EVENTS or EVENTS[-1][2] != chord:
            EVENTS.append((n, 1 + 2 * half, chord))

#: The narrator's hook (two bars): the tune, syncopated. (beat, beats, note)
HOOK = [(0, F(3, 4), "Bb3"), (F(3, 4), F(3, 4), "F4"), (F(3, 2), F(1, 2), "Eb4"), (2, F(1, 2), "D4"),
        (F(5, 2), F(3, 2), "F4"), (4, F(3, 4), "Bb4"), (F(19, 4), F(3, 4), "G4"), (F(11, 2), F(5, 2), "F4")]
#: The narrator's answer (two bars), climbing and leaning on A for the way back to B-flat.
ANSWER = [(0, F(1, 2), "C5"), (F(1, 2), F(1, 2), "D5"), (1, 1, "F5"), (2, F(1, 2), "D5"), (F(5, 2), F(3, 2), "Bb4"),
          (4, F(1, 2), "G4"), (F(9, 2), F(1, 2), "Bb4"), (5, 1, "D5"), (6, F(1, 2), "C5"), (F(13, 2), F(3, 2), "A4")]
#: The moral (eight bars): the tune slowed to the narrator's pace, a bar a chord.
MORAL = [
    [(0, F(3, 2), "Bb4"), (F(3, 2), F(1, 2), "F4"), (2, 1, "Eb4"), (3, 1, "D4")],
    [(0, F(3, 2), "F4"), (F(3, 2), F(1, 2), "Bb4"), (2, 1, "G4"), (3, 1, "F4")],
    [(0, F(3, 2), "C5"), (F(3, 2), F(1, 2), "G4"), (2, 1, "F4"), (3, 1, "Eb4")],
    [(0, F(3, 2), "G4"), (F(3, 2), F(1, 2), "C5"), (2, 1, "A4"), (3, 1, "G4")],
    [(0, F(3, 2), "G4"), (F(3, 2), F(1, 2), "D5"), (2, 1, "C5"), (3, 1, "Bb4")],
    [(0, F(3, 2), "D5"), (F(3, 2), F(1, 2), "G4"), (2, 1, "Eb5"), (3, 1, "D5")],
    [(0, 2, "C5"), (2, 1, "Eb5"), (3, 1, "G4")],
    [(0, 2, "F4"), (2, 1, "G4"), (3, 1, "A4")],
]

sax = Clip(0.004, 3, midi("Db3"), midi("Ab5"))
trumpets = Clip(0.003, 3, midi("F4"), midi("C6"))
xylo = Clip(0.0, 4, midi("G4"), midi("C8"))
violins = Clip(0.002, 3, midi("G3"), midi("C7"))
tuba = Clip(0.003, 3, midi("Eb1"), midi("D3"))
trombones = Clip(0.004, 3, midi("E2"), midi("F4"))
bass = Clip(0.003, 3, midi("E1"), midi("G3"))
guitar = Clip(0.003, 3, midi("E3"), midi("A5"))
rhodes = Clip(0.004, 3, midi("C3"), midi("C6"))
snore = Clip(0.0, 2, midi("Bb1"), midi("F4"))
kit = Clip(0.003, 4, 35, 59)


def scale_note(root: str, step: int, floor: str) -> int:
    """The B-flat major note `step` scale steps above `root`, with the root at or above `floor`."""
    base = midi(floor)
    start = next(p for p in range(base, base + 12) if p % 12 == NOTE[root])
    idx = SCALE.index(root)
    octave, pos = step // 7, (idx + step) % 7
    return start + 12 * octave + (NOTE[SCALE[pos]] - NOTE[root]) % 12


def tones(chord: str, lo: int, hi: int) -> list[int]:
    return [p for p in range(lo, hi + 1) if p % 12 in {NOTE[x] for x in CHORD[chord]}]


def tune(clip: Clip, n: int, notes, vel: int, shift: int = 0, legato=F(9, 10)):
    for beat, length, name in notes:
        clip.note(T(n) + beat, F(length) * legato, midi(name) + shift, vel + (6 if F(beat) % 1 == 0 else 0))


def hare(at, root: str, floor: str, vel: int, double: bool = True):
    """The hare: the tune in sixteenths from the chord's root, two beats."""
    for i, step in enumerate(TUNE):
        key = scale_note(root, step, floor)
        accent = 10 if i % 4 == 0 else 0
        xylo.note(at + F(i, 4), F(1, 5), key, vel + accent)
        if double:
            violins.note(at + F(i, 4), F(1, 6), key - 12, vel - 18 + accent)


def root_of(chord: str) -> str:
    return CHORD[chord][0]


#: Melody notes sounding in each half bar, for clearing the comping of rubs.
SUNG: dict[tuple[int, int], set[int]] = {}


def sing(clip_notes, n: int, shift: int = 0):
    for beat, length, name in clip_notes:
        start, end = T(n) + beat, T(n) + beat + length
        for m in range(int(start // BEATS) + 1, int((end - F(1, 100)) // BEATS) + 2):
            for half in (0, 1):
                a, b = T(m) + 2 * half, T(m) + 2 * half + 2
                if start < b and end > a and min(end, b) - max(start, a) >= F(1, 2):
                    SUNG.setdefault((m, half), set()).add(midi(name) + shift)


# ---- The tunes -------------------------------------------------------------------------------------
for name, a, b in FORM:
    if name == "intro":
        for k in range(4):
            for half in (0, 1):
                _, low = harmony_at(a + k, half)
                tuba.note(T(a + k) + 2 * half, F(17, 10), midi(low), 92)
    if name == "bet":
        for p, k in enumerate(range(0, 16, 4)):
            tune(sax, a + k, HOOK, 96)
            sing(HOOK, a + k)
            if p == 2:
                tune(trumpets, a + k, HOOK, 80, 12, F(3, 4))
            if p == 3:  # the last phrase answers instead of bragging
                tune(sax, a + k + 2, ANSWER, 92)
                sing(ANSWER, a + k + 2)
            for half in (0, 1):  # the hare brags in the third bar, the tortoise answers in the fourth
                chord, _ = harmony_at(a + k + 2, half)
                hare(T(a + k + 2) + 2 * half, root_of(chord), "A5", 88, double=p >= 2)
                _, low = harmony_at(a + k + 3, half)
                tuba.note(T(a + k + 3) + 2 * half, F(3, 2), midi(low), 100)
    if name in ("race", "nap", "wake", "finish"):  # the tortoise never stops
        for k in range(b - a):
            for half in (0, 1):
                chord, low = harmony_at(a + k, half)
                tuba.note(T(a + k) + 2 * half, F(17, 10), midi(low), 96 if half == 0 else 90)
                if (name == "race" and k >= 4) or name in ("wake", "finish"):
                    third = scale_note(low[:-1], 2, "Bb2")  # trombones a tenth above the tortoise
                    trombones.note(T(a + k) + 2 * half, F(17, 10), third, 78)
    if name == "race":
        for k in range(b - a):
            for half in (0, 1):
                chord, _ = harmony_at(a + k, half)
                hare(T(a + k) + 2 * half, root_of(chord), "A5", 90)
    if name == "nap":  # the hare snores: a slow breath in, a long breath out
        for k in range(b - a):
            snore.note(T(a + k) + F(1, 2), F(3, 2), midi("F2"), 52)
            snore.note(T(a + k) + 2, F(7, 4), midi("Bb1"), 64)
    if name == "wake":  # the hare panics: up an octave every half bar, then back
        for k in range(b - a):
            for half in (0, 1):
                chord, _ = harmony_at(a + k, half)
                floor = ("A4", "A5", "A5", "C6")[(2 * k + half) % 4]
                hare(T(a + k) + 2 * half, root_of(chord), floor, 92 + 2 * k, double=floor == "A5")
    if name == "moral":
        for k in range(8):
            tune(sax, a + k, MORAL[k], 90, legato=F(19, 20))
            sing(MORAL[k], a + k)
            triad = {NOTE[x] for x in CHORD[MORAL_CH[k]][:3]}
            voicing = [p for p in range(midi("D3"), midi("D4") + 1) if p % 12 in triad][:3]
            trombones.note(T(a + k), F(39, 10), voicing, 62)
    if name == "finish":
        for p, k in enumerate(range(0, 12, 4)):
            tune(sax, a + k, HOOK, 100)
            tune(trumpets, a + k, HOOK, 86, 12, F(3, 4))
            sing(HOOK, a + k)
            tune(sax, a + k + 2, ANSWER, 96)
            tune(trumpets, a + k + 2, ANSWER, 78, 0, F(3, 4))
            sing(ANSWER, a + k + 2)
            hare_bars = range(k, k + 4) if p == 2 else (k + 2,)
            for hb in hare_bars:
                for half in (0, 1):
                    chord, _ = harmony_at(a + hb, half)
                    hare(T(a + hb) + 2 * half, root_of(chord), "A5", 86, double=p == 2)

# The late hare: a run up into the first bar's second beat, which on the loop crosses the line after the tortoise.
for i, step in enumerate(range(8)):
    xylo.note(T(1) + F(1, 2) + F(i, 8), F(1, 8), scale_note("F", step, "F5"), 74 + 4 * i)
xylo.note(T(1) + F(3, 2), F(1, 2), midi("Bb6"), 104)

# ---- The band --------------------------------------------------------------------------------------


def clear(voicing: list[int], n: int, half: int) -> list[int]:
    sung = SUNG.get((n, half), set())
    return [p for p in voicing
            if all(min((p - s) % 12, (s - p) % 12) > 1 and (p == s or abs(p - s) > 2) for s in sung)]


def voice(chord: str, lo: str, hi: str, count: int = 3) -> list[int]:
    out: list[int] = []
    for p in tones(chord, midi(lo), midi(hi)):
        if p % 12 not in {q % 12 for q in out}:
            out.append(p)
    return out[:count]


for n in range(1, END_BAR):
    t, section = T(n), SECTION[n]
    k = n - START[section]
    band = section in ("bet", "race", "wake", "finish")
    for half in (0, 1):
        h = t + 2 * half
        chord, low = harmony_at(n, half)
        if section == "moral":
            if half == 0:
                r = midi(root_of(chord) + "1")
                r = r + 12 if r < midi("E1") + 2 else r
                bass.note(t, F(19, 10), r, 90)
                bass.note(t + 2, F(19, 10), r + 7 if root_of(chord) != "Ab" else r + 7, 82)
                rhodes.note(t, F(39, 10), clear(voice(chord, "F3", "F4", 4), n, 0), 64)
            continue
        b0 = midi(low)
        while b0 > midi("A2"):
            b0 -= 12
        # The bass: funk sixteenths on the tortoise's note, the octave on the "and".
        if band:
            for beat, length, key, vel in ((0, F(3, 5), b0, 100), (F(3, 4), F(1, 5), b0, 72),
                                           (1, F(2, 5), b0 + 12, 88), (F(3, 2), F(2, 5), b0, 80)):
                bass.note(h + beat, length, key, vel)
            if half == 1 and n % 4 == 0:  # a walk up into the next ground
                bass.note(h + F(7, 4), F(1, 5), b0 + 2, 78)
        elif section == "nap":
            bass.note(h, F(9, 5), b0, 80)
        # Guitar chops on the offbeats.
        v = clear(voice(chord if chord != "Bb/D" else "Bb", "G3", "G4"), n, half)
        if band:
            for beat, vel in ((F(3, 4), 84), (F(5, 4), 70), (F(7, 4), 80)):  # where the hare is on a chord tone
                guitar.note(h + beat, F(1, 6), v, vel)
        # The Rhodes holds the chord under the band, and alone in the intro's second half and the nap.
        if band or (section == "intro" and k >= 2) or section == "nap":
            rv = clear(voice(chord if chord != "Bb/D" else "Bb", "F3", "F4"), n, half)
            rhodes.note(h, F(19, 10), rv, 58 if section == "nap" else 66)

    # ---- The kit ----
    if section == "intro":
        for q in range(4):
            kit.note(t + q, F(1, 2), KICK, 84)
        for e in range(8):
            kit.note(t + F(e, 2), F(1, 4), STICK, 50 + (10 if e % 2 == 0 else 0))
        if k == 3:
            for i in range(8):
                kit.note(t + 2 + F(i, 4), F(1, 4), SNARE, 60 + 6 * i)
    elif section == "nap":
        for q in range(4):
            kit.note(t + q, F(1, 2), KICK, 70)
        for e in range(8):
            kit.note(t + F(e, 2), F(1, 4), PEDAL_HAT if e % 2 else HAT, 40)
    elif section == "moral":
        kit.note(t, F(1, 2), KICK, 82)
        kit.note(t + F(5, 2), F(1, 2), KICK, 70)
        kit.note(t + 2, F(1, 2), SNARE, 88)
        for q in range(4):
            kit.note(t + q, F(1, 2), RIDE, 66)
            kit.note(t + q + F(1, 2), F(1, 4), RIDE, 48)
        if k == 7:
            for i, tom in enumerate(TOMS):
                kit.note(t + 3 + F(i, 4), F(1, 4), tom, 86 + 3 * i)
    else:
        sixteenths = section in ("race", "wake") or (section == "finish" and k >= 8)
        for s in range(16 if sixteenths else 8):
            pos = F(s, 4) if sixteenths else F(s, 2)
            accent = 74 if pos % 1 == 0 else (60 if pos % F(1, 2) == 0 else 48)
            kit.note(t + pos, F(1, 4), OPEN_HAT if pos == F(7, 2) else HAT, accent)
        kicks = (0, F(3, 4), 2, F(5, 2)) if section in ("race", "wake") else (0, F(3, 2), F(5, 2))
        for pos in kicks:
            kit.note(t + pos, F(1, 2), KICK, 98 if pos == 0 else 86)
        for pos in (1, 3):
            kit.note(t + pos, F(1, 2), SNARE, 96)
        kit.note(t + F(15, 4), F(1, 4), SNARE, 52)
        if k == 0 or (section in ("bet", "finish") and k % 4 == 0):
            kit.note(t, F(2), CRASH if k % 8 == 0 else CRASH2, 92)
        if section == "wake" and k == 3:
            for i in range(8):
                kit.note(t + 2 + F(i, 4), F(1, 4), SNARE, 70 + 5 * i)
        if section == "bet" and k == 15:
            for i, tom in enumerate(TOMS):
                kit.note(t + 3 + F(i, 4), F(1, 4), tom, 88 + 3 * i)

ALL = (sax, trumpets, xylo, violins, tuba, trombones, bass, guitar, rhodes, snore, kit)
for clip in ALL:
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def sfz(ref: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, library_ref: {ref}}}"


def glob(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, sfz_glob: '{path}', settings: {{fold_to_range: false}}}}"


SHINY = glob("**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz")
XYLO = glob("**/VSCO-2-CE-SFZ/Xylophone.sfz")
TUBA = glob("**/WarTuba/War_tuba/Programs/2-solo-poly.sfz")
BCL = glob("**/Virtual-Playing-Orchestra3/Woodwinds/bass-clarinet-SOLO-PERF.sfz")
BABY_BLUE = glob("**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz")

#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"sax": 4.0, "trumpets": 4.0, "xylo": 6.0, "violins": -2.0, "tuba": 5.0, "trombones": -2.0,
        "bass": 1.5, "guitar": 6.0, "rhodes": -3.0, "snore": 14.0, "kit": 3.0}


def chain(group: str, hp: int, wet: float, decay: float, lowpass: int = 0, pos: float = 0.0) -> str:
    lp = f"        - {{processor: lowpass, cutoff_hz: {lowpass}}}\n" if lowpass else ""
    return (f"    {group}:\n      chain:\n        - {{processor: highpass, cutoff_hz: {hp}}}\n" + lp
            + f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"
            + f"        - {{processor: gain, gain_db: {GAIN[group]}}}\n"
            + f"        - {{processor: balance, position: {pos}}}")


GUITAR_CHAIN = f"""    guitar:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.3, Tone: 0.5, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 150}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2600, q: 0.8, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 3.0, attack_ms: 4.0, release_ms: 80.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.14, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: {GAIN["guitar"]}}}
        - {{processor: balance, position: -0.35}}"""

SAX_CHAIN = f"""    sax:
      chain:
        - {{processor: highpass, cutoff_hz: 140}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 3000, q: 0.7, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 2.5, attack_ms: 8.0, release_ms: 120.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {GAIN["sax"]}}}
        - {{processor: balance, position: 0.05}}"""

ENERGY = {"intro": 0.4, "bet": 0.7, "race": 0.9, "nap": 0.35, "wake": 0.85, "moral": 0.55, "finish": 0.95}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.7, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)
harmony = "\n".join(f"    - {{bar: {n}, beat: {beat}, chord: '{c}'}}" for n, beat, c in EVENTS)

score = f"""schema: ambition.musicir.v3
id: fable
title: Fable
description: >-
  The Tortoise and the Hare as a race in B-flat, 4/4 at 128 BPM. One
  eight-note tune at three speeds: an alto sax sings it as the hook, a
  xylophone (the hare) runs it in sixteenths, a tuba (the tortoise) plods it
  in half notes as the bass line under everything. The hare brags, sprints,
  naps to a snoring bass clarinet, wakes in a panic and loses; a funk band
  (clean guitar, Rhodes, bass, kit) runs the race. Generated by
  dev/compose_fable.py: edit that, not this file.
notes:
  - 'Form: intro 1-4, bet 5-20, race 21-28, nap 29-32, wake 33-36, moral 37-44, finish 45-56; the whole file loops.'
  - 'The tune is 1 5 4 3 5 8 6 5; the four-bar ground is the tortoise''s statement of it. Every melody is original.'
seed: 2026120501
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: Bb major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  events:
{harmony}
instruments:
  - {{name: sax, group: sax, program: alto_sax, volume: 104, pan: 66, expression: 110, {sfz("winds.tenor_sax")}}}
  - {{name: trumpets, group: trumpets, program: trumpet, volume: 96, pan: 74, expression: 104, {sfz("orchestra.trumpets_sustain")}}}
  - {{name: xylo, group: xylo, program: xylophone, volume: 100, pan: 84, expression: 104, {XYLO}}}
  - {{name: violins, group: violins, program: violin, volume: 96, pan: 44, expression: 100, {sfz("strings.violins_1_staccato")}}}
  - {{name: tuba, group: tuba, program: tuba, volume: 110, pan: 60, expression: 110, {TUBA}}}
  - {{name: trombones, group: trombones, program: trombone, volume: 96, pan: 50, expression: 100, {sfz("orchestra.trombones_sustain")}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 108, pan: 64, expression: 110, {BABY_BLUE}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 100, pan: 40, expression: 106, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: rhodes, group: rhodes, program: electric_piano_1, volume: 96, pan: 70, expression: 100, {sfz("epiano.rhodes")}}}
  - {{name: snore, group: snore, program: clarinet, volume: 100, pan: 64, expression: 104, {BCL}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 106, {sfz("drums.muldjord")}}}
parts:
{chr(10).join(part(f"{c}_part", c, clip) for c, clip in zip(GAIN, ALL))}
processing:
  groups:
{SAX_CHAIN}
{chain("trumpets", 250, 0.2, 1.6, 7000, 0.25)}
{chain("xylo", 400, 0.18, 1.4, 9000, 0.45)}
{chain("violins", 300, 0.18, 1.4, 8000, -0.4)}
{chain("tuba", 30, 0.1, 1.2, 3000, 0.0)}
{chain("trombones", 80, 0.2, 1.8, 4000, -0.2)}
{chain("bass", 35, 0.04, 1.0, 3500)}
{GUITAR_CHAIN}
{chain("rhodes", 120, 0.18, 1.6, 6000, 0.3)}
{chain("snore", 40, 0.2, 1.6, 4000, 0.0)}
{chain("kit", 30, 0.12, 1.2, 11000)}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 3400, q: 0.8, db: -2.5}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.12}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [tuba, bass, guitar, rhodes, kit, trombones]
    tune: [sax, trumpets, xylo, violins, snore]
  sections:
    - {{id: fable, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * BEATS * 60 / BPM:.0f} s")
