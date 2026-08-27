from __future__ import annotations

import re

import voluptuous as vol
from bleak import BleakClient

from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothServiceInfoBleak

from .const import CHAR_UUID, CONF_ADDRESS, CONF_NAME, DEFAULT_NAME, DOMAIN

_MAC_RE = re.compile(r"^(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")


def _device_name(info: BluetoothServiceInfoBleak) -> str:
    return info.local_name or info.name or DEFAULT_NAME


def _is_leddmx(info: BluetoothServiceInfoBleak) -> bool:
    name = _device_name(info).upper()
    return name.startswith("LEDDMX-")


class LEDDMXConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for LEDDMX BLE."""

    VERSION = 1

    def __init__(self) -> None:
        self._discovery: BluetoothServiceInfoBleak | None = None

    async def _async_probe(self, address: str) -> bool:
        """Verify that the BLE device is reachable and exposes FFE1."""
        device = bluetooth.async_ble_device_from_address(
            self.hass, address, connectable=True
        )
        if device is None:
            return False

        try:
            async with BleakClient(device, timeout=15.0) as client:
                if not client.is_connected:
                    return False
                return client.services.get_characteristic(CHAR_UUID) is not None
        except Exception:  # BLE failures are reported as cannot_connect in the flow
            return False

    async def _async_create(self, address: str, name: str):
        address = address.upper()
        await self.async_set_unique_id(address)
        self._abort_if_unique_id_configured()

        if not await self._async_probe(address):
            return None

        return self.async_create_entry(
            title=name,
            data={CONF_ADDRESS: address, CONF_NAME: name},
        )

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ):
        """Handle Home Assistant Bluetooth discovery."""
        if not _is_leddmx(discovery_info):
            return self.async_abort(reason="not_supported")

        self._discovery = discovery_info
        address = discovery_info.address.upper()
        name = _device_name(discovery_info)

        await self.async_set_unique_id(address)
        self._abort_if_unique_id_configured()
        self.context["title_placeholders"] = {"name": name}
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(self, user_input=None):
        """Confirm a discovered LEDDMX controller."""
        if self._discovery is None:
            return self.async_abort(reason="cannot_connect")

        errors: dict[str, str] = {}
        default_name = _device_name(self._discovery)

        if user_input is not None:
            name = user_input.get(CONF_NAME, default_name).strip() or default_name
            result = await self._async_create(self._discovery.address, name)
            if result is not None:
                return result
            errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="bluetooth_confirm",
            data_schema=vol.Schema(
                {vol.Optional(CONF_NAME, default=default_name): str}
            ),
            errors=errors,
            description_placeholders={"address": self._discovery.address},
        )

    async def async_step_user(self, user_input=None):
        """Let the user choose a discovered device or enter a MAC manually."""
        discovered = {
            info.address.upper(): f"{_device_name(info)} ({info.address.upper()})"
            for info in bluetooth.async_discovered_service_info(
                self.hass, connectable=True
            )
            if _is_leddmx(info)
        }

        if discovered:
            return self.async_show_menu(
                step_id="user",
                menu_options=["discovered", "manual"],
            )
        return await self.async_step_manual()

    async def async_step_discovered(self, user_input=None):
        """Choose from LEDDMX devices currently visible to HA Bluetooth."""
        errors: dict[str, str] = {}
        infos = [
            info
            for info in bluetooth.async_discovered_service_info(
                self.hass, connectable=True
            )
            if _is_leddmx(info)
        ]
        choices = {
            info.address.upper(): f"{_device_name(info)} ({info.address.upper()})"
            for info in infos
        }

        if not choices:
            return self.async_abort(reason="no_devices_found")

        if user_input is not None:
            address = user_input[CONF_ADDRESS].upper()
            info = next(
                (item for item in infos if item.address.upper() == address), None
            )
            name = _device_name(info) if info else DEFAULT_NAME
            result = await self._async_create(address, name)
            if result is not None:
                return result
            errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="discovered",
            data_schema=vol.Schema(
                {vol.Required(CONF_ADDRESS): vol.In(choices)}
            ),
            errors=errors,
        )

    async def async_step_manual(self, user_input=None):
        """Manual MAC-address fallback."""
        errors: dict[str, str] = {}
        if user_input is not None:
            address = user_input[CONF_ADDRESS].strip().upper()
            if not _MAC_RE.match(address):
                errors[CONF_ADDRESS] = "invalid_address"
            else:
                name = user_input.get(CONF_NAME, DEFAULT_NAME).strip() or DEFAULT_NAME
                result = await self._async_create(address, name)
                if result is not None:
                    return result
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="manual",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ADDRESS): str,
                    vol.Optional(CONF_NAME, default=DEFAULT_NAME): str,
                }
            ),
            errors=errors,
        )
