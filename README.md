# Camera System 5.0.0

A Home Assistant sidebar for four Frigate cameras, with live streams, stills, recording playback, event clips, analytics, telemetry and mobile alerts. This integration replaces the v4.9 dashboard resource and Home Assistant package. Frigate continues to handle recording, detection and retention.

## Install

1. Back up Home Assistant. Keep the Frigate integration, MQTT integration and recorder in place. Verify that a recording plays in Media → Frigate. ApexCharts is optional.
2. For manual installation, copy only the camera_system folder from custom_components to /config/custom_components/camera_system. The manifest must be directly inside that folder. Restart Home Assistant.
3. After publication, HACS users can add https://github.com/bracebishop-cell/Camera-System under HACS → Custom repositories as an Integration. Download Camera System and restart. When switching from manual installation, back up the component folder first and use the HACS download to replace the files. Keep the existing configuration entry.
4. Go to Settings → Devices & services → Add integration → Camera System. Paste your private settings JSON as text, or leave it blank to configure four cameras in the sidebar. No YAML or dashboard resource is needed.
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

To roll back, turn off the new alerts, disable Camera System in Devices & services, restore the old package, dashboard and resource and restart. Restore the original alert preference.

## Troubleshooting

If the sidebar is missing after installation, refresh the browser or reopen the Companion app and check the integration logs. If telemetry is missing, verify the MQTT topics under the configured prefix (available, stats, events). Stats expire after five minutes. Playback uses the Home Assistant Frigate media browser, independently of MQTT. Only the latest 48 tracked person and car events are indexed. A clip might still be recording or have expired. Retention in Settings is a display target only.

## Releases

For first publication only, run python publish.py from the extracted source with Git and GitHub CLI installed. Use the existing fine-grained token through GH_TOKEN, GITHUB_TOKEN or the hidden terminal prompt. It must allow repository creation or administration, contents and workflow writes for the target account and new repository. The script confirms the account, creates a new public repository and pushes only listed project files. It does not overwrite existing repositories. Never commit personal settings or credentials.

On main, changes to the manifest trigger GitHub Actions. Keep manifest.json and settings.py versions aligned. The workflow publishes a GitHub release with a ZIP and SHA-256 checksum using the repository's automatic token. HACS uses the tagged custom_components directory. This is a custom repository, separate from HACS default listing.

## Verification and credits

Run python tests/smoke.py from the repository root in a Home Assistant Core 2025.12.5 development environment with the matching frontend and MQTT dependencies. This uses a temporary configuration, mock network adapters and simulated MQTT messages. Run node --check custom_components/camera_system/frontend/panel.js for JavaScript syntax. The frontend adapts Camera System 4.9 and includes hls.js light 1.6.13 with its Apache 2.0 notice and license text inside panel.js.
