"""The Wet Whistle's card-table band: what the poker cues share.

The saloon in the Frontier dimension keeps a band by the card table: an
upright honky-tonk piano, a boom-chick guitar, an upright bass, brushes, and
whoever sits in on the tune (a fiddle, a chromatic harmonica, a banjo, a
harmon-muted trumpet). The poker cues (dev/compose_poker_*.py) build on this
module, so the band sounds the same at every hand, and each composer holds
only its own music.

The generic note and chord helpers come from hylbert_band (a Clip, chord
symbols, swing); this module adds the saloon's own accompaniment patterns.
Times are in beats from bar 1.
"""

from __future__ import annotations

from fractions import Fraction as F

from hylbert_band import (CRASH, HAT, KICK, PEDAL_HAT, RIDE, SIDE, SNARE, Clip, approach, clear_of, is_tone,
                          midi, nearest_tone, parse, root, tones)

#: Sample paths the catalog does not name yet.
HARMONICA = "**/VCSL-1.2.2-RC/Aerophones/Free Aerophones/Harmonica-Hohner-Super64 - Normal.sfz"
HARMON_TRUMPET = "**/VSCO-2-CE-SFZ/TrumpetHarmonMuteSus.sfz"
TWANG = "**/Shinyguitar/Shinyguitar/Programs/electric_one.sfz"
CLAPS = "**/VCSL-1.2.2-RC/Idiophones/Struck Idiophones/Claps.sfz"
#: The VCSL claps: two takes on keys 60 and 61.
CLAP_KEYS = (60, 61)
#: A saloon's back room: the very top rolled off, a short wooden room.
BACK_ROOM = "        - {processor: lowpass, cutoff_hz: 9000}\n"


def glob(pattern: str) -> str:
    return f"instrument_backend: {{kind: sfz, optional: false, sfz_glob: '{pattern}', settings: {{fold_to_range: false}}}}"


def chord_voicing(chord: str, low: str, high: str, count: int = 3) -> list[int]:
    """The chord's lowest `count` tones from `low` up, root first where it fits."""
    return tones(chord, low, high)[:count]


def fifth(chord: str, low: str, high: str = "D3") -> int:
    """The chord's own fifth (diminished in a diminished chord) above its
    root from `low`, or the octave below where it would pass `high`."""
    r = root(chord, low)
    up = r + parse(chord)[1][2]
    return up if up <= midi(high) else up - 12


def boom_chick(guitar: Clip, at: F, chord: str, vel: int = 70, late=F(2, 3), push: bool = False):
    """A bar of boom-chick on the guitar: a bass string on one and three (the
    root, then the fifth), a strum on two and four, and with `push` a light
    upstroke on the last offbeat into the next bar."""
    r = root(chord, "E2")
    strum = chord_voicing(chord, "G3", "E4", 4)
    for beat in range(4):
        if beat % 2 == 0:
            guitar.note(at + beat, F(3, 4), r if beat == 0 else fifth(chord, "E2"), vel + 4)
        else:
            # A strum is a quick roll, low string first.
            for i, p in enumerate(strum):
                guitar.note(at + beat + F(i, 96), F(1, 2), p, vel - 4 - 2 * i)
    if push:
        for i, p in enumerate(reversed(strum[:3])):
            guitar.note(at + 3 + late + F(i, 96), F(1, 4), p, vel - 18)


def two_beat(bass: Clip, at: F, chord: str, next_chord: str, vel: int = 82, beats: int = 4):
    """A bar of two-beat bass: the root on one, the fifth on three; a bar of
    another length plays the root on one and the fifth on its last group."""
    bass.note(at, F(7, 4), root(chord, "E1"), vel)
    bass.note(at + (2 if beats == 4 else beats - 2), F(7, 4), fifth(chord, "E1"), vel - 6)


def walk_bar(bass: Clip, at: F, chord: str, next_chord: str, vel: int = 80, chromatic: bool = False):
    """Four quarters: root, two chord tones, and a step into the next root:
    a tone of this chord next to it, or with `chromatic` (into a new chord,
    at a phrase's turn) the half step below it."""
    r = root(chord, "E1")
    others = [p for p in tones(chord, "E1", "D3") if p != r and p > r]
    nxt = root(next_chord, "E1")
    if chromatic and next_chord != chord:
        lead = nxt - 1 if abs(nxt - 1 - r) < 12 else nxt + 1
    else:
        lead = approach(nxt, chord)
    line = [r, others[0] if others else r + 7, others[1] if len(others) > 1 else r + 12, lead]
    for beat, p in enumerate(line):
        p = p + 12 if p < midi("E1") else p - 12 if p > midi("G3") else p
        bass.note(at + beat, F(9, 10), p, vel + (6 if beat == 0 else 0))


def shell(chord: str, low: str = "F3", high: str = "E4") -> list[int]:
    """A shell voicing: the chord's third and seventh (its fifth for a triad,
    its sixth for a sixth chord), the nearest pair inside the range."""
    r, intervals = parse(chord)
    third = intervals[1]
    top = intervals[3] if len(intervals) > 3 else intervals[2]
    pcs = {(r + third) % 12, (r + top) % 12}
    found = [p for p in range(midi(low), midi(high) + 1) if p % 12 in pcs]
    return found[:2]


def honky_chops(piano: Clip, at: F, chord: str, tune: list[Clip], vel: int = 56, late=F(2, 3)):
    """The piano's right hand behind a tune: short chords on the offbeats of
    two and four, clear of the tune's notes."""
    for beat in (1, 3):
        comp = clear_of(tune, chord_voicing(chord, "G4", "G5", 3), at + beat + late, F(1, 4))
        if comp:
            piano.note(at + beat + late, F(1, 4), comp, vel)


def stride_left(piano: Clip, at: F, chord: str, vel: int = 70, tune: list[Clip] | None = None):
    """The piano's left hand in stride: a low octave on one and three, a mid
    chord on two and four."""
    r = root(chord, "E1")
    for beat in range(4):
        if beat % 2 == 0:
            low = r if beat == 0 else fifth(chord, "E1", "G2")
            if low + 12 > midi("C3"):
                low -= 12
            piano.note(at + beat, F(2, 3), [low, low + 12], vel)
        else:
            mid = chord_voicing(chord, "F3", "E4", 3)
            if tune:
                mid = clear_of(tune, mid, at + beat, F(1, 2))
            if mid:
                piano.note(at + beat, F(1, 2), mid, vel - 12)


def train_beat(kit: Clip, at: F, vel: int = 52, late=F(2, 3), ride: bool = False, beats: int = 4):
    """A bar of brushed train beat: the side stick on two and four, swung
    hat eighths, and a soft kick on one and three."""
    cymbal = RIDE if ride else HAT
    for beat in range(beats):
        kit.note(at + beat, F(1, 8), cymbal, vel - 6)
        kit.note(at + beat + late, F(1, 8), cymbal, vel - 16)
        if beat % 2 == 1:
            kit.note(at + beat, F(1, 8), SIDE, vel + 8)
        else:
            kit.note(at + beat, F(1, 8), KICK, vel - 2)


def banjo_roll(banjo: Clip, at: F, beats: int, chord: str, top: int, vel: int = 60):
    """A forward roll under a held note: eighths through the chord's tones
    below `top`, the thumb's drone on the off-beats."""
    pool = [p for p in tones(chord, "D3", "C5") if p < top][-3:] or [top - 12]
    pattern = [pool[0], pool[-1], pool[len(pool) // 2], pool[-1]]
    for i in range(int(beats * 2)):
        banjo.note(at + F(i, 2), F(1, 2), pattern[i % len(pattern)], vel - (6 if i % 2 else 0))


__all__ = [
    "BACK_ROOM", "CLAPS", "CLAP_KEYS", "CRASH", "HARMONICA", "HARMON_TRUMPET", "HAT", "KICK", "PEDAL_HAT", "RIDE",
    "SIDE", "SNARE", "TWANG", "Clip", "banjo_roll", "boom_chick", "chord_voicing", "clear_of", "fifth", "glob",
    "honky_chops", "is_tone",
    "midi", "nearest_tone", "parse", "root", "shell", "stride_left", "tones", "train_beat", "two_beat", "walk_bar",
]
