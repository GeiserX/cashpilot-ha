"""Tests for the CashPilot integration __init__.py."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.cashpilot import (
    PLATFORMS,
    READ_ONLY_PLATFORMS,
    async_setup_entry,
    async_unload_entry,
)
from custom_components.cashpilot.const import (
    CONF_API_KEY,
    CONF_PASSWORD,
    CONF_READ_ONLY,
    CONF_URL,
    CONF_USERNAME,
    DOMAIN,
)


# ---------------------------------------------------------------------------
# PLATFORMS
# ---------------------------------------------------------------------------


def test_platforms_list():
    """All four platforms are registered."""
    assert "binary_sensor" in PLATFORMS
    assert "button" in PLATFORMS
    assert "sensor" in PLATFORMS
    assert "switch" in PLATFORMS
    assert len(PLATFORMS) == 4


# ---------------------------------------------------------------------------
# async_setup_entry
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_setup_entry_success():
    """Successful setup authenticates, refreshes, and forwards platforms."""
    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()

    entry = MagicMock()
    entry.entry_id = "test_id"
    entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }

    mock_client = AsyncMock()
    mock_coordinator = MagicMock()
    mock_coordinator.async_config_entry_first_refresh = AsyncMock()

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=mock_client,
    ) as client_cls, patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=mock_coordinator,
    ):
        result = await async_setup_entry(hass, entry)

    assert result is True
    mock_client.async_login.assert_awaited_once()
    mock_coordinator.async_config_entry_first_refresh.assert_awaited_once()
    assert DOMAIN in hass.data
    assert hass.data[DOMAIN]["test_id"] is mock_coordinator
    hass.config_entries.async_forward_entry_setups.assert_awaited_once_with(
        entry, PLATFORMS
    )


@pytest.mark.asyncio
async def test_setup_entry_stores_coordinator():
    """Coordinator is stored under hass.data[DOMAIN][entry_id]."""
    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()

    entry = MagicMock()
    entry.entry_id = "entry_abc"
    entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }

    mock_coordinator = MagicMock()
    mock_coordinator.async_config_entry_first_refresh = AsyncMock()

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=AsyncMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=mock_coordinator,
    ):
        await async_setup_entry(hass, entry)

    assert hass.data[DOMAIN]["entry_abc"] is mock_coordinator


# ---------------------------------------------------------------------------
# async_unload_entry
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_unload_entry_success():
    """Successful unload removes coordinator from hass.data."""
    hass = MagicMock()
    hass.data = {DOMAIN: {"test_id": MagicMock()}}
    hass.config_entries = MagicMock()
    hass.config_entries.async_unload_platforms = AsyncMock(return_value=True)

    entry = MagicMock()
    entry.entry_id = "test_id"

    result = await async_unload_entry(hass, entry)

    assert result is True
    assert "test_id" not in hass.data[DOMAIN]
    hass.config_entries.async_unload_platforms.assert_awaited_once_with(
        entry, PLATFORMS
    )


@pytest.mark.asyncio
async def test_unload_entry_failure():
    """Failed unload keeps coordinator in hass.data."""
    coordinator = MagicMock()
    hass = MagicMock()
    hass.data = {DOMAIN: {"test_id": coordinator}}
    hass.config_entries = MagicMock()
    hass.config_entries.async_unload_platforms = AsyncMock(return_value=False)

    entry = MagicMock()
    entry.entry_id = "test_id"

    result = await async_unload_entry(hass, entry)

    assert result is False
    assert hass.data[DOMAIN]["test_id"] is coordinator


# ---------------------------------------------------------------------------
# Entry title after the CashPilotClub rename
# ---------------------------------------------------------------------------


async def _setup_with_title(title: str) -> tuple[MagicMock, MagicMock]:
    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()
    entry = MagicMock()
    entry.entry_id = "test_id"
    entry.title = title
    entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }
    coordinator = MagicMock()
    coordinator.async_config_entry_first_refresh = AsyncMock()
    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=AsyncMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=coordinator,
    ):
        assert await async_setup_entry(hass, entry) is True
    return hass, entry


@pytest.mark.asyncio
async def test_setup_entry_renames_old_generated_title():
    """An entry titled the old generated way gets the CashPilotClub title."""
    hass, entry = await _setup_with_title("CashPilot (http://cashpilot:8080)")
    hass.config_entries.async_update_entry.assert_called_once_with(
        entry, title="CashPilotClub (http://cashpilot:8080)"
    )


@pytest.mark.asyncio
async def test_setup_entry_keeps_user_title():
    """A title the user chose is left alone."""
    hass, _ = await _setup_with_title("My earnings box")
    hass.config_entries.async_update_entry.assert_not_called()


# ---------------------------------------------------------------------------
# Initial login errors
# ---------------------------------------------------------------------------


async def _setup_with_login_error(err: Exception) -> None:
    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()
    entry = MagicMock()
    entry.entry_id = "test_id"
    entry.title = "CashPilotClub (http://cashpilot:8080)"
    entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }
    client = AsyncMock()
    client.async_login.side_effect = err
    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=client,
    ):
        await async_setup_entry(hass, entry)


@pytest.mark.asyncio
async def test_setup_entry_login_connection_error_not_ready():
    """An unreachable CashPilot at startup makes HA retry the entry later."""
    from homeassistant.exceptions import ConfigEntryNotReady

    from custom_components.cashpilot.api import CashPilotConnectionError

    with pytest.raises(ConfigEntryNotReady):
        await _setup_with_login_error(CashPilotConnectionError("down"))


@pytest.mark.asyncio
async def test_setup_entry_login_server_error_not_ready():
    """A server error on login (e.g. 500) is transient, not a bad login."""
    from homeassistant.exceptions import ConfigEntryNotReady

    from custom_components.cashpilot.api import CashPilotError

    with pytest.raises(ConfigEntryNotReady):
        await _setup_with_login_error(CashPilotError("Login failed with status 500"))


@pytest.mark.asyncio
async def test_setup_entry_login_invalid_auth_starts_reauth():
    """A rejected login at startup hands the entry to the reauth flow."""
    from homeassistant.exceptions import ConfigEntryAuthFailed

    from custom_components.cashpilot.api import CashPilotAuthError

    with pytest.raises(ConfigEntryAuthFailed):
        await _setup_with_login_error(CashPilotAuthError("bad"))


@pytest.mark.asyncio
async def test_setup_retries_login_timeout():
    from homeassistant.exceptions import ConfigEntryNotReady

    with pytest.raises(ConfigEntryNotReady):
        await _setup_with_login_error(TimeoutError())


@pytest.mark.asyncio
async def test_setup_entry_readonly_api_key_registers_only_read_platforms():
    """Read-only API key skips /login and registers only sensor & binary_sensor."""
    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()
    hass.config_entries.async_unload_platforms = AsyncMock(return_value=True)

    entry = MagicMock()
    entry.entry_id = "ro_entry"
    entry.title = "CashPilotClub (http://cashpilot:8080)"
    entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "ro-token",
        CONF_READ_ONLY: True,
    }

    mock_client = AsyncMock()
    mock_coordinator = MagicMock()
    mock_coordinator.async_config_entry_first_refresh = AsyncMock()

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=mock_client,
    ), patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=mock_coordinator,
    ):
        assert await async_setup_entry(hass, entry) is True

    mock_client.async_login.assert_not_awaited()
    mock_client.async_get_earnings_summary.assert_awaited_once()
    hass.config_entries.async_forward_entry_setups.assert_awaited_once_with(
        entry, READ_ONLY_PLATFORMS
    )
    assert "button" not in READ_ONLY_PLATFORMS
    assert "switch" not in READ_ONLY_PLATFORMS
    assert "sensor" in READ_ONLY_PLATFORMS
    assert "binary_sensor" in READ_ONLY_PLATFORMS

    assert await async_unload_entry(hass, entry) is True
    hass.config_entries.async_unload_platforms.assert_awaited_once_with(
        entry, READ_ONLY_PLATFORMS
    )


@pytest.mark.asyncio
async def test_setup_entry_admin_api_key_registers_all_platforms():
    """Admin API key skips /login and registers all four platforms."""
    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()

    entry = MagicMock()
    entry.entry_id = "admin_entry"
    entry.title = "CashPilotClub (http://cashpilot:8080)"
    entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "admin-token",
        CONF_READ_ONLY: False,
    }

    mock_client = AsyncMock()
    mock_coordinator = MagicMock()
    mock_coordinator.async_config_entry_first_refresh = AsyncMock()

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=mock_client,
    ), patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=mock_coordinator,
    ):
        assert await async_setup_entry(hass, entry) is True

    mock_client.async_login.assert_not_awaited()
    hass.config_entries.async_forward_entry_setups.assert_awaited_once_with(
        entry, PLATFORMS
    )


@pytest.mark.asyncio
async def test_setup_entry_mapping_proxy_type_readonly_registers_only_read_platforms():
    """Real HA ConfigEntry.data is a MappingProxyType; read-only entries must still get READ_ONLY_PLATFORMS."""
    from types import MappingProxyType

    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()

    entry = MagicMock()
    entry.entry_id = "mapping_proxy_ro"
    entry.title = "CashPilotClub (http://cashpilot:8080)"
    entry.data = MappingProxyType(
        {
            CONF_URL: "http://cashpilot:8080",
            CONF_API_KEY: "ro-token",
            CONF_READ_ONLY: True,
        }
    )

    mock_client = AsyncMock()
    mock_coordinator = MagicMock()
    mock_coordinator.async_config_entry_first_refresh = AsyncMock()

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=mock_client,
    ), patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=mock_coordinator,
    ):
        assert await async_setup_entry(hass, entry) is True

    hass.config_entries.async_forward_entry_setups.assert_awaited_once_with(
        entry, READ_ONLY_PLATFORMS
    )


@pytest.mark.asyncio
async def test_setup_entry_missing_read_only_key_fails_closed_to_read_only():
    """An API-key entry without CONF_READ_ONLY defaults to READ_ONLY_PLATFORMS (fail-closed)."""
    from types import MappingProxyType

    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()

    entry = MagicMock()
    entry.entry_id = "missing_ro_flag"
    entry.title = "CashPilotClub (http://cashpilot:8080)"
    entry.data = MappingProxyType(
        {
            CONF_URL: "http://cashpilot:8080",
            CONF_API_KEY: "some-token",
        }
    )

    mock_client = AsyncMock()
    mock_coordinator = MagicMock()
    mock_coordinator.async_config_entry_first_refresh = AsyncMock()

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=mock_client,
    ), patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=mock_coordinator,
    ):
        assert await async_setup_entry(hass, entry) is True

    hass.config_entries.async_forward_entry_setups.assert_awaited_once_with(
        entry, READ_ONLY_PLATFORMS
    )


@pytest.mark.asyncio
async def test_unload_entry_uses_stored_platforms_after_reauth_flips_read_only():
    """Unloading after reauth flips CONF_READ_ONLY unloads the originally set up platforms."""
    from types import MappingProxyType

    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()
    hass.config_entries.async_unload_platforms = AsyncMock(return_value=True)

    entry = MagicMock()
    entry.entry_id = "flip_entry"
    entry.title = "CashPilotClub (http://cashpilot:8080)"
    entry.data = MappingProxyType(
        {
            CONF_URL: "http://cashpilot:8080",
            CONF_API_KEY: "ro-token",
            CONF_READ_ONLY: True,
        }
    )

    mock_client = AsyncMock()
    mock_coordinator = MagicMock()
    mock_coordinator.async_config_entry_first_refresh = AsyncMock()

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=mock_client,
    ), patch(
        "custom_components.cashpilot.CashPilotCoordinator",
        return_value=mock_coordinator,
    ):
        assert await async_setup_entry(hass, entry) is True

    # Simulate reauth updating entry.data to admin before unload runs
    entry.data = MappingProxyType(
        {
            CONF_URL: "http://cashpilot:8080",
            CONF_API_KEY: "admin-token",
            CONF_READ_ONLY: False,
        }
    )

    assert await async_unload_entry(hass, entry) is True
    hass.config_entries.async_unload_platforms.assert_awaited_once_with(
        entry, READ_ONLY_PLATFORMS
    )


@pytest.mark.asyncio
async def test_setup_entry_api_key_403_raises_auth_failed():
    """A 403 (CashPilotPermissionError) at setup on an API-key entry triggers reauth."""
    from homeassistant.exceptions import ConfigEntryAuthFailed

    from custom_components.cashpilot.api import CashPilotPermissionError

    hass = MagicMock()
    hass.data = {}
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()

    entry = MagicMock()
    entry.entry_id = "forbidden_key"
    entry.title = "CashPilotClub (http://cashpilot:8080)"
    entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "fleet-or-revoked-key",
        CONF_READ_ONLY: True,
    }

    mock_client = AsyncMock()
    mock_client.async_get_earnings_summary.side_effect = CashPilotPermissionError(
        "Insufficient permissions"
    )

    with patch(
        "custom_components.cashpilot.async_get_clientsession",
        return_value=MagicMock(),
    ), patch(
        "custom_components.cashpilot.CashPilotClient",
        return_value=mock_client,
    ):
        with pytest.raises(ConfigEntryAuthFailed):
            await async_setup_entry(hass, entry)
