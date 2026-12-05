"""Sensors for Grocy meal-plan section times."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import GrocyMealSectionsCoordinator

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up dynamically discovered Grocy meal-section sensors."""
    coordinator: GrocyMealSectionsCoordinator = entry.runtime_data

    known_section_ids: set[str] = set()

    @callback
    def async_add_new_sections() -> None:
        """Add sensors for sections discovered in the latest API response."""
        new_entities: list[GrocyMealSectionTimeSensor] = []

        for section_id in coordinator.data:
            if section_id in known_section_ids:
                continue

            known_section_ids.add(section_id)
            new_entities.append(
                GrocyMealSectionTimeSensor(
                    coordinator=coordinator,
                    entry=entry,
                    section_id=section_id,
                )
            )

        if new_entities:
            async_add_entities(new_entities)

    # Add everything returned by the first coordinator refresh.
    async_add_new_sections()

    # Add newly-created Grocy sections after later coordinator refreshes.
    entry.async_on_unload(
        coordinator.async_add_listener(async_add_new_sections)
    )


class GrocyMealSectionTimeSensor(
    CoordinatorEntity[GrocyMealSectionsCoordinator],
    SensorEntity,
):
    """Time configured for one Grocy meal-plan section."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:clock-outline"

    def __init__(
        self,
        coordinator: GrocyMealSectionsCoordinator,
        entry: ConfigEntry,
        section_id: str,
    ) -> None:
        """Initialize a dynamically discovered section sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._section_id = section_id
        self._fallback_name = self._section_name

        # Grocy section IDs are stable database IDs. Since the integration
        # permits a single config entry, this remains stable across HA restarts
        # and even if the integration is removed and re-added.
        self._attr_unique_id = f"meal_plan_section_{section_id}_time"

    @property
    def _section(self) -> dict[str, Any] | None:
        """Return current coordinator data for this section."""
        return self.coordinator.data.get(self._section_id)

    @property
    def _section_name(self) -> str:
        """Return current Grocy section name."""
        section = self._section
        if section and section.get("name"):
            return str(section["name"])
        return getattr(self, "_fallback_name", f"Section {self._section_id}")

    @property
    def name(self) -> str:
        """Return entity name."""
        return f"{self._section_name} time"

    @property
    def native_value(self) -> str | None:
        """Return Grocy time_info, for example 17:30."""
        section = self._section
        if not section:
            return None

        value = section.get("time_info")
        if value is None:
            return None

        value_str = str(value).strip()
        return value_str or None

    @property
    def available(self) -> bool:
        """Return whether this section is still present and Grocy is available."""
        return super().available and self._section_id in self.coordinator.data

    @property
    def device_info(self) -> DeviceInfo:
        """Group all section sensors under one Grocy service device."""
        return DeviceInfo(
            identifiers={(DOMAIN, "meal_plan_sections")},
            name="Grocy Meal Plan",
            manufacturer="Grocy",
            model="Meal plan sections",
            entry_type=DeviceEntryType.SERVICE,
        )
