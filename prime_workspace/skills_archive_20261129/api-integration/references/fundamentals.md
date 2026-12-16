# API and Application Integration: Fundamentals and Decision Guide

## Purpose

Minimize data exposure and make permissions and side effects explicit.

## Core method

### 1. Confirm official API, scopes and data flow

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Request narrow OAuth scopes and protect local tokens

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Define what leaves the machine and what is retained

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Use TLS, timeouts, pagination and bounded retries

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Separate read, draft and send capabilities with approval gates.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Scopes are least privilege
- Secrets never enter prompts or logs
- External transfers are disclosed
- Write actions require approval.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
