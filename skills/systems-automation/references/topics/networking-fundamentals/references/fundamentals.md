# Networking Fundamentals: Fundamentals and Decision Guide

## Purpose

Isolate the failing layer before changing firewall or network configuration.

## Core method

### 1. Map source, destination, protocol, hostname and port

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Check link, addressing, routes, DNS and port reachability

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Distinguish transport, TLS and application failures

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Inspect certificates and proxies without exposing credentials

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Apply narrow corrective change and verify security.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Failing layer is identified
- Private and public address scopes are understood
- TLS validation is not disabled
- Firewall changes are narrow and approved.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
