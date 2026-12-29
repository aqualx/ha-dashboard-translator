"""Config flow for Dashboard Translator."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback

from .const import (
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
)


def _build_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    d = defaults or {}
    return vol.Schema(
        {
            vol.Required(
                CONF_SHOW_IN_SIDEBAR,
                default=d.get(CONF_SHOW_IN_SIDEBAR, DEFAULT_SHOW_IN_SIDEBAR),
            ): bool,
            vol.Required(
                CONF_SIDEBAR_TITLE,
                default=d.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE),
            ): str,
            vol.Required(
                CONF_AUTO_SYNC_DEFAULT,
                default=d.get(CONF_AUTO_SYNC_DEFAULT, DEFAULT_AUTO_SYNC),
            ): bool,
            vol.Required(
                CONF_DEBOUNCE_SECONDS,
                default=d.get(CONF_DEBOUNCE_SECONDS, DEFAULT_DEBOUNCE_SECONDS),
            ): vol.All(vol.Coerce(int), vol.Range(min=0, max=60)),
            vol.Required(
                CONF_DELETE_DATA_ON_UNINSTALL,
                default=d.get(CONF_DELETE_DATA_ON_UNINSTALL, DEFAULT_DELETE_DATA_ON_UNINSTALL),
            ): bool,
        }
    )


class DashboardTranslatorConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Dashboard Translator."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        if user_input is not None:
            return self.async_create_entry(
                title=user_input.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE),
                data=user_input,
            )

        return self.async_show_form(step_id="user", data_schema=_build_schema())

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return DashboardTranslatorOptionsFlow(config_entry)


class DashboardTranslatorOptionsFlow(OptionsFlow):
    """Handle options flow for Dashboard Translator."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        merged = {**self._entry.data, **self._entry.options}
        return self.async_show_form(step_id="init", data_schema=_build_schema(merged))
