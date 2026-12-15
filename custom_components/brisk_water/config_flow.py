"""Config flow for Brisk Water integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import (
    BriskWaterApiClient,
    BriskWaterConnectionError,
    BriskWaterResponseError,
)
from .const import (
    CONF_DEVICE_MODEL,
    CONF_MAC_ADDRESS,
    DEFAULT_DEVICE_MODEL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_MAC_ADDRESS): str,
        vol.Optional(CONF_DEVICE_MODEL, default=DEFAULT_DEVICE_MODEL): str,
    }
)


def _normalize_unique_id(mac_address: str) -> str:
    """Return a canonical lowercase alphanumeric ID for uniqueness checks."""
    return "".join(ch for ch in mac_address.lower() if ch.isalnum())


class BriskWaterConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Brisk Water."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial configuration step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            mac_address = user_input[CONF_MAC_ADDRESS].strip()
            device_model = (
                user_input.get(CONF_DEVICE_MODEL) or DEFAULT_DEVICE_MODEL
            ).strip()

            normalized_id = _normalize_unique_id(mac_address)
            if not normalized_id:
                errors[CONF_MAC_ADDRESS] = "invalid_mac_address"
            else:
                await self.async_set_unique_id(normalized_id)
                self._abort_if_unique_id_configured()

                client = BriskWaterApiClient(
                    session=async_get_clientsession(self.hass),
                    mac_address=mac_address,
                    device_model=device_model,
                )
                try:
                    await client.get_state()
                except BriskWaterConnectionError:
                    errors["base"] = "cannot_connect"
                except BriskWaterResponseError as err:
                    _LOGGER.warning("BriskWorld API rejected setup: %s", err)
                    errors["base"] = "api_error"
                except Exception:
                    _LOGGER.exception("Unexpected error setting up Brisk Water")
                    errors["base"] = "unknown"
                else:
                    return self.async_create_entry(
                        title=f"Brisk Water ({mac_address})",
                        data={
                            CONF_MAC_ADDRESS: mac_address,
                            CONF_DEVICE_MODEL: device_model,
                        },
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
