import machine

# Initialize I2C0 (Change pins if you are using different GPIOs)
sda = machine.Pin(0) # Pin 1 on Pico
scl = machine.Pin(1) # Pin 2 on Pico
i2c = machine.I2C(0, sda=sda, scl=scl, freq=400000)

# Scan for connected I2C devices
print("Scanning I2C bus...")
devices = i2c.scan()

if len(devices) == 0:
    print("No I2C device found! Check your wiring.")
else:
    print("I2C device(s) found:")
    for device in devices:
        print(f"Decimal: {device} | Hexadecimal: {hex(device)}")