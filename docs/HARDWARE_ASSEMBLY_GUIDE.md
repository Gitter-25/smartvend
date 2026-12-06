# Simplified prototype assembly

The required components except the optional breadboard are reported available; none has been physically tested. Use USB-powered low-voltage electronics only.

## 1. Prepare the components

Use the [hardware shortlist](HARDWARE.md). Confirm the exact ESP32-S3 board and PN532 breakout pinouts. Disconnect USB before wiring. Prefer direct Dupont connections where headers and terminals fit securely; use a suitable ground splitter if necessary.

Before connecting peripherals, install [Thonny](https://thonny.org/), identify the board and USB port, install any required USB driver, and flash compatible [MicroPython firmware](https://micropython.org/download/). Test the REPL, a simple program and Wi-Fi first. Select firmware for the exact board and verify a compatible PN532 driver and TLS support before integration.

## 2. Connect the RFID reader

Select I2C or SPI using the reader's documented switches. Verify supply and signal voltage from the actual breakout documentation. Use only 3.3 V-safe GPIO signals and a common ground. Connect the interface signals to verified available GPIOs. Test repeated UID reads using the reader library example before integration.

## 3. Connect two buttons

Connect each normally-open button between a verified free GPIO and GND. Configure internal pull-ups; pressed reads LOW. Debounce and require release before another selection. Avoid reserved flash, USB and boot pins. Final GPIO numbers depend on the actual board.

## 4. Connect to the software

Enable VIRTUAL_VENDING=true in .env.server and restart the backend. Configure a trusted HTTPS endpoint reachable from the ESP32 over Wi-Fi; localhost on the ESP32 is not the laptop. The default backend binds to loopback, so a suitable HTTPS reverse proxy or secure deployment is required for hardware access. Do not expose the device token over plain network HTTP.

Follow [DEVICE.md](DEVICE.md). The firmware sends heartbeat and RFID authorization; the server handles simulated dispensing. QR purchases remain on the laptop browser.

## 5. Test

- Verify reader UID stability and enroll a test card.
- Verify each button selects the correct slot.
- Verify heartbeat and machine status.
- Verify a funded card purchase appears in the kiosk and completes virtually.
- Verify duplicate requests, held buttons, insufficient funds, empty slots and network interruptions do not create unintended purchases.
- Verify QR sandbox checkout independently.

Firmware compilation, exact pin assignments and physical acceptance tests remain pending. No physical item is released.
