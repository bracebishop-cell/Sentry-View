import ifaddr

ifaddr.get_adapters = lambda: []
import asyncio, os, tempfile, pathlib, json, logging
from homeassistant import core, loader, setup, config_entries
from homeassistant.helpers import storage
from homeassistant.config_entries import SOURCE_USER

logging.basicConfig(level=logging.WARNING)


async def run():
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d, "custom_components").symlink_to(
            pathlib.Path("custom_components").resolve()
        )
        h = core.HomeAssistant(d)
        h.config.skip_pip = True
        loader.async_setup(h)
        from homeassistant import auth

        h.auth = await auth.auth_manager_from_config(h, [{"type": "homeassistant"}], [])
        h.config_entries = config_entries.ConfigEntries(h, {})
        await h.config_entries.async_initialize()
        from homeassistant.helpers import (
            entity_registry,
            device_registry,
            area_registry,
        )

        for reg in (area_registry, device_registry, entity_registry):
            await reg.async_get(h).async_load()
        try:
            assert await setup.async_setup_component(h, "sentry_view", {})
            r = await h.config_entries.flow.async_init(
                "sentry_view",
                context={"source": SOURCE_USER},
                data={
                    "settings": json.dumps(
                        {
                            "cameras": [
                                dict(
                                    name=f"Camera {i}",
                                    entity=f"camera.test_{i}",
                                    key=f"test_{i}",
                                )
                                for i in range(4)
                            ],
                            "phone": "notify.mobile_app_demo",
                        }
                    )
                },
            )
            await h.async_block_till_done()
            print("entry created")
            e = r["result"]
            print(e.state, e.runtime_data.ids, flush=True)
            assert len(e.runtime_data.ids) == 5
            assert e.title == "Sentry View"
            original_ids = e.runtime_data.ids.copy()
            assert all(v.split(".")[1].startswith("sentry_view_") for v in original_ids.values())
            from types import SimpleNamespace
            from homeassistant.core import callback

            rt = e.runtime_data
            delivered = []

            @callback
            def collect(call):
                delivered.append(call.data)

            h.services.async_register("notify", "mobile_app_demo", collect)
            await h.services.async_call(
                "switch", "turn_on", {"entity_id": rt.ids["alerts"]}, blocking=True
            )
            assert rt.alerts

            def send(topic, body):
                rt.receive(
                    SimpleNamespace(
                        topic="frigate/" + topic, payload=json.dumps(body), retain=False
                    )
                )

            send(
                "stats",
                {
                    "service": {
                        "uptime": 123,
                        "storage": {"/media/frigate/recordings": {"free": 10000}},
                    },
                    "cameras": {"test_0": {"camera_fps": 15}},
                },
            )
            assert h.states.get(rt.ids["disk_free"]).state == "10.49"
            obj = dict(id="123.45-xyz", camera="test_0", label="person", start_time=123)
            for label in ("dog", "person", "person"):
                send("events", dict(type="new", after={**obj, "label": label}))
            send("events", dict(type="end", after={**obj, "has_clip": True}))
            await h.async_block_till_done()
            assert len(delivered) == 1 and len(rt.events) == 1 and rt.events[0]["clip"]
            assert delivered[0]["data"]["url"] == "/sentry-view?camera=0"
            await rt.apply({**rt.cfg, "still_seconds": 22})
            assert h.states.get(rt.ids["events"]).attributes["revision"] == 1
            assert await h.config_entries.async_reload(e.entry_id)
            assert e.title == "Sentry View" and e.runtime_data.ids == original_ids
            await h.async_block_till_done()
            assert (
                e.runtime_data.events == rt.events
                and e.runtime_data.cfg["still_seconds"] == 22
                and e.runtime_data.alerts
            )
            assert await h.config_entries.async_unload(e.entry_id)
            print("PASS")
        finally:
            await h.async_stop(force=True)


asyncio.run(run())
