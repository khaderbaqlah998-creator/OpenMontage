"""Measure background detail at the tightest crop, independently of actor scale."""

import json
import math
import re
import subprocess

from lib.survival import PRIVATE, require


def check_zoom(ident, zoom, source, output):
    require(
        isinstance(zoom, list)
        and len(zoom) == 2
        and all(
            isinstance(x, (int, float)) and math.isfinite(x) and x >= 1 for x in zoom
        ),
        "scene_plan",
        f"{ident}: use two zoom values of at least 1",
    )
    peak = max(zoom)
    require(
        peak <= 2,
        "scene_plan",
        f"{ident}: {peak:g}x needs a dedicated illustration. Stage that new view near 1x.",
    )
    # Both dimensions must cover the canvas after CSS object-fit: cover.
    width, height = [math.ceil(round(n * peak, 8)) for n in output]
    enough = source[0] >= width and source[1] >= height
    require(
        peak <= 1.15 or enough,
        "assets",
        f"{ident}: {peak:g}x requires at least {width}x{height} native pixels, got {source[0]}x{source[1]}. Reduce the zoom or supply higher-resolution art.",
    )
    status = "OK" if enough else "WARN: inspect slight enlargement at full size"
    return f"{ident} {peak:g}x, {source[0]}x{source[1]} source, {width}x{height} ideal. {status}"


def check_plates(items, root, output, use_cabin=True):
    require(items, "scene_plan", "no shots to check")
    sizes = {}
    paths = {}
    for item in items:
        name = item["plate"]
        require(
            re.fullmatch(r"[a-zA-Z0-9_-]+\.(png|jpe?g|webp)", name),
            "assets",
            "invalid plate name",
        )
        src = PRIVATE / name if use_cabin and name == "cabin.webp" else root / name
        if name not in sizes:
            require(src.is_file() and not src.is_symlink(), "assets", f"missing {name}")
            probe = subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=width,height",
                    "-of",
                    "json",
                    str(src),
                ],
                capture_output=True,
                text=True,
            )
            streams = json.loads(probe.stdout or "{}").get("streams", [])
            require(
                probe.returncode == 0
                and streams
                and streams[0].get("width")
                and streams[0].get("height"),
                "assets",
                f"unreadable {name}",
            )
            sizes[name] = (streams[0]["width"], streams[0]["height"])
            paths[name] = src
        print(check_zoom(item["id"], item["zoom"], sizes[name], output))
    return paths
