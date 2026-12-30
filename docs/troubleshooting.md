# Troubleshooting

If the sidebar is missing after installation, refresh the browser or reopen the Companion app and check the integration logs. If telemetry is missing, verify the MQTT topics under the configured prefix (available, stats, events). Stats expire after five minutes. Playback uses the Home Assistant Frigate media browser, independently of MQTT. Only the latest 48 tracked person and car events are indexed. A clip might still be recording or have expired. Retention in Settings is a display target only.

## Missing logo

On Home Assistant 2026.3 or later, install or update Sentry View, restart Home Assistant, and refresh your browser or reopen the Companion app. Look for the eye icon in Devices & services. If it is missing, check that the installed custom_components/sentry_view/brand folder contains the PNG files. The built-in sidebar follows your theme and uses a monochrome eye. A catalog may use a placeholder before it can access the installed files.
