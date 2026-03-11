#!/bin/bash
# Setup script for Auto-Reboot Router by Raspberry Pi

set -e

echo "======================================"
echo "Auto-Reboot Router Setup"
echo "======================================"

# Check if running on Raspberry Pi
if ! grep -q BCM /proc/cpuinfo 2>/dev/null; then
    echo "WARNING: This doesn't appear to be a Raspberry Pi"
    echo "Continuing anyway..."
fi

# Check if running as root
if [[ $EUID -ne 0 ]]; then
    echo "ERROR: This script must be run with sudo"
    exit 1
fi

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo ""
echo "1. Creating log directory..."
mkdir -p /var/log
chmod 755 /var/log
echo "✓ Log directory ready"

echo ""
echo "2. Installing Python dependencies..."
pip install -r "$SCRIPT_DIR/requirements.txt" || pip3 install -r "$SCRIPT_DIR/requirements.txt"
echo "✓ Dependencies installed"

echo ""
echo "3. Setting up configuration file..."
if [ ! -f "$SCRIPT_DIR/router_config.ini" ]; then
    echo "ERROR: router_config.ini not found!"
    exit 1
fi

echo "Please edit the configuration file with your router details:"
echo "  $SCRIPT_DIR/router_config.ini"
echo ""
read -p "Press Enter when configuration is ready, or Ctrl+C to exit..."

echo ""
echo "4. Setting up systemd service..."
read -p "Do you want to install as a systemd service? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Get current user
    CURRENT_USER=$(who | awk '{print $1}' | head -1)
    
    cat > /etc/systemd/system/router-reboot.service << EOF
[Unit]
Description=Auto-Reboot Router by Raspberry Pi
After=network.target

[Service]
Type=simple
User=$CURRENT_USER
WorkingDirectory=$SCRIPT_DIR
ExecStart=/usr/bin/python3 $SCRIPT_DIR/main.py
Restart=always
RestartSec=10
StandardOutput=inherit
StandardError=inherit

[Install]
WantedBy=multi-user.target
EOF
    
    systemctl daemon-reload
    echo "✓ Systemd service created"
    
    read -p "Do you want to enable and start the service now? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        systemctl enable router-reboot.service
        systemctl start router-reboot.service
        echo "✓ Service enabled and started"
        
        echo ""
        echo "To monitor the service:"
        echo "  sudo systemctl status router-reboot.service"
        echo "  sudo journalctl -u router-reboot.service -f"
    fi
fi

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "To manually run the script:"
echo "  python3 $SCRIPT_DIR/main.py"
echo ""
echo "To view logs:"
echo "  tail -f /var/log/router_reboot.log"
echo ""
