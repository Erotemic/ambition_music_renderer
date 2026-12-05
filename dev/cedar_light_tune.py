"""The Cedar Light tune, shared by its cues: an original AABB fiddle tune in D.

dev/compose_cedar_light_guitar_study.py plays it on a flatpicked guitar;
dev/compose_cedar_light_many_rooms.py walks it through the rooms of a lodge.
Pitches are the guitar's sounding pitch (an octave under the written tune).
"""

from __future__ import annotations

from fractions import Fraction as F

E = F(1, 2)
A_CHORDS = ["D", "G", "D", "A", "D", "G", "A", "D"]
B_CHORDS = ["G", "D", "Bm", "A", "G", "D", "A", "D"]


def eighths(names: str):
    """Eight eighth notes from a space-separated string; '-' ties the previous note over."""
    out = []
    for i, tok in enumerate(names.split()):
        if tok == "-":
            at, length, name = out[-1]
            out[-1] = (at, length + E, name)
        else:
            out.append((i * E, E, tok))
    return out


#: The A part (sounding pitch; a flatpicked guitar sits an octave under the written tune).
A_PART = [
    eighths("D3 E3 F#3 A3 B3 A3 F#3 E3"),
    eighths("D3 B2 G2 B2 D3 G3 B3 G3"),
    eighths("A3 - F#3 A3 D4 - A3 F#3"),
    eighths("E3 F#3 E3 C#3 A2 - E3 -"),
    eighths("D3 E3 F#3 A3 B3 D4 B3 A3"),
    eighths("G3 F#3 E3 D3 B2 D3 G3 B3"),
    eighths("A3 G3 F#3 E3 C#3 E3 A2 C#3"),
    eighths("D3 - F#3 A3 D3 - - -"),
]
B_PART = [
    eighths("B3 - D4 B3 G3 A3 B3 D4"),
    eighths("F#4 - E4 D4 A3 B3 A3 F#3"),
    eighths("B3 C#4 D4 F#4 B4 - F#4 D4"),
    eighths("E4 F#4 E4 C#4 A3 - C#4 -"),
    eighths("B3 D4 G4 D4 B3 G3 A3 B3"),
    eighths("A3 F#3 D3 F#3 A3 D4 F#4 D4"),
    eighths("E4 D4 C#4 B3 A3 C#4 E4 C#4"),
    eighths("D4 - A3 F#3 D3 - - -"),
]
