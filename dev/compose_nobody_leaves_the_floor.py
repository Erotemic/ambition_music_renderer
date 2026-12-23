"""Nobody Leaves the Floor: the bass groove of Quine's EP. See dev/quine_band.py.

    python3 dev/compose_nobody_leaves_the_floor.py scores/active/nobody_leaves_the_floor.music.yaml

E minor, 112 BPM. The bass has the hook: low notes and quick octaves, with
rests. A clean guitar scratches over it, and the lead answers in the rests. In
the chorus the guitars and the bass play one heavy riff. There are no voices.
"""
from quine_band import Band

b = Band("Nobody Leaves the Floor", 112, "E minor", 20261225)

GROOVE = ["E1:.5 r:.25 E2:.25 r:.5 D2:.25 E2:.25 r:.5 G1:.5 A1:.5 B1:.5",
          "E1:.5 r:.25 E2:.25 r:.5 D2:.25 B1:.25 r:.25 A1:.25 Bb1:.25 B1:.25 D2:.5 r:.5"]
UP = ["A1:.5 r:.25 A2:.25 r:.5 G2:.25 A2:.25 r:.5 C2:.5 D2:.5 E2:.5",
      "A1:.5 r:.25 A2:.25 r:.5 G2:.25 E2:.25 r:.25 D2:.25 Eb2:.25 E2:.25 G2:.5 r:.5"]
CHOPS = ["....X..x..X.x...", "....X..x..Xxx.X."]
FLOOR = dict(kick="X...X...X...X...", snare="....X.......X...", hats="x.o.x.o.x.o.x.oX")


def groove(n, k, lines=GROOVE, chop=True, claps=False):
    b.bass_line(n, lines[k % 2])
    b.drums(n, **FLOOR, claps="..X...X." if claps else "", crash=k == 0)
    if chop:
        b.chop(n, CHOPS[k % 2])


# ---- The groove: one hit, then the bass --------------------------------------------------------
bars = b.section("groove", " | ".join(["Em7"] * 8))
FIRST = {0: "E4:.5 r:3.5", 1: "r:2 B4:.25 D5:.25 E5:.5! r:1", 3: "r:2 G5:.25 E5:.25 D5:.25 B4:.25 A4:.5 G4:.5",
         4: "E4:.5 r:3.5", 5: "r:2 B4:.25 D5:.25 E5:.5! r:1", 7: "E4:.5 G4:.5 A4:.5 Bb4:.5 B4:.5 D5:.5 E5:1!"}
for k, n in enumerate(bars):
    groove(n, k, chop=k >= 2)
    if k in FIRST:
        b.tune(n, FIRST[k], 108, parts=3 if k in (0, 4) else 1)
    if k in (0, 4):
        b.strum(n, "X...............", 112)
        b.keys(n, "X.......", "X.......", 98)
b.fill(bars[-1], 3.0)

# ---- Verse: the lead sings in the rests of the bass ----------------------------------------------
VERSE = ["r:.5 B4:.5 B4:.5 A4:.25 B4:.75 r:1.5", "r:.5 B4:.5 D5:.5 B4:.25 A4:.75 G4:.5 E4:1",
         "r:.5 B4:.5 B4:.5 A4:.25 B4:.75 D5:.5 E5:1!", "G5:.5 E5:.5 D5:.5 B4:.25 A4:.75 r:1.5",
         "r:.5 E5:.5 E5:.5 D5:.25 E5:.75 r:1.5", "r:.5 E5:.5 G5:.5 E5:.25 D5:.75 C5:.5 A4:1",
         "B4:.5 D5:.5 E5:.5 G5:.25 E5:.75 D5:.5 B4:1!", "B4:.25 A4:.25 G4:.25 E4:.25 G4:.5 A4:.5 B4:.5 D5:.5 D#5:1!"]


def verse(name, claps, parts=1):
    bars = b.section(name, "Em7 | Em7 | Em7 | Em7 | Am7 | Am7 | Em7 | B7")
    for k, n in enumerate(bars):
        groove(n, k, UP if k in (4, 5) else GROOVE, claps=claps)
        if k == 7:
            b.clips["bass"].events = [e for e in b.clips["bass"].events if e[0] < b.bar(n) - 0.1]
            b.bass_line(n, "B1:.5 r:.25 B2:.25 r:.5 A2:.25 B2:.25 F#2:.5 A1:.5 Bb1:.5 B1:.5")
        b.tune(n, VERSE[k], 104, parts=parts if k in (3, 6, 7) else 1)
        b.keys(n, "........", "...X..x." if k % 2 else "......X.", 84)
    b.fill(bars[-1], 3.0)


# ---- Chorus: one heavy riff -----------------------------------------------------------------------------
HEAVY = ["E2:.5 r:.25 E2:.25 G2:.5 A2:.5 r:.5 A2:.25 Bb2:.25 B2:.5 A2:.25 G2:.25",
         "E2:.5 r:.25 E2:.25 G2:.5 A2:.5 r:.5 D3:.5 B2:.5 A2:.25 G2:.25"]
HOOK = ["B4:1.5 D5:.5 E5:1.5! r:.5", "G5:.5 E5:.5 D5:.5 B4:.5 A4:.5 G4:.5 E4:1", "B4:1.5 D5:.5 E5:1 G5:1!", "A5:1! G5:.5 E5:.5 D5:.5 B4:.5 D5:1",
        "C5:1 E5:1 G5:1.5! E5:.5", "D5:1 F#5:1 A5:1.5! F#5:.5", "E5:.5 D5:.5 B4:.5 G4:.5 A4:.5 B4:.5 D5:1", "E5:3! r:1"]


def chorus(name, parts=2, again=1):
    for turn in range(again):
        bars = b.section(name if again == 1 else f"{name}_{turn + 1}", "E5 | E5 | E5 | E5 | C | D | E5 | E5")
        for k, n in enumerate(bars):
            if k in (4, 5):
                b.strum(n, "X.xxX.xxX.xxX.xx", 108)
                b.low(n, "R.RR8.RRR.RR8.R<", 104)
            else:
                b.riff(n, HEAVY[k % 2], 112)
            b.tune(n, HOOK[k], 110, parts=3 if turn else parts)
            b.keys(n, "X...X...", "X..X..X.", 92)
            b.drums(n, "X..X..X.X..X..X.", "....X.......X...", ride="XxXxXxXx", crash=k % 4 == 0, claps="..X...X." if turn else "")
        b.fill(bars[-1], 2.0)


verse("verse_1", claps=False)
chorus("chorus_1")
verse("verse_2", claps=True, parts=2)
chorus("chorus_2")

# ---- Breakdown: the drums and claps, the bass, then the guitars one by one ----------------------------------
bars = b.section("breakdown", " | ".join(["Em7"] * 8))
STAB = "r:.5 E5:.25 r:.25 D5:.25 r:.25 E5:.5 r:.5 G5:.25 r:.25 E5:.5 r:.5"
for k, n in enumerate(bars):
    b.drums(n, FLOOR["kick"], hats="" if k < 2 else FLOOR["hats"], claps="..X...XX" if k % 2 else "..X...X.", crash=k == 0)
    if k >= 2:
        b.bass_line(n, GROOVE[k % 2])
    if k >= 4:
        b.chop(n, CHOPS[k % 2])
    if k in (0, 1, 2, 3):  # the guitar and the claps
        b.tune(n, "E4:.25 G4:.25 r:.5 E4:.25 A4:.25 r:.5 E4:.25 B4:.25 A4:.25 G4:.25 E4:.5 r:.5", 100)
    elif k < 7:
        b.tune(n, STAB, 104, parts=k - 3)
    else:
        b.tune(n, "E4:.25 G4:.25 A4:.25 B4:.25 D5:.25 B4:.25 A4:.25 B4:.25 D5:.25 E5:.25 G5:.25 E5:.25 A5:1!", 112, parts=1)
b.fill(bars[-1], 2.0)

# ---- Solo -------------------------------------------------------------------------------------------------------
SOLO = ["E5:1.5! D5:.25 B4:.25 D5:.5 E5:.5 G5:1!", "E5:.25 D5:.25 B4:.25 A4:.25 B4:.5 G4:.5 A4:.5 B4:1.5!",
        "B4:.25 D5:.25 E5:.25 G5:.25 A5:1! G5:.25 E5:.25 D5:.5 E5:1", "G5:s E5:s D5:s E5:s D5:s B4:s D5:s B4:s A4:s G4:.5 E4:.5",
        "A4:.5 C5:.5 E5:1! G5:.5 E5:.5 C5:1", "D5:.25 E5:.25 G5:.25 E5:.25 A5:1.5! G5:.5 E5:1",
        "B4:.25 E5:.25 G5:.25 E5:.25 B4:.25 E5:.25 G5:.25 E5:.25 D5:.25 F#5:.25 A5:.25 F#5:.25 D5:.25 F#5:.25 A5:.25 F#5:.25", "B4:.5 D#5:.5 F#5:.5 A5:1.5! F#5:.5 D#5:.5",
        "G5:2! E5:1 C5:1", "F#5:2! D5:1 A4:1", "G5:.5 G5:.5 F#5:.5 E5:.5 D5:.5 E5:.5 G5:1", "A5:3! G5:1",
        "G5:.5 E5:.25 C5:.25 G5:.5 E5:.25 C5:.25 G5:.5 E5:.5 G5:1", "F#5:.5 D5:.25 A4:.25 F#5:.5 D5:.25 A4:.25 F#5:.5 A5:.5 F#5:1",
        "B4:.25 D#5:.25 F#5:.25 D#5:.25 B4:.25 D#5:.25 F#5:.25 D#5:.25 F#5:.25 A5:.25 F#5:.25 D#5:.25 F#5:.25 A5:.25 F#5:.25 D#5:.25", "B4:.5 D#5:.5 F#5:1 A5:2!"]
bars = b.section("solo", "Em7 | Em7 | Em7 | Em7 | Am7 | Am7 | Em D | B7")
bars_2 = b.section("twin_solo", "C | D | Em7 | Am7 | C | D | B7 | B7")
for k, n in enumerate([*bars, *bars_2]):
    b.tune(n, SOLO[k], 112, parts=1 if k < 8 else 3)
    if k < 6:
        groove(n, k, UP if k in (4, 5) else GROOVE, claps=True)
    else:
        b.strum(n, "X..xX..xX..xX.xx", 100)
        b.low(n, "R.RR8.R.R.RR8.R<", 104)
        b.keys(n, "X...X...", "X..X..X.", 88)
        b.drums(n, "X..X..X.X..X..X.", "....X.......X...", "x.o.x.o.x.o.x.o.", crash=k in (6, 8, 12))
b.fill(bars[-1], 3.0)
b.fill(bars_2[-1], 1.0)
chorus("last_chorus", parts=3, again=2)

# ---- Out: the groove, and one hit -------------------------------------------------------------------------------------
bars = b.section("ending", "Em7 | Em7 | Em7 Em7 Em7 B7 | E5")
for k, n in enumerate(bars[:3]):
    groove(n, k, claps=True)
    b.tune(n, ["r:2 B4:.25 D5:.25 E5:.5! r:1", "r:2 G5:.25 E5:.25 D5:.25 B4:.25 A4:.5 G4:.5", "E4:.5 G4:.5 A4:.5 Bb4:.5 B4:.5 D5:.5 D#5:1!"][k], 108, parts=1 + k)
b.fill(bars[2], 2.0)
n = bars[3]
b.crash(n)
b.strum(n, "X-..............", 116)
b.bass_line(n, "E1:.5 r:3.5", 112)
b.keys(n, "X.......", "X.......", 104)
b.tune(n, "E5:.5 r:3.5", 114, parts=3)
b.write("A bass groove in E minor with a clean guitar, claps, a lead that answers the bass, and one heavy riff for the chorus.",
        lead_drive=5.0, delay_beats=0.75, gains={"bass": 8.5, "hats": 8.0})
