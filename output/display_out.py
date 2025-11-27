from st7735 import TFT
from st7735 import sysfont
from machine import SPI, Pin


class DisplayOutput:
    def __init__(self):
        self.tft = None
        self.font = sysfont.sysfont
        self._init_display()

    def _init_display(self):
        try:
            # Прямо из примера использования библиотеки
            cs = Pin(17, Pin.OUT)
            dc = Pin(15, Pin.OUT)
            rst = Pin(14, Pin.OUT)
            mosi = Pin(11, Pin.OUT)
            sclkpin = Pin(10, Pin.OUT)

            spi = SPI(1, baudrate=20000000, polarity=0, phase=0,
                      sck=sclkpin, mosi=mosi, miso=None)

            self.tft = TFT(spi, dc, rst, cs)
            self.tft.initr()
            self.tft.rgb(True)
            self.clear()
            return True
        except Exception as e:
            print(f"Display init error: {e}")
            return False

    def clear(self):
        if self.tft:
            self.tft.fill(TFT.BLACK)

    def text(self, x, y, text, color=None, font=None, size=1, nowrap=False):
        if self.tft:
            try:
                actual_color = color if color is not None else TFT.WHITE
                actual_font = font if font is not None else self.font
                # Правильный вызов метода text из библиотеки:
                # text((x, y), text, color, font, size, nowrap)
                self.tft.text((x, y), text, actual_color, actual_font, size, nowrap)
            except Exception as e:
                print(f"Text error at ({x},{y}): {e}")

    def fill(self, color=None):
        if self.tft:
            actual_color = color if color is not None else TFT.BLACK
            self.tft.fill(actual_color)

    def fill_rect(self, x, y, width, height, color=None):
        if self.tft:
            actual_color = color if color is not None else TFT.WHITE
            # Правильный вызов: fillrect((x, y), (width, height), color)
            self.tft.fillrect((x, y), (width, height), actual_color)

    def rect(self, x, y, width, height, color=None):
        if self.tft:
            actual_color = color if color is not None else TFT.WHITE
            # Правильный вызов: rect((x, y), (width, height), color)
            self.tft.rect((x, y), (width, height), actual_color)

    def show(self):
        # В этой библиотеке обновление автоматическое
        pass

    def print(self, message):
        # Для дисплея не реализуем обычный print
        pass