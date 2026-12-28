"""Channel workspace, private pack import and native OpenMontage composition."""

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
        names = list(read(HOME / "assets.json"))
        if "voice-id.txt" in z.namelist():
            names.append("voice-id.txt")
        for name in names:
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
    from tools.video.video_compose import VideoCompose

    composer = ROOT / "remotion-composer"
    target = folder / "renders" / ("preview.mp4" if demo else "final.mp4")
    size = (1280, 720) if demo else (cfg["video"]["width"], cfg["video"]["height"])
    with tempfile.TemporaryDirectory(prefix=".survival-", dir=composer) as work:
        tmp = Path(work)
        if demo:
            plan = read(HOME / "example.json")
            frames, items = shots(plan, read(HOME / "staging.json"), cfg)
            public = tmp / "public"
            public.mkdir()
            for name in ("Survivor.tsx", "Expressions.tsx"):
                shutil.copyfile(PRIVATE / name, tmp / name)
            shutil.copyfile(HOME / "Film.tsx", tmp / "Film.tsx")
            for name, src in check_plates(
                items, folder / "assets/images", size
            ).items():
                shutil.copyfile(src, public / name)
            write(
                tmp / "episode.json",
                dict(cfg["video"], frames=frames, shots=items, audio=None),
            )
            edit = dict(
                render_runtime="remotion",
                composition_mode="atelier",
                bespoke=dict(
                    entry=str(tmp / "Film.tsx"),
                    composition_id="Survival",
                    public_dir=str(public),
                    scale=2 / 3,
                    concurrency=2,
                    art_direction="Watercolor cabin rig diagnostic with approved blue cap.",
                ),
            )
            manifest = {}
        else:
            artifacts = {}
            for stage in ("proposal", "script", "scene_plan", "assets", "edit"):
                checkpoint = read(folder / f"checkpoint_{stage}.json")
                require(
                    checkpoint["status"] == "completed",
                    stage,
                    "complete checkpoint first",
                )
                artifacts.update(checkpoint["artifacts"])
            edit = artifacts["edit_decisions"]
            manifest = artifacts["asset_manifest"]
            validate_artifact("edit_decisions", edit)
            scenes = artifacts["scene_plan"]["scenes"]
            frames = round(
                max(scene["end_seconds"] for scene in scenes) * cfg["video"]["fps"]
            )
        note(folder, f"Rendering {frames} frames with OpenMontage video_compose")
        target.parent.mkdir(exist_ok=True)
        evidence = target.parent / (target.stem + "-qa")
        evidence.mkdir(exist_ok=True)
        output = evidence / "candidate.mp4"
        output.unlink(missing_ok=True)
        inputs = dict(
            operation="render",
            edit_decisions=edit,
            asset_manifest=manifest,
            output_path=str(output),
        )
        if os.environ.get("BROWSER_PATH"):
            inputs["remotion_browser_executable"] = os.environ["BROWSER_PATH"]
        if not demo:
            inputs["proposal_packet"] = artifacts["proposal_packet"]
            inputs["script_text"] = " ".join(
                section["text"] for section in artifacts["script"]["sections"]
            )
            transcript = folder / "assets/audio/transcript.json"
            if transcript.is_file():
                inputs["narration_transcript_path"] = str(transcript)
            require(
                abs(
                    artifacts["script"]["total_duration_seconds"] * cfg["video"]["fps"]
                    - frames
                )
                <= 1,
                "scene_plan",
                "align the edit with the approved script duration",
            )
        result = VideoCompose().execute(inputs)
        report = (result.data or {}).get("final_review")
        write(
            evidence / "review.json",
            dict(review=report, sha256=digest(output) if output.exists() else None),
        )
        require(result.success, "compose", result.error or "video_compose failed")
        require(
            report and report.get("status") != "fail",
            "compose",
            "missing or failed native review",
        )
        if not demo:
            require(
                report.get("status") == "pass",
                "compose",
                f"native review requires revision. Inspect {evidence / 'review.json'}",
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
                    str(output),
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
        output.replace(target)
        report["output_path"] = str(target)
        write(evidence / "review.json", dict(review=report, sha256=digest(target)))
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
    for cmd in ("preview", "render", "watch", "stage-rig"):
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
    if a.cmd == "stage-rig":
        verify_pack()
        dest = ROOT / "remotion-composer" / "projects" / folder.name
        dest.mkdir(parents=True, exist_ok=True)
        for name in ("Survivor.tsx", "Expressions.tsx"):
            path = dest / name
            if path.exists():
                require(
                    digest(path) == digest(PRIVATE / name),
                    "rig_plan",
                    f"local changes in {path}",
                )
            else:
                shutil.copyfile(PRIVATE / name, path)
        print("Rig available in", dest)
    elif a.cmd == "watch":
        subprocess.run(["tail", "-n", "25", "-F", str(folder / "progress.log")])
    else:
        render(folder, a.cmd == "preview")


if __name__ == "__main__":
    main()
