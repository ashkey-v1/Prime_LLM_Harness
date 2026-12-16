---
name: audio-processing
description: Capture, clean, edit and analyze audio while preserving intelligibility, natural tone, dynamics and correct export settings.
---

# Audio Processing

Preserve the original recording and make conservative, reversible improvements. The goal is clear, natural sound—not maximum processing.

## Workflow
1. Identify source format, sample rate, bit depth, channel layout, duration and target platform/use.
2. Listen to the full source. Inspect clipping, noise, hum, room tone, plosives, sibilance, channel imbalance and unwanted gaps.
3. Duplicate the source or use a non-destructive processing chain.
4. Apply corrective steps in order: edit obvious defects, remove steady noise conservatively, high-pass only when useful, EQ for clarity, compression for dynamics, de-essing/de-clicking if needed.
5. Set loudness and true-peak targets from the actual delivery specification; do not assume peak normalization alone meets platform loudness.
6. Export the required codec, sample rate, bit depth and channels. Avoid repeated lossy conversion.
7. Reopen the saved export, inspect metadata and listen to the complete result on headphones and representative speakers.

## Processing judgment
- Reduce noise only until speech is intelligible; artifacts from aggressive denoising can be worse than low-level background noise.
- Avoid over-compression, harsh EQ, excessive gating and unnatural silence.
- Preserve natural breaths and room tone unless the brief requires a different style.
- Check mono compatibility and phase issues when combining channels.
- Keep processing headroom and prevent clipping/true-peak overs.

## Quality gate
No clipped peaks; speech remains natural and intelligible; loudness/format match the destination; edits are clean; complete export has been auditioned.

## Selective references
- `references/fundamentals.md` — levels, noise and signal-chain choices.
