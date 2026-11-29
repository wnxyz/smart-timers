---
layout: default
title: "Dashboard cards"
---

# Dashboard cards

![Illustrative card preview]({{ '/assets/cards-preview.svg' | relative_url }})

Four dashboard cards for [Smart Timers](https://github.com/wnxyz/smart-timers). No additional frontend dependencies. Supports backend 0.1.0 and 0.1.1. Local and imported remote timer entities are supported.

## Installation

Add `https://github.com/wnxyz/smart-timers-cards` as a custom repository of type Dashboard (plugin) in Marketplace (HA 2026.11+) or HACS. Install the release. In storage-mode dashboards the store registers the JavaScript resource; in YAML mode follow the displayed resource instructions. Remove any previous manual Smart Timers resource to avoid duplicate definitions. Refresh the browser. Existing dashboard card YAML stays the same.

For manual installation, copy `smart-timers-cards.js` into `/config/www/` and register `/local/smart-timers-cards.js?v=0.2.2` as a JavaScript Module. Use only one resource.

## Card layouts and YAML

| Card | Type |
|---|---|
| Full | `custom:smart-timer-card` |
| Compact | `custom:smart-timer-compact` |
| Inline | `custom:smart-timer-inline` |
| Overview | `custom:smart-timers-overview` |

```yaml
type: custom:smart-timer-inline
entity: sensor.example_lamp_timer_status
icon: mdi:lamp
control_mode: cycle
show_countdown: true
```

The cycling control applies Auto, Temporary ON, Temporary OFF, then Auto. Temporary modes use the configured override duration. The icon reflects physical state; override expiry is labelled separately from the next schedule transition. Select a custom icon through the native editor or clear to inherit the target icon.

```yaml
type: custom:smart-timers-overview
title: Smart Timers
layout: inline
control_mode: cycle
show_countdown: true
```

For remote timers, set `remote_prefixes` to the exact configured remote entity prefix; reserve that prefix for remote entities only. Import the remote status sensor (including attributes), target switch/light and timer mode select, with remote `select.select_option` forwarding. See [example-cards.yaml](https://github.com/wnxyz/smart-timers-cards/blob/main/example-cards.yaml) for grouping and overrides-only examples. The backend runs on the originating HA, not the viewing browser.

## Testing

`node --check smart-timers-cards.js`; `python test_cards.py` after installing Playwright and Chromium. Tests simulate HA state and service calls; they do not substitute for live HA tests.
