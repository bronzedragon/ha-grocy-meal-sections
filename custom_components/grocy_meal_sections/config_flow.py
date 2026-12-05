"""Config flow for Grocy Meal Sections."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, ConfigFlowResult
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import (
    GrocyApiError,
    GrocyAuthError,
    GrocyInvalidResponseError,
    GrocyMealSectionsApi,
)
from .const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    CONF_SCAN_INTERVAL,
    DEFAULT_BASE_URL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)


def _normalize_url(value: str) -> str:
    """Normalize a base URL."""
    return value.strip().rstrip("/")


def _schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    """Build the user/reconfigure schema."""
    defaults = defaults or {}

    return vol.Schema(
        {
            vol.Required(
                CONF_BASE_URL,
                default=defaults.get(CONF_BASE_URL, DEFAULT_BASE_URL),
            ): TextSelector(TextSelectorConfig(type=TextSelectorType.URL)),
            vol.Required(
                CONF_API_KEY,
                default=defaults.get(CONF_API_KEY, ""),
            ): TextSelector(
                TextSelectorConfig(
                    type=TextSelectorType.PASSWORD,
                    autocomplete="current-password",
                )
            ),
            vol.Required(
                CONF_SCAN_INTERVAL,
                default=defaults.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ): NumberSelector(
                NumberSelectorConfig(
                    min=MIN_SCAN_INTERVAL,
                    max=MAX_SCAN_INTERVAL,
                    step=1,
                    mode=NumberSelectorMode.BOX,
                    unit_of_measurement="s",
                )
            ),
        }
    )


async def _validate_input(hass, user_input: dict[str, Any]) -> dict[str, Any]:
    """Validate connection and return normalized config data."""
    data = dict(user_input)
    data[CONF_BASE_URL] = _normalize_url(str(data[CONF_BASE_URL]))
    data[CONF_API_KEY] = str(data[CONF_API_KEY]).strip()
    data[CONF_SCAN_INTERVAL] = int(data[CONF_SCAN_INTERVAL])

    api = GrocyMealSectionsApi(
        session=async_get_clientsession(hass),
        base_url=data[CONF_BASE_URL],
        api_key=data[CONF_API_KEY],
    )
    await api.async_get_sections()
    return data


class GrocyMealSectionsConfigFlow(
    config_entries.ConfigFlow,
    domain=DOMAIN,
):
    """Handle a config flow for Grocy Meal Sections."""

    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle initial UI setup."""
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                data = await _validate_input(self.hass, user_input)
            except GrocyAuthError:
                errors["base"] = "invalid_auth"
            except GrocyInvalidResponseError:
                errors["base"] = "invalid_response"
            except GrocyApiError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title="Grocy Meal Sections",
                    data=data,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_schema(),
            errors=errors,
        )

    async def async_step_reconfigure(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Allow URL, API key, and polling interval to be changed."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                data = await _validate_input(self.hass, user_input)
            except GrocyAuthError:
                errors["base"] = "invalid_auth"
            except GrocyInvalidResponseError:
                errors["base"] = "invalid_response"
            except GrocyApiError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates=data,
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_schema(dict(entry.data)),
            errors=errors,
        )

    async def async_step_reauth(
        self,
        entry_data: dict[str, Any],
    ) -> ConfigFlowResult:
        """Start reauthentication after an API-key failure."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Prompt for a replacement Grocy API key."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}

        if user_input is not None:
            candidate = dict(entry.data)
            candidate[CONF_API_KEY] = user_input[CONF_API_KEY]

            try:
                data = await _validate_input(self.hass, candidate)
            except GrocyAuthError:
                errors["base"] = "invalid_auth"
            except GrocyInvalidResponseError:
                errors["base"] = "invalid_response"
            except GrocyApiError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={CONF_API_KEY: data[CONF_API_KEY]},
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_API_KEY): TextSelector(
                        TextSelectorConfig(
                            type=TextSelectorType.PASSWORD,
                            autocomplete="current-password",
                        )
                    )
                }
            ),
            errors=errors,
        )
