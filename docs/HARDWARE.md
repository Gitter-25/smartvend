# SmartVend prototype hardware

Only RFID and two physical selection buttons are required. The existing laptop runs the kiosk; dispensing is virtual. No motors, sensors, display or motor power supply.

## Parts

| Component                           | Quantity | Purpose and selection requirement                                                                                                                                         | Shopee source                                                                                                                                                                                                        |
| ----------------------------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ESP32-S3 development board          | 1        | Wi-Fi controller. Suggested N16R8 USB-C development board with headers; buy a complete board, not a bare module. Match firmware and wiring to its exact board revision.   | [ESP32-S3 N16R8 board](https://shopee.ph/ESP32-S3-N16R8-Development-Board-WiFi-Bluetooth-5.0-USB-TYPE-C-ESP32-i.1696185724.50456447278)                                                                              |
| PN532 NFC/RFID reader module        | 1        | Shared card reader for both slots. Select the complete module with antenna and supported SPI/I2C interface. Confirm ESP32-compatible logic levels on the actual breakout. | [Circuitrocks PN532](https://shopee.ph/Circuitrocks-PN532-NFC-RFID-Module-V3-Reader-Writer-13.56MHz-Arduino-ESP32-Raspberry-Pi-DIY-i.20469516.1375475009)                                                            |
| ISO14443A S50 13.56 MHz cards       | 10       | Backup project cards if university IDs are incompatible. Choose ordinary fixed-UID cards and verify the pack quantity.                                                    | [10-card S50 listing](https://shopee.ph/10Pcs-IC-Card-13.56MHz-ISO14443A-S50-MF-MFS50-Proximity-Smart-Universal-RFID-Access-Control-Card-for-Fingerprint-Lock-etc-i.890274958.25973840688)                           |
| Normally-open momentary pushbuttons | 2        | One selection button for each slot. Choose non-illuminated buttons for simple wiring.                                                                                     | [12 mm pushbutton](https://shopee.ph/FANSIN-Momentary-Push-Button-Switch-12mm-Black-Shell-Stainless-Steel-with-pre-Wiring-1-Normally-Open-i.1120565516.25435705248)                                                  |
| USB data cable                      | 1        | Programming and initial board power. Match the computer and board connectors.                                                                                             | [UGREEN USB-to-Type-C data cable](https://shopee.ph/UGREEN-Type-C-3A-USB-Cable-to-Type-C-Fast-Charge-Data-Cable-i.64922227.1163586850)                                                                               |
| Breadboard                          | Optional | Excluded from the initial direct-wiring plan; use only if needed.                                                                                                         | [Breadboard and wire kit](https://shopee.ph/Breadboard-Jumper-Wire-Kit-with-400-Point-Breadboard%E3%80%8165pcs-Multiple-Sizes-BreadBoard-Wire%E3%80%81140Pcs-2-125mm-U-Shap-Jumper-Wire-Kit-i.414027162.49561458596) |
| Dupont jumper wires                 | Assorted | Male-to-male, male-to-female, and female-to-female as required by board headers.                                                                                          | [CreateLabz jumper sets](https://shopee.ph/Dupont-Jumper-Wires-Female-to-Female-Male-to-Male-Female-to-Male-set-of-10pcs-i.66722864.7537323040)                                                                      |

The ESP32-S3, PN532, two buttons, cards, jumper wires and USB data cable are reported available. Exact revisions and connectors remain unverified. Use Thonny and MicroPython for firmware. Direct wiring requires secure compatible connectors and sufficient ground connections; use a suitable splitter if needed.

The sourcing links are retained from the previous shortlist and have not been reverified. Confirm the exact board revision, reader voltage, connector types and card compatibility before buying.

## Student ID compatibility

The PN532 supports 13.56 MHz ISO14443A/MIFARE, with additional protocols described in the [NXP datasheet](https://www.nxp.com/docs/en/nxp/data-sheets/PN532_C1.pdf). The proposed S50 cards match the intended ISO14443A reader mode. Actual supplied cards must still be tested.

A university ID is not automatically compatible: it might use 125 kHz, another protocol, or an identifier that is unsuitable for this implementation. Scan a sample several times and after power cycling; confirm a stable identifier and consistent formatting before enrollment. The planned firmware initially targets ISO14443A UID reads.

If the student ID fails this test, assign a separate SmartVend card to the student's account. Do not copy or rewrite the university ID. Wallet credit stays in the local SQLite database; no wallet value needs to be written onto the card. UID-based identification is suitable for this classroom prototype but is not clone-resistant payment authentication; backend encryption does not change that property.

See [assembly guide](HARDWARE_ASSEMBLY_GUIDE.md) and [device API](DEVICE.md).
