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
            assert all(
                v.split(".")[1].startswith("sentry_view_")
                for v in original_ids.values()
            )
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
            from types import MappingProxyType
            from custom_components.sentry_view.discovery import (
                discover,
                panel_settings,
                initial_settings,
            )
            from custom_components.sentry_view.settings import defaults, empty_slot

            recorder = config_entries.ConfigEntry(
                domain="frigate",
                title="Test recorder",
                source="user",
                data={},
                options={},
                unique_id="test",
                version=1,
                minor_version=1,
                subentries_data=None,
                discovery_keys=MappingProxyType({}),
            )
            registry = entity_registry.async_get(h)

            def register(domain, kind, key, suggested, disabled=False):
                return registry.async_get_or_create(
                    domain,
                    "frigate",
                    f"{recorder.entry_id}:{kind}:{key}",
                    config_entry=recorder,
                    suggested_object_id=suggested,
                    disabled_by=entity_registry.RegistryEntryDisabler.USER
                    if disabled
                    else None,
                )

            # Register an offline fixture without starting a real Frigate service.
            h.config_entries._entries[recorder.entry_id] = recorder
            h.config_entries.async_update_entry(e, options={"settings": defaults()})
            assert await h.config_entries.async_setup(e.entry_id)
            rt = e.runtime_data
            assert rt.auto_pending
            keys = ["porch", "gate", "shed", "yard", "extra", "disabled"]
            h.data["frigate"] = {
                recorder.entry_id: {
                    "config": {
                        "mqtt": {
                            "topic_prefix": "site/video",
                            "password": "private",
                        },
                        "cameras": {k: {} for k in keys},
                    }
                }
            }
            for key in keys:
                register("camera", "camera", key, "alias_" + key, key == "disabled")
            register("camera", "camera", "birdseye", "birdseye")
            register(
                "binary_sensor", "occupancy_sensor", "gate_person", "renamed_person"
            )
            register("binary_sensor", "occupancy_sensor", "gate_car", "renamed_car")
            register("switch", "switch", "gate_recordings", "renamed_switch")
            groups = discover(h)
            assert "private" not in json.dumps(groups)
            assert len(groups) == 1 and len(groups[0]["cameras"]) == 5, groups
            assert initial_settings(defaults(), groups * 2) is None
            await rt.refresh()
            assert rt.cfg["prefix"] == "site/video" and not rt.alerts
            assert list(rt.cameras) == keys[:4]
            assert initial_settings(rt.cfg, groups) is None
            gate = panel_settings(rt.cfg, groups)["cameras"][1]
            assert gate["entity"] == "camera.alias_gate" and gate["key"] == "gate"
            assert (
                gate["person"] == "binary_sensor.renamed_person"
                and gate["car"] == "binary_sensor.renamed_car"
            )
            assert gate["switches"]["recordings"] == "switch.renamed_switch"
            await rt.apply(
                {
                    **rt.cfg,
                    "phone": "notify.mobile_app_demo",
                    "cameras": [empty_slot(0), *rt.cfg["cameras"][1:]],
                }
            )
            await h.config_entries.async_reload(e.entry_id)
            rt = e.runtime_data
            await rt.refresh()
            assert rt.cfg["cameras"][0]["empty"] and "porch" not in rt.cameras
            await h.services.async_call(
                "switch", "turn_on", {"entity_id": rt.ids["alerts"]}, blocking=True
            )
            for key in ["porch", "gate"]:
                rt.event(
                    {
                        "type": "new",
                        "after": {**obj, "camera": key, "id": "event-" + key},
                    }
                )
            await h.async_block_till_done()
            assert (
                len(delivered) == 2
                and delivered[-1]["data"]["url"] == "/sentry-view?camera=1"
            )
            await rt.apply({**rt.cfg, "cameras": [empty_slot(i) for i in range(4)]})
            await h.config_entries.async_reload(e.entry_id)
            assert not e.runtime_data.cameras and not e.runtime_data.alerts
            assert await h.config_entries.async_unload(e.entry_id)
            print("PASS")
        finally:
            await h.async_stop(force=True)


asyncio.run(run())
