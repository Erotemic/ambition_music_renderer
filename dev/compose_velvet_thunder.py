"""Velvet Thunder: the fast opener of Quine's EP. See dev/quine_band.py.

    python3 dev/compose_velvet_thunder.py scores/active/velvet_thunder.music.yaml

A major with a blues verse, 148 BPM. The riff comes first, with the whole band.
The bass goes down by half steps under the pre-chorus. The second half of the
solo is a gallop in three parts, and the guitar and the drums trade bars after it.
"""
from quine_band import Band

b = Band("Velvet Thunder", 148, "A major", 20261224)

ROCK = dict(kick="X..X.XX.", snare="..X...X.", hats="Xxoxxxox")
DRIVE = dict(kick="X.XX.XX.", snare="..X...X.", ride="XxXxXxXx")
RIFF = ["A2:.75 A2:.25 A2:.5 D3:1 C3:.5 A2:.5 G2:.5", "A2:.75 A2:.25 A2:.5 C3:1 D3:.5 E3:1",
        "A2:.75 A2:.25 A2:.5 D3:1 C3:.5 A2:.5 G2:.5", "C3:1 G2:.5 D3:1 A2:.5 E3:1"]


def riff(bars, lead=None):
    for k, n in enumerate(bars):
        b.riff(n, RIFF[k % 4])
        b.drums(n, **ROCK, crash=k % 4 == 0)
        b.keys(n, "X...X...", "X..X..X.", 88)
        if lead:
            b.tune(n, lead[k % len(lead)], 106, parts=2)


CALL = ["r:1.5 E5:.5 E5:1! D5:.5 C5:.5", "A4:3 r:1", "r:1.5 E5:.5 G5:1! E5:.5 D5:.5", "E5:.5 D5:.5 C5:.5 A4:1.5 r:1"]
bars = b.section("riff", " | ".join(["A5", "A5", "A5", "C D"] * 2))
riff(bars[:4])
riff(bars[4:], CALL)
b.fill(bars[-1], 3.0)

# ---- Verse: a blues shape; the tune asks, and the riff answers it ------------------------------
VERSE = ["r:.5 A4:.5 C5:.5 D5:.5 E5:1! D5:.5 C5:.5", "D5:.5 C5:.25 A4:.25 G4:.5 A4:2 r:.5",
         "r:.5 A4:.5 C5:.5 D5:.5 E5:1 G5:1!", "E5:.5 D5:.25 C5:.25 D5:.5 A4:2 r:.5",
         "r:.5 D5:.5 F5:.5 G5:.5 A5:1! G5:.5 F5:.5", "G5:.5 F5:.25 D5:.25 C5:.5 D5:2 r:.5",
         "B4:.5 D5:.5 E5:.5 G#5:.5 B4:1 E5:1", "E5:.5 r:.5 D5:.5 r:.5 B4:.5 C5:.25 B4:.25 A4:.5 G#4:.5"]
VERSE_2 = {1: "D5:.5 C5:.25 A4:.25 G4:.5 A4:1 E4:.5 G4:.5 A4:.5", 3: "E5:.5 D5:.25 C5:.25 D5:.5 A4:1 C5:.5 D5:.5 E5:.5",
           7: "E5:.5 D5:.5 B4:.5 G#4:.5 E4:.5 G#4:.5 B4:.5 D5:.5"}
for turn in range(2):
    bars = b.section(f"verse_{turn + 1}", "A5 | A5 | A5 | A5 | D | D | E7 | E7")
    for k, n in enumerate(bars):
        text = VERSE_2.get(k, VERSE[k]) if turn else VERSE[k]
        b.tune(n, text, 104, parts=2 if turn and k in (4, 6) else 1)
        if k == 7 and not turn:  # stop time
            b.strum(n, "X.X.X.xx", 108)
            b.low(n, "R.R.R.R<", 104)
            b.drums(n, "X.X.X.X.", "X.X.X.X.")
        else:
            b.strum(n, "X.xxX.xx" if k % 2 else "xxxxxxxx", 96)
            b.low(n, "RRRR8R5<" if k % 2 else "RRRRRR5<")
            b.drums(n, **ROCK, crash=k == 0)
        b.keys(n, "X...X...", "..X...X." if not turn else ".XX..XX.", 88)
    b.fill(bars[-1], 3.0)

# ---- Pre-chorus: the bass goes down by half steps ---------------------------------------------------
PRE = ["C#5:3! F#5:1", "F5:3! C#5:1", "E5:3! C#5:1", "D#5:3! B4:1", "D5:1 F#5:1 A5:2!", "F5:1.5 A5:.5 F5:1 D5:1", "C#5:1 E5:1 A5:2!",
       "E4:.5 F#4:.5 G#4:.5 B4:.5 D5:.5 E5:.5 F#5:.5 G#5:.5"]


def pre():
    bars = b.section(f"pre_chorus_{1 + sum(name.startswith('pre') for name, _ in b.form)}", "F#m | C#7/F | A/E | B7/D# | D | Dm | A/E | E7")
    for k, n in enumerate(bars):
        b.tune(n, PRE[k], 106, parts=3 if k < 7 else 2)
        b.strum(n, "X-------" if k < 4 else "XxxXxxXx", 100)
        b.low(n, "R--5R--<" if k < 4 else "RRRRRRR<")
        b.keys(n, "X---X---", "XxxXxxXx", 90, roll=k < 4)
        if k < 4:
            b.drums(n, "X..X....", "....X...", "Xxxxxxxx", crash=k == 0)
        else:
            b.drums(n, **ROCK, crash=k == 4)
    b.fill(bars[-1], 2.0)


# ---- Chorus -----------------------------------------------------------------------------------------------
HOOK = ["E5:1.5 C#5:.5 E5:1 F#5:1", "E5:1.5 B4:.5 B4:1.5 r:.5", "C#5:1.5 A4:.5 C#5:1 E5:1", "D5:1.5 C#5:.5 B4:1 A4:1",
        "E5:1.5 C#5:.5 E5:1 A5:1!", "A5:1 F#5:1 D#5:1 B4:1", "F#5:2! F5:2", "E5:1.5 E5:.5 D5:.5 C#5:.5 B4:.5 G#4:.5"]
LAST = "A4:1 C#5:.5 E5:.5 A5:1.5! r:.5"


def chorus(name, voices, parts):
    bars = b.section(name, " | ".join(["A | E/G# | F#m | D | A/C# | B7 | D Dm | A/E E7", "A | E/G# | F#m | D | A/C# | B7 | D Dm E7 E7 | A"]))
    for k, n in enumerate(bars):
        text = {14: "F#5:1 F5:1 E5:1 B4:1", 15: LAST}.get(k, HOOK[k % 8])
        b.tune(n, text, 108, parts=parts if k < 8 else 3)
        if voices and k % 8 in (0, 2, 4, 6):  # the voices answer with long notes
            b.choir(n, "E5:4" if k % 8 != 6 else "F#5:2 F5:2" if k == 6 else "F#5:1 F5:1 E5:2", 110)
        b.strum(n, "X.XxX.Xx", 104)
        b.low(n, "RRRR8RR<", 104)
        b.keys(n, "X.X.X.X.", "XxXxXxXx", 94)
        b.drums(n, **DRIVE, crash=k % 4 == 0)
    b.fill(bars[7], 3.0)
    b.fill(bars[-1], 2.0)


pre()
chorus("chorus_1", voices=False, parts=1)
riff(b.section("riff_2", "A5 | A5 | A5 | C D"), CALL)

# ---- Solo: eight bars alone, then a gallop in three parts --------------------------------------------------
SOLO = ["C#5:1! A4:.5 C#5:.5 E5:.5 F#5:.5 A5:1!", "G#5:1.5! F#5:.5 E5:1 B4:1",
        "F#5:.25 E5:.25 D5:.25 A4:.25 F#5:.25 E5:.25 D5:.25 A4:.25 D5:.5 F#5:.5 A5:1!", "B4:.5 E5:.5 G#5:1! E5:.5 D5:.5 B4:1",
        "A5:s F#5:s C#5:s A5:s F#5:s C#5:s F#5:s C#5:s A4:s C#5:1!", "F5:.5 G#5:.5 B4:.5 C#5:.5 F5:2!",
        "D5:.5 E5:.5 F#5:.5 A5:.5 F#5:1 D5:1", "E4:.25 G#4:.25 B4:.25 D5:.25 E5:.25 D5:.25 B4:.25 G#4:.25 B4:.25 D5:.25 E5:.25 G#5:.25 A5:.25 G#5:.25 E5:.25 B4:.25"]
bars = b.section("solo", "F#m | E | D | E | F#m | C#7 | D | E7")
for k, n in enumerate(bars):
    b.tune(n, SOLO[k], 114)
    b.strum(n, "XxxXxxXx", 96)
    b.low(n, "R.R5R.8<" if k < 4 else "RRRRRRR<")
    b.keys(n, "X...X...", "X..X..X.", 84)
    b.drums(n, **ROCK, crash=k in (0, 4))
b.fill(bars[-1], 3.0)
GALLOP = ["C#5 E5 A5 E5", "G#5 E5 C#5 E5", "F#5 A5 F#5 D5", "E5 G#5 E5 B4", "A5 F#5 C#5 F#5", "G#5 E5 G#5 E5", "F#5 D5 F#5 A5"]
bars = b.section("gallop", "A | C#m | D | E | F#m | C#m | D | E7")
for k, n in enumerate(bars):
    b.tune(n, "G#5:3! r:1" if k == 7 else " ".join(f"{note}:.5 {note}:.25 {note}:.25" for note in GALLOP[k].split()), 106, parts=3)
    b.strum(n, "X-----xx", 100)
    b.low(n, "R.RRR.RR8.RRR.R<", 102)
    b.keys(n, "X---X---", "X...X...", 86)
    b.drums(n, "X.xxX.xxX.xxX.xx", "..X...X.", ride="XxXxXxXx", crash=k in (0, 4), vel=-4)
b.fill(bars[-1], 2.0)

# ---- Trade: a bar of guitar, a bar of drums ---------------------------------------------------------------------
TRADE = ["E4:.5 G4:.5 A4:.5 B4:.5 D5:.5 B4:.5 A4:.5 G4:.5", None, "E5:.5 D5:.5 B4:.5 D5:.5 E5:.5 G5:.5 E5:1!", None]
bars = b.section("trade", "E5 | E5 | E5 | E5")
for k, n in enumerate(bars):
    if TRADE[k]:
        b.tune(n, TRADE[k], 112, parts=2)
        b.crash(n)
        b.drums(n, "X.......", hats="X.X.X.X.")
        b.strum(n, "X.......", 112)
        b.low(n, "R.......", 106)
    else:
        b.drums(n, "X..X..X.", crash=True)
        b.fill(n, 0.0, 0.25 if k == 3 else 0.5, 92)
pre()
chorus("last_chorus", voices=True, parts=3)

# ---- Ending --------------------------------------------------------------------------------------------------------------
bars = b.section("ending", "A5 | A5 | A5 | C D | F | G | A | A")
riff(bars[:4], CALL)
for n, text in ((bars[4], "A5:2! F5:1 A5:1"), (bars[5], "G5:2! D5:1 G5:1")):
    b.tune(n, text, 112, parts=3)
    b.strum(n, "X.XxX.Xx", 110)
    b.low(n, "RRRRRRR<", 106)
    b.keys(n, "X.X.X.X.", "XxXxXxXx", 98)
    b.drums(n, **DRIVE, crash=True)
b.fill(bars[5], 2.0)
n = bars[6]
b.tune(n, "A5:4!", 114, parts=3)
b.strum(n, "X-------", 116)
b.low(n, "R-------", 108)
b.keys(n, "X-------", "X-------", 104)
b.crash(n)
b.crash(n + 1)
b.strum(n + 1, "X.......", 116)
b.low(n + 1, "R.......", 108)
b.tune(n + 1, "A4:.5 r:3.5", 114, parts=3)
b.write("A fast rock song in A: a riff, a bass that goes down by half steps, a hook on the lead guitar and a gallop in three parts.")
