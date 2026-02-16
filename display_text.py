#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Display text on DFRobot RGBCLCD1602 (16x2) from command line or interactive input.

Wiring (LCD → Raspberry Pi):
  VCC → Pin 2 (5V) or Pin 1 (3.3V)
  GND → Pin 6 (GND)
  SDA → Pin 3 (GPIO 2 - I2C SDA)
  SCL → Pin 5 (GPIO 3 - I2C SCL)

Usage:
  python3 display_text.py "Hello" "World"     # Line 1 and Line 2
  python3 display_text.py "Hello World"      # One line (second line blank)
  python3 display_text.py                    # Interactive: type text, see it on LCD
"""
import os
import sys

_script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _script_dir)
from DFRobot_RGBLCD1602_smbus import DFRobot_RGBLCD1602

# RGB I2C address: V1.0=0x60, V1.1=0x6B, V2.0=0x2D (check with: i2cdetect -y 1)
RGB_ADDR = 0x2D
COL, ROW = 16, 2


def fit_line(s, width=16):
    """Return string truncated or padded to width for one LCD row."""
    s = str(s).replace("\n", " ").replace("\r", "")
    if len(s) > width:
        return s[:width]
    return s.ljust(width)


def show_on_lcd(lcd, line1, line2=""):
    """Write two lines to the LCD (each up to 16 chars)."""
    lcd.clear()
    lcd.set_cursor(0, 0)
    lcd.print_out(fit_line(line1))
    lcd.set_cursor(0, 1)
    lcd.print_out(fit_line(line2))


def main():
    try:
        lcd = DFRobot_RGBLCD1602(rgb_addr=RGB_ADDR, col=COL, row=ROW)
    except (OSError, ImportError) as e:
        print(f"LCD init failed: {e}")
        print("Check wiring and I2C: sudo raspi-config → Interface Options → I2C → Enable")
        print("Install smbus: sudo apt install python3-smbus")
        sys.exit(1)

    lcd.set_RGB(120, 255, 66)
    lcd.no_cursor()

    if len(sys.argv) >= 2:
        # Command-line: one or two arguments
        line1 = sys.argv[1]
        line2 = sys.argv[2] if len(sys.argv) >= 3 else ""
        show_on_lcd(lcd, line1, line2)
        print("Displayed on LCD. Exiting.")
        return

    # Interactive mode
    print("LCD text display (16x2). Type text and press Enter to show on screen.")
    print("Commands: 'clear' = clear screen, 'quit' or 'q' = exit")
    print()

    try:
        while True:
            try:
                line1 = input("Line 1: ").strip()
            except EOFError:
                break
            if line1.lower() in ("q", "quit", "exit"):
                break
            if line1.lower() == "clear":
                lcd.clear()
                print("Screen cleared.")
                continue

            try:
                line2 = input("Line 2: ").strip()
            except EOFError:
                line2 = ""

            if line2.lower() in ("q", "quit", "exit"):
                break
            if line2.lower() == "clear":
                lcd.clear()
                print("Screen cleared.")
                continue

            show_on_lcd(lcd, line1, line2)
            print("Updated LCD.")
    except KeyboardInterrupt:
        pass

    lcd.clear()
    lcd.close_backlight()
    print("Done.")


if __name__ == "__main__":
    main()
