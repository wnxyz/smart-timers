# Smart Timers

Smart Timers is a local Home Assistant integration for scheduling switches and lights. It provides reusable schedule windows, temporary overrides and optional dashboard cards without requiring individual scheduling automations.

**Development preview:** backend v0.1.1; cards v0.2.2. These are source versions, not a claim that a versioned GitHub release has already been published. Full Home Assistant runtime test coverage is not yet available.

## Getting started

- [Installation](installation.md) – managed or manual installation, migration and upgrading.
- [Quick start](quick-start.md) – configure your first timer.
- [Schedules and overrides](schedules.md) – time windows, solar events, randomness, priorities and triggers.
- [Dashboard cards](cards.md) – full, compact, inline and overview layouts.
- [Multiple properties](remote.md) – remote controls with local scheduling.
- [Troubleshooting](troubleshooting.md) – diagnostics and recovery.

## Project status

Smart Timers is developed as two independently versioned repositories:

| Component | Source version | Repository |
| --- | --- | --- |
| Integration | 0.1.1 | [smart-timers](https://github.com/wnxyz/smart-timers) |
| Dashboard cards | 0.2.2 | [smart-timers-cards](https://github.com/wnxyz/smart-timers-cards) |

Both repositories use the MIT licence. Scheduling runs locally. See the [roadmap](roadmap.md) for planned work towards v1.0.0.

Start with non-critical lighting. Do not use this preview for heaters, freezers, life-safety equipment or other critical loads. Back up before upgrading.
