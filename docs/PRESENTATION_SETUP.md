# Presentation startup guide

## Before the demonstration

Use the tested laptop, ESP32-S3, PN532, two buttons and a trusted Wi-Fi network or hotspot. Keep the private firmware backup, database backup, backend environment file and local HTTPS proxy configuration available. Do not reset the existing database or administrator.

Check the laptop IPv4 address with `ipconfig`. If it changes, update the ESP32 private network_settings.py. Both devices must be able to communicate. Keep TLS verification enabled and allow only the required local HTTPS proxy port on a trusted network.

## Start services

From the repository directory, open two PowerShell terminals.

Terminal 1:

```powershell
npm run server
```

Terminal 2:

```powershell
npm run dev
```

Start the previously configured local HTTPS proxy on port 8443 using its existing private script and certificates. It forwards device requests to the local backend on port 3001. The private proxy setup is not bundled in this firmware commit. Verify its health endpoint with the trusted CA before starting the ESP32.

Ensure the existing backend configuration enables virtual vending and PayMongo test credentials. Open the admin page at http://localhost:5173 and the customer kiosk at http://localhost:5173/kiosk.

Connect the ESP32 to Thonny, open run_vending.py and press F5. Confirm successful heartbeat and the machine connection status.

## Demonstration

1. Show the two products, stock, enrolled test cards and wallet balances.
2. Scan an enrolled RFID card, select a product using its button, then remove the card.
3. Show virtual dispensing, the wallet deduction, stock update and transaction record.
4. Demonstrate an insufficient-balance rejection without a deduction.
5. Demonstrate PayMongo sandbox QR checkout and virtual dispensing.
6. Stop the controller with Ctrl+C after confirming no pending purchase.

Use fictional student data and test payments only. If an outcome is unresolved, stop new purchases and inspect the saved request and backend status. Do not delete pending_purchase.json to bypass recovery.

## Final checks

Run `npm run format:check`, `npm test` and `npm run build` before presentation. Back up the database using `npm run backup` and retain .env.server separately in private storage. The latest backup was created successfully; a full restore was not tested.

This is a classroom prototype, not a production vending machine. Physical dispensing is simulated, and school network access should be checked before the presentation.
