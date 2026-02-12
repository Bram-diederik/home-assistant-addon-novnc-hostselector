# VNC Worker

The **VNC Worker** is the engine that runs the noVNC bridge. It monitors the shared configuration and automatically switches the VNC stream without requiring a restart of the add-on.

## Technical Details
- **Base Image:** Alpine Linux with Python3 and noVNC.
- **Port:** Uses internal port `8080` for the WebSockets bridge.
- **Dynamic Switching:** A background loop checks `/share/vnc_target.txt` every 2 seconds. If the content changes, the `websockify` process is restarted with the new target.

## Setup
1. Ensure the **VNC Controller** add-on is installed.
2. Start this add-on.
3. On first run, if no target is found, it defaults to `192.168.5.82:5903`.

