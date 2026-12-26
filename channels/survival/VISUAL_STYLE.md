# Illustrated Watercolor C

Use this guide for all Survival proposals, samples, scenes, artwork and reviews. Keep the current character-animation pipeline. The same rules apply on resume.

## Select references before drawing

From the repository root run `python scripts/survival.py references city` or substitute a key below. The first run can install the private survival-references.zip from the root. Files stay under .survival-private/references. Open the listed images and compare them visually. The private index.html shows all the illustrations. A file name typed into a prompt cannot convey the picture.

| Key | Inspect | What to carry forward |
| --- | --- | --- |
| backyard | backyard-c.webp | Primary style. Fine broken lines on bark and leaves, grouped grass, quiet ground, distant houses with less contrast. Transfer brushwork to the new setting. |
| snow | cabin.webp | Footprints, a cool blue distance and one amber window. Leave bright ground under dark feet. |
| interior | interior.webp | Window on the left, hearth on the right, rack beyond it. Keep the same light and prop positions across cuts. |
| hearth | interior.webp and hearth.webp | Dedicated insert. Match the stones and log angles. Animate the ember separately. |
| rack | interior.webp and rack.webp | Curved rods, hatchet on the right, chipped wood. Match the room's floor line. |
| city | city.png | An empty intersection. Readable crosswalk, perspective and cool shadows with restrained dawn light. |
| street | city.png and street.png | Sidewalk view. Varied shop fronts, distinct awnings and one consistent sun direction. |
| rooftop | city.png and rooftop.png | Skyline reveal. Preserve warm haze and leave room for a small silhouette. |
| bedroom | bedroom.png | Morning light through the window and a clear patch for the waking close-up. |
| desert | desert.png | Layered mesas, brush clusters, cool far peaks and a readable path through warm sand. |
| hotel | hotel.png | Layout only. The actor is part of this example. Use the clean bedroom for lighting guidance and describe the hotel layout in words. |
| character | cast.png and expressions.png | Compare face, proportions, brows and mouth. Use the live Survivor and Expressions components for acting. Keep the backward navy cap, gold star and turquoise accent. |

## Direct the shot

1. State the story clue, where the viewer should look, horizon, clear acting space and light direction. Use one establishing view per location to anchor later angles. The earlier city, hotel and desert panels are composition suggestions. They need a full-resolution illustration for production. Avoid enlarging a panel into the final background.
2. For a new background, the command prints a local request with actual image paths. Replace the scene description using the optional quoted second argument. Prefer the approved establishing view for a returning location. Keep image one as the linework reference. Keep actors and animated props separate. A close-up that loses detail needs a new illustration.
3. Only with authorization for the provider, image disclosure and cost, use the printed object as inputs for OpenMontage's direct OpenAI image tool. Its edit mode attaches the files. For another approved provider map these paths to its image input field. If references cannot be supplied, stop and explain the limitation. Never send the private archive, rig, voice file or entire gallery. The command itself runs offline.
4. Review the first image alongside the references before making variants. Check line weight, large color shapes, distance, warmth, ground contact and readability at thumbnail size. Check for painted-in people, stray lettering, repeated window grids, excess blur and changed landmarks. Record the reference names, prompt, tool, result and any mismatches in the existing asset notes. Keep playback review separate from still review.
