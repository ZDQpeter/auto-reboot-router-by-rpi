# Auto-Reboot Router by Raspberry Pi

A Python script that periodically triggers a reboot of a router from a Raspberry Pi at a configured interval (default: every 24 hours).

## Features

- **Periodic reboot execution**: Automatically reboot router at fixed intervals
- **Multiple reboot methods**: SSH, Web API, or GPIO power relay
- **Configurable interval**: Set any reboot period (1 day, 1 week, etc.)
- **Logging**: Detailed logs to file and console
- **Graceful shutdown**: Proper signal handling for clean exits

## Prerequisites

- Raspberry Pi (any model with Python 3.7+)
- Network connectivity to the router
- Python 3.7 or higher

## Installation

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/auto-reboot-router-by-rpi.git
cd auto-reboot-router-by-rpi
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

Note: `RPi.GPIO` is only required if using GPIO method. On non-Raspberry Pi systems, you can install without it.

## Configuration

Edit `router_config.ini` to configure the script:

### Router Settings
- `ip_address`: Router IP address (default: 192.168.1.1)
- `username`: Router login username (default: admin)
- `password`: Router login password (default: admin)
- `reboot_method`: Method to trigger reboot
  - `ssh`: Execute reboot command via SSH
  - `web`: Use router's web API
  - `gpio`: Power cycle via GPIO relay
- `reboot_interval`: Seconds between reboots
  - `86400` = 1 day (default)
  - `172800` = 2 days
  - `604800` = 1 week
  - `2592000` = 30 days

### GPIO Settings (if using GPIO method)
- `enabled`: Set to True to enable GPIO control
- `pin`: BCM GPIO pin number for relay (default: 17)

## Usage

### Continuous Periodic Reboots

Run the script in continuous mode:

```bash
sudo python3 main.py
```

The script will wait for the configured interval, then reboot the router, and repeat indefinitely.

### Manual Single Reboot

For manual reboot or use in cron jobs:

```bash
sudo python3 -c "from main import RouterRebootManager; RouterRebootManager().run_once()"
```

### Run as Systemd Service

1. Create service file:
```bash
sudo nano /etc/systemd/system/router-reboot.service
```

2. Add the following content:
```ini
[Unit]
Description=Auto-Reboot Router by Raspberry Pi
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/auto-reboot-router-by-rpi
ExecStart=/usr/bin/python3 /home/pi/auto-reboot-router-by-rpi/main.py
Restart=always
RestartSec=10
StandardOutput=inherit
StandardError=inherit

[Install]
WantedBy=multi-user.target
```

3. Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable router-reboot.service
sudo systemctl start router-reboot.service
```

4. Check status:
```bash
sudo systemctl status router-reboot.service
journalctl -u router-reboot.service -f
```

### Run with Cron

To trigger a reboot at a specific time each day:

```bash
0 3 * * * /usr/bin/python3 /path/to/main.py run_once
```

This example reboots at 3 AM daily.

## Reboot Methods

### SSH Method
- Connects to router via SSH
- Executes `reboot` command
- Works with OpenWrt, DD-WRT, and standard router interfaces
- **Requires**: SSH access enabled on router

### Web API Method
- Sends HTTP request to router's web interface
- Works with routers that expose reboot API
- Example configured for generic routers
- **Requires**: Router web interface accessible

### GPIO Method
- Controls a relay circuit via GPIO pin
- Simulates power button press or cuts power to router
- Most reliable physical reboot method
- **Requires**: GPIO relay hardware circuit connected

## Hardware Setup (GPIO Method)

To use GPIO power cycling, you need:

1. **Relay Module**: 5V relay module compatible with Raspberry Pi
2. **Wiring**: See [GPIO_RELAY_SETUP.md](GPIO_RELAY_SETUP.md) for detailed instructions

## Logging

Logs are written to:
- File: `/var/log/router_reboot.log`
- Console: Displayed to stdout

View logs:
```bash
sudo tail -f /var/log/router_reboot.log
```

## Troubleshooting

**Script can't import RPi.GPIO**:
- Install it separately: `pip install RPi.GPIO`
- Or disable GPIO in config if not needed

**Permission denied for GPIO**:
- Run script with sudo: `sudo python3 main.py`

**Router not rebooting via SSH**:
- Enable SSH on router
- Check router credentials in config
- Verify router IP is correct
- Test SSH manually: `ssh admin@192.168.1.1`

**Can't write to log file**:
- Ensure directory exists: `sudo mkdir -p /var/log`
- Check permissions: `sudo chmod 755 /var/log`

## License

MIT License

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
