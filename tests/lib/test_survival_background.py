import base64
import io
import json
from types import SimpleNamespace

import pytest
from PIL import Image
from lib import survival_background as bg


@pytest.fixture
def scene(tmp_path, monkeypatch):
    (tmp_path / "survival.json").write_text("{}")
    refs = [tmp_path / "backyard-c.webp", tmp_path / "city.png"]
    for ref in refs:
        ref.write_bytes(b"reference")
    monkeypatch.setattr(
        bg,
        "references",
        lambda v, d: dict(
            image_paths=list(map(str, refs)),
            prompt=d,
            generation_mode="edit",
            size="2048x1152",
        ),
    )
    monkeypatch.setenv("OPENAI_API_KEY", "fake")
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.setattr(bg.shutil, "which", lambda name: "codex")
    return tmp_path


def test_codex_default_reuse(scene, monkeypatch):
    calls = []

    def fake(args, **opts):
        calls.append(args)
        assert "OPENAI_API_KEY" not in opts["env"]
        if args[1] == "login":
            return SimpleNamespace(
                returncode=0, stdout="", stderr="Logged in using ChatGPT"
            )
        assert args.count("-i") == 2
        for name in ("city.png", "backyard-c.webp"):
            assert name in args and (opts["cwd"] / name).read_bytes() == b"reference"
        Image.new("RGB", (128, 72)).save(opts["cwd"] / "background.png")

    monkeypatch.setattr(bg.subprocess, "run", fake)
    assert bg.background(scene, "city", "sunrise") is None
    assert not calls
    out = bg.background(scene, "city", "sunrise", generate=True)
    assert out.exists() and "fake" not in out.with_suffix(".json").read_text()
    assert bg.background(scene, "city", "sunrise", generate=True) == out
    assert len(calls) == 2


def test_failure_never_calls_paid_route(scene, monkeypatch):
    monkeypatch.setattr(
        bg, "api_image", lambda *args: pytest.fail("unexpected paid fallback")
    )
    monkeypatch.setattr(bg, "codex_image", lambda *args: None)
    with pytest.raises(ValueError, match="No generated"):
        bg.background(scene, "city", "sunrise", generate=True)
    monkeypatch.delenv("OPENAI_API_KEY")


def test_missing_key(scene, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY")
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        bg.background(scene, "city", "sunrise", paid=True)


def test_api_edit_multipart(scene, monkeypatch):
    import openai, httpx

    buf = io.BytesIO()
    Image.new("RGB", (128, 72)).save(buf, format="PNG")
    calls = []

    def reply(request):
        calls.append(request.url.path)
        payload = request.read()
        assert (
            b'filename="city.png"' in payload
            and b'filename="backyard-c.webp"' in payload
        )
        assert b"2048x1152" in payload
        return httpx.Response(
            200,
            json={
                "created": 1,
                "data": [{"b64_json": base64.b64encode(buf.getvalue()).decode()}],
            },
        )

    real = openai.OpenAI
    monkeypatch.setattr(
        openai,
        "OpenAI",
        lambda **kw: real(
            **kw, http_client=httpx.Client(transport=httpx.MockTransport(reply))
        ),
    )
    out = bg.background(scene, "city", "sunrise", paid=True)
    assert calls == ["/v1/images/edits"]
    assert out.read_bytes() == buf.getvalue()
    assert (
        json.loads((scene / "cost_log.json").read_text())["entries"][0]["status"]
        == "completed"
    )
