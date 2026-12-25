"""
src/scene_text.py — what the 3D page fetches, written out in lines (V4.88,
F397).

A scene of the example park is four megabytes of JSON, and its plants' cards
are two. Sent to the page as scripts they held the window's thread while they
were quoted and handed over (28 to 72 ms for a scene, measured) and the page
for as long as it took to read them (90 ms): the slider's handle and the
picture both stood still at every step. So they are written out on the thread
that makes them (``scene3d_make_flow``), held by the app's own server under a
name nobody can guess (``web_assets.hold_text``), and the page is told the
name.

They are written in lines, because neither side can stop in the middle of a
JSON text: Python's encoder holds its lock through a call, and the browser's
``JSON.parse`` its page. The first line is all of it with the long parts empty,
and each line after it is some more of one of them, a millisecond at the most
for whoever writes or reads it. ``html/scene3d/28j-named.js`` reads them;
:func:`read` is the same for a test.

Qt-free. Pinned by tests/test_named_scenes.py.
"""

from __future__ import annotations

import json
import secrets
from hashlib import blake2b

#: Plants, or cards, to a line.
PIECE = 40


def lines(value: dict, *long: str) -> bytes:
    """``value`` as JSON in lines, its members named in ``long`` (lists and
    dicts) by the piece. ``ValueError`` where it holds a number that JSON has
    no word for: whoever asked says it some other way."""
    encode = json.JSONEncoder(allow_nan=False, separators=(",", ":")).encode
    out = [encode(dict(value, **{k: type(value[k])() for k in long if value.get(k)}))]
    for k in long:
        part = value.get(k) or ()
        many = list(part.items()) if isinstance(part, dict) else part
        for i in range(0, len(many), PIECE):
            some = many[i:i + PIECE]
            out.append(encode({k: dict(some) if isinstance(part, dict) else some}))
    return "\n".join(out).encode("ascii")


def scene(value: dict) -> bytes:
    """A scene: its plants are the length of it."""
    return lines(value, "plants")


def cards(value: dict) -> bytes:
    """The cards behind a click (``walk_cards.build``)."""
    return lines(value, "plants", "fauna")


def read(data: bytes) -> dict:
    """What :func:`lines` wrote, as the page reads it."""
    value, *more = map(json.loads, data.decode("ascii").split("\n"))
    for some in more:
        for k, part in some.items():
            (value[k].update if isinstance(part, dict) else value[k].extend)(part)
    return value


def says(text: bytes, *but: str) -> bytes:
    """What :func:`lines` wrote, in sixteen bytes, and nothing of the members
    named in ``but``. Two that say the same are the same to the letter."""
    end = (text + b"\n").index(b"\n")
    first = {k: v for k, v in json.loads(text[:end]).items() if k not in but}
    it = blake2b(json.dumps(first).encode("ascii"), digest_size=16)
    it.update(memoryview(text)[end:])
    return it.digest()


def name() -> str:
    """A name to hold one under: whoever knows it can fetch it."""
    return secrets.token_urlsafe(16)
