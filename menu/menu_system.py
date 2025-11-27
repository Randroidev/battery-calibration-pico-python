import machine
import time
import config
from menu.logic.builder import create_menu
from menu.logic.settings import SettingsManager
from output.abstract_output import AbstractOutput


class MenuSystem:
    def __init__(self, output: AbstractOutput, encoder, terminal):
        self.output = output
        self.encoder = encoder
        self.terminal = terminal
        self.settings = SettingsManager()
        self._rebuild_menu()

        self.menu_stack = []
        self.selected_index = 0
        self.editing = False
        self.input_mode = False
        self.encoder_edit_mode = False
        self.need_redraw = True

    def _rebuild_menu(self):
        """Перестраивает меню с нуля, сохраняя текущее состояние."""
        action_map = {
            "charge": self._generic_action("Charge"),
            "discharge": self._generic_action("Discharge"),
            "calibration": self._generic_action("Calibration"),
            "demo": self._generic_action("Demo"),
            "load_defaults": self.load_defaults_action
        }
        self.root_menu = create_menu(config.MENU_STRUCTURE, action_map, self.settings)
        self.current_menu = self.root_menu
        print("INFO: Menu rebuilt.")

    def _generic_action(self, name):
        def action():
            self.output.print(f"=== Starting {name} ===")
        return action

    def load_defaults_action(self):
        self.settings.load_defaults()
        # После загрузки настроек по умолчанию, перестраиваем меню
        self._rebuild_menu()
        self.need_redraw = True
        self.output.print("=== Default settings loaded! ===")

    def update(self):
        if self.input_mode:
            self._handle_input_mode()
            return

        # Важно: сначала проверяем ввод с энкодера, затем с терминала
        action = self.encoder.get_action() if self.encoder else None
        if action is None:
            action = self.terminal.get_action()

        # Если действие есть, обрабатываем его
        if action:
            self._handle_action(action)
            self.need_redraw = True

        if self.need_redraw:
            self._update_display()
            self._update_terminal()
            self.need_redraw = False

    def _handle_action(self, action):
        if self.editing:
            self._handle_edit_action(action)
        else:
            self._handle_nav_action(action)

    def _handle_nav_action(self, action):
        if action in ["up", "down"]:
            if action == "up":
                self.selected_index = (self.selected_index - 1) % len(self.current_menu)
            else:
                self.selected_index = (self.selected_index + 1) % len(self.current_menu)
        elif action in ["enter", "right"]:
            self._handle_enter()
        elif action == "back":
            self._handle_back()

    def _handle_edit_action(self, action):
        item = self.current_menu[self.selected_index]
        if not item.editable:
            return

        if action in ["left", "right"]:
            delta = 1 if action == "right" else -1
            self._change_value(delta)
        elif action == "enter":
            self.input_mode = True
        elif action == "back":
            self.editing = False

    def _handle_enter(self):
        item = self.current_menu[self.selected_index]
        if item.submenu:
            self.menu_stack.append((self.current_menu, self.selected_index))
            self.current_menu = item.submenu
            self.selected_index = 0
        elif item.action:
            item.action()
        elif item.editable:
            self.editing = True

    def _handle_back(self):
        if self.editing:
            self.editing = False
        elif self.menu_stack:
            self.current_menu, self.selected_index = self.menu_stack.pop()
        else:
            self.output.print("INFO: Rebooting device...")
            time.sleep(1)
            machine.reset()

    def _change_value(self, delta):
        item = self.current_menu[self.selected_index]
        if item.value_type == "int":
            new_value = max(item.min_val, min(item.max_val, item.value + delta))
        elif item.value_type == "float":
            new_value = max(item.min_val, min(item.max_val, item.value + delta * 0.1))
        else:
            return

        item.value = new_value
        self.settings.set(item.settings_key, new_value)

    def _handle_input_mode(self):
        item = self.current_menu[self.selected_index]
        prompt = f"Enter value for '{item.name}' (current: {item.value}): "
        user_input = self.terminal.get_user_input(prompt)

        if user_input is not None:
            try:
                if item.value_type == "int":
                    new_value = int(user_input)
                elif item.value_type == "float":
                    new_value = float(user_input)
                else:
                    self.output.print(f"ERROR: Cannot manually input value for type '{item.value_type}'.")
                    return

                # Валидация
                if item.min_val is not None and new_value < item.min_val:
                    new_value = item.min_val
                if item.max_val is not None and new_value > item.max_val:
                    new_value = item.max_val

                item.value = new_value
                self.settings.set(item.settings_key, new_value)
                self.output.print(f"INFO: '{item.name}' set to {new_value}.")

            except ValueError:
                self.output.print(f"ERROR: Invalid input. Expected a {item.value_type}.")

        self.input_mode = False

    def _update_display(self):
        try:
            from st7735 import TFT

            self.output.fill(TFT.BLACK)

            if self.input_mode:
                title = "INPUT MODE"
            elif self.encoder_edit_mode:
                title = "ENCODER EDIT"
            elif self.editing:
                title = "EDIT MODE"
            else:
                title = "MAIN MENU"

            self.output.text(10, 5, title, TFT.WHITE)
            self.output.fill_rect(0, 20, 128, 2, TFT.BLUE)

            if self.input_mode:
                current_item = self.current_menu[self.selected_index]
                self.output.text(5, 30, "Enter value for:", TFT.YELLOW)
                self.output.text(5, 45, current_item.name, TFT.YELLOW)
                self.output.text(5, 65, f"Current: {current_item.value}", TFT.WHITE)
                self.output.text(5, 85, "Press Enter to save", TFT.GREEN)
                self.output.text(5, 100, "Esc to cancel", TFT.RED)
            else:
                for i, item in enumerate(self.current_menu):
                    y_pos = 25 + i * 15

                    if i == self.selected_index:
                        color = TFT.YELLOW
                        prefix = ">" if not self.editing else "["
                    else:
                        color = TFT.WHITE
                        prefix = " " if not self.editing else " "

                    if item.editable:
                        if item.value_type == "bool":
                            value_str = "ON" if item.value else "OFF"
                        else:
                            value_str = str(item.value)

                        if i == self.selected_index and self.editing:
                            text = f"{prefix}{item.name}:{value_str}]"
                        else:
                            text = f"{prefix}{item.name}:{value_str}"
                    else:
                        text = f"{prefix}{item.name}"

                    if len(text) > 15:
                        text = text[:15]

                    self.output.text(5, y_pos, text, color)

                hints_y = 105
                if self.encoder_edit_mode:
                    self.output.text(5, hints_y, "ROTATE:Change", TFT.GREEN)
                    self.output.text(5, hints_y + 12, "BTN:Save", TFT.GREEN)
                elif self.editing:
                    self.output.text(5, hints_y, "A/D:Change", TFT.GREEN)
                    self.output.text(5, hints_y + 12, "ENTER:Input", TFT.GREEN)
                else:
                    self.output.text(5, hints_y, "ENTER:Select", TFT.CYAN)
                    self.output.text(5, hints_y + 12, "ESC:Back", TFT.CYAN)

        except Exception as e:
            self.output.print(f"❌ Display error: {e}")

    def _update_terminal(self):
        try:
            if self.input_mode:
                return

            print("\n" + "=" * 40)
            if self.encoder_edit_mode:
                print("🔄 ENCODER EDIT MODE")
            elif self.editing:
                print("📝 EDIT MODE")
            else:
                menu_name = "MAIN MENU" if not self.menu_stack else "SETTINGS"
                print(f"📋 {menu_name}")
            print("=" * 40)

            for i, item in enumerate(self.current_menu):
                if i == self.selected_index:
                    prefix = "👉"
                else:
                    prefix = "  "

                if item.editable:
                    if item.value_type == "bool":
                        value_str = "ON" if item.value else "OFF"
                    else:
                        value_str = str(item.value)

                    if i == self.selected_index and self.editing:
                        mode_indicator = " <-- ENCODER EDIT" if self.encoder_edit_mode else " <-- EDITING"
                        print(f"{prefix} {item.name}: [{value_str}]{mode_indicator}")
                    else:
                        print(f"{prefix} {item.name}: {value_str}")
                else:
                    print(f"{prefix} {item.name}")

            print("=" * 40)
            if self.encoder_edit_mode:
                print("ROTATE: Change value | ENCODER BTN: Save | BACK BTN: Cancel")
            elif self.editing:
                current_item = self.current_menu[self.selected_index]
                if current_item.editable:
                    if current_item.value_type == "bool":
                        print("ENTER: Toggle | Q/ESC: Cancel")
                    else:
                        print("ENTER: Input value | A/D: Change | Q/ESC: Cancel")
                else:
                    print("ENTER: Select | Q/ESC: Back")
            else:
                print("W/S or ↑/↓: Navigate | ENTER: Select | Q/ESC: Back/Reboot")
            print()

        except Exception as e:
            print(f"Terminal menu error: {e}")
