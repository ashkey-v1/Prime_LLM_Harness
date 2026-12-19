---
name: image-generation-workflows
description: Plan, prompt, generate and refine original image assets while preserving composition, subject constraints, visual consistency and delivery requirements.
---

# Image Generation Workflows

Treat generation as an iterative art-direction process. A prompt is a specification, not a guarantee; inspect the actual result and correct visual failures.

## Workflow
1. Confirm the intended asset, where it will appear, audience, aspect ratio, resolution, transparency and whether exact text or factual accuracy is required.
2. Separate required subject details, composition, style, lighting, palette, background, exclusions and reference constraints.
3. Choose a visual hierarchy and camera/framing before writing prompt detail. State what must remain consistent across variations.
4. Use references only for the aspects they are intended to guide. Do not let an unrelated reference override subject identity, layout or user constraints.
5. Generate a small set of purposeful variations; change one major variable at a time when diagnosing a weak result.
6. Inspect subject fidelity, anatomy/geometry, object count, composition, text, edges, lighting, artifacts, crop and background.
7. Refine the prompt or reference strategy based on observed defects; do not claim that the model followed constraints unless the image confirms it.
8. Export in the required format/size and reopen the saved asset to verify dimensions, transparency, color and file integrity.

## Prompt structure
Subject and action → composition/framing → environment → visual language/materials → lighting/color → camera/perspective → required details → exclusions → output constraints.

## Rules
- Do not use generated images as factual evidence.
- Exact typography, logos, diagrams and UI text require careful inspection and may need post-editing with deterministic tools.
- Do not reproduce a living artist's style; describe visual properties instead.
- Preserve likeness/identity constraints only as permitted and requested.
- Track source/reference provenance and usage rights.
- Keep originals and iterations distinct; never overwrite a source image unintentionally.

## Selective references
- `references/fundamentals.md` — composition, reference control and iteration.
