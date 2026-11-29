---
layout: default
title: "Multiple properties"
---

# Multiple properties

Smart Timers runs on the Home Assistant instance where the controlled switch or light is located. A remote dashboard may display and send commands to imported timer entities, but the remote integration remains responsible for schedules and overrides.

## Configure the remote connection

1. Use an existing secure inter-instance connection, such as a VPN and a compatible Remote Home-Assistant integration.
2. Import the timer status sensor and its attributes, the target switch/light, timer mode select, and other timer entities as needed. Enable forwarding of `select.select_option` to the remote instance.
3. Set the card's `remote_prefixes` to the exact prefix used by the importer. Reserve that prefix for remote entities; do not use it for local timers.

```yaml
type: custom:smart-timers-overview
title: Smart Timers
layout: inline
control_mode: cycle
show_countdown: true
remote_prefixes:
  - remote_
group_by_property: true
property_names:
  "": Home
  remote_: Second property
```

This is generic example YAML, not a network setup. During a connection outage, imported state may disappear or become unavailable. Local scheduling continues independently. Confirm remote actions and reconnection on a non-critical device.
