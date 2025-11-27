import machine
import time


class RotaryEncoder:
    def __init__(self, clk_pin, dt_pin, sw_pin, back_pin):
        self.clk = machine.Pin(clk_pin, machine.Pin.IN, machine.Pin.PULL_UP)
        self.dt = machine.Pin(dt_pin, machine.Pin.IN, machine.Pin.PULL_UP)
        self.sw = machine.Pin(sw_pin, machine.Pin.IN, machine.Pin.PULL_UP)
        self.back = machine.Pin(back_pin, machine.Pin.IN, machine.Pin.PULL_UP)

        self.last_clk_state = self.clk.value()
        self.last_dt_state = self.dt.value()
        self.last_action_time = 0
        self.debounce_delay = 100  # Увеличили задержку
        self.encoder_delay = 200  # Задержка между вращениями

        # Обработчики прерываний
        self.clk.irq(trigger=machine.Pin.IRQ_RISING | machine.Pin.IRQ_FALLING, handler=self._encoder_isr)
        self.dt.irq(trigger=machine.Pin.IRQ_RISING | machine.Pin.IRQ_FALLING, handler=self._encoder_isr)
        self.sw.irq(trigger=machine.Pin.IRQ_FALLING, handler=self._button_isr)
        self.back.irq(trigger=machine.Pin.IRQ_FALLING, handler=self._back_isr)

        self.action_queue = []

    def _encoder_isr(self, pin):
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, self.last_action_time) < self.encoder_delay:
            return

        clk_state = self.clk.value()
        dt_state = self.dt.value()

        # Детектируем изменение только когда оба пина стабильны
        if clk_state == self.last_clk_state and dt_state == self.last_dt_state:
            return

        if clk_state != self.last_clk_state:
            # ИНВЕРТИРОВАНО: меняем местами up и down
            if dt_state != clk_state:
                self.action_queue.append("down")  # Было "up"
            else:
                self.action_queue.append("up")  # Было "down"
            self.last_action_time = current_time

        self.last_clk_state = clk_state
        self.last_dt_state = dt_state

    def _button_isr(self, pin):
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, self.last_action_time) > self.debounce_delay:
            # Дополнительная проверка стабильности сигнала
            time.sleep_us(1000)  # 1ms задержка
            if not self.sw.value():  # Все еще нажата
                self.action_queue.append("enter")
                self.last_action_time = current_time

    def _back_isr(self, pin):
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, self.last_action_time) > self.debounce_delay:
            # Дополнительная проверка стабильности сигнала
            time.sleep_us(1000)  # 1ms задержка
            if not self.back.value():  # Все еще нажата
                self.action_queue.append("back")
                self.last_action_time = current_time

    def get_action(self):
        if self.action_queue:
            return self.action_queue.pop(0)
        return None