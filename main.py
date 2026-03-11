# =============================================================================
# Auto-Reboot Router by Raspberry Pi
# This script monitors network connectivity and automatically reboots a router
# when the connection is lost or becomes unstable. It uses a Raspberry Pi to
# periodically trigger a reboot on the router.
# =============================================================================

import os
import subprocess
import time
import logging
import requests
import paramiko
from datetime import datetime, timedelta
from configparser import ConfigParser
import signal
import sys

# Configure logging
log_dir = os.path.expanduser('~/router_reboot_logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'router_reboot.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
logger.info(f"Logging to {log_file}")


class RouterRebootManager:
    """
    Manages periodic router reboot operations via multiple methods:
    - SSH command execution
    - Web API calls
    - GPIO power relay control
    """

    def __init__(self, config_file='router_config.ini'):
        """Initialize the router reboot manager with configuration."""
        self.config = self.load_config(config_file)
        self.router_ip = self.config.get('router', 'ip_address', fallback='192.168.1.1')
        self.router_user = self.config.get('router', 'username', fallback='admin')
        self.router_password = self.config.get('router', 'password', fallback='admin')
        self.reboot_method = self.config.get('router', 'reboot_method', fallback='ssh')
        self.reboot_interval = int(self.config.get('router', 'reboot_interval', fallback='86400'))  # 24 hours default
        
        # GPIO setup (optional)
        self.use_gpio = self.config.getboolean('gpio', 'enabled', fallback=False)
        if self.use_gpio:
            import RPi.GPIO as GPIO
            self.GPIO = GPIO
            self.gpio_pin = int(self.config.get('gpio', 'pin', fallback='17'))
            self.GPIO.setmode(self.GPIO.BCM)
            self.GPIO.setup(self.gpio_pin, self.GPIO.OUT)
            self.GPIO.output(self.gpio_pin, self.GPIO.LOW)
            logger.info(f"GPIO initialized on pin {self.gpio_pin}")

    @staticmethod
    def load_config(config_file):
        """Load configuration from INI file."""
        config = ConfigParser()
        if os.path.exists(config_file):
            config.read(config_file)
            logger.info(f"Configuration loaded from {config_file}")
        else:
            logger.warning(f"Configuration file {config_file} not found. Using defaults.")
            # Create default config
            RouterRebootManager.create_default_config(config_file)
        return config

    @staticmethod
    def create_default_config(config_file):
        """Create a default configuration file."""
        config = ConfigParser()
        
        config['router'] = {
            'ip_address': '192.168.1.1',
            'username': 'admin',
            'password': 'admin',
            'reboot_method': 'ssh',  # Options: ssh, web, gpio
            'reboot_cooldown': '3600'
        }
        
        config['network'] = {
            'check_interval': '300',
            'max_failures': '3',
            'ping_target': '8.8.8.8'
        }
        
        config['gpio'] = {
            'enabled': 'False',
            'pin': '17'
        }
        
        with open(config_file, 'w') as f:
            config.write(f)
        logger.info(f"Default configuration created at {config_file}")

    def reboot_router_ssh(self):
        """Reboot router using SSH command."""
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            logger.info(f"Attempting SSH connection to router at {self.router_ip}")
            ssh.connect(
                self.router_ip,
                username=self.router_user,
                password=self.router_password,
                timeout=10
            )
            
            # Execute reboot command (common for OpenWrt/DD-WRT)
            stdin, stdout, stderr = ssh.exec_command('reboot')
            stdout.channel.set_combine_stderr(True)
            
            logger.info("Reboot command sent via SSH")
            ssh.close()
            return True
            
        except Exception as e:
            logger.error(f"SSH reboot failed: {e}")
            return False

    def reboot_router_web(self):
        """Reboot router using web API."""
        try:
            # Example for TP-Link routers (adjust endpoint as needed)
            reboot_url = f'http://{self.router_ip}/cgi-bin/luci'
            
            session = requests.Session()
            session.auth = (self.router_user, self.router_password)
            
            # Login and send reboot command
            response = session.post(
                reboot_url,
                data={'reboot': '1'},
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("Reboot command sent via Web API")
                return True
            else:
                logger.error(f"Web reboot failed with status {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Web reboot failed: {e}")
            return False

    def reboot_router_gpio(self):
        """Reboot router using GPIO power relay."""
        try:
            if not self.use_gpio:
                logger.error("GPIO not enabled in configuration")
                return False
            
            logger.info(f"Toggling GPIO pin {self.gpio_pin} to power cycle router")
            
            # Power off
            self.GPIO.output(self.gpio_pin, self.GPIO.HIGH)
            time.sleep(5)
            
            # Power on
            self.GPIO.output(self.gpio_pin, self.GPIO.LOW)
            
            logger.info("Router power cycled via GPIO relay")
            return True
            
        except Exception as e:
            logger.error(f"GPIO reboot failed: {e}")
            return False

    def trigger_reboot(self):
        """Trigger router reboot using configured method."""
        logger.warning("Triggering router reboot...")
        
        if self.reboot_method == 'ssh':
            success = self.reboot_router_ssh()
        elif self.reboot_method == 'web':
            success = self.reboot_router_web()
        elif self.reboot_method == 'gpio':
            success = self.reboot_router_gpio()
        else:
            logger.error(f"Unknown reboot method: {self.reboot_method}")
            return False
        
        if success:
            logger.info("Router reboot initiated successfully")
            return True
        
        return False

    def run_periodic_reboot(self):
        """Run periodic router reboots at configured interval."""
        logger.info(f"Starting periodic reboot scheduler (interval: {self.reboot_interval} seconds = {self.reboot_interval/3600:.1f} hours)")
        
        try:
            while True:
                logger.info(f"Next reboot scheduled in {self.reboot_interval} seconds ({self.reboot_interval/3600:.1f} hours)")
                time.sleep(self.reboot_interval)
                self.trigger_reboot()
                
        except KeyboardInterrupt:
            logger.info("Periodic reboot stopped by user")
            self.cleanup()
            sys.exit(0)

    def run_once(self):
        """Run a single reboot immediately."""
        logger.info("Triggering immediate router reboot")
        self.trigger_reboot()


    def cleanup(self):
        """Clean up resources."""
        if self.use_gpio:
            logger.info("Cleaning up GPIO...")
            self.GPIO.cleanup()


def main():
    """Main entry point."""
    # Handle signals for graceful shutdown
    manager = RouterRebootManager()
    
    def signal_handler(sig, frame):
        logger.info("Received signal to shutdown")
        manager.cleanup()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start periodic reboot scheduler
    manager.run_periodic_reboot()


if __name__ == '__main__':
    main()




