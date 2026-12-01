# SmartVend development phases

| Phase | Scope | Status |
| --- | --- | --- |
| 1 | Repository setup | Implemented |
| 2 | Admin management | Implemented |
| 3 | Customer kiosk and QR | Implemented |
| 4 | Manual simulator | Implemented |
| 5 | Admin password reset | Merged |
| 6 | Automatic virtual dispensing | Merged; functional validation pending |
| 7 | Simplified hardware prototype | Planning and assembly documentation |
| 8 | Firmware and software integration | Pending |
| 9 | System testing and documentation | Pending |
| 10 | Defense preparation | Pending |

The laptop hosts the customer kiosk. The ESP32-S3 reads RFID cards and two product buttons. All dispensing is virtual. No physical dispensing hardware or separate screen is required.

See [hardware](HARDWARE.md), [assembly](HARDWARE_ASSEMBLY_GUIDE.md), [device API](DEVICE.md) and [virtual vending](VIRTUAL_VENDING.md).
