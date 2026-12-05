"""Data coordinator for Grocy Meal Sections."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import GrocyApiError, GrocyAuthError, GrocyMealSectionsApi

_LOGGER = logging.getLogger(__name__)


class GrocyMealSectionsCoordinator(
    DataUpdateCoordinator[dict[str, dict[str, Any]]]
):
    """Coordinate one Grocy request for all meal-section sensors."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        api: GrocyMealSectionsApi,
        scan_interval: int,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name="Grocy meal-plan sections",
            config_entry=config_entry,
            update_interval=timedelta(seconds=scan_interval),
            always_update=False,
        )
        self.api = api

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch meal-plan sections from Grocy."""
        try:
            return await self.api.async_get_sections()
        except GrocyAuthError as err:
            raise ConfigEntryAuthFailed("Grocy API authentication failed") from err
        except GrocyApiError as err:
            raise UpdateFailed(str(err)) from err
