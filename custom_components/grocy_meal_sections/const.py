"""Constants for the Grocy Meal Sections integration."""

DOMAIN = "grocy_meal_sections"

CONF_BASE_URL = "base_url"
CONF_API_KEY = "api_key"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_BASE_URL = "http://a0d7b954-grocy"
DEFAULT_SCAN_INTERVAL = 300
MIN_SCAN_INTERVAL = 30
MAX_SCAN_INTERVAL = 86400

API_MEAL_PLAN_SECTIONS = "/api/objects/meal_plan_sections"
REQUEST_TIMEOUT = 10
