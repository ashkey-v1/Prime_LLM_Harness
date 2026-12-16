---
name: embeddings-semantic-search
description: "Build semantic retrieval using embedding models, similarity metrics, metadata and hybrid search evaluation. Triggers on: Semantic document search, deduplication and retrieval systems."
---

# Embeddings and Semantic Search

Evaluate retrieval quality against real queries and relevant documents.

## When to activate

Semantic document search, deduplication and retrieval systems.

## Operating procedure

1. Choose embedding model and dimension
2. Normalize and chunk input consistently
3. Store metadata and version identifiers
4. Compare similarity and hybrid ranking
5. Evaluate recall and relevance on labeled queries.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Model and preprocessing versions are recorded
- [ ] Metadata filters work
- [ ] Retrieval metrics are measured
- [ ] Updates and deletes are supported.

## Common failure modes

- Do not compare incompatible embedding spaces
- Avoid giant chunks
- Similarity is not proof of relevance.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
