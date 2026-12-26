# Edit Director - Character Animation Pipeline

For projects with survival.json, read the snapshot and channels/survival/README.md first. Check staging.json against the sample timing rules. Give reactions distinct emotions and a readable hold. Match edits to the measured narration and preserve intentional silence. Keep subtitles off. Keep normal approval gates.

Survival only. Keep background and vector actor scale separate. Include cumulative zoom in the shot plan and retest after reframing.

## Goal

Produce `edit_decisions` and `action_timeline`.

## Process

1. Carry `render_runtime` forward from the approved proposal.
2. Convert scene beats into timed character actions.
3. Add anticipation, hold, action, and follow-through where appropriate.
4. Align mouth/gesture beats to dialogue or music.
5. Keep action density readable.

## Timing Pattern

Most acting beats need:

```text
anticipation -> action -> hold/reaction -> settle
```

Do not animate everything continuously. Holds are part of acting.

## Tool Use

Use `action_timeline_compiler` for a first pass, then revise the timeline if the
acting or rhythm is weak.

## Quality Bar

Every scene has timed actions. Every action maps to a pose, action cycle, or
procedural effect that the renderer can understand.
