import time
import sys
from output.abstract_output import AbstractOutput
from output.display_out import DisplayOutput
from output.terminal_out import TerminalOutput
from menu.menu_system import MenuSystem
from menu.encoder import RotaryEncoder
from menu.terminal import TerminalInterface
import config

def main():
    print("🚀 Starting system initialization...")

    output_system = AbstractOutput()
    terminal_out = TerminalOutput()
    output_system.add_output(terminal_out)
    output_system.print("✅ Terminal output initialized")

    try:
        display_out = DisplayOutput()
        if display_out.tft:
            output_system.add_output(display_out)
            output_system.print("✅ Display initialized")
    except Exception as e:
        output_system.print(f"❌ Display error: {e}")

    encoder = None
    try:
        encoder_pins = config.HARDWARE_CONFIG.get("encoder", {})
        if encoder_pins:
            encoder = RotaryEncoder(**encoder_pins)
            output_system.print("✅ Encoder initialized")
        else:
            output_system.print("⚠️ Encoder config not found.")
    except Exception as e:
        output_system.print(f"⚠️ Encoder not available: {e}")

    terminal_if = TerminalInterface()

    try:
        menu_system = MenuSystem(output_system, encoder, terminal_if)
        output_system.print("✅ Menu system initialized")
        menu_system.need_redraw = True

        output_system.print("\n" + "="*40)
        output_system.print("🎮 TERMINAL CONTROL GUIDE:")
        output_system.print("  W/S or ↑/↓ - Navigate")
        output_system.print("  D or → or Enter - Select/Confirm")
        output_system.print("  A or ← - Change value (edit mode)")
        output_system.print("  Q or Esc - Back/Cancel/Reboot")
        output_system.print("="*40 + "\n")

    except Exception as e:
        output_system.print(f"❌ Menu system error: {e}")
        sys.exit(1)

    output_system.print("🔄 Starting main loop...")
    try:
        while True:
            menu_system.update()
            time.sleep(0.05)
    except KeyboardInterrupt:
        output_system.print("\n⏹️ Program stopped by user")
    except Exception as e:
        output_system.print(f"💥 Unhandled error in main loop: {e}")
        # В реальной системе здесь может быть логика перезагрузки
        time.sleep(5)
        # machine.reset() # Раскомментировать для реального устройства

if __name__ == "__main__":
    main()
