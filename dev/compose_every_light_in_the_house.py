"""Every Light in the House: the slow anthem of Quine's EP. See dev/quine_band.py.

    python3 dev/compose_every_light_in_the_house.py scores/active/every_light_in_the_house.music.yaml

A slow beat in triplets, 68 BPM, for a crowd that sways. D major, and the last
chorus in E major. The lead guitar sings the verse over the piano, the whole
band comes in with the chorus, and the solo is a second tune, not a run of notes.
The voices sing only in the chorus and the bridge.
"""
from quine_band import Band

b = Band("Every Light in the House", 68, "D major", 20261227)

SOFT = dict(kick="X.....x.....", hats="X.xX.xX.xX.x", snare="...x.....x..", vel=-10)
SWAY = dict(kick="X....xX..x..", snare="...X.....X..", hats="XxxXxxXxxXxx")
WIDE = dict(kick="X....xX.xx..", snare="...X.....X..", ride="XxxXxxXxxXxx")

# ---- Intro: the last line of the chorus, on three guitars ------------------------------------------------
bars = b.section("intro", "G Gm | D/A A7")
for n, text in zip(bars, ["G5:2! F5:l D5:s Bb4:1", "A4:l D5:s F#5:1! E5:1 C#5:1"]):
    b.tune(n, text, 106, parts=3)
    b.keys(n, "X-----X-----", "XxxXxxXxxXxx", 92, roll=True)
    b.low(n, "R-----R-----", 98)
    b.strum(n, "X-----X-----", 94)
    b.drums(n, **SWAY, crash=n == 1)
b.fill(2, 3.0, 1 / 6)

# ---- Verse -------------------------------------------------------------------------------------------------
VERSE = ["r:l F#4:s A4:1 D5:1! C#5:l B4:s", "A4:2! F#4:s A4:s C#5:s E5:1", "r:l D4:s F#4:1 B4:1! A4:l G4:s", "F#4:2! D4:s F#4:s A4:s D5:1",
         "r:l G4:s B4:1 D5:1 G5:l! F#5:s", "F#5:1 D5:1 A4:1! F#4:s A4:s D5:s", "r:l E4:s G4:1 B4:1 D5:l B4:s", "C#5:s E5:s A4:s C#5:s E5:s G5:s E5:1! C#5:1"]
VERSE_BARS = "D | D/C# | Bm | Bm/A | G | D/F# | Em7 | A7"
bars = b.section("verse", VERSE_BARS)
for k, n in enumerate(bars):
    b.tune(n, VERSE[k], 98, parts=2 if k in (4, 5) else 1)
    b.keys(n, "X-----X-----", "XxxXxxXxxXxx", 88, roll=True)
    b.low(n, "R-----5--8-<" if k >= 4 else "R--------5.<", 94)
    b.drums(n, **(SOFT if k < 4 else SWAY), crash=k == 4)
    if k >= 4:
        b.strum(n, "X-----------", 84)
b.fill(bars[-1], 3.0, 1 / 6)


# ---- Pre-chorus ----------------------------------------------------------------------------------------------
PRE = ["F#5:1.5! D5:.5 B4:s D5:s F#5:s D5:1", "C#5:1.5! A#4:.5 F#4:s A#4:s C#5:s F#5:1", "C5:1 D5:s C5:s A4:s F#5:2!", "G5:s D5:s B4:s G5:s D5:s B4:s A5:2!"]


def pre(name):
    bars = b.section(name, "Bm | F#/A# | D7/A | G A")
    for k, n in enumerate(bars):
        b.tune(n, PRE[k], 106, parts=2 if k < 3 else 3)
        b.keys(n, "X-----X-----", "XxxXxxXxxXxx", 92)
        b.low(n, "R....5R..5.<", 100)
        b.strum(n, "X-----X-----", 98)
        b.drums(n, **SWAY, crash=k == 0)
    b.fill(bars[-1], 2.0, 1 / 6)


# ---- Chorus ----------------------------------------------------------------------------------------------------
HOOK = ["F#5:2! E5:l D5:s A4:1", "E5:1.5! C#5:.5 A#4:1 C#5:1", "D5:2! C#5:l B4:s F#4:1", "C5:1.5! A4:.5 D5:1 F#5:1",
        "G5:2! F#5:l G5:s D5:1", "G5:1 F5:1! D5:1 Bb4:1", "A4:l D5:s F#5:1! E5:l F#5:s E5:l C#5:s", "D5:2! A4:s D5:s F#5:s A4:1"]
WORDS = ["F#5:3 r:1", "E5:3 r:1", "D5:3 r:1", "C5:2 D5:2", "G5:3 r:1", "G5:2 F5:2", "F#5:2 E5:2", "D5:3 r:1"]
CHORUS = "D | F#7/C# | Bm | D7/A | G | Gm | D/A A7 | D"


def chorus(name, parts):
    bars = b.section(name, CHORUS)
    for k, n in enumerate(bars):
        b.tune(n, HOOK[k], 110, parts=parts)
        b.choir(n, WORDS[k], 114)
        b.keys(n, "X..x..X..x..", "XxxXxxXxxXxx", 96)
        b.low(n, "R..R.5R..5.<", 106)
        b.strum(n, "X-----X--X-x", 106)
        b.drums(n, **WIDE, crash=k % 2 == 0)
    b.fill(bars[3], 3.0, 1 / 6)
    b.fill(bars[-1], 2.0, 1 / 6)


pre("pre_chorus_1")
chorus("chorus_1", parts=2)

# ---- Solo: a second tune -------------------------------------------------------------------------------------------
SOLO = ["A4:l D5:s F#5:2! E5:l D5:s", "E5:1! C#5:l A4:s E5:s F#5:s E5:s C#5:1", "D5:l F#5:s A5:2! F#5:l D5:s", "F#5:1! D5:s B4:s A4:s B4:s D5:s F#5:s D5:1",
        "B4:s D5:s G5:s B4:s D5:s G5:s G5:1! F#5:l E5:s", "F#5:s D5:s A4:s F#5:s D5:s A4:s A5:2!",
        "G5:.25 F#5:.25 E5:.25 D5:.25 B4:.25 D5:.25 E5:.25 G5:.25 F#5:l E5:s D5:1", "E5:s C#5:s A4:s C#5:s E5:s G5:s A5:2!"]
bars = b.section("solo", VERSE_BARS)
for k, n in enumerate(bars):
    b.tune(n, SOLO[k], 114, parts=3 if k in (3, 5, 7) else 1)
    b.keys(n, "X-----X-----", "X.xX.xX.xX.x", 88)
    b.low(n, "R..5..8..5.<", 102)
    b.strum(n, "X-----X-----", 96)
    b.drums(n, **SWAY, crash=k in (0, 4))
b.fill(bars[3], 3.0, 1 / 6)
b.fill(bars[-1], 2.0, 1 / 6)

# ---- Bridge: the lights go down, then up a step at a time -------------------------------------------------------------
BRIDGE = [("D5:3 F5:1", "r:2 Bb4:s D5:s F5:s D5:1"), ("C5:3 F5:1", "r:2 A4:s C5:s F5:s C5:1"), ("Eb5:2 G5:2", "Bb4:s Eb5:s G5:s Bb4:s Eb5:s G5:s Eb5:1! G5:1"),
          ("F#5:2 A5:2", "B4:s D#5:s F#5:s B4:s D#5:s F#5:s A5:2!")]
bars = b.section("bridge", "Bb | F/A | Eb | B7")
for k, n in enumerate(bars):
    b.choir(n, BRIDGE[k][0], 110)
    b.tune(n, BRIDGE[k][1], 102, parts=1 if k < 2 else 3)
    b.keys(n, "X-----X-----", "XxxXxxXxxXxx", 88 + 3 * k, roll=k < 2)
    b.low(n, "R-----5----<" if k < 2 else "R..R..R..R.<", 98)
    b.drums(n, **(SOFT if k < 2 else SWAY), crash=k in (0, 2))
    if k >= 2:
        b.strum(n, "X-----X--X--", 100)
b.fill(bars[-1], 2.0, 1 / 6)

b.shift = 2
chorus("last_chorus", parts=3)

# ---- Ending: the last line two times, then the lights --------------------------------------------------------------------
bars = b.section("ending", "G Gm | D/A A7 | D/F# G Gm A7 | D | D")
for k, (n, text) in enumerate(zip(bars, ["G5:2! F5:l D5:s Bb4:1", "A4:l D5:s F#5:1! E5:1 C#5:1", "F#5:1 G5:1 F5:1 E5:1", "D5:s F#5:s D5:s A4:s D5:s F#5:s G5:2!"])):
    b.tune(n, text.replace("G5:2!", "F#5:2!") if k == 3 else text, 112, parts=3)
    b.keys(n, "X..X..X..X..", "XxxXxxXxxXxx", 98)
    b.low(n, "R..R..R..R.<" if k < 3 else "R-----------", 106)
    b.strum(n, "X-----X-----" if k < 2 else "X--X--X--X--" if k == 2 else "X-----------", 108)
    b.drums(n, **(WIDE if k < 3 else dict(kick="X...........")), crash=True)
b.choir(bars[0], "G5:2 F5:2", 114)
b.choir(bars[1], "F#5:2 E5:2", 114)
b.choir(bars[2], "F#5:1 G5:1 F5:1 E5:1", 116)
b.choir(bars[3], "F#5:4", 118, gate=1.4)
b.fill(bars[2], 3.0, 1 / 6)
b.fill(bars[3], 2.0, 1 / 6)
n = bars[4]
b.crash(n)
b.tune(n, "D5:3! r:1", 112, parts=3)
b.strum(n, "X--------...", 114)
b.low(n, "R--------...", 108)
b.keys(n, "X--------...", "X--------...", 104)
b.write("A slow anthem in D: a verse for the piano and one singing guitar, a chorus for everyone, a solo that is a second tune, and "
        "a last chorus a step higher.", lead_drive=6.0, delay_beats=1 / 3,
        gains={"bass": 9.0, "hats": 14.0, "kit": 7.5})
