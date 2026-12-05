# Grocy Meal Sections — Home Assistant custom integration

<img src="custom_components/grocy_meal_sections/brand/icon.png" alt="Grocy Meal Sections icon" width="128" height="128">

This integration queries:

`/api/objects/meal_plan_sections`

and dynamically creates one Home Assistant sensor for every named Grocy meal-plan section.

With the Grocy data used during development, it creates entities similar to:

- `sensor.grocy_meal_plan_breakfast_time` → `07:00`
- `sensor.grocy_meal_plan_lunch_time` → `12:00`
- `sensor.grocy_meal_plan_dinner_time` → `17:30`
- `sensor.grocy_meal_plan_snacks_time` → `unknown`

A newly-created Grocy meal-plan section is detected during the next poll and a new sensor is added automatically.

## Installation

Copy:

`custom_components/grocy_meal_sections`

to:

`/config/custom_components/grocy_meal_sections`

Then restart Home Assistant.

## Setup

1. Go to **Settings → Devices & services → Add integration**.
2. Search for **Grocy Meal Sections**.
3. Use:
   - Grocy base URL: `http://a0d7b954-grocy`
   - Grocy API key: your Grocy API key
   - Polling interval: `300` seconds (or your preferred interval)
4. Submit. The integration tests the Grocy API before saving.

## Behavior

- One API call is shared by all section sensors through a `DataUpdateCoordinator`.
- Sections with `name: null` are ignored (including Grocy's pseudo-section `id: -1`).
- Sections with `time_info: null` are created and report `unknown`.
- New Grocy sections are added dynamically after a coordinator refresh.
- If a section is removed from Grocy, its existing entity becomes unavailable rather than being silently deleted from Home Assistant.
- A rejected API key triggers Home Assistant's reauthentication flow.
- Connection URL, API key, and poll interval can be changed through **Reconfigure**.

## HACS / Marketplace

Add this repository as a custom integration repository using `https://github.com/bronzedragon/ha-grocy-meal-sections`. Restart Home Assistant after installation. Catalog inclusion is not yet requested.

## Development

See [ROADMAP.md](ROADMAP.md) and [CHANGELOG.md](CHANGELOG.md).

The test suite uses Python 3.14 and the pinned Home Assistant test dependencies:

```bash
python -m pip install -r requirements-test.txt
python -m pytest -v
```

Validation workflows: [Hassfest](https://github.com/bronzedragon/ha-grocy-meal-sections/actions/workflows/hassfest.yaml), [HACS](https://github.com/bronzedragon/ha-grocy-meal-sections/actions/workflows/hacs.yaml), [Tests](https://github.com/bronzedragon/ha-grocy-meal-sections/actions/workflows/tests.yaml).

The integration includes local brand images for Home Assistant 2026.3 and newer. Older versions of Home Assistant and some HACS frontend versions may display a placeholder.

## Version

0.1.2
