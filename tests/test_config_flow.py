"""Tests for the CashPilot config flow."""

from __future__ import annotations

import hashlib
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
import pytest

from custom_components.cashpilot.api import (
    CashPilotAuthError,
    CashPilotClient,
    CashPilotConnectionError,
    CashPilotError,
    CashPilotPermissionError,
)
from custom_components.cashpilot.config_flow import CashPilotConfigFlow
from custom_components.cashpilot.const import (
    ADDON_REPO_URL,
    ADDON_SLUG,
    CONF_API_KEY,
    CONF_PASSWORD,
    CONF_READ_ONLY,
    CONF_URL,
    CONF_USERNAME,
    DEFAULT_URL,
    DOMAIN,
)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------


def test_domain_constant():
    assert DOMAIN == "cashpilot"


def test_default_url_matches_supervisor_algorithm():
    """DEFAULT_URL matches HA Supervisor's add-on hostname derivation."""
    # home-assistant/supervisor:
    # - supervisor/store/validate.py: validate_repository (strip)
    # - supervisor/store/utils.py: get_hash_from_repository (sha1(name.lower())[:8])
    # - supervisor/apps/model.py: AppModel.hostname (slug.replace("_", "-"))
    repo_hash = hashlib.sha1(ADDON_REPO_URL.strip().lower().encode()).hexdigest()[:8]
    hostname = f"{repo_hash}_{ADDON_SLUG}".replace("_", "-")
    assert hostname == "3d49c7be-cashpilotclub"
    assert DEFAULT_URL == f"http://{hostname}:8080"
    assert DEFAULT_URL == "http://3d49c7be-cashpilotclub:8080"


def test_conf_keys():
    assert CONF_URL == "url"
    assert CONF_API_KEY == "api_key"
    assert CONF_READ_ONLY == "read_only"
    assert CONF_USERNAME == "username"
    assert CONF_PASSWORD == "password"


def test_exception_hierarchy():
    assert issubclass(CashPilotConnectionError, CashPilotError)
    assert issubclass(CashPilotAuthError, CashPilotError)


def test_flow_version():
    """Config flow version is 1."""
    assert CashPilotConfigFlow.VERSION == 1


# ---------------------------------------------------------------------------
# async_step_user
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_step_user_no_input_shows_form():
    """First call with no input shows the form."""
    flow = CashPilotConfigFlow()
    result = await flow.async_step_user(user_input=None)
    assert result["type"] == "form"
    assert result["step_id"] == "user"
    assert result["errors"] == {}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (CashPilotAuthError(), "invalid_api_key"),
        (CashPilotConnectionError(), "cannot_connect"),
    ],
    ids=["invalid_api_key", "cannot_connect"],
)
async def test_step_user_keeps_input_on_error(error, expected):
    """Retries keep the submitted values without changing another flow's form."""
    user_input = {
        CONF_URL: "http://cashpilot:8081/",
        CONF_API_KEY: "test-key",
        CONF_READ_ONLY: False,
    }
    with patch.object(CashPilotClient, "async_get_earnings_summary", side_effect=error):
        result = await CashPilotConfigFlow().async_step_user(user_input)

    assert result["errors"] == {"base": expected}
    suggestions = {
        marker.schema: marker.description["suggested_value"]
        for marker in result["data_schema"].schema
        if marker.description
    }
    assert suggestions == user_input

    fresh = await CashPilotConfigFlow().async_step_user()
    assert all(not marker.description for marker in fresh["data_schema"].schema)


@pytest.mark.asyncio
async def test_step_user_masks_api_key():
    """The API key and legacy password both use password inputs on the initial form."""
    result = await CashPilotConfigFlow().async_step_user()
    assert result["data_schema"].schema[CONF_API_KEY].config["type"] == "password"
    assert result["data_schema"].schema[CONF_PASSWORD].config["type"] == "password"


@pytest.mark.asyncio
async def test_step_user_success():
    """Successful validation creates an entry."""
    flow = CashPilotConfigFlow()

    user_input = {
        CONF_URL: "http://cashpilot:8080/",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={"total": 1})
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "create_entry"
    assert result["title"] == "CashPilotClub (http://cashpilot:8080)"
    assert result["data"][CONF_URL] == "http://cashpilot:8080"
    assert result["data"][CONF_USERNAME] == "admin"
    assert result["data"][CONF_PASSWORD] == "secret"


@pytest.mark.asyncio
async def test_step_user_connection_error():
    """Connection error shows cannot_connect."""
    flow = CashPilotConfigFlow()

    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock(
                side_effect=CashPilotConnectionError("unreachable")
            )
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "form"
    assert result["errors"]["base"] == "cannot_connect"


@pytest.mark.asyncio
async def test_step_user_auth_error():
    """Auth error shows invalid_auth."""
    flow = CashPilotConfigFlow()

    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "wrong",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock(
                side_effect=CashPilotAuthError("bad creds")
            )
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "form"
    assert result["errors"]["base"] == "invalid_auth"


@pytest.mark.asyncio
async def test_step_user_unknown_error():
    """Unexpected exception shows unknown error."""
    flow = CashPilotConfigFlow()

    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock(side_effect=RuntimeError("boom"))
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "form"
    assert result["errors"]["base"] == "unknown"


@pytest.mark.asyncio
async def test_step_user_strips_trailing_slash():
    """URL trailing slash is stripped before creating entry."""
    flow = CashPilotConfigFlow()

    user_input = {
        CONF_URL: "http://cashpilot:8080///",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={})
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "create_entry"
    # Only one trailing slash is stripped by rstrip("/")
    assert "/" not in result["data"][CONF_URL][-1:]


@pytest.mark.asyncio
async def test_step_user_auth_error_on_summary():
    """Auth error during summary fetch shows invalid_auth."""
    flow = CashPilotConfigFlow()

    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "admin",
        CONF_PASSWORD: "secret",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(
                side_effect=CashPilotAuthError("expired")
            )
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "form"
    assert result["errors"]["base"] == "invalid_auth"


# ---------------------------------------------------------------------------
# async_step_user: insufficient permissions
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_step_user_permission_error():
    """Permission error during summary fetch shows insufficient_permissions."""
    flow = CashPilotConfigFlow()

    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_USERNAME: "viewer",
        CONF_PASSWORD: "secret",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(
                side_effect=CashPilotPermissionError("forbidden")
            )
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "form"
    assert result["errors"]["base"] == "insufficient_permissions"


# ---------------------------------------------------------------------------
# async_step_reauth
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_step_reauth_shows_confirm_form():
    """Reauth step shows the reauth_confirm form."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"}
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry

    result = await flow.async_step_reauth(entry_data={})
    assert result["type"] == "form"
    assert result["step_id"] == "reauth_confirm"


@pytest.mark.asyncio
async def test_step_reauth_confirm_success():
    """Successful reauth updates entry and aborts with reauth_successful."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"}
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry
    flow.hass.config_entries.async_reload = AsyncMock()

    # First call sets up reauth entry
    await flow.async_step_reauth(entry_data={})

    user_input = {CONF_USERNAME: "admin", CONF_PASSWORD: "newpass"}

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={})
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(user_input=user_input)

    assert result["type"] == "abort"
    assert result["reason"] == "reauth_successful"
    flow.hass.config_entries.async_update_entry.assert_called_once()
    flow.hass.config_entries.async_reload.assert_called_once_with("test_entry")


@pytest.mark.asyncio
async def test_step_reauth_confirm_auth_error():
    """Auth error during reauth shows invalid_auth."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"}
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry

    await flow.async_step_reauth(entry_data={})

    user_input = {CONF_USERNAME: "admin", CONF_PASSWORD: "wrong"}

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock(
                side_effect=CashPilotAuthError("bad creds")
            )
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(user_input=user_input)

    assert result["type"] == "form"
    assert result["step_id"] == "reauth_confirm"
    assert result["errors"]["base"] == "invalid_auth"


@pytest.mark.asyncio
async def test_step_reauth_confirm_connection_error():
    """Connection error during reauth shows cannot_connect."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"}
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry

    await flow.async_step_reauth(entry_data={})

    user_input = {CONF_USERNAME: "admin", CONF_PASSWORD: "secret"}

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock(
                side_effect=CashPilotConnectionError("unreachable")
            )
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(user_input=user_input)

    assert result["type"] == "form"
    assert result["step_id"] == "reauth_confirm"
    assert result["errors"]["base"] == "cannot_connect"


@pytest.mark.asyncio
async def test_step_reauth_confirm_permission_error():
    """Permission error during reauth shows insufficient_permissions."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"}
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry

    await flow.async_step_reauth(entry_data={})

    user_input = {CONF_USERNAME: "viewer", CONF_PASSWORD: "secret"}

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(
                side_effect=CashPilotPermissionError("forbidden")
            )
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(user_input=user_input)

    assert result["type"] == "form"
    assert result["step_id"] == "reauth_confirm"
    assert result["errors"]["base"] == "insufficient_permissions"


@pytest.mark.asyncio
async def test_step_reauth_confirm_no_input_shows_form():
    """Reauth confirm with no input shows form."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"}
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry

    await flow.async_step_reauth(entry_data={})
    result = await flow.async_step_reauth_confirm(user_input=None)

    assert result["type"] == "form"
    assert result["step_id"] == "reauth_confirm"
    assert result["errors"] == {}


# ---------------------------------------------------------------------------
# Bearer API key config flow (CAPTCHA-safe, default path)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_step_user_api_key_readonly_skips_login():
    """Read-only API key validates via summary without calling /login."""
    flow = CashPilotConfigFlow()
    user_input = {
        CONF_URL: "http://cashpilot:8080/",
        CONF_API_KEY: "ro-bearer-token",
        CONF_READ_ONLY: True,
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={"total": 1})
            mock_client.async_probe_read_only = AsyncMock(return_value=True)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "create_entry"
    assert result["data"] == {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "ro-bearer-token",
        CONF_READ_ONLY: True,
    }
    assert result["data"][CONF_READ_ONLY] is True
    mock_client.async_login.assert_not_awaited()
    mock_client.async_get_earnings_summary.assert_awaited_once()


@pytest.mark.asyncio
async def test_step_user_api_key_admin_sets_read_only_false():
    """Admin API key sets read_only=False."""
    flow = CashPilotConfigFlow()
    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "admin-bearer-token",
        CONF_READ_ONLY: False,
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={"total": 1})
            mock_client.async_probe_read_only = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "create_entry"
    assert result["data"][CONF_READ_ONLY] is False
    mock_client.async_probe_read_only.assert_awaited_once()


@pytest.mark.asyncio
async def test_step_user_api_key_probe_forces_read_only_even_when_unchecked():
    """If the user unchecks read-only but GET /api/mode probe reports read-only, store read_only=True."""
    flow = CashPilotConfigFlow()
    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "ro-token-disguised-as-admin",
        CONF_READ_ONLY: False,
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={"total": 1})
            mock_client.async_probe_read_only = AsyncMock(return_value=True)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "create_entry"
    assert result["data"][CONF_READ_ONLY] is True
    mock_client.async_probe_read_only.assert_awaited_once()


def test_step_user_schema_defaults_read_only_true():
    """The user form schema defaults CONF_READ_ONLY to True (fail-closed)."""
    from custom_components.cashpilot.config_flow import STEP_USER_DATA_SCHEMA

    parsed = STEP_USER_DATA_SCHEMA({CONF_URL: "http://cashpilot:8080"})
    assert parsed[CONF_READ_ONLY] is True


@pytest.mark.asyncio
async def test_step_user_omitted_read_only_defaults_true_and_strips_api_key():
    """Omitting CONF_READ_ONLY in user_input defaults to True, and API key whitespace is stripped."""
    flow = CashPilotConfigFlow()
    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "  trimmed-key  ",
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={"total": 1})
            mock_client.async_probe_read_only = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "create_entry"
    assert result["data"][CONF_API_KEY] == "trimmed-key"
    assert result["data"][CONF_READ_ONLY] is True
    mock_client_cls.assert_called_once_with(mock_session, "http://cashpilot:8080", api_key="trimmed-key")


@pytest.mark.asyncio
async def test_step_reauth_omitted_read_only_defaults_true_and_strips_api_key():
    """Reauth without CONF_READ_ONLY in entry or input fails closed to True and strips api_key."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "old-key",
    }
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry
    flow.hass.config_entries.async_reload = AsyncMock()

    await flow.async_step_reauth(entry_data={})

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={})
            mock_client.async_probe_read_only = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(
                user_input={CONF_API_KEY: "  new-trimmed-key  "}
            )

    assert result["type"] == "abort"
    assert result["reason"] == "reauth_successful"
    mock_client_cls.assert_called_once_with(mock_session, "http://cashpilot:8080", api_key="new-trimmed-key")
    updated = flow.hass.config_entries.async_update_entry.call_args.kwargs["data"]
    assert updated[CONF_API_KEY] == "new-trimmed-key"
    assert updated[CONF_READ_ONLY] is True


def _suggested(result):
    return {
        marker.schema: marker.description["suggested_value"]
        for marker in result["data_schema"].schema
        if marker.description
    }


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("credentials", "expected"),
    [
        ({CONF_API_KEY: "", CONF_USERNAME: "", CONF_PASSWORD: ""}, {CONF_API_KEY: "missing_credentials"}),
        ({CONF_API_KEY: "  ", CONF_USERNAME: "admin", CONF_PASSWORD: ""}, {CONF_PASSWORD: "missing_password"}),
        ({CONF_API_KEY: "", CONF_USERNAME: " ", CONF_PASSWORD: "secret"}, {CONF_USERNAME: "missing_username"}),
        ({}, {CONF_API_KEY: "missing_credentials"}),
    ],
    ids=["all_blank", "password_blank", "username_blank", "fields_omitted"],
)
async def test_step_user_missing_credentials_names_the_field(credentials, expected):
    """Blank credentials name the missing field, keep the input and never call the server."""
    user_input = {CONF_URL: "http://cashpilot:8080", **credentials}
    with patch(
        "custom_components.cashpilot.config_flow.aiohttp.ClientSession",
        side_effect=AssertionError("server must not be called"),
    ):
        result = await CashPilotConfigFlow().async_step_user(user_input=user_input)

    assert result["type"] == "form"
    assert result["step_id"] == "user"
    assert result["errors"] == expected
    assert _suggested(result) == user_input


def _reauth_flow(entry_data):
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}
    mock_entry = MagicMock()
    mock_entry.data = entry_data
    mock_entry.entry_id = "test_entry"
    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry
    return flow


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("entry_data", "user_input", "expected"),
    [
        (
            {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"},
            {CONF_API_KEY: "", CONF_USERNAME: "", CONF_PASSWORD: ""},
            {CONF_API_KEY: "missing_credentials"},
        ),
        (
            {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"},
            {CONF_API_KEY: "", CONF_USERNAME: "admin", CONF_PASSWORD: ""},
            {CONF_PASSWORD: "missing_password"},
        ),
        (
            {CONF_URL: "http://cashpilot:8080", CONF_API_KEY: "old-key", CONF_READ_ONLY: True},
            {CONF_API_KEY: " ", CONF_READ_ONLY: True},
            {CONF_API_KEY: "missing_api_key"},
        ),
    ],
    ids=["legacy_all_blank", "legacy_password_blank", "api_key_entry_blank_key"],
)
async def test_step_reauth_confirm_missing_credentials_names_the_field(entry_data, user_input, expected):
    """Blank re-authentication credentials name the missing field without calling the server."""
    flow = _reauth_flow(entry_data)
    await flow.async_step_reauth(entry_data={})
    with patch(
        "custom_components.cashpilot.config_flow.aiohttp.ClientSession",
        side_effect=AssertionError("server must not be called"),
    ):
        result = await flow.async_step_reauth_confirm(user_input=user_input)

    assert result["type"] == "form"
    assert result["step_id"] == "reauth_confirm"
    assert result["errors"] == expected
    assert _suggested(result) == user_input
    flow.hass.config_entries.async_update_entry.assert_not_called()


@pytest.mark.asyncio
async def test_step_reauth_confirm_api_key_success():
    """Reauth for an API-key entry validates and updates api_key without /login."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "old-key",
        CONF_READ_ONLY: True,
    }
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry
    flow.hass.config_entries.async_reload = AsyncMock()

    await flow.async_step_reauth(entry_data={})

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_login = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={})
            mock_client.async_probe_read_only = AsyncMock(return_value=True)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(
                user_input={CONF_API_KEY: "new-key", CONF_READ_ONLY: True}
            )

    assert result["type"] == "abort"
    assert result["reason"] == "reauth_successful"
    mock_client.async_login.assert_not_awaited()
    mock_client.async_probe_read_only.assert_awaited_once()
    flow.hass.config_entries.async_update_entry.assert_called_once()
    updated = flow.hass.config_entries.async_update_entry.call_args.kwargs["data"]
    assert updated[CONF_READ_ONLY] is True


@pytest.mark.asyncio
async def test_step_reauth_confirm_probe_forces_read_only_when_unchecked():
    """Reauth with read-only unticked still stores read_only=True when GET /api/mode probe reports read-only."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "old-admin-key",
        CONF_READ_ONLY: False,
    }
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry
    flow.hass.config_entries.async_reload = AsyncMock()

    await flow.async_step_reauth(entry_data={})

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={})
            mock_client.async_probe_read_only = AsyncMock(return_value=True)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(
                user_input={CONF_API_KEY: "ro-key", CONF_READ_ONLY: False}
            )

    assert result["type"] == "abort"
    assert result["reason"] == "reauth_successful"
    mock_client.async_probe_read_only.assert_awaited_once()
    updated = flow.hass.config_entries.async_update_entry.call_args.kwargs["data"]
    assert updated[CONF_READ_ONLY] is True


@pytest.mark.asyncio
async def test_step_reauth_confirm_admin_when_unchecked_and_probe_is_admin():
    """Reauth with read-only unticked stores read_only=False when GET /api/mode probe proves admin."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "old-ro-key",
        CONF_READ_ONLY: True,
    }
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry
    flow.hass.config_entries.async_reload = AsyncMock()

    await flow.async_step_reauth(entry_data={})

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(return_value={})
            mock_client.async_probe_read_only = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(
                user_input={CONF_API_KEY: "admin-key", CONF_READ_ONLY: False}
            )

    assert result["type"] == "abort"
    assert result["reason"] == "reauth_successful"
    mock_client.async_probe_read_only.assert_awaited_once()
    updated = flow.hass.config_entries.async_update_entry.call_args.kwargs["data"]
    assert updated[CONF_READ_ONLY] is False


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "exc",
    [CashPilotAuthError("401"), CashPilotPermissionError("403")],
)
async def test_step_user_api_key_auth_or_permission_error_shows_invalid_api_key(exc):
    """401 or 403 on an API-key entry shows invalid_api_key, not invalid username/password."""
    flow = CashPilotConfigFlow()
    user_input = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "bad-or-fleet-key",
        CONF_READ_ONLY: True,
    }

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(side_effect=exc)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_user(user_input=user_input)

    assert result["type"] == "form"
    assert result["errors"]["base"] == "invalid_api_key"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "exc",
    [CashPilotAuthError("401"), CashPilotPermissionError("403")],
)
async def test_step_reauth_confirm_api_key_auth_or_permission_error_shows_invalid_api_key(exc):
    """401 or 403 during API-key reauth shows invalid_api_key, not invalid username/password."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}

    mock_entry = MagicMock()
    mock_entry.data = {
        CONF_URL: "http://cashpilot:8080",
        CONF_API_KEY: "old-key",
        CONF_READ_ONLY: True,
    }
    mock_entry.entry_id = "test_entry"

    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry

    await flow.async_step_reauth(entry_data={})

    with patch("custom_components.cashpilot.config_flow.aiohttp.ClientSession") as mock_session_cls:
        mock_session = AsyncMock()
        mock_session_cls.return_value.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        with patch("custom_components.cashpilot.config_flow.CashPilotClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.async_get_earnings_summary = AsyncMock(side_effect=exc)
            mock_client_cls.return_value = mock_client

            result = await flow.async_step_reauth_confirm(
                user_input={CONF_API_KEY: "bad-or-fleet-key", CONF_READ_ONLY: True}
            )

    assert result["type"] == "form"
    assert result["errors"]["base"] == "invalid_api_key"


def test_strings_and_translations_define_invalid_api_key():
    """Both strings.json and translations/en.json define the invalid_api_key error."""
    import json
    from pathlib import Path

    base = Path(__file__).resolve().parents[1] / "custom_components" / "cashpilot"
    for rel in ("strings.json", "translations/en.json"):
        data = json.loads((base / rel).read_text(encoding="utf-8"))
        msg = data["config"]["error"]["invalid_api_key"]
        assert "API key" in msg


def test_strings_and_translations_define_missing_credential_errors():
    """The field-level missing-credential errors have the same text in both files."""
    import json
    from pathlib import Path

    base = Path(__file__).resolve().parents[1] / "custom_components" / "cashpilot"
    expected = {
        "missing_credentials": "API key",
        "missing_api_key": "API key",
        "missing_username": "username",
        "missing_password": "password",
    }
    errors = [
        json.loads((base / rel).read_text(encoding="utf-8"))["config"]["error"]
        for rel in ("strings.json", "translations/en.json")
    ]
    for key, word in expected.items():
        assert word in errors[0][key]
        assert errors[0][key] == errors[1][key]
        assert errors[0][key] != errors[0]["invalid_auth"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "entry_data",
    [
        {CONF_URL: "http://cashpilot:8080", CONF_API_KEY: "old-key", CONF_READ_ONLY: True},
        {CONF_URL: "http://cashpilot:8080", CONF_USERNAME: "admin", CONF_PASSWORD: "old"},
    ],
    ids=["api_key_entry", "legacy_entry"],
)
async def test_step_reauth_confirm_masks_api_key(entry_data):
    """The re-authenticate form masks the API key, like the setup form."""
    flow = CashPilotConfigFlow()
    flow.context = {"entry_id": "test_entry"}
    mock_entry = MagicMock()
    mock_entry.data = entry_data
    mock_entry.entry_id = "test_entry"
    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = mock_entry

    result = await flow.async_step_reauth(entry_data={})
    selector = result["data_schema"].schema[CONF_API_KEY]
    assert selector.config["type"] == "password"
    if CONF_PASSWORD in result["data_schema"].schema:
        assert result["data_schema"].schema[CONF_PASSWORD].config["type"] == "password"
