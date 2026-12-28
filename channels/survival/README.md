# Survival channel

This is a preset for the character-animation pipeline. Codex coordinates the directors using the existing checkpoints. The Python commands stage private inputs and invoke OpenMontage video_compose. They do not write a story or purchase media on their own.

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
- **Check before showing.** Use a project-specific scene with the private rig. Film.tsx is a diagnostic example only. For react, set distinct starting and ending emotions. At 30 fps allow 9 frames for the expression transition or 16 for waking, then at least 15 frames to read the result. Use a different shot length or an earlier change if needed. Review the first frame, motion, last pose and cut at normal speed. If only stills are accessible, disclose that motion remains unverified. Record the art source, a specific observation about the background and one about acting. Ask for sample approval separately from any spending decision.

## Director instructions

All paths below are relative to projects/<slug> unless stated otherwise.

Use the original character-animation directors, schemas, human approvals and reviewer. The channel supplies the recurring lead and watercolor art direction. The actions in channel.yaml describe the starter rig. They do not limit the cast, action sequences, cuts, camera blocking or story. Apply this to existing survival.json projects too.

1. **Proposal and script.** Use the original directors and Voice Performance Director. For the React lead propose render_runtime=remotion with composition_mode=atelier. Record approval before locking either. On resume, resolve an absent or different mode through the normal decision process. Never silently switch engines.
2. **Characters and scenes.** Start with artifacts/character_design.json. Keep main_survivor and compare to the private cast reference. Add other characters as needed. Plan an action timeline, poses and continuity using the standard directors. Test new rig movements before promising them. Preserve geography across cuts. Show the character reacting to clues.
3. **Private assets.** Run `python scripts/survival.py stage-rig <slug>`. It copies only the verified Survivor.tsx and Expressions.tsx to ignored remotion-composer/projects/<slug>/. Import them locally from the episode's index.tsx. Survivor expects six ordered blink frame numbers for two blinks. Keep artwork separate from the actor. Follow VISUAL_STYLE.md, check actual backgrounds at peak zoom and keep all private sources out of public/. Use staging.json for zoom measurements only.
4. **Original edit workflow.** Carry the approved runtime, cuts, timeline and composition mode into edit_decisions. For atelier, author the episode-specific scenes in the staged index.tsx. Set bespoke.entry to that file, bespoke.composition_id to its registered ID, bespoke.art_direction to the episode treatment, and bespoke.public_dir to its dedicated media directory containing only the chosen images and approved audio. Compose the mix in the entry with Audio and staticFile. Preserve original tts_selector and voice direction. Use lib.survival.preferred_elevenlabs_voice() only for ElevenLabs when no explicit voice was chosen. Ignore obsolete timing defaults. Disable subtitles.
5. **Compose.** Use video_compose for samples and finals. After approved checkpoints, `python scripts/survival.py render <slug>` passes the original edit decisions and manifest to that tool. It supplies the proposal, script and optional measured assets/audio/transcript.json with word_timestamps for review. It records the native report and sampled frames under renders/final-qa/ and verifies renders/final.mp4. The preview command is only a cabin diagnostic. Never reuse its fixed timeline as an episode.
6. **Review.** Follow the original Compose Director. Run character_animation_reviewer on the actual preview, rig, poses and timeline. Inspect renders/final.mp4 at normal speed with sound and have a separate reviewer examine acting, continuity, artwork and sync. Record timecoded evidence and mark only inspected checks in channel-review.json. Resolve any warnings or failures before completing final_review and character_qa_report through the normal checkpoint writer. A render alone is not approval. Keep delivery local unless publication is explicitly authorized.
