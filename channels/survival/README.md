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

## Private visual references

Keep the original character kit installed. Place survival-references.zip in the repository root and run `python scripts/survival.py install-references`. This verifies the gallery and leaves the existing rig and voice untouched. For every visual task, including existing projects, read [VISUAL_STYLE.md](VISUAL_STYLE.md) and use its reference selection before proposing or generating artwork. Example offline command:

~~~bash
python scripts/survival.py references city "Empty city at rush hour, no cars, a crosswalk and an empty bus shelter on the right"
~~~

## Create a background

Use the existing project slug. Run from a shell in the repository root. This prints the verified input paths and prompt without calling a model.

~~~bash
python scripts/survival.py background empty-city city "At sunrise, a deserted avenue with an empty bus shelter on the right. No cars."
~~~

After approval for one illustration, append `--generate` to use the current Codex CLI signed in with ChatGPT. It invokes built-in image generation with the selected references in a temporary working directory and uses your plan allowance. If running inside Codex itself, use the native image tool with those same verified files directly instead of recursively launching another CLI session. Preserve the resulting PNG under assets/images and record the reference names in the asset notes.

The shell command saves a PNG and a review record in projects/<slug>/assets/images. It reuses the verified output for an identical request. Change the description to request a variation. Review the actual size, art and framing, then use the PNG basename in staging.json. This does not approve any checkpoint. A stale .pending file after interruption requires checking the previous run before removing the lock.

Only if the user expressly chooses separate API billing for one image, use `--paid-api` instead of `--generate`. This uses the repository OpenAI adapter with GPT Image 2, medium quality, one 2048×1152 edit. It requires the OpenAI SDK and OPENAI_API_KEY from the environment. Never paste keys into chat or commit credentials. The project's cost log uses the adapter's baseline estimate, not a billing ceiling. Reference inputs and output dimensions affect actual cost. Reconcile against provider usage before scaling. A failed API request leaves its reservation pending for review. Neither route retries through the other.

## Each episode

Tell Codex “Survival channel, 30 seconds. A man wakes in an empty city. Show me the script and shot list before spending credits.” Use a separate slug per episode. The executive producer runs the following once for a fresh project.

~~~bash
python scripts/survival.py init empty-city "Last person on Earth"
~~~

Resume the same slug without reinitializing. The project snapshots channel.yaml into survival.json. Pass this guide, that snapshot and the relevant approved artifacts to each director. Use normal OpenMontage preflight, decisions, human approvals and checkpoint writer. Keep unrelated projects unchanged. In a second terminal run python scripts/survival.py watch empty-city to see checkpoint progress. For individual frames follow projects/empty-city/render.log during rendering.

## Survival sample rules

Apply these rules to new and resumed Survival projects, including proposal samples. Keep the existing stages and approvals. A request for planning only ends with drafts. Do not produce a movie, call a provider or mark drafts approved in that case.

- **Choose the artwork first.** Inspect the actual private cabin and backyard references. Reuse a suitable approved location if available. Otherwise propose one clean, illustrated 16:9 background with no lead baked in. Specify the horizon, walking surface, light source, near/middle/far details and one story clue. Use the references for brushwork, soft distance and restrained color. Keep the blue cap readable. For example, an empty avenue could have a chipped curb, an empty glass shelter and distant hazy towers, with the same shelter on screen right in every angle.
- **When art is missing**, give the user the missing view and a ready-to-use illustration prompt. Wait for supplied art or authorization for the proposed image method. Never silently draw substitute scenery from repeated shapes, blur or noise. Code can animate the rig, props, light and weather. Only use temporary scenery on explicit request and label the result a motion test. It cannot approve the environment.
- **Test a story beat.** After concept approval, plan 10–15 seconds around one location. Establish the space, let the survivor act, show the clue and hold on the changed expression. Use an insert only when it adds evidence. A zoom alone cannot demonstrate acting. Keep the subject grounded, with a clear contact point or a motivated close crop. For example, allow 2 seconds for the street, 3 for waking, 2 for the signal and 3 for a worried reaction.
- **Check before showing.** Use the current channel Film.tsx with the existing private rig. For react, set distinct starting and ending emotions. At 30 fps allow 9 frames for the expression transition or 16 for waking, then at least 15 frames to read the result. Use a different shot length or an earlier change if needed. Review the first frame, motion, last pose and cut at normal speed. If only stills are accessible, disclose that motion remains unverified. Record the art source, a specific observation about the background and one about acting. Ask for sample approval separately from any spending decision.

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
