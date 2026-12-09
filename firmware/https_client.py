import socket
import ssl
import json
import config


class HTTPSClient:

    # Create the TLS configuration
    def __init__(self):
        self.context = ssl.SSLContext(
            ssl.PROTOCOL_TLS_CLIENT
        )

        # Require certificate verification
        self.context.verify_mode = ssl.CERT_REQUIRED

        # Load the trusted CA certificate
        with open(config.CA_CERT_FILE, "rb") as file:
            certificate = file.read()

        self.context.load_verify_locations(
            cadata=certificate
        )

    # Establish a verified HTTPS connection
    def connect(self):
        connection = socket.socket()

        try:
            connection.settimeout(
                config.HTTPS_TIMEOUT_SECONDS
            )

            connection.connect(
                (
                    config.BACKEND_IP,
                    config.BACKEND_PORT
                )
            )

            return self.context.wrap_socket(
                connection,
                server_hostname=config.BACKEND_HOSTNAME
            )

        except Exception:
            connection.close()
            raise

    # Send all request bytes
    def write_all(self, connection, data):
        sent = 0

        while sent < len(data):
            count = connection.write(data[sent:])

            if not count:
                raise RuntimeError("Request write failed")

            sent += count

    # Read the complete HTTP response
    def read_response(self, connection):
        response = bytearray()

        while True:
            chunk = connection.read(512)

            if not chunk:
                break

            response.extend(chunk)

            if len(response) > config.HTTPS_MAX_RESPONSE_SIZE:
                raise RuntimeError(
                    "Response size limit exceeded"
                )

        return response.decode()

    # Send a health check request
    def health_check(self):
        connection = None

        try:
            connection = self.connect()

            request = (
                "GET /health HTTP/1.0\r\n"
                "Host: " + config.BACKEND_HOSTNAME
                + "\r\n"
                "Connection: close\r\n"
                "\r\n"
            )

            self.write_all(
                connection, request.encode()
            )

            return self.read_response(connection)

        finally:
            if connection is not None:
                connection.close()

    # Send a JSON POST request
    def post(self, path, data, token=None):

        # Restrict requests to the device API
        if path != config.DEVICE_API_PATH:
            raise ValueError("Invalid API path")

        # Convert the request body to JSON bytes
        body = json.dumps(data).encode()

        # Reject oversized requests
        if len(body) > config.API_MAX_REQUEST_SIZE:
            raise ValueError("Request body too large")

        # Prepare the HTTP headers
        request = (
            "POST " + path + " HTTP/1.0\r\n"
            "Host: " + config.BACKEND_HOSTNAME
            + "\r\n"
            "Content-Type: application/json\r\n"
            "Content-Length: " + str(len(body))
            + "\r\n"
            "Connection: close\r\n"
        )

        # Add authentication when provided
        if token is not None:
            if (
                not isinstance(token, str)
                or not token
                or any(
                    character.isspace()
                    for character in token
                )
            ):
                raise ValueError("Invalid token format")

            request += (
                "Authorization: Bearer "
                + token + "\r\n"
            )

        request += "\r\n"

        connection = None

        try:
            # Establish verified TLS before sending data
            connection = self.connect()

            self.write_all(
                connection, request.encode()
            )

            self.write_all(connection, body)

            return self.read_response(connection)

        finally:
            if connection is not None:
                connection.close()