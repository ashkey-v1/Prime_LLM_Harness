# TLS and Certificate Operations: Fundamentals

## Purpose

Fix trust and identity issues without weakening validation.

## Core method

### 1. Inspect hostname, certificate chain and expiry

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Check trust store and intermediate certificates

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Verify SAN and hostname matching

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Renew or configure correct chain

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test clients with validation enabled.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Hostname and chain validate
- Private keys remain protected
- Renewal is monitored
- Client validation stays enabled.
