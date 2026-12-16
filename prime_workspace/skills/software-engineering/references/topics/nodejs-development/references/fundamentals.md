# Node.js Fundamentals

## Event loop
Node handles many I/O operations through asynchronous APIs, but CPU-heavy JavaScript and synchronous filesystem/crypto work block the event loop. Offload CPU-heavy work only when measurement justifies worker threads or processes.

## Streams and backpressure
Streams bound memory when producers respect consumer speed. Handle errors, close/destroy events and pipeline completion; do not buffer unbounded input into memory.

## Process lifecycle
Handle signals and graceful shutdown. Stop accepting work, drain or cancel in-flight requests, close connections and release resources within a bounded deadline.

## Reliability
Set timeouts for outbound requests, bound concurrency/retries, validate environment and CLI inputs, and use meaningful exit codes. Avoid shell injection and unsafe path assumptions.
