---
layout: default
title: "Schedules and overrides"
---

# Schedules and overrides

## Example schedules

Create any number of enabled windows. For example: 07:30–08:30 and sunset–23:30; or sunset to a randomly selected time between 23:00 and 23:30. Use the original target switch/light. The default manual override is 120 minutes. For a hall lamp, optional night-only binary sensor triggers can turn on the lamp temporarily. Seasonal dates are optional (MM-DD).

## Behaviour and priorities

- Windows are ON intervals, inclusive of start and exclusive of end. Overlap and adjacency are merged; no independent competing OFF commands.
- Fixed, sunrise/sunset (offset +/- 720 min), earlier/later of one fixed and one solar time, random fixed-time ranges, and end duration are supported. For an overnight end, explicitly enable next-day end. End duration handles midnight itself. Invalid or unavailable solar occurrences are skipped; a reversed interval is not silently made overnight.
- Random minute is derived deterministically from entry ID, window ID, date and boundary. Restart does not change the selected time, but deleting/recreating a timer/window will. A random range must not itself cross midnight. Each boundary is selected independently; if a combination reverses a window the occurrence is skipped.
- Days and recurring seasonal range apply to each occurrence's start date. Seasonal ranges can wrap New Year. Daylight-saving gaps are shifted forward by the gap; ambiguous start uses first occurrence and ambiguous end uses last occurrence. Durations are elapsed minutes, not wall-clock minutes.
- Priority: Paused (release) > temporary/permanent manual override > temporary sensor ON > schedule > OFF. Temporary override duration is chosen through the generated number entity. Re-selecting a temporary mode renews its duration. Changing duration doesn't retroactively extend an existing override.
- Sensor rule activates only in Auto, on matching binary-sensor transition; optional night restriction uses the local sun entity. Retrigger extends duration; manual mode changes clear the event override.
- Mode, absolute override expiry, duration and recent history persist through restarts. Schedule windows are stored in native entry options. Random choices are deterministic. The controller schedules known upcoming transitions and reconciles every 30 seconds as a fallback. Next scheduled ON/OFF look ahead approximately seven days, not the next actual override transition. A missing upcoming date does not imply a window will never run.
- Manual detection is best effort: context IDs and a short expected-state acknowledgement window distinguish integration actions from external actions. A contextless physical change arriving inside the acknowledgement window may be indistinguishable from the integration's own command. Reconnection is reconciled rather than treated as manual input. A manual action that produces no state change cannot be detected.
- The target entity registry ID is retained when available; target renames are reconciled at the next check. Event sensor renames currently require editing their configuration.
- New timers are Paused; disabling or removing the integration leaves the last physical state. Do not use this development preview to control heaters, life-safety equipment, freezers or other critical loads.
