# Asset Director - Character Animation Pipeline

For projects with survival.json, read the snapshot and channels/survival/README.md first. Apply the Survival sample rules to every background. Use assets/images for channel plates in place of the generic backgrounds directory. Keep the actor separate. Record provenance and check the artwork against the private references. Keep normal approval gates. For Survival visuals, follow channels/survival/VISUAL_STYLE.md and inspect the selected images before planning, generation or review.

Survival only. For approved new backgrounds use the built-in Codex image tool with the selected files as inputs. Follow the channel README for the shell workflow. Never fall back to separately billed API calls. Verify both native dimensions at maximum zoom. Use the establishing image to guide dedicated inserts. Do not upscale a soft crop.

For Survival narration, follow the standard Voice Performance Director and tts_selector workflow described in the channel README. The saved ElevenLabs voice is optional.

## Goal

Produce `asset_manifest` with character parts, backgrounds, props, audio, music,
and preview artifacts.

## Layer 3 Gate

Before authoring or generating animation assets, read the relevant Layer 3 skills:

- `character-rigging`
- `svg-character-animation`
- `pose-library-design`
- `canvas-procedural-animation` when p5/canvas effects are used
- `character-animation-qa` before review
- `gsap-core`, `gsap-timeline`, and `gsap-react` for GSAP/Remotion work
- `remotion` and `remotion-best-practices` for Remotion render work
- `hyperframes` and `hyperframes-cli` for HyperFrames work

Before image/TTS/music generation, read the tool's `agent_skills` from the
registry.

## Asset Organization

Write character assets under:

```text
projects/<project-name>/assets/characters/<character-id>/
```

Use subfolders:

```text
parts/
poses/
previews/
```

Generated backgrounds go under:

```text
projects/<project-name>/assets/backgrounds/
```

## Process

1. Produce or source only the parts required by `rig_plan`.
2. Keep each moving part separate.
3. Preserve transparent backgrounds for parts.
4. Record prompts, seeds, providers, and model names.
5. Build a small preview before full asset expansion.

## Quality Bar

All parts referenced by `rig_plan` must exist before compose. Missing parts are a
blocker unless the action timeline removes the action requiring them.

---

## Gate Reminder (Binding)

This stage gates on human approval (`human_approval_default: true`). After review passes:
checkpoint with `status="awaiting_human"`, present the summary (the Backlot board renders
the artifact), and **END YOUR TURN**. Do not start the next stage in the same response.
Approval is per-gate — an earlier "go ahead" does not cover this gate.
