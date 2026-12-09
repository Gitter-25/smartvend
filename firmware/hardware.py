from machine import Pin, I2C
from neopixel import NeoPixel
from pn532 import PN532
import config
import time


# Manage all SmartVend hardware components
class Hardware:

    # Initialize hardware components
    def __init__(self):

        # Initialize product selection buttons
        self.button1 = Pin(
            config.BUTTON_1_PIN,
            Pin.IN,
            Pin.PULL_UP
        )

        self.button2 = Pin(
            config.BUTTON_2_PIN,
            Pin.IN,
            Pin.PULL_UP
        )

        # Initialize the onboard RGB LED
        self.led = NeoPixel(
            Pin(config.LED_PIN, Pin.OUT),
            1
        )

        # Initialize I2C communication
        self.i2c = I2C(
            config.I2C_ID,
            sda=Pin(config.I2C_SDA_PIN),
            scl=Pin(config.I2C_SCL_PIN),
            freq=config.I2C_FREQUENCY
        )

        # Initialize the RFID reader
        self.rfid = PN532(
            self.i2c,
            config.PN532_ADDRESS
        )

    # Initialize and verify the RFID reader
    def initialize(self):

        print("Initializing SmartVend hardware...")

        self.set_status("waiting")

        time.sleep(1)

        # Verify that the PN532 is connected
        devices = self.i2c.scan()

        if config.PN532_ADDRESS not in devices:
            raise RuntimeError("PN532 not detected")

        # Read firmware information
        chip, version, revision, support = (
            self.rfid.get_firmware_version()
        )

        print("PN532 chip:", hex(chip))
        print("PN532 firmware:", version, ".", revision)

        if chip != 0x32:
            raise RuntimeError("Unexpected RFID chip")

        # Configure the RFID reader
        self.rfid.sam_configuration()

        time.sleep_ms(200)

        self.rfid.set_passive_retries()

        time.sleep_ms(200)

        print("RFID reader initialized.")
        print("Hardware initialization successful.")

        self.set_status("ready")

    # Change the onboard LED status
    def set_status(self, status):

        brightness = config.LED_BRIGHTNESS

        colors = {
            "waiting": (0, 0, brightness),
            "ready": (0, brightness, 0),
            "processing": (brightness, brightness, 0),
            "success": (0, brightness, 0),
            "error": (brightness, 0, 0),
            "off": (0, 0, 0)
        }

        self.led[0] = colors[status]
        self.led.write()

    # Read an RFID card and return its UID
    def read_card(self):

        uid = self.rfid.read_passive_target(
            timeout=2000
        )

        if uid is not None:

            return "".join(
                "{:02X}".format(byte)
                for byte in uid
            )

        return None

    # Return raw GPIO button values
    def read_buttons(self):

        return (
            self.button1.value(),
            self.button2.value()
        )

    # Return logical product button states
    def buttons_pressed(self):

        return (
            self.button1.value() == 0,
            self.button2.value() == 0
        )

    # Check whether both buttons are released
    def buttons_released(self):

        return (
            self.button1.value() == 1
            and self.button2.value() == 1
        )

    # Turn off hardware status indicators
    def shutdown(self):

        self.set_status("off")

        print("Hardware indicators turned off.")