from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, CONF_ADDRESS, CONF_NAME


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([LEDDMXEffectSpeed(entry, hass.data[DOMAIN][entry.entry_id])])


class LEDDMXEffectSpeed(NumberEntity):
    _attr_native_min_value = 1
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:speedometer"
    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry, controller) -> None:
        self._controller = controller
        self._address = entry.data[CONF_ADDRESS]
        base_name = entry.data.get(CONF_NAME, "LEDDMX")
        self._attr_name = "Effect Speed"
        self._device_name = base_name
        self._attr_unique_id = f"{self._address}_effect_speed"
        self._attr_native_value = 50

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self._address)},
            "name": self._device_name,
            "manufacturer": "LEDDMX / LED LAMP",
            "model": "LEDDMX-03",
            "connections": {("bluetooth", self._address)},
        }

    async def async_set_native_value(self, value: float) -> None:
        speed = max(1, min(100, int(value)))
        await self._controller.set_speed(speed)
        self._attr_native_value = speed
        self.async_write_ha_state()
