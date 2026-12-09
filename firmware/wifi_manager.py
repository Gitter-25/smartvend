
import network
import time
import config
import secrets


# Manage the ESP32-S3 Wi-Fi connection
class WiFiManager:

    # Initialize the Wi-Fi interface
    def __init__(self):

        self.wifi = network.WLAN(network.STA_IF)

        self.wifi.active(True)


    # Check whether Wi-Fi is connected
    def is_connected(self):

        return self.wifi.isconnected()


    # Connect to the configured Wi-Fi network
    def connect(self):

        # Avoid reconnecting when already connected
        if self.is_connected():

            print("Wi-Fi already connected.")

            return True

        # Limit the number of connection attempts
        for attempt in range(
            1, config.WIFI_MAX_ATTEMPTS + 1
        ):

            print("==========================")
            print("Wi-Fi connection attempt:", attempt)
            print("==========================")

            try:

                # Reset the interface before connecting
                self.wifi.active(False)

                time.sleep_ms(500)

                self.wifi.active(True)

                # Connect using private credentials
                self.wifi.connect(
                    secrets.WIFI_SSID,
                    secrets.WIFI_PASSWORD
                )

                start = time.ticks_ms()

                # Wait until connected or timed out
                while not self.is_connected():

                    elapsed = time.ticks_diff(
                        time.ticks_ms(), start
                    )

                    if elapsed >= config.WIFI_TIMEOUT_MS:

                        break

                    time.sleep_ms(500)

                # Verify the connection
                if self.is_connected():

                    print("Wi-Fi connected successfully.")

                    self.show_info()

                    return True

                print("Connection attempt timed out.")

            except OSError as error:

                print("Wi-Fi error:", error)

            # Stop the failed connection attempt
            self.wifi.active(False)

            # Wait before trying again
            if attempt < config.WIFI_MAX_ATTEMPTS:

                print("Retrying Wi-Fi connection...")

                time.sleep_ms(
                    config.WIFI_RETRY_DELAY_MS
                )

        print("Unable to connect to Wi-Fi.")

        return False


    # Disconnect from the Wi-Fi network
    def disconnect(self):

        if self.is_connected():

            self.wifi.disconnect()

        # Disable the interface to prevent auto-reconnect
        self.wifi.active(False)

        print("Wi-Fi disconnected.")


    # Restore the connection when disconnected
    def ensure_connected(self):

        if self.is_connected():

            return True

        print("Wi-Fi connection lost.")
        print("Attempting reconnection...")

        return self.connect()


    # Display network connection information
    def show_info(self):

        if not self.is_connected():

            print("Wi-Fi is not connected.")

            return

        ip, subnet, gateway, dns = (
            self.wifi.ifconfig()
        )

        print("IP address:", ip)
        print("Subnet mask:", subnet)
        print("Gateway:", gateway)
        print("DNS server:", dns)

        try:

            print("Signal strength:",
                  self.wifi.status("rssi"),
                  "dBm")

        except (OSError, ValueError):

            print("Signal strength unavailable.")
