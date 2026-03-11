# GPIO Relay Hardware Setup Guide

## Overview

The GPIO relay method allows your Raspberry Pi to physically power-cycle the router using a relay module connected to GPIO pins.

## Components Needed

- **Relay Module**: 5V relay module (commonly available)
- **Jumper Wires**: Male-to-female or female-to-female
- **Optocoupler Relay** (recommended): GY-ILL120 or similar for isolation
- **Power Supply**: 5V for the relay coil

## Raspberry Pi GPIO Pinout

```
           Pi Power
             |²⁶|²⁵|
             |²⁴|²³|
             |²²|²¹|
          GND|²⁰|¹⁹|
             |¹⁸|¹⁷| ← GPIO17 (Default in config)
             |¹⁶|¹⁵|
             |¹⁴|¹³|
          GND|¹²|¹¹|
             |¹⁰|⁹ |
          GND|⁸ |⁷ |
             |⁶ |⁵ |
             |⁴ |³ |
          GND|² |¹ |
           |5V|3V3|
```

## Basic Wiring (Simple Relay)

```
┌─────────────────────────┐
│   5V Relay Module       │
│                         │
│  Signal Pin  ← GPIO17   │
│  GND         ← Pi GND   │
│  Relay NO ───┐          │
│  Relay COM ──┤ Control  │
│  Relay C ──┐ │ Router   │
└────────────┼─┼──────────┘
    Router Power Circuit
    (See below)
```

## Wiring Diagram: Power Cycle Control

### Option 1: Simulate Power Button (Recommended)

```
┌──────────────────────┐
│   Relay Contacts     │
└──────────────────────┘
         │
    ┌────┴─────┐
    │           │
    │    NO    COM
    │     │     │
    └─────┼─────┼──────┐
          │     │      │
        ┌─┴──┬──┴──┐   │
        │    │     │   │
     Router Power Button Circuit
        │    │     │   │
        └────┴─────┘   │
             │         │
          When relay closes, it shorts
          the power button pins, 
          rebooting the router
```

### Option 2: Cut Power (More Forceful)

```
┌─────────────────────────────────┐
│   Router Power Supply (12V)      │
├─────────────────────────────────┤
│ Positive Wire                   │
└────────────┬────────────────────┘
             │
          ┌──┴──┐
          │     │
       COM  (through relay)
          │     │
          │     │ NO
      ┌───┴─────┴────┐
      │               │
      └─── To Router Positive Input
```

## Step-by-Step Setup

1. **Power off everything** - Unplug Raspberry Pi and router

2. **Connect relay to Pi**:
   - Relay Signal pin → GPIO 17 (or configured pin)
   - Relay GND → Pi GND (pin 6, 9, 14, 20, 25, 30, 34, or 39)
   - Relay VCC → 5V (pin 2 or 4) if relay needs power

3. **Locate power button circuit** on router (or use secondary power circuit):
   - Carefully locate power button contacts (usually small pads on PCB)
   - OR locate power input wires

4. **Connect relay to router circuit**:
   - Relay NO (Normally Open) → 1st contact
   - Relay COM (Common) → 2nd contact

5. **Enable GPIO in config**:
```ini
[gpio]
enabled = True
pin = 17
```

6. **Test the relay** (before installation):
   - Power up Pi and router separately
   - Run: `python3 main.py`
   - Relay should click when triggered
   - Router should reboot

## Pinout Reference

| Function | Alternative Pins |
|----------|-----------------|
| GPIO17   | 17, 27          |
| Ground   | 6, 9, 14, 20, 25, 30, 34, 39 |
| 5V       | 2, 4            |
| 3.3V     | 1, 17           |

## Relay Module Pin Descriptions

| Pin | Function |
|-----|----------|
| VCC | 5V Power (for relay coil) |
| GND | Ground |
| IN1 | Signal input (connect to GPIO) |
| NO  | Normally Open contact |
| COM | Common contact |
| NC  | Normally Closed contact (unused) |

## Safety Considerations

⚠️ **Important**: When working with router power circuits:

1. **Always power off** everything before wiring
2. **Test with multimeter** before connecting
3. **Use insulated wires** to prevent shorts
4. **Keep relay away** from water/liquids
5. **Ensure relay rating** matches circuit current (typically 5-10A for home use)
6. **Consider using an optocoupler** relay for electrical isolation
7. **Apply hot glue** over connections to prevent accidental contact

## Testing

```bash
# Test GPIO relay (with router powered off initially)
python3 -c "
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setup(17, GPIO.OUT)

print('Testing relay control...')
GPIO.output(17, GPIO.HIGH)  # Activate relay
print('Relay ON')
time.sleep(3)

GPIO.output(17, GPIO.LOW)   # Deactivate relay
print('Relay OFF')

GPIO.cleanup()
"
```

## Troubleshooting

**Relay doesn't click**:
- Check GPIO pin number in config
- Verify 5V power to relay module
- Test with `gpio` command-line tool: `gpio mode 17 out && gpio write 17 1`

**Router doesn't reboot**:
- Relay may be clicking but contacts not properly connected
- Check continuity with multimeter between relay contacts with relay active
- Try pressing actual power button to verify it works
- Check if power button needs longer duration (increase sleep time in code)

**Relay stuck or won't release**:
- Relay may be damaged
- Try different GPIO pin
- Replace relay module

## Advanced: Custom Relay Delay

To extend the "button press" duration, edit main.py:

```python
def reboot_router_gpio(self):
    logger.info(f"Toggling GPIO pin {self.gpio_pin}")
    self.GPIO.output(self.gpio_pin, self.GPIO.HIGH)
    time.sleep(10)  # Increase from 5 to 10 seconds
    self.GPIO.output(self.gpio_pin, self.GPIO.LOW)
    logger.info("Router power cycled via GPIO")
    return True
```

## References

- [Raspberry Pi GPIO Documentation](https://www.raspberrypi.org/documentation/hardware/raspberrypi/gpio/README.md)
- [RPi.GPIO Documentation](https://pypi.org/project/RPi.GPIO/)
- Common relay modules on Amazon or Aliexpress
