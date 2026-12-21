# PRIME V2 Memory

## Design

PRIME keeps its existing SQLite memory store and lifecycle. Automatic memory is a small extension: completed conversation turns are recorded locally, then reviewed outside the active conversation path. There is no separate memory agent or service.

## Two stages

- **Active memory:** compact summaries for personal and work context, loaded into the conversation context.
- **Extended memory:** detailed structured records retrieved on demand through the model-callable memory tool.

Both stages live in the same SQLite database. Active summaries are derived views of extended records, not a second source of truth.

## Database

- `personal_memory` — personal facts and preferences.
- `work_memory` — projects, decisions, progress, and constraints.
- `active_memory` — compact always-loaded summaries.
- `memory_revisions` — previous snapshots and change descriptions.
- `conversation_journal` — temporary, unprocessed completed chat turns.

Records have an ID, domain, type, subject, JSON content, revision, timestamps, and source. A normalized type/subject pair is unique within each domain.

## Automatic conversation memory

1. After a successful assistant response, PRIME appends the user message and final assistant answer to `conversation_journal`.
2. This is a small local SQLite write. It does not call the model, summarize text, create embeddings, or delay token generation.
3. At normal shutdown, PRIME asks the existing local model to review one bounded batch. If PRIME was interrupted, the pending journal is recovered at the next startup.
4. Only durable, high-importance details are eligible: stable preferences, project progress, decisions, constraints, and ongoing plans.
5. Existing records are updated instead of duplicated. The affected active summary is refreshed once per domain.
6. Journal rows are deleted only after successful consolidation. If extraction or storage fails, the journal remains queued for retry.

The extractor is instructed to ignore casual questions, temporary details, speculation, and sensitive personal information. It also rejects low-importance candidates and obvious credential-like values. This is a conservative filter, not a guarantee that every possible sensitive detail can be recognized.

The journal is local to PRIME's SQLite database. Unprocessed conversation text remains there until consolidation succeeds.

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

- No phrase-based triggers.
- No model inference or summarization during response generation.
- No embeddings or vector database.
- No separate memory agent or service.
- No model-callable permanent deletion.

`MemoryStore` remains the low-level SQLite API. `MemoryLifecycle` keeps active summaries synchronized. `AutomaticMemory` only journals completed turns and performs deferred consolidation through those existing components.
