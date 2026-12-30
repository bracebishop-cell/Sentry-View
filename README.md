<div align="center">

<img src="https://raw.githubusercontent.com/bracebishop-cell/Sentry-View/main/custom_components/sentry_view/brand/icon.png" width="92" alt="Sentry View eye">

# Sentry View

**Watch four Frigate cameras and jump from a detection to the recorded clip in Home Assistant.**

[![Release](https://img.shields.io/github/v/release/bracebishop-cell/Sentry-View?color=97a8ff&label=release)](https://github.com/bracebishop-cell/Sentry-View/releases/latest)
[![Home Assistant](https://img.shields.io/badge/Home_Assistant-2025.12%2B-28a9df)](https://www.home-assistant.io/)
[![Checks](https://github.com/bracebishop-cell/Sentry-View/actions/workflows/release.yml/badge.svg)](https://github.com/bracebishop-cell/Sentry-View/actions/workflows/release.yml)

[![Install via Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bracebishop-cell&repository=Sentry-View&category=integration)
[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bracebishop-cell&repository=Sentry-View&category=integration)

[Quick start](#quick-start) · [Setup guide](docs/setup.md) · [Troubleshooting](docs/troubleshooting.md) · [Release notes](releases/v6.1.1.md)

</div>

![Sentry View with four camera stills and recent detections](https://raw.githubusercontent.com/bracebishop-cell/Sentry-View/main/docs/images/overview.jpg)

*Dashboard preview with simulated camera stills and activity.* [Mobile preview](docs/images/mobile.jpg)

## Quick start

1. Check that Home Assistant can play a recording from Frigate. Connect both systems to the same MQTT broker for events and telemetry.
2. Add this repository as an integration in HACS, download **Sentry View** and restart Home Assistant. For a manual install, extract the release ZIP and copy the sentry_view folder into /config/custom_components/.
3. Open **Settings → Devices & services → Add integration → Sentry View**. Leave JSON blank to discover up to four cameras from one Frigate recorder.
4. Go to **Sentry View → Settings** to add, replace or remove cameras. Choose **Save settings** to apply your choices across devices. Removing a camera leaves its slot empty and keeps its recordings in Frigate.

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

Frigate stores the footage. The integration keeps up to 48 recent events in Home Assistant. Cached stills can remain in the browser when enabled. Administrators manage shared settings. Review Home Assistant user access to camera feeds and event data before sharing the dashboard. Keep settings JSON and credentials private.

## Development

Changes to the version in the manifest on main trigger packaging and release verification. Keep settings.py, the manifest and release notes in sync.

## Verification and credits

Run python tests/smoke.py from the repository root in a Home Assistant Core 2025.12.5 development environment with the matching frontend and MQTT dependencies. This uses a temporary configuration, mock network adapters and simulated MQTT messages. Run node --check custom_components/sentry_view/frontend/panel.js for JavaScript syntax. The frontend includes hls.js light 1.6.13 with its Apache 2.0 notice and license text inside panel.js.
