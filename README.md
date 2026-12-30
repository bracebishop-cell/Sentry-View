<div align="center">

<img src="custom_components/camera_system/brand/icon.png" width="92" alt="Sentry View eye">

# Sentry View

**Watch four Frigate cameras and jump from a detection to the recorded clip in Home Assistant.**

[![Release](https://img.shields.io/github/v/release/bracebishop-cell/Camera-System?color=97a8ff&label=release)](https://github.com/bracebishop-cell/Camera-System/releases/latest)
[![Home Assistant](https://img.shields.io/badge/Home_Assistant-2025.12%2B-28a9df)](https://www.home-assistant.io/)
[![Checks](https://github.com/bracebishop-cell/Camera-System/actions/workflows/release.yml/badge.svg)](https://github.com/bracebishop-cell/Camera-System/actions/workflows/release.yml)

[![Install via Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bracebishop-cell&repository=Camera-System&category=integration)
[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bracebishop-cell&repository=Camera-System&category=integration)

[Quick start](#quick-start) · [Setup and migration](docs/setup.md) · [Troubleshooting](docs/troubleshooting.md) · [Release notes](releases/v5.1.0.md)

</div>

![Sentry View with four camera stills and recent detections](docs/images/overview.jpg)

*Dashboard preview with simulated camera stills and activity.*

## Quick start

1. Check that Home Assistant can play a recording from Frigate. Connect both systems to the same MQTT broker for events and telemetry.
2. Add this repository as an integration in HACS, download **Sentry View** and restart Home Assistant. For a manual install, extract the release ZIP and copy the camera_system folder into /config/custom_components/.
3. Open **Settings → Devices & services → Add integration → Sentry View**. Paste your private migration JSON if you have one, or leave it blank.
4. Open **Sentry View → Settings** in the sidebar. Choose four camera entities, verify the Frigate keys and save. Enable phone alerts in Controls after disabling any old alert automation.

Already running Camera System 5.0? Update the existing installation. Keep the same integration entry and bookmarks. [Migration instructions](docs/setup.md)

## What the dashboard shows

| View | What you can do |
| --- | --- |
| Overview | Watch four feeds, enlarge one camera or rotate through them on patrol. |
| Playback | Browse recorded hours, change speed, save a frame or download an event clip. |
| Events | Filter recent person and car detections by camera. |
| Analytics and System | Review activity, storage, frame rates and MQTT connectivity. |
| Controls | Switch phone alerts on or off and manage available Frigate switches. |
| Settings | Set the camera mappings, mobile action and dashboard defaults for all devices. |

## Privacy and access

Frigate stores the footage. The integration keeps up to 48 recent events in Home Assistant. Cached stills can remain in the browser when enabled. Administrators manage shared settings. Review Home Assistant user access to camera feeds and event data before sharing the dashboard. Keep migration JSON and credentials private.

## Development

The repository and integration domain retain the original Camera System identifiers for existing installations. Changes to the version in the manifest on main trigger packaging and release verification. Keep settings.py, the manifest and release notes in sync.

## Verification and credits


Run python tests/smoke.py from the repository root in a Home Assistant Core 2025.12.5 development environment with the matching frontend and MQTT dependencies. This uses a temporary configuration, mock network adapters and simulated MQTT messages. Run node --check custom_components/camera_system/frontend/panel.js for JavaScript syntax. The frontend adapts Sentry View 4.9 and includes hls.js light 1.6.13 with its Apache 2.0 notice and license text inside panel.js.
