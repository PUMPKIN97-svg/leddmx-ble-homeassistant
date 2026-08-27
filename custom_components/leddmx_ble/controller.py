from __future__ import annotations

import asyncio
import logging
from typing import Final

from bleak import BleakClient
from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant

from .const import CHAR_UUID

_LOGGER = logging.getLogger(__name__)

_FRAME_START: Final = 0x7B
_FRAME_END: Final = 0xBF


class LEDDMXController:
    """BLE command transport for LEDDMX-03 devices used by LED LAMP."""

    def __init__(self, hass: HomeAssistant, address: str) -> None:
        self.hass = hass
        self.address = address.upper()
        self._lock = asyncio.Lock()

    async def _write(self, payload: bytes) -> None:
        """Connect, write one command and disconnect.

        A fresh BleakClient is intentional; Home Assistant's Bluetooth guidance
        recommends not reusing BleakClient connections for reliability.
        """
        async with self._lock:
            device = bluetooth.async_ble_device_from_address(
                self.hass, self.address, connectable=True
            )
            if device is None:
                raise ConnectionError(
                    f"LEDDMX device {self.address} is not currently visible to Home Assistant Bluetooth"
                )

            _LOGGER.debug("LEDDMX %s <= %s", self.address, payload.hex(" "))
            async with BleakClient(device, timeout=15.0) as client:
                await client.write_gatt_char(CHAR_UUID, payload, response=False)

    async def set_power(self, on: bool) -> None:
        await self._write(bytes([
            _FRAME_START, 0xFF, 0x04, 0x01 if on else 0x00,
            0xFF, 0xFF, 0xFF, 0xFF, _FRAME_END,
        ]))

    async def set_rgb(self, r: int, g: int, b: int) -> None:
        await self._write(bytes([
            _FRAME_START, 0xFF, 0x07,
            max(0, min(255, int(r))),
            max(0, min(255, int(g))),
            max(0, min(255, int(b))),
            0x00, 0xFF, _FRAME_END,
        ]))

    async def set_brightness_percent(self, percent: int) -> None:
        """Set brightness using the exact LEDDMX-03 frame used by LED LAMP.

        The app sends both a 0..32 scaled field and a 0..100 percentage field.
        """
        percent = max(0, min(100, int(percent)))
        scaled = (percent * 32) // 100
        await self._write(bytes([
            _FRAME_START, 0xFF, 0x01, scaled, percent,
            0x00, 0xFF, 0xFF, _FRAME_END,
        ]))

    async def set_effect(self, effect_id: int) -> None:
        effect_id = max(1, min(255, int(effect_id)))
        await self._write(bytes([
            _FRAME_START, 0xFF, 0x03, effect_id,
            0xFF, 0xFF, 0xFF, 0xFF, _FRAME_END,
        ]))

    async def set_speed(self, speed: int) -> None:
        speed = max(1, min(100, int(speed)))
        await self._write(bytes([
            _FRAME_START, 0xFF, 0x02, speed,
            0xFF, 0x00, 0xFF, 0xFF, _FRAME_END,
        ]))
