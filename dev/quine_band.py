"""The band of Quine's EP *Mantelpiece*, for the composers of its songs.

Jon, 2026-12-23: "build a quine album - more inspired by qween than quine. I
don't want to restrict it to make a math joke. I want the songs to sound good.
A short EP maybe. They should also be fun rhythm songs to play in our
guitar-hero-like game ... a different bass instrument for the new songs."

The guitarist's guitar was a fireplace; hence the name of the EP. The songs:

    compose_velvet_thunder.py            fast rock in A
    compose_champagne_alibi.py           a strut with a swing, C major and A minor
    compose_nobody_leaves_the_floor.py   a bass groove in E minor
    compose_every_light_in_the_house.py  a slow anthem, D major to E major

`compose_jenny_moved_up_one.py` borrows the band for The Twin Primes, who play in
Hylbert's Hotel.

A song makes a `Band`, writes bars with short strings, and calls `write`.

A **line** is notes in sequence: `"E5:1.5 C#5:l r:1 A5:2!"`. After the colon is
the length in beats: a number, `l` (two thirds) or `s` (one third). `!` bends
up to the note. `r` is a rest. The bar must be full.

A **grid** is one bar in equal steps, one character each: 8, 12 or 16 of them.

- guitar: `X` an open chord, `x` a muted one, `-` holds, `.` rests
- bass: `R` root, `5` fifth, `8` octave, `3` third, `7` seventh, `<` a step
  below the next bar's root, `>` a step above it
- piano: two grids, left and right: `X` loud, `x` soft
- drums: `X` loud, `x` soft, `o` an open hi-hat

Swagbass is the bass of the maintainer's highest-rated songs (*Carry the One*
and *Standing on Shoulders*). Its chain starts from the one in *Carry the One*.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from score_record import write_score

LETTER = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
QUALITY = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11),
           "m6": (0, 3, 7, 9), "6": (0, 4, 7, 9), "dim": (0, 3, 6, 9), "sus": (0, 5, 7), "5": (0, 7)}
SMOOTH = {"l": F(2, 3), "s": F(1, 3)}
#: The maintainer hears a higher lead guitar as piercing.
GUITAR_TOP = 81
KICK, SNARE, HAT, OPEN, CRASH, RIDE, FLOOR, MID, HIGH = 36, 38, 42, 46, 49, 51, 41, 45, 48
CLAP = 39


def pitch_class(name: str) -> int:
    return (LETTER[name[0]] + name.count("#") - name.count("b")) % 12


def midi(name: str) -> int:
    letters = name.rstrip("0123456789")
    return 12 * (int(name[len(letters):]) + 1) + LETTER[letters[0]] + letters.count("#") - letters[1:].count("b")


def chord(name: str) -> tuple[int, list[int], int]:
    """The root, the chord tones and the bass note, as pitch classes."""
    body, _, under = name.partition("/")
    cut = 2 if body[1:2] in ("#", "b") else 1
    root = pitch_class(body[:cut])
    return root, [(root + step) % 12 for step in QUALITY[body[cut:]]], pitch_class(under) if under else root


def at_or_above(floor: int, pc: int) -> int:
    return floor + (pc - floor) % 12


def frac(beats) -> str:
    value = F(round(F(beats) * 960), 3840)
    return f"{value.numerator}/{value.denominator}"


class Clip:
    def __init__(self, rng: random.Random, jitter: float = 0.0, spread: int = 3):
        self.rng, self.jitter, self.spread = rng, jitter, spread
        self.events, self.bends = [], []

    def note(self, at, dur, pitches, vel):
        at = float(at)
        if self.jitter and at > 0:
            at = max(0.0, at + self.rng.uniform(-self.jitter, self.jitter))
        vel = max(1, min(127, int(vel + self.rng.randint(-self.spread, self.spread))))
        for pitch in [pitches] if isinstance(pitches, int) else pitches:
            self.events.append((at, float(dur), pitch, vel))

    def yaml(self) -> str:
        pad = " " * 12
        rows = [f"{pad}- [{frac(a)}, {frac(d)}, {p}, {v}]" for a, d, p, v in sorted(self.events)]
        if self.bends:
            rows.append(f"{pad}automation:")
            for i, points in enumerate(self.bends):
                row = ", ".join(f"[{frac(a)}, {round(c * 8192 / 1200)}]" for a, c in points)
                rows.append(f"{pad}  - {{id: bend_{i}, pitch_bend: 0, interpolation: smooth, resolution: 1/128, points: [{row}]}}")
        return "\n".join(rows)


class Band:
    def __init__(self, title: str, bpm: int, key: str, seed: int):
        self.title, self.bpm, self.key, self.seed = title, bpm, key, seed
        rng, ms = random.Random(seed), bpm / 60000
        self.clips = {name: Clip(rng, jitter * ms, spread) for name, jitter, spread in (
            ("rhythm_l", 4, 4), ("rhythm_r", 4, 4), ("chop", 3, 5), ("lead", 0, 3), ("twin", 0, 3), ("third", 0, 3), ("bass", 3, 4),
            ("piano", 4, 5), ("men", 6, 3), ("women", 6, 3), ("kit", 2, 4), ("hats", 2, 5), ("claps", 3, 4))}
        self.song: dict[int, list[tuple[float, str]]] = {}
        self.form: list[tuple[str, int]] = []
        #: Semitones that each note and chord moves, for a chorus in a new key.
        self.shift = 0
        self.moved: dict[int, int] = {}
        self.end = 1

    # ---- Form and harmony ------------------------------------------------------------

    def section(self, name: str, chords: str) -> range:
        """The next section: a cell of chords for each bar. Returns its bars."""
        cells = [cell.split() for cell in chords.split("|")]
        first = self.end
        for n, names in enumerate(cells, first):
            self.song[n] = [(i * 4 / len(names), name_) for i, name_ in enumerate(names)]
            self.moved[n] = self.shift
        self.form.append((name, first))
        self.end = first + len(cells)
        return range(first, self.end)

    def chord(self, n: int, beat: float = 0.0) -> tuple[int, list[int], int]:
        name = [name for start, name in self.song[n] if start <= beat + 1e-6][-1]
        root, tones, under = chord(name)
        up = self.moved[n]
        return (root + up) % 12, [(t + up) % 12 for t in tones], (under + up) % 12

    @staticmethod
    def bar(n: int) -> float:
        return (n - 1) * 4.0

    # ---- Lines ---------------------------------------------------------------------------

    def line(self, text: str, n: int) -> list[tuple[float, float, int, bool]]:
        out, beat = [], F(0)
        for word in text.split():
            name, _, length = word.partition(":")
            bend = length.endswith("!")
            length = length.rstrip("!")
            dur = SMOOTH.get(length) or F(length)
            if name != "r":
                out.append((beat, dur, midi(name) + self.moved[n], bend))
            beat += dur
        if beat != 4:
            raise ValueError(f"{self.title}: bar {n} has {beat} beats: {text}")
        return out

    def below(self, pitch: int, tones: list[int], gap: int = 3) -> int:
        pitch -= gap
        while pitch % 12 not in tones:
            pitch -= 1
        return pitch

    def sing(self, who: str, start, dur, pitch: int, vel: int, bend: bool = False):
        """One lead note: a bend up to it, and a slow vibrato when it is held."""
        if pitch > GUITAR_TOP:
            raise ValueError(f"{self.title}: a guitar note at beat {float(start)} is above A5")
        clip, start, dur = self.clips[who], float(start), float(dur)
        clip.note(start, dur * 0.97, pitch, vel)
        beat = 60 / self.bpm
        if dur * beat < 0.42 and not bend:
            return
        scoop = min(0.13 / beat, dur * 0.4)
        points = [(start, -200.0), (start + scoop, 0.0)] if bend else [(start, 0.0)]
        half, end = 0.089 / beat, start + dur * 0.97  # 5.6 Hz
        t, sign, depth = start + max(0.18 / beat, dur * 0.3), 1, 9.0
        if t > points[-1][0]:
            points.append((t, 0.0))
        while t + half < end - 0.06:
            t += half
            points.append((t, sign * depth))
            sign, depth = -sign, min(24.0, depth + 4)
        if end - 0.01 > points[-1][0]:
            points.append((end - 0.01, 0.0))
        clip.bends.append(points)

    def tune(self, n: int, text: str, vel: int = 106, parts: int = 1):
        """The lead guitar's bar, with one or two harmony guitars under it."""
        for beat, dur, pitch, bend in self.line(text, n):
            for i, who in enumerate(("lead", "twin", "third")[:parts]):
                if i:
                    pitch = self.below(pitch, self.chord(n, beat)[1])
                self.sing(who, self.bar(n) + beat, dur, pitch, vel - 5 * i + (6 if beat == 0 else 0), bend)

    def choir(self, n: int, text: str, vel: int = 112, gate: float = 0.95):
        """Stacked voices. The women have the tune and a part under it, the men
        its octave and the chord (they are sampled up to F#4)."""
        for beat, dur, top, _ in self.line(text, n):
            tones, at, held = self.chord(n, beat)[1], self.bar(n) + beat, dur * F(gate).limit_denominator(100)
            if top >= 67:
                self.clips["women"].note(at, held, top, vel)
                under = self.below(top, tones)
                if under >= 67:
                    self.clips["women"].note(at, held, under, vel - 6)
            stack = [top if top <= 66 else top - 12 if top - 12 <= 66 else self.below(67, tones, 1)]
            while len(stack) < 3 and self.below(stack[-1], tones) >= 47:
                stack.append(self.below(stack[-1], tones))
            self.clips["men"].note(at, held, stack, vel - 3)

    # ---- Grids -----------------------------------------------------------------------------

    @staticmethod
    def hits(grid: str):
        """(beat, beats, mark) for each hit; `-` makes the hit before it longer."""
        step, i = 4 / max(1, len(grid)), 0
        while i < len(grid):
            j = i + 1
            if grid[i] not in ".-":
                while j < len(grid) and grid[j] == "-":
                    j += 1
                yield i * step, (j - i) * step, grid[i]
            i = j

    def power(self, n: int, beat: float) -> list[int]:
        root, tones, _ = self.chord(n, beat)
        low = at_or_above(40, root)
        fifth = 7 if (root + 7) % 12 in tones else 6
        return [low, low + fifth, low + 12]

    def strum(self, n: int, grid: str, vel: int = 104, sides: str = "lr"):
        for beat, dur, mark in self.hits(grid):
            notes = self.power(n, beat)
            for side in sides:
                self.clips["rhythm_" + side].note(
                    self.bar(n) + beat, dur * (0.95 if mark == "X" else 0.55), notes if mark == "X" else notes[:2], vel if mark == "X" else vel - 24)

    def chop(self, n: int, grid: str, vel: int = 100):
        """The clean guitar: the top of the chord. `x` is a scratch of the muted strings."""
        for beat, dur, mark in self.hits(grid):
            notes = sorted(at_or_above(57, t) for t in self.chord(n, beat)[1])[-3:]
            self.clips["chop"].note(self.bar(n) + beat, dur * 0.9 if mark == "X" else 0.07, notes, vel if mark == "X" else vel - 34)

    def riff(self, n: int, text: str, vel: int = 108, sides: str = "lr", bass: bool = True, thick: bool = True):
        """A written riff for the rhythm guitars, in fifths, with the bass an octave under."""
        for beat, dur, pitch, _ in self.line(text, n):
            for side in sides:
                self.clips["rhythm_" + side].note(self.bar(n) + beat, dur * F(92, 100), [pitch, pitch + 7] if thick else pitch, vel)
            if bass:
                self.clips["bass"].note(self.bar(n) + beat, dur * F(92, 100), pitch - 12 if pitch >= 40 else pitch, vel - 4)

    def low(self, n: int, grid: str, vel: int = 100):
        root, tones, under = self.chord(min(n + 1, max(self.song)))
        goal = at_or_above(28, under)
        for beat, dur, mark in self.hits(grid):
            _, tones, under = self.chord(n, beat)
            base = at_or_above(28, under)
            above = [base + k for k in range(1, 13) if (base + k) % 12 in tones]
            pitch = {"R": base, "8": base + 12, "5": min(above, key=lambda p: abs(p - base - 7)),
                     "3": min(above, key=lambda p: abs(p - base - 4)), "7": min(above, key=lambda p: abs(p - base - 10)),
                     "<": goal - 1 if goal > 28 else goal + 1, ">": goal + 1}[mark]
            self.clips["bass"].note(self.bar(n) + beat, dur * 0.94, pitch, vel - (0 if beat in (0.0, 2.0) else 7))

    def bass_line(self, n: int, text: str, vel: int = 102):
        for beat, dur, pitch, _ in self.line(text, n):
            self.clips["bass"].note(self.bar(n) + beat, dur * F(9, 10), pitch, vel - (0 if beat.denominator == 1 else 6))

    def keys(self, n: int, left: str, right: str, vel: int = 90, roll: bool = False, centre: int = 61):
        """The piano. With `roll`, the right hand plays its chord one note at a time."""
        for beat, dur, mark in self.hits(left):
            under = at_or_above(33, self.chord(n, beat)[2])
            self.clips["piano"].note(self.bar(n) + beat, dur * 0.97, [under, under + 12], vel - (0 if mark == "X" else 14))
        for i, (beat, dur, mark) in enumerate(self.hits(right)):
            hand = sorted(at_or_above(centre, t) for t in self.chord(n, beat)[1])
            if roll:
                hand = [(hand[:3] + [hand[0] + 12, *reversed(hand[1:3])])[i % 6]]
            self.clips["piano"].note(self.bar(n) + beat, dur * (1.5 if roll else 0.92), hand, vel - (0 if mark == "X" else 14))

    def drums(self, n: int, kick: str = "", snare: str = "", hats: str = "", ride: str = "", toms: str = "", crash: bool = False,
              claps: str = "", vel: int = 0):
        kit, cymbals, at = self.clips["kit"], self.clips["hats"], self.bar(n)
        for grid, pitch, loud, soft in ((kick, KICK, 112, 94), (snare, SNARE, 118, 66), (toms, FLOOR, 108, 84)):
            for beat, _, mark in self.hits(grid):
                kit.note(at + beat, 0.1, pitch, (loud if mark == "X" else soft) + vel)
        for beat, dur, mark in self.hits(hats):
            cymbals.note(at + beat, dur * 0.9 if mark == "o" else 0.08, OPEN if mark == "o" else HAT, (88 if mark in "Xo" else 62) + vel)
        for beat, _, mark in self.hits(ride):
            cymbals.note(at + beat, 0.2, RIDE, (84 if mark == "X" else 60) + vel)
        for beat, _, mark in self.hits(claps):
            self.clips["claps"].note(at + beat, 0.1, CLAP, 108)
        if crash:
            kit.note(at, 1.5, CRASH, 110 + vel)

    def fill(self, n: int, start: float = 2.0, step: float = 0.25, vel: int = 98):
        """A run around the drums to the end of the bar, in place of its beat."""
        lo, hi = self.bar(n) + start - 0.05, self.bar(n) + 3.98
        self.clips["kit"].events = [e for e in self.clips["kit"].events if not lo <= e[0] < hi or e[2] == KICK]
        self.clips["hats"].events = [e for e in self.clips["hats"].events if not lo <= e[0] < hi]
        count = round((4 - start) / step)
        for i in range(count):
            self.clips["kit"].note(self.bar(n) + start + step * i, 0.1, (SNARE, HIGH, MID, FLOOR)[i * 4 // count], vel + 16 * i // count)

    def crash(self, n: int, beat: float = 0.0):
        self.clips["kit"].note(self.bar(n) + beat, 1.5, [KICK, CRASH], 114)

    # ---- The score --------------------------------------------------------------------------

    def write(self, description: str, *, lead_drive: float = 6.0, delay_beats: float = 0.75, gains: dict | None = None,
              album: str = "From Mantelpiece, the EP of Quine, the house band of QED-TV.", loop: bool = False):
        out = Path(sys.argv[1])
        gain = {"rhythm_l": -1.5, "rhythm_r": -1.5, "lead": 0.0, "twin": -2.0, "third": -2.0, "chop": 4.0, "bass": 5.0, "piano": 1.0,
                "men": 3.0, "women": 4.5, "kit": 6.0, "hats": 11.0, "claps": 0.0, **(gains or {})}
        delay = round(delay_beats * 60000 / self.bpm)
        guitar = "sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}"
        swag = "sfz_glob: '**/Swagbass/Swagbass/swagbass_clean.sfz', settings: {fold_to_range: false}"
        # Fitted to a render of Velvet Thunder, against the piano. The curve in Standing on Shoulders
        # put the low notes 14 to 18 cents flat here.
        tuning = ("tuning_correction: {mode: curve, interpolation: linear, points: {E1: 0, F1: 4, A1: -2, C2: -11, D2: -14, E2: -13, "
                  "D3: -12}}, mix_gain_db: 8.0, ")
        lead = ("distortion_guitar", "tuning_correction: {mode: global, cents: -8.0}, ", guitar)
        vpo = "sfz_glob: '**/Virtual-Playing-Orchestra3/Vocals/choir-%s-PERF.sfz'"
        drums = "library_ref: drums.muldjord, settings: {render_timeout_s: 900}"
        backend = {"lead": lead, "twin": lead, "third": lead, "men": ("choir_aahs", "controls: {1: 112}, ", vpo % "MALE"), "women": ("choir_aahs", "controls: {1: 112}, ", vpo % "FEMALE"),
                   "piano": ("acoustic_grand_piano", "", "library_ref: freepats.salamander_grand"), "bass": ("fingered_bass", tuning, swag),
                   "chop": ("clean_guitar", "controls: {100: 0, 107: 0}, ",
                            "sfz_glob: '**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz', settings: {fold_to_range: false}"),
                   "kit": (None, "", drums), "hats": (None, "", drums), "claps": (None, "", None)}
        clips = {name: clip for name, clip in self.clips.items() if clip.events}
        instruments, parts, groups = [], [], []
        for name, clip in clips.items():
            program, extra, source = backend.get(name, ("distortion_guitar", "", guitar))
            instruments.append(f"  - {{name: {name}, group: {name}, " + (f"program: {program}, " if program else "is_drum: true, ")
                               + f"volume: 106, pan: 64, expression: 112, {extra}"
                               + (f"instrument_backend: {{kind: sfz, {source}}}}}" if source else "}").replace(", }", "}"))
            parts.append(f"  - id: {name}_part\n    instrument: {name}\n    voices:\n      - id: {name}_main\n        clips:\n"
                         f"          - id: {name}_all\n            at: {{bar: 1, beat: 1}}\n            events:\n{clip.yaml()}")
            groups.append(f"    {name}:\n      chain:\n" + self.chain(name, lead_drive, delay)
                          + f"        - {{processor: gain, gain_db: {gain[name]}}}\n"
                          + "".join(f"        - {{processor: balance, position: {p}}}\n" for p in
                                    [{"rhythm_l": -0.65, "rhythm_r": 0.65, "twin": -0.5, "third": 0.5, "chop": 0.35}.get(name)] if p))
        bounds = [*self.form, ("", self.end)]
        form = "\n".join(f"  - {{id: {name}, label: '{name.replace('_', ' ')}', from: {{bar: {first}, beat: 1}}, to: {{bar: {bounds[i + 1][1]}, beat: 1}}}}"
                         for i, (name, first) in enumerate(self.form))
        layers = {"vocals": ("men", "women", "piano"), "guitar": ("rhythm_l", "rhythm_r", "chop", "lead", "twin", "third"), "bass": ("bass",),
                  "drums": ("kit", "hats", "claps")}
        layer_rows = "\n".join(f"    {layer}: [{', '.join(g for g in names if g in clips)}]" for layer, names in layers.items() if any(g in clips for g in names))
        nl = "\n"
        write_score(out, f"""schema: ambition.musicir.v3
id: {out.name.split('.')[0]}
title: {self.title}
description: >-
  {description} {album} Generated by
  dev/compose_{out.name.split('.')[0]}.py with dev/quine_band.py: edit those, not this file.
notes:
  - 'One playback layer for each player: {'vocals (the voices and the piano), ' if 'piano' in clips else ''}guitar, bass and drums.'
  - 'No melody, riff or words come from another song.'
seed: {self.seed}
timebase: {{ppq: 960}}
meter: 4/4
tempo: {self.bpm}
key: {self.key}
end: {{bar: {self.end}, beat: 1}}
form:
{form}
render:
  backend: pretty-midi
  sample_rate: 48000
  ogg_quality: 7
playback:
  layers:
{layer_rows}
  sections:
    - {{id: song, form: [{', '.join(name for name, _ in self.form)}]{', loop: true' if loop else ''}}}
instruments:
{nl.join(instruments)}
parts:
{nl.join(parts)}
processing:
  groups:
{''.join(groups)}  master:
    chain:
      - {{processor: highpass, cutoff_hz: 32}}
      - {{processor: compressor, threshold_db: -17.5, ratio: 2.4, attack_ms: 14.0, release_ms: 110.0, makeup_db: 1.5, knee_db: 6.0}}
      - {{processor: limiter, target_peak_db: -2.0, drive: 0.9, normalize: true}}
  adaptive_sections:
    mode: composition_master
""")
        seconds = (self.end - 1) * 240 / self.bpm
        print(f"{self.title}: {self.end - 1} bars, {seconds:.0f} s, " + ", ".join(f"{k} {len(c.events)}" for k, c in clips.items()))

    @staticmethod
    def chain(name: str, lead_drive: float, delay: int) -> str:
        def room(wet, decay=1.7):
            return f"        - {{processor: reverb, wet: {wet}, decay_seconds: {decay}}}\n"

        def press(threshold, ratio, attack, release, makeup):
            return (f"        - {{processor: compressor, threshold_db: {threshold}, ratio: {ratio}, attack_ms: {attack}, "
                    f"release_ms: {release}, makeup_db: {makeup}}}\n")

        def cut(kind, hz):
            return f"        - {{processor: {kind}, cutoff_hz: {hz}}}\n"

        def eq(*bands):
            return "        - processor: parametric_eq\n          bands:\n" + "".join(
                f"            - {{type: {kind}, hz: {hz}, q: {q}, db: {db}}}\n" for kind, hz, q, db in bands)

        if name in ("men", "women"):
            return cut("highpass", 120 if name == "men" else 220) + press(-24.0, 2.2, 12.0, 140.0, 2.0) + cut("lowpass", 7500) + room(0.2)
        if name == "piano":
            return cut("highpass", 70) + eq(("peak", 2600, 0.8, 2.5)) + press(-22.0, 2.4, 10.0, 120.0, 2.0) + room(0.1)
        if name == "bass":  # the chain of Carry the One, with more of the string for a busier line
            return (cut("highpass", 30) + eq(("low_shelf", 85, 0.8, 2.5), ("peak", 230, 0.9, -0.8), ("peak", 850, 1.0, 0.8), ("peak", 2000, 0.8, 5.0))
                    + cut("lowpass", 6200) + press(-25.0, 2.6, 22.0, 125.0, 2.2))
        if name == "kit":
            return cut("highpass", 32) + press(-16.0, 2.2, 18.0, 90.0, 1.0) + room(0.09)
        if name in ("hats", "claps"):
            return cut("highpass", 300) + (room(0.12, 0.9) if name == "claps" else "")
        if name == "chop":  # the clean guitar that the maintainer chose from a reel
            return ("""        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {Gain: 0.36, Tone: 0.56, Volume: 0.5}
""" + cut("highpass", 160) + eq(("peak", 2800, 0.8, -1.0)) + cut("lowpass", 6000) + press(-22.0, 2.4, 6.0, 100.0, 2.0) + room(0.08))
        lead = name in ("lead", "twin", "third")
        boost, bite = (lead_drive, 5.0) if lead else (3.0, 2.5)
        return (cut("highpass", 170 if lead else 120) + eq(("peak", 1100, 0.7, boost), ("peak", 260, 0.9, -4.0 if lead else -2.0)) + """        - processor: pedalboard
          effects:
            - {effect: gain, gain_db: 10.0}
            - {effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 8.0, release_ms: 110.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.5
          params: {fslider0_: -4.0, fslider1_: 720.0, fslider2_: 0.68, BYPASS: 1.0}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.62
          params: {P6v: 0.7, Middle: 0.8, Bass: 0.42, Treble: 0.55, WET_DRY: 62.0, GAIN: -2.0}
""" + cut("highpass", 110 if lead else 90) + eq(("peak", 850, 1.1, 3.5), ("peak", 2100, 0.8, bite), ("peak", 4920, 3.0, -3.0)) + cut("lowpass", 6400)
                + (f"        - processor: pedalboard\n          effects:\n            - {{effect: delay, delay_ms: {delay}, feedback: 0.18, mix: 0.12}}\n" if lead else "")
                + room(0.14 if lead else 0.06))
