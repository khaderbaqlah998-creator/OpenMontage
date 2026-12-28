"""Opt-in channel policy for OpenMontage's character-animation checkpoints."""

import hashlib
import json
import math
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "channels" / "survival"
PRIVATE = ROOT / ".survival-private"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def profile():
    return yaml.safe_load((HOME / "channel.yaml").read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
        return h.hexdigest()


def require(ok, stage, message):
    if not ok:
        raise ValueError(f"Survival / {stage}: {message}")


def verify_pack(folder=PRIVATE):
    for name, expected in read(HOME / "assets.json").items():
        path = folder / name
        require(
            path.is_file() and not path.is_symlink() and digest(path) == expected,
            "assets",
            f"missing or modified {name}. Restore the approved private kit.",
        )


def preferred_elevenlabs_voice(cfg=None):
    """Optional identity for the native director. Ignore old snapshot pacing."""
    key = (cfg or profile()).get("voice", {}).get("voice_id_env")
    if not key:
        return None
    voice = os.environ.get(key, "").strip()
    path = PRIVATE / "voice-id.txt"
    if not voice and path.is_file():
        voice = path.read_text(encoding="utf-8").strip()
    return voice or None


def check_timing(rows, stage, fps):
    end = 0
    ids = set()
    for row in rows:
        start = round(row["start_seconds"] * fps)
        stop = round(row["end_seconds"] * fps)
        require(
            start == end and stop > start and row["id"] not in ids,
            stage,
            f"gap, overlap, empty shot or duplicate at {row['id']}",
        )
        ids.add(row["id"])
        end = stop
    require(end > 0, stage, "empty timeline")
    return end


def check_plan(plan, cfg):
    scenes = plan["scenes"]
    end = check_timing(scenes, "scene_plan", cfg["video"]["fps"])
    lead_seen = False
    for scene in scenes:
        ident = scene["id"]
        require(
            scene.get("framing")
            and scene.get("movement")
            and scene.get("description", "").strip(),
            "scene_plan",
            f"stage camera and clue for {ident}",
        )
        actors = scene.get("character_actions", [])
        if scene["type"] == "character_scene":
            require(len(actors) == 1, "scene_plan", f"one lead required for {ident}")
        else:
            require(
                not actors and scene["type"] == "broll",
                "scene_plan",
                f"use broll for empty scenery in {ident}",
            )
        for actor in actors:
            actions = actor.get("action_sequence", [])
            require(
                actor["character_id"] == cfg["lead"]
                and actor.get("emotion") in cfg["expressions"]
                and len(actions) == 1
                and actions[0] in cfg["actions"],
                "scene_plan",
                f"unsupported cast, pose or action in {ident}",
            )
            lead_seen = True
    require(lead_seen, "scene_plan", "the episode needs the lead")
    return end


def check_stage(folder, stage, data, status):
    marker = folder / "survival.json"
    if not marker.is_file() or status not in ("completed", "awaiting_human"):
        return
    cfg = read(marker)
    lead = cfg["lead"]
    # The fixed rig demo has a small action vocabulary. Episodes use the
    # original artifact schemas, including ensembles and action sequences.
    if stage == "character_design":
        verify_pack()
        cast = data.get("character_design", {}).get("characters", [])
        leads = [c for c in cast if c.get("id") == lead]
        template = read(HOME / "template.json")["characters"][0]
        require(
            len(leads) == 1
            and all(
                leads[0].get(k) == template[k]
                for k in ("role", "body_type", "style", "silhouette_notes")
            ),
            stage,
            "preserve the recurring survivor's identity",
        )
    elif stage == "edit":
        require(
            not data["edit_decisions"].get("subtitles", {}).get("enabled"),
            stage,
            "disable bottom subtitles",
        )
    elif stage == "compose" and status == "completed":
        report = folder / "channel-review.json"
        require(
            report.is_file(),
            stage,
            "inspect the export and complete channel-review.json",
        )
        review = read(report)
        native_path = folder / "renders/final-qa/review.json"
        require(native_path.is_file(), stage, "run native composition and review")
        native = read(native_path)
        movie = folder / "renders" / "final.mp4"
        require(
            movie.is_file()
            and review.get("sha256") == digest(movie) == native.get("sha256")
            and (native.get("review") or {}).get("status") == "pass"
            and data.get("final_review", {}).get("status") == "pass"
            and data.get("character_qa_report", {}).get("status") == "pass",
            stage,
            "review the current export again",
        )
        for key, owner in {**cfg["review"], "zoom_detail": "assets"}.items():
            require(
                review.get("checks", {}).get(key) is True,
                owner,
                f"review {key} and rerender",
            )


def shots(plan, staging, cfg):
    total = check_plan(plan, cfg)
    fps = cfg["video"]["fps"]
    require(
        set(staging) == {s["id"] for s in plan["scenes"]},
        "assets",
        "match every scene ID",
    )
    result = []
    for s in plan["scenes"]:
        ident = s["id"]
        pos = staging[ident]
        z = pos.get("zoom", [])
        require(
            len(z) == 2 and all(1 <= x <= 2 for x in z),
            "scene_plan",
            f"{ident}: zoom must be 1–2. Use a dedicated illustration above 2x.",
        )
        start, end = [round(s[k] * fps) for k in ("start_seconds", "end_seconds")]
        shot = dict(
            id=ident, start=start, frames=end - start, zoom=z, plate=pos["plate"]
        )
        if s["type"] == "character_scene":
            actor = s["character_actions"][0]
            action = actor["action_sequence"][0]
            first = pos.get("from", actor["emotion"])
            change = pos.get("change", 0.45)
            require(
                first in cfg["expressions"] and 0 <= change < 1,
                "rig_plan",
                "invalid starting pose or transition",
            )
            x, feet, scale = [pos[k] for k in ("x", "feet", "scale")]
            require(
                all(math.isfinite(n) for n in [x, feet, scale]) and 0 < scale <= 6,
                "scene_plan",
                "invalid blocking",
            )
            require(
                0 <= x <= 1920 and (action != "walk" or x + 504 * scale <= 1920),
                "scene_plan",
                "walk goes outside the shot",
            )
            shot.update(
                action=action,
                emotion=actor["emotion"],
                initial=first,
                change=change,
                x=x,
                feet=feet,
                scale=scale,
            )
        result.append(shot)
    return total, result
