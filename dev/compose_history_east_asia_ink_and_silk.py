"""Ink and Silk: the courts of East Asia in the History dimension (Song
Hangzhou, Joseon Hanyang, Heian-kyō). Writes its MusicIR v3 score:

    python3 dev/compose_history_east_asia_ink_and_silk.py scores/active/history_east_asia_ink_and_silk.music.yaml

The three courts had their own music: the zithers (guzheng, gayageum,
koto), the bells and the clapper that opens Korean court music. This cue
takes their manner, not their notes, and walks it at a stroll: a plucked
zither that bends into its notes and breaks open chords in eighths on its
low strings, a clean guitar on the long tune, a light kit and a bass, a
bell and a big drum at the head of each phrase and a woodblock clapper at
the seams. The zither is a Vietnamese dan tranh, a cousin of all three;
the scale is the five notes G A C D E, and the chords are voiced inside it.
Every melody is original.

104 BPM, 4/4. Form, 40 bars, about 1:32. The whole file loops; the clapper
at the end of bar 40 hands to bar 1:
  ink      1-8    the zither tune over the groove; the bass from bar 5
  silk     9-24   the guitar's tune, the zither answering its long notes
  lantern  25-32  the zither takes the tune, the guitar answers, the ride
  close    33-40  the ink tune, the guitar an octave under the zither
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 104
OUT = Path(sys.argv[1])
rng = random.Random(1446)  # the year of the Hunminjeongeum

NOTE = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
#: VCSL Bass Drum 1: 60. VCSL Woodblock: 60 the high block, 62 the low.
DRUM = 60
BLOCK_HI, BLOCK_LO = 60, 62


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


zither = Clip(0.004, 4)     # the tune and its ornaments
harp = Clip(0.003, 3)       # the zither's low strings: the eighth-note ostinato
lead = Clip(0.004, 3)       # the clean guitar: the silk tune
bass = Clip(0.002, 3)
kit = Clip(0.002, 4)
bells = Clip(0.0, 2)
drum = Clip(0.004, 3)
block = Clip(0.0, 2)

END_BAR = 41
FORM = [("ink", 1, 9), ("silk", 9, 25), ("lantern", 25, 33), ("close", 33, 41)]
SECTION = {n: name for name, a, b in FORM for n in range(a, b)}
#: The scale, for the grace notes: the note a step below each note.
SCALE = ["G", "A", "C", "D", "E"]
#: The Muldjord kit's own keymap.
KICK, STICK, SNARE, HAT, OPEN_HAT, CRASH, RIDE = 36, 37, 38, 42, 46, 49, 51


def below(name: str) -> str:
    """The scale note a step under `name`: the zither bends up from it."""
    pitch, octave = name[:-1], int(name[-1])
    i = SCALE.index(pitch)
    return f"{SCALE[i - 1]}{octave - (1 if i == 0 else 0)}"


def pluck(clip: Clip, at, length, name: str, vel: int, *, bend: bool = False):
    """One zither note; with `bend`, a quick grace note a step under it first,
    as a player presses the string to slide into the note."""
    if bend:
        clip.note(at - F(1, 8), F(1, 8), below(name), vel - 18)
    clip.note(at, length, name, vel)


# ---- The tunes: (beat in the bar, length in beats, note, bend) -------------------------------
#: The zither's eight bars, at the start and again at the close.
INK = [
    [(0, 2, "D5", False), (2, 1, "E5", True), (3, 1, "D5", False)],
    [(0, 3, "A4", True), (3, 1, "C5", False)],
    [(0, 1, "D5", False), (1, 1, "C5", False), (2, 2, "A4", False)],
    [(0, 4, "G4", True)],
    [(0, 2, "E5", True), (2, 1, "G5", False), (3, 1, "E5", False)],
    [(0, 2, "D5", False), (2, 2, "C5", True)],
    [(0, 1, "A4", False), (1, 1, "C5", False), (2, 1, "A4", False), (3, 1, "G4", False)],
    [(0, 4, "D4", True)],
]
#: The silk tune, sixteen bars, now the guitar's: long tones, few of them.
SILK = [
    [(0, 4, "G4")], [(0, 2, "A4"), (2, 2, "C5")], [(0, 4, "D5")], [(0, 3, "C5"), (3, 1, "A4")],
    [(0, 4, "G4")], [(0, 2, "E4"), (2, 2, "G4")], [(0, 4, "A4")], [(0, 4, "A4")],
    [(0, 2, "C5"), (2, 2, "D5")], [(0, 4, "E5")], [(0, 2, "G5"), (2, 2, "E5")], [(0, 4, "D5")],
    [(0, 3, "C5"), (3, 1, "D5")], [(0, 2, "A4"), (2, 2, "G4")], [(0, 4, "E4")], [(0, 4, "G4")],
]
#: The zither's tune in the lantern section, eight bars, quicker.
LANTERN = [
    [(0, 1, "G5", True), (1, 1, "E5", False), (2, 1, "D5", False), (3, 1, "E5", False)],
    [(0, 2, "G5", False), (2, 2, "A5", True)],
    [(0, 1, "G5", False), (1, 1, "E5", False), (2, 2, "D5", True)],
    [(0, 3, "C5", False), (3, 1, "D5", False)],
    [(0, 1, "E5", True), (1, 1, "D5", False), (2, 1, "C5", False), (3, 1, "A4", False)],
    [(0, 2, "C5", True), (2, 2, "D5", False)],
    [(0, 1, "E5", False), (1, 1, "D5", False), (2, 1, "C5", False), (3, 1, "A4", False)],
    [(0, 4, "G4", True)],
]
#: The guitar's answers in the lantern section: one long note in each even bar.
ANSWER = {26: "D5", 28: "G4", 30: "A4", 32: "D4"}

# ---- The chords: each bar's, read from its tune --------------------------------------------------
INK_CHORDS = ["G", "Am", "D", "G", "Em", "C", "Am", "D"]
SILK_CHORDS = ["G", "Am", "D", "C", "G", "Em", "Am", "D", "C", "Em", "C", "D", "Am", "C", "Em", "G"]
LANTERN_CHORDS = ["Em", "C", "G", "C", "Am", "D", "Am", "G"]
PROG = INK_CHORDS + SILK_CHORDS + LANTERN_CHORDS + INK_CHORDS
assert len(PROG) == END_BAR - 1
#: Open pentatonic voicings: no B and no F#, so every chord stays inside G A C D E.
VOICING = {"G": ["G", "D", "A"], "Am": ["A", "E", "C"], "C": ["C", "G", "D"], "D": ["D", "A", "E"],
           "Em": ["E", "G", "D"]}


def low(name: str, floor: str) -> int:
    """The first `name` at or above `floor`."""
    base = midi(floor)
    return next(p for p in range(base, base + 12) if p % 12 == NOTE[name])


# The zither: the ink tune to open and close, the lantern tune between.
for k, bar in enumerate(INK):
    for beat, length, name, bend in bar:
        pluck(zither, T(1 + k) + beat, F(length) * F(9, 10), name, 82, bend=bend)
        pluck(zither, T(33 + k) + beat, F(length) * F(9, 10), name, 86, bend=bend)
for k, bar in enumerate(LANTERN):
    for beat, length, name, bend in bar:
        pluck(zither, T(25 + k) + beat, F(length) * F(9, 10), name, 86, bend=bend)
# The guitar: the silk tune, its answers under the lantern, and the ink tune an octave under the close.
for k, bar in enumerate(SILK):
    for beat, length, name in bar:
        lead.note(T(9 + k) + beat, F(length) * F(19, 20), name, 88 + (6 if beat == 0 else 0))
for n, name in ANSWER.items():
    lead.note(T(n), F(4) * F(19, 20), name, 80)
for k, bar in enumerate(INK):
    for beat, length, name, bend in bar:
        lead.note(T(33 + k) + beat, F(length) * F(9, 10), midi(name) - 12, 68)


def clear(pitch: int, at, dur, clips=(zither, lead)) -> bool:
    """True when no tune note sounding with `pitch` is a step or half step from it."""
    return not any((pitch - q) % 12 in (1, 2, 10, 11) for clip in clips for t, d, ps, _ in clip.events
                   if t < at + dur and at < t + d for q in ps)


# Where the silk tune holds a whole bar, the zither answers in the last two beats.
for k, bar in enumerate(SILK):
    if len(bar) == 1:
        n = 9 + k
        tones = [p for p in sorted(low(v, "G4") for v in VOICING[PROG[n - 1]]) if clear(p, T(n) + 2, F(2), (lead,))]
        tones += [p + 12 for p in tones if p + 12 <= midi("A5")]
        for j, pitch in enumerate([tones[-1], tones[-2], tones[0], tones[-2]] if len(tones) > 1 else tones * 4):
            zither.note(T(n) + 2 + F(j, 2), F(2, 5), pitch, 70 + (8 if j == 0 else 0))

# ---- The band -------------------------------------------------------------------------------------
#: A bell and the big drum at the head of each phrase of eight bars.
for n, name in ((1, "G4"), (9, "D5"), (17, "G4"), (25, "G4"), (33, "G4")):
    bells.note(T(n), F(4), name, 62)
    drum.note(T(n), F(1), DRUM, 84)
for n in range(1, END_BAR):
    t, chord, section = T(n), PROG[n - 1], SECTION[n]
    nxt = PROG[n] if n < END_BAR - 1 else PROG[0]
    # The ostinato: the voicing broken in eighths on the zither's low strings (its lowest sample is B2).
    r, fifth, colour = low(VOICING[chord][0], "C3"), low(VOICING[chord][1], "C3"), low(VOICING[chord][2], "C3")
    if fifth < r:
        fifth += 12
    while colour < fifth:
        colour += 12
    for i, pitch in enumerate([r, fifth, colour, fifth, r + 12, fifth, colour, fifth]):
        at = t + F(i, 2)
        options = [p for p in (pitch, fifth, r, r + 12, colour) if clear(p, at, F(3, 5), (zither, lead, bells))]
        if options:
            harp.note(at, F(3, 5), options[0], 58 + (10 if i in (0, 3, 6) else 0))
    # The bass: root on one, the and of two, and the fifth on four; a step into a new chord.
    b = low(VOICING[chord][0], "E1")
    if b < midi("G1"):
        b += 12
    if section != "ink" or n >= 5:
        bass.note(t, F(5, 4), b, 98)
        bass.note(t + F(3, 2), F(3, 4), b, 86)
        bass.note(t + F(5, 2), F(1, 2), b + 7 if b + 7 <= midi("D3") else b - 5, 82)
        target = low(VOICING[nxt][0], "E1") + (12 if low(VOICING[nxt][0], "E1") < midi("G1") else 0)
        near = [p for p in (target - 2, target + 2) if p % 12 in {NOTE[v] for v in VOICING[chord]}]
        bass.note(t + F(7, 2), F(2, 5), near[0] if near and nxt != chord else b + 12 if b + 12 <= midi("D3") else b, 84)
    # The kit: cross-stick in the ink, the snare elsewhere; kick on one, the and of two, and three's and.
    back = STICK if section == "ink" else SNARE
    for at, vel in ((0, 104), (F(3, 2), 92), (F(5, 2), 88 if n % 2 == 0 else 0)):
        if vel:
            kit.note(t + at, F(1, 2), KICK, vel)
    for beat in (1, 3):
        kit.note(t + beat, F(1, 2), back, 96 if back == SNARE else 84)
    cymbal = RIDE if section == "lantern" else HAT
    for i in range(8):
        if n % 4 == 0 and i == 7 and cymbal == HAT:
            kit.note(t + F(i, 2), F(1, 2), OPEN_HAT, 70)
        else:
            kit.note(t + F(i, 2), F(1, 4), cymbal, 76 if i % 2 == 0 else 56)
    if n in (9, 25, 33):
        kit.note(t, F(2), CRASH, 98)

# ---- The bells, the drum and the clapper ---------------------------------------------------------
for n in range(1, END_BAR):
    if SECTION[n] == "lantern":
        drum.note(T(n) + 2, F(1, 2), DRUM, 62)
# The clapper: one sharp stroke at each seam, as the bak opens and closes a Korean court piece.
for n in (8, 24, 32, 40):
    block.note(T(n) + 3, F(1, 2), BLOCK_LO, 80)
    block.note(T(n) + F(7, 2), F(1, 2), BLOCK_HI, 70)

for clip in (zither, harp, lead, bass, kit, bells, drum, block):
    clip.events = [(t, min(d, T(END_BAR) - t), ps, v) for t, d, ps, v in clip.events]


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


def vcsl(path: str) -> str:
    return f"instrument_backend: {{kind: sfz, sfz_glob: '**/VCSL-1.2.2-RC/{path}.sfz', settings: {{fold_to_range: false}}}}"


SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
BABY_BLUE = "instrument_backend: {kind: sfz, sfz_glob: '**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz'}"
#: group gains in dB, set from the section levels that dev/measure_stems.py reads.
GAIN = {"zither": 12.0, "harp": 11.0, "lead": 6.0, "bass": -5.0, "kit": -2.0, "bells": 6.0, "drums": 0.0}
STRUCK = "Idiophones/Struck Idiophones"
ZITHER = "Chordophones/Zithers/Dan Tranh - Normal"


def curve(points: dict[int, float]) -> str:
    body = ", ".join(f"{k}: {v}" for k, v in sorted(points.items()))
    return f"tuning_correction: {{mode: curve, interpolation: linear, max_abs_cents: 50, points: {{{body}}}}}, "


#: The Dan Tranh samples carry the instrument's own tuning. Measured with
#: `cue tuning_audit` on the notes this cue plays (2026-11-04): D3 +16, A3 +7,
#: D4 +39 and E4 +10 cents sharp, G4 11 flat at a soft touch; the others
#: within 5. Each bad key is pinned between keys at 0, so the correction does
#: not spread to its neighbours.
ZITHER_TUNING = {47: 0, 49: 0, 50: -16, 51: 0, 56: 0, 57: -7, 58: 0, 61: 0, 62: -39, 63: 0, 64: -10, 65: 0, 66: 0,
                 67: 8, 68: 0, 84: 0}
ENERGY = {"ink": 0.6, "silk": 0.7, "lantern": 0.85, "close": 0.75}
ROLE = {"ink": "the zither tune over the groove", "silk": "the guitar tune, the zither answering",
        "lantern": "the zither tune, the guitar answers", "close": "the ink tune, zither and guitar"}
form = "\n".join(
    f"  - {{id: {name}, from: {{bar: {a}, beat: 1}}, to: {{bar: {b}, beat: 1}}, energy: {ENERGY[name]}, density: 0.6, loopable: true, role: '{ROLE[name]}'}}"
    for name, a, b in FORM)
score = f"""schema: ambition.musicir.v3
id: history_east_asia_ink_and_silk
title: Ink and Silk
description: >-
  The courts of East Asia in the History dimension: Song Hangzhou, Joseon
  Hanyang and Heian-kyō, walked at a stroll. A plucked zither that bends
  into its notes, a clean guitar on the long tune, a light kit and a bass,
  a bell and a big drum at the head of each phrase and a woodblock clapper
  at the seams. The five notes G A C D E, 104 BPM. Generated by
  dev/compose_history_east_asia_ink_and_silk.py: edit that, not this file.
notes:
  - 'Form: ink 1-8, silk 9-24, lantern 25-32, close 33-40; the clapper of bar 40 hands to bar 1.'
  - 'Every melody here is original. The zither is a dan tranh, a cousin of the guzheng, gayageum and koto.'
  - 'Layered for a room: bed (harp, bass, kit, drums), tune (zither, lead), colour (bells).'
seed: 1446
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: G major pentatonic
end: {{bar: {END_BAR}, beat: 1}}
form:
{form}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(PROG)}]
instruments:
  - {{name: zither, group: zither, program: koto, volume: 108, pan: 50, expression: 110, {curve(ZITHER_TUNING)}{vcsl(ZITHER)}}}
  - {{name: harp, group: harp, program: koto, volume: 100, pan: 82, expression: 102, {curve(ZITHER_TUNING)}{vcsl(ZITHER)}}}
  - {{name: lead, group: lead, program: clean_guitar, volume: 104, pan: 58, expression: 112, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 114, {BABY_BLUE}}}
  - {{name: kit, group: kit, is_drum: true, volume: 108, pan: 64, expression: 108, instrument_backend: {{kind: sfz, library_ref: drums.muldjord}}}}
  - {{name: bells, group: bells, program: tubular_bells, volume: 96, pan: 70, expression: 100, {vcsl(STRUCK + "/Tubular Bells 1")}}}
  - {{name: drum, group: drums, is_drum: true, volume: 104, pan: 60, expression: 104, {vcsl("Membranophones/Struck Membranophones/Bass Drum 1")}}}
  - {{name: block, group: drums, is_drum: true, volume: 96, pan: 70, expression: 100, {vcsl(STRUCK + "/Woodblock")}}}
parts:
{part("zither_part", "zither", zither)}
{part("harp_part", "harp", harp)}
{part("lead_part", "lead", lead)}
{part("bass_part", "bass", bass)}
{part("kit_part", "kit", kit)}
{part("bells_part", "bells", bells)}
{part("drum_part", "drum", drum)}
{part("block_part", "block", block)}
processing:
  groups:
    zither:
      chain:
        - {{processor: highpass, cutoff_hz: 150}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 3600, q: 0.8, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: reverb, wet: 0.22, decay_seconds: 2.2}}
        - {{processor: gain, gain_db: {GAIN["zither"]}}}
    harp:
      chain:
        - {{processor: highpass, cutoff_hz: 90}}
        - {{processor: lowpass, cutoff_hz: 5000}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 2.0}}
        - {{processor: gain, gain_db: {GAIN["harp"]}}}
    lead:
      chain:
        - {{processor: highpass, cutoff_hz: 150}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.34, Tone: 0.58, Volume: 0.5}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2800, q: 0.8, db: -2.5}}
        - {{processor: lowpass, cutoff_hz: 5500}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 6.0, release_ms: 100.0, makeup_db: 2.0}}
        - processor: pedalboard
          effects:
            - {{effect: chorus, rate_hz: 0.8, depth: 0.15, mix: 0.2}}
            - {{effect: delay, delay_ms: 433, feedback: 0.22, mix: 0.14}}
        - {{processor: reverb, wet: 0.16, decay_seconds: 1.8}}
        - {{processor: gain, gain_db: {GAIN["lead"]}}}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 35}}
        - {{processor: lowpass, cutoff_hz: 3500}}
        - {{processor: reverb, wet: 0.05, decay_seconds: 1.0}}
        - {{processor: gain, gain_db: {GAIN["bass"]}}}
    kit:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - {{processor: lowpass, cutoff_hz: 10000}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["kit"]}}}
    bells:
      chain:
        - {{processor: highpass, cutoff_hz: 120}}
        - {{processor: reverb, wet: 0.36, decay_seconds: 3.6}}
        - {{processor: gain, gain_db: {GAIN["bells"]}}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 35}}
        - {{processor: reverb, wet: 0.22, decay_seconds: 2.2}}
        - {{processor: gain, gain_db: {GAIN["drums"]}}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -18.0, ratio: 2.2, attack_ms: 15.0, release_ms: 140.0, makeup_db: 1.0, knee_db: 6.0}}
      - {{processor: stereo_width, amount: 0.14}}
      - {{processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [harp, bass, kit, drums]
    tune: [zither, lead]
    colour: [bells]
  sections:
    - {{id: song, form: [ink, silk, lantern, close], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, about {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
