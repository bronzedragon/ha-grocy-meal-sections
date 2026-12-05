"""Small async client for the Grocy meal-plan sections API."""

from __future__ import annotations

from typing import Any

import aiohttp

from .const import API_MEAL_PLAN_SECTIONS, REQUEST_TIMEOUT


class GrocyApiError(Exception):
    """Base exception for Grocy API failures."""


class GrocyAuthError(GrocyApiError):
    """Raised when Grocy rejects the API key."""


class GrocyInvalidResponseError(GrocyApiError):
    """Raised when Grocy returns an unexpected response."""


class GrocyMealSectionsApi:
    """Async Grocy API client."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        base_url: str,
        api_key: str,
    ) -> None:
        """Initialize the client."""
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key

    async def async_get_sections(self) -> dict[str, dict[str, Any]]:
        """Return named meal-plan sections indexed by Grocy section ID."""
        url = f"{self._base_url}{API_MEAL_PLAN_SECTIONS}"
        headers = {
            "GROCY-API-KEY": self._api_key,
            "Accept": "application/json",
        }

        try:
            async with self._session.get(
                url,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
            ) as response:
                if response.status in (401, 403):
                    raise GrocyAuthError("Grocy rejected the API key")

                response.raise_for_status()

                try:
                    payload = await response.json(content_type=None)
                except (aiohttp.ContentTypeError, ValueError) as err:
                    raise GrocyInvalidResponseError(
                        "Grocy did not return valid JSON"
                    ) from err

        except GrocyApiError:
            raise
        except (aiohttp.ClientError, TimeoutError) as err:
            raise GrocyApiError(f"Error communicating with Grocy: {err}") from err

        if not isinstance(payload, list):
            raise GrocyInvalidResponseError(
                "Expected a JSON array from meal_plan_sections"
            )

        sections: dict[str, dict[str, Any]] = {}

        for item in payload:
            if not isinstance(item, dict):
                continue

            section_id = item.get("id")
            name = item.get("name")

            # Grocy includes a built-in pseudo-section with id -1/name null.
            # It is intentionally not represented as a Home Assistant entity.
            if section_id is None or not isinstance(name, str) or not name.strip():
                continue

            sections[str(section_id)] = {
                "id": section_id,
                "name": name.strip(),
                "sort_number": item.get("sort_number"),
                "time_info": item.get("time_info"),
                "row_created_timestamp": item.get("row_created_timestamp"),
            }

        return sections
