import time


class PN532:

    # Initialize the PN532 reader
    def __init__(self, i2c, address=0x24):
        self.i2c = i2c
        self.address = address

    # Wait until the PN532 is ready
    def wait_ready(self, timeout=2000):

        start = time.ticks_ms()

        while time.ticks_diff(
            time.ticks_ms(), start
        ) < timeout:

            try:
                status = self.i2c.readfrom(
                    self.address, 1
                )[0]

                if status & 1:
                    return True

            except OSError as error:

                if error.args[0] not in (19, 110):
                    raise

            time.sleep_ms(10)

        return False

    # Send a command to the PN532
    def send_command(self, command, params=b""):

        data = bytes([0xD4, command]) + params
        length = len(data)

        frame = bytes([
            0x00, 0x00, 0xFF,
            length,
            (-length) & 0xFF
        ])

        frame += data
        frame += bytes([
            (-sum(data)) & 0xFF,
            0x00
        ])

        self.i2c.writeto(self.address, frame)

        # Wait for acknowledgement
        if not self.wait_ready():
            raise RuntimeError("PN532 ACK timeout")

        raw = self.i2c.readfrom(self.address, 7)

        if len(raw) != 7 or not (raw[0] & 1):
            raise RuntimeError("PN532 ACK not ready")

        ack = raw[1:]

        if ack != b"\x00\x00\xff\x00\xff\x00":
            raise RuntimeError("Invalid PN532 ACK")

    # Read and validate the command response
    def read_response(self, command, timeout=2000):

        if not self.wait_ready(timeout):
            raise RuntimeError("PN532 response timeout")

        raw = self.i2c.readfrom(self.address, 64)

        # Verify the PN532 status byte
        if not raw or not (raw[0] & 1):
            raise RuntimeError("PN532 response not ready")

        frame = raw[1:]

        # Validate the frame header
        if len(frame) < 7:
            raise RuntimeError("Incomplete response frame")

        if frame[:3] != b"\x00\x00\xff":
            raise RuntimeError("Invalid response frame")

        length = frame[3]

        # Validate the response length
        if length < 2 or length + 7 > len(frame):
            raise RuntimeError("Invalid response length")

        if (length + frame[4]) & 0xFF:
            raise RuntimeError("Invalid length checksum")

        data = frame[5:5 + length]

        # Validate the data checksum
        if (sum(data) + frame[5 + length]) & 0xFF:
            raise RuntimeError("Invalid data checksum")

        # Validate the frame ending
        if frame[6 + length] != 0x00:
            raise RuntimeError("Invalid response ending")

        # Verify the response command
        if data[:2] != bytes([0xD5, command + 1]):
            raise RuntimeError("Unexpected response")

        return data[2:]

    # Retrieve PN532 firmware information
    def get_firmware_version(self):

        self.send_command(0x02)
        response = self.read_response(0x02)

        if len(response) != 4:
            raise RuntimeError("Firmware detection failed")

        return tuple(response)

    # Configure the PN532 for RFID reading
    def sam_configuration(self):

        self.send_command(
            0x14,
            b"\x01\x14\x00"
        )

        response = self.read_response(0x14)

        if response != b"":
            raise RuntimeError("Configuration failed")

    # Detect an RFID card and retrieve its UID
    def read_passive_target(self, timeout=2000):

        self.send_command(
            0x4A,
            b"\x01\x00"
        )

        response = self.read_response(
            0x4A,
            timeout
        )

        # Reject missing or empty responses
        if response is None or len(response) == 0:
            raise RuntimeError("Invalid RFID response")

        # No card detected
        if response[0] == 0:

            if len(response) != 1:
                raise RuntimeError("Invalid no-card response")

            return None

        # Accept only one detected target
        if response[0] != 1:
            raise RuntimeError("Unexpected RFID target count")

        if len(response) < 6:
            raise RuntimeError("Incomplete RFID response")

        # Validate the UID length
        uid_length = response[5]

        if uid_length not in (4, 7, 10):
            raise RuntimeError("Invalid UID length")

        if len(response) < 6 + uid_length:
            raise RuntimeError("Incomplete UID")

        return response[6:6 + uid_length]

    # Configure passive card detection retries
    def set_passive_retries(self):

        self.send_command(
            0x32,
            b"\x05\xFF\x01\x03"
        )

        response = self.read_response(0x32)

        if response != b"":
            raise RuntimeError("Retry configuration failed")