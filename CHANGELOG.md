# 0.1.1

- Reclassify Smart Timers as a service integration. Preserve entry IDs, entity unique IDs and storage schema; explicitly mark the shared virtual device as a service.
- Multiple binary sensor triggers with shared settings; backwards-compatible scalar sensor handling.
- Bundle the existing v0.2.2 dashboard cards and examples.
- Live HA grouping, upgrade and multi-sensor behaviour still need validation.

# 0.1.0 — Development preview
- Pure window scheduling engine with solar boundaries, randomisation, compound boundaries, weekdays, seasons and overlap handling.
- Native entry creation and options flow; persisted modes, duration and expiry; one binary sensor rule.
- Native control and diagnostic entities, single timer and automatic overview dashboard cards.
- 15 engine unit tests. Home Assistant runtime and frontend browser acceptance testing pending.
