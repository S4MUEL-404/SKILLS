---
name: s4-illustration-geometric
description: Redraw a supplied photo as a square retro geometric illustration with large expressive eyes, angular color shapes, dry-pencil lines, cream paper, and an @S4MUEL signature. Use when the user names S4 Ilustration Geometric or explicitly asks for the S4 geometric hand-drawn style.
---

# S4 Ilustration Geometric

## Language

Use the language explicitly requested for the conversation. Otherwise, infer it from the user's own request and the surrounding conversation. Use that language for questions, status updates, and delivery notes. Keep any title supplied for the artwork exactly as written, including its language, spelling, and punctuation. The signature is always `@S4MUEL`.

## Prepare the inputs

1. Use the photo designated for this request as the sole source of scene content. If the photo is missing, ask for it. If several photos are supplied and the source is unclear, ask which one to redraw. Use the designated photo directly when the choice is clear.
2. Identify the intended people, distinguishing features, expression, gaze, pose, camera angle, clothing colors, and props that affect the action or story. Include a title only when the user has explicitly supplied its text.
3. Read the [visual direction and reference index](references/visual-direction.md). Apply the first matching row to select one primary and one supporting reference from the installed skill. Resolve asset paths relative to the index file.
4. Make both reference images and the source photo available to the image tool. Use actual files or attachments. If the tool requires local files, use the actual resolved paths and follow its inspection requirements. If a reference is missing or the available tool cannot accept all three images in a single call, explain what is needed before generating.

## Generate one illustration

Use one image generation call with the primary reference, supporting reference, and source photo in that order. The prompt must map these roles to the actual image order used by the tool.

1. **Primary reference:** Set the silhouette treatment, eye shapes, paper tone, line quality, and color blocking.
2. **Supporting reference:** Refine the relevant framing, interaction, eyewear, or prop treatment.
3. **Source photo:** Determine who appears, their pose, relative placement, gaze, expression, clothing, viewpoint, and essential props.

Request one square canvas. Compose the people and essential props as a cohesive group with connected areas of open cream paper. Retain the pose silhouette and limb overlaps. Simplify background elements and incidental lettering.

If the user supplies a title, set it in light, slanted handwriting at the left or upper left with a mustard-yellow underline. Leave the title area blank otherwise. Use sparse small triangles, starbursts, or pencil marks only where the spacing allows.

Place exactly one small, legible line of dark-gray handwriting in the lower-right corner reading `@S4MUEL`. Exclude reference lettering and signatures, additional credits, and decorative marks attached to the signature. Keep the final image to the redrawn scene on a single canvas.

## Review and deliver

Check the actual result before delivery.

- Pixel width equals pixel height. The image contains one illustration, with no original photo, comparison panels, or reference thumbnails.
- All intended people appear once. Distinguishing features, pose, gaze, expression, viewpoint, and essential props match the source. Closed or obscured eyes stay closed or obscured.
- Angular color shapes, broken dry-pencil lines, expressive visible eyes, and open cream paper are evident.
- The title matches the user's text exactly, or the title area is blank. Read the lower-right signature character by character and verify it is exactly `@S4MUEL`.

For a localized defect, use the current output as the edit base and make one targeted correction while preserving the approved areas. For a composition-wide or aspect-ratio defect, make one replacement generation with the same three inputs and a focused correction to the prompt. Recheck the result. Deliver only the final verified illustration. If a required check still fails or the correction cannot be performed, report the specific issue in the user's language.
