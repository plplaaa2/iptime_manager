# ipTIME Manager for Home Assistant

[🇺🇸 English Version](./README.md) | [🇰🇷 한국어 버전](./README.ko.md)

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
![version](https://img.shields.io/badge/version-v1.1.6-blue.svg?style=for-the-badge)
[![kofi](https://img.shields.io/badge/Ko--fi-Support%20Me-F16061?style=for-the-badge&logo=ko-fi)](https://ko-fi.com/plplaaa2)

Home Assistant integration for monitoring and controlling EFM ipTIME routers over your local network. No SNMP setup is required.

## Features

- Router information, firmware updates, WAN IP and DNS
- Wi-Fi switches and channel selection
- WAN/LAN link speed, packet activity and Internet Status
- WireGuard server control and latest peer handshake information
- EasyMesh controller settings for wired backhaul lock, dense deployment, RSSI threshold and steering level
- EasyMesh router mode and connected Agent count
- Individual device trackers for selected devices, grouped under one Device Presence device
- Security settings, GeoIP, port forwarding and UPnP
- DHCP reservation and port forwarding rule actions: list, add, update and delete on beta UI routers
- Night LED, scheduled reboot and a reboot button in Diagnostics

Available features depend on the router model and firmware.

## Installation

### HACS

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=plplaaa2&repository=iptime_manager)

Open the link above, install **ipTIME Manager** in HACS, and restart Home Assistant.

### Manual

Copy `custom_components/iptime_manager` into your Home Assistant `config/custom_components/` directory and restart Home Assistant.

## Setup

1. Open **Settings → Devices & services → Add integration**.
2. Search for **ipTIME Manager**.
3. Choose **Add a router** or **Add Device Presence**.
4. For a router, enter its address and administrator credentials. For Device Presence, select devices and name each sensor when available.

Device Presence can also be created before a router is configured, initially with no trackers. After adding a standalone router or EasyMesh controller, open Device Presence options to select devices and name each sensor. Each selected device gets its own named device tracker under the Device Presence device. Devices are checked across all configured routers, including Agents.

When adding a router, use its management address, for example `http://192.168.0.1`. Include the port if it uses a custom management port.

## Reading status

### Persistent notifications

New ipTIME Manager notifications follow the Home Assistant system language. Korean uses Korean text, and English is the default for other or unset languages. Security alerts explain what changed, its impact, and what to check if the change was unexpected.

### Port forwarding actions

Beta UI routers provide `iptime_manager.get_port_forward_rules`, `add_port_forward_rule`,
`update_port_forward_rule` and `delete_port_forward_rule`. Select the router with `config_entry_id`.
Get returns user `rules` and `upnp_rules`; use `response_variable` to receive the result.
Mutation actions optionally return the updated user rules.

Active additions require `name`, `protocol` (`tcp`/`udp`/`tcpudp`), `internal_ip`,
`external_port_start` and `internal_port_start`. Optional end ports define ranges of equal lengths.
A newly supplied start without an end selects a single port. Updates identify the existing rule by `name`,
preserve omitted fields and optionally rename it with `new_name`. Deletes require the existing `name`.
The router API has no separate rule description field.

```yaml
- action: iptime_manager.add_port_forward_rule
  data:
    config_entry_id: YOUR_ROUTER_CONFIG_ENTRY_ID
    name: Web server
    protocol: tcp
    internal_ip: 192.168.0.50
    external_port_start: 8080
    internal_port_start: 80
```

Actions validate names, LAN addresses and overlapping active user/UPnP ports for the same protocol,
serialize action changes per router and verify them by reading back the rules.
UPnP rules are only queried for responses and conflicts; fixed router rules cannot be edited or deleted.
GRE mapping edits are unsupported. Concurrent router UI or UPnP changes cannot be fully protected.

Add defaults to active. To create an inactive rule or disable an existing rule, provide only `name` and
`active: false`; mapping fields cannot accompany an inactive request, matching the router UI contract.
Use `active: true` to enable a rule, supplying its mapping if it has none. The existing switch controls
the global port forwarding feature independently of individual rule actions.

#### IP camera port forwarding

Admins can add `CAM01_ONVIF` (TCP) and `CAM01_RTSP` (TCP+UDP) in sequence.
Supply the camera IP and distinct external ports. The internal RTSP port defaults to 554.
This action does not scan for cameras. Use it only if you intend to expose camera services externally.

```yaml
- action: iptime_manager.add_camera_port_forward
  data:
    config_entry_id: YOUR_ROUTER_CONFIG_ENTRY_ID
    name: CAM01
    internal_ip: 192.168.0.50
    onvif_internal_port: 2020
    onvif_external_port: 12020
    rtsp_internal_port: 554
    rtsp_external_port: 10554
```

Matching active mappings are reused regardless of name. The optional response lists rule names
under `created` and `reused`. If the second write fails, the first rule remains in place.
Check the rules and retry with the same inputs to add only the missing mapping.

### DHCP reservation actions

Routers supporting the beta UI provide `iptime_manager.get_dhcp_reservations`,
`add_dhcp_reservation`, `update_dhcp_reservation` and `delete_dhcp_reservation`.
Select the router using `config_entry_id`. Changes require `mac`; add/update also require `ip`.
The optional `description` is preserved when omitted on update and cleared with an empty string.
Update keeps the existing MAC address.

Get returns a `reservations` list containing `mac`, `ip` and `description`:

```yaml
- action: iptime_manager.get_dhcp_reservations
  data:
    config_entry_id: YOUR_ROUTER_CONFIG_ENTRY_ID
  response_variable: dhcp
```

Add/update check reservation and connected-device IP conflicts, the LAN subnet and router address.
Failed reads prevent writes; changes are verified by reading the list again.
Offline static addresses and concurrent changes through the router UI cannot be fully protected.
Devices may need to renew their DHCP lease or reconnect to use a changed reservation.

- **WAN/LAN Port** shows the physical connection. **WAN/LAN Status** shows recent traffic activity; an idle device can be off.
- **Internet Status** checks external access from Home Assistant and assumes HA uses this router for Internet access. It is omitted in detected hub/AP mode; cabling-only hub setups may not be recognized.
- **WireGuard Last Handshake** shows the latest handshake time, which can update during a connection.

### Router maintenance actions

Home Assistant administrators can run these actions, and you can add them to automations. Select the controller or router in the automation editor. In YAML, replace the example `config_entry_id` values with the corresponding ipTIME Manager configuration entry IDs.

**Reboot one EasyMesh agent.** Select its controller with the beta UI and use the agent MAC address shown in the controller's EasyMesh tool.

```yaml
- action: iptime_manager.reboot_easymesh_agent
  data:
    config_entry_id: YOUR_CONTROLLER_CONFIG_ENTRY_ID
    mac: "02:11:22:33:44:55"
```

**Install firmware online.** Select a router with the beta UI. To run the action on a schedule, set a time trigger in your automation.

```yaml
- action: iptime_manager.install_firmware
  data:
    config_entry_id: YOUR_ROUTER_CONFIG_ENTRY_ID
  response_variable: firmware_update
```

The optional `firmware_update.status` is `started` after the router accepts the request, `up_to_date` if no newer version is available, `in_progress` during an upgrade, or `start_pending` while awaiting status confirmation for a recent start request. Check the Firmware Version sensor after the router reconnects to confirm installation.

See the [changelog](custom_components/iptime_manager/CHANGELOG.md) for release and development changes.

## Support

Report issues through [GitHub Issues](https://github.com/plplaaa2/iptime_manager/issues), including your router model, firmware and Home Assistant version. Remove credentials from logs before sharing them.

[Support this project on Ko-fi](https://ko-fi.com/plplaaa2)

## License

[MIT](LICENSE)
