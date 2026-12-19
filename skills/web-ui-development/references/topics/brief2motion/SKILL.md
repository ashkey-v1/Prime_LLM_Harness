---
name: brief2motion
description: Create a bespoke website visual direction from a brief when a dedicated style-selection process is useful.
---

# Brief to Website

This is an optional design-direction workflow, not a required second implementation workflow. Use it only when the user asks for help choosing a visual style, delegates that choice, or the brief genuinely leaves a major visual direction unresolved.

## Workflow

1. Reuse the user's stated audience, goal, content, stack and preferences. Do not ask for details already supplied.
2. If the visual direction is still materially unresolved, inspect the concise style catalogue and offer a small set of distinct choices with one recommendation. Ask one question, then wait.
3. If the user has already specified a direction or delegated the choice, do not ask them to choose again. Make a reasoned selection and proceed.
4. Read only the selected style guide and any one directly relevant reference.
5. Hand implementation to the parent Web UI Development / Frontend Development workflow. Do not duplicate its project inspection, coding or verification steps.

## Design rules

- Create an original design; do not copy a template or reproduce a reference site.
- Avoid generic gradients, glass cards, repeated card grids and decorative UI without purpose.
- Prioritize the first viewport without neglecting the rest of the page.
- Preserve media aspect ratios and use purposeful motion.
- Never claim browser inspection if no rendered preview was available.

## Style selection map

The catalogue is `references/styles.md`. Read it only when style selection is actually needed. The library currently contains 32 indexed style files under `references/styles/`; inspect the directory if the catalogue and filesystem disagree.

When a style is selected, read only its corresponding file. Do not load all styles, references, patterns or stack guides. If the user has specified a style, load that style directly and do not ask them to repeat the preference.
