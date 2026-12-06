# ESP32-S3 prototype API

Use POST to `https://YOUR-SERVER/api/device-vending` with `Authorization: Bearer DEVICE_TOKEN` and JSON. Validate TLS certificates. Keep admin credentials, encryption keys and PayMongo secrets off the device.

| Action    | Fields besides action            | Result                                                |
| --------- | -------------------------------- | ----------------------------------------------------- |
| heartbeat | none                             | Updates last contact                                  |
| authorize | requestId UUID, slot 1 or 2, uid | Verifies card, reserves stock and deducts wallet once |
| status    | requestId                        | Returns job state                                     |

Enable VIRTUAL_VENDING=true on the server. Do not send start or finish in this mode. The server completes simulated dispensing; the kiosk displays the result.

## Firmware behavior

The planned firmware uses MicroPython on the ESP32-S3, developed in Thonny. Verify the PN532 driver, persistent request storage and certificate-validating HTTPS support on the selected firmware before integration.

1. Send heartbeat approximately every 30 seconds.
2. Read an enrolled card and accept one debounced button press.
3. Persist the UUID before authorization. On uncertain responses retain it and query status; never generate a new UUID to retry the same purchase.
4. Require card removal and button release before accepting another purchase.
5. QR checkout is handled by the browser and server, not the ESP32.

See [virtual vending](VIRTUAL_VENDING.md) for acceptance tests. Actual firmware and board wiring are not yet validated.
