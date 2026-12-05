"""Test the Grocy API client without live credentials."""

from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from custom_components.grocy_meal_sections.api import (
    GrocyApiError,
    GrocyAuthError,
    GrocyInvalidResponseError,
    GrocyMealSectionsApi,
)


def mock_api(payload=None, status=200):
    """Create a client with an isolated mock HTTP response."""
    session = MagicMock(spec=aiohttp.ClientSession)
    response = MagicMock()
    response.status = status
    response.json = AsyncMock(return_value=payload)
    session.get.return_value.__aenter__ = AsyncMock(return_value=response)
    session.get.return_value.__aexit__ = AsyncMock(return_value=False)
    return GrocyMealSectionsApi(session, "http://grocy/", "test-key"), session, response


async def test_sections():
    """Named sections retain their IDs and nullable serving times."""
    api, session, _ = mock_api([
        {"id": -1, "name": None, "time_info": None},
        {"id": 1, "name": "Dinner", "time_info": "17:30"},
        {"id": 2, "name": "Breakfast", "time_info": "07:00"},
        {"id": 3, "name": "Lunch", "time_info": "12:00"},
        {"id": 4, "name": "Snacks", "time_info": None},
        {"id": 5, "name": " "},
        {"name": "Missing ID"},
        None,
    ])
    sections = await api.async_get_sections()
    assert set(sections) == {"1", "2", "3", "4"}
    assert sections["1"]["time_info"] == "17:30"
    assert sections["2"]["time_info"] == "07:00"
    assert sections["3"]["time_info"] == "12:00"
    assert sections["4"]["time_info"] is None
    session.get.assert_called_once()
    args, kwargs = session.get.call_args
    assert args[0] == "http://grocy/api/objects/meal_plan_sections"
    assert kwargs["headers"]["GROCY-API-KEY"] == "test-key"


@pytest.mark.parametrize("status", [401, 403])
async def test_authentication_failure(status):
    """Rejected credentials produce an authentication-specific error."""
    api, _, _ = mock_api(status=status)
    with pytest.raises(GrocyAuthError):
        await api.async_get_sections()


@pytest.mark.parametrize("payload", [None, {}, "invalid"])
async def test_unexpected_payload(payload):
    """Invalid payloads are not interpreted as an empty meal plan."""
    api, _, _ = mock_api(payload)
    with pytest.raises(GrocyInvalidResponseError):
        await api.async_get_sections()


async def test_invalid_json():
    """Malformed JSON is reported as an invalid response."""
    api, _, response = mock_api()
    response.json.side_effect = ValueError("invalid JSON")
    with pytest.raises(GrocyInvalidResponseError):
        await api.async_get_sections()


async def test_connection_failure():
    """Network errors are wrapped in the integration's API exception."""
    api, session, _ = mock_api()
    session.get.side_effect = aiohttp.ClientConnectionError("offline")
    with pytest.raises(GrocyApiError):
        await api.async_get_sections()


async def test_empty_sections():
    """An empty but valid API response is accepted."""
    api, _, _ = mock_api([])
    assert await api.async_get_sections() == {}
