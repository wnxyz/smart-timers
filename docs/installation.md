# Installation

> Back up Home Assistant first. Smart Timers is a development preview; start with a non-critical light. Do not run competing schedule automations.

## Marketplace / HACS

Add `https://github.com/wnxyz/smart-timers` as a custom repository, category Integration. Use Settings > Marketplace on Home Assistant 2026.11 or later, or HACS on compatible earlier releases. Install a published release and restart when prompted. Until a versioned release is published, use the manual installation method. For an existing manual installation, back up first and retain all config entries and storage. Do not uninstall or recreate existing timers. See the manual instructions below for initial setup.

Install [Smart Timers Cards](https://github.com/wnxyz/smart-timers-cards) separately as a Dashboard repository for managed frontend updates. Remove only the old manually registered Smart Timers JavaScript resource when switching to the managed one. Do not register both copies. The backend still bundles the older-compatible static route as a fallback.

## Manual installation (HAOS)

1. Make a Home Assistant backup. In File editor, Studio Code Server, Samba or SSH, open your HA configuration directory (`/config` on HAOS).
2. Copy the supplied `custom_components/smart_timers` folder into `/config/custom_components/smart_timers`. The `manifest.json` must be directly inside `smart_timers`, not inside a second nested folder.
3. Restart Home Assistant (full restart, not YAML reload).
4. Settings > Devices & services > Add integration > **Smart Timers**. Enter a name and choose the original switch or light. Each managed device is a separate entry under the same integration. It begins in **Paused** mode and sends no switching commands.
5. Open the entry's Configure/options menu. Select **Add schedule window**, set the start and end types, select the days, then enter the time details. Repeat for each window. Edit or delete windows using the same menu. No default windows are added.
6. After verifying configuration, disable the old automations for this target only. Open the new timer device and select **Auto** in Timer mode. The integration immediately reconciles the target to the current schedule. Do not select Auto with no windows unless you intend to keep the device off.

If the integration does not appear, refresh the browser and inspect Settings > System > Logs. Restore the old automation if you encounter errors; remove or pause the new timer first. To uninstall, remove the timer entries, remove the dashboard resource and files, and restart. Unloading releases the physical device without switching it. Re-enable the original automation after verifying the state.

## Upgrade from 0.1.0

Back up HA and preserve the existing `smart_timers` config entries and `.storage` files. Replace only the integration files and restart HA. Do not delete the existing timer or recreate it. Config entry IDs, entity unique IDs, storage key, config schema version and schedule window IDs are unchanged. Smart Timers is now classified as a service integration; use Settings > Devices & services > Integrations > Smart Timers to configure timers. Each timer shares one virtual service device. Verify actual grouping and existing entity IDs after restart. If necessary, restore the v0.1.0 integration files and restart (new multi-sensor settings are not understood by the old controller; restore the backup or reconfigure the old trigger).
