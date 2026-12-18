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

Times are in beats from bar 1, played as written. Chords are symbols hylbert_band.parse reads.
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


class Band:
    """The band's clips, made with one random source so a score renders the same every time. Times are
    in beats from bar 1 and are played as written: straight eighths (Jon, 2026-12-18: "I don't think I
    like the swing either").

    The rhythm is the Support Theme's hook, Hopscotch (Jon, 2026-12-18: "I think I like
    a_hopscotch"): a 3+3+2 of eighths, hits on one, the "and" of two, and four. Every cue's band plays it."""

    def __init__(self, rng):
        self.piano = Clip(rng, 0.003, 4, midi("C3"), midi("D6"))
        self.piano_low = Clip(rng, 0.004, 4, midi("C2"), midi("E5"))
        self.guitar = Clip(rng, 0.004, 4, midi("E2"), midi("A5"))
        self.lead_guitar = Clip(rng, 0.003, 3, midi("E3"), midi("D6"))
        self.bass = Clip(rng, 0.003, 3, midi("E1"), midi("G3"))
        self.organ = Clip(rng, 0.0, 2, midi("C3"), midi("C6"))
        self.kit = Clip(rng, 0.003, 5, 35, 59)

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

    # ---- The tune --------------------------------------------------------------------------------------
    def melody(self, bar0: int, rows, vel: int = 84, octave: int = 0, doubled: bool = True, clip=None):
        """rows: one list per bar of (beat, length, note) from `bar0`. The piano plays each in octaves
        (`doubled`), notes a little detached; down beats are accented."""
        clip = clip or self.piano
        for i, row in enumerate(rows):
            for beat, length, note in row:
                p = midi(note) + octave
                accent = 8 if F(beat) % 1 == 0 else 0
                clip.note(T(bar0 + i) + F(beat), F(length) * F(9, 10), [p - 12, p] if doubled else p, vel + accent)

    # ---- The rhythm section ----------------------------------------------------------------------------
    def stabs(self, at: F, chord: str, hits=None, vel: int = 74, clip=None, low="G3", high="E5", size: int = 3):
        """Chord hits (the rhythm guitar unless `clip`), clear of the tune: by default the 3+3+2."""
        clip = clip or self.guitar
        for beat, length in hits or HOPSCOTCH:
            voicing = clear_of(self.tune(), tones(chord, low, high)[:size], at + F(beat), F(length))
            if voicing:
                clip.note(at + F(beat), F(length), voicing, vel)

    def bassline(self, at: F, chord: str, pattern=None, vel: int = 86):
        """pattern: (beat, length, interval above the root); by default the 3+3+2 on the root, the
        fifth on four and the octave on its "and"."""
        r = root(chord, "E1")
        for beat, length, iv in pattern or HOP_BASS:
            p = r + iv
            while p > midi("G3"):
                p -= 12
            self.bass.note(at + F(beat), F(length), p, vel + (8 if beat == 0 else 0))

    def drums(self, at: F, vel: int = 72, kicks=(0, F(3, 2), 3), snares=(1, 3), hats=F(1, 2),
              open_last: bool = False, crash: bool = False, cymbal: int = HAT):
        """A bar of the kit: `cymbal` (the closed hat, or the ride) on the grid `hats` (eighths), the kick
        on the 3+3+2, the snare on the backbeat; `open_last` opens the last hat into the next bar."""
        t = F(0)
        while t < 4:
            last = t + hats >= 4
            self.kit.note(at + t, F(1, 8), OPEN_HAT if (open_last and last) else cymbal,
                          vel - (0 if t % 1 == 0 else 16))
            t += hats
        for b in kicks:
            self.kit.note(at + F(b), F(1, 8), KICK, vel + 14)
        for b in snares:
            self.kit.note(at + F(b), F(1, 8), SNARE, vel + 12)
        if crash:
            self.kit.note(at, F(2), CRASH, vel + 12)

    def fill(self, at: F, vel: int = 76):
        """A fill on the snare in eighths over beats three and four, into the next bar."""
        for j in range(4):
            self.kit.note(at + 2 + F(j, 2), F(1, 8), SNARE, vel + 4 * j)
        self.kit.note(at + 2, F(1, 8), KICK, vel + 10)

    def pad(self, at: F, chord: str, vel: int = 50, bars: int = 1):
        """The organ holds `chord` for `bars`, ending before the bar line."""
        self.organ.note(at, 4 * bars - F(1, 4), tones(chord, "E4", "D5")[:3], vel)

    def hit(self, at: F, chord: str, dur, vel: int = 96, crash: bool = True):
        """The whole band on one chord, held: guitar, the piano's left hand, bass, kick (and a crash)."""
        r = root(chord, "C2")
        self.guitar.note(at, dur, tones(chord, "G3", "E5")[:4], vel)
        self.piano_low.note(at, dur, [r, r + 12, *tones(chord, r + 13, r + 24)[:2]], vel - 8)
        self.bass.note(at, dur, r, vel + 4)
        self.kit.note(at, F(1, 2), KICK, vel + 10)
        if crash:
            self.kit.note(at, F(2), CRASH, vel + 6)


#: The 3+3+2 of eighths: (beat, length) of each hit.
HOPSCOTCH = [(F(0), F(1, 2)), (F(3, 2), F(1, 2)), (F(3), F(1, 2))]
#: Its bass: the root on the first two hits, the fifth on four, the octave on its "and".
HOP_BASS = [(F(0), F(1, 2), 0), (F(3, 2), F(1, 2), 0), (F(3), F(1, 2), 7), (F(7, 2), F(1, 2), 12)]


def score_text(cue_id: str, title: str, description: str, notes: list[str], seed: int, bpm: int, key: str,
               end_bar: int, form: list[tuple[str, int, int]], energy: dict[str, float], prog: list[str],
               band: Band, composer: str, one_shot: bool = False, meter: str = "4/4",
               section_id: str = "level", instruments: str = INSTRUMENTS, groups: str = GROUPS,
               layers: tuple[list[str], list[str]] | None = None) -> str:
    """A Mary-O cue's MusicIR v3 score: the band's instruments and mix (or `instruments` and `groups` for
    a cue with more players), `band`'s parts. A one-shot plays once and stops; anything else loops whole.
    `layers` is (bed, tune), by default the band's."""
    bed, tune = layers or (["piano_low", "guitar", "bass", "organ", "kit"], ["piano", "lead_guitar"])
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
{instruments}
parts:
{band.parts()}
processing:
  groups:
{groups}
{MASTER}
  adaptive_sections:
    mode: composition_master
playback:
  layers:
    bed: [{", ".join(bed)}]
    tune: [{", ".join(tune)}]
  sections:
    - {{id: {section_id}, form: [{", ".join(n for n, _, _ in form)}], loop: {loop}}}
"""
