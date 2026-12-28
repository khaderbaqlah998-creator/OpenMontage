import json
import pytest

from lib import survival as channel
from lib.checkpoint import CheckpointValidationError, write_checkpoint
from schemas.artifacts import validate_artifact


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "survival.json").write_text(json.dumps(channel.profile()))
    return tmp_path


def test_example_timeline_and_schemas():
    scene = channel.read(channel.HOME / "example.json")
    validate_artifact("scene_plan", scene)
    validate_artifact("character_design", channel.read(channel.HOME / "template.json"))
    frames, shots = channel.shots(
        scene, channel.read(channel.HOME / "staging.json"), channel.profile()
    )
    assert frames == 180 and shots[1]["start"] == 105
    assert [s["action"] for s in shots] == ["walk", "react"]


@pytest.mark.parametrize(
    "key,value",
    [("character_id", "another"), ("emotion", "random"), ("action_sequence", ["fly"])],
)
def test_reject_drift(key, value):
    scene = channel.read(channel.HOME / "example.json")
    scene["scenes"][0]["character_actions"][0][key] = value
    with pytest.raises(ValueError, match="scene_plan"):
        channel.check_plan(scene, channel.profile())


def test_missing_plate_and_timing():
    scene = channel.read(channel.HOME / "example.json")
    with pytest.raises(ValueError, match="assets"):
        channel.shots(scene, {}, channel.profile())
    scene["scenes"][1]["start_seconds"] = 4
    with pytest.raises(ValueError, match="gap"):
        channel.check_plan(scene, channel.profile())


def test_optional_voice_preference(monkeypatch, tmp_path):
    monkeypatch.setattr(channel, "PRIVATE", tmp_path)
    monkeypatch.delenv("SURVIVAL_VOICE_ID", raising=False)
    assert channel.profile()["voice"] == {"voice_id_env": "SURVIVAL_VOICE_ID"}
    assert channel.preferred_elevenlabs_voice() is None
    (tmp_path / "voice-id.txt").write_text("saved\n")
    assert channel.preferred_elevenlabs_voice() == "saved"
    monkeypatch.setenv("SURVIVAL_VOICE_ID", "override")
    assert channel.preferred_elevenlabs_voice() == "override"
    assert channel.preferred_elevenlabs_voice({"voice": {}}) is None


def test_script_direction_stays_with_native_pipeline(folder):
    cfg = channel.profile()
    cfg["voice"].update(speed=0.95, sentence_gap_seconds=0.45)
    (folder / "survival.json").write_text(json.dumps(cfg))
    script = {
        "version": "1.0",
        "title": "Crossing",
        "total_duration_seconds": 6,
        "voice_performance": {"pacing_profile": "cinematic"},
        "sections": [
            {
                "id": "a",
                "text": "Green.",
                "start_seconds": 0,
                "end_seconds": 1,
                "delivery_cues": {"pace": "brisk", "pause_after_seconds": 2},
            },
            {
                "id": "b",
                "text": "Nobody moved.",
                "start_seconds": 3,
                "end_seconds": 6,
                "delivery_cues": {"pace": "slow", "provider_text": "Nobody... moved."},
            },
        ],
    }
    original = json.dumps(script)
    validate_artifact("script", script)
    channel.check_stage(folder, "script", {"script": script}, "completed")
    assert json.dumps(script) == original


def test_missing_kit(tmp_path):
    with pytest.raises(ValueError, match="approved private kit"):
        channel.verify_pack(tmp_path)


def test_checkpoint_opt_in(folder):
    from tests.contracts.test_phase0_contracts import sample_artifact

    for stage, key in [
        ("research", "research_brief"),
        ("proposal", "proposal_packet"),
        ("script", "script"),
    ]:
        payload = sample_artifact(key)
        if stage == "proposal":
            payload["production_plan"]["pipeline"] = "character-animation"
        write_checkpoint(
            folder.parent,
            folder.name,
            stage,
            "completed",
            {key: payload},
            pipeline_type="character-animation",
            human_approved=True,
        )
    with pytest.raises(CheckpointValidationError, match="Survival"):
        write_checkpoint(
            folder.parent,
            folder.name,
            "character_design",
            "awaiting_human",
            {},
            pipeline_type="character-animation",
        )
    (folder / "survival.json").unlink()
    write_checkpoint(
        folder.parent,
        folder.name,
        "character_design",
        "awaiting_human",
        {},
        pipeline_type="character-animation",
    )


def test_edit_blocks_transcript(folder):
    with pytest.raises(ValueError, match="subtitles"):
        channel.check_stage(
            folder,
            "edit",
            {
                "edit_decisions": {
                    "render_runtime": "remotion",
                    "subtitles": {"enabled": True},
                }
            },
            "completed",
        )


def test_routes_failure_and_rejects_stale_review(folder):
    (folder / "renders").mkdir()
    movie = folder / "renders/final.mp4"
    movie.write_bytes(b"test")
    artifact = {
        "final_review": {"status": "pass"},
        "character_qa_report": {"status": "pass"},
    }
    native = folder / "renders/final-qa/review.json"
    native.parent.mkdir()
    native.write_text(
        json.dumps(dict(sha256=channel.digest(movie), review={"status": "pass"}))
    )
    checks = dict.fromkeys(channel.profile()["review"], True)
    checks["foot_contact"] = False
    report = folder / "channel-review.json"
    report.write_text(json.dumps(dict(sha256=channel.digest(movie), checks=checks)))
    with pytest.raises(ValueError, match="rig_plan"):
        channel.check_stage(folder, "compose", artifact, "completed")
    checks["foot_contact"] = True
    report.write_text(json.dumps(dict(sha256=channel.digest(movie), checks=checks)))
    channel.check_stage(folder, "compose", artifact, "completed")
    native.write_text(
        json.dumps(dict(sha256=channel.digest(movie), review={"status": "revise"}))
    )
    with pytest.raises(ValueError, match="review the current export"):
        channel.check_stage(folder, "compose", artifact, "completed")
    native.write_text(
        json.dumps(dict(sha256=channel.digest(movie), review={"status": "pass"}))
    )
    movie.write_bytes(b"changed")
    with pytest.raises(ValueError, match="review the current export"):
        channel.check_stage(folder, "compose", artifact, "completed")


def test_native_scene_freedom(folder, monkeypatch):
    monkeypatch.setattr(channel, "verify_pack", lambda: None)
    cast = channel.read(channel.HOME / "template.json")
    cast["characters"][0]["required_actions"] += ["open_door"]
    cast["characters"].insert(0, {"id": "friend"})
    channel.check_stage(
        folder, "character_design", {"character_design": cast}, "completed"
    )
    scene = channel.read(channel.HOME / "example.json")
    scene["scenes"][0]["character_actions"][0]["action_sequence"].append("open_door")
    validate_artifact("scene_plan", scene)
    channel.check_stage(folder, "scene_plan", {"scene_plan": scene}, "completed")
    cast["characters"][1]["silhouette_notes"] = "different hat"
    with pytest.raises(ValueError, match="identity"):
        channel.check_stage(
            folder, "character_design", {"character_design": cast}, "completed"
        )
