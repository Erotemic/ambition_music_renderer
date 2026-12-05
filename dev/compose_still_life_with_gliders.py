"""Still Life With Gliders: the Life field of the Automaton dimension. Math
rock in A Dorian. Writes its MusicIR v3 score:

    python3 dev/compose_still_life_with_gliders.py scores/active/still_life_with_gliders.music.yaml

Jon, 2026-12-04, after raising Glider Gun to 9.5: "That and busy beaver are
really good automaton dimension songs, and we need to build more songs for
the automaton dimension with these sort of vibes." What the two share: a
driving tempo, a groove that repeats like a machine, a hook, and music the
rule itself writes. This is the field's song, where the spaceships fly.

The field writes the riff. Conway's Life (B3/S23) on a torus eight cells
high and sixteen wide, with three gliders set off five columns apart:

    .x...........x..
    ..x..x........x.    (and so on: each glider a row lower than the last)
    xxx...x.........

Every live cell stays a glider, nothing collides, and the field comes back
to its start after exactly 64 generations (each glider has gone round the
torus once). One generation is one bar of sixteenths: a column is a
sixteenth, a row is a note. The clean guitar plays the live cells. The
three gliders land in groups of three sixteenths, five apart, so the riff
is in fives against the four of the drums, and as the gliders travel the
groups slide one sixteenth later every four bars and a note higher every
four. The loop is those 64 bars, so it joins because the field does.

The rows are the current chord's tones, stacked from A3 up: a cell is
always a chord tone, whatever the chord.

The hook (original): a rest, a rising arpeggio that turns back a step, and
a leap; the fourth bar is the hook holding still. The kick follows the
gliders (the first column of each group), the snare keeps the four.

Form, 4/4 at 144 BPM (A Dorian: A B C D E F# G; E7 borrows G#):
  intro       1-4    the field alone: generations 60-63, as the loop's end.
  field       5-20   the riff; bass and drums lock to the gliders. (loop start)
  hook        21-36  the hook on the lead, then with the twin under it.
  still life  37-52  half time; String Cyborgs take the field an octave up;
                     the lead reads the field's top cells as a melody.
  rerun       53-68  the hook again, all in; E7 back to Am7 and bar 5.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

BPM = 144
OUT = Path(sys.argv[1])
rng = random.Random(3023)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def midi(name: str) -> int:
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


#: Jon hears high lead guitar as piercing: no lead note above A5.
TOP = midi("A5")

CHORD_PCS = {
    "Am7": [9, 0, 4, 7], "D9": [2, 6, 9, 0, 4], "Cmaj7": [0, 4, 7, 2], "Bm7": [11, 2, 6, 9],
    "Em7": [4, 7, 11, 2], "G6": [7, 11, 2, 4], "E7": [4, 8, 11, 2],
}
#: Cmaj7 is stacked as C E G D: its B would sit a half step under the next
#: row's C, and two live rows side by side would grind.
#: Each chord's root in the bass's octave (E1 to D2).
ROOTS = {"Am7": "A1", "D9": "D2", "Cmaj7": "C2", "Bm7": "B1", "Em7": "E1", "G6": "G1", "E7": "E1"}


def frac(beats) -> str:
    """Beats as a fraction of a whole note on whole ticks of ppq 960."""
    ticks = round(F(beats) * 960)
    value = F(ticks, 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, jitter_ms: float = 0.0, vel_jitter: int = 0):
        self.events: list[tuple] = []
        self.jitter = jitter_ms / 1000.0 * BPM / 60.0
        self.vel_jitter = vel_jitter

    def note(self, at, dur, pitches, vel):
        at = F(at).limit_denominator(960)
        if self.jitter and at > 0:
            at += F(rng.uniform(-self.jitter, self.jitter)).limit_denominator(960)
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


def bar(n: int) -> float:
    return (n - 1) * 4.0


field_gtr = Clip(jitter_ms=3, vel_jitter=4)
lead = Clip(jitter_ms=2, vel_jitter=3)
twin = Clip(jitter_ms=3, vel_jitter=3)
bass = Clip(jitter_ms=3, vel_jitter=3)
cyborg = Clip(jitter_ms=1, vel_jitter=3)
kit = Clip(jitter_ms=2, vel_jitter=4)
hats = Clip(jitter_ms=2, vel_jitter=6)

# ---- The field ---------------------------------------------------------------------------
ROWS, COLS = 8, 16


def life(grid: list[list[int]]) -> list[list[int]]:
    out = [[0] * COLS for _ in range(ROWS)]
    for r in range(ROWS):
        for c in range(COLS):
            k = sum(grid[(r + dr) % ROWS][(c + dc) % COLS] for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc)
            out[r][c] = 1 if k == 3 or (k == 2 and grid[r][c]) else 0
    return out


def seed() -> list[list[int]]:
    grid = [[0] * COLS for _ in range(ROWS)]
    for r0, c0 in ((0, 0), (2, 5), (4, 10)):
        for dr, dc in ((0, 1), (1, 2), (2, 0), (2, 1), (2, 2)):
            grid[(r0 + dr) % ROWS][(c0 + dc) % COLS] = 1
    return grid


GENS = [seed()]
for _ in range(63):
    GENS.append(life(GENS[-1]))
assert life(GENS[-1]) == GENS[0], "three gliders on the 8x16 torus come home in 64 generations"
assert all(sum(map(sum, g)) == 15 for g in GENS), "nothing collides: fifteen cells every generation"


def stack(chord: str, low: str = "A3", count: int = ROWS) -> list[int]:
    """The chord's tones from `low` up: row r of the field sounds stack[r]."""
    pcs, out, p = CHORD_PCS[chord], [], midi(low)
    while len(out) < count:
        if p % 12 in pcs:
            out.append(p)
        p += 1
    return out


def columns(gen: int) -> list[list[int]]:
    """Each column's live rows, lowest row first; rows count up the stack (the
    gliders move to higher rows, so they climb)."""
    g = GENS[gen % 64]
    return [[r for r in range(ROWS) if g[r][c]] for c in range(COLS)]


def group_starts(gen: int) -> list[int]:
    """The first column of each glider's group of three (a live column after a dead one)."""
    cols = columns(gen)
    return [c for c in range(COLS) if cols[c] and not cols[c - 1]]


def play_field(clip: Clip, n: int, gen: int, chord: str, vel: int, low="A3", octave=0, ring=0.45):
    tones = stack(chord, low)
    starts = set(group_starts(gen))
    for c, rows in enumerate(columns(gen)):
        if rows:
            accent = 10 if c in starts else 0
            clip.note(bar(n) + 0.25 * c, ring, [tones[r] + 12 * octave for r in rows], vel + accent)


harmony: dict[int, str] = {}

# ---- Drums (GM keys of the Naked kit) ------------------------------------------------------
KICK, SNARE, XSTICK, HAT, OPEN_HAT, HI_TOM, MID_TOM, FLOOR_TOM, CRASH, RIDE = 36, 38, 37, 42, 46, 50, 47, 41, 49, 51


def drums(n: int, gen: int, style: str, crash=False):
    t = bar(n)
    starts = group_starts(gen)
    if style == "groove":  # kick on each glider's group, snare on 2 and 4, eighth hats
        for c in starts:
            kit.note(t + 0.25 * c, 0.1, KICK, 104 if c < 4 else 94)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 112)
        for i in range(8):
            hats.note(t + 0.5 * i, 0.08, HAT, 64 if i % 2 == 0 else 46)
    elif style == "drive":  # the rerun: kick on the groups and the downbeat, open hats on the offbeats
        kit.note(t, 0.1, KICK, 108)
        for c in starts:
            if c:
                kit.note(t + 0.25 * c, 0.1, KICK, 100)
        for beat in (1, 3):
            kit.note(t + beat, 0.12, SNARE, 118)
        for i in range(8):
            hats.note(t + 0.5 * i, 0.12 if i % 2 else 0.08, OPEN_HAT if i % 2 else HAT, 56 if i % 2 else 66)
    elif style == "half":  # still life: half time on the ride
        kit.note(t, 0.1, KICK, 98)
        kit.note(t + 2, 0.12, SNARE, 108)
        if starts:
            kit.note(t + 0.25 * starts[-1], 0.1, KICK, 84)
        for i in range(4):
            kit.note(t + i, 0.2, RIDE, 70 if i % 2 == 0 else 56)
    elif style == "tick":  # the intro: a closed hat ticking, the cross-stick on the groups
        for i in range(8):
            hats.note(t + 0.5 * i, 0.06, HAT, 54 if i % 2 == 0 else 38)
        for c in starts:
            kit.note(t + 0.25 * c, 0.08, XSTICK, 70)
    if crash:
        kit.note(t, 0.6, CRASH, 106)
        kit.note(t, 0.1, KICK, 110)


def fill(n: int, start=3.0):
    t = bar(n)
    toms = [SNARE, SNARE, HI_TOM, HI_TOM, MID_TOM, MID_TOM, FLOOR_TOM, FLOOR_TOM]
    count = int((4 - start) / 0.25)
    for i in range(count):
        kit.note(t + start + 0.25 * i, 0.1, toms[min(7, i * 8 // count)], 90 + 3 * i)


# ---- Bass: the root on each glider's group, the fifth or the octave inside it --------------
def bass_bar(n: int, gen: int, chord: str, style="lock"):
    root = midi(ROOTS[chord])
    fifth = root + 7
    t = bar(n)
    if style == "hold":
        bass.note(t, 3.8, root, 96)
        return
    for k, c in enumerate(group_starts(gen)):
        bass.note(t + 0.25 * c, 0.45, root, 104 if k == 0 else 96)
        bass.note(t + 0.25 * (c + 2), 0.2, fifth if k != 1 else root + 12, 84)
    if style == "walk":  # a pickup into the next bar
        bass.note(t + 3.75, 0.2, root + 4 if chord == "E7" else fifth, 80)  # G# leads E7 home to A


# ---- The hook ------------------------------------------------------------------------------
HOOK = [
    [(None, 0.5), ("G4", 0.5), ("C5", 0.5), ("E5", 0.75), ("D5", 0.25), ("B4", 0.5), ("E5", 1)],
    [(None, 0.5), ("F#4", 0.5), ("A4", 0.5), ("E5", 0.75), ("D5", 0.25), ("C5", 0.5), ("A4", 1)],
    [(None, 0.5), ("F#4", 0.5), ("B4", 0.5), ("D5", 0.75), ("E5", 0.25), ("F#5", 0.5), ("D5", 0.5), ("B4", 0.5)],
    [("G5", 1.5), ("F#5", 0.5), ("E5", 2)],
    [(None, 0.5), ("G4", 0.5), ("C5", 0.5), ("E5", 0.75), ("D5", 0.25), ("B4", 0.5), ("G5", 1)],
    [("F#5", 0.75), ("E5", 0.25), ("D5", 0.5), ("A4", 0.5), ("C5", 1), ("D5", 1)],
    [("B4", 0.5), ("D5", 0.5), ("E5", 0.5), ("G5", 0.5), ("A5", 0.75), ("G5", 0.25), ("E5", 1)],
    [("G#4", 1.5), ("B4", 0.5), ("D5", 0.75), ("E5", 0.25), (None, 1)],
]
HOOK_CHORDS = ["Cmaj7", "D9", "Bm7", "Em7", "Cmaj7", "D9", "G6", "E7"]
assert all(abs(sum(d for _, d in b) - 4) < 1e-9 for b in HOOK), "every bar of the hook is four beats"
#: The scale for the twin's thirds: A Dorian, with G# over E7.
DORIAN = [9, 11, 0, 2, 4, 6, 7]


def third_below(pitch: int, chord: str) -> int:
    """A chord tone a third to a fifth below; else the scale's third below."""
    for below in range(pitch - 3, pitch - 8, -1):
        if below % 12 in CHORD_PCS[chord]:
            return below
    scale = [8 if (pc == 7 and chord == "E7") else pc for pc in DORIAN]
    p, steps = pitch, 0
    while steps < 2:
        p -= 1
        if p % 12 in scale:
            steps += 1
    return p


def hook_bars(n: int, with_twin: bool, vel=98):
    for k, b in enumerate(HOOK):
        chord = HOOK_CHORDS[k]
        beat = 0.0
        for note, dur in b:
            if note:
                p = midi(note)
                accent = 8 if beat == 0 else 0
                lead.note(bar(n + k) + beat, dur * 0.95, p, vel + accent)
                if with_twin:
                    twin.note(bar(n + k) + beat, dur * 0.95, third_below(p, chord), vel - 8 + accent)
            beat += dur


def section(first: int, gen0: int, chords: list[str], *, field_vel=88, drum_style="groove", bass_style="lock",
            crash_every=8, cyborg_field=False, guitar=True):
    for k, chord in enumerate(chords):
        n, gen = first + k, gen0 + k
        harmony[n] = chord
        if guitar:
            play_field(field_gtr, n, gen, chord, field_vel)
        if cyborg_field:
            play_field(cyborg, n, gen, chord, 76, low="A4", ring=0.22)
        bass_bar(n, gen, chord, bass_style if k % 4 != 3 else ("walk" if bass_style == "lock" else bass_style))
        drums(n, gen, drum_style, crash=crash_every and k % crash_every == 0)


def per_two(chords: list[str]) -> list[str]:
    return [c for c in chords for _ in (0, 1)]


# ---- Intro, bars 1-4: generations 60-63, the field alone -------------------------------------
for k in range(4):
    n, gen = 1 + k, 60 + k
    chord = "Em7" if k < 2 else "E7"
    harmony[n] = chord
    play_field(field_gtr, n, gen, chord, 80 + 3 * k)
    drums(n, gen, "tick")
fill(4, 3.0)

# ---- Field, bars 5-20: generations 0-15 -------------------------------------------------------
section(5, 0, per_two(["Am7", "D9", "Cmaj7", "Em7", "Am7", "D9", "G6", "E7"]))
fill(20, 3.0)

# ---- Hook, bars 21-36: generations 16-31 -------------------------------------------------------
section(21, 16, HOOK_CHORDS * 2, field_vel=78, crash_every=4)
hook_bars(21, with_twin=False)
hook_bars(29, with_twin=True)
fill(36, 3.0)

# ---- Still life, bars 37-52: generations 32-47 -------------------------------------------------
STILL = per_two(["Cmaj7", "Bm7", "Am7", "D9"]) * 2
section(37, 32, STILL[:12], field_vel=70, drum_style="half", bass_style="hold", crash_every=0, cyborg_field=True)
section(49, 44, STILL[12:], field_vel=84, drum_style="groove", crash_every=0, cyborg_field=True)
# The lead reads the field: the top cell of each glider's group, held to the next group.
for k in range(8):
    n, gen = 45 + k, 40 + k
    chord = STILL[8 + k]
    tones = stack(chord, "A4")
    starts = group_starts(gen)
    for j, c in enumerate(starts):
        top = max(r for col in columns(gen)[c:c + 3] for r in col)
        end = starts[j + 1] if j + 1 < len(starts) else 16
        lead.note(bar(n) + 0.25 * c, 0.25 * (end - c) * 0.92, min(tones[top % len(tones)], TOP), 92 + (6 if j == 0 else 0))
fill(52, 2.0)

# ---- Rerun, bars 53-68: generations 48-63, the hook again with all in -------------------------
section(53, 48, HOOK_CHORDS * 2, field_vel=84, drum_style="drive", crash_every=4, cyborg_field=True)
hook_bars(53, with_twin=True, vel=100)
hook_bars(61, with_twin=True, vel=102)
fill(68, 3.0)

END_BAR = 69
progression = [harmony[n] for n in range(1, END_BAR)]
for clip in (lead, twin):
    assert max(max(p) for _, _, p, _ in clip.events) <= TOP, "no lead note above A5"


def part(pid: str, instrument: str, clip: Clip) -> str:
    return "\n".join([f"  - id: {pid}", f"    instrument: {instrument}", "    voices:", f"      - id: {pid}_main",
                      "        clips:", clip.yaml(f"{pid}_all", "          ")])


SHINY = "instrument_backend: {kind: sfz, sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}}"
EMILY = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}"
BLACK = "instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/BlackAndGreenGuitars/Programs/02-black_keyswitch.sfz', settings: {fold_to_range: false}}"
NAKED = "instrument_backend: {kind: sfz, library_ref: drums.naked, settings: {render_timeout_s: 900}}"

# The lead's chain is AI Dente's overdriven lead (ts9 into a light JCM800).
LEAD_CHAIN = """        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 8.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 8.0, release_ms: 110.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.45
          params: {{fslider0_: -6.0, fslider1_: 620.0, fslider2_: 0.6, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.55
          params: {{P6v: 0.7, Middle: 0.7, Bass: 0.5, Treble: 0.56, WET_DRY: 55.0, GAIN: -3.0}}
        - {{processor: highpass, cutoff_hz: 120}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 800, q: 0.8, db: 1.5}}
            - {{type: peak, hz: 3000, q: 0.8, db: -3.0}}
            - {{type: peak, hz: 4920, q: 3.0, db: -3.0}}
        - {{processor: lowpass, cutoff_hz: 5600}}
        - processor: pedalboard
          effects:
            - {{effect: delay, delay_ms: 312, feedback: 0.22, mix: 0.14}}
        - {{processor: reverb, wet: 0.14, decay_seconds: 1.6}}
        - {{processor: gain, gain_db: {gain}}}
        - {{processor: balance, position: {pos}}}"""

score = f"""schema: ambition.musicir.v3
id: still_life_with_gliders
title: Still Life With Gliders
description: >-
  The Life field of the Automaton dimension. Math rock in A Dorian at 144
  BPM. The riff is written by the field: three gliders on an eight by
  sixteen Life torus, one generation a bar, a column a sixteenth and a row a
  chord tone. They land in groups of three sixteenths five apart, so the
  riff runs in fives against the drums' four, and it slides as the gliders
  travel. The field comes home after 64 generations, which is the loop. A
  hook on overdriven twin leads; a half-time still life where String
  Cyborgs take the field and the lead reads its top cells; the hook again
  with all in. Generated by dev/compose_still_life_with_gliders.py: edit
  that, not this file.
notes:
  - 'A Dorian: A B C D E F# G; E7 borrows G# to lead home to Am7.'
  - 'The intro is generations 60-63, the same four bars that end the loop, so the join from the intro and the join from the loop are one join. The loop is bars 5-68.'
  - 'Every field note is a tone of the chord of its bar: the rows are the chord tones stacked from A3.'
seed: 3023
timebase: {{ppq: 960}}
meter: 4/4
tempo: {BPM}
key: {{tonic: A, mode: dorian}}
end: {{bar: {END_BAR}, beat: 1}}
form:
  - {{id: intro, from: {{bar: 1, beat: 1}}, to: {{bar: 5, beat: 1}}, energy: 0.45, density: 0.4, role: 'the field alone, ticking'}}
  - {{id: field, from: {{bar: 5, beat: 1}}, to: {{bar: 21, beat: 1}}, energy: 0.75, density: 0.7, loopable: true, role: 'the gliders write the riff'}}
  - {{id: hook, from: {{bar: 21, beat: 1}}, to: {{bar: 37, beat: 1}}, energy: 0.85, density: 0.8, loopable: true, role: 'the hook, then twin leads'}}
  - {{id: still_life, from: {{bar: 37, beat: 1}}, to: {{bar: 53, beat: 1}}, energy: 0.6, density: 0.6, loopable: true, role: 'half time; the strings take the field; the lead reads it'}}
  - {{id: rerun, from: {{bar: 53, beat: 1}}, to: {{bar: 69, beat: 1}}, energy: 0.95, density: 0.9, loopable: true, role: 'the hook again, all in'}}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(progression)}]
instruments:
  - {{name: field_gtr, group: field, program: clean_guitar, volume: 104, pan: 64, expression: 112, controls: {{100: 0, 107: 0}}, {SHINY}}}
  - {{name: lead, group: lead, program: overdrive_guitar, volume: 104, pan: 64, expression: 112, {EMILY}}}
  - {{name: twin, group: twin, program: overdrive_guitar, volume: 100, pan: 64, expression: 110, controls: {{111: 0, 114: 52, 116: 20}}, {BLACK}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 114, instrument_backend: {{kind: sfz, sfz_glob: '**/BlackAndBlueBasses/Programs/04-babyblue_warm.sfz'}}}}
  - {{name: cyborg, group: cyborg, program: string_ensemble_2, volume: 100, pan: 64, expression: 104, instrument_backend: {{kind: sfz, optional: false, library_ref: strings.cyborg}}}}
  - {{name: kit, group: drums, volume: 118, pan: 64, expression: 116, is_drum: true, {NAKED}}}
  - {{name: hats, group: hats, volume: 118, pan: 64, expression: 116, is_drum: true, {NAKED}}}
parts:
{part("field_part", "field_gtr", field_gtr)}
{part("lead_part", "lead", lead)}
{part("twin_part", "twin", twin)}
{part("bass_part", "bass", bass)}
{part("cyborg_part", "cyborg", cyborg)}
{part("kit_part", "kit", kit)}
{part("hats_part", "hats", hats)}
processing:
  groups:
    field:
      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: 0.34, Tone: 0.64, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 140}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2600, q: 1.0, db: 2.5}}
        - {{processor: lowpass, cutoff_hz: 6500}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.4, attack_ms: 6.0, release_ms: 100.0, makeup_db: 2.0}}
        - processor: pedalboard
          effects:
            - {{effect: chorus, rate_hz: 0.8, depth: 0.15, mix: 0.2}}
            - {{effect: delay, delay_ms: 312, feedback: 0.18, mix: 0.1}}
        - {{processor: reverb, wet: 0.14, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: 0.0}}
        - {{processor: balance, position: -0.35}}
    lead:
      chain:
{LEAD_CHAIN.format(gain=0.0, pos=0.2)}
    twin:
      chain:
{LEAD_CHAIN.format(gain=-3.0, pos=0.45)}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 30}}
        - {{processor: lowpass, cutoff_hz: 1800}}
        - processor: parametric_eq
          bands:
            - {{type: low_shelf, hz: 90, q: 0.8, db: 2.0}}
            - {{type: peak, hz: 800, q: 0.9, db: 2.0}}
        - {{processor: compressor, threshold_db: -24.0, ratio: 3.0, attack_ms: 20.0, release_ms: 130.0, makeup_db: 2.0}}
        - {{processor: gain, gain_db: -2.0}}
    cyborg:
      chain:
        - {{processor: highpass, cutoff_hz: 180}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: reverb, wet: 0.2, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: 0.0}}
        - {{processor: balance, position: 0.3}}
    drums:
      chain:
        - {{processor: highpass, cutoff_hz: 35}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 65, q: 1.0, db: 2.5}}
            - {{type: peak, hz: 3500, q: 1.0, db: -2.0}}
        - {{processor: compressor, threshold_db: -26.0, ratio: 5.0, attack_ms: 3.0, release_ms: 80.0, makeup_db: 5.0}}
        - {{processor: reverb, wet: 0.1, decay_seconds: 1.0}}
        - {{processor: gain, gain_db: 2.0}}
    hats:
      chain:
        - {{processor: highpass, cutoff_hz: 400}}
        - {{processor: lowpass, cutoff_hz: 9000}}
        - {{processor: compressor, threshold_db: -30.0, ratio: 4.0, attack_ms: 2.0, release_ms: 60.0, makeup_db: 4.0}}
        - {{processor: gain, gain_db: 14.0}}
        - {{processor: balance, position: 0.25}}
  master:
    chain:
      - {{processor: highpass, cutoff_hz: 30}}
      - {{processor: compressor, threshold_db: -21.0, ratio: 3.0, attack_ms: 12.0, release_ms: 110.0, makeup_db: 2.0, knee_db: 6.0}}
      - {{processor: reverb, wet: 0.05, decay_seconds: 1.2}}
      - {{processor: stereo_width, amount: 0.08}}
      - {{processor: limiter, target_peak_db: -1.5, drive: 0.94, normalize: true}}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    band: [field, bass, drums, hats]
    keys: [cyborg]
    lead: [lead, twin]
  sections:
    - {{id: intro, form: [intro]}}
    - {{id: song, form: [field, hook, still_life, rerun], loop: true}}
"""
write_score(OUT, score)
print(f"wrote {OUT}: {END_BAR - 1} bars, {(END_BAR - 1) * 4 * 60 / BPM:.0f} s")
