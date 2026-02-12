# VNC Controller

The **VNC Controller** provides a web interface to dynamically select which VNC target the worker should connect to. It saves the selection to a shared file and redirects the user to the VNC viewer.

## How it works
1. You enter an IP and Port in the Controller UI.
2. The controller writes this to `/share/vnc_target.txt`.
3. The controller keeps a history of the last 16 connections.
4. After saving, it redirects you to the `target_ingress_path` (the VNC Worker).

## Configuration

| Option | Type | Description |
| :--- | :--- | :--- |
| `target_ingress_path` | string | The Ingress URL of your VNC Worker addon (e.g., `/api/hassio_ingress/vnc_worker/`). |

## Usage
Open the Web UI of this add-on. You can either:
- Manually enter an IP and Port.
- Click on a "Recent Connection" card to quickly reconnect to a previous host.

> **Note:** This add-on requires the `/share` folder to be accessible to communicate with the VNC Worker.

## Deep Linking (GET Commands)
You can trigger a connection change directly via URL parameters. This is useful for creating shortcuts in Home Assistant dashboards.

**Format:**
`http://<your-ha-ip>:8123/api/hassio_ingress/vnc_controller/?ip=<TARGET_IP>&port=<TARGET_PORT>`

**Example:**
If you want to connect to a machine at `192.168.1.100` on port `5901`:
`?ip=192.168.1.100&port=5901`

### Dashboard Example (Button Card)
To create a quick-connect button in your Lovelace UI:

```yaml
type: button
name: Connect to Server 1
icon: mdi:monitor
tap_action:
  action: url
  url_path: /api/hassio_ingress/vnc_controller/?ip=192.168.1.100&port=5901
```
