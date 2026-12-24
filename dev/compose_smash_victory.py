"""The winner's fanfares of Super Smash Siblings: one tune, arranged for six bands. Writes their scores:

    python3 dev/compose_smash_victory.py scores/active

A match ends, the stage theme stops, and the winner's fanfare plays once over the results card, which
stays for six seconds. The tune is the stage theme's own two-bar call (D A C D, D C A), so it sounds like
the end of that song; the second bar climbs instead of falling, and lands on a held chord.

  1  Dm     the call
  2  Bb C   the answer, climbing
  3  D      the landing, held to the end (D minor for the shadow band)

Which fighter gets which is data in the game (`winner_music` in `smash_rules.ron`).
"""
from __future__ import annotations

import random
import sys
from fractions import Fraction as F
from pathlib import Path

from hylbert_band import Clip, T, chain, library, midi, part, tones
from mary_o_band import GUITAR, KIT, score_text
from score_record import write_score

OUT = Path(sys.argv[1])
H, Q = F(1, 2), F(1, 4)
KICK, SNARE, HAT, CRASH = 36, 38, 42, 49

#: The tune: (beat from bar 1, length, note).
CALL = [(F(0), H, "D4"), (H, H, "A4"), (F(1), F(1), "C5"), (F(2), H, "D5"), (F(5, 2), H, "C5"), (F(3), F(1), "A4")]
CLIMB = [(F(4), H, "Bb4"), (F(9, 2), H, "D5"), (F(5), F(1), "F5"), (F(6), H, "E5"), (F(13, 2), H, "G5"), (F(7), F(1), "A5")]
LANDING, HELD = T(3), F(4)
#: The chords under it: (beat, length, chord).
CHORDS = [(F(0), F(4), "Dm"), (F(4), F(2), "Bb"), (F(6), F(2), "C")]


def glock() -> str:
    return ("instrument_backend: {kind: sfz, optional: false, sfz_glob: '**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/"
            "Glockenspiel.sfz', settings: {fold_to_range: false}}")


def stack(name: str, gain_db: float, hp: int) -> str:
    """The distorted amp of Glider Gun: a drive pedal into a loud preamp."""
    return f"""    {name}:
      chain:
        - processor: pedalboard
          effects:
            - {{effect: gain, gain_db: 14.0}}
            - {{effect: compressor, threshold_db: -24.0, ratio: 2.4, attack_ms: 6.0, release_ms: 90.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gxts9#ts9sim
          binary: lv2apply
          channel_mode: dual_mono
          wet_mix: 0.62
          params: {{fslider0_: -3.0, fslider1_: 720.0, fslider2_: 0.8, BYPASS: 1.0}}
        - processor: lv2
          plugin_uri: http://guitarix.sourceforge.net/plugins/gx_jcm800pre_st#_jcm800pre_st
          binary: lv2apply
          wet_mix: 0.66
          params: {{P6v: 0.82, Middle: 0.56, Bass: 0.56, Treble: 0.6, WET_DRY: 66.0, GAIN: -1.0}}
        - {{processor: highpass, cutoff_hz: {hp}}}
        - {{processor: lowpass, cutoff_hz: 6200}}
        - {{processor: reverb, wet: 0.12, decay_seconds: 1.3}}
        - {{processor: gain, gain_db: {gain_db}}}"""


class Ensemble:
    """Named players, each a clip, an instrument and a mix chain."""

    def __init__(self, seed: int):
        self.rng = random.Random(seed)
        self.players: dict[str, Clip] = {}
        self.instruments: list[str] = []
        self.groups: list[str] = []

    def add(self, name: str, program: str, backend: str, gain: float, pan: int = 64, hp: int = 60, wet: float = 0.16,
            decay: float = 1.5, drum: bool = False, group: str | None = None, extra: str = "") -> Clip:
        kind = "is_drum: true" if drum else f"program: {program}"
        self.instruments.append(f"  - {{name: {name}, group: {name}, {kind}, volume: 108, pan: {pan}, expression: 112, {extra}{backend}}}")
        self.groups.append(group or chain(name, gain, hp, wet, decay))
        self.players[name] = Clip(self.rng, 0.0 if drum else 0.004, 3)
        return self.players[name]

    def parts(self) -> str:
        for clip in self.players.values():
            clip.trim(T(4))
        return "\n".join(part(f"{name}_part", name, clip) for name, clip in self.players.items() if clip.events)


def tune(clip: Clip, vel: int, octave: int = 0, gate=F(9, 10), last: str | None = "D5", rows=None):
    """The tune, each note a little detached, and `last` held over the landing."""
    for at, length, note in rows or CALL + CLIMB:
        clip.note(at, length * gate, midi(note) + 12 * octave, vel + (6 if at % 1 == 0 else 0))
    if last:
        clip.note(LANDING, HELD, midi(last) + 12 * octave, vel + 12)


def bass(clip: Clip, vel: int, low: str = "D2", step=F(1), gate=F(4, 5)):
    """Roots, `step` beats apart, and the root held at the landing."""
    lo = midi(low)
    for at, length, chord in CHORDS:
        r = next(p for p in tones(chord, lo - 5, lo + 11) if p % 12 == midi({"Dm": "D2", "Bb": "Bb1", "C": "C2"}[chord]) % 12)
        for i in range(int(length / step)):
            clip.note(at + i * step, step * gate, r, vel + (8 if i == 0 else 0))
    clip.note(LANDING, HELD, lo, vel + 12)


def chords(clip: Clip, vel: int, low: str, high: str, hits=(0, F(3, 2), 3), last: str = "D", size: int = 3, hold: bool = False):
    """The harmony: held, or struck on `hits` of each bar."""
    for at, length, chord in CHORDS:
        voicing = tones(chord, low, high)[:size]
        if hold:
            clip.note(at, length * F(19, 20), voicing, vel)
            continue
        for hit in hits:
            bar = T(1) if at < 4 else T(2)
            if at <= bar + hit < at + length:
                clip.note(bar + F(hit), H, voicing, vel)
    clip.note(LANDING, HELD, tones(last, low, high)[:size], vel + 12)


def beat(kit: Clip, vel: int, hats=H, snares=(1, 3)):
    """Two bars of a kit, a snare fill into the landing, and the landing."""
    for bar in (T(1), T(2)):
        for k in (0, F(3, 2), 2):
            kit.note(bar + F(k), F(1, 8), KICK, vel + 12)
        if hats:
            for i in range(int(4 / hats)):
                kit.note(bar + i * hats, F(1, 8), HAT, vel - (14 if i % 2 else 2))
        for s in snares:
            kit.note(bar + s, F(1, 8), SNARE, vel + 8)
    for i in range(4):
        kit.note(T(2) + 3 + Q * i, F(1, 8), SNARE, vel - 6 + 6 * i)
    kit.note(LANDING, F(1, 2), KICK, vel + 18)
    kit.note(LANDING, F(3), CRASH, vel + 10)


def timpani(timp: Clip, vel: int):
    for at, note in [(0, "D3"), (2, "A2"), (3, "A2"), (4, "Bb2"), (6, "C3")]:
        timp.note(F(at), F(1), midi(note), vel)
    for i in range(4):
        timp.note(T(2) + 3 + Q * i, Q, midi("A2"), vel - 12 + 6 * i)
    timp.note(LANDING, F(3), midi("D3"), vel + 12)


# ---- The bands -------------------------------------------------------------------------------------------
def house(e: Ensemble):
    trumpets = e.add("trumpets", "trumpet", library("orchestra.trumpets_staccato"), 9, 82, 120)
    tune(trumpets, 98, last=None)
    top = e.add("trumpets_held", "trumpet", library("orchestra.trumpets_sustain"), 5, 82, 120)
    top.note(LANDING, HELD, [midi("A4"), midi("D5"), midi("F#5")], 108)
    horns = e.add("horns", "french_horn", library("orchestra.horns_sustain"), -2, 70, 90)
    chords(horns, 84, "D3", "D4", hold=True)
    trombones = e.add("trombones", "trombone", library("orchestra.trombones_staccato"), 5, 44, 60)
    chords(trombones, 90, "A2", "G3")
    violins = e.add("violins", "string_ensemble_1", library("strings.violins_1_staccato"), 7, 88, 160)
    tune(violins, 86, octave=1, last=None)
    strings = e.add("strings", "string_ensemble_1", library("vpo.strings"), -5, 56, 60)
    strings.note(LANDING, HELD, tones("D", "D3", "A5"), 92)
    low = e.add("tuba", "tuba", library("orchestra.tuba_sustain"), 3, 40, 36)
    bass(low, 90, step=F(2))
    timpani(e.add("timp", "timpani", library("vpo.timpani_hit"), 7, 56, 40), 88)
    cymbal = e.add("kit", "", KIT, 9, 64, 40, drum=True)
    for i in range(4):
        cymbal.note(T(2) + 3 + Q * i, F(1, 8), SNARE, 70 + 7 * i)
    cymbal.note(LANDING, F(3), CRASH, 100)


def rock(e: Ensemble):
    lead = e.add("lead", "distortion_guitar", GUITAR, 0, group=stack("lead", 2.0, 120))
    tune(lead, 104)
    # The answer is a bend's worth of extra notes: he shows off.
    for i, note in enumerate(["D5", "F5", "G5", "A5"]):
        lead.note(LANDING + F(1) + i * Q, Q, midi(note), 100)
    lead.note(LANDING + 2, F(2), midi("D6"), 112)
    rhythm = e.add("rhythm", "distortion_guitar", GUITAR, 0, group=stack("rhythm", -2.0, 85))
    for at, length, chord in CHORDS:
        r = {"Dm": midi("D3"), "Bb": midi("Bb2"), "C": midi("C3")}[chord]
        for i in range(int(length * 2)):
            rhythm.note(at + i * H, H * F(3, 5), [r, r + 7], 88 + (12 if i % 3 == 0 else 0))
    rhythm.note(LANDING, HELD, [midi("D3"), midi("A3"), midi("D4")], 112)
    low = e.add("bass", "picked_bass", library("bass.growly"), 8, 64, 38, wet=0.0)
    bass(low, 96, step=H)
    beat(e.add("kit", "", library("drums.muldjord"), 6, 64, 36, wet=0.08, drum=True), 92)


def shanty(e: Ensemble):
    # Long and short: a jig's lilt on the same tune.
    lilt = [(at if at % 1 == 0 else at + F(1, 6), length if length == 1 else (F(2, 3) if at % 1 == 0 else F(1, 3)), n)
            for at, length, n in CALL + CLIMB]
    fiddle = e.add("fiddle", "fiddle", library("vpo.violin_solo_perf"), 20, 80, 180)
    tune(fiddle, 98, rows=lilt)
    squeeze = e.add("squeeze", "accordion", "instrument_backend: {kind: sfz, optional: false, sfz_glob: "
                    "'**/Weresax/Weresax/Programs/saxcordion.sfz', settings: {fold_to_range: false}}", -4, 44, 110,
                    extra="controls: {1: 120}, ")
    tune(squeeze, 88, rows=lilt)
    chords(squeeze, 74, "F3", "D4", hits=(1, 3))
    banjo = e.add("banjo", "banjo", library("folk.banjo"), 1, 36, 120)
    for at, length, chord in CHORDS:
        voicing = tones(chord, "D3", "D5")
        for i in range(int(length * 3)):
            banjo.note(at + i * F(1, 3), F(1, 3), voicing[[0, 2, 3][i % 3]], 84 + (10 if i % 3 == 0 else 0))
    banjo.note(LANDING, HELD, tones("D", "D3", "A4"), 104)
    crew = e.add("crew", "choir_aahs", library("vpo.choir_male"), 3, 64, 80, wet=0.2)
    crew.note(LANDING, HELD, [midi("D3"), midi("A3"), midi("D4")], 112)
    bass(e.add("bass", "acoustic_bass", library("bass.upright"), 6, 60, 40), 96, low="D2")
    feet = e.add("feet", "", library("orchestra.bass_drum"), 4, 64, 36, drum=True)
    for i in range(9):
        feet.note(F(i), H, 60, 100 if i % 2 == 0 else 76)


def scholars(e: Ensemble):
    flute = e.add("flute", "flute", library("vpo.flute_solo_perf"), 14, 80, 200)
    tune(flute, 92, octave=1, last="F#5")
    clarinet = e.add("clarinet", "clarinet", library("vpo.clarinet_solo_perf"), 12, 50, 120)
    tune(clarinet, 90, last="A4")
    bells = e.add("bells", "glockenspiel", glock(), 7, 84, 300, wet=0.25, decay=2.0)
    for at, length, note in CALL + CLIMB:
        if length == 1:
            bells.note(at, length, midi(note) + 24, 80)
    bells.note(LANDING, HELD, [midi("D6"), midi("A6")], 86)
    harp = e.add("harp", "orchestral_harp", library("folk.harp"), 7, 40, 70, wet=0.22, decay=2.0)
    for at, length, chord in CHORDS:
        voicing = tones(chord, "D3", "D5")
        for i in range(int(length * 2)):
            harp.note(at + i * H, F(1), voicing[[0, 2, 4, 2][i % 4]], 84)
    for i, p in enumerate(tones("D", "D3", "D6")):
        harp.note(LANDING + F(i, 12), HELD - F(i, 12), p, 92)
    celli = e.add("celli", "cello", library("strings.celli"), 1, 46, 50)
    bass(celli, 80, low="D2", step=F(2), gate=F(19, 20))
    strings = e.add("strings", "string_ensemble_1", library("vpo.strings"), -7, 60, 100, wet=0.24)
    strings.note(LANDING, HELD, tones("D", "D3", "D5"), 80)


def machines(e: Ensemble):
    keys = e.add("keys", "electric_piano_1", library("epiano.rhodes"), 5, 60, 120)
    tune(keys, 104, octave=1, gate=F(3, 5), last="D5")
    saw = e.add("saw", "string_ensemble_2", library("strings.cyborg"), -1, 64, 110)
    tune(saw, 98, gate=F(4, 5), last="D5")
    # The arpeggio never stops, not even on the last chord: they are machines.
    arp = e.add("arp", "electric_piano_1", library("epiano.rhodes"), -1, 88, 200)
    for at, length, chord in [*CHORDS, (LANDING, F(3), "D")]:
        voicing = tones(chord, "D4", "D5")[:3]
        for i in range(int(length * 4)):
            arp.note(at + i * Q, Q * F(4, 5), voicing[i % 3], 78 + (10 if i % 4 == 0 else 0))
    arp.note(LANDING + 3, F(1), midi("D6"), 92)
    bells = e.add("bells", "glockenspiel", glock(), 5, 84, 300, wet=0.2)
    for i, note in enumerate(["D6", "F#6", "A6"]):
        bells.note(LANDING + F(i, 4), F(3), midi(note), 84)
    bass(e.add("bass", "picked_bass", library("bass.growly"), 6, 64, 38, wet=0.0), 98, step=H, low="D2")
    beat(e.add("kit", "", KIT, 6, 64, 36, wet=0.06, drum=True), 88, hats=Q)


def shadow(e: Ensemble):
    # The same call an octave down, and it lands in the minor.
    trombones = e.add("trombones", "trombone", library("orchestra.trombones_sustain"), 10, 44, 50)
    tune(trombones, 96, octave=-1, last="D5")
    harpsichord = e.add("harpsichord", "harpsichord", "instrument_backend: {kind: sfz, optional: false, sfz_glob: "
                        "'**/Zithers/Harpsichord, French.sfz', settings: {fold_to_range: false}}", 15, 82, 120)
    tune(harpsichord, 100, last=None)
    for i in range(6):
        harpsichord.note(LANDING + F(i, 6), F(1, 6), midi("D5"), 74 + 6 * i)
    harpsichord.note(LANDING + 1, F(3), midi("D5"), 112)
    choir = e.add("choir", "choir_aahs", library("vpo.choir_male"), 1, 64, 70, wet=0.26, decay=2.2)
    chords(choir, 88, "D3", "D4", hold=True, last="Dm")
    celli = e.add("celli", "cello", library("strings.celli_staccato"), 2, 50, 50)
    bass(celli, 92, low="D2", step=H, gate=F(3, 5))
    basses = e.add("basses", "contrabass", library("strings.basses"), 2, 60, 34)
    bass(basses, 88, low="D2", step=F(2), gate=F(19, 20))
    timpani(e.add("timp", "timpani", library("vpo.timpani_hit"), 6, 56, 36, wet=0.22), 98)


BANDS = {
    "house": (house, 152, "a full orchestra: trumpets call, strings double, timpani and a held D major"),
    "rock": (rock, 160, "distorted guitars, bass and kit, with a run up to a high D: the Director's"),
    "shanty": (shanty, 144, "fiddle, squeezebox, banjo, stamping feet and a crew that sings the last chord"),
    "scholars": (scholars, 138, "flute and clarinet over a harp and cellos, with bells on the long notes"),
    "machines": (machines, 160, "electric piano and synth strings, over an arpeggio that does not stop"),
    "shadow": (shadow, 144, "low brass, a harpsichord and a male choir, landing in D minor"),
}

for index, (name, (arrange, bpm, about)) in enumerate(BANDS.items()):
    seed = 2026122400 + index
    ensemble = Ensemble(seed)
    arrange(ensemble)
    cue = f"smash_victory_{name}"
    names = list(ensemble.players)
    write_score(OUT / f"{cue}.music.yaml", score_text(
        cue, f"Smash Victory ({name.title()})",
        f"The winner's fanfare over the results card of a Smash match: {about}.",
        [f"A one-shot: 3 bars at {bpm} BPM, {12 * 60 / bpm:.1f} s; the last chord is held to the end.",
         "The first bar is the call of the stage theme (super_smash_siblings_theme); the climb and the landing are new."],
        seed, bpm, "D minor", 4, [("win", 1, 4)], {"win": 0.95}, ["Dm", "Bb", "D"], ensemble,
        "compose_smash_victory.py", one_shot=True, section_id=cue,
        instruments="\n".join(ensemble.instruments), groups="\n".join(ensemble.groups), layers=(names[1:], names[:1])))
    print(f"wrote {cue}")
