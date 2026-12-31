<div align="center">

<img src="https://raw.githubusercontent.com/bracebishop-cell/Sentry-View/main/custom_components/sentry_view/brand/icon.png" width="88" height="88" alt="Sentry View icon">

# Sentry View

**Monitor four Frigate cameras and jump from a detection to its recording.**

[![Latest release](https://img.shields.io/github/v/release/bracebishop-cell/Sentry-View?color=8179ed&label=release)](https://github.com/bracebishop-cell/Sentry-View/releases/latest)
[![Home Assistant](https://img.shields.io/badge/Home_Assistant-2025.12%2B-168abb)](https://www.home-assistant.io/)
[![Integration checks](https://github.com/bracebishop-cell/Sentry-View/actions/workflows/release.yml/badge.svg?branch=main)](https://github.com/bracebishop-cell/Sentry-View/actions/workflows/release.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-228666)](LICENSE)

[![Install via Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bracebishop-cell&repository=Sentry-View&category=integration)
[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bracebishop-cell&repository=Sentry-View&category=integration)

[Quick start](#quick-start) · [Setup](docs/setup.md) · [Updates](docs/updates.md) · [Troubleshooting](docs/troubleshooting.md) · [Releases](https://github.com/bracebishop-cell/Sentry-View/releases)

</div>

![Sentry View with four camera stills and recent detections](https://raw.githubusercontent.com/bracebishop-cell/Sentry-View/main/docs/images/overview.jpg)

*Dashboard preview with simulated camera stills and activity.* [Mobile preview](docs/images/mobile.jpg)

## Quick start

1. Check that Home Assistant can play a recording from Frigate. Connect both systems to the same MQTT broker for events and telemetry.
2. Add this repository as an integration in HACS, download **Sentry View** and restart Home Assistant. For a manual install, extract the release ZIP and copy the sentry_view folder into /config/custom_components/.
3. Open **Settings → Devices & services → Add integration → Sentry View**. Leave JSON blank to discover up to four cameras from one Frigate recorder.
4. Go to **Sentry View → Settings → Manage cameras** to add, replace or remove cameras. Choose **Save settings** to apply your choices across devices. Removing a camera leaves its slot empty and keeps its recordings in Frigate.

## What the dashboard shows

| View | What you can do |
| --- | --- |
| Cameras | Watch four feeds, enlarge one camera or rotate through them on patrol. |
| Playback | Browse recorded hours, change speed, save a frame or download an event clip. |
| Events | Filter recent person and car detections by camera. |
| Analytics | Review activity trends. |
| Settings | Manage cameras, phone alerts, Frigate switches and display preferences. |
| Status (top right) | Check streams, storage, frame rates and MQTT connectivity. |

## Privacy and access

Frigate stores the footage. The integration keeps up to 48 recent events in Home Assistant. Cached stills can remain in the browser when enabled. Administrators manage shared settings. Review Home Assistant user access to camera feeds and event data before sharing the dashboard. Keep settings JSON and credentials private.

## Development

Changes to the version in the manifest on main trigger packaging and release verification. Keep settings.py, the panel version, the manifest and release notes in sync.

## Verification and credits

Run python tests/smoke.py from the repository root in a Home Assistant Core 2025.12.5 development environment with the matching frontend and MQTT dependencies. This uses a temporary configuration, mock network adapters and simulated MQTT messages. Run node --check custom_components/sentry_view/frontend/panel.js for JavaScript syntax. The frontend includes hls.js light 1.6.13 with its Apache 2.0 notice and license text inside panel.js.

## Installation and support

For a manual install, open [Releases](https://github.com/bracebishop-cell/Sentry-View/releases) and follow the [installation and rollback guide](docs/updates.md). To register the repository manually, use `https://github.com/bracebishop-cell/Sentry-View` with category **Integration**.

[Add Sentry View to Home Assistant](https://my.home-assistant.io/redirect/config_flow_start/?domain=sentry_view) · [Report a problem](https://github.com/bracebishop-cell/Sentry-View/issues/new/choose) · [Development checks](AGENTS.md)

## License

[MIT](LICENSE) covers the original project code. Third-party components retain their own licences.
