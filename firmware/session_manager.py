import time
import config

from selection_manager import SelectionManager


# Manage customer interactions.
class SessionManager:

    # Initialize the customer session manager.
    def __init__(self, hardware, notify=None):

        self.notify = notify

        self.hardware = hardware
        self.selection = SelectionManager(hardware)

        self.uid = None
        self.slot = None
        self.active = False
        self.ready = False

    # Wait for an RFID credential.
    def wait_for_card(self):

        start = time.ticks_ms()

        print("Please scan your RFID card.")

        while time.ticks_diff(
            time.ticks_ms(), start
        ) < config.RFID_TIMEOUT_MS:

            uid = self.hardware.read_card()

            if time.ticks_diff(
                time.ticks_ms(), start
            ) >= config.RFID_TIMEOUT_MS:

                break

            if uid is not None:

                print("Card detected:", uid)
                return uid

            time.sleep_ms(100)

        print("RFID scan timeout.")
        return None

    # Wait until the card and buttons are released.
    def wait_for_reset(self):

        start = time.ticks_ms()
        released_at = None
        absent_reads = 0

        print("Remove RFID card and release buttons.")

        while time.ticks_diff(
            time.ticks_ms(), start
        ) < config.SESSION_RESET_TIMEOUT_MS:

            uid = self.hardware.read_card()

            if uid is None:

                absent_reads += 1

            else:

                absent_reads = 0
                released_at = None

            if uid is None and self.hardware.buttons_released():

                if released_at is None:
                    released_at = time.ticks_ms()

                elapsed = time.ticks_diff(
                    time.ticks_ms(), released_at
                )

                # Require repeated card absence
                # before allowing another session.
                if absent_reads >= 3 and elapsed >= 500:

                    if time.ticks_diff(
                        time.ticks_ms(), start
                    ) < config.SESSION_RESET_TIMEOUT_MS:

                        print("Ready for next customer.")
                        return True

            else:

                released_at = None

            time.sleep_ms(100)

        print("Session reset timeout.")
        return False

    # Clear customer session information.
    def clear_session(self):

        self.uid = None
        self.slot = None
        self.active = False

    # Send customer interaction status to the kiosk.
    def report_status(self, stage):

        if self.notify is not None:

            try:

                response = self.notify(stage)

                if not response.get("ok"):
                    print("Notification rejected:", stage)

            except Exception as error:

                print("Notification unavailable:", error)

    # Run one customer interaction.
    def run_session(self):

        self.clear_session()

        result = None

        try:

            # Prevent a previously held card
            # from automatically starting a session.
            if not self.ready:

                if not self.wait_for_reset():
                    return None

            self.ready = False

            # Wait for the customer RFID card.
            self.uid = self.wait_for_card()

            if self.uid is None:
                return None

            self.active = True

            # Notify kiosk that a card was detected.
            self.report_status("detected")

            # Wait for product selection.
            self.slot = self.selection.select_product()

            if self.slot is None:

                print("Customer session cancelled.")

                # Notify kiosk that selection was cancelled.
                self.report_status("cancelled")

            else:

                # Store the customer selection.
                result = {
                    "uid": self.uid,
                    "slot": self.slot
                }

                print("Customer selection recorded.")
                print("RFID UID:", self.uid)
                print("Selected slot:", self.slot)
                print("Selection recorded. Awaiting authorization.")

                # Notify kiosk that a product was selected.
                self.report_status("selected")

            # Require removal before another session.
            self.ready = self.wait_for_reset()

            if not self.ready:

                print("Session reset unsuccessful.")

                # Notify kiosk that the session ended.
                self.report_status("cancelled")

                return None

            return result

        except Exception as error:

            self.ready = False

            print("Customer session error:", error)

            # Clear the kiosk interaction notification.
            self.report_status("cancelled")

            # Stop instead of hiding hardware errors.
            raise

        finally:

            self.clear_session()