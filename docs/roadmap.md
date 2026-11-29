# Road to v1.0.0

This is a proposed development plan, not a release calendar. The stable release is defined by acceptance criteria, rather than the number of new features. Backend and cards keep independent version numbers and a documented compatibility matrix.

## Current baseline

Backend v0.1.1 and cards v0.2.2 have been used in a household deployment. Both repositories have passed their functionality and store validation workflows. The backend also passes Hassfest. Versioned releases and managed installation/upgrade testing remain outstanding. These checks are not substitutes for Home Assistant runtime tests.

## Proposed milestones

| Milestone | Deliverables | Exit criteria |
| --- | --- | --- |
| Baseline releases | Publish backend 0.1.1 and cards 0.2.2 as development previews; managed installation | Fresh installation and adoption of an existing manual installation verified; rollback demonstrated |
| 0.1.x reliability | Actual HA integration tests; lifecycle, service calls, persistence and recovery; duplicate-target protection; failure diagnostics | Correct state across restart, unavailable targets, and competing commands; existing IDs retained |
| 0.2.x configuration | Versioned export/import, duplicate timer/window, reusable presets; validation and preview | Round-trip settings without exposing secrets or changing existing timers unexpectedly |
| 0.3.x management | Native-style management interface, schedule timeline, clear next event and override state | All routine actions accessible; usable on desktop and mobile; no competing controllers |
| 0.4.x conditions | Independent event rules and selected presence/lux conditions; explicit priority and conflict rules | Deterministic behaviour with simultaneous events and missing inputs |
| 0.9.x beta / 1.0.0-rc | Freeze supported feature set; compatibility matrix; migration fixtures; translations, docs, security review and pilot testing | All release criteria met, no unresolved release-blocking bugs |
| 1.0.0 | Stable supported contract, release notes, upgrade and rollback guidance | [Release readiness checklist](release-readiness.md) signed off |

Versions are indicative and can change. Reliability takes precedence over the management panel or new conditions.

## Out of scope for the initial stable release

Energy analytics, complex occupancy simulation, calendar-driven scheduling and a custom mobile app are possible future extensions. None should delay a reliable v1.0 release unless a demonstrated core user need warrants it.

## Compatibility policy

Before v1.0, define and test the supported Home Assistant version range and backend/card combinations. Document public services, entity attributes, config entry migration behaviour, override semantics and card configuration as the stable contract. Any breaking change after v1.0 must be explicit and include a migration path.

See the [GitHub issues](https://github.com/wnxyz/smart-timers/issues) for implementation tracking.
