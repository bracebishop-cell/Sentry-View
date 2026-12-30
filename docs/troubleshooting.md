# Troubleshooting

If the sidebar is missing after installation, refresh the browser or reopen the Companion app and check the integration logs. If telemetry is missing, verify the MQTT topics under the configured prefix (available, stats, events). Stats expire after five minutes. Playback uses the Home Assistant Frigate media browser, independently of MQTT. Only the latest 48 tracked person and car events are indexed. A clip might still be recording or have expired. Retention in Settings is a display target only.


## Old name after updating

Check that the downloaded version is 5.1.0 or newer. Restart Home Assistant and reopen the Companion app. A manually renamed configuration entry keeps its custom title. The folder, URL and entity prefixes still use camera_system or camera-system for compatibility.
