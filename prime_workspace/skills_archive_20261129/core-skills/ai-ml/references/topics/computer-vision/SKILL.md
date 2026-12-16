---
name: computer-vision
description: "Build image and video understanding pipelines with preprocessing, model selection and evaluation of visual outputs. Triggers on: Object detection, classification, OCR, image inspection and camera-based systems."
---

# Computer Vision

Evaluate on representative images and account for lighting, scale and domain shift.

## When to activate

Object detection, classification, OCR, image inspection and camera-based systems.

## Operating procedure

1. Define visual task and target conditions
2. Inspect image quality and labeling
3. Choose model and preprocessing
4. Evaluate precision, recall and failure slices
5. Test privacy, speed and deployment constraints.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Evaluation reflects real capture conditions
- [ ] False positives and negatives are reviewed
- [ ] Image data is handled appropriately
- [ ] Latency fits application.

## Common failure modes

- Do not assume benchmark images match deployment
- Avoid sensitive inference
- Do not report uncertain detections as facts.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
