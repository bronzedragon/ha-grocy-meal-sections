"""Test dynamic meal-section discovery using Home Assistant."""

from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.grocy_meal_sections.api import GrocyApiError
from custom_components.grocy_meal_sections.const import DOMAIN


def section(section_id, name, time_info):
    """Return a normalized API section."""
    return {"id": section_id, "name": name, "time_info": time_info}


async def test_dynamic_sections(hass):
    """Add, update, remove and rediscover sensors without duplicates."""
    initial = {
        "1": section(1, "Dinner", "17:30"),
        "2": section(2, "Breakfast", "07:00"),
        "3": section(3, "Lunch", "12:00"),
        "4": section(4, "Snacks", None),
    }
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Grocy Meal Sections",
        data={
            "base_url": "http://grocy",
            "api_key": "test-key",
            "scan_interval": 300,
        },
    )
    entry.add_to_hass(hass)
    with patch(
        "custom_components.grocy_meal_sections.api.GrocyMealSectionsApi.async_get_sections",
        return_value=initial,
    ) as fetch:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.LOADED
        registry = er.async_get(hass)

        def entity_id(section_id):
            return registry.async_get_entity_id(
                "sensor", DOMAIN, f"meal_plan_section_{section_id}_time"
            )

        dinner = entity_id(1)
        snacks = entity_id(4)
        assert dinner is not None
        assert snacks is not None
        assert hass.states.get(dinner).state == "17:30"
        assert hass.states.get(snacks).state == STATE_UNKNOWN
        assert hass.states.get(entity_id(2)).state == "07:00"
        assert hass.states.get(entity_id(3)).state == "12:00"
        assert fetch.await_count == 1

        updated = {
            **initial,
            "1": section(1, "Dinner", "18:00"),
            "5": section(5, "Brunch", "10:30"),
        }
        fetch.return_value = updated
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        brunch = entity_id(5)
        assert brunch is not None
        assert hass.states.get(brunch).state == "10:30"
        assert hass.states.get(dinner).state == "18:00"
        assert entity_id(1) == dinner

        fetch.return_value = {k: v for k, v in updated.items() if k != "5"}
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(brunch).state == STATE_UNAVAILABLE

        fetch.return_value = updated
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert entity_id(5) == brunch
        assert hass.states.get(brunch).state == "10:30"

        fetch.side_effect = GrocyApiError("offline")
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(dinner).state == STATE_UNAVAILABLE

        fetch.side_effect = None
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(dinner).state == "18:00"
        assert len(er.async_entries_for_config_entry(registry, entry.entry_id)) == 5

        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.NOT_LOADED
