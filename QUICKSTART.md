# Quick Start Guide

Get the periodic router reboot script running in 5 minutes.

## 1. Prerequisites

- Raspberry Pi with network access
- SSH access to your router (for SSH method) OR GPIO relay hardware
- Python 3.7+

## 2. Clone and Install

```bash
git clone https://github.com/yourusername/auto-reboot-router-by-rpi.git
cd auto-reboot-router-by-rpi

# Install dependencies
pip install -r requirements.txt
```

## 3. Configure

Edit `router_config.ini` with your router details:

```bash
nano router_config.ini
```

### For SSH Method (Easiest)
```ini
[router]
ip_address = 192.168.1.1
username = admin
password = admin
reboot_method = ssh
reboot_interval = 86400  # 1 day in seconds
```

### For Web API Method
```ini
[router]
ip_address = 192.168.1.1
username = admin
password = admin
reboot_method = web
reboot_interval = 86400  # 1 day in seconds
```

### For GPIO Power Relay
See [GPIO_RELAY_SETUP.md](GPIO_RELAY_SETUP.md) for hardware setup, then:

```ini
[router]
reboot_method = gpio
reboot_interval = 86400  # 1 day in seconds

[gpio]
enabled = True
pin = 17
```

## 4. Test

Run once to verify it works:

```bash
sudo python3 -c "from main import RouterRebootManager; RouterRebootManager().run_once()"
```

## 5. Deploy

### Option A: Systemd Service (Recommended)

```bash
sudo bash setup.sh
```

Follow the prompts to install as a service.

Then manage with:
```bash
sudo systemctl start router-reboot.service
sudo systemctl status router-reboot.service
sudo journalctl -u router-reboot.service -f
```

### Option B: Cron Job

For example, reboot at 3 AM daily:

```bash
sudo crontab -e
```

Add:
```
0 3 * * * /usr/bin/python3 /home/pi/auto-reboot-router-by-rpi/main.py run_once
```

Clear the `reboot_interval` in config or use a very large value to prevent the daemon from running simultaneously.

### Option C: Continuous Process

```bash
sudo python3 main.py &
```

The script will reboot the router every `reboot_interval` seconds.

## 6. Configure Interval

Edit `router_config.ini` to change the reboot period:

```ini
[router]
# Common intervals (in seconds):
# 3600 = 1 hour
# 86400 = 1 day (default)
# 172800 = 2 days
# 604800 = 1 week
reboot_interval = 86400
```

## 7. Monitor

View logs:
```bash
sudo tail -f /var/log/router_reboot.log
```

Check systemd status:
```bash
sudo systemctl status router-reboot.service
```

## Next Steps

- Adjust `reboot_interval` in config for desired period
- Set up log rotation: `sudo nano /etc/logrotate.d/router-reboot`
- See [README.md](README.md) for full documentation

## Troubleshooting

**Can't connect via SSH?**
- SSH must be enabled on your router
- Try manually: `ssh admin@192.168.1.1`
- Check credentials in config

**Script fails to start?**
- Check dependencies: `pip list | grep -E "paramiko|requests|RPi"`
- Verify Python version: `python3 --version` (need 3.7+)
- Check file permissions: `ls -la main.py`

**Errors in the logs?**
- Check `/var/log/router_reboot.log`
- Verify router IP is correct and reachable: `ping 192.168.1.1`
- Test credentials are correct

**GPIO relay not working?**
- See [GPIO_RELAY_SETUP.md](GPIO_RELAY_SETUP.md)
- Test GPIO: `gpio mode 17 out && gpio write 17 1`

## Configuration Intervals

| Interval | Value (seconds) | Use Case |
|----------|---|---|
| 1 hour | 3600 | Testing/troubleshooting |
| 1 day | 86400 | Daily reboot (default) |
| 2 days | 172800 | Every other day |
| 3 days | 259200 | Every 3 days |
| 1 week | 604800 | Weekly reboot |
| 30 days | 2592000 | Monthly reboot |

Good luck! 🚀
