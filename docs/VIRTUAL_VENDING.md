# Automatic virtual dispensing

This prototype has no motors, physical dispensing mechanism, drop sensors or additional display. Use the existing laptop browser at /kiosk. The planned ESP32-S3, compatible PN532 reader and two buttons only provide RFID identification and product selection.

## Enable prototype mode

Use a disposable test database and PayMongo sandbox credentials. Add `VIRTUAL_VENDING=true` to the private `.env.server` file and restart the backend. The server worker advances authorized orders to virtual Dispensing and completes them after about six seconds. Stock and wallet deductions use the existing reservation logic; completion does not deduct again. The device start/finish API is disabled in this mode. Previously started physical jobs are not automatically completed.

The shared kiosk displays recent RFID wallet purchases without exposing student identity, UID or balance. This is intended for one local demonstration screen, not a multi-user public deployment.

## Hardware integration contract

Use the authenticated device API heartbeat and authorize actions. After scanning an enrolled card, press one of two buttons and send authorize with the card UID, slot and a persistent UUID. Wait for card removal and debounce buttons. The backend handles virtual completion; do not send start or finish. Firmware and exact board wiring remain to be implemented and tested.

## Acceptance tests

- Unpaid QR never completes; verified sandbox QR completes automatically.
- RFID authorization with an enrolled funded card completes and appears on kiosk.
- Duplicate UUID does not deduct again; insufficient balance and out-of-stock are rejected.
- Restart during virtual dispensing resumes the marked job.
- Existing unmarked Dispensing jobs require operator inspection.
- No real product is released. Transaction note identifies simulation.
