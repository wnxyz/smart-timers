# Smart Timers 0.1.1 (development preview)

Local Home Assistant custom integration for scheduling switches and lights. One integration entry per managed entity; any number of schedule windows. No helper, script, automation, cloud account or external Python package required.

**Status:** v0.1.1 is reported working with four lighting plugs in a household deployment; v0.1.0 and cards v0.2.2 were piloted separately. Full Home Assistant automated integration tests are not yet available. Target: modern Home Assistant (development against documented APIs available in 2026.10). Start with a lamp, not a critical load. Do not enable competing automations for the same device.

## Install manually (HAOS)

1. Make a Home Assistant backup. In File editor, Studio Code Server, Samba or SSH, open your HA configuration directory (`/config` on HAOS).
2. Copy the supplied `custom_components/smart_timers` folder into `/config/custom_components/smart_timers`. The `manifest.json` must be directly inside `smart_timers`, not inside a second nested folder.
3. Restart Home Assistant (full restart, not YAML reload).
4. Settings > Devices & services > Add integration > **Smart Timers**. Enter a name and choose the original switch or light. Each managed device is a separate entry under the same integration. It begins in **Paused** mode and sends no switching commands.
5. Open the entry's Configure/options menu. Select **Add schedule window**, set the start and end types, select the days, then enter the time details. Repeat for each window. Edit or delete windows using the same menu. No default windows are added.
6. After verifying configuration, disable the old automations for this target only. Open the new timer device and select **Auto** in Timer mode. The integration immediately reconciles the target to the current schedule. Do not select Auto with no windows unless you intend to keep the device off.

If the integration does not appear, refresh the browser and inspect Settings > System > Logs. Restore the old automation if you encounter errors; remove or pause the new timer first. To uninstall, remove the timer entries, remove the dashboard resource and files, and restart. Unloading releases the physical device without switching it. Re-enable the original automation after verifying the state.

## Example schedules

Create any number of enabled windows. For example: 07:30–08:30 and sunset–23:30; or sunset to a randomly selected time between 23:00 and 23:30. Use the original target switch/light. The default manual override is 120 minutes. For a hall lamp, optional night-only binary sensor triggers can turn on the lamp temporarily. Seasonal dates are optional (MM-DD).

## Marketplace / HACS installation

Add `https://github.com/wnxyz/smart-timers` as a custom repository, category Integration. Use Settings > Marketplace on Home Assistant 2026.11 or later, or HACS on compatible earlier releases. Install the release and restart when prompted. For an existing manual installation, back up first and retain all config entries and storage. Do not uninstall or recreate existing timers. See the manual instructions above for initial setup.

Install [Smart Timers Cards](https://github.com/wnxyz/smart-timers-cards) separately as a Dashboard repository for managed frontend updates. Remove only the old manually registered Smart Timers JavaScript resource when switching to the managed one. Do not register both copies. The backend still bundles the older-compatible static route as a fallback.

## Upgrade from 0.1.0

Back up HA and preserve the existing `smart_timers` config entries and `.storage` files. Replace only the integration files and restart HA. Do not delete the existing timer or recreate it. Config entry IDs, entity unique IDs, storage key, config schema version and schedule window IDs are unchanged. Smart Timers is now classified as a service integration; use Settings > Devices & services > Integrations > Smart Timers to configure timers. Each timer shares one virtual service device. Verify actual grouping and existing entity IDs after restart. If necessary, restore the v0.1.0 integration files and restart (new multi-sensor settings are not understood by the old controller; restore the backup or reconfigure the old trigger).

## Semantics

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

## Pilot test before migration

1. Verify no switching occurs in Paused mode. Add two example windows.
2. Disable old scheduling, select Auto, check state matches current time.
3. Set override duration to 1 minute, try Temporary ON and OFF; confirm expiry restores schedule, then set duration back to 120.
4. Toggle the original plug physically; verify Timer mode and override expiry.
5. Restart HA during a short override; verify original expiry, not a fresh duration.
6. Unplug/reconnect the target while Auto is enabled; verify correct schedule resumes.
7. Test a near-future fixed window and observe start and end. Test dashboard controls and visual card picker. Check logs for errors.
8. Only then migrate other plugs. Install separately on the holiday home's local HA; each instance uses its own timezone/location and runs without WireGuard.

## Development / testing

`python -m unittest discover -s tests -v` (pure engine, no HA installation needed). `python -m compileall -q custom_components`; `node --check custom_components/smart_timers/frontend/smart-timers.js`.

Repository checks include pure Python tests, JavaScript syntax, hassfest and HACS validation. The GitHub checks must run successfully before catalog submission. A dedicated management sidebar, presets, import/export, and full HA runtime tests remain future milestones.

References: https://contributors.home-assistant.io/core/integrations/config-entries/ ; https://contributors.home-assistant.io/core/integrations/options-flow/ ; https://contributors.home-assistant.io/frontend/custom-ui/ ; https://contributors.home-assistant.io/frontend/custom-ui/resources/
