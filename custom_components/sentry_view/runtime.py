"""Frigate telemetry, recent events and mobile notification delivery."""

import json
import logging
import math
import re
from datetime import timedelta
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from .discovery import discover, initial_settings
from .settings import DOMAIN, PATH, SIGNAL, defaults

_LOGGER = logging.getLogger(__name__)


def mapping(value):
    return value if isinstance(value, dict) else {}


def number(value):
    return (
        value
        if type(value) in (int, float) and abs(value) < 1e18 and math.isfinite(value)
        else None
    )


class Runtime:
    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.store = Store(hass, 1, DOMAIN + ".events")
        self.events = []
        self.stats = {}
        self.online = None
        self.ids = {}
        self.unsubs = []
        self.active = True
        self.connecting = False
        self.sent = []
        self.error = None

    @property
    def cfg(self):
        return self.entry.options["settings"]

    @property
    def revision(self):
        return self.entry.options.get("revision", 0)

    @property
    def alerts(self):
        return self.entry.options.get("alerts", False)

    @property
    def cameras(self):
        return {c["key"]: c["name"] for c in self.cfg["cameras"] if not c.get("empty")}

    def update(self, **changes):
        self.hass.config_entries.async_update_entry(
            self.entry, options={**self.entry.options, **changes}
        )
        self.publish()

    def publish(self):
        async_dispatcher_send(self.hass, SIGNAL)

    async def start(self):
        self.events = (await self.store.async_load() or [])[:48]
        self.auto_pending = (
            not self.entry.options.get("discovery_done")
            and self.cfg["cameras"] == defaults()["cameras"]
        )
        if self.auto_pending:
            self.try_discovery()
        self.cancel = async_track_time_interval(
            self.hass, self.refresh, timedelta(seconds=30)
        )
        self.hass.async_create_task(self.refresh())

    def try_discovery(self):
        cfg = initial_settings(self.cfg, discover(self.hass))
        if cfg is None:
            return
        self.auto_pending = False
        self.disconnect()
        self.update(
            settings=cfg, revision=self.revision + 1, discovery_done=True, alerts=False
        )

    def disconnect(self):
        while self.unsubs:
            self.unsubs.pop()()
        self.online = None
        self.stats = {}

    async def stop(self):
        self.active = False
        self.cancel()
        self.disconnect()
        await self.store.async_save(self.events)

    async def apply(self, cfg):
        self.auto_pending = False
        new_keys = {c["key"] for c in cfg["cameras"] if not c.get("empty")}
        new_prefix = cfg["prefix"] != self.cfg["prefix"]
        reset = new_prefix or set(self.cameras) != new_keys
        if reset:
            self.disconnect()
            self.events = (
                []
                if new_prefix
                else [event for event in self.events if event["cam"] in new_keys]
            )
            if new_prefix:
                self.sent = []
            self.store.async_delay_save(lambda: self.events, 1)
        self.update(
            settings=cfg,
            discovery_done=True,
            revision=self.revision + 1,
            alerts=bool(new_keys) and self.alerts and cfg["phone"] == self.cfg["phone"],
        )
        if reset:
            await self.refresh()

    async def refresh(self, now=None):
        if not self.active or self.connecting:
            return
        if self.auto_pending:
            self.try_discovery()
        if self.stats and dt_util.utcnow().timestamp() - self.stats["_time"] >= 300:
            self.stats = {}
            self.publish()
        if self.unsubs:
            return
        self.connecting = True
        try:
            if not self.hass.config_entries.async_entries("mqtt"):
                return
            from homeassistant.components import mqtt

            if not await mqtt.async_wait_for_mqtt_client(self.hass) or not self.active:
                return
            prefix = self.cfg["prefix"]
            for topic in ("available", "stats", "events"):
                unsub = await mqtt.async_subscribe(
                    self.hass, prefix + "/" + topic, self.receive
                )
                if not self.active or prefix != self.cfg["prefix"]:
                    unsub()
                    return
                self.unsubs.append(unsub)
            self.unsubs.append(
                mqtt.async_subscribe_connection_status(self.hass, self.connection)
            )
            self.error = None
        except Exception as exc:
            self.disconnect()
            if self.error != str(exc):
                _LOGGER.warning("MQTT unavailable, retrying in 30 seconds: %s", exc)
            self.error = str(exc)
        finally:
            self.connecting = False

    @callback
    def connection(self, connected):
        if not connected:
            self.online = False
            self.publish()

    @callback
    def receive(self, msg):
        prefix, topic = msg.topic.rsplit("/", 1)
        if not self.active or prefix != self.cfg["prefix"]:
            return
        if topic == "available":
            self.online = msg.payload.strip() == "online"
            self.publish()
            return
        try:
            data = json.loads(msg.payload)
        except (ValueError, TypeError, RecursionError):
            return
        if not isinstance(data, dict):
            return
        if topic == "stats":
            self.telemetry(data)
        elif topic == "events":
            self.event(data, msg.retain)

    def telemetry(self, data):
        service = mapping(data.get("service"))
        cpu = mapping(mapping(data.get("cpu_usages")).get("frigate.full_system"))
        disk = mapping(mapping(service.get("storage")).get("/media/frigate/recordings"))
        cams = mapping(data.get("cameras", data))
        now = dt_util.utcnow()
        self.stats = dict(
            _time=now.timestamp(),
            uptime=number(service.get("uptime")),
            prefix=self.cfg["prefix"],
            received=now.isoformat(),
            sampled=number(service.get("last_updated")),
            configured_keys=list(self.cameras),
            cameras={
                k: dict(
                    fps=number(v.get("camera_fps")),
                    skipped=number(v.get("skipped_fps")),
                    detect=number(v.get("detection_fps")),
                )
                for k, v in cams.items()
                if k in self.cameras and isinstance(v, dict)
            },
            inference={
                k: number(mapping(v).get("inference_speed"))
                for k, v in mapping(data.get("detectors")).items()
            },
            cpu=cpu.get("cpu"),
            ram=cpu.get("mem"),
            disk={k: number(disk.get(k)) for k in ("total", "used", "free")},
            version=service.get("version"),
        )
        self.publish()

    def event(self, data, retained=False):
        o = mapping(data.get("after"))
        cam, kind, eid, phase = [
            o.get("camera"),
            o.get("label"),
            o.get("id"),
            data.get("type"),
        ]
        if (
            not isinstance(cam, str)
            or cam not in self.cameras
            or kind not in ("person", "car")
            or phase not in ("new", "update", "end")
            or o.get("false_positive")
        ):
            return
        if (
            not isinstance(eid, str)
            or len(eid) > 150
            or not re.fullmatch(r"[\w-]+(?:\.[\w-]+)*", eid, re.ASCII)
        ):
            return
        zones = o.get("entered_zones")
        item = dict(
            id=eid,
            cam=cam,
            kind=kind,
            at=number(o.get("start_time")) or 0,
            done=phase == "end",
            clip=bool(o.get("has_clip")),
            zones=zones[:4] if isinstance(zones, list) else [],
        )
        prior = next((e for e in self.events if e["id"] == eid), None)
        if prior == item or (prior and prior["done"] and phase != "end"):
            return
        self.events = sorted(
            [item] + [e for e in self.events if e["id"] != eid],
            key=lambda x: x["at"],
            reverse=True,
        )[:48]
        self.store.async_delay_save(lambda: self.events, 5)
        self.publish()
        if (
            not retained
            and not prior
            and phase == "new"
            and self.alerts
            and eid not in self.sent
        ):
            self.sent = (self.sent + [eid])[-128:]
            self.hass.async_create_task(self.notify(item))

    async def notify(self, item):
        if (
            not self.active
            or not self.alerts
            or not self.cfg["phone"]
            or item["cam"] not in self.cameras
        ):
            return
        eid = item["id"]
        slot = next(
            i
            for i, c in enumerate(self.cfg["cameras"])
            if c["key"] == item["cam"] and not c.get("empty")
        )
        live = f"/{PATH}?camera={slot}"
        payload = dict(
            title=f"{item['kind'].title()} · {self.cameras[item['cam']]}",
            message=dt_util.now().strftime("%H:%M:%S"),
            data=dict(
                image=f"/api/frigate/notifications/{eid}/thumbnail.jpg",
                url=live,
                clickAction=live,
                tag=f"sentry-view-{eid}",
                ttl=120,
                actions=[
                    dict(action="URI", title="View live", uri=live),
                    dict(action="URI", title="Play clip", uri=f"/{PATH}?clip={eid}"),
                ],
            ),
        )
        try:
            await self.hass.services.async_call(
                "notify", self.cfg["phone"].split(".")[1], payload, blocking=True
            )
        except Exception:
            _LOGGER.exception("Could not send camera alert")
