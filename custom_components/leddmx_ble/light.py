from __future__ import annotations

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_EFFECT,
    ATTR_RGB_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, CONF_ADDRESS, CONF_NAME
from .effects import EFFECT_IDS, EFFECT_NAMES


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([LEDDMXLight(entry, hass.data[DOMAIN][entry.entry_id])])


class LEDDMXLight(LightEntity):
    _attr_supported_color_modes = {ColorMode.RGB}
    _attr_color_mode = ColorMode.RGB
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = EFFECT_NAMES
    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry, controller) -> None:
        self._controller = controller
        self._address = entry.data[CONF_ADDRESS]
        self._attr_name = entry.data.get(CONF_NAME, "LEDDMX")
        self._attr_unique_id = f"{self._address}_light"
        self._attr_is_on = False
        self._attr_brightness = 255
        self._attr_rgb_color = (255, 255, 255)
        self._attr_effect = None

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self._address)},
            "name": self._attr_name,
            "manufacturer": "LEDDMX / LED LAMP",
            "model": "LEDDMX-03",
            "connections": {("bluetooth", self._address)},
        }

    async def async_turn_on(self, **kwargs) -> None:
        # Wake/enable first. The controller accepts subsequent parameters while on.
        await self._controller.set_power(True)
        self._attr_is_on = True

        if ATTR_RGB_COLOR in kwargs:
            rgb = tuple(int(x) for x in kwargs[ATTR_RGB_COLOR])
            await self._controller.set_rgb(*rgb)
            self._attr_rgb_color = rgb
            # RGB writes select a static custom color on this controller.
            self._attr_effect = None

        if ATTR_BRIGHTNESS in kwargs:
            brightness = max(0, min(255, int(kwargs[ATTR_BRIGHTNESS])))
            percent = round(brightness * 100 / 255)
            await self._controller.set_brightness_percent(percent)
            self._attr_brightness = brightness

        if ATTR_EFFECT in kwargs and kwargs[ATTR_EFFECT] in EFFECT_IDS:
            effect = kwargs[ATTR_EFFECT]
            await self._controller.set_effect(EFFECT_IDS[effect])
            self._attr_effect = effect

        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        await self._controller.set_power(False)
        self._attr_is_on = False
        self.async_write_ha_state()
