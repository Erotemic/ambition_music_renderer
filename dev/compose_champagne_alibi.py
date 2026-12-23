"""Champagne Alibi: the strut of Quine's EP. See dev/quine_band.py.

    python3 dev/compose_champagne_alibi.py scores/active/champagne_alibi.music.yaml

A swing in triplets, 116 BPM: a sly verse in A minor whose bass goes down by
half steps, a bright chorus in C, a stagy middle in A flat with the voices, and
the last chorus a step higher. The guitars ring in three parts like bells.
"""
from quine_band import Band

b = Band("Champagne Alibi", 116, "C major", 20261226)

STRUT = dict(kick="X.....X..x..", snare="...X.....X..", hats="X.xX.xX.xX.x")
SHUFFLE = dict(kick="X....xX..x.x", snare="...X.....X..", hats="X.xo.xX.xo.x")
PIANO = ("X.....X.....", "...X.....X.x")

# ---- Intro: the bells and the stairs ---------------------------------------------------------------
bars = b.section("intro", "C E7/B | Am C7/G | F Fm | D7 G7")
for n, text in zip(bars, ["G5:1! E5:l C5:s G#5:1! E5:l B4:s", "A5:1! E5:l C5:s Bb4:l C5:s E5:l G5:s", "A5:1 F5:1 Ab5:1 F5:1",
                          "F#5:s D5:s A4:s D5:s F#5:s A5:s G5:1 r:1"]):
    b.tune(n, text, 108, parts=3)
    b.keys(n, "X..X..X..X..", "X.xX.xX.xX.x", 94)
    b.low(n, "R..5..R..<..", 104)
    b.strum(n, "X-----X-----", 98)
    b.drums(n, **SHUFFLE, crash=n in (1, 3))
b.fill(4, 3.0, 1 / 3)

# ---- Verse ---------------------------------------------------------------------------------------------
STAIRS = "Am | E7/G# | C7/G | D7/F# | F | C/E | D7 | G7"
VERSE = ["r:1 E4:l A4:s C5:1! B4:l A4:s", "B4:1 G#4:l E4:s D5:1! r:1", "r:1 E4:l G4:s C5:1! Bb4:l G4:s", "A4:1 F#4:l D4:s C5:1! r:1",
         "A4:l C5:s F5:1! E5:l D5:s C5:1", "G4:l C5:s E5:1! D5:l C5:s G4:1", "F#4:l A4:s D5:1 C5:l A4:s F#4:1", "G4:l B4:s D5:l F5:s E5:l D5:s B4:l G4:s"]
VERSE_2 = {1: "B4:1 G#4:l E4:s D5:1! E5:s D5:s B4:s", 3: "A4:1 F#4:l D4:s C5:1! D5:s C5:s A4:s"}


def verse(name, full):
    bars = b.section(name, STAIRS)
    for k, n in enumerate(bars):
        b.tune(n, VERSE_2.get(k, VERSE[k]) if full else VERSE[k], 102, parts=3 if full and k in (4, 5) else 1)
        b.keys(n, *PIANO, 90)
        b.low(n, "R.....5..8.<" if k % 2 else "R..5..8..5.<", 98)
        b.drums(n, **(SHUFFLE if full else STRUT), crash=full and k == 0)
        b.strum(n, "...x.....x.." if not full else "X..x.xX..x.x", 92)
    b.fill(bars[-1], 3.0, 1 / 3)


# ---- Chorus --------------------------------------------------------------------------------------------------
HOOK = ["G4:l C5:s E5:2! D5:l C5:s", "B4:1 G#4:l B4:s E5:2!", "C5:1 E5:1 G5:1! E5:l C5:s", "A4:l C5:s F5:1 Ab4:l C5:s F5:1",
        "G4:l C5:s E5:2! G5:1", "E5:1 G5:l E5:s C#5:2!", "F#5:l E5:s D5:1 B4:l D5:s F5:1", "E5:l D5:s C5:l A4:s G4:l A4:s B4:l D5:s"]
END = "E5:1 C5:l G4:s C5:1! r:1"
CHORUS = "C | E7/B | Am C7/G | F Fm | C/G | A7 | D7 G7 | "


def chorus(name, voices, parts):
    bars = b.section(name, CHORUS + "C G7 | " + CHORUS + "C")
    for k, n in enumerate(bars):
        text = END if k == 15 else HOOK[k % 8]
        b.tune(n, text, 108, parts=parts if k < 8 else 3)
        if voices and k % 4 in (1, 3) and k != 15:
            b.choir(n, {1: "r:2 E5:1 E5:1", 3: "C5:2 C5:2", 5: "r:2 C#5:1 C#5:1", 7: "C5:2 B4:2"}[k % 8], 112, gate=0.8)
        b.keys(n, "X..X..X..X..", "X.xX.xX.xX.x", 94)
        b.low(n, "R..R.5R..5.<", 102)
        b.strum(n, "X..X.xX..X.x", 100)
        b.drums(n, **SHUFFLE, crash=k % 4 == 0)
    b.fill(bars[7], 3.0, 1 / 3)
    b.fill(bars[-1], 2.0, 1 / 3)


verse("verse_1", full=False)
verse("verse_2", full=True)
chorus("chorus_1", voices=False, parts=1)

# ---- Middle: the stage goes dark; the voices and the bells trade ----------------------------------------------
MIDDLE = [("Eb5:1 Eb5:l Eb5:s C5:2", None), (None, "Bb4:s Eb5:s G5:s Bb4:s Eb5:s G5:s G5:1! r:1"), ("Ab4:1 Ab4:l C5:s F5:2", None),
          (None, "C5:s E5:s G5:s C5:s E5:s G5:s Bb4:1! r:1"), ("F5:1 F5:l F5:s Db5:2", "r:3 Ab4:s Db5:s F5:s"),
          ("Eb5:1 Eb5:l Eb5:s C5:2", "r:3 Ab4:s C5:s Eb5:s"), ("D5:1 F5:1 Ab5:1 F5:1", "D5:1 F5:1 Ab5:1 F5:1"),
          ("G5:2 B4:2", "G5:s F5:s D5:s B4:s D5:s F5:s G5:s F5:s D5:s B4:s A4:s G4:s")]
bars = b.section("middle", "Ab | Eb/G | Fm | C7/E | Db | Ab/C | Bb7 | G7")
for k, n in enumerate(bars):
    words, bells = MIDDLE[k]
    if words:
        b.choir(n, words, 116, gate=0.75)
    if bells:
        b.tune(n, bells, 104, parts=3 if k in (1, 3, 6) else 1)
    b.keys(n, "X..X..X..X..", "X..X..X..X..", 88)
    b.low(n, "R.....5.....", 94)
    b.drums(n, "X.....X.....", toms="......X..X.X" if k % 2 else "", hats="X..X..X..X..", crash=k in (0, 4))
    if k >= 4:
        b.strum(n, "X-----------", 90)
b.fill(bars[-1], 1.0, 1 / 3)

# ---- Solo: over the stairs, then over the chorus --------------------------------------------------------------------
SOLO = ["E5:1.0! C5:l A4:s E5:s D5:s C5:s A4:1", "G#4:s B4:s D5:s E5:1! G#5:1! E5:1", "G5:1! E5:l C5:s Bb4:s C5:s E5:s G5:1", "F#5:s D5:s A4:s F#5:s D5:s A4:s C5:1 A5:1!",
        "A5:l F5:s C5:l F5:s A4:s C5:s F5:s A5:1", "G5:l E5:s C5:l E5:s G4:s C5:s E5:s G5:1", "F#5:s E5:s D5:s C5:s B4:s A4:s F#4:s A4:s C5:s D5:1", "B4:s D5:s F5:s D5:s F5:s G5:s F5:1! D5:1",
        "E5:2! G5:1 E5:1", "D5:1 B4:1 G#5:2!", "A5:1! E5:1 G5:l E5:s C5:1", "A5:s F5:s C5:s A5:s F5:s C5:s Ab5:s F5:s C5:s Ab5:1",
        "G5:s E5:s C5:s G5:s E5:s C5:s E5:s C5:s G4:s C5:1", "E5:1 G5:1 A5:2!", "F#5:1 A5:1 F5:1 D5:1", "E5:l D5:s C5:l G4:s E5:l D5:s G#5:1!"]
bars = [*b.section("solo", STAIRS), *b.section("bell_solo", CHORUS + "C E7")]
for k, n in enumerate(bars):
    b.tune(n, SOLO[k].replace("1.0", "1"), 110, parts=1 if k < 8 else 3)
    b.keys(n, *(PIANO if k < 8 else ("X..X..X..X..", "X.xX.xX.xX.x")), 88)
    b.low(n, "R..5..8..5.<", 100)
    b.strum(n, "X..x.xX..x.x", 94)
    b.drums(n, **SHUFFLE, crash=k % 8 in (0, 4))
b.fill(bars[7], 3.0, 1 / 3)
b.fill(bars[-1], 2.0, 1 / 3)

b.shift = 2
chorus("last_chorus", voices=True, parts=3)

# ---- Ending: down the stairs, a stop, and a wink ---------------------------------------------------------------------------
bars = b.section("ending", "F Fm | C/G A7 | D7 G7 | C E7/B | C6 | C6")
for k, (n, text) in enumerate(zip(bars, ["A4:l C5:s F5:1 Ab4:l C5:s F5:1", "E5:1 G5:l E5:s C#5:2!", "F#5:l E5:s D5:1 B4:l D5:s F5:1", "E5:1 E5:1 E5:1 D5:1"])):
    b.tune(n, text, 110, parts=3)
    b.keys(n, "X..X..X..X..", "X.xX.xX.xX.x" if k < 3 else "X..X..X..X..", 96)
    b.low(n, "R..R.5R..5.<" if k < 3 else "R..R..R..R..", 104)
    b.strum(n, "X..X.xX..X.x" if k < 3 else "X..X..X..X..", 104)
    b.drums(n, **SHUFFLE, crash=k == 0)
b.choir(bars[3], "E5:1 E5:1 E5:1 D5:1", 116, gate=0.7)
b.fill(bars[3], 3.0, 1 / 3)
n = bars[4]
b.crash(n)
b.tune(n, "r:1 G4:l A4:s C5:l E5:s G5:1!", 100)
b.strum(n, "X...........", 112)
b.low(n, "R...........", 106)
b.keys(n, "X...........", "X...........", 100)
n = bars[5]
b.crash(n)
b.strum(n, "X...........", 116)
b.low(n, "R...........", 110)
b.keys(n, "X...........", "X...........", 106)
b.choir(n, "C5:1 r:3", 116, gate=0.5)
b.tune(n, "C5:l r:s r:3", 112, parts=3)
b.write("A swinging strut: a sly verse in A minor over a bass that goes down by half steps, a bright chorus in C, a stagy middle "
        "for the voices, and guitars that ring in three parts like bells.", lead_drive=5.0, delay_beats=1 / 3,
        gains={"bass": 8.5, "piano": 2.5, "men": 5.5, "women": 7.0})
