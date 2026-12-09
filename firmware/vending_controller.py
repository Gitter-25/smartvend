import time

from hardware import Hardware
from heartbeat_manager import HeartbeatManager
from session_manager import SessionManager
from purchase_manager import PurchaseManager


# Manage customer interactions and RFID purchases.
class VendingController:

    # Initialize the vending controller.
    def __init__(self):

        self.hardware = Hardware()
        self.heartbeat = HeartbeatManager()

        # Connect customer sessions to kiosk notifications.
        self.session = SessionManager(
            self.hardware,
            self.heartbeat.connection.api.session_status
        )

        self.purchase = PurchaseManager(
            self.heartbeat.connection.api
        )

    # Verify backend connectivity.
    def check_connection(self):

        if self.heartbeat.send():
            return True

        self.session.clear_session()
        self.session.ready = False

        print("Backend unavailable.")

        return False

    # Process one customer purchase.
    def process_customer(self):

        if not self.check_connection():
            return False

        # Resolve any previous purchase first.
        if not self.purchase.recover():

            print("Previous purchase unresolved.")

            return False

        # Require a fresh customer interaction.
        self.session.ready = False

        result = self.session.run_session()

        if result is None:

            print("No product selected.")

            return False

        # Verify connectivity before authorization.
        if not self.check_connection():

            print("Session discarded.")

            self.session.report_status("connection_unavailable")

            return False

        print("==========================")
        print("RFID PURCHASE")
        print("==========================")

        print("Product slot:", result["slot"])

        # Authorize the RFID purchase.
        success = self.purchase.purchase(
            result["uid"],
            result["slot"]
        )

        # Report the specific purchase rejection.
        # Never report rejection for an unresolved purchase.
        if not success and not self.purchase.has_pending():

            reason = self.purchase.last_error or "rejected"

            self.session.report_status(reason)

        return success

    # Run continuous or limited customer sessions.
    def run(self, max_sessions=None):

        completed = 0
        unsuccessful = 0

        try:

            self.hardware.initialize()

            print("SmartVend purchase controller started.")

            number = 0

            # Continue until manually stopped or limited.
            while max_sessions is None or number < max_sessions:

                print("==========================")

                number += 1

                print("Session:", number)
                print("==========================")

                if self.process_customer():

                    completed += 1

                else:

                    unsuccessful += 1

                # Stop if a purchase remains unresolved.
                if self.purchase.has_pending():

                    print("Unresolved purchase detected.")
                    print("New purchases disabled.")

                    break

                time.sleep_ms(500)

        except KeyboardInterrupt:

            print("Controller stopped manually.")

        except Exception as error:

            print("Controller error:", error)

        finally:

            self.session.clear_session()
            self.session.ready = False

            self.hardware.shutdown()

            print("==========================")
            print("CONTROLLER RESULTS")
            print("==========================")

            print("Completed:", completed)
            print("Unsuccessful:", unsuccessful)

            print(
                "Pending purchase:",
                self.purchase.has_pending()
            )

            self.heartbeat.show_statistics()