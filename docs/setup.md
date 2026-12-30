# Set up Sentry View

## Upgrade from Camera System 5.0

Update in HACS or replace the camera_system folder with the copy from the new ZIP. Restart Home Assistant and refresh the browser. Keep the existing integration entry. The default title changes to Sentry View. A custom title remains unchanged. Your settings, entity IDs, sidebar URL and notification links stay in place.

## Install or migrate from 4.9


1. Back up Home Assistant. Keep the Frigate integration, MQTT integration and recorder in place. Verify that a recording plays in Media → Frigate. ApexCharts is optional.
2. For manual installation, copy only the camera_system folder from custom_components to /config/custom_components/camera_system. The manifest must be directly inside that folder. Restart Home Assistant.
3. HACS users can add https://github.com/bracebishop-cell/Camera-System under HACS → Custom repositories as an Integration. Download Sentry View and restart. When switching from manual installation, back up the component folder first and use the HACS download to replace the files. Keep the existing configuration entry.
4. Go to Settings → Devices & services → Add integration → Sentry View. Paste your private settings JSON as text, or leave it blank to configure four cameras in the sidebar. No YAML or dashboard resource is needed.
5. Open /camera-system. In Settings, check each camera entity and its exact Frigate key. Set the MQTT prefix and Companion app notification action. Save once for all clients. Saving reloads the camera view and can interrupt playback. Shared settings require an administrator. Live controls use Home Assistant service permissions. The dashboard is visible to Home Assistant users, so review which users should have access to the camera entities and event metadata.
6. Check four live tiles, one recorded hour, telemetry and a fresh person or car event. Test a phone alert only after disabling the old alerts. Use Controls → Phone notifications. Tapping the alert should open the correct camera and Play clip should open the event when retained.

## Moving from 4.9

The JSON import contains the four camera assignments, MQTT prefix, phone action, still preferences, retention target and chart options. Keep it private. Alert state starts off. Recent event and disk history start fresh. The recorder and its footage stay in Frigate. Remembered stills are stored per browser. Changing the camera keys or MQTT prefix clears the integration's recent event list.

The old and new dashboards can coexist during testing. Leave the original alert switch off when testing the new one. Once verified, back up and remove the old camera-wall dashboard and its security-wall-v4.9.js resource. Move security_wall.yaml outside the packages directory, remove any explicit include for that file, check the HA configuration and restart. Keep shared package includes for other integrations. Update bookmarks and any automations using old entity IDs.

| v4.9 | v5 default |
| --- | --- |
| input_boolean.security_wall_alerts | switch.camera_system_alerts |
| sensor.security_wall_telemetry | sensor.camera_system_telemetry |
| sensor.security_wall_events | sensor.camera_system_events |
| sensor.security_wall_disk_free | sensor.camera_system_disk_free |
| binary_sensor.security_wall_mqtt | binary_sensor.camera_system_mqtt |

To roll back, turn off the new alerts, disable Sentry View in Devices & services, restore the old package, dashboard and resource and restart. Restore the original alert preference.
