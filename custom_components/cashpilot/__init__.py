"""CashPilot integration for Home Assistant."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import CashPilotAuthError, CashPilotClient, CashPilotError
from .const import (
    CONF_API_KEY,
    CONF_PASSWORD,
    CONF_READ_ONLY,
    CONF_URL,
    CONF_USERNAME,
    DOMAIN,
)
from .coordinator import CashPilotCoordinator

_LOGGER = logging.getLogger(__name__)

READ_ONLY_PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.SENSOR,
]

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.SENSOR,
    Platform.SWITCH,
]


def _entry_platforms(entry: ConfigEntry) -> list[Platform]:
    """Return the platforms to register for a config entry."""
    api_key = entry.data.get(CONF_API_KEY) if isinstance(entry.data, dict) else None
    if isinstance(api_key, str) and api_key:
        # Default to read-only when CONF_READ_ONLY is omitted on an API-key entry.
        if entry.data.get(CONF_READ_ONLY, True):
            return READ_ONLY_PLATFORMS
    return PLATFORMS


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up CashPilot from a config entry."""
    # Entries made before the CashPilotClub rename carry the old generated
    # title. Rename only that exact title, so a title the user chose stays.
    url = entry.data[CONF_URL]
    if entry.title == f"CashPilot ({url})":
        hass.config_entries.async_update_entry(entry, title=f"CashPilotClub ({url})")

    session = async_get_clientsession(hass)
    api_key = entry.data.get(CONF_API_KEY, "")
    if api_key:
        client = CashPilotClient(
            session=session,
            base_url=url,
            api_key=api_key,
        )
    else:
        client = CashPilotClient(
            session=session,
            base_url=url,
            username=entry.data[CONF_USERNAME],
            password=entry.data[CONF_PASSWORD],
        )

    # Authenticate before first data fetch. A rejected credential starts the
    # reauth flow; anything else (unreachable, server error) is retried.
    try:
        if api_key:
            await client.async_get_earnings_summary()
        else:
            await client.async_login()
    except CashPilotAuthError as err:
        raise ConfigEntryAuthFailed(str(err)) from err
    except (CashPilotError, TimeoutError) as err:
        raise ConfigEntryNotReady(str(err)) from err

    coordinator = CashPilotCoordinator(hass, client)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, _entry_platforms(entry))
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: ConfigEntry
) -> bool:
    """Unload a CashPilot config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(
        entry, _entry_platforms(entry)
    )
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
