"""Channel workspace, private pack import and deterministic Remotion composition."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.checkpoint import init_project, PROJECTS_DIR
from lib.survival import (
    HOME,
    ROOT,
    PRIVATE,
    profile,
    read,
    verify_pack,
    shots,
    require,
    digest,
    speech,
)
from lib.survival_references import VIEWS, references, install_gallery, GALLERY, ARCHIVE
from lib.survival_zoom import check_plates
from schemas.artifacts import validate_artifact


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def note(folder, text):
    print(text, flush=True)
    with (folder / "progress.log").open("a", encoding="utf-8") as log:
        print(datetime.now(timezone.utc).isoformat(), text, file=log)


def install(archive):
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp, zipfile.ZipFile(archive) as z:
        for name in [*read(HOME / "assets.json"), "voice-id.txt"]:
            info = z.getinfo(name)
            require(info.file_size < 10000000, "assets", "invalid kit")
            (Path(tmp) / name).write_bytes(z.read(info))
        verify_pack(Path(tmp))
        PRIVATE.mkdir(mode=0o700, exist_ok=True)
        for file in Path(tmp).iterdir():
            file.replace(PRIVATE / file.name)
    print("Private channel kit verified and installed.")


def project(name):
    require(
        re.fullmatch(r"[a-z0-9][a-z0-9-]{0,75}", name),
        "init",
        "use a lowercase project slug",
    )
    return PROJECTS_DIR / name


def new(name, title):
    folder = project(name)
    cfg = profile()
    require(
        not folder.exists(), "init", "project exists. Resume without reinitializing."
    )
    init_project(name, title=title, pipeline_type=cfg["pipeline"], series=cfg["series"])
    write(folder / "survival.json", cfg)
    shutil.copyfile(HOME / "template.json", folder / "artifacts/character_design.json")
    note(
        folder,
        "Channel defaults loaded. Private artwork and rig required before character approval.",
    )
    return folder


def render(folder, demo=False):
    cfg = read(folder / "survival.json")
    verify_pack()
    if demo:
        plan = read(HOME / "example.json")
        staging = read(HOME / "staging.json")
    else:
        for stage in ("scene_plan", "assets", "edit"):
            checkpoint = read(folder / f"checkpoint_{stage}.json")
            require(
                checkpoint["status"] == "completed",
                stage,
                "complete the checkpoint first",
            )
            if stage == "scene_plan":
                plan = checkpoint["artifacts"]["scene_plan"]
        staging = read(folder / "staging.json")
    validate_artifact("scene_plan", plan)
    frames, items = shots(plan, staging, cfg)
    size = (1280, 720) if demo else (cfg["video"]["width"], cfg["video"]["height"])
    plates = check_plates(items, folder / "assets/images", size)
    composer = ROOT / "remotion-composer"
    target = folder / "renders" / ("preview.mp4" if demo else "episode.mp4")
    audio = folder / "assets/audio/master.wav"
    if not demo:
        require(
            audio.is_file(),
            "assets",
            "supply the approved mix at assets/audio/master.wav",
        )
        secs = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(audio),
            ],
            text=True,
        )
        require(
            abs(float(secs) * cfg["video"]["fps"] - frames) <= 1,
            "edit",
            "align audio to one frame",
        )
    note(folder, f"Rendering {frames} frames with the approved character")
    with tempfile.TemporaryDirectory(prefix=".survival-", dir=composer) as work:
        tmp = Path(work)
        public = tmp / "public"
        public.mkdir()
        for name in ("Survivor.tsx", "Expressions.tsx"):
            shutil.copyfile(PRIVATE / name, tmp / name)
        shutil.copyfile(HOME / "Film.tsx", tmp / "Film.tsx")
        for name, src in plates.items():
            shutil.copyfile(src, public / name)
        if not demo:
            shutil.copyfile(audio, public / "master.wav")
        write(
            tmp / "episode.json",
            dict(
                cfg["video"],
                frames=frames,
                shots=items,
                audio=None if demo else "master.wav",
            ),
        )
        cmd = [
            str(composer / "node_modules/.bin/remotion"),
            "render",
            str(tmp / "Film.tsx"),
            "Survival",
            str(tmp / "out.mp4"),
            "--codec=h264",
            "--concurrency=2",
            "--public-dir=" + str(public),
        ]
        if demo:
            cmd.append("--scale=0.6666666666666666")
        if os.environ.get("BROWSER_PATH"):
            cmd.append("--browser-executable=" + os.environ["BROWSER_PATH"])
        with (folder / "render.log").open("w") as log:
            subprocess.run(
                cmd, cwd=composer, stdout=log, stderr=subprocess.STDOUT, check=True
            )
        probe = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_streams",
                    "-of",
                    "json",
                    str(tmp / "out.mp4"),
                ]
            )
        )
        v = next(s for s in probe["streams"] if s["codec_type"] == "video")
        require(
            (v["width"], v["height"]) == size
            and int(v["nb_frames"]) == frames
            and abs(float(v["duration"]) * cfg["video"]["fps"] - frames) < 1,
            "compose",
            "invalid video",
        )
        require(
            demo or any(s["codec_type"] == "audio" for s in probe["streams"]),
            "compose",
            "missing audio",
        )
        shutil.move(str(tmp / "out.mp4"), target)
    if not demo:
        write(
            folder / "channel-review.json",
            dict(
                sha256=digest(target),
                checks={
                    k: True if k == "technical" else None
                    for k in {**cfg["review"], "zoom_detail": "assets"}
                },
            ),
        )
    note(
        folder,
        f"Verified {target.name} at {size}. Inspect acting, staging and sound before approval.",
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="cmd", required=True)
    sub.add_parser("install").add_argument("archive")
    refs = sub.add_parser(
        "references", help="Prepare offline image inputs or inspect the cast"
    )
    refs.add_argument("view", choices=sorted(VIEWS))
    refs.add_argument("description", nargs="?")
    sub.add_parser("install-references", help="Refresh the private visual gallery")
    zoom = sub.add_parser(
        "check-zoom", help="Check staged episode or proposal plates without rendering"
    )
    zoom.add_argument("name")
    zoom.add_argument("--sample", action="store_true")
    bg = sub.add_parser(
        "background", help="Plan one illustration. No generation by default."
    )
    bg.add_argument("name")
    bg.add_argument("view", choices=sorted(set(VIEWS) - {"character"}))
    bg.add_argument("description")
    mode = bg.add_mutually_exclusive_group()
    mode.add_argument(
        "--generate",
        action="store_true",
        help="Use built-in Codex image generation with ChatGPT usage",
    )
    mode.add_argument(
        "--paid-api",
        action="store_true",
        help="Authorize one separately billed OpenAI reference edit",
    )
    start = sub.add_parser("init")
    start.add_argument("name")
    start.add_argument("title")
    for cmd in ("preview", "render", "watch", "voice"):
        sub.add_parser(cmd).add_argument("name")
    a = cli.parse_args()
    if a.cmd == "install-references":
        install_gallery(ARCHIVE, GALLERY)
        print("Verified reference gallery:", GALLERY / "index.html")
        return
    if a.cmd == "references":
        print(json.dumps(references(a.view, a.description), indent=2))
        return
    if a.cmd == "install":
        install(a.archive)
        return
    if a.cmd == "init":
        new(a.name, a.title)
        return
    folder = project(a.name)
    if a.cmd == "background":
        try:
            from lib.survival_background import background

            background(
                folder, a.view, a.description, generate=a.generate, paid=a.paid_api
            )
        except (ValueError, ImportError, OSError, subprocess.CalledProcessError) as exc:
            cli.error(str(exc))
        return
    cfg = read(folder / "survival.json")
    if a.cmd == "check-zoom":
        output = (cfg["video"]["width"], cfg["video"]["height"])
        try:
            if a.sample:
                items = read(folder / "sample/episode.json")["shots"]
                check_plates(items, folder / "sample/public", output, use_cabin=False)
            else:
                staging = read(folder / "staging.json")
                check_plates(
                    [dict(row, id=key) for key, row in staging.items()],
                    folder / "assets/images",
                    output,
                )
        except (ValueError, KeyError, FileNotFoundError) as err:
            cli.error(str(err))
        return
    if a.cmd == "watch":
        subprocess.run(["tail", "-n", "25", "-F", str(folder / "progress.log")])
    elif a.cmd == "voice":
        script = read(folder / "checkpoint_script.json")
        require(script["status"] == "completed", "script", "approve the script first")
        sections = script["artifacts"]["script"]["sections"]
        requests = [
            dict(
                start_seconds=s["start_seconds"],
                end_seconds=s["end_seconds"],
                inputs=speech(s["text"], cfg),
            )
            for s in sections
        ]
        write(folder / "voice-requests.json", requests)
        note(
            folder, f"Prepared {len(requests)} local voice requests. No credits spent."
        )
    else:
        render(folder, a.cmd == "preview")


if __name__ == "__main__":
    main()
