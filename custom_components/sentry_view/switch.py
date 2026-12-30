from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from .entity import SentryEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Alerts(entry.runtime_data, "alerts")])


class Alerts(SentryEntity, SwitchEntity):
    _attr_icon = "mdi:bell"

    @property
    def is_on(self):
        return self.rt.alerts

    async def async_turn_on(self, **kwargs):
        if not self.rt.cameras:
            raise HomeAssistantError("Add a camera in Sentry View before enabling alerts.")
        phone = self.rt.cfg["phone"]
        if not phone or not self.hass.services.has_service(
            "notify", phone.split(".")[1]
        ):
            raise HomeAssistantError(
                "Choose an available mobile app action in Sentry View settings."
            )
        self.rt.update(alerts=True)

    async def async_turn_off(self, **kwargs):
        self.rt.update(alerts=False)
