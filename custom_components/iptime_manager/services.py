"""Home Assistant actions for managing ipTIME routers."""

import voluptuous as vol
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service

from .const import DOMAIN, is_presence_list_entry
from .port_forward import port_number


# Summary: Convert valid HA number selector values into exact integer ports.
# Related files: port_forward.py, services.yaml.
def validate_port(value):
    try:
        return port_number(value)
    except ValueError as err:
        raise vol.Invalid(str(err)) from err


# Summary: Require admin access for router actions and preserve response modes.
# Related files: __init__.py, dhcp.py, port_forward.py, api.py, services.yaml, translations/*.json.
def async_register_services(hass):
    async def handle(call):
        entry_id = call.data["config_entry_id"]
        entry = hass.config_entries.async_get_entry(entry_id)
        coordinator = hass.data.get(DOMAIN, {}).get(entry_id)
        if entry is None or entry.domain != DOMAIN or is_presence_list_entry(entry.data) or coordinator is None:
            raise HomeAssistantError("Select a loaded ipTIME router configuration")
        operation = call.service.split("_", 1)[0]
        try:
            # Summary: Dispatch firmware, EasyMesh and port forwarding actions to the selected router.
            # Related files: api.py, port_forward.py, services.yaml.
            if call.service == "install_firmware":
                return await coordinator.api.async_install_firmware()
            if call.service == "reboot_easymesh_agent":
                await coordinator.api.async_reboot_easymesh_agent(call.data["mac"])
                return None
            if "port_forward" in call.service:
                values = {key: value for key, value in call.data.items() if key != "config_entry_id"}
                if call.service == "add_camera_port_forward":
                    return await coordinator.api.port_forward.add_camera(**values)
                return await coordinator.api.port_forward.execute(operation, **values)
            return await coordinator.api.dhcp.execute(
                operation, call.data.get("mac"), call.data.get("ip"),
                call.data.get("description"),
            )
        except (ValueError, TypeError, KeyError) as err:
            raise HomeAssistantError(str(err)) from err

    # Summary: Expose agent reboot as an admin action without an entity.
    # Related files: api.py, services.yaml, translations/*.json.
    async_register_admin_service(
        hass, DOMAIN, "reboot_easymesh_agent", handle,
        schema=vol.Schema({vol.Required("config_entry_id"): cv.string, vol.Required("mac"): cv.string}),
    )

    # Summary: Expose firmware installation as an admin action with an optional start status.
    # Related files: api.py, services.yaml, translations/*.json.
    async_register_admin_service(
        hass, DOMAIN, "install_firmware", handle,
        schema=vol.Schema({vol.Required("config_entry_id"): cv.string}),
        supports_response=SupportsResponse.OPTIONAL,
    )

    for operation in ("get", "add", "update", "delete"):
        fields = {vol.Required("config_entry_id"): cv.string}
        if operation != "get":
            fields[vol.Required("mac")] = cv.string
        if operation in ("add", "update"):
            fields[vol.Required("ip")] = cv.string
            fields[vol.Optional("description")] = cv.string
        name = "get_dhcp_reservations" if operation == "get" else f"{operation}_dhcp_reservation"
        async_register_admin_service(
            hass, DOMAIN, name, handle, schema=vol.Schema(fields),
            supports_response=SupportsResponse.ONLY if operation == "get" else SupportsResponse.OPTIONAL,
        )

    # Summary: Register paired camera rules without running network discovery.
    # Related files: port_forward.py, services.yaml, translations/*.json.
    async_register_admin_service(
        hass, DOMAIN, "add_camera_port_forward", handle,
        schema=vol.Schema({
            vol.Required("config_entry_id"): cv.string,
            vol.Required("name"): cv.string,
            vol.Required("internal_ip"): cv.string,
            vol.Required("onvif_internal_port"): validate_port,
            vol.Required("onvif_external_port"): validate_port,
            vol.Optional("rtsp_internal_port", default=554): validate_port,
            vol.Required("rtsp_external_port"): validate_port,
        }),
        supports_response=SupportsResponse.OPTIONAL,
    )

    # Summary: Restrict rule access to admins; optional update fields preserve existing values.
    # Related files: port_forward.py, services.yaml, translations/*.json.
    for operation in ("get", "add", "update", "delete"):
        fields = {vol.Required("config_entry_id"): cv.string}
        if operation != "get":
            fields[vol.Required("name")] = cv.string
        if operation in ("add", "update"):
            fields[vol.Optional("active")] = cv.boolean
            fields[vol.Optional("protocol")] = vol.In(("tcp", "udp", "tcpudp"))
            fields[vol.Optional("internal_ip")] = cv.string
            for field in ("external_port_start", "external_port_end", "internal_port_start", "internal_port_end"):
                fields[vol.Optional(field)] = validate_port
        if operation == "update":
            fields[vol.Optional("new_name")] = cv.string
        name = "get_port_forward_rules" if operation == "get" else f"{operation}_port_forward_rule"
        async_register_admin_service(
            hass, DOMAIN, name, handle, schema=vol.Schema(fields),
            supports_response=SupportsResponse.ONLY if operation == "get" else SupportsResponse.OPTIONAL,
        )
