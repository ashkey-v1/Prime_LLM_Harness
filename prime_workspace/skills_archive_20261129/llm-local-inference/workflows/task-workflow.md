# Local LLM Inference and Optimization: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Record CPU, GPU, VRAM, RAM, driver and model format
2. Choose model and quantization with memory headroom
3. Configure context, batch, threads and GPU layers incrementally
4. Benchmark prompt processing, generation, memory and cold start separately
5. Evaluate quality with repeatable representative prompts.

## Verify

- [ ] Model fits with headroom
- [ ] GPU offload is confirmed
- [ ] Speed and quality are measured
- [ ] Build, model and settings are recorded.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
