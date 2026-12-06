# SmartVend development phases

| Phase | Scope                                         | Status                                              |
| ----- | --------------------------------------------- | --------------------------------------------------- |
| 1     | Repository setup                              | Implemented                                         |
| 2     | Admin management                              | Implemented                                         |
| 3     | Customer kiosk and QR                         | Implemented                                         |
| 4     | Manual simulator                              | Implemented                                         |
| 5     | Admin password reset                          | Implemented                                         |
| 6     | Automatic virtual dispensing                  | Implemented and software-tested                     |
| 7     | Comprehensive software testing                | Sign-off pending documentation merge and validation |
| 8     | Hardware setup and assembly                   | Pending                                             |
| 9     | MicroPython firmware and software integration | Pending                                             |
| 10    | Final system testing                          | Pending                                             |
| 11    | Documentation and defense preparation         | Pending                                             |

## Phase 8 sequence

1. Identify the exact ESP32-S3 and PN532 board revisions and connectors.
2. Install Thonny and any required USB drivers.
3. Flash compatible MicroPython firmware.
4. Test the REPL and basic programs.
5. Test Wi-Fi connectivity.
6. Connect and test the PN532 with a compatible driver.
7. Connect and test both buttons.
8. Test the combined hardware.

The laptop hosts the kiosk. All dispensing is virtual. Direct wiring without a breadboard is preferred if connectors and ground connections permit. No motors, sensors or separate display are required.

See [software testing](SOFTWARE_TESTING.md), [hardware](HARDWARE.md), [assembly](HARDWARE_ASSEMBLY_GUIDE.md), [device API](DEVICE.md) and [virtual vending](VIRTUAL_VENDING.md).
