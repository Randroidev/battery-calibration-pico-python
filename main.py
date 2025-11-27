import time
from output.abstract_output import AbstractOutput
from output.display_out import DisplayOutput
from output.terminal_out import TerminalOutput  # Этот файл должен существовать
from menu.menu_core import MenuSystem
from menu.encoder import RotaryEncoder
from menu.terminal import TerminalInterface


def main():
    print("🚀 Starting system initialization...")

    # Инициализация системы вывода
    output_system = AbstractOutput()

    # Сначала добавляем вывод в терминал для отладки
    terminal_out = TerminalOutput()
    output_system.add_output(terminal_out)
    output_system.print("✅ Terminal output initialized")

    # Пытаемся инициализировать дисплей
    try:
        display_out = DisplayOutput()
        if display_out.tft is not None:
            output_system.add_output(display_out)
            output_system.print("✅ Display initialized")
        else:
            output_system.print("❌ Display initialization failed")
    except Exception as e:
        output_system.print(f"❌ Display error: {e}")

    # Инициализация энкодера
    encoder = None
    try:
        encoder = RotaryEncoder(clk_pin=8, dt_pin=9, sw_pin=12, back_pin=13)
        output_system.print("✅ Encoder initialized")
    except Exception as e:
        output_system.print(f"⚠️ Encoder not available: {e}")

    # Инициализация терминального интерфейса
    terminal_if = TerminalInterface()

    # Инициализация системы меню
    try:
        menu_system = MenuSystem(output_system, encoder, terminal_if)
        output_system.print("✅ Menu system initialized")

        # Принудительно обновляем дисплей после инициализации
        menu_system.need_redraw = True

        output_system.print("")
        output_system.print("🎮 TERMINAL CONTROL GUIDE:")
        output_system.print("  ↑/↓ - Up/Down navigation")
        output_system.print("  ←/→ - Change values (in edit mode)")
        output_system.print("  Enter - Select/Confirm")
        output_system.print("  Esc - Back/Exit/Reboot")
        output_system.print("")

    except Exception as e:
        output_system.print(f"❌ Menu system error: {e}")
        return

    output_system.print("🔄 Starting main loop...")

    # Главный цикл
    try:
        while True:
            menu_system.update()
            time.sleep(0.05)

    except KeyboardInterrupt:
        output_system.print("⏹️ Program stopped by user")
    except Exception as e:
        output_system.print(f"💥 Error in main loop: {e}")


if __name__ == "__main__":
    main()