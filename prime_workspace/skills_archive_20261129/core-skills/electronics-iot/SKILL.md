---
name: electronics-iot
description: Embedded firmware, sensors, circuits, protocols and connected devices. Use when: ESP32, Arduino, STM32, PCB, sensor and IoT projects.---

# Electronics & IoT
Start from datasheets and electrical constraints. Validate hardware incrementally.

## Method
1. Identify exact board/chip, revision, supply, interfaces and framework.
2. Check ratings, pin functions, voltage levels, current, timing and power.
3. Bring up one component or bus at a time; capture raw logs and measurements.
4. Add firmware, connectivity and integration in small steps.
5. Test disconnects, resets, brownouts, stale readings and sustained operation.
6. Document wiring, pin maps, units, calibration and tested conditions.

## Safety and quality
- Never assume board variants share pinouts or limits.
- Do not connect incompatible voltage levels or exceed ratings.
- Do not expose device credentials.
- Resolution is not accuracy; validate readings against a reference.
- Treat mains and high-energy electronics as hazardous; use rated isolation and equipment.

## Topic routing
- references/topics/esp32-development/SKILL.md, arduino-development/SKILL.md or stm32-development/SKILL.md
- references/topics/embedded-c-development/SKILL.md
- references/topics/sensor-integration/SKILL.md
- references/topics/i2c-debugging/SKILL.md, hardware-communication-protocols/SKILL.md, spi-peripheral-design/SKILL.md or uart-serial-debugging/SKILL.md
- references/topics/iot-system-design/SKILL.md, mqtt-messaging/SKILL.md or wireless-iot/SKILL.md
- references/topics/pcb-design/SKILL.md, power-electronics/SKILL.md or hardware-testing/SKILL.md
Read one topic at a time.