# Stable release readiness

A green CI badge is necessary, but not sufficient. Use this checklist for every release candidate; record evidence and links to test runs or reproducible manual checks. The checklist below describes future acceptance requirements, not completed testing.

## Scheduling and recovery

- [ ] Fixed, solar, random, overlapping, cross-midnight and seasonal windows tested with real Home Assistant fixtures.
- [ ] Timezone and daylight-saving transitions verified, including ambiguous and missing local times.
- [ ] Persisted modes, absolute override expiry and deterministic random times survive reload/restart.
- [ ] Device unavailable/reconnected and HA startup reconciled without spurious manual overrides.
- [ ] Failed or delayed service calls, rapid toggles and concurrent sensor events handled predictably.
- [ ] A duplicate timer cannot silently control the same target; pause/unload/remove semantics tested.
- [ ] Clear diagnostics for skipped schedules, missing targets and failed actions.

## Installation, upgrades and compatibility

- [ ] Published releases install via supported store and manual routes.
- [ ] Existing manual installation adopts managed updates without deleting entries, unique IDs or stored settings.
- [ ] Migration tests use fixtures from supported previous schemas; rollback documented and verified.
- [ ] Supported HA versions and backend/card combinations listed and exercised.
- [ ] No duplicate JavaScript resource registration; four card layouts work in a real frontend.
- [ ] Local and remote action routing, unavailable entity behaviour, and reconnect tested.
- [ ] Real-device pilot completed across both existing properties and, ideally, an independent installation.

## Documentation and maintainability

- [ ] Public entity attributes, actions, card options, supported loads and limitations documented.
- [ ] Installation, quick start, migration, recovery and examples checked against a clean demo instance.
- [ ] Build, unit, runtime, browser and store validation workflows pass; release artifact contents checked.
- [ ] Relevant security review, least-privilege CI, dependency maintenance, issue reporting and support boundaries established.
- [ ] No open critical or high-severity bugs involving unintended switching, data loss or insecure control.
- [ ] Release notes, version tags and tested rollback path published with the release.

## Go/no-go

Any unresolved release-blocking issue means defer v1.0.0. Optional features can move to later releases. Keep non-critical lighting as the supported initial use case; a stable release does not make the integration suitable for life-safety equipment.
