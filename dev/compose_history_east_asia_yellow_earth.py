"""Yellow Earth, Long Sky: the History dimension's East Asia and steppe floor.
Writes its MusicIR v3 score:

    python3 dev/compose_history_east_asia_yellow_earth.py scores/active/history_east_asia_yellow_earth.music.yaml

The floor runs from the Mammoth Steppe and the Jomon potters through the
Yellow River villages, the Shang court and Silla, to the Silk Road and the
Mongol steppe. Jon on the first version (4.0): "Self serious and a downer."
It was a slow G# minor drone with an ocarina. This version rides: steppe
rock at a gallop. Two high-gain rhythm guitars play the horse's gait (an
eighth and two sixteenths on every beat), the bass and the kick gallop with
them, a solo cello plays the tune in the low, rough register of the
horsehead fiddle, a lead guitar sings the chorus, and the Dan Tranh zither
(a zither like the guzheng) doubles the riffs and throws pentatonic runs and
glissandi between the phrases. The zither is sampled in its own B
pentatonic tuning (B C# D# F# G#), so the song is in B major and its tunes
keep to those five notes wherever the zither plays them.
Every melody is original. The guitar rig is The Iron Toccata's.

144 BPM, 4/4, the gallop in sixteenths. B major (gong pentatonic). 64 bars,
about 1:47. The guitars, bass and kick gallop through the whole file except
the half-time breakdown in the middle, so the loop point is a chorus
landing on the riff, exactly as at bar 25.
  riff       1-8    the riff on lead guitar and zither over the gallop
  verse      9-16   the cello's tune; the zither answers
  chorus    17-24   the lead guitar and zither sing the chorus
  riff2     25-32   the riff, the zither running between its phrases
  sky       33-40   half time: ringing chords, zither tremolo, the cello's
                    long phrase, toms; the gallop builds back in bar 40
  chorus2   41-48   the chorus, the cello an octave under
  verse2    49-56   the cello's tune, the zither in counterpoint
  chorus3   57-64   the chorus, F# into the riff at bar 1
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 144
OUT = Path(sys.argv[1])
rng = random.Random(1206)  # the kurultai that named Temujin Chinggis Khan

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
#: The Muldjord kit's own keymap (Data/keymap.txt).
KICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE = 36, 38, 42, 46, 49, 51
TOM1, TOM2, TOM3, FLOOR = 48, 47, 45, 41
#: The Dan Tranh's strings: B pentatonic, B2 to C6.
ZITHER_SET = {NOTE[n] for n in ("B", "C#", "D#", "F#", "G#")}


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def frac(beats) -> str:
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, drift: float = 0.0, vel_jitter: int = 0, lo: int = 0, hi: int = 127, pcs=None):
        self.events: list[tuple] = []
        self.drift = drift
        self.vel_jitter = vel_jitter
        #: the playable keys (and for the zither the strung pitch classes); anything else is a script error
        self.lo, self.hi, self.pcs = lo, hi, pcs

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
            if not self.lo <= k <= self.hi or (self.pcs and k % 12 not in self.pcs):
                raise ValueError(f"key {k} at beat {float(at)} is not playable here")
        self.events.append((at, F(dur).limit_denominator(960), keys, vel))

    def yaml(self, clip_id: str, indent: str) -> str:
        lines = [f"{indent}- id: {clip_id}", f"{indent}  at: {{bar: 1, beat: 1}}", f"{indent}  events:"]
        for at, dur, pitches, vel in sorted(self.events, key=lambda e: (e[0], e[2])):
            pitch = pitches[0] if len(pitches) == 1 else "[" + ", ".join(str(p) for p in pitches) + "]"
            lines.append(f"{indent}    - [{frac(at)}, {frac(dur)}, {pitch}, {vel}]")
        return "\n".join(lines)


def T(n: int) -> F:
    return F((n - 1) * 4)


FORM = [("riff", 1, 9), ("verse", 9, 17), ("chorus", 17, 25), ("riff2", 25, 33), ("sky", 33, 41),
        ("chorus2", 41, 49), ("verse2", 49, 57), ("chorus3", 57, 65)]
END_BAR = 65
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}

RIFF_PROG = ["B", "B", "G#m", "E", "B", "B", "E", "F#"]
VERSE_PROG = ["B", "G#m", "E", "F#", "B", "G#m", "E", "F#"]
CHORUS_PROG = ["E", "F#", "G#m", "B", "E", "F#", "G#m", "F#"]
SKY_PROG = ["G#m", "E", "B", "F#"] * 2
PROG = RIFF_PROG + VERSE_PROG + CHORUS_PROG + RIFF_PROG + SKY_PROG + CHORUS_PROG + VERSE_PROG + CHORUS_PROG
assert len(PROG) == END_BAR - 1
CHORD = {"B": ["B", "D#", "F#"], "G#m": ["G#", "B", "D#"], "E": ["E", "G#", "B"], "F#": ["F#", "A#", "C#"]}


def power(chord: str) -> list[int]:
    """A power chord rooted between E2 and D#3 (the guitars' low string is E2)."""
    r = midi("E2") + (NOTE[CHORD[chord][0]] - 4) % 12
    return [r, r + 7, r + 12]


def triad(chord: str, low: str) -> list[int]:
    floor = midi(low)
    return sorted(floor + (NOTE[n] - floor) % 12 for n in CHORD[chord])


# ---- Tunes (beats in the bar, length, note) ------------------------------------------------------------
RIFF = [
    [(0, 0.5, "B4"), (0.5, 0.5, "C#5"), (1, 0.5, "D#5"), (1.5, 1, "F#5"), (2.5, 0.5, "D#5"), (3, 0.5, "C#5"),
     (3.5, 0.5, "B4")],
    [(0, 1, "G#4"), (1, 0.5, "F#4"), (1.5, 0.5, "G#4"), (2, 2, "B4")],
    [(0, 0.5, "B4"), (0.5, 0.5, "C#5"), (1, 0.5, "D#5"), (1.5, 1, "G#5"), (2.5, 0.5, "F#5"), (3, 0.5, "D#5"),
     (3.5, 0.5, "C#5")],
    [(0, 1.5, "B4"), (1.5, 0.5, "G#4"), (2, 0.5, "B4"), (2.5, 1.5, "C#5")],
    [(0, 0.5, "B4"), (0.5, 0.5, "C#5"), (1, 0.5, "D#5"), (1.5, 1, "F#5"), (2.5, 0.5, "D#5"), (3, 0.5, "C#5"),
     (3.5, 0.5, "B4")],
    [(0, 1, "G#4"), (1, 0.5, "F#4"), (1.5, 0.5, "G#4"), (2, 2, "B4")],
    [(0, 1, "G#5"), (1, 0.5, "F#5"), (1.5, 0.5, "C#5"), (2, 1, "B4"), (3, 1, "G#4")],
    [(0, 0.5, "F#4"), (0.5, 0.5, "G#4"), (1, 1.5, "C#5"), (2.5, 0.5, "D#5"), (3, 1, "F#5")],
]
VERSE = [
    [(0, 1.5, "F#3"), (1.5, 0.5, "B3"), (2, 1, "C#4"), (3, 1, "D#4")],
    [(0, 1.5, "D#4"), (1.5, 0.5, "C#4"), (2, 2, "B3")],
    [(0, 1, "G#3"), (1, 1, "B3"), (2, 1.5, "C#4"), (3.5, 0.5, "B3")],
    [(0, 2, "A#3"), (2, 1, "C#4"), (3, 1, "F#4")],
    [(0, 1.5, "F#4"), (1.5, 0.5, "D#4"), (2, 1, "C#4"), (3, 1, "B3")],
    [(0, 1, "D#4"), (1, 0.5, "C#4"), (1.5, 0.5, "B3"), (2, 2, "G#3")],
    [(0, 1, "E4"), (1, 1, "C#4"), (2, 1, "B3"), (3, 1, "G#3")],
    [(0, 1, "F#3"), (1, 1, "A#3"), (2, 2, "C#4")],
]
CHORUS = [
    [(0, 1, "B4"), (1, 0.5, "C#5"), (1.5, 0.5, "B4"), (2, 1, "G#4"), (3, 1, "B4")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "D#5"), (2, 2, "F#5")],
    [(0, 1, "G#5"), (1, 0.5, "F#5"), (1.5, 0.5, "D#5"), (2, 1, "B4"), (3, 1, "D#5")],
    [(0, 1, "D#5"), (1, 1, "B4"), (2, 2, "F#4")],
    [(0, 1, "B4"), (1, 0.5, "C#5"), (1.5, 0.5, "B4"), (2, 1, "G#4"), (3, 1, "B4")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "D#5"), (2, 1, "F#5"), (3, 1, "G#5")],
    [(0, 1.5, "B5"), (1.5, 0.5, "G#5"), (2, 1, "F#5"), (3, 1, "D#5")],
    [(0, 1.5, "C#5"), (1.5, 0.5, "D#5"), (2, 1, "C#5"), (3, 1, "F#4")],
]
SKY = [
    [(0, 3, "D#4"), (3, 1, "C#4")],
    [(0, 2, "B3"), (2, 2, "G#3")],
    [(0, 3, "F#4"), (3, 1, "D#4")],
    [(0, 4, "C#4")],
    [(0, 2, "G#4"), (2, 1, "F#4"), (3, 1, "D#4")],
    [(0, 2, "E4"), (2, 2, "C#4")],
    [(0, 2, "D#4"), (2, 2, "B3")],
    [(0, 4, "A#3")],
]

GUITAR_RANGE = (midi("E2"), midi("E6"))
rhythm_l = Clip(0.002, 4, *GUITAR_RANGE)
rhythm_r = Clip(0.002, 4, *GUITAR_RANGE)
lead = Clip(0.003, 3, *GUITAR_RANGE)
cello = Clip(0.004, 3, midi("C2"), midi("A5"))
zither = Clip(0.003, 4, midi("B2"), midi("C6"), ZITHER_SET)
zither_trem = Clip(0.004, 2, midi("B2"), midi("C6"), ZITHER_SET)
zither_gliss = Clip()
bass = Clip(0.002, 3, midi("B0"), midi("G3"))
kit = Clip(0.002, 4)


def play(tune, first_bar: int, clip: Clip, vel: int, shift: int = 0, legato=F(9, 10), only_strung=False):
    for k, bar in enumerate(tune):
        for pos, dur, name in bar:
            pitch = midi(name) + shift
            if only_strung and pitch % 12 not in ZITHER_SET:
                continue
            clip.note(T(first_bar + k) + F(pos).limit_denominator(12), F(dur).limit_denominator(12) * legato, pitch,
                      vel + (6 if pos == 0 else 0))


for first in (1, 25):
    play(RIFF, first, lead, 96)
    play(RIFF, first, zither, 92, only_strung=True)
for first in (9, 49):
    play(VERSE, first, cello, 96, legato=F(19, 20))
for first in (17, 41, 57):
    play(CHORUS, first, lead, 100)
    play(CHORUS, first, zither, 88, only_strung=True)
play(CHORUS, 41, cello, 90, -12, legato=F(19, 20))
play(SKY, 33, cello, 98, legato=F(39, 40))

# ---- The zither between the phrases: pentatonic runs on beats three and four -------------------------------
STRUNG = [p for p in range(midi("B2"), midi("C6") + 1) if p % 12 in ZITHER_SET]


def run(n: int, start: str, steps: int, up: bool, vel: int):
    """Sixteenths along the strings from start, on the last two beats of bar n."""
    i = STRUNG.index(midi(start))
    for k in range(steps):
        pitch = STRUNG[i + (k if up else -k)]
        zither.note(T(n) + 2 + F(k, 4), F(1, 3), pitch, vel - 3 * (k % 4))


def clear_of_cello(at, dur, pitches: list[int]) -> list[int]:
    """A zither chord without any tone a step or half step from a cello note sounding over it."""
    sounding = {m % 12 for t, d, ms, _ in cello.events if t < at + dur and at < t + d for m in ms}
    return [p for p in pitches if not any((p - m) % 12 in (1, 2, 10, 11) for m in sounding)]


# The verse: the zither answers the cello's long notes.
for first in (9, 49):
    for n in (first + 1, first + 3, first + 5, first + 7):
        run(n, "F#4" if PROG[n - 1] != "E" else "G#4", 8, True, 80)
# The second verse also has a counter-line: plucked fifths on the beat.
for n in range(49, 57):
    low = triad(PROG[n - 1], "B3")
    strung = [p for p in low if p % 12 in ZITHER_SET]
    for beat in (0, 1):
        kept = clear_of_cello(T(n) + beat, F(9, 10), strung[:2])
        if kept:
            zither.note(T(n) + beat, F(9, 10), kept, 70)
# The second riff: runs down after each two-bar phrase.
for n in (26, 28, 30):
    run(n, "B5", 8, False, 84)
# The glissandi: into the chorus and out of the sky.
for n in (16, 40, 56, 64):
    zither_gliss.note(T(n) + 2, F(2), 64, 82)

# ---- The sky: ringing chords, zither tremolo ------------------------------------------------------------
for n in range(33, 41):
    chord = PROG[n - 1]
    strung = [p for p in triad(chord, "F#4") + triad(chord, "B4") if p % 12 in ZITHER_SET]
    strung = sorted(set(strung))[:3]
    for half in (0, 2):  # half a bar at a time, so a cello passing note only thins the half it passes through
        kept = clear_of_cello(T(n) + half, F(2), strung)
        if kept:
            zither_trem.note(T(n) + half, F(2) - F(1, 16), kept, 74)

# ---- The band ---------------------------------------------------------------------------------------------
GALLOP = (F(0), F(1, 2), F(3, 4))


def rhythm(at, dur, notes, vel):
    for r in (rhythm_l, rhythm_r):
        r.note(at, dur, notes, vel)


def drums(n: int, style: str):
    t = T(n)
    if style == "sky":  # half time: kick on one, snare on three, toms between
        kit.note(t, F(1, 8), KICK, 110)
        kit.note(t + 2, F(1, 8), SNARE, 112)
        for pos, drum, vel in ((1, FLOOR, 92), (1.5, FLOOR, 80), (3, TOM3, 86), (3.5, TOM2, 80)):
            kit.note(t + F(pos), F(1, 8), drum, vel)
        for k in range(4):
            kit.note(t + k, F(1, 5), RIDE, 70)
        return
    loud = {"riff": 96, "verse": 88, "chorus": 102, "riff2": 98, "chorus2": 104, "verse2": 90, "chorus3": 102}[style]
    gallop_kick = style.startswith("chorus") or style.startswith("riff")
    for beat in range(4):
        if gallop_kick:
            for pos in GALLOP:
                kit.note(t + beat + pos, F(1, 8), KICK, loud + (10 if pos == 0 else 0))
        elif beat in (0, 2):
            kit.note(t + beat, F(1, 8), KICK, loud + 12)
            kit.note(t + beat + F(3, 2), F(1, 8), KICK, loud - 4)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 8), SNARE, loud + 16)
    cymbal = RIDE if style.startswith("chorus") else HAT
    for k in range(8):
        kit.note(t + F(k, 2), F(1, 8), cymbal, loud - (22 if k % 2 else 10))
    if style.startswith("verse"):
        # Hoofbeats on the floor tom under the cello.
        for beat in (0, 2):
            for pos in GALLOP:
                kit.note(t + beat + pos, F(1, 8), FLOOR, loud - 22 + (8 if pos == 0 else 0))


def fill(n: int):
    toms = [SNARE, SNARE, TOM1, TOM1, TOM2, TOM2, TOM3, FLOOR]
    for i in range(8):
        kit.note(T(n) + 2 + F(i, 4), F(1, 8), toms[i], 96 + 3 * i)


for n in range(1, END_BAR):
    section, t, chord = SECTION[n], T(n), PROG[n - 1]
    pc = power(chord)
    root = pc[0] - 12
    if section == "sky":
        rhythm(t, F(4) - F(1, 8), pc, 108)
        bass.note(t, F(2) - F(1, 8), root, 104)
        bass.note(t + 2, F(2) - F(1, 8), root, 96)
        drums(n, "sky")
        if n == 40:
            # The gallop comes back: palm-muted sixteenths and a snare build under the glissando.
            for k in range(8):
                rhythm(t + 2 + F(k, 4), F(1, 5), pc[:1], 84 + 3 * k)
                kit.note(t + 2 + F(k, 4), F(1, 8), SNARE, 70 + 6 * k)
        continue
    chorus = section.startswith("chorus")
    for beat in range(4):
        for pos in GALLOP:
            at = t + beat + pos
            if chorus and beat == 0 and pos == 0:
                rhythm(at, F(9, 10), pc, 116)  # the chorus rings its chord on the downbeat
            elif pos == 0:
                rhythm(at, F(2, 5), pc, 104 - (16 if section.startswith("verse") else 0) + rng.randint(-3, 3))
            else:
                rhythm(at, F(1, 5), pc[:1], 88 - (14 if section.startswith("verse") else 0) + rng.randint(0, 6))
            bass.note(at, F(2, 5) if pos == 0 else F(1, 5), root, 104 if pos == 0 else 90)
    drums(n, section)
    if any(n == a for _, a, _ in FORM) or (chorus and n % 2 == 1):
        kit.note(t, F(3, 5), CRASH, 116)
    if n % 8 == 0 and n != 40:
        fill(n)

for clip in (rhythm_l, rhythm_r, lead, cello, zither, zither_trem, zither_gliss, bass, kit):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events if t < T(END_BAR)]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def curve(points: dict[int, float]) -> str:
    body = ", ".join(f"{k}: {v}" for k, v in sorted(points.items()))
    return f"tuning_correction: {{mode: curve, interpolation: linear, max_abs_cents: 50, points: {{{body}}}}}, "


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


# The Dan Tranh samples carry the instrument's own tuning. Measured from the samples (2026-11-03): the Normal
# C#4 string (keys 61-62) is 40-48 cents sharp at every velocity, the C#3, D#3 and G#3 strings 18 sharp at the
# f layer, and three Tremolo strings are 20-38 cents off. Each map pins the keys round a bad string.
ZITHER_TUNING = {47: 0, 48: 0, 49: -15, 52: -15, 53: 0, 55: 0, 56: -18, 57: -18, 58: 0, 60: 0, 61: -42, 62: -42,
                 63: 0, 84: 0}
TREMOLO_TUNING = {47: 0, 52: 0, 53: 20, 55: 20, 56: -6, 57: -6, 58: 0, 60: 0, 61: 30, 62: 30, 63: -15, 64: -15,
                  65: 0, 79: 0, 80: -38, 81: -38, 82: 0}

# The guitar rig is The Iron Toccata's (dev/compose_iron_toccata.py, reviewed 9.7).
HIGH_GAIN = """        - processor: pedalboard
          effects:
            - {effect: gain, gain_db: %(pre)s}
            - {effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.62
          params: {fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.66
          params: {P6v: 0.82, Middle: 0.56, Bass: 0.56, Treble: 0.6, WET_DRY: 66.0, GAIN: -1.0}"""

RHYTHM_TAIL = """        - {{processor: highpass, cutoff_hz: 85}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 330, q: 1.0, db: -2.5}}
            - {{type: peak, hz: 1500, q: 0.9, db: 1.5}}
            - {{type: peak, hz: 3400, q: 1.2, db: -3.0}}
            - {{type: peak, hz: 4900, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 6800}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 2.5, attack_ms: 6.0, release_ms: 80.0}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

LEAD_TAIL = """        - {{processor: highpass, cutoff_hz: 120}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 700, q: 0.8, db: 1.5}}
            - {{type: peak, hz: 3000, q: 0.8, db: -3.5}}
            - {{type: peak, hz: 4130, q: 3.0, db: -3.0}}
            - {{type: peak, hz: 4920, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5600}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 7.0, release_ms: 90.0}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 312, feedback: 0.2, mix: 0.14}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

GUITAR = "instrument_backend: {kind: sfz, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
#: Group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"rhythm": 0.0, "lead": 2.0, "cello": 11.0, "zither": 12.0, "bass": -2.0, "drums": -2.0}
ENERGY = {"riff": 0.85, "verse": 0.75, "chorus": 0.9, "riff2": 0.85, "sky": 0.6, "chorus2": 0.95, "verse2": 0.75,
          "chorus3": 0.9}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.85, loopable: true, role: '{name}'}}"
    for name, a, b in FORM)

score = f"""schema: ambition.musicir.v3
id: history_east_asia_yellow_earth
title: Yellow Earth, Long Sky
description: >-
  The History dimension's East Asia and steppe floor, from the Mammoth Steppe
  and the Yellow River to the Silk Road and the Mongol steppe: steppe rock at
  a gallop. High-gain rhythm guitars in the horse's gait, a galloping bass
  and kick, a solo cello in the horsehead fiddle's register with the tune, a
  lead guitar on the chorus, and the Dan Tranh zither doubling the riffs and
  running between the phrases. B major pentatonic, 144 BPM. Generated by
  dev/compose_history_east_asia_yellow_earth.py: edit that, not this file.
notes:
  - 'Jon, 2026-11-03: "I also think we will want new music for different locations in the history dimension." This cue plays on the East Asia and steppe floor.'
  - 'Form: riff 1-8, verse 9-16, chorus 17-24, riff2 25-32, sky 33-40 (half time), chorus2 41-48, verse2 49-56, chorus3 57-64; bar 64 lands on the riff as bar 24 does.'
  - 'The Dan Tranh is sampled in its own B pentatonic tuning; the zither parts only use its strung notes, and the composer refuses any other.'
  - 'Every melody is original. The guitar rig is The Iron Toccata''s. The first version (slow G# minor with an ocarina) is scores/archive/history_east_asia_yellow_earth_v1.music.yaml.'
seed: 1206
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: B major
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: rhythm_l, group: rhythm_l, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: rhythm_r, group: rhythm_r, program: distortion_guitar, volume: 110, pan: 64, expression: 112, {GUITAR}}}
  - {{name: lead, group: lead, program: distortion_guitar, volume: 104, pan: 64, expression: 112, {GUITAR}}}
  - {{name: cello, group: cello, program: cello, volume: 108, pan: 58, expression: 110, instrument_backend: {{kind: sfz, optional: false, library_ref: strings.cello}}}}
  - {{name: zither, group: zither, program: koto, volume: 106, pan: 74, expression: 110, {curve(ZITHER_TUNING)}{vcsl("Chordophones/Zithers/Dan Tranh - Normal")}}}
  - {{name: zither_trem, group: zither, program: koto, volume: 100, pan: 74, expression: 104, {curve(TREMOLO_TUNING)}{vcsl("Chordophones/Zithers/Dan Tranh - Tremolo")}}}
  - {{name: zither_gliss, group: zither, program: koto, volume: 100, pan: 74, expression: 104, {vcsl("Chordophones/Zithers/Dan Tranh - Gliss")}}}
  - {{name: bass, group: bass, program: picked_bass, volume: 116, pan: 64, expression: 116, mix_gain_db: 6.0, instrument_backend: {{kind: sfz, library_ref: bass.growly}}}}
  - {{name: kit, group: drums, volume: 124, pan: 64, expression: 120, is_drum: true, mix_gain_db: 1.0, instrument_backend: {{kind: sfz, library_ref: drums.muldjord}}}}
parts:
{part("rhythm_l_part", "rhythm_l", rhythm_l)}
{part("rhythm_r_part", "rhythm_r", rhythm_r)}
{part("lead_part", "lead", lead)}
{part("cello_part", "cello", cello)}
{part("zither_part", "zither", zither)}
{part("zither_trem_part", "zither_trem", zither_trem)}
{part("zither_gliss_part", "zither_gliss", zither_gliss)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
processing:
  groups:
    rhythm_l:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(gain=GAIN["rhythm"], pos=-0.85)}
    rhythm_r:
      chain:
{HIGH_GAIN % {"pre": "14.0"}}
{RHYTHM_TAIL.format(gain=GAIN["rhythm"], pos=0.85)}
    lead:
      chain:
{HIGH_GAIN % {"pre": "12.0"}}
{LEAD_TAIL.format(gain=GAIN["lead"], pos=-0.15)}
    cello:
      chain:
        - {{processor: highpass, cutoff_hz: 60}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 900, q: 0.9, db: 2.0}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.0, attack_ms: 12.0, release_ms: 120.0}}
        - {{processor: reverb, wet: 0.16, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {GAIN["cello"]}}}
    zither:
      chain:
        - {{processor: highpass, cutoff_hz: 150}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.5, attack_ms: 3.0, release_ms: 80.0}}
        - {{processor: reverb, wet: 0.18, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {GAIN["zither"]}}}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 32}}
        - processor: pedalboard
          effects:
            - {{effect: distortion, drive_db: 4.0}}
        - processor: parametric_eq
          bands:
            - {{type: low_shelf, hz: 80, q: 0.8, db: 2.0}}
            - {{type: peak, hz: 250, q: 0.9, db: -1.5}}
            - {{type: peak, hz: 900, q: 1.0, db: 1.0}}
        - {{processor: lowpass, cutoff_hz: 3200}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 15.0, release_ms: 110.0, makeup_db: 2.0}}
        - {{processor: gain, gain_db: {GAIN["bass"]}}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 70, q: 1.0, db: 2.0}}
            - {{type: peak, hz: 400, q: 1.0, db: -2.0}}
            - {{type: peak, hz: 3500, q: 1.0, db: 1.5}}
        - {{processor: lowpass, cutoff_hz: 12500}}
        - {{processor: compressor, threshold_db: -16.0, ratio: 2.4, attack_ms: 12.0, release_ms: 80.0, makeup_db: 1.5}}
        - {{processor: gain, gain_db: {GAIN["drums"]}}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 34}}
      - processor: parametric_eq
        bands:
          - {{type: peak, hz: 380, q: 0.8, db: -1.5}}
      - {{processor: compressor, threshold_db: -17.0, ratio: 3.0, attack_ms: 10.0, release_ms: 90.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: reverb, wet: 0.04, decay_seconds: 1.3}}
      - {{processor: stereo_width, amount: 0.06}}
      - {{processor: limiter, target_peak_db: -5.0, drive: 0.92, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    band: [rhythm_l, rhythm_r, bass, drums]
    tune: [lead, cello, zither]
  sections:
    - {{id: song, form: [{", ".join(n for n, _, _ in FORM)}], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
