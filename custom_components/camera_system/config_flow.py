import json
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.selector import TextSelector
from .settings import DOMAIN, defaults, validate


class CameraFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        errors = {}
        if user_input is not None:
            try:
                raw = user_input.get("settings", "").strip()
                cfg = validate(json.loads(raw)) if raw else defaults()
            except (ValueError, TypeError):
                errors["base"] = "invalid"
            else:
                await self.async_set_unique_id(DOMAIN)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="Camera System", data={}, options={"settings": cfg}
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Optional("settings"): TextSelector({"multiline": True})}
            ),
            errors=errors,
        )
