---
name: animation-forge
description: Provide motion-design judgment and implementation guidance for purposeful, performant and accessible web animation.
---

# Animation Forge — Focused Motion Guide

Motion should communicate hierarchy, state or narrative. Do not animate everything.

## Before implementation
1. Identify what motion should help the user notice, understand or feel.
2. Choose a small motion vocabulary: entrance, emphasis, transition, feedback or scroll choreography.
3. Select the lightest suitable technology already present in the project. Prefer CSS for simple transitions; use GSAP or a motion library only when complexity justifies it.
4. Define timing, easing, stagger and reduced-motion behavior before coding.

## Craft rules
- Use consistent timing and easing; avoid random movement and excessive bounce.
- Sequence motion around content hierarchy; do not delay access to essential content.
- Keep hover/focus feedback immediate and subtle.
- Scroll effects must not hijack navigation or cause layout jumps.
- Respect prefers-reduced-motion and provide usable no-animation behavior.
- Avoid continuous GPU-heavy effects, unnecessary 3D and large animation dependencies.
- Verify on a real rendered page and representative mobile hardware.

## Selective references
- references/micro-interactions.md — buttons, controls and feedback.
- references/scroll-choreography.md — scroll reveals, pinning and parallax.
- references/page-transitions.md — navigation and loading transitions.
- references/gsap-recipes.md — only when GSAP is selected.
- references/physics-and-3d.md — only for justified physics/3D work.
- references/remotion-motion-graphics.md — motion-video workflows.

The original full guide is preserved at references/full-guide.md. Read it only for advanced motion direction not covered here. Never bulk-read every recipe.
