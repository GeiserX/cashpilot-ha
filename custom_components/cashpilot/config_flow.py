"""Config flow for the CashPilot integration."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import (
    CashPilotAuthError,
    CashPilotClient,
    CashPilotConnectionError,
    CashPilotPermissionError,
)
from .const import (
    CONF_API_KEY,
    CONF_PASSWORD,
    CONF_READ_ONLY,
    CONF_URL,
    CONF_USERNAME,
    DEFAULT_URL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL, default=DEFAULT_URL): str,
        vol.Optional(CONF_API_KEY, default=""): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        ),
        vol.Optional(CONF_READ_ONLY, default=True): bool,
        vol.Optional(CONF_USERNAME, default=""): str,
        vol.Optional(CONF_PASSWORD, default=""): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        ),
    }
)


def _missing_credential_errors(
    api_key: str, username: str, password: str, *, api_key_only: bool = False
) -> dict[str, str]:
    """Name the empty credential field before anything is sent to the server."""
    if api_key:
        return {}
    if api_key_only:
        return {CONF_API_KEY: "missing_api_key"}
    if username and not password:
        return {CONF_PASSWORD: "missing_password"}
    if password and not username:
        return {CONF_USERNAME: "missing_username"}
    if not username:
        return {CONF_API_KEY: "missing_credentials"}
    return {}


class CashPilotConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for CashPilot."""

    VERSION = 1
    _reauth_entry = None

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            url = user_input[CONF_URL].rstrip("/")
            api_key = (user_input.get(CONF_API_KEY) or "").strip()
            read_only = bool(user_input.get(CONF_READ_ONLY, True))
            username = (user_input.get(CONF_USERNAME) or "").strip()
            password = user_input.get(CONF_PASSWORD) or ""

            errors = _missing_credential_errors(api_key, username, password)
            if not errors:
                # Use the URL as unique ID to prevent duplicate entries
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()

                # Validate the connection and permissions
                try:
                    async with aiohttp.ClientSession() as session:
                        if api_key:
                            client = CashPilotClient(session, url, api_key=api_key)
                            await client.async_get_earnings_summary()
                            probed_read_only = await client.async_probe_read_only()
                            read_only = read_only or probed_read_only
                        else:
                            client = CashPilotClient(session, url, username, password)
                            await client.async_login()
                            await client.async_get_earnings_summary()
                except CashPilotConnectionError:
                    errors["base"] = "cannot_connect"
                except CashPilotPermissionError:
                    errors["base"] = (
                        "invalid_api_key" if api_key else "insufficient_permissions"
                    )
                except CashPilotAuthError:
                    errors["base"] = "invalid_api_key" if api_key else "invalid_auth"
                except Exception:
                    _LOGGER.exception("Unexpected error during config flow")
                    errors["base"] = "unknown"
                else:
                    if api_key:
                        entry_data: dict[str, Any] = {
                            CONF_URL: url,
                            CONF_API_KEY: api_key,
                            CONF_READ_ONLY: read_only,
                        }
                    else:
                        entry_data = {
                            CONF_URL: url,
                            CONF_USERNAME: username,
                            CONF_PASSWORD: password,
                        }
                    return self.async_create_entry(
                        title=f"CashPilotClub ({url})",
                        data=entry_data,
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA, user_input
            ),
            errors=errors,
        )

    async def async_step_reauth(
        self,
        entry_data: dict[str, Any],
    ) -> ConfigFlowResult:
        """Handle reauthorization."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle reauth confirmation."""
        errors: dict[str, str] = {}
        uses_api_key = bool(self._reauth_entry.data.get(CONF_API_KEY))

        if user_input is not None:
            url = self._reauth_entry.data[CONF_URL]
            api_key = (user_input.get(CONF_API_KEY) or "").strip()
            read_only = bool(
                user_input.get(
                    CONF_READ_ONLY, self._reauth_entry.data.get(CONF_READ_ONLY, True)
                )
            )
            username = (user_input.get(CONF_USERNAME) or "").strip()
            password = user_input.get(CONF_PASSWORD) or ""

            errors = _missing_credential_errors(
                api_key, username, password, api_key_only=uses_api_key
            )
            if not errors:
                try:
                    async with aiohttp.ClientSession() as session:
                        if api_key:
                            client = CashPilotClient(session, url, api_key=api_key)
                            await client.async_get_earnings_summary()
                            probed_read_only = await client.async_probe_read_only()
                            read_only = read_only or probed_read_only
                        else:
                            client = CashPilotClient(session, url, username, password)
                            await client.async_login()
                            await client.async_get_earnings_summary()
                except CashPilotConnectionError:
                    errors["base"] = "cannot_connect"
                except CashPilotPermissionError:
                    errors["base"] = (
                        "invalid_api_key" if api_key else "insufficient_permissions"
                    )
                except CashPilotAuthError:
                    errors["base"] = "invalid_api_key" if api_key else "invalid_auth"
                except Exception:
                    _LOGGER.exception("Unexpected error during reauth")
                    errors["base"] = "unknown"
                else:
                    if api_key:
                        new_data: dict[str, Any] = {
                            CONF_URL: url,
                            CONF_API_KEY: api_key,
                            CONF_READ_ONLY: read_only,
                        }
                    else:
                        new_data = {
                            CONF_URL: url,
                            CONF_USERNAME: username,
                            CONF_PASSWORD: password,
                        }
                    self.hass.config_entries.async_update_entry(
                        self._reauth_entry,
                        data=new_data,
                    )
                    await self.hass.config_entries.async_reload(
                        self._reauth_entry.entry_id
                    )
                    return self.async_abort(reason="reauth_successful")

        if uses_api_key:
            schema = vol.Schema(
                {
                    vol.Required(CONF_API_KEY): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    ),
                    vol.Optional(
                        CONF_READ_ONLY,
                        default=bool(self._reauth_entry.data.get(CONF_READ_ONLY, True)),
                    ): bool,
                }
            )
        else:
            schema = vol.Schema(
                {
                    vol.Optional(CONF_API_KEY, default=""): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    ),
                    vol.Optional(CONF_READ_ONLY, default=True): bool,
                    vol.Optional(CONF_USERNAME, default=""): str,
                    vol.Optional(CONF_PASSWORD, default=""): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    ),
                }
            )

        if user_input is not None:
            schema = self.add_suggested_values_to_schema(schema, user_input)

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=schema,
            errors=errors,
        )
