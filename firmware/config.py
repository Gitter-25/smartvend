
# SmartVend device configuration

# Product selection buttons
BUTTON_1_PIN = 4
BUTTON_2_PIN = 5

# PN532 RFID reader configuration
I2C_ID = 0
I2C_SDA_PIN = 8
I2C_SCL_PIN = 9
I2C_FREQUENCY = 100000
PN532_ADDRESS = 0x24

# Onboard RGB LED configuration
LED_PIN = 48
LED_BRIGHTNESS = 20

# Product slot assignments
SLOT_1 = 1
SLOT_2 = 2

# Timing configuration
BUTTON_DEBOUNCE_MS = 50
RFID_TIMEOUT_MS = 30000
SELECTION_TIMEOUT_MS = 30000
SESSION_RESET_TIMEOUT_MS = 30000

# Device heartbeat interval
HEARTBEAT_INTERVAL_MS = 30000

# Network request timeout
REQUEST_TIMEOUT_SECONDS = 10

# Wi-Fi connection settings
WIFI_TIMEOUT_MS = 30000
WIFI_MAX_ATTEMPTS = 3
WIFI_RETRY_DELAY_MS = 3000

# Wi-Fi monitoring settings
WIFI_CHECK_INTERVAL_MS = 5000

# Time synchronization configuration
NTP_HOST = "pool.ntp.org"
NTP_MAX_ATTEMPTS = 3
NTP_RETRY_DELAY_SECONDS = 3
NTP_TIMEOUT_SECONDS = 5

# Backend HTTPS configuration
# Load the network-specific backend address
from network_settings import BACKEND_IP
BACKEND_PORT = 8443
BACKEND_HOSTNAME = "smartvend.local"

# Certificate configuration
CA_CERT_FILE = "ca.der"

# HTTPS connection settings
HTTPS_TIMEOUT_SECONDS = 10
HTTPS_MAX_RESPONSE_SIZE = 8192

# SmartVend device API configuration
DEVICE_API_PATH = "/api/device-vending"

# Maximum API request body size
API_MAX_REQUEST_SIZE = 4096

# Connection recovery configuration
CONNECTION_MAX_ATTEMPTS = 3
CONNECTION_RETRY_DELAY_SECONDS = 3