import time
import config

from connection_manager import ConnectionManager


class HeartbeatManager:

    # Initialize heartbeat settings and counters
    def __init__(self, connection=None):

        self.connection = (
            connection if connection is not None
            else ConnectionManager()
        )

        self.interval = config.HEARTBEAT_INTERVAL_MS

        self.last_attempt = None
        self.last_success = None

        self.total_attempts = 0
        self.successful_attempts = 0
        self.failed_attempts = 0

        self.online = False


    # Send an authenticated heartbeat
    def send(self):

        self.last_attempt = time.ticks_ms()
        self.total_attempts += 1

        print("Sending heartbeat...")

        try:

            success = self.connection.heartbeat()

        except Exception as error:

            print("Heartbeat error:", error)
            self.connection.invalidate()
            success = False

        if success:

            self.online = True
            self.last_success = time.ticks_ms()
            self.successful_attempts += 1

            print("Heartbeat successful.")

        else:

            self.online = False
            self.failed_attempts += 1

            print("Heartbeat failed.")

        return success


    # Check whether another heartbeat is due
    def is_due(self):

        if self.last_attempt is None:
            return True

        elapsed = time.ticks_diff(
            time.ticks_ms(),
            self.last_attempt
        )

        return elapsed >= self.interval
    
        # Send a heartbeat only when the interval is reached
    def update(self):

        if not self.is_due():
            return None

        return self.send()
    


    # Return the latest known connection status
    def is_online(self):

        return (
            self.online
            and self.connection.is_ready()
        )


    # Return heartbeat statistics
    def get_statistics(self):

        return {
            "attempts": self.total_attempts,
            "successful": self.successful_attempts,
            "failed": self.failed_attempts,
            "online": self.is_online()
        }


    # Display heartbeat statistics
    def show_statistics(self):

        stats = self.get_statistics()

        print("==============================")
        print("HEARTBEAT STATISTICS")
        print("==============================")

        print("Total attempts:", stats["attempts"])
        print("Successful:", stats["successful"])
        print("Failed:", stats["failed"])
        print("Online:", stats["online"])

        print("==============================")