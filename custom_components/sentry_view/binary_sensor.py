from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorDeviceClass,
)
from .entity import SentryEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Broker(entry.runtime_data, "mqtt")])


class Broker(SentryEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self):
        return self.rt.online
