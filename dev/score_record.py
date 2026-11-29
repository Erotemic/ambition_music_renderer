"""A score's own record of where it came from: when it was created and when
its current composition was made, and which model made each. Two lines
under the score's ``id:``:

    created: {at: '2026-05-07T00:38:24+00:00', by: 'Claude Opus 4.7', basis: declared, commit: 'ambition@a03c1d7f4abc'}
    composed: {at: '2026-10-10T19:02:11-04:00', by: 'Claude Opus 5.5', basis: declared, commit: 'ambition_music_renderer@1a384d59d7ae'}

``created`` is the commit that first added the score and never changes.
``composed`` is the composition the score is now: the same as ``created``
until the score is recomposed (a new arrangement, a new style, a remaster:
the old version goes to ``scores/archive/<cue>_vN.music.yaml``), and then
the commit of that rework. A tweak (levels, a wrong note, a loop point) does
not change ``composed``; Git records tweaks.

``at`` is the commit's author date, ``by`` the model that made it and
``basis`` the evidence (the resource ledger: ``measured``; a
``Co-Authored-By`` trailer: ``declared``; a model named in the message:
``message``; no model named: ``unsigned``, GPT by Jon's rule; written by
hand before the commit: ``stated``). ``commit`` is ``<repository>@<sha>``,
empty for a record written before its commit.

Git can say all this only while its history is at hand: the music renderer's
history was cut into epochs, and a checkout without the design history store
sees an import commit as every old score's start. These two lines keep the
answer with the score. The renderer does not read them, so writing them
renders nothing again.

A composer writes its score through ``write_score``, which keeps the records
of the file it replaces. ``scripts/regen/music_provenance.py`` writes them:
``--fill`` from Git, ``--recomposed <cue> --by <model>`` for a rework.
"""

from __future__ import annotations

import re
from pathlib import Path

KEYS = ("created", "composed")
_ID = re.compile(r"^id:.*$", re.MULTILINE)


def _line_re(key: str) -> re.Pattern:
    return re.compile(rf"^{key}:.*$", re.MULTILINE)


def record_line(text: str, key: str) -> str | None:
    """The score's ``created:`` or ``composed:`` line, if it has one."""
    found = _line_re(key).search(text)
    return found.group(0) if found else None


def format_record(key: str, at: str, by: str, basis: str, commit: str) -> str:
    def quote(value: str) -> str:
        return "'" + str(value).replace("'", "''") + "'"
    return f"{key}: {{at: {quote(at)}, by: {quote(by)}, basis: {basis}, commit: {quote(commit)}}}"


def stamp(text: str, line: str) -> str:
    """`text` with `line` as one of its records: in place of the old line of
    that key, or after the records before it, under the score's ``id:``."""
    key = line.split(":", 1)[0]
    if key not in KEYS:
        raise ValueError(f"not a score record: {line!r}")
    if record_line(text, key):
        return _line_re(key).sub(lambda _m: line, text, count=1)
    anchor = None
    for earlier in KEYS[: KEYS.index(key)]:
        found = _line_re(earlier).search(text)
        if found:
            anchor = found
    anchor = anchor or _ID.search(text)
    if not anchor:
        raise ValueError("the score has no top-level id: line to put its records under")
    return text[: anchor.end()] + "\n" + line + text[anchor.end():]


def write_score(path: Path, text: str) -> None:
    """Write a composed score, keeping the records of the file it replaces."""
    path = Path(path)
    if path.is_file():
        old = path.read_text()
        for key in KEYS:
            line = record_line(old, key)
            if line and not record_line(text, key):
                text = stamp(text, line)
    path.write_text(text)
