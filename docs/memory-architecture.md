# PRIME V2 Memory

## Design

PRIME decides when memory is useful through the native OpenAI-compatible tool interface exposed by llama.cpp. Python does not inspect user phrases or run a second automatic extraction pass.

## Two stages

- **Active memory:** compact summaries for personal and work context, loaded at conversation start.
- **Extended memory:** detailed structured records, retrieved on demand through the model-callable memory tool.

Both stages live in one SQLite database. Active summaries are derived views of extended records, not a second source of truth.

## Database

- `personal_memory` — personal facts and preferences.
- `work_memory` — projects, decisions, progress, and constraints.
- `active_memory` — compact always-loaded summaries.
- `memory_revisions` — previous snapshots and change descriptions.

Records have an ID, domain, type, subject, JSON content, revision, timestamps, and source. A normalized type/subject pair is unique within each domain.

## Model-callable memory tool

The runtime exposes one tool:

`memory — Store, update, and retrieve user memory.`

Its operations are:

1. **store** — create a personal or work record.
2. **update** — update an existing record using its exact ID and expected revision.
3. **retrieve** — search active summaries or extended records.

There is no model-callable delete operation. Work duplicates are not overwritten: a duplicate response includes the existing record, allowing the model to retrieve and merge it through an explicit revision-checked update.

The runtime validates arguments, uses `MemoryLifecycle` for writes, verifies persisted records, and returns tool results to the model. The API tool schema is the source of truth; the system prompt does not repeat tool instructions.

## Active-summary lifecycle

`MemoryLifecycle` regenerates the affected domain's active summary after a successful create or update. Removing the final record in a domain removes its active summary. Startup creates missing summaries when extended records exist.

If summary generation fails, stale active context is removed while extended records remain intact. The summary can be regenerated on a later startup.

## Deliberate exclusions

- No phrase-based memory triggers.
- No automatic conversation-wide extraction or checkpoint pipeline.
- No embeddings or vector database.
- No separate memory service or hidden planner.
- No broad shell or operating-system tools.
- No model-callable permanent deletion.

`MemoryStore` remains the low-level SQLite API. Application writes go through `MemoryLifecycle` so active summaries stay synchronized.
