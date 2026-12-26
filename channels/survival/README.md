# Survival channel

This is a preset for the character-animation pipeline. Codex coordinates the directors using the existing checkpoints. The Python commands initialize a project, validate inputs, prepare speech and render a planned episode. They do not write a story or purchase media on their own.

## One-time setup in Codespaces

Use the repository Python environment with requirements.txt installed, Node, FFmpeg and ffprobe. Upload the owner's private archive as survival-private.zip in the workspace root after switching branches. It contains executable character components, references and a voice ID. Only install the owner's copy. Keep credentials in Codespaces secrets. Never commit the pack, generated requests or project media.

~~~bash
npm --prefix remotion-composer ci --ignore-scripts
python scripts/survival.py install survival-private.zip
python scripts/survival.py init rig-check "Cabin test"
python scripts/survival.py preview rig-check
~~~

Open projects/rig-check/renders/preview.mp4. This fixed six-second silent test checks the rig and camera. Remotion may fetch its browser on first use. Set BROWSER_PATH for an existing Chromium binary.

## Each episode

Tell Codex “Survival channel, 30 seconds. A man wakes in an empty city. Show me the script and shot list before spending credits.” Use a separate slug per episode. The executive producer runs the following once for a fresh project.

~~~bash
python scripts/survival.py init empty-city "Last person on Earth"
~~~

Resume the same slug without reinitializing. The project snapshots channel.yaml into survival.json. Pass this guide, that snapshot and the relevant approved artifacts to each director. Use normal OpenMontage preflight, decisions, human approvals and checkpoint writer. Keep unrelated projects unchanged. In a second terminal run python scripts/survival.py watch empty-city to see checkpoint progress. For individual frames follow projects/empty-city/render.log during rendering.

## Director instructions

All paths below are relative to projects/<slug> unless stated otherwise.

1. **Research and proposal**. Identify the central question and verify factual claims. Separate speculation from evidence. Propose character-animation with Remotion, summarize the hook, ending, new art, budget and any unsupported action before production. Keep required runtime disclosures. A different renderer requires leaving this preset.
2. **Script**. Open on an observable contradiction. Let each new detail change what the survivor believes. Prefer conversational narration and dry humor. Leave space for a silent reaction before the payoff. Use one spoken phrase per section. Keep directions outside speech. Set start_seconds and end_seconds to the spoken interval and include silence in total_duration_seconds. Default to 0.45 seconds between sentences and 1.2 before reveals. Respect explicit pauses. Fit the writing to the runtime.
3. **Character design**. Start with the seeded artifacts/character_design.json. Compare with .survival-private/cast.png at repository root. Preserve the silhouette, cap, line weight and proportions. Select only required emotions and actions from the snapshot. Never regenerate the lead inside backgrounds.
4. **Rig plan**. Bind the original Survivor and Expressions components to main_survivor. Document the pose library. Use hold, walk (six steps right), react, sleep or wake (upper body). Split changes into shots. If the idea needs a second actor, hand contact or a new motion, plan a tested rig extension or reframe with an insert before proceeding.
5. **Scene plan**. Use example.json in this guide's folder as a schema example. Establish geography in a wide shot, show the clue, then cut to the face. Maintain screen direction, light and object positions. Specify framing, movement and visible evidence. Use character_scene for one lead with one action and broll for empty shots. Fill the full timeline including pauses without gaps or overlaps.
6. **Assets**. Compare each clean 16:9 plate with the private backyard-c.webp and cabin.webp references. Match watercolor texture, soft depth, readable silhouettes and light direction. Leave negative space around the actor. Save plates in assets/images. Reserve cabin.webp for the private example. Write staging.json keyed by exact scene ID following the adjacent example. Use plate and a two-value zoom for every shot. Use x and feet in 1920 by 1080 coordinates, scale for actor size and optional from and change for the starting expression and fractional reaction time. Check foot contact and crop at both ends.
7. **Narration and edit**. From the repo root run python scripts/survival.py voice <slug> after script approval. This writes local voice-requests.json. Use its inputs with tools/audio/elevenlabs_tts.py only when spending is authorized. Use the private voice at 0.95 speed. Measure the takes and align them at their scheduled starts. Rewrite overlong lines and revise dependent timing through checkpoints. Mix pauses and sound into assets/audio/master.wav matching the timeline within one frame. Disable subtitles explicitly. Match every action_timeline scene to the approved scene ID and times. The renderer uses the scene plan plus staging for motion and the WAV for sound. Reflect edit changes there too.
8. **Compose and review**. After scene_plan, assets and edit are complete run python scripts/survival.py render <slug>. Review renders/episode.mp4 at normal speed with sound. Have a separate reviewer inspect cuts, character consistency, acting, geography, artwork, voice, pauses and synchronization. Record timecoded evidence in the review. Mark only inspected checks true in channel-review.json. For failures return to the owner named in channel.yaml, regenerate affected work and review the new export. Complete final_review through the normal checkpoint writer. Each render resets review and binds it to the file hash. Package locally. External publication requires explicit authorization.
