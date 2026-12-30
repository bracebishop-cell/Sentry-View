"""Validate the shared dashboard configuration without requiring live cameras."""

import re

DOMAIN = "sentry_view"
PATH = "sentry-view"
VERSION = "6.1.1"
SIGNAL = DOMAIN + "_update"


def empty_slot(index):
    return dict(
        empty=True,
        name="Empty slot",
        key=f"__sentry_empty_{index}",
        entity=f"camera.sentry_view_empty_{index}",
    )


def validate(raw):
    def field(value, pattern, label):
        if (
            not isinstance(value, str)
            or len(value) > 180
            or not re.fullmatch(pattern, value)
        ):
            raise ValueError("Check " + label)
        return value

    if not isinstance(raw, dict):
        raise ValueError("Expected settings")
    cameras = raw.get("cameras", [])
    if not isinstance(cameras, list) or len(cameras) != 4:
        raise ValueError("Choose four cameras")
    out = []
    for c in cameras:
        if not isinstance(c, dict):
            raise ValueError("Invalid camera")
        if c.get("empty") is True:
            out.append(empty_slot(len(out)))
            continue
        item = dict(
            name=field(c.get("name"), r"[^<>\x00-\x1f]{1,64}", "camera name"),
            key=field(c.get("key"), r"[a-zA-Z0-9_-]+", "Frigate key"),
            entity=field(c.get("entity"), r"camera\.[a-z0-9_]+", "camera entity"),
        )
        for k in ("person", "car"):
            if c.get(k):
                item[k] = field(c[k], r"binary_sensor\.[a-z0-9_]+", k)
        out.append(item)
    for k in ("key", "entity"):
        if len({i[k] for i in out}) != 4:
            raise ValueError("Choose four distinct camera entities and Frigate keys")
    seconds = raw.get("still_seconds", 10)
    days = raw.get("retention_days")
    if type(seconds) not in (float, int) or not 5 <= seconds <= 300:
        raise ValueError("Check still interval")
    if days is not None and (type(days) not in (int, float) or not 0 < days <= 36500):
        raise ValueError("Check retention target")
    bindings = raw.get("bindings", {})
    if not isinstance(bindings, dict):
        raise ValueError("Check sensor bindings")
    return dict(
        cameras=out,
        start_mode=field(raw.get("start_mode", "live"), "live|stills", "start mode"),
        prefix=field(
            raw.get("prefix", "frigate"), r"[\w-]+(?:/[\w-]+)*", "MQTT prefix"
        ),
        phone=field(
            raw.get("phone", ""), r"(?:notify\.mobile_app_[a-z0-9_]+)?", "phone action"
        ),
        still_seconds=seconds,
        retention_days=days,
        remember_stills=raw.get("remember_stills") is True,
        apexcharts=raw.get("apexcharts") is True,
        bindings={
            k: field(bindings.get(k, ""), r"(?:(?:binary_)?sensor\.[a-z0-9_]+)?", k)
            for k in ("cpu", "ram")
        },
    )


def defaults():
    return validate(
        {
            "cameras": [
                dict(name=f"Camera {i}", entity=f"camera.slot_{i}", key=f"slot_{i}")
                for i in range(1, 5)
            ]
        }
    )
