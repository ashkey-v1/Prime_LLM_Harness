# Speech Synthesis and Voice Output: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context.

## Prepare and execute

1. Choose voice and runtime for target language
2. Measure first-audio latency and total duration
3. Segment text at natural boundaries
4. Handle cancellation and playback queue
5. Test pronunciation, long text and concurrent requests.

## Verify

- [ ] First-audio delay is measured
- [ ] Playback can be interrupted
- [ ] Pronunciation is acceptable
- [ ] No duplicate or stale speech plays.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approvals still needed. Never report an unrun test as passed.
