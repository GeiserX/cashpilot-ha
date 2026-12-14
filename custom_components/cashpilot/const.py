"""Constants for the CashPilot integration."""

from typing import Final

DOMAIN: Final = "cashpilot"
MANUFACTURER: Final = "CashPilotClub"

CONF_URL: Final = "url"
CONF_API_KEY: Final = "api_key"
CONF_READ_ONLY: Final = "read_only"
CONF_USERNAME: Final = "username"
CONF_PASSWORD: Final = "password"

# Derived from Home Assistant Supervisor's add-on hostname algorithm:
# - supervisor/store/validate.py: validate_repository (strips whitespace)
# - supervisor/store/utils.py: get_hash_from_repository (sha1(name.lower())[:8])
# - supervisor/apps/model.py: AppModel.hostname (slug.replace("_", "-"))
ADDON_REPO_URL: Final = "https://github.com/GeiserX/cashpilotclub-ha-addons"
ADDON_SLUG: Final = "cashpilotclub"
DEFAULT_URL: Final = "http://3d49c7be-cashpilotclub:8080"
DEFAULT_SCAN_INTERVAL: Final = 300  # 5 minutes

DATA_SUMMARY: Final = "summary"
DATA_BREAKDOWN: Final = "breakdown"
DATA_SERVICES: Final = "services"
DATA_HEALTH: Final = "health"
DATA_FLEET: Final = "fleet"
