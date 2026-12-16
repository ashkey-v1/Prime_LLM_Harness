# MQTT Messaging: Fundamentals

## Purpose

Design topic ownership and message semantics before connecting devices.

## Core method

### 1. Define topic hierarchy and payload schema

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Choose QoS and retained behavior intentionally

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Configure client identity and TLS

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Handle reconnect and offline queues

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Test duplicate delivery and stale retained state.

Apply this using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Topics have clear ownership
- Commands are authorized
- QoS matches delivery needs
- Retained messages cannot mislead clients.
