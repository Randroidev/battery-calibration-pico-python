import sys
import uselect
import time


class TerminalInterface:
    def __init__(self):
        self.poll = uselect.poll()
        self.poll.register(sys.stdin, uselect.POLLIN)
        self.buffer = ""
        self.last_key_time = 0

    def get_action(self):
        current_time = time.ticks_ms()

        # Обрабатываем таймаут escape-последовательности
        if self.buffer.startswith('\x1b') and time.ticks_diff(current_time, self.last_key_time) > 100:
            self.buffer = ""
            return 'back'

        if self.poll.poll(0):
            char = sys.stdin.read(1)
            current_time = time.ticks_ms()
            self.buffer += char
            self.last_key_time = current_time

            if char == '\x1b':
                return None
            elif self.buffer.startswith('\x1b') and len(self.buffer) >= 3:
                seq = self.buffer[1:]
                self.buffer = ""
                action = self._parse_escape_sequence(seq)
                if action:
                    return action
                return 'back'
            elif char in ['\r', '\n']:
                self.buffer = ""
                return 'enter'
            elif char == 'q':
                self.buffer = ""
                return 'back'
            elif char == 'w':
                self.buffer = ""
                return 'up'
            elif char == 's':
                self.buffer = ""
                return 'down'
            elif char == 'a':
                self.buffer = ""
                return 'left'
            elif char == 'd':
                self.buffer = ""
                return 'right'

            if time.ticks_diff(current_time, self.last_key_time) > 200:
                self.buffer = ""

        return None

    def _parse_escape_sequence(self, seq):
        if seq == '[A':
            return 'up'
        elif seq == '[B':
            return 'down'
        elif seq == '[C':
            return 'right'
        elif seq == '[D':
            return 'left'
        return None

    def get_user_input(self, prompt):
        """Получить ввод от пользователя"""
        print(f"\n{prompt}", end=": ", flush=True)

        input_buffer = ""
        self.buffer = ""

        while True:
            if self.poll.poll(100):
                char = sys.stdin.read(1)

                if char in ['\r', '\n']:
                    print()
                    return input_buffer
                elif char == '\x1b':
                    print(" [CANCELLED]")
                    return None
                elif char == '\x08' or char == '\x7f':
                    if input_buffer:
                        input_buffer = input_buffer[:-1]
                        print('\b \b', end='', flush=True)
                elif ord(char) >= 32 and ord(char) <= 126:
                    input_buffer += char
                    print(char, end='', flush=True)