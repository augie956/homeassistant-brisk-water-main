"""Constants for the Brisk Water integration."""

from __future__ import annotations

DOMAIN = "brisk_water"

CONF_MAC_ADDRESS = "mac_address"
CONF_DEVICE_MODEL = "device_model"

DEFAULT_DEVICE_MODEL = "BSK_BR"
DEFAULT_SCAN_INTERVAL_SECONDS = 15

API_BASE_URL = "http://interface.briskworld.com"
API_GET_STATE_PATH = "/devSta/getState/app"
API_SET_VALVE_PATH = "/devSta/setValve/app"

USER_AGENT = "BriskWater/1.8.6 (iPhone; iOS 17.5.1; Scale/3.00)"
API_TIMEOUT_SECONDS = 15
