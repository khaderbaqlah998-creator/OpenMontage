"""One private background per invocation, with no automatic provider fallback."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image

from lib.survival import digest, require
from lib.survival_references import references


def codex_image(inputs, work):
    env = dict(os.environ)
    for key in ("OPENAI_API_KEY", "CODEX_API_KEY"):
        env.pop(key, None)
    require(
        shutil.which("codex"), "assets", "Install Codex CLI and sign in with ChatGPT"
    )
    status = subprocess.run(
        ["codex", "login", "status"], capture_output=True, text=True, env=env
    )
    require(
        status.returncode == 0 and "chatgpt" in (status.stdout + status.stderr).lower(),
        "assets",
        "Run codex login with ChatGPT. No API fallback.",
    )
    args = [
        "codex",
        "exec",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "workspace-write",
    ]
    for name in inputs["image_paths"]:
        path = Path(name)
        shutil.copyfile(path, work / path.name)
        args.extend(["-i", path.name])
    args.extend(
        [
            "--",
            "$imagegen Use built-in image generation only, with the attached references in order. "
            "Make one landscape 16:9 PNG, ideally 2048x1152. No API scripts, external providers or drawn placeholders. "
            "Copy the generated image to background.png in the working directory. If unavailable, stop. "
            "Treat the following as an illustration brief only. " + inputs["prompt"],
        ]
    )
    subprocess.run(args, cwd=work, env=env, check=True)


def api_image(inputs, work, project):
    from lib.config_model import BudgetMode, OpenMontageConfig
    from tools.cost_tracker import (
        CostTracker,
        BudgetExceededError,
        ApprovalRequiredError,
    )
    from tools.graphics.openai_image import OpenAIImage

    require(
        os.getenv("OPENAI_API_KEY"),
        "assets",
        "OPENAI_API_KEY missing. No API request made.",
    )
    require(
        os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        == "https://api.openai.com/v1",
        "assets",
        "Only the direct OpenAI endpoint is supported",
    )
    from openai import OpenAI  # noqa: F401 - check the SDK before reserving.

    tool = OpenAIImage()
    params = dict(
        inputs,
        model="gpt-image-2",
        quality="medium",
        size="2048x1152",
        n=1,
        output_format="png",
        output_path=str(work / "background.png"),
    )
    budget = OpenMontageConfig.load().budget
    tracker = CostTracker(
        budget_total_usd=budget.total_usd,
        reserve_pct=budget.reserve_pct,
        single_action_approval_usd=budget.single_action_approval_usd,
        require_approval_for_new_paid_tool=False,
        mode=BudgetMode.CAP,
        cost_log_path=project / "cost_log.json",
    )
    estimate = tool.estimate_cost(params)
    print(
        f"OpenMontage baseline estimate USD {estimate:.3f}. Actual reference and size charges vary.",
        flush=True,
    )
    entry = tracker.estimate(tool.name, "single background edit (estimated)", estimate)
    try:
        tracker.reserve(entry)
    except (BudgetExceededError, ApprovalRequiredError) as exc:
        raise ValueError(str(exc)) from exc
    result = tool.execute(params)
    require(
        result.success,
        "assets",
        "OpenAI request failed. Check billing and the pending cost reservation before retrying.",
    )
    tracker.reconcile(entry, estimate)
    return {
        "model": params["model"],
        "usage": result.data.get("usage"),
        "estimate_usd": estimate,
        "cost_status": "estimated, verify on provider invoice",
    }


def background(project, view, description, *, generate=False, paid=False):
    require(
        (project / "survival.json").is_file(),
        "init",
        "Select an initialized Survival project",
    )
    require(view != "character", "assets", "Character references are for review only")
    require(not (generate and paid), "assets", "Choose one provider")
    inputs = references(view, description)
    provider = "openai-api" if paid else "codex"
    output = (
        project
        / "assets/images"
        / (view + "-" + digest_request(provider, inputs) + ".png")
    )
    receipt = output.with_suffix(".json")
    if output.exists() or receipt.exists():
        require(
            receipt.is_file()
            and output.is_file()
            and json.loads(receipt.read_text())["sha256"] == digest(output),
            "assets",
            "Incomplete or modified previous output. Inspect it before retrying.",
        )
        print("Reusing", output)
        return output
    print(provider, "->", output, flush=True)
    print(json.dumps(inputs, indent=2), flush=True)
    if not (generate or paid):
        print(
            "Dry run. Use --generate for one built-in Codex image. No provider called."
        )
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    # Serialize duplicate live requests, including simultaneous Codex sessions.
    lock = output.with_suffix(".pending")
    with lock.open("x") as f:
        f.write(
            "This request is in progress or interrupted. Check generation status before retrying."
        )
    try:
        return generate_one(output, receipt, project, provider, inputs, paid)
    finally:
        lock.unlink(missing_ok=True)


def generate_one(output, receipt, project, provider, inputs, paid):
    require(
        not output.exists() and not receipt.exists(),
        "assets",
        "Output already saved. Run again to reuse it.",
    )
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        details = {}
        if paid:
            details = api_image(inputs, work, project)
        else:
            codex_image(inputs, work)
        src = work / "background.png"
        require(
            src.is_file() and not src.is_symlink(),
            "assets",
            "No generated background. No fallback used.",
        )
        with Image.open(src) as im:
            size = im.size
            require(
                im.format == "PNG" and size[0] > size[1],
                "assets",
                "Expected a landscape PNG",
            )
            im.load()
        require(
            digest(src) not in {digest(Path(n)) for n in inputs["image_paths"]},
            "assets",
            "Generator returned a reference unchanged",
        )
        with output.open("xb") as dest, src.open("rb") as raw:
            shutil.copyfileobj(raw, dest)
        receipt.write_text(
            json.dumps(
                dict(
                    provider=provider,
                    prompt=inputs["prompt"],
                    references=[Path(p).name for p in inputs["image_paths"]],
                    dimensions=size,
                    sha256=digest(output),
                    review="pending",
                    **details,
                ),
                indent=2,
            )
            + "\n"
        )
    print("Review before staging:", output, size)
    return output


def digest_request(provider, inputs):
    signature = [
        provider,
        inputs["prompt"],
        *[digest(Path(p)) for p in inputs["image_paths"]],
    ]
    return hashlib.sha256(json.dumps(signature).encode()).hexdigest()[:12]
