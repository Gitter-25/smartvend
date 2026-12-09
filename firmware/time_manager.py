import time
import ntptime
import config


class TimeManager:

    # Synchronize the ESP32 clock using NTP
    def synchronize(self):
        ntptime.host = config.NTP_HOST
        ntptime.timeout = config.NTP_TIMEOUT_SECONDS

        for attempt in range(
            1, config.NTP_MAX_ATTEMPTS + 1
        ):
            print("NTP attempt:", attempt)

            try:
                ntptime.settime()

                print("Time synchronization successful.")
                self.show_time()

                return True

            except OSError as error:
                print("NTP synchronization failed:", error)

                if attempt < config.NTP_MAX_ATTEMPTS:
                    time.sleep(
                        config.NTP_RETRY_DELAY_SECONDS
                    )

        print("Unable to synchronize time.")
        return False

    # Display the current UTC date and time
    def show_time(self):
        now = time.gmtime()

        print(
            "UTC date: %04d-%02d-%02d"
            % (now[0], now[1], now[2])
        )

        print(
            "UTC time: %02d:%02d:%02d"
            % (now[3], now[4], now[5])
        )