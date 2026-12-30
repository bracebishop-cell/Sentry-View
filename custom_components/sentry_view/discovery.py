"""Read Frigate's registered entities and only the public settings used by the panel."""

import logging
import re
from collections.abc import Mapping

from homeassistant.helpers import entity_registry as er

from .settings import defaults, empty_slot, validate

_LOGGER = logging.getLogger(__name__)
SWITCHES = (
    "recordings",
    "snapshots",
    "detect",
    "motion",
    "review_alerts",
    "review_detections",
)


def _mapping(value):
    return value if isinstance(value, Mapping) else {}


def discover(hass):
    """Return picker data. Never expose Frigate client, URLs or credentials."""
    groups = []
    try:
        registry = er.async_get(hass)
        for entry in hass.config_entries.async_entries("frigate"):
            if entry.disabled_by is not None:
                continue
            eid = entry.entry_id
            data = _mapping(hass.data.get("frigate")).get(eid)
            config = _mapping(_mapping(data).get("config"))
            cameras = _mapping(config.get("cameras"))
            prefix = _mapping(config.get("mqtt")).get("topic_prefix")
            if (
                not isinstance(prefix, str)
                or len(prefix) > 180
                or not re.fullmatch(r"[\w-]+(?:/[\w-]+)*", prefix)
            ):
                prefix = None
            rows = [
                e
                for e in er.async_entries_for_config_entry(registry, eid)
                if e.platform == "frigate" and e.disabled_by is None
            ]
            entities = {(e.domain, e.unique_id): e.entity_id for e in rows}
            found = {}
            for e in rows:
                if e.domain != "camera":
                    continue
                state = hass.states.get(e.entity_id)
                attrs = state.attributes if state else {}
                marker = f"{eid}:camera:"
                key = (
                    e.unique_id[len(marker) :]
                    if e.unique_id.startswith(marker)
                    else attrs.get("camera_name")
                )
                if (
                    not isinstance(key, str)
                    or not re.fullmatch(r"[a-zA-Z0-9_-]{1,180}", key)
                    or key.lower() == "birdseye"
                ):
                    continue
                if cameras and key not in cameras:
                    continue
                if _mapping(cameras.get(key)).get("enabled_in_config") is False:
                    continue
                name = (
                    e.name
                    or attrs.get("friendly_name")
                    or e.original_name
                    or key.replace("_", " ").title()
                )
                name = re.sub(r"[<>\x00-\x1f]", "", str(name)).strip()[:64] or "Camera"
                camera = dict(entity=e.entity_id, key=key, name=name)
                for label in ("person", "car"):
                    sensor = entities.get(
                        ("binary_sensor", f"{eid}:occupancy_sensor:{key}_{label}")
                    )
                    if sensor:
                        camera[label] = sensor
                camera["switches"] = {
                    kind: entities["switch", uid]
                    for kind in SWITCHES
                    if ("switch", (uid := f"{eid}:switch:{key}_{kind}")) in entities
                }
                found[key] = camera
            if found:
                order = dict.fromkeys([*cameras, *sorted(found)])
                groups.append(
                    dict(prefix=prefix, cameras=[found[k] for k in order if k in found])
                )
    except Exception:
        _LOGGER.exception(
            "Could not read Frigate entities. Manual setup remains available"
        )
        return []
    return groups


def initial_settings(cfg, groups):
    """Only populate untouched installations with an unambiguous recorder."""
    if len(groups) != 1 or cfg["cameras"] != defaults()["cameras"]:
        return None
    group = groups[0]
    cameras = group["cameras"][:4]
    if not cameras:
        return None
    result = dict(
        cfg, cameras=cameras + [empty_slot(i) for i in range(len(cameras), 4)]
    )
    if group["prefix"] and cfg["prefix"] == "frigate":
        result["prefix"] = group["prefix"]
    try:
        return validate(result)
    except ValueError:
        _LOGGER.warning("Check Frigate camera mappings in Sentry View settings")
        return None


def panel_settings(cfg, groups):
    """Resolve live control IDs without trusting switch IDs from the browser."""
    by_id = {c["entity"]: c for g in groups for c in g["cameras"]}
    cameras = []
    for i, cam in enumerate(cfg["cameras"]):
        if cam.get("empty") or cam == defaults()["cameras"][i]:
            cameras.append(empty_slot(i))
            continue
        row = dict(cam)
        match = by_id.get(cam["entity"])
        if match and match["key"] == cam["key"]:
            row["switches"] = match["switches"]
        cameras.append(row)
    return dict(cfg, cameras=cameras)
