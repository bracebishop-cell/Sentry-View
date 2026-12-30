# Set up Sentry View

## Before you install

Check that your four cameras appear in Home Assistant and that a recording plays under Media → Frigate. Connect Home Assistant and Frigate to the same MQTT broker for telemetry, events and alerts. ApexCharts is optional.

## Install

Choose one installation method.

- **HACS** — Add https://github.com/bracebishop-cell/Sentry-View as a custom repository of type Integration. Find Sentry View and select Download.
- **Manual** — Extract the [latest release ZIP](https://github.com/bracebishop-cell/Sentry-View/releases/latest). Copy the sentry_view folder from custom_components to /config/custom_components/sentry_view. Check that manifest.json sits directly inside that folder.

Restart Home Assistant. No dashboard YAML, packages or manual resource registration are required.

## Connect your cameras

On a new installation, add Sentry View under **Settings → Devices & services**. Leave the optional JSON field blank for discovery. On upgrade, restart Home Assistant and open Sentry View. Keep your existing integration entry.

If the four original placeholders are untouched and one Frigate recorder is available, Sentry View selects up to four enabled cameras. It skips Birdseye and matches Frigate keys, person and car sensors, camera switches and the MQTT prefix where available. Existing custom selections take priority.

### Manage cameras

Open **Sentry View → Settings → Manage cameras** as an administrator.

- Tap **Add camera** on an empty slot or **Replace camera** on an occupied one. Choose a camera by name. Use **Edit details** for manual mappings.
- Tap **Remove** to clear a slot. It stays empty after a restart. Frigate keeps the camera and its recordings.
- After adding cameras in Frigate, tap **Rescan Frigate**. Choose cameras individually or use **Fill empty slots** with a single recorder. With multiple recorders, choose cameras from the same recorder and check its MQTT prefix.
- Tap **Save settings** to apply changes across devices.

Check live video and playback. For optional alerts, select your Companion app action under **Phone, MQTT & notifications**, save and enable phone alerts in Settings.

## Reference

The sidebar opens at /sentry-view. Shared settings require administrator access. The default entities are listed below.

| Entity | Purpose |
| --- | --- |
| switch.sentry_view_alerts | Phone notifications |
| sensor.sentry_view_telemetry | Frigate uptime and diagnostics |
| sensor.sentry_view_events | Recent person and car events |
| sensor.sentry_view_disk_free | Recording space remaining in GB |
| binary_sensor.sentry_view_mqtt | Frigate availability |
