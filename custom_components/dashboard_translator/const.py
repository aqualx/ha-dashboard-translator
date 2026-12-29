"""Constants for Dashboard Translator."""

DOMAIN = "dashboard_translator"
STORAGE_VERSION = 1
STORAGE_KEY = DOMAIN

PANEL_URL_PATH = "dashboard-translator"
PANEL_TITLE = "Dashboard Translator"
PANEL_ICON = "mdi:translate"
STATIC_URL_PATH = f"/{DOMAIN}_static"

CONF_DEBOUNCE_SECONDS = "debounce_seconds"
CONF_AUTO_SYNC_DEFAULT = "auto_sync_default"
CONF_SIDEBAR_TITLE = "sidebar_title"
CONF_SHOW_IN_SIDEBAR = "show_in_sidebar"
CONF_DELETE_DATA_ON_UNINSTALL = "delete_data_on_uninstall"

DEFAULT_DEBOUNCE_SECONDS = 2
DEFAULT_AUTO_SYNC = True
DEFAULT_SIDEBAR_TITLE = PANEL_TITLE
DEFAULT_SHOW_IN_SIDEBAR = True
DEFAULT_DELETE_DATA_ON_UNINSTALL = False

SERVICE_SYNC = "sync"
ATTR_TARGET = "target"
