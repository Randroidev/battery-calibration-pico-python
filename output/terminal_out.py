class TerminalOutput:
    def __init__(self):
        pass

    def clear(self):
        # Не очищаем терминал полностью, чтобы видеть историю
        print("\n" + "=" * 50)

    def text(self, x, y, text, color=None, font=None, size=1, nowrap=False):
        # Для терминала игнорируем позиционирование
        pass

    def fill(self, color=None):
        # Не очищаем терминал
        pass

    def fill_rect(self, x, y, width, height, color=None):
        # Игнорируем графику в терминале
        pass

    def rect(self, x, y, width, height, color=None):
        # Игнорируем графику в терминале
        pass

    def show(self):
        # В терминале ничего не делаем
        pass

    def print(self, message):
        print(message)