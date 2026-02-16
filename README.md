# LCD Text Display (DFRobot RGBCLCD1602)

Display text on a DFRobot 16×2 RGB LCD from the command line or by typing interactively. For use on Raspberry Pi 3 (or Pi 4/5) over I2C.

## Hardware

- **Display:** DFRobot RGBCLCD1602 (16×2 character, RGB backlight, I2C)
- **Wiring (LCD → Pi):**
  - VCC → Pin 2 (5V) or Pin 1 (3.3V)
  - GND → Pin 6 (GND)
  - SDA → Pin 3 (GPIO 2 – I2C SDA)
  - SCL → Pin 5 (GPIO 3 – I2C SCL)

## Setup on the Pi

1. **Enable I2C**
   ```bash
   sudo raspi-config
   # Interfacing Options → I2C → Enable
   ```

2. **Install Python I2C support**
   ```bash
   sudo apt install python3-smbus
   ```

3. **(Optional)** Check that the LCD is seen on I2C:
   ```bash
   i2cdetect -y 1
   ```
   You should see an address for the LCD (e.g. `0x3e` for the display, `0x2d` or similar for the RGB controller). If your RGB address is not `0x2D`, edit `display_text.py` and set `RGB_ADDR` to the value you see (common: V1.0=`0x60`, V1.1=`0x6B`, V2.0=`0x2D`).

## Usage

From the project folder:

```bash
cd ~/lcd-text-display
```

**Command line – two lines:**
```bash
python3 display_text.py "Hello" "World"
```

**Command line – one line (second line blank):**
```bash
python3 display_text.py "Hello World"
```

**Interactive – type and show on the LCD:**
```bash
python3 display_text.py
```
Then type Line 1 and Line 2 when prompted. Commands:
- `clear` – clear the screen
- `quit` or `q` – exit (and turn off backlight)

Each line is limited to 16 characters; longer text is truncated.

## Files

- `display_text.py` – main script (CLI + interactive)
- `DFRobot_RGBLCD1602_smbus.py` – LCD driver (smbus, no wiringPi)
- `README.md` – this file
