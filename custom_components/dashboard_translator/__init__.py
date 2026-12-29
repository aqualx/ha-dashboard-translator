"""Dashboard Translator custom integration."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceEntryType
from homeassistant.helpers.storage import Store

from .api import async_register_views
from .const import (
    ATTR_TARGET,
    CONF_AUTO_SYNC_DEFAULT,
    CONF_DEBOUNCE_SECONDS,
    CONF_DELETE_DATA_ON_UNINSTALL,
    CONF_SHOW_IN_SIDEBAR,
    CONF_SIDEBAR_TITLE,
    DEFAULT_AUTO_SYNC,
    DEFAULT_DEBOUNCE_SECONDS,
    DEFAULT_DELETE_DATA_ON_UNINSTALL,
    DEFAULT_SHOW_IN_SIDEBAR,
    DEFAULT_SIDEBAR_TITLE,
    DOMAIN,
    PANEL_ICON,
    PANEL_URL_PATH,
    SERVICE_SYNC,
    STATIC_URL_PATH,
    STORAGE_KEY,
    STORAGE_VERSION,
)
from .coordinator import DashboardTranslatorCoordinator
from .storage import TranslatorStore

_LOGGER = logging.getLogger(__name__)
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Dashboard Translator from a config entry."""
    opts = {**entry.data, **entry.options}
    auto_sync_default = bool(opts.get(CONF_AUTO_SYNC_DEFAULT, DEFAULT_AUTO_SYNC))
    debounce_seconds = int(opts.get(CONF_DEBOUNCE_SECONDS, DEFAULT_DEBOUNCE_SECONDS))
    show_in_sidebar = bool(opts.get(CONF_SHOW_IN_SIDEBAR, DEFAULT_SHOW_IN_SIDEBAR))
    sidebar_title = str(opts.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE)).strip() or DEFAULT_SIDEBAR_TITLE

    store = TranslatorStore(hass, auto_sync_default=auto_sync_default)
    await store.async_load()

    coordinator = DashboardTranslatorCoordinator(
        hass, store=store, debounce_seconds=debounce_seconds
    )
    coordinator.start()

    domain_data = hass.data.setdefault(DOMAIN, {})
    domain_data["coordinator"] = coordinator
    domain_data["store"] = store

    device_registry = dr.async_get(hass)
    device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name=sidebar_title,
        manufacturer="Dashboard Translator",
        model="Dashboard Translator",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=f"homeassistant://{PANEL_URL_PATH}",
    )

    if not domain_data.get("views_registered"):
        async_register_views(hass)
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    url_path=STATIC_URL_PATH,
                    path=str(FRONTEND_DIR),
                    cache_headers=False,
                )
            ]
        )
        domain_data["views_registered"] = True

    await panel_custom.async_register_panel(
        hass=hass,
        webcomponent_name="dashboard-translator-panel",
        frontend_url_path=PANEL_URL_PATH,
        sidebar_title=sidebar_title if show_in_sidebar else None,
        sidebar_icon=PANEL_ICON if show_in_sidebar else None,
        module_url=f"{STATIC_URL_PATH}/panel.js?v=0.0.1",
        require_admin=True,
    )

    async def _handle_sync_service(call: ServiceCall) -> None:
        target_slug = (call.data.get(ATTR_TARGET) or "").strip()
        if target_slug:
            await coordinator.async_sync_target(target_slug, trigger="service")
            return
        for t in list(store.state.get("targets", [])):
            await coordinator.async_sync_target(t["url_path"], trigger="service")

    hass.services.async_register(DOMAIN, SERVICE_SYNC, _handle_sync_service)
    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))
    _LOGGER.info("Dashboard Translator initialized")
    return True


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload Dashboard Translator."""
    domain_data = hass.data.get(DOMAIN) or {}
    coordinator: DashboardTranslatorCoordinator | None = domain_data.pop("coordinator", None)
    if coordinator is not None:
        coordinator.stop()
    domain_data.pop("store", None)

    if hass.services.has_service(DOMAIN, SERVICE_SYNC):
        hass.services.async_remove(DOMAIN, SERVICE_SYNC)

    frontend.async_remove_panel(hass, PANEL_URL_PATH)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Optionally delete stored dictionaries when the integration entry is removed."""
    opts = {**entry.data, **entry.options}
    if opts.get(CONF_DELETE_DATA_ON_UNINSTALL, DEFAULT_DELETE_DATA_ON_UNINSTALL):
        await Store(hass, STORAGE_VERSION, STORAGE_KEY).async_remove()
        _LOGGER.info("Removed stored dictionaries for %s on uninstall", DOMAIN)
