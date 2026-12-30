"""Sentry View sidebar and settings endpoint."""

from pathlib import Path
from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import callback
from .settings import DOMAIN, PATH, VERSION, validate
from .runtime import Runtime
from .discovery import discover, panel_settings

PLATFORMS = ["sensor", "binary_sensor", "switch"]
URL = f"/sentry_view_static/panel-{VERSION}.js"
ICON_URL = f"/sentry_view_static/icon-{VERSION}.js"


async def async_setup(hass, config):
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(
                ICON_URL, str(Path(__file__).parent / "frontend" / "icon.js"), False
            ),
            StaticPathConfig(
                "/sentry_view_static/icon.png",
                str(Path(__file__).parent / "brand" / "icon.png"),
                False,
            ),
            StaticPathConfig(
                URL, str(Path(__file__).parent / "frontend" / "panel.js"), False
            ),
        ]
    )
    websocket_api.async_register_command(hass, read)
    websocket_api.async_register_command(hass, scan)
    websocket_api.async_register_command(hass, save)
    return True


async def async_setup_entry(hass, entry):
    rt = Runtime(hass, entry)
    entry.runtime_data = rt
    hass.data[DOMAIN] = rt
    await rt.start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    frontend.add_extra_js_url(hass, ICON_URL)
    entry.async_on_unload(lambda: frontend.remove_extra_js_url(hass, ICON_URL))
    await panel_custom.async_register_panel(
        hass,
        PATH,
        "sentry-view-panel",
        sidebar_title="Sentry View",
        sidebar_icon="sentry-view:eye",
        module_url=URL,
    )
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    frontend.async_remove_panel(hass, PATH)
    await hass.data.pop(DOMAIN).stop()
    return True


async def async_remove_entry(hass, entry):
    await Runtime(hass, entry).store.async_remove()


@websocket_api.websocket_command({"type": DOMAIN + "/discover"})
@websocket_api.require_admin
@callback
def scan(hass, connection, msg):
    connection.send_result(msg["id"], discover(hass))


@websocket_api.websocket_command({"type": DOMAIN + "/read"})
@callback
def read(hass, connection, msg):
    rt = hass.data.get(DOMAIN)
    if not rt:
        connection.send_error(msg["id"], "not_ready", "Sentry View is loading")
        return
    groups = discover(hass)
    cfg = panel_settings(rt.cfg, groups)
    if not connection.user.is_admin:
        cfg.pop("phone", None)
    connection.send_result(
        msg["id"], dict(settings=cfg, revision=rt.revision, ids=rt.ids)
    )


@websocket_api.websocket_command(
    {"type": DOMAIN + "/save", "settings": dict, "revision": int}
)
@websocket_api.require_admin
@websocket_api.async_response
async def save(hass, connection, msg):
    rt = hass.data.get(DOMAIN)
    if not rt or msg.get("revision") != rt.revision:
        connection.send_error(
            msg["id"], "conflict", "Settings changed. Reload and try again."
        )
        return
    try:
        cfg = validate(msg.get("settings"))
    except ValueError as exc:
        connection.send_error(msg["id"], "invalid", str(exc))
        return
    await rt.apply(cfg)
    connection.send_result(msg["id"], rt.revision)
