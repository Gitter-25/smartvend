# ESP32 firmware

This MicroPython firmware operates the two-slot SmartVend classroom prototype. The laptop runs the backend, customer kiosk and local HTTPS proxy. Dispensing is virtual; there is no motor or physical product release.

## Wiring

| Component | ESP32-S3 connection |
| --- | --- |
| PN532 VCC | 3.3 V |
| PN532 GND | GND |
| PN532 SDA | GPIO 8 |
| PN532 SCL | GPIO 9 |
| Slot 1 button | GPIO 4 to GND |
| Slot 2 button | GPIO 5 to GND |

Use I2C mode on the PN532 (address 0x24, 100 kHz). Buttons use internal pull-ups. Disconnect power before changing wiring.

## Setup

1. Install compatible ESP32-S3 MicroPython and connect using Thonny.
2. Copy the 14 operational Python modules to the device root.
3. Copy the example configuration files as `secrets.py` and `network_settings.py` and fill in the actual Wi-Fi credentials, backend device token and laptop LAN IP privately.
4. Copy the trusted local CA certificate as `ca.der`. The HTTPS proxy must present a certificate valid for `smartvend.local` and signed by that CA. Do not disable certificate verification.
5. Start the laptop services using the [presentation guide](../docs/PRESENTATION_SETUP.md).
6. Open `run_vending.py` in Thonny and press F5. Stop with Ctrl+C. No automatic main.py startup is required.

## Purchase flow

Scan an enrolled card, press one product button, then remove the card and release the buttons. The controller saves a unique request ID before authorization and polls for the final result. The backend controls wallet and inventory updates and virtual dispensing. Confirmed rejection reasons are displayed on the kiosk. If the result is uncertain, retain the pending request and reconcile it before accepting another purchase.

Never commit real credentials, private TLS keys, local configuration, database backups or pending purchase records.

## Scope

User-reported final integration testing passed 14 of 14 checks, including continuous RFID operation, rejection messages, wallet and stock preservation, QR checkout and safe shutdown. Network failures can delay notifications; heartbeats occur between blocking customer sessions. Physical dispensing and unattended production operation are not implemented.
