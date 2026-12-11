"""CashPilot integration for Home Assistant."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import CashPilotAuthError, CashPilotClient, CashPilotError
from .const import CONF_PASSWORD, CONF_URL, CONF_USERNAME, DOMAIN
from .coordinator import CashPilotCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.SENSOR,
    Platform.SWITCH,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up CashPilot from a config entry."""
    # Entries made before the CashPilotClub rename carry the old generated
    # title. Rename only that exact title, so a title the user chose stays.
    url = entry.data[CONF_URL]
    if entry.title == f"CashPilot ({url})":
        hass.config_entries.async_update_entry(entry, title=f"CashPilotClub ({url})")

    session = async_get_clientsession(hass)
    client = CashPilotClient(
        session=session,
        base_url=entry.data[CONF_URL],
        username=entry.data[CONF_USERNAME],
        password=entry.data[CONF_PASSWORD],
    )

    # Authenticate before first data fetch. A rejected login starts the
    # reauth flow; anything else (unreachable, server error) is retried.
    try:
        await client.async_login()
    except CashPilotAuthError as err:
        raise ConfigEntryAuthFailed(str(err)) from err
    except (CashPilotError, TimeoutError) as err:
        raise ConfigEntryNotReady(str(err)) from err

    coordinator = CashPilotCoordinator(hass, client)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: ConfigEntry
) -> bool:
    """Unload a CashPilot config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(
        entry, PLATFORMS
    )
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
