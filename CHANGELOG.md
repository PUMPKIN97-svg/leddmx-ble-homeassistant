# Changelog

## 0.2.1
- Fixed Home Assistant custom-integration translation schema.
- Removed `strings.json`; custom integrations use `translations/*.json`.
- Sorted `manifest.json` keys for Hassfest.
- Added local `brand/icon.png` required by HACS validation.
- Kept Bluetooth discovery, manual MAC fallback, RGB, brightness, effects and effect speed.

## 0.2.0

- Added a discovered-device picker to the manual setup flow.
- Kept manual MAC-address setup as a fallback.
- Added a BLE connection/FFE1 characteristic check before saving a config entry.
- Improved Polish and English config-flow texts.
- Added HACS metadata, MIT license, changelog and GitHub-ready repository structure.

## 0.1.0

- Initial working release for LEDDMX-03 controllers used with the LED LAMP app.
- Power, RGB, brightness, effects and effect speed.
