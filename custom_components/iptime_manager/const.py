from homeassistant.const import Platform

DOMAIN = 'iptime_manager'

PLATFORMS: list[Platform] = [
    Platform.DEVICE_TRACKER,
    Platform.SENSOR,
    Platform.BUTTON,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.NUMBER,
]

PRESENCE_LIST_PLATFORMS: list[Platform] = [Platform.DEVICE_TRACKER]

CONF_URL = 'iptime_url'
CONF_ENTRY_TYPE = 'entry_type'
ENTRY_TYPE_ROUTER = 'router'
ENTRY_TYPE_PRESENCE_LIST = 'presence_list'
CONF_ID = 'iptime_id'
CONF_PASSWORD = 'iptime_pw'
CONF_TARGET = 'targets'
CONF_NAME = 'name'

# Summary: Keep legacy presence entries recognizable after the display rename.
# Related files: __init__.py, config_flow.py, device_tracker.py.
PRESENCE_NAME = "Device Presence"
LEGACY_PRESENCE_NAME = "Home Presence"


def is_presence_list_entry(entry_data: dict[str, object]) -> bool:
    """Recognize current and older Device Presence config entries."""
    if entry_data.get(CONF_ENTRY_TYPE) == ENTRY_TYPE_PRESENCE_LIST:
        return True
    return CONF_URL not in entry_data and (
        CONF_TARGET in entry_data
        or entry_data.get(CONF_NAME) in (LEGACY_PRESENCE_NAME, PRESENCE_NAME)
        or "device_names" in entry_data
    )


CONF_MAC = 'mac'
DEFAULT_INTERVAL = 5

HOSTINFO_URN = '/login/hostinfo2.cgi'
LOGIN_URN = '/sess-bin/login_handler.cgi'
LOGIN_NEW_URN = '/login/login.cgi'
LOGOUT_URN = '/sess-bin/login_session.cgi?logout=1'
WLAN_2G_URN = '/sess-bin/timepro.cgi?tmenu=iframe&smenu=macauth_pcinfo_status&bssidx=0'
WLAN_5G_URN = '/sess-bin/timepro.cgi?tmenu=iframe&smenu=macauth_pcinfo_status&bssidx=65536'
MESH_URN = '/sess-bin/timepro.cgi?tmenu=wirelessconf&smenu=easymesh'
M_LOGIN_URN = '/m_handler.cgi'
M_LOGOUT_URN = '/m_login.cgi?logout=1'
M_WLAN_2G_URN = '/cgi/iux_get.cgi?tmenu=wirelessconf&smenu=macauth&act=status&wlmode=2g&bssidx=0'
M_WLAN_5G_URN = '/cgi/iux_get.cgi?tmenu=wirelessconf&smenu=macauth&act=status&wlmode=5g&bssidx=65536'
M_MESH_URN = '/cgi/iux_get.cgi?tmenu=sysconf&smenu=info&act=status'
MESH_STATION_URN = '/easymesh/api.cgi?key=topology'
BETA_UI_URN = '/ui/'
BETA_SERVICE_URN = '/cgi/service.cgi'
TIME_OUT = 5
CONF_CONSIDER_HOME = 'consider_home'
DEFAULT_CONSIDER_HOME = 180 # 기본값 3분 (초 단위)
CONF_RSSI_LIMIT = 'rssi_limit'
DEFAULT_RSSI_LIMIT = -81
CONF_SCAN_INTERVAL = 'scan_interval'
CONF_DEVICE_MODE = 'device_mode'
DEVICE_MODE_AUTO = 'auto'
DEVICE_MODE_SINGLE = 'single'
DEVICE_MODE_CONTROLLER = 'controller'
DEVICE_MODE_AGENT = 'agent'
DEFAULT_DEVICE_MODE = DEVICE_MODE_AUTO
DEFAULT_SCAN_INTERVAL = 5 # 기본값 5초 (초 단위)
