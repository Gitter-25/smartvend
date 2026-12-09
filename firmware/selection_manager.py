import time
import config


# Manage physical product selection.
class SelectionManager:

    # Initialize the selection manager.
    def __init__(self, hardware):

        self.hardware = hardware
        self.debounce = config.BUTTON_DEBOUNCE_MS
        self.timeout = config.SELECTION_TIMEOUT_MS

    # Check whether the selection has expired.
    def is_expired(self, start):

        return time.ticks_diff(
            time.ticks_ms(), start
        ) >= self.timeout

    # Wait until both buttons are released.
    def wait_for_release(self, start):

        released_at = None

        while not self.is_expired(start):

            if self.hardware.buttons_released():

                if released_at is None:
                    released_at = time.ticks_ms()

                if time.ticks_diff(
                    time.ticks_ms(), released_at
                ) >= self.debounce:

                    return True

            else:
                released_at = None

            time.sleep_ms(5)

        return False

    # Wait for a valid product selection.
    def select_product(self):

        start = time.ticks_ms()

        print("Waiting for button release...")

        # Prevent a previously held button from
        # automatically selecting a product.
        if not self.wait_for_release(start):

            print("Selection timeout.")
            return None

        print("Select a product.")
        print("Button 1: Slot 1")
        print("Button 2: Slot 2")

        while not self.is_expired(start):

            button1, button2 = (
                self.hardware.buttons_pressed()
            )

            # Wait until a button is pressed.
            if not button1 and not button2:

                time.sleep_ms(5)
                continue

            # Record the initial button state.
            initial_state = (button1, button2)
            pressed_at = time.ticks_ms()

            stable = True

            # Validate the button state for 50 ms.
            while time.ticks_diff(
                time.ticks_ms(), pressed_at
            ) < self.debounce:

                if self.is_expired(start):
                    print("Selection timeout.")
                    return None

                current_state = (
                    self.hardware.buttons_pressed()
                )

                # Reject both buttons being pressed.
                if current_state == (True, True):

                    initial_state = current_state
                    stable = False
                    break

                # Reject unstable button states.
                if current_state != initial_state:

                    stable = False
                    break

                time.sleep_ms(5)

            if self.is_expired(start):
                print("Selection timeout.")
                return None

            # Reject simultaneous button presses.
            if initial_state == (True, True):

                print("Invalid selection: both buttons.")

            # Accept a stable Button 1 press.
            elif stable and initial_state == (True, False):

                print("Slot 1 selected.")
                return config.SLOT_1

            # Accept a stable Button 2 press.
            elif stable and initial_state == (False, True):

                print("Slot 2 selected.")
                return config.SLOT_2

            # Require release before another attempt.
            if not self.wait_for_release(start):

                print("Selection timeout.")
                return None

        print("Selection timeout.")
        return None