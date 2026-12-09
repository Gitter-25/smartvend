import time
import json
import config

from wifi_manager import WiFiManager
from time_manager import TimeManager
from https_client import HTTPSClient
from api_client import APIClient


# Manage secure backend communication.
class ConnectionManager:

    # Initialize connection components.
    def __init__(self):

        self.wifi = WiFiManager()
        self.clock = TimeManager()
        self.https = HTTPSClient()
        self.api = APIClient(client=self.https)

        self.ready = False
        self.time_synced = False

    # Verify HTTPS proxy availability.
    def check_proxy(self):

        try:

            response = self.https.health_check()

            headers, body = response.split("\r\n\r\n", 1)

            status = int(headers.split("\r\n")[0].split()[1])

            data = json.loads(body)

            return (
                status == 200
                and data.get("status") == "ok"
                and data.get("service") == "SmartVend HTTPS Proxy"
            )

        except Exception as error:

            print("HTTPS proxy unavailable:", error)

            return False

    # Prepare a secure backend connection.
    def prepare(self):

        self.ready = False

        # Synchronize time again after Wi-Fi loss.
        if not self.wifi.is_connected():

            self.time_synced = False

        # Ensure Wi-Fi is connected.
        if not self.wifi.ensure_connected():

            print("Wi-Fi unavailable.")

            return False

        # Synchronize the ESP32 clock.
        if not self.time_synced:

            if not self.clock.synchronize():

                print("Time synchronization failed.")

                return False

            self.time_synced = True

        # Verify secure HTTPS communication.
        if not self.check_proxy():

            return False

        self.ready = True

        print("Secure connection ready.")

        return True

    # Mark the connection unavailable.
    def invalidate(self):

        self.ready = False

        print("Connection marked unavailable.")

    # Check the last known connection state.
    def is_ready(self):

        return self.ready and self.wifi.is_connected()

    # Force Wi-Fi reconnection.
    def reconnect_wifi(self):

        print("Forcing Wi-Fi reconnection...")

        self.invalidate()

        self.time_synced = False

        try:

            self.wifi.disconnect()

            time.sleep(config.CONNECTION_RETRY_DELAY_SECONDS)

            if not self.wifi.connect():

                print("Wi-Fi recovery failed.")

                return False

            print("Wi-Fi recovery successful.")

            return True

        except Exception as error:

            print("Wi-Fi recovery error:", error)

            return False

    # Send heartbeat with automatic recovery.
    def heartbeat(self):

        for attempt in range(
            1, config.CONNECTION_MAX_ATTEMPTS + 1
        ):

            print("Connection attempt:", attempt)

            try:

                # Force Wi-Fi recovery on the final retry.
                if (
                    attempt > 1
                    and attempt == config.CONNECTION_MAX_ATTEMPTS
                ):

                    if not self.reconnect_wifi():

                        break

                # Prepare the secure connection.
                if self.prepare():

                    result = self.api.heartbeat()

                    # Do not retry invalid authentication.
                    if result["status"] in (401, 403):

                        self.invalidate()

                        print("Device authentication rejected.")

                        return False

                    # Verify successful heartbeat.
                    if (
                        result["ok"]
                        and result["data"].get("online") is True
                    ):

                        print("Heartbeat successful.")

                        return True

                    # Stop retrying rejected API requests.
                    if 400 <= result["status"] < 500:

                        self.invalidate()

                        print("API request rejected.")

                        return False

                    print("Heartbeat response unsuccessful.")

            except Exception as error:

                print("Communication failed:", error)

            self.invalidate()

            # Wait before the next attempt.
            if attempt < config.CONNECTION_MAX_ATTEMPTS:

                print("Waiting before retry...")

                time.sleep(
                    config.CONNECTION_RETRY_DELAY_SECONDS
                )

        print("Connection recovery unsuccessful.")

        return False