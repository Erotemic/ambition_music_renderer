"""Mary-O's swing band, now only Support Theme (Swing)'s (a radio cue). Her flag, death and star cues
used it from 2026-12-17 to 2026-12-18 (scores/archive/*_swing.music.yaml); Jon: "rethink the entire big
band thing". Her cues now use dev/mary_o_band.py.

A small swing band with a synth on the tune: walking upright bass, piano
comping, a swung ride, trombone pushes, clarinet over tenor sax for
backgrounds and answers (Jon, 2026-12-17: not the muted trumpet; something
low key, "maybe use tenor sax"), a xylophone for the coin turn, and the lead on
Surge XT's Leads/Butter (a pulse through a resonant lowpass) made steady and
a little brighter. Jon chose that lead from level-matched auditions
(2026-12-17): the old cues' square wave was piercing, and Butter as shipped
glided between notes.

The cues are game music (Jon, 2026-12-17: "remember the principles of
writing video game music"): a level cue loops invisibly, its hook comes in
the first bars and returns with variation, it leaves the middle and top
clear for sound effects (no piercing lead, crashes only at section starts),
and its stingers are one-shots in the same band and key family.

Times are in beats from bar 1. Chords are symbols hylbert_band.parse reads.
"""

from __future__ import annotations

from fractions import Fraction as F

from hylbert_band import (  # noqa: F401  (re-exported for the Mary-O composers)
    CRASH, HAT, KICK, PEDAL_HAT, QUALITY, RIDE, SNARE, Clip, T, chain, clear_of, form_yaml, frac, library, midi,
    parse, part, pitch_classes, root, tones, walk,
)

QUALITY.setdefault("6", [0, 4, 7, 9])

#: The lead: Leads/Butter without its glide, with half its vibrato and its filter an octave up.
LEAD_BACKEND = (
    "instrument_backend: {kind: surge, patch: 'Leads/Butter', "
    "patch_values: {a_portamento: -8.0, a_filter1_cutoff: 17.92496490478516}, "
    "patch_modulation: [{target: a_pitch, source: 17, depth: 0.084375}]}")
XYLOPHONE = ("instrument_backend: {kind: sfz, optional: false, "
             "sfz: '/data/audio-tools/sfz/VSCO2CE/VSCO-2-CE-SFZ/Xylophone.sfz'}")
KIT = "instrument_backend: {kind: sfz, optional: false, library_ref: drums.naked, settings: {render_timeout_s: 900}}"

#: Group gains in dB that put each voice where the auditions measured it: the lead at -28.5 dB RMS
#: alone over the band, backgrounds well under it.
GAIN = {"lead": -12.4, "sax": 1.0, "clarinet": 4.0, "xylophone": 8.0, "bones": 2.0, "piano": 3.0, "bass": 3.0,
        "kit": 10.0}

INSTRUMENTS = f"""  - {{name: lead, group: lead, program: lead_square, volume: 104, pan: 64, expression: 108, {LEAD_BACKEND}}}
  - {{name: clarinet, group: clarinet, program: clarinet, volume: 104, pan: 74, expression: 108, modulation: 96, {library("vpo.clarinet_solo_perf")}}}
  - {{name: sax, group: sax, program: tenor_sax, volume: 102, pan: 50, expression: 104, modulation: 90, {library("winds.tenor_sax")}}}
  - {{name: xylophone, group: xylophone, program: xylophone, volume: 100, pan: 84, expression: 104, {XYLOPHONE}}}
  - {{name: bones, group: bones, program: trombone, volume: 102, pan: 38, expression: 106, {library("orchestra.trombones_staccato")}}}
  - {{name: piano, group: piano, program: acoustic_grand_piano, volume: 100, pan: 44, expression: 104, {library("freepats.salamander_grand")}}}
  - {{name: bass, group: bass, program: acoustic_bass, volume: 110, pan: 64, expression: 110, {library("bass.upright")}}}
  - {{name: kit, group: kit, is_drum: true, volume: 104, pan: 64, expression: 106, {KIT}}}"""

GROUPS = "\n".join([
    chain("lead", GAIN["lead"], 150, 0.22, 1.8),
    chain("clarinet", GAIN["clarinet"], 150, 0.24, 1.8),
    chain("sax", GAIN["sax"], 90, 0.24, 1.8),
    chain("xylophone", GAIN["xylophone"], 300, 0.28, 2.0),
    chain("bones", GAIN["bones"], 80, 0.2, 1.6),
    chain("piano", GAIN["piano"], 70, 0.2, 1.6),
    chain("bass", GAIN["bass"], 35, 0.08, 1.2),
    chain("kit", GAIN["kit"], 40, 0.16, 1.4),
])

MASTER = """  master:
    chain:
      - {processor: highpass, cutoff_hz: 32}
      - {processor: compressor, threshold_db: -18.0, ratio: 2.0, attack_ms: 15.0, release_ms: 150.0, makeup_db: 1.0, knee_db: 6.0}
      - {processor: limiter, target_peak_db: -3.0, drive: 0.9, normalize: true}"""


class Band:
    """The band's clips, made with one random source so a score renders the same every time."""

    def __init__(self, rng):
        self.lead = Clip(rng, 0.003, 3, midi("E4"), midi("C6"))
        self.clarinet = Clip(rng, 0.004, 4, midi("E3"), midi("C6"))
        self.sax = Clip(rng, 0.004, 4, midi("Ab2"), midi("Eb5"))
        self.xylophone = Clip(rng, 0.0, 3, midi("F4"), midi("C7"))
        self.bones = Clip(rng, 0.003, 3, midi("E2"), midi("F4"))
        self.piano = Clip(rng, 0.004, 4, midi("C2"), midi("C6"))
        self.bass = Clip(rng, 0.003, 3, midi("E1"), midi("G3"))
        self.kit = Clip(rng, 0.003, 5, 35, 59)

    def clips(self) -> dict[str, Clip]:
        return {"lead": self.lead, "clarinet": self.clarinet, "sax": self.sax, "xylophone": self.xylophone,
                "bones": self.bones, "piano": self.piano, "bass": self.bass, "kit": self.kit}

    def tune(self) -> list[Clip]:
        return [self.lead, self.clarinet, self.sax, self.xylophone]

    def trim(self, end: F):
        for clip in self.clips().values():
            clip.trim(end)

    def parts(self) -> str:
        return "\n".join(part(f"{name}_part", name, clip) for name, clip in self.clips().items() if clip.events)

    # ---- The rhythm section --------------------------------------------------------------------------
    def ride(self, at: F, vel: int = 76, hat: bool = False):
        """A bar of swing time: the cymbal on every beat and the skip before two and four, the hat foot on
        two and four, a feathered kick. `hat` plays the time on a closed hat instead of the ride."""
        cymbal = HAT if hat else RIDE
        for beat in range(4):
            self.kit.note(at + beat, F(1, 8), cymbal, vel + (6 if beat % 2 else 0))
            self.kit.note(at + beat, F(1, 8), KICK, 38)
            if beat % 2:
                self.kit.note(at + beat, F(1, 8), PEDAL_HAT, 70)
            else:
                self.kit.note(at + beat + F(2, 3), F(1, 8), cymbal, vel - 16)

    def fill(self, at: F, vel: int = 72):
        """A triplet snare fill over beats three and four, into the next bar."""
        for j in range(6):
            self.kit.note(at + 2 + F(j, 3), F(1, 8), SNARE, vel + 4 * j)

    def push(self, at: F, chord: str, vel: int = 96, horns: bool = False):
        """The band's push: the trombones (and the clarinet and sax) hit `chord` on the and of four, the kit with them."""
        when = at + F(11, 3)
        # The tune is still holding the phrase's last note: drop any tone a step from it.
        low = clear_of(self.tune(), tones(chord, "Bb2", "F4"), when, F(1, 2))[:3]
        if low:
            self.bones.note(when, F(1, 2), low, vel)
        self.kit.note(when, F(1, 8), SNARE, vel - 4)
        self.kit.note(when, F(1, 8), KICK, vel - 8)
        if horns:
            top = clear_of([self.lead], tones(chord, "F4", "F5"), when, F(1, 2))
            if len(top) >= 2:
                self.clarinet.note(when, F(1, 2), top[-1], vel - 12)
                self.sax.note(when, F(1, 2), top[-2] - 12, vel - 16)

    def comp(self, at: F, chord: str, style: str = "charleston", vel: int = 72):
        """A bar of piano comping, clear of the tune: 'charleston' (one, and the and of two), 'whole' (a held
        voicing) or 'shout' (charleston plus the and of four)."""
        hits = {"charleston": [(F(0), F(1, 2)), (F(5, 3), F(1, 3))],
                "whole": [(F(0), F(7, 2))],
                "shout": [(F(0), F(1, 2)), (F(5, 3), F(1, 3)), (F(11, 3), F(1, 3))]}[style]
        for pos, dur in hits:
            voicing = clear_of(self.tune(), tones(chord, "F3", "E4")[:4], at + pos, dur)
            if voicing:
                self.piano.note(at + pos, dur, voicing, vel + (4 if pos else 0))

    def two_feel(self, at: F, chord: str, vel: int = 84):
        """A bar of the bass in two: the root on one, the fifth on three."""
        r = root(chord)
        self.bass.note(at, F(7, 4), r, vel + 6)
        fifth = r + 7 if r + 7 <= midi("G3") else r - 5
        self.bass.note(at + 2, F(7, 4), fifth, vel)

    def coin_turn(self, at: F, chord: str, vel: int = 80, ring: F = F(1)):
        """The coin turn on the xylophone: a triplet up `chord` on beat four, its last note lasting `ring`
        (by default into the next bar, where the old cue rang its celesta ping)."""
        ladder = tones(chord, "A5", "F6")[-3:]  # it ends on F, at home in F and in Bb
        for k, pitch in enumerate(ladder):
            self.xylophone.note(at + 3 + F(k, 3), F(1, 3) if k < len(ladder) - 1 else ring, pitch, vel + 4 * k)


def guide_tones(chord: str, previous: list[int] | None, low: str = "A3", high: str = "Bb4") -> list[int]:
    """Two tones of `chord` that carry its colour (the third and the seventh, or the third and the sixth or
    fifth for a triad), each the nearest to the voice it follows."""
    root_pc, intervals = parse(chord)
    colour = [intervals[1], intervals[3] if len(intervals) > 3 else intervals[2]]
    wanted = {(root_pc + i) % 12 for i in colour}
    pool = [p for p in range(midi(low), midi(high) + 1) if p % 12 in wanted]
    if previous is None:
        lower = pool[0]
        upper = next(p for p in pool if p > lower and p % 12 != lower % 12)
        return [lower, upper]
    voices = []
    for aim in previous:
        options = [p for p in pool if p not in voices and all(p % 12 != v % 12 for v in voices)]
        voices.append(min(options, key=lambda p: (abs(p - aim), p)))
    return sorted(voices)


def score_text(cue_id: str, title: str, description: str, notes: list[str], seed: int, bpm: int, key: str,
               end_bar: int, form: list[tuple[str, int, int]], energy: dict[str, float], prog: list[str],
               band: Band, composer: str, one_shot: bool = False, meter: str = "4/4") -> str:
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
    bed: [piano, bass, kit]
    tune: [lead, clarinet, sax, xylophone, bones]
  sections:
    - {{id: {cue_id}, form: [{", ".join(n for n, _, _ in form)}], loop: {loop}}}
"""
