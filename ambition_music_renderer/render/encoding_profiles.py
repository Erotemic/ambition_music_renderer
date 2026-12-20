"""Encode additional runtime products from the same PCM as the desktop render."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re

from .export import write_ogg_from_audio
from .playback_layers import runtime_product_path

ENV = "AMBITION_MUSIC_ENCODING_PROFILES"


def encoding_profiles() -> dict[str, dict[str, float]]:
    profiles = json.loads(os.environ.get(ENV, "{}"))
    for name, settings in profiles.items():
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", name):
            raise ValueError(f"Invalid music encoding profile: {name!r}")
        if set(settings) != {"mix_quality", "stem_quality"} or any(
            type(quality) not in (int, float) or not -1 <= quality <= 10
            for quality in settings.values()
        ):
            raise ValueError(f"Invalid Vorbis qualities for {name}")
    return profiles


class RuntimeEncodes:
    def __init__(self, outdir: Path, sample_rate: int):
        self.outdir = outdir
        self.sample_rate = sample_rate
        self.profiles = encoding_profiles()

    def root(self, name: str) -> Path:
        return self.outdir / "profiles" / name

    def section(self, family, section, layer, pcm, metadata=None):
        relative = runtime_product_path(family, section, layer)
        key = "mix_quality" if layer == "full" else "stem_quality"
        for name, settings in self.profiles.items():
            write_ogg_from_audio(
                pcm, self.sample_rate, self.root(name) / relative,
                quality=settings[key], metadata=metadata, deterministic=True,
            )

    def finish(self, compiled, manifest, master, metadata, **facts):
        if not self.profiles:
            return {}
        from ..musicir.playback import published_playback_description, rendered_playback_description
        from ..soundtrack import soundtrack_audio, soundtrack_chapters, soundtrack_sections

        playback = manifest.get("playback") or {}
        loops = playback.get("loop_components") or []
        loop = loops[0] if len(loops) == 1 and not playback.get("intro") else None
        sections = soundtrack_sections(manifest)
        pieces = []
        soundtrack = soundtrack_audio(sections, master, self.sample_rate, pieces=pieces) if sections and loop is None else None
        if soundtrack is not None:
            chapters = soundtrack_chapters(metadata, pieces, self.sample_rate)
            metadata = {key: metadata[key] for key in ("TITLE", "ARTIST", "ALBUM") if key in metadata}
            metadata.update(chapters)
        products = {
            family: {
                section: {
                    layer: runtime_product_path(family, section, layer).as_posix()
                    for layer in layers if family == "playback" or layer == "full"
                }
                for section, layers in (manifest["files"].get(family) or {}).items()
            }
            for family in ("adaptive", "playback")
        }
        outputs = {}
        for name, settings in self.profiles.items():
            root = self.root(name)
            full = root / "full.ogg"
            if loop is None:
                write_ogg_from_audio(
                    master if soundtrack is None else soundtrack, self.sample_rate, full,
                    quality=settings["mix_quality"], metadata=metadata, deterministic=True,
                )
            else:
                from ..publish_safely import publish_copy
                publish_copy(root / runtime_product_path("adaptive", loop, "full"), full)
            description = rendered_playback_description(
                compiled, root=root, files=products, sample_rate=self.sample_rate, **facts,
            )
            published = published_playback_description(description, root)
            report = root / f"{manifest['id']}.adaptive_manifest.json"
            report.write_text(json.dumps({"music_playback": published}, indent=2) + "\n")
            outputs[name] = [
                str(path.relative_to(self.outdir))
                for path in sorted(root.rglob("*"))
                if path.is_file() and (path.suffix == ".ogg" or path == report)
            ]
        return outputs
