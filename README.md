# LEDDMX BLE (LED LAMP) for Home Assistant

Community Home Assistant integration for BLE LED controllers advertising as `LEDDMX-*` and controlled by the **LED LAMP** Android app.

The protocol was determined from real BLE traffic and application analysis. The integration communicates locally over Bluetooth; no vendor cloud is required.

## Confirmed hardware

- `LEDDMX-03-BE10` — tested working

Other `LEDDMX-*` variants may work if they use the same FFE1 protocol, but are not yet confirmed.

## Features

- Power ON/OFF
- RGB color
- Brightness
- 210 LED LAMP effects plus AUTO
- Effect speed (1–100)
- Home Assistant Bluetooth discovery using `LEDDMX-*`
- Device picker during manual setup
- Manual MAC-address fallback
- Local-only control

## Installation — manual

Copy:

`custom_components/leddmx_ble`

into your Home Assistant configuration directory:

`/config/custom_components/leddmx_ble`

Restart Home Assistant, then open:

**Settings → Devices & services → Add integration → LEDDMX BLE (LED LAMP)**

If the controller is advertising, Home Assistant should discover it automatically. Otherwise choose a discovered device from the setup menu or enter its BLE MAC address manually.

### Important

Close/force-stop the **LED LAMP** phone app before controlling the device from Home Assistant. These inexpensive controllers can be slow and may not handle competing BLE connections well.

## HACS custom repository

Once this project is published as a public GitHub repository, it can be added in HACS as a **Custom repository** of type **Integration**.

The repository already contains the required `custom_components/leddmx_ble/` structure and `hacs.json`.

## Home Assistant entities

The integration creates:

- one `light` entity for power, RGB, brightness and effects;
- one `number` entity for effect speed.

## Effect protocol

The controller uses BLE characteristic:

`0000ffe1-0000-1000-8000-00805f9b34fb`

Known commands include power, RGB, brightness, effect selection and effect speed. Effect IDs are mapped in `effects.py`.

## Troubleshooting

If setup cannot connect:

1. Close the LED LAMP app on all phones/tablets.
2. Make sure the controller is powered and advertising.
3. Confirm Home Assistant has a connectable Bluetooth adapter/proxy.
4. Move the Bluetooth adapter closer for initial setup.
5. Try manual setup with the device MAC address.

## Repository and issues

- Repository: `https://github.com/PUMPKIN97-svg/leddmx-ble-homeassistant`
- Issues: `https://github.com/PUMPKIN97-svg/leddmx-ble-homeassistant/issues`

The integration manifest contains the maintainer, documentation and issue-tracker metadata required for publication.

## License

MIT
