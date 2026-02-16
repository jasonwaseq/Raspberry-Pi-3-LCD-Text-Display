# -*- coding: utf-8 -*-
"""DFRobot RGBLCD1602 driver using smbus (no wiringpi - works on Pi 4/5).

Uses python3-smbus (apt install python3-smbus) - avoids wiringpi board detection.
"""
import time

try:
    import smbus
except ImportError:
    raise ImportError("Install smbus: sudo apt install python3-smbus")

LCD_ADDRESS = 0x7c >> 1  # 0x3E
REG_MODE1 = 0x00
REG_MODE2 = 0x01
REG_OUTPUT = 0x08
LCD_CLEARDISPLAY = 0x01
LCD_RETURNHOME = 0x02
LCD_ENTRYMODESET = 0x04
LCD_DISPLAYCONTROL = 0x08
LCD_CURSORSHIFT = 0x10
LCD_FUNCTIONSET = 0x20
LCD_SETCGRAMADDR = 0x40
LCD_DISPLAYON = 0x04
LCD_CURSOROFF = 0x00
LCD_BLINKOFF = 0x00
LCD_4BITMODE = 0x00
LCD_1LINE = 0x00
LCD_2LINE = 0x08
LCD_5x8DOTS = 0x00
LCD_ENTRYLEFT = 0x02
LCD_ENTRYSHIFTDECREMENT = 0x00


class DFRobot_RGBLCD1602:
    """LCD driver using smbus - compatible with Pi 4/5 and newer OS."""

    def __init__(self, rgb_addr, col, row, bus_num=1):
        self._row = row
        self._col = col
        self.RGB_ADDRESS = rgb_addr
        print("LCD _row=%d _col=%d (smbus)" % (self._row, self._col))
        self._bus = smbus.SMBus(bus_num)
        if rgb_addr == 0x60:
            self.REG_RED = 0x04
            self.REG_GREEN = 0x03
            self.REG_BLUE = 0x02
        elif rgb_addr == (0x60 >> 1):
            self.REG_RED = 0x06
            self.REG_GREEN = 0x07
            self.REG_BLUE = 0x08
        elif rgb_addr == 0x6B:
            self.REG_RED = 0x06
            self.REG_GREEN = 0x05
            self.REG_BLUE = 0x04
        elif rgb_addr == 0x2D:
            self.REG_RED = 0x01
            self.REG_GREEN = 0x02
            self.REG_BLUE = 0x03
        else:
            self.REG_RED = 0x04
            self.REG_GREEN = 0x03
            self.REG_BLUE = 0x02
        self._begin(row, col)

    def write(self, data):
        self._bus.write_byte_data(LCD_ADDRESS, 0x40, data)

    def set_RGB(self, r, g, b):
        if self.RGB_ADDRESS == (0x60 >> 1):
            r = int(r * 192 / 255)
            g = int(g * 192 / 255)
            b = int(b * 192 / 255)
        self._set_reg(self.REG_RED, r)
        self._set_reg(self.REG_GREEN, g)
        self._set_reg(self.REG_BLUE, b)
        if self.RGB_ADDRESS == 0x6B:
            self._set_reg(0x07, 0xFF)

    def set_cursor(self, col, row):
        self._command((col | 0x80) if row == 0 else (col | 0xC0))

    def clear(self):
        self._command(LCD_CLEARDISPLAY)
        time.sleep(0.002)

    def print_out(self, arg):
        if isinstance(arg, int):
            arg = str(arg)
        for x in bytearray(arg, "utf-8"):
            self.write(x)

    def no_cursor(self):
        self._show_control &= ~0x02  # LCD_CURSOROFF
        self._command(LCD_DISPLAYCONTROL | self._show_control)

    def close_backlight(self):
        self.set_RGB(0, 0, 0)

    def _begin(self, lines, cols):
        self._show_function = LCD_4BITMODE | (LCD_2LINE if lines > 1 else 0) | LCD_5x8DOTS
        time.sleep(0.05)
        for _ in range(4):
            self._command(0x20 | self._show_function)
            time.sleep(0.005)
        self._show_control = LCD_DISPLAYON | LCD_CURSOROFF | LCD_BLINKOFF
        self._command(LCD_DISPLAYCONTROL | self._show_control)
        self.clear()
        self._show_mode = LCD_ENTRYLEFT | LCD_ENTRYSHIFTDECREMENT
        self._command(LCD_ENTRYMODESET | self._show_mode)
        if self.RGB_ADDRESS == 0x60:
            self._set_reg(REG_MODE1, 0)
            self._set_reg(REG_OUTPUT, 0xFF)
            self._set_reg(REG_MODE2, 0x20)
        elif self.RGB_ADDRESS == (0x60 >> 1):
            self._set_reg(0x04, 0x15)
        elif self.RGB_ADDRESS == 0x6B:
            self._set_reg(0x2F, 0x00)
            self._set_reg(0x00, 0x20)
            self._set_reg(0x01, 0x00)
            self._set_reg(0x02, 0x01)
            self._set_reg(0x03, 0x04)
        self.set_RGB(255, 255, 255)

    def _command(self, cmd):
        self._bus.write_byte_data(LCD_ADDRESS, 0x80, cmd)

    def _set_reg(self, reg, data):
        self._bus.write_byte_data(self.RGB_ADDRESS, reg, data)
