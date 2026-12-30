from homeassistant.components.sensor import (
    SensorEntity,
    SensorStateClass,
    SensorDeviceClass,
)
from .entity import SentryEntity


async def async_setup_entry(hass, entry, async_add_entities):
    rt = entry.runtime_data
    async_add_entities(
        [Telemetry(rt, "telemetry"), Events(rt, "events"), Disk(rt, "disk_free")]
    )


class Events(SentryEntity, SensorEntity):
    @property
    def native_value(self):
        return self.rt.events[0]["id"] if self.rt.events else "idle"

    @property
    def extra_state_attributes(self):
        return {"recent": self.rt.events, "revision": self.rt.revision}


class Telemetry(SentryEntity, SensorEntity):
    _attr_native_unit_of_measurement = "s"

    @property
    def available(self):
        return self.rt.online is not False and bool(self.rt.stats)

    @property
    def native_value(self):
        return self.rt.stats.get("uptime")

    @property
    def extra_state_attributes(self):
        return {k: v for k, v in self.rt.stats.items() if k not in ("uptime", "_time")}


class Disk(SentryEntity, SensorEntity):
    _attr_native_unit_of_measurement = "GB"
    _attr_device_class = SensorDeviceClass.DATA_SIZE
    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self):
        return self.rt.online is not False and self.native_value is not None

    @property
    def native_value(self):
        free = self.rt.stats.get("disk", {}).get("free")
        return round(free * 0.001048576, 2) if free is not None else None
