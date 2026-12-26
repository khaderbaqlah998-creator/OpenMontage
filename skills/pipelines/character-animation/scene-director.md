# Scene Director - Character Animation Pipeline

For projects with survival.json, read the snapshot and channels/survival/README.md first. Track the same landmark, light direction and walking surface across cuts. Pair each clue with a visible response. Leave time to see the final pose. Keep normal approval gates. For Survival visuals, follow channels/survival/VISUAL_STYLE.md and inspect the selected images before planning, generation or review.

Survival only. Plan the tightest background scale per shot using the camera detail table. Above 2× request a new illustrated angle and restart near 1×.

## Goal

Produce a `scene_plan` where each scene is feasible for rigged character
animation.

## Scene Planning Fields

For each scene, include:

- character IDs,
- emotional beat,
- action sequence,
- camera/framing,
- background,
- props,
- effects,
- required assets,
- transition notes.

Use `type: "character_scene"` for rigged character acting scenes. Store
character-specific detail in `character_actions`; do not put per-scene acting
data in arbitrary metadata because the shared `scene_plan` schema rejects
unknown per-scene fields.

## Complexity Budget

Prefer fewer, stronger shots:

- one establish,
- one action beat,
- one reaction beat,
- one resolution beat.

Avoid scenes that require many unique views or complex physical contact unless
the user approved that complexity.

---

## Gate Reminder (Binding)

This stage gates on human approval (`human_approval_default: true`). After review passes:
checkpoint with `status="awaiting_human"`, present the summary (the Backlot board renders
the artifact), and **END YOUR TURN**. Do not start the next stage in the same response.
Approval is per-gate — an earlier "go ahead" does not cover this gate.
