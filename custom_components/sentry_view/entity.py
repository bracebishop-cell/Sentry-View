from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity
from .settings import SIGNAL, DOMAIN


class SentryEntity(Entity):
    _attr_should_poll = False

    def __init__(self, rt, key):
        self.rt = rt
        self.key = key
        self._attr_unique_id = f"{rt.entry.entry_id}_{key}"
        self.entity_id = (
            (
                "switch"
                if key == "alerts"
                else "binary_sensor"
                if key == "mqtt"
                else "sensor"
            )
            + ".sentry_view_"
            + key
        )
        self._attr_name = "Sentry View " + key.replace("_", " ").title()
        self._attr_device_info = {
            "identifiers": {(DOMAIN, rt.entry.entry_id)},
            "name": "Sentry View",
            "manufacturer": "Sentry View",
            "model": "Frigate dashboard",
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.rt.ids[self.key] = self.entity_id
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL, self.async_write_ha_state)
        )
