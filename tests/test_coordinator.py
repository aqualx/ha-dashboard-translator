"""Tests for coordinator invariants, registry name resolution, access metadata, and batch auto-sync."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

_COMP_DIR = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "dashboard_translator"
)


def _load_coordinator_module():
    """Load coordinator.py with minimal Home Assistant module stubs for standalone pytest."""
    # Provide lightweight stubs only if homeassistant is not installed in the test environment
    if "homeassistant" not in sys.modules:
        ha = types.ModuleType("homeassistant")
        ha_components = types.ModuleType("homeassistant.components")
        ha_lovelace = types.ModuleType("homeassistant.components.lovelace")
        ha_lovelace_const = types.ModuleType("homeassistant.components.lovelace.const")
        ha_lovelace_const.DOMAIN = "lovelace"

        ha_core = types.ModuleType("homeassistant.core")
        ha_core.CALLBACK_TYPE = object
        ha_core.Event = object
        ha_core.HomeAssistant = object
        ha_core.callback = lambda fn: fn

        ha_helpers = types.ModuleType("homeassistant.helpers")
        ha_dr = types.ModuleType("homeassistant.helpers.device_registry")
        ha_er = types.ModuleType("homeassistant.helpers.entity_registry")
        ha_storage = types.ModuleType("homeassistant.helpers.storage")

        class _DummyStore:
            def __init__(self, hass, version, key):
                self._data = None

            async def async_load(self):
                return self._data

            async def async_save(self, data):
                self._data = data

            async def async_remove(self):
                self._data = None

        ha_storage.Store = _DummyStore
        ha_dr.async_get = lambda hass: getattr(hass, "_dev_reg", SimpleNamespace(async_get=lambda _id: None))
        ha_er.async_get = lambda hass: getattr(hass, "_ent_reg", SimpleNamespace(entities={}))
        ha_helpers.device_registry = ha_dr
        ha_helpers.entity_registry = ha_er
        ha_helpers.storage = ha_storage

        sys.modules["homeassistant"] = ha
        sys.modules["homeassistant.components"] = ha_components
        sys.modules["homeassistant.components.lovelace"] = ha_lovelace
        sys.modules["homeassistant.components.lovelace.const"] = ha_lovelace_const
        sys.modules["homeassistant.core"] = ha_core
        sys.modules["homeassistant.helpers"] = ha_helpers
        sys.modules["homeassistant.helpers.device_registry"] = ha_dr
        sys.modules["homeassistant.helpers.entity_registry"] = ha_er
        sys.modules["homeassistant.helpers.storage"] = ha_storage

    pkg_name = "dashboard_translator_testpkg"
    if pkg_name not in sys.modules:
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = [str(_COMP_DIR)]
        sys.modules[pkg_name] = pkg

    for mod_name in ("const", "translator", "storage", "coordinator"):
        full_name = f"{pkg_name}.{mod_name}"
        if full_name not in sys.modules:
            spec = importlib.util.spec_from_file_location(full_name, _COMP_DIR / f"{mod_name}.py")
            assert spec and spec.loader
            mod = importlib.util.module_from_spec(spec)
            sys.modules[full_name] = mod
            spec.loader.exec_module(mod)

    return sys.modules[f"{pkg_name}.coordinator"]


coord_mod = _load_coordinator_module()
storage_mod = sys.modules["dashboard_translator_testpkg.storage"]


class _FakeDashboard:
    def __init__(self, config: dict, data: dict, writable: bool = True):
        self.config = config
        self.mode = config.get("mode", "storage")
        self._data = data
        self.load_calls = 0
        self.saved_configs: list[dict] = []
        if writable:
            self.async_save = self._async_save

    async def async_load(self, force: bool = False):
        self.load_calls += 1
        return self._data

    async def _async_save(self, cfg: dict):
        self.saved_configs.append(cfg)
        self._data = cfg


class _FakeStore:
    def __init__(self, state: dict):
        self.state = state
        self.async_save = AsyncMock()
        self.async_add_log = AsyncMock()

    def get_target(self, url_path: str):
        for t in self.state.get("targets", []):
            if t["url_path"] == url_path:
                return t
        return None


def _make_hass(dashboards: dict, states=None, ent_entries=None, dev_map=None):
    states_list = states or []
    dev_map = dev_map or {}
    return SimpleNamespace(
        data={"lovelace": SimpleNamespace(dashboards=dashboards)},
        states=SimpleNamespace(async_all=lambda: states_list),
        _ent_reg=SimpleNamespace(entities={e.entity_id: e for e in (ent_entries or [])}),
        _dev_reg=SimpleNamespace(async_get=lambda dev_id: dev_map.get(dev_id)),
    )


def test_validate_target_and_source_invariants() -> None:
    dashboards = {
        "lovelace": _FakeDashboard({"title": "Overview", "require_admin": False}, {"views": []}),
        "lovelace-yaml": _FakeDashboard({"title": "YAML", "mode": "yaml"}, {"views": []}, writable=False),
        "lovelace-es": _FakeDashboard({"title": "Overview (ES)"}, {"views": []}),
    }
    store = _FakeStore(
        {
            "source_url_path": None,
            "targets": [{"url_path": "lovelace-es", "language": "es", "auto_sync": True}],
        }
    )
    coord = coord_mod.DashboardTranslatorCoordinator(_make_hass(dashboards), store)

    # Target validation
    assert coord.validate_target_url_path("lovelace-de") == "lovelace-de"
    with pytest.raises(ValueError, match="hyphen"):
        coord.validate_target_url_path("lovelace")
    with pytest.raises(ValueError, match="read-only"):
        coord.validate_target_url_path("lovelace-yaml")

    # Source validation rejects configured target and missing dashboards
    assert coord.validate_source_url_path(None) is None
    with pytest.raises(ValueError, match="configured target"):
        coord.validate_source_url_path("lovelace-es")
    with pytest.raises(ValueError, match="not found"):
        coord.validate_source_url_path("lovelace-missing")


async def test_list_dashboards_exposes_require_admin() -> None:
    dashboards = {
        "lovelace": _FakeDashboard({"title": "Overview", "require_admin": False}, {"views": []}),
        "admin-panel": _FakeDashboard({"title": "Admin", "require_admin": True}, {"views": []}),
    }
    store = _FakeStore({"source_url_path": None, "targets": []})
    coord = coord_mod.DashboardTranslatorCoordinator(_make_hass(dashboards), store)

    listed = await coord.async_list_dashboards()
    by_slug = {d["url_path"]: d for d in listed}
    assert by_slug["lovelace"]["require_admin"] is False
    assert by_slug["admin-panel"]["require_admin"] is True


def test_get_states_map_uses_entity_and_device_registry() -> None:
    states = [
        SimpleNamespace(
            entity_id="switch.gas_boiler",
            attributes={"friendly_name": ""},
            state="on",
        )
    ]
    ent_entries = [
        SimpleNamespace(
            entity_id="switch.gas_boiler",
            name=None,
            original_name="Gas Boiler",
            device_id=None,
            has_entity_name=False,
        ),
        SimpleNamespace(
            entity_id="climate.bedroom_1_thermostat",
            name=None,
            original_name="Thermostat",
            device_id="dev1",
            has_entity_name=True,
        ),
    ]
    dev_map = {"dev1": SimpleNamespace(name_by_user="Bedroom 1", name="Raw Device")}
    store = _FakeStore({"source_url_path": None, "targets": []})
    coord = coord_mod.DashboardTranslatorCoordinator(
        _make_hass({}, states=states, ent_entries=ent_entries, dev_map=dev_map),
        store,
    )

    smap = coord.get_states_map()
    assert smap["switch.gas_boiler"]["friendly_name"] == "Gas Boiler"
    assert smap["climate.bedroom_1_thermostat"]["friendly_name"] == "Bedroom 1 Thermostat"


async def test_auto_sync_loads_source_once_for_multiple_targets() -> None:
    source_dash = _FakeDashboard(
        {"title": "Overview"},
        {"views": [{"title": "Home", "path": "default_view", "sections": []}]},
    )
    es_dash = _FakeDashboard({"title": "ES"}, {"views": []})
    de_dash = _FakeDashboard({"title": "DE"}, {"views": []})

    dashboards = {
        "lovelace": source_dash,
        "lovelace-es": es_dash,
        "lovelace-de": de_dash,
    }
    store = _FakeStore(
        {
            "source_url_path": None,
            "targets": [
                {
                    "url_path": "lovelace-es",
                    "language": "es",
                    "auto_sync": True,
                    "translations": {"Home": "Inicio"},
                    "entity_names": {},
                },
                {
                    "url_path": "lovelace-de",
                    "language": "de",
                    "auto_sync": True,
                    "translations": {"Home": "Startseite"},
                    "entity_names": {},
                },
            ],
        }
    )
    coord = coord_mod.DashboardTranslatorCoordinator(
        _make_hass(dashboards), store, debounce_seconds=0
    )

    await coord._async_debounced_auto_sync()

    # Source dashboard must be loaded only ONCE across both targets
    assert source_dash.load_calls == 1
    assert es_dash.saved_configs[0]["views"][0]["title"] == "Inicio"
    assert de_dash.saved_configs[0]["views"][0]["title"] == "Startseite"


async def test_sync_rejects_source_target_collision() -> None:
    dash = _FakeDashboard({"title": "Custom"}, {"views": []})
    store = _FakeStore(
        {
            "source_url_path": "custom-main",
            "targets": [{"url_path": "custom-main", "language": "es", "auto_sync": False}],
        }
    )
    coord = coord_mod.DashboardTranslatorCoordinator(_make_hass({"custom-main": dash}), store)

    with pytest.raises(ValueError, match="cannot be the same"):
        await coord.async_sync_target("custom-main")


async def test_store_update_dictionary_behaviors() -> None:
    store = storage_mod.TranslatorStore(_make_hass({}))
    store.state = {
        "source_url_path": None,
        "ai_task_entity_id": "",
        "targets": [
            {
                "url_path": "lovelace-es",
                "language": "es",
                "language_name": "Spanish",
                "translations": {"Home": "Inicio", "Lights": "Luces"},
                "entity_names": {"climate.kitchen": "Cocina"},
            }
        ],
        "logs": [],
    }

    # delete_empty=False (JSON import) ignores blank values without wiping existing entries
    await store.async_update_dictionary(
        "lovelace-es",
        translations={"Home": "  ", "Climate": "Clima"},
        replace=False,
        delete_empty=False,
    )
    t = store.get_target("lovelace-es")
    assert t["translations"] == {"Home": "Inicio", "Lights": "Luces", "Climate": "Clima"}

    # delete_empty=True (inline editor) removes cleared keys
    await store.async_update_dictionary(
        "lovelace-es",
        translations={"Lights": ""},
        replace=False,
        delete_empty=True,
    )
    assert t["translations"] == {"Home": "Inicio", "Climate": "Clima"}

    # replace=True replaces existing dictionary
    await store.async_update_dictionary(
        "lovelace-es",
        translations={"Only": "Solo"},
        replace=True,
        delete_empty=True,
    )
    assert t["translations"] == {"Only": "Solo"}

    # Exceeding max_entries raises ValueError
    with pytest.raises(ValueError, match="Too many translations entries"):
        await store.async_update_dictionary(
            "lovelace-es",
            translations={"a": "1", "b": "2"},
            max_entries=1,
        )
