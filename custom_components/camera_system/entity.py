from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity
from .settings import SIGNAL, DOMAIN


class WallEntity(Entity):
    _attr_should_poll = False

    def __init__(self, rt, key):
        self.rt = rt
        self.key = key
        self._attr_unique_id = f"{rt.entry.entry_id}_{key}"
        self._attr_name = "Camera System " + key.replace("_", " ").title()
        self._attr_device_info = {
            "identifiers": {(DOMAIN, rt.entry.entry_id)},
            "name": "Camera System",
            "manufacturer": "Camera System",
            "model": "Frigate dashboard",
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.rt.ids[self.key] = self.entity_id
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL, self.async_write_ha_state)
        )
