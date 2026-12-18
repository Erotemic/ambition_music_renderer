"""Mary-O's band: Salamander piano and an Emily electric guitar over a clean electric bass and the Naked
Drums kit.

Jon, 2026-12-18, on the swing-band Support Theme: "It sounds cool and all, but it doesn't fit with the
rest of the mary-o game. I want to try something that fits better with the other music that I already
like in the game. Something with electric guitar and salamander piano", then "use an emily guitar". The
cues he already likes: Embedded Theme (a Jazz Bass funk riff, the Naked kit, a quiet organ), Sparse
Theme (a clean guitar through a small amp, the Naked kit, the same organ) and Castle Crash Override
(a Salamander piano hook and the Emily guitar). This band takes from them:

- the piano: freepats.salamander_grand, the hook in octaves;
- the guitar: Karoryfer's Emily (recorded direct) through the small clean amp of Sparse Theme;
- the bass: Karoryfer's Fashionbass, the clean electric bass of the library;
- the kit: drums.naked; the organ: the General MIDI drawbar organ of both levels, quiet.

It is game music (memory of 2026-12-17): the loop is invisible, the hook comes first and returns
dressed differently, the middle and top stay clear for sound effects, and no short figure runs up or
down in a gap (in level music that reads as a pickup or a death).

Times are in beats from bar 1. Chords are symbols hylbert_band.parse reads.
"""

from __future__ import annotations

from fractions import Fraction as F

from hylbert_band import (  # noqa: F401  (re-exported for the Mary-O composers)
    CRASH, HAT, KICK, PEDAL_HAT, QUALITY, RIDE, SIDE, SNARE, Clip, T, clear_of, form_yaml, frac, library,
    midi, parse, part, pitch_classes, root, tones,
)

OPEN_HAT = 46
QUALITY.setdefault("6", [0, 4, 7, 9])
QUALITY.setdefault("add9", [0, 4, 7, 14])

GUITAR = ("instrument_backend: {kind: sfz, optional: false, "
          "sfz_glob: '**/Emilyguitar/Emilyguitar/emily_basic.sfz', settings: {fold_to_range: false}}")
KIT = "instrument_backend: {kind: sfz, optional: false, library_ref: drums.naked, settings: {render_timeout_s: 900}}"

#: Group gains in dB.
GAIN = {"piano": 4.0, "piano_low": 7.0, "guitar": -3.0, "lead_guitar": 1.0, "bass": 2.0, "organ": -2.0,
        "kit": 7.0}

INSTRUMENTS = f"""  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 112, pan: 60, expression: 116, {library("freepats.salamander_grand")}}}
  - {{name: piano_low, group: piano_low, program: acoustic_grand_piano, volume: 104, pan: 60, expression: 108, {library("freepats.salamander_grand")}}}
  - {{name: guitar, group: guitar, program: clean_guitar, volume: 110, pan: 40, expression: 112, {GUITAR}}}
  - {{name: lead_guitar, group: lead_guitar, program: clean_guitar, volume: 112, pan: 72, expression: 114, {GUITAR}}}
  - {{name: bass, group: bass, program: fingered_bass, volume: 112, pan: 64, expression: 114, {library("bass.fashion")}}}
  - {{name: organ, group: organ, program: drawbar_organ, volume: 88, pan: 84, expression: 100}}
  - {{name: kit, group: kit, is_drum: true, volume: 106, pan: 64, expression: 112, {KIT}}}"""


def _amp(gain: float, drive: float, extra: str = "") -> str:
    """The small clean amp of Sparse Theme (Guitarix Red Eye Chump), then a highpass, a little presence,
    no fizz above 6 kHz, a gentle compressor and a short room."""
    return f"""      chain:
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_redeye#chump
          binary: lv2apply
          channel_mode: dual_mono
          params: {{Gain: {drive}, Tone: 0.58, Volume: 0.5}}
        - {{processor: highpass, cutoff_hz: 110}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 2400, q: 1.0, db: 2.0}}
        - {{processor: lowpass, cutoff_hz: 6000}}
        - {{processor: compressor, threshold_db: -22.0, ratio: 2.2, attack_ms: 15.0, release_ms: 120.0, makeup_db: 2.0}}
{extra}        - {{processor: reverb, wet: 0.16, decay_seconds: 1.2}}
        - {{processor: gain, gain_db: {gain}}}"""


GROUPS = f"""    piano:
      chain:
        - {{processor: highpass, cutoff_hz: 90}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 2.0, attack_ms: 12.0, release_ms: 140.0, makeup_db: 1.5}}
        - {{processor: lowpass, cutoff_hz: 7000}}
        - {{processor: reverb, wet: 0.18, decay_seconds: 1.4}}
        - {{processor: gain, gain_db: {GAIN["piano"]}}}
    piano_low:
      chain:
        - {{processor: highpass, cutoff_hz: 70}}
        - {{processor: reverb, wet: 0.16, decay_seconds: 1.3}}
        - {{processor: gain, gain_db: {GAIN["piano_low"]}}}
    guitar:
{_amp(GAIN["guitar"], 0.36)}
        - {{processor: balance, position: -0.4}}
    lead_guitar:
{_amp(GAIN["lead_guitar"], 0.5, '''        - processor: pedalboard
          effects:
            - {effect: delay, delay_ms: 214, feedback: 0.22, mix: 0.12}
''')}
        - {{processor: balance, position: 0.2}}
    bass:
      chain:
        - {{processor: highpass, cutoff_hz: 38}}
        - {{processor: compressor, threshold_db: -26.0, ratio: 3.0, attack_ms: 18.0, release_ms: 120.0, makeup_db: 2.0}}
        - processor: parametric_eq
          bands:
            - {{type: peak, hz: 700, q: 0.8, db: 3.0}}
        - {{processor: lowpass, cutoff_hz: 3500}}
        - {{processor: gain, gain_db: {GAIN["bass"]}}}
    organ:
      chain:
        - {{processor: highpass, cutoff_hz: 200}}
        - {{processor: lowpass, cutoff_hz: 4200}}
        - processor: pedalboard
          effects:
            - {{effect: chorus, rate_hz: 5.5, depth: 0.12, mix: 0.3}}
        - {{processor: gain, gain_db: {GAIN["organ"]}}}
    kit:
      chain:
        - {{processor: highpass, cutoff_hz: 36}}
        - {{processor: compressor, threshold_db: -20.0, ratio: 3.0, attack_ms: 18.0, release_ms: 110.0, makeup_db: 2.0}}
        - {{processor: reverb, wet: 0.1, decay_seconds: 1.0}}
        - {{processor: gain, gain_db: {GAIN["kit"]}}}"""

MASTER = """  master:
    chain:
      - {processor: highpass, cutoff_hz: 30}
      - {processor: compressor, threshold_db: -16.0, ratio: 2.2, attack_ms: 16.0, release_ms: 120.0, makeup_db: 1.5, knee_db: 6.0}
      - {processor: reverb, wet: 0.07, decay_seconds: 1.4}
      - {processor: limiter, target_peak_db: -2.0, drive: 0.92, normalize: true}"""


def straight(t: F) -> F:
    """A time on the shuffle grid, played straight: within each beat the triplet thirds 1/3 and 2/3 become
    the sixteenth 1/4 and the eighth 1/2, and everything between moves in proportion. A triplet run
    (0, 1/3, 2/3) becomes two sixteenths and an eighth; a swung eighth (2/3) becomes the even "and"."""
    t = F(t)
    beat = t.numerator // t.denominator
    f = t - beat
    if f <= F(1, 3):
        g = f * F(3, 4)
    elif f <= F(2, 3):
        g = F(1, 4) + (f - F(1, 3)) * F(3, 4)
    else:
        g = F(1, 2) + (f - F(2, 3)) * F(3, 2)
    return beat + g


class FeelClip(Clip):
    """A clip whose times are written on the shuffle grid (2/3 of a beat is the "and") and played in the
    band's feel: 'shuffle' as written, or 'straight' through `straight`."""

    def __init__(self, feel: str, *args):
        super().__init__(*args)
        self.feel = feel

    def _map(self, at, dur) -> tuple[F, F]:
        if self.feel == "shuffle":
            return F(at), F(dur)
        start = straight(F(at))
        return start, straight(F(at) + F(dur)) - start

    def note(self, at, dur, pitches, vel):
        super().note(*self._map(at, dur), pitches, vel)

    def sounding(self, at, dur) -> set[int]:
        return super().sounding(*self._map(at, dur))


class Band:
    """The band's clips, made with one random source so a score renders the same every time. Every time is
    written on the shuffle grid; `feel` says how it is played. Jon, 2026-12-18, on the shuffle: "I don't
    think I like the swing either": Mary-O's cues are straight."""

    def __init__(self, rng, feel: str = "straight"):
        self.feel = feel
        self.piano = FeelClip(feel, rng, 0.003, 4, midi("C3"), midi("D6"))
        self.piano_low = FeelClip(feel, rng, 0.004, 4, midi("C2"), midi("E5"))
        self.guitar = FeelClip(feel, rng, 0.004, 4, midi("E2"), midi("A5"))
        self.lead_guitar = FeelClip(feel, rng, 0.003, 3, midi("E3"), midi("D6"))
        self.bass = FeelClip(feel, rng, 0.003, 3, midi("E1"), midi("G3"))
        self.organ = FeelClip(feel, rng, 0.0, 2, midi("C3"), midi("C6"))
        self.kit = FeelClip(feel, rng, 0.003, 5, 35, 59)

    def clips(self) -> dict[str, Clip]:
        return {"piano": self.piano, "piano_low": self.piano_low, "guitar": self.guitar,
                "lead_guitar": self.lead_guitar, "bass": self.bass, "organ": self.organ, "kit": self.kit}

    def tune(self) -> list[Clip]:
        return [self.piano, self.lead_guitar]

    def trim(self, end: F):
        for clip in self.clips().values():
            clip.trim(end)

    def parts(self) -> str:
        return "\n".join(part(f"{name}_part", name, clip) for name, clip in self.clips().items() if clip.events)

    # ---- The rhythm section --------------------------------------------------------------------------
    def groove(self, at: F, vel: int = 72, open_end: bool = False, half: bool = False):
        """A bar of the groove: the hat on each beat and its "and", the kick on one and the "and" of two, the snare on two and four. `half` puts the snare on three only (the bridge's half
        time); `open_end` opens the hat on the last eighth, into the next bar."""
        for beat in range(4):
            self.kit.note(at + beat, F(1, 8), HAT, vel)
            last = beat == 3
            self.kit.note(at + beat + F(2, 3), F(1, 8), OPEN_HAT if (last and open_end) else HAT, vel - 18)
        self.kit.note(at, F(1, 8), KICK, vel + 14)
        self.kit.note(at + F(5, 3), F(1, 8), KICK, vel + 2)
        if half:
            self.kit.note(at + 2, F(1, 8), SNARE, vel + 12)
        else:
            self.kit.note(at + 2, F(1, 8), KICK, vel + 8)
            for beat in (1, 3):
                self.kit.note(at + beat, F(1, 8), SNARE, vel + 14)

    def fill(self, at: F, vel: int = 76):
        """A fill on the snare over beats three and four, into the next bar."""
        for j in range(6):
            self.kit.note(at + 2 + F(j, 3), F(1, 8), SNARE, vel + 3 * j)

    def bounce(self, at: F, chord: str, nxt: str, vel: int = 86):
        """A bar of bounce bass: the root, its octave on the "and" of two, the fifth on three, the
        octave on four, and the next root's fifth (below it) on the last "and": a chord tone or a
        step of the scale, never a chromatic note low in the bass."""
        r = root(chord, "E1")
        target = root(nxt, "E1")
        fifth = r + 7
        step = target - 5
        line = [(F(0), F(2, 3), r, vel + 8), (F(1), F(1, 2), r, vel - 6), (F(5, 3), F(1, 3), r + 12, vel - 2),
                (F(2), F(2, 3), fifth, vel), (F(3), F(1, 2), r + 12, vel - 4), (F(11, 3), F(1, 3), step, vel - 6)]
        for pos, dur, pitch, v in line:
            while pitch > midi("G3"):
                pitch -= 12
            while pitch < midi("E1"):
                pitch += 12
            self.bass.note(at + pos, dur, pitch, v)

    def half_time_bass(self, at: F, chord: str, vel: int = 84):
        """A bar of the bass in two: the root, held, and the fifth on three."""
        r = root(chord, "E1")
        self.bass.note(at, F(7, 4), r, vel + 6)
        self.bass.note(at + 2, F(7, 4), r + 7 if r + 7 <= midi("G3") else r - 5, vel)

    def chop(self, at: F, chord: str, vel: int = 74):
        """A bar of rhythm guitar: a short chord on one, a stab on the "and" of two, and a chord on
        three held for a beat. Three notes, clear of the tune."""
        for pos, dur, v in ((F(0), F(1, 2), vel), (F(5, 3), F(1, 4), vel - 6), (F(3), F(2, 3), vel - 4)):
            voicing = clear_of(self.tune(), tones(chord, "G3", "E5")[:3], at + pos, dur)
            if voicing:
                self.guitar.note(at + pos, dur, voicing, v)

    def comp(self, at: F, chord: str, vel: int = 66):
        """A bar of piano comping under the guitar's tune: a chord on one and on the "and" of two."""
        for pos, dur in ((F(0), F(1, 2)), (F(5, 3), F(1, 3))):
            voicing = clear_of(self.tune(), tones(chord, "E3", "D4")[:3], at + pos, dur)
            if voicing:
                self.piano_low.note(at + pos, dur, voicing, vel + (4 if pos else 0))

    def roll(self, at: F, chord: str, vel: int = 60):
        """A bar of the piano rolling the chord in eighths, low to high and back."""
        pool = tones(chord, "C3", "C5")
        shape = [0, 1, 2, 3, 4, 3, 2, 1]
        for k, idx in enumerate(shape):
            pitch = pool[min(idx, len(pool) - 1)]
            pos = F(k // 2) + (F(2, 3) if k % 2 else 0)
            self.piano_low.note(at + pos, F(2, 3) if k % 2 == 0 else F(1, 3), pitch, vel + (6 if k % 2 == 0 else 0))

    def pad(self, at: F, chord: str, vel: int = 56, bars: int = 1):
        """The organ holds `chord` for `bars`, ending before the bar line."""
        self.organ.note(at, 4 * bars - F(1, 4), tones(chord, "E4", "D5")[:3], vel)

    def push(self, at: F, chord: str, vel: int = 92, guitar: bool = True):
        """The band anticipates the next phrase on the last "and": kick and snare, the bass on the
        next root, and (when it is comping) a guitar stab."""
        when = at + F(11, 3)
        self.kit.note(when, F(1, 8), SNARE, vel - 6)
        self.kit.note(when, F(1, 8), KICK, vel - 4)
        if guitar:
            voicing = clear_of(self.tune(), tones(chord, "G3", "E5")[:3], when, F(1, 3))
            if voicing:
                self.guitar.note(when, F(1, 3), voicing, vel - 10)


def score_text(cue_id: str, title: str, description: str, notes: list[str], seed: int, bpm: int, key: str,
               end_bar: int, form: list[tuple[str, int, int]], energy: dict[str, float], prog: list[str],
               band: Band, composer: str, one_shot: bool = False, meter: str = "4/4",
               section_id: str = "level") -> str:
    """A Mary-O cue's MusicIR v3 score: the band's instruments and mix, `band`'s parts. A one-shot plays
    once and stops; anything else loops whole."""
    note_lines = "\n".join("  - '" + n.replace("'", "''") + "'" for n in notes)
    loop = "false" if one_shot else "true"
    form_text = form_yaml(form, energy, 0.7)
    if one_shot:
        form_text = form_text.replace("loopable: true", "loopable: false")
    return f"""schema: ambition.musicir.v3
id: {cue_id}
title: '{title}'
description: >-
  {description}
  Generated by dev/{composer}: edit that, not this file.
notes:
{note_lines}
{"one_shot: true" + chr(10) if one_shot else ""}seed: {seed}
timebase: {{ppq: 960}}
meter: {meter}
tempo: {bpm}
key: {key}
end: {{bar: {end_bar}, beat: 1}}
form:
{form_text}
harmony:
  every_bars: 1
  cycle: false
  progression: [{", ".join(prog)}]
instruments:
{INSTRUMENTS}
parts:
{band.parts()}
processing:
  groups:
{GROUPS}
{MASTER}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [piano_low, guitar, bass, organ, kit]
    tune: [piano, lead_guitar]
  sections:
    - {{id: {section_id}, form: [{", ".join(n for n, _, _ in form)}], loop: {loop}}}
"""
