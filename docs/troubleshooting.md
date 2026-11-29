---
layout: default
title: "Troubleshooting and migration checks"
---

# Troubleshooting and migration checks

## Pilot checklist

1. Verify no switching occurs in Paused mode. Add two example windows.
2. Disable old scheduling, select Auto, check state matches current time.
3. Set override duration to 1 minute, try Temporary ON and OFF; confirm expiry restores schedule, then set duration back to 120.
4. Toggle the original plug physically; verify Timer mode and override expiry.
5. Restart HA during a short override; verify original expiry, not a fresh duration.
6. Unplug/reconnect the target while Auto is enabled; verify correct schedule resumes.
7. Test a near-future fixed window and observe start and end. Test dashboard controls and visual card picker. Check logs for errors.
8. Only then migrate other plugs. Install separately on the holiday home's local HA; each instance uses its own timezone/location and runs without WireGuard.

## Common problems

- **Custom element does not exist:** check the resource URL and module type, refresh the browser, and remove duplicate Smart Timers JavaScript resources.
- **Unexpected switching:** pause the timer, check for existing automations and verify schedule windows. Do not leave two controllers competing for a device.
- **Missing remote controls:** verify remote entity imports, action forwarding and the configured prefix.
- **No upcoming time:** check weekday, seasonal and solar settings. Next scheduled transitions use a limited look-ahead.

## Reporting issues

Include the backend and cards versions, Home Assistant version, steps to reproduce and relevant redacted logs. Do not include credentials, IP addresses or household schedules unless necessary and sanitised.

[Backend issues](https://github.com/wnxyz/smart-timers/issues) · [Card issues](https://github.com/wnxyz/smart-timers-cards/issues)
