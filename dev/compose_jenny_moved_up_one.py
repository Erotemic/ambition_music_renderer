"""Jenny Moved Up One: the song of The Twin Primes, the band in room 8675309 of
Hylbert's Hotel. See dev/quine_band.py for the notation.

    python3 dev/compose_jenny_moved_up_one.py scores/active/jenny_moved_up_one.music.yaml

Jon, 2026-12-23: "Can we do something special with room 8675309 in hylbert's
hotel and have a band playing in the room?" The number is a joke about a power
pop hit of 1981. In Hylbert's Hotel each guest moves up one room when a new guest
comes, so Jenny is not in that room now. Each chorus also moves up: C, C sharp, D.

Power pop, C major, 144 BPM: a ringing riff, muted eighths under the verse, and a
hook that climbs. Guitar, bass and drums only. The tune, the riff and the chords
are our own: nothing comes from the hit. The song loops.
"""
from quine_band import Band

b = Band("Jenny Moved Up One", 144, "C major", 8675309)

BEAT = dict(kick="X..XX...", snare="..X...X.", hats="XxoxXxox")
PUSH = dict(kick="X.XXX.X.", snare="..X...X.", ride="XxXxXxXx")
RIFF = ["E5:.5 D5:.5 C5:.5 G4:1 C5:.5 D5:.5 E5:.5", "E5:.5 D5:.5 C5:.5 A4:1 C5:.5 D5:.5 C5:.5",
        "C5:.5 C5:.5 A4:.5 C5:1 D5:.5 C5:.5 A4:.5", "B4:1 D5:1 G4:1 B4:.5 C5:.5"]


def riff(name, bars=4):
    rows = b.section(name, " | ".join(["C | Am | F | G"] * (bars // 4)))
    for k, n in enumerate(rows):
        b.tune(n, RIFF[k % 4], 106, parts=2 if k >= 4 else 1)
        b.chop(n, "X.XxX.Xx", 104)
        b.strum(n, "X--X----", 98)
        b.low(n, "RRRR8R5<")
        b.drums(n, **BEAT, crash=k % 4 == 0)
    b.fill(rows[-1], 3.0)


VERSE = ["r:.5 G4:.5 G4:.5 A4:.5 C5:1 A4:.5 G4:.5", "r:.5 G4:.5 B4:.5 D5:.5 B4:1.5! r:.5", "r:.5 A4:.5 A4:.5 C5:.5 F5:1! E5:.5 C5:.5",
         "D5:1.5 B4:.5 G4:1.5 r:.5", "r:.5 G4:.5 G4:.5 A4:.5 C5:1 E5:1", "r:.5 D5:.5 B4:.5 G4:.5 E4:1.5 r:.5",
         "F4:.5 A4:.5 C5:.5 F5:.5 E5:1 C5:1", "D5:2! B4:1 D5:1"]


def verse(name, full):
    rows = b.section(name, "C | Em | F | G | C | Em | F | G")
    for k, n in enumerate(rows):
        b.tune(n, VERSE[k], 102, parts=2 if full and k in (2, 6, 7) else 1)
        b.strum(n, "xxxxxxxx", 100, sides="l")
        b.low(n, "RRRRRRR<")
        b.drums(n, **BEAT, crash=full and k == 0)
        if full:
            b.chop(n, "..X...X.", 100)
    b.fill(rows[-1], 3.0)


CLIMB = ["E5:1 C5:.5 A4:.5 E5:1 C5:1", "F5:1 C5:.5 A4:.5 F5:1 C5:1", "F5:1 D5:.5 A4:.5 F5:1 D5:1", "G5:.5 r:.5 G5:.5 r:.5 D5:.5 E5:.5 F5:.5 G5:.5"]


def climb(name):
    rows = b.section(name, "Am | F | Dm | G")
    for k, n in enumerate(rows):
        b.tune(n, CLIMB[k], 106, parts=2)
        b.strum(n, "X-------" if k < 3 else "X.X.xxxx", 102)
        b.chop(n, "XxXxXxXx", 98)
        b.low(n, "RRRRRRRR" if k < 3 else "R.R.RRR<", 102)
        if k < 3:
            b.drums(n, "X.X.X.X.", "xxXxxxXx", crash=k == 0, toms="X.X.X.X.")
        else:
            b.drums(n, "X.X.....", "X.X.XXXX", crash=False)


HOOK = ["A4:.5 C5:.5 F5:1! E5:.5 D5:.5 C5:1", "B4:.5 D5:.5 G5:1! F5:.5 D5:.5 B4:1", "G5:1.5! E5:.5 C5:1 E5:1", "E5:1 D5:.5 C5:.5 A4:1.5 r:.5",
        "A4:.5 C5:.5 F5:1! G5:.5 F5:.5 E5:1", "D5:.5 F5:.5 G5:1! F5:.5 D5:.5 B4:1", "C5:2! E5:.5 D5:.5 C5:.5 G4:.5", "C5:3! r:1"]


def chorus(name, parts):
    rows = b.section(name, "F | G | C | Am | F | G | C | C")
    for k, n in enumerate(rows):
        b.tune(n, HOOK[k], 110, parts=parts)
        b.strum(n, "X.XxXxXx", 106)
        b.chop(n, "X.X.X.X.", 102)
        b.low(n, "RRRR8RR<", 106)
        b.drums(n, **PUSH, crash=k % 4 == 0)
    b.fill(rows[-1], 2.0)


riff("riff_1", 8)
verse("verse_1", full=False)
climb("climb_1")
chorus("chorus_1", parts=2)
riff("riff_2")
verse("verse_2", full=True)
b.shift = 1
climb("climb_2")
chorus("chorus_2", parts=2)

# ---- Solo, one step up ----------------------------------------------------------------------------
SOLO = ["E5:1.5! G5:.5 E5:.5 D5:.5 C5:1", "B4:.5 D5:.5 G5:1! F5:.5 D5:.5 B4:1", "C5:.5 E5:.5 A4:.5 C5:.5 E5:1! D5:.5 C5:.5", "A4:.5 C5:.5 F5:.5 G5:.5 F5:.5 C5:.5 A4:1",
        "G4:.25 C5:.25 E5:.25 C5:.25 G5:.5 E5:.5 C5:.5 E5:.5 G5:1!", "G5:.25 F5:.25 D5:.25 B4:.25 G5:.25 F5:.25 D5:.25 B4:.25 D5:1 G5:1!",
        "F5:.5 A4:.5 C5:.5 F5:.5 E5:1 C5:1", "D5:.5 E5:.5 F5:.5 G5:.5 G5:2!"]
rows = b.section("solo", "C | G | Am | F | C | G | F | G")
for k, n in enumerate(rows):
    b.tune(n, SOLO[k], 114, parts=2 if k >= 6 else 1)
    b.strum(n, "X.XxX.Xx", 100)
    b.chop(n, "..X...X.", 100)
    b.low(n, "R.RR8.5<", 104)
    b.drums(n, **BEAT, crash=k in (0, 4))
b.fill(rows[-1], 2.0)

# ---- Break: the bass and the drums; the guitar comes back a note at a time --------------------------
rows = b.section("break", "Am | Am | F | F")
for k, n in enumerate(rows):
    b.low(n, "R.RR8.RR" if k % 2 == 0 else "R.RR8.5<", 106)
    b.drums(n, "X..XX...", "..X...X.", hats="XxXxXxXx", crash=k == 0)
    b.tune(n, ["r:3 E5:1!", "r:2 E5:1 E5:1", "r:1 F5:1 F5:1 F5:1", "F5:.5 F5:.5 F5:.5 F5:.5 E5:.5 D5:.5 C5:.5 A4:.5"][k], 100, parts=1 if k < 3 else 2)
b.fill(rows[-1], 3.0)

b.shift = 2
climb("climb_3")
chorus("chorus_3", parts=2)
chorus("chorus_4", parts=3)

# ---- Turn: back down to the first room ---------------------------------------------------------------
b.shift = 0
rows = b.section("turn", "Am | F | G | G7")
for k, n in enumerate(rows):
    b.tune(n, ["E5:1.5! C5:.5 A4:2", "F5:1.5! C5:.5 A4:2", "D5:1 G5:1 F5:1 D5:1", "B4:.5 C5:.5 D5:.5 E5:.5 F5:.5 D5:.5 B4:.5 G4:.5"][k], 106, parts=2)
    b.strum(n, "X.XxX.Xx", 102)
    b.chop(n, "X.XxX.Xx", 100)
    b.low(n, "RRRR8RR<", 104)
    b.drums(n, **BEAT, crash=k == 0)
b.fill(rows[-1], 2.0)
b.write("Power pop in C: a ringing riff and a hook that climbs. Each chorus is a half step higher than the one before.",
        lead_drive=4.0, delay_beats=0.5, loop=True, album="The Twin Primes play it in room 8675309 of Hylbert's Hotel.",
        gains={"bass": 6.5, "chop": 5.0, "rhythm_l": -1.0, "rhythm_r": -1.0})
