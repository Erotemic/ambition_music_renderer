"""A score's Surge patch edits land in the patch XML and keep the chunk sizes right."""

import re
import struct

import pytest

from ambition_music_renderer.backends.surge_backend import edit_patch, resolve_surge_patch


def _xml(fxp: bytes) -> str:
    size = struct.unpack("<I", fxp[64:68])[0]
    return fxp[92:92 + size].decode()


@pytest.fixture
def butter() -> bytes:
    try:
        return resolve_surge_patch("Leads/Butter").read_bytes()
    except FileNotFoundError:
        pytest.skip("Surge XT factory patches are not installed")


def test_values_and_modulation_land_and_the_tail_is_kept(butter):
    edited = edit_patch(butter, {"a_portamento": -8.0, "a_filter1_cutoff": 17.925},
                        [{"target": "a_pitch", "source": 17, "depth": 0.084375}])
    xml = _xml(edited)
    assert re.search(r'<a_portamento [^>]*value="-8\.0+"', xml)
    assert re.search(r'<a_filter1_cutoff [^>]*value="17\.925', xml)
    assert re.search(r'<a_pitch [^>]*>\s*<modrouting source="17" depth="0\.084375"', xml)
    old_size = struct.unpack("<I", butter[64:68])[0]
    assert edited[92 + len(xml.encode()):] == butter[92 + old_size:]


def test_an_edit_that_matches_nothing_raises(butter):
    with pytest.raises(KeyError):
        edit_patch(butter, {"a_no_such_parameter": 1.0})
    with pytest.raises(KeyError):
        edit_patch(butter, modulation=[{"target": "a_pitch", "source": 99, "depth": 0.1}])
