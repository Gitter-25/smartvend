import json
import config
import secrets

from https_client import HTTPSClient


class APIClient:

    # Initialize the SmartVend API client.
    def __init__(self, client=None, token=None):

        # Allow a simulated client for local testing.
        self.client = (
            client if client is not None
            else HTTPSClient()
        )

        self.token = (
            token if token is not None
            else secrets.DEVICE_TOKEN
        )

    # Extract and validate the HTTP response.
    def parse_response(self, response):

        if "\r\n\r\n" not in response:
            raise ValueError("Invalid HTTP response")

        headers, body = response.split("\r\n\r\n", 1)
        lines = headers.split("\r\n")
        status_line = lines[0].split()

        # Validate the HTTP status line.
        if (
            len(status_line) < 2
            or status_line[0] not in (
                "HTTP/1.0", "HTTP/1.1"
            )
            or not status_line[1].isdigit()
        ):
            raise ValueError("Invalid HTTP status")

        status = int(status_line[1])

        if not 200 <= status <= 599:
            raise ValueError("Invalid HTTP status")

        # Extract response headers.
        response_headers = {}

        for line in lines[1:]:

            if ":" not in line:
                raise ValueError("Invalid HTTP header")

            name, value = line.split(":", 1)
            name = name.strip().lower()

            if name in (
                "content-length",
                "transfer-encoding",
                "content-type"
            ) and name in response_headers:

                raise ValueError("Duplicate HTTP header")

            response_headers[name] = value.strip()

        # Reject unsupported response encoding.
        if "transfer-encoding" in response_headers:

            raise ValueError(
                "Unsupported transfer encoding"
            )

        # Check response length when provided.
        length = response_headers.get("content-length")

        if length is not None:

            if not length.isdigit():
                raise ValueError("Invalid content length")

            if len(body.encode()) != int(length):
                raise ValueError("Incomplete HTTP response")

        # Require a JSON response.
        content_type = response_headers.get(
            "content-type", ""
        )

        if (
            content_type.split(";")[0].strip().lower()
            != "application/json"
        ):
            raise ValueError("Invalid response content type")

        # Convert the JSON response to a dictionary.
        try:

            data = json.loads(body)

        except ValueError:

            raise ValueError("Invalid JSON response")

        if not isinstance(data, dict):
            raise ValueError("Invalid response data")

        return {
            "ok": 200 <= status < 300,
            "status": status,
            "data": data
        }

    # Send a request to the SmartVend backend.
    def request(self, data):

        response = self.client.post(
            config.DEVICE_API_PATH,
            data,
            self.token
        )

        return self.parse_response(response)

    # Report that the vending machine is online.
    def heartbeat(self):

        return self.request({
            "action": "heartbeat"
        })

    # Request authorization for an RFID purchase.
    def authorize(self, request_id, slot, uid):

        if not isinstance(request_id, str):
            raise ValueError("Invalid request ID")

        if not request_id.strip():
            raise ValueError("Invalid request ID")

        if type(slot) is not int or slot not in (
            config.SLOT_1,
            config.SLOT_2
        ):
            raise ValueError("Invalid product slot")

        if not isinstance(uid, str):
            raise ValueError("Invalid RFID UID")

        uid = uid.strip().upper()

        # Validate supported RFID UID lengths.
        if len(uid) not in (8, 14, 20):
            raise ValueError("Invalid RFID UID")

        for character in uid:

            if character not in "0123456789ABCDEF":
                raise ValueError("Invalid RFID UID")

        return self.request({
            "action": "authorize",
            "requestId": request_id,
            "slot": slot,
            "uid": uid
        })

    # Retrieve the current transaction status.
    def status(self, request_id):

        if (
            not isinstance(request_id, str)
            or not request_id.strip()
        ):
            raise ValueError("Invalid request ID")

        return self.request({
            "action": "status",
            "requestId": request_id
        })

    # Send customer interaction status to the kiosk.
    def session_status(self, stage):

        return self.request({
            "action": "session",
            "stage": stage
        })