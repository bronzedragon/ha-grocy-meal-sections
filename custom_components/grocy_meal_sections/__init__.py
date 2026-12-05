"""Grocy Meal Sections integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import GrocyMealSectionsApi
from .const import CONF_API_KEY, CONF_BASE_URL, CONF_SCAN_INTERVAL
from .coordinator import GrocyMealSectionsCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Grocy Meal Sections from a config entry."""
    session = async_get_clientsession(hass)

    api = GrocyMealSectionsApi(
        session=session,
        base_url=entry.data[CONF_BASE_URL],
        api_key=entry.data[CONF_API_KEY],
    )

    coordinator = GrocyMealSectionsCoordinator(
        hass=hass,
        config_entry=entry,
        api=api,
        scan_interval=entry.data[CONF_SCAN_INTERVAL],
    )

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
