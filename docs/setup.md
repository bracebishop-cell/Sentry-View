# Set up Sentry View

## Before you install

Check that your four cameras appear in Home Assistant and that a recording plays under Media → Frigate. Connect Home Assistant and Frigate to the same MQTT broker for telemetry, events and alerts. ApexCharts is optional.

## Install

Choose one installation method.

- **HACS** — Add https://github.com/bracebishop-cell/Sentry-View as a custom repository of type Integration. Find Sentry View and select Download.
- **Manual** — Extract the [latest release ZIP](https://github.com/bracebishop-cell/Sentry-View/releases/latest). Copy the sentry_view folder from custom_components to /config/custom_components/sentry_view. Check that manifest.json sits directly inside that folder.

Restart Home Assistant. No dashboard YAML, packages or manual resource registration are required.

## Connect your cameras

1. Go to Settings → Devices & services → Add integration → Sentry View.
2. Leave the optional JSON field blank to set up through the sidebar, or paste your private four-camera settings JSON.
3. Open **Sentry View → Settings**. Select four different camera entities and enter each matching Frigate camera key. Display names can differ from keys.
4. Check the MQTT prefix and Companion app notification action. Save once for all devices.
5. Check all four tiles, a completed hour in Playback and fresh telemetry in System. Turn on phone alerts in Controls when ready. Test the live and clip links with a new detection.

## Reference

The sidebar opens at /sentry-view. Shared settings require administrator access. The default entities are listed below.

| Entity | Purpose |
| --- | --- |
| switch.sentry_view_alerts | Phone notifications |
| sensor.sentry_view_telemetry | Frigate uptime and diagnostics |
| sensor.sentry_view_events | Recent person and car events |
| sensor.sentry_view_disk_free | Recording space remaining in GB |
| binary_sensor.sentry_view_mqtt | Frigate availability |
