"""Resolve verified, private channel references locally. No provider calls."""

from pathlib import Path
import tempfile
import zipfile

from lib.survival import HOME, PRIVATE, ROOT, digest, read, require

GALLERY = PRIVATE / "references"
ARCHIVE = ROOT / "survival-references.zip"
STYLE = "backyard-c.webp"
VIEWS = {
    "backyard": [],
    "snow": ["cabin.webp"],
    "interior": ["interior.webp"],
    "hearth": ["interior.webp", "hearth.webp"],
    "rack": ["interior.webp", "rack.webp"],
    "city": ["city.png"],
    "street": ["city.png", "street.png"],
    "rooftop": ["city.png", "rooftop.png"],
    "bedroom": ["bedroom.png"],
    "desert": ["desert.png"],
    "hotel": ["bedroom.png"],
    "character": [],
}


def install_gallery(archive, dest):
    manifest = read(HOME / "references.json")
    dest.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp, zipfile.ZipFile(
        archive
    ) as z:
        stage = Path(temp)
        for name, expected in manifest.items():
            require(
                name in z.namelist() and z.getinfo(name).file_size < 10_000_000,
                "assets",
                f"missing or oversized reference {name}",
            )
            path = stage / name
            path.write_bytes(z.read(name))
            require(digest(path) == expected, "assets", f"wrong reference {name}")
        dest.mkdir(mode=0o700, exist_ok=True)
        for path in stage.iterdir():
            path.replace(dest / path.name)


def references(view, description=None, folder=GALLERY, archive=ARCHIVE):
    if not folder.exists() and archive.is_file():
        install_gallery(archive, folder)
    manifest = read(HOME / "references.json")
    for name, expected in manifest.items():
        path = folder / name
        require(
            path.is_file() and not path.is_symlink() and digest(path) == expected,
            "assets",
            f"Missing or changed {name}. Install survival-references.zip using the channel guide.",
        )
    if view == "character":
        return {
            "review_only": [str(folder / n) for n in ("cast.png", "expressions.png")]
        }
    scene = description or view
    if view == "hotel":
        scene += ". Hotel at dusk, dark curtains framing a skyline, warm bedside lamp, bed at right"
    return {
        "generation_mode": "edit",
        "image_paths": [str(folder / name) for name in [STYLE, *VIEWS[view]]],
        "size": "1536x1024",
        "prompt": (
            f"Paint one clean animation background for this shot: {scene}. "
            "Match image one's fine broken contours, grouped shapes and matte watercolor. "
            "Use any other images for setting and perspective. Keep the composition safe "
            "for a centered 16:9 crop with clear ground for the actor. Soften distant "
            "contrast. No people, captions, collages or motion blur."
        ),
    }
