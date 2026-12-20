import shutil

import numpy as np
import pytest
import soundfile as sf

from ambition_music_renderer.render.encoding_profiles import ENV, RuntimeEncodes


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="Encoding profiles use FFmpeg")
def test_mix_and_stem_encodes_preserve_frames_and_repeat_bytes(tmp_path, monkeypatch):
    monkeypatch.setenv(ENV, '{"android":{"mix_quality":4,"stem_quality":3}}')
    rate = 48000
    time = np.arange(rate) / rate
    pcm = np.column_stack([0.25 * np.sin(2 * np.pi * hz * time) for hz in (439, 883)])
    variants = {}
    for directory in ("first", "second"):
        encodes = RuntimeEncodes(tmp_path / directory, rate)
        for name in ("full", "tune"):
            encodes.section("playback", "loop", name, pcm)
            path = encodes.root("android") / "playback" / "loop" / f"loop.{name}.ogg"
            info = sf.info(path)
            assert (info.frames, info.samplerate, info.channels, info.subtype) == (rate, rate, 2, "VORBIS")
            encoded = path.read_bytes()
            if directory == "first":
                variants[name] = encoded
            else:
                assert encoded == variants[name]
    assert variants["full"] != variants["tune"]
