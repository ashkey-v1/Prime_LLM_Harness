# Database Design and SQL: Fundamentals and Decision Guide

## Purpose

Protect data integrity and make schema evolution recoverable.

## Core method

### 1. Identify entities, relationships and lifecycle rules

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Choose keys, constraints and indexes from access patterns

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Write parameterized queries and explicit transactions

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Plan migrations with backup, rollback and compatibility

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test constraints, concurrent updates and recovery.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Constraints reflect domain rules
- Queries are parameterized
- Transactions cover atomic changes
- Migrations preserve records and are recoverable.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
