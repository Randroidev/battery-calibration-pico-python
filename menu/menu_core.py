import machine
import time
from output.abstract_output import AbstractOutput
import config


class MenuItem:
    def __init__(self, name, action=None, submenu=None, editable=False, value=None, min_val=0, max_val=100,
                 value_type="int", settings_key=None):
        self.name = name
        self.action = action
        self.submenu = submenu
        self.editable = editable
        self.value = value
        self.min_val = min_val
        self.max_val = max_val
        self.value_type = value_type
        self.settings_key = settings_key


class MenuSystem:
    def __init__(self, output: AbstractOutput, encoder, terminal):
        self.output = output
        self.encoder = encoder
        self.terminal = terminal
        self.current_menu = None
        self.menu_stack = []
        self.selected_index = 0
        self.editing = False
        self.input_mode = False
        self.encoder_edit_mode = False
        self.need_redraw = True

        # Инициализация меню из конфигурации
        self.root_menu = self._create_menu_from_config()
        self.current_menu = self.root_menu

    def _create_menu_from_config(self):
        from menu.settings import SettingsManager
        self.settings = SettingsManager()

        menu_items = []
        for item_name, item_config in config.MENU_STRUCTURE.items():
            if "submenu" in item_config:
                submenu_items = []
                for sub_item in item_config["submenu"]:
                    if "action" in sub_item:
                        # Создаем пункт меню с действием
                        if sub_item["action"] == "save_settings":
                            submenu_items.append(MenuItem(sub_item["name"], action=self.save_settings_action))
                        else:
                            # Для других действий создаем пункт без действия (будет обрабатываться в _generic_action)
                            submenu_items.append(MenuItem(sub_item["name"]))
                    else:
                        value = self.settings.get(sub_item["key"], sub_item["default"])
                        submenu_items.append(MenuItem(
                            name=sub_item["name"],
                            editable=True,
                            value=value,
                            min_val=sub_item["min"],
                            max_val=sub_item["max"],
                            value_type=sub_item["type"],
                            settings_key=sub_item["key"]
                        ))
                menu_items.append(MenuItem(item_name, submenu=submenu_items))
            else:
                # Для корневого меню создаем пункт без действия
                menu_items.append(MenuItem(item_name))

        return menu_items

    def _execute_action(self, item_name):
        """Выполнить действие по имени пункта меню"""
        if item_name == "Save Settings":
            self.save_settings_action()
        else:
            self.output.print(f"=== Starting {item_name} ===")

    def save_settings_action(self):
        """Действие для сохранения настроек"""
        self.settings.save()
        self.output.print("=== Settings saved! ===")
        self.need_redraw = True
        if self.menu_stack:
            self.current_menu, self.selected_index = self.menu_stack.pop()

    def update(self):
        # В режиме ввода обрабатываем ввод отдельно
        if self.input_mode:
            self._handle_input_mode()
            return

        encoder_action = self.encoder.get_action() if self.encoder else None
        terminal_action = self.terminal.get_action()

        # Раздельная логика для энкодера и терминала
        action = None
        if encoder_action:
            action = self._handle_encoder_action(encoder_action)
        elif terminal_action:
            action = self._handle_terminal_action(terminal_action)

        if action or self.need_redraw:
            if action:
                self._handle_action(action)
            self._update_display()
            self._update_terminal()
            self.need_redraw = False

    def _handle_encoder_action(self, action):
        """Обработка действий энкодера"""
        if self.encoder_edit_mode:
            # В режиме редактирования энкодера
            if action in ["left", "right"]:
                return action  # Изменение значения
            elif action == "enter":
                # Сохраняем и выходим из режима редактирования
                self.encoder_edit_mode = False
                self.editing = False
                self.output.print("✓ Value saved (encoder)")
                return None
            elif action == "back":
                # Отмена без сохранения
                self.encoder_edit_mode = False
                self.editing = False
                self.output.print("✗ Edit cancelled (encoder)")
                return None
        else:
            # Обычный режим навигации
            if action == "enter" and self.editing:
                # Вход в режим редактирования энкодера
                current_item = self.current_menu[self.selected_index]
                if current_item.editable:
                    self.encoder_edit_mode = True
                    self.output.print(f"✎ Encoder edit: {current_item.name}")
                    return None

            return action

    def _handle_terminal_action(self, action):
        """Обработка действий терминала"""
        if self.editing and action == "enter":
            current_item = self.current_menu[self.selected_index]
            if current_item.editable:
                if current_item.value_type == "bool":
                    # Для булевых значений инвертируем
                    current_item.value = not current_item.value
                    self.settings.set(current_item.settings_key, current_item.value)
                    self.output.print(f"↔ {current_item.name} = {current_item.value}")
                    return None
                else:
                    # Для остальных - переход в режим ввода
                    self.input_mode = True
                    self.output.print(f"✎ Input mode for: {current_item.name}")
                    return None

        return action

    def _handle_input_mode(self):
        """Обработка режима ввода значения"""
        current_item = self.current_menu[self.selected_index]

        prompt = f"Enter new value for {current_item.name} (current: {current_item.value})"
        user_input = self.terminal.get_user_input(prompt)

        if user_input is not None:
            try:
                if current_item.value_type == "int":
                    new_value = int(user_input)
                elif current_item.value_type == "float":
                    new_value = float(user_input)
                elif current_item.value_type == "bool":
                    new_value = user_input.lower() in ['true', '1', 'yes', 'y']
                else:
                    new_value = user_input

                if current_item.value_type in ["int", "float"]:
                    new_value = max(current_item.min_val, min(current_item.max_val, new_value))

                current_item.value = new_value
                self.settings.set(current_item.settings_key, current_item.value)
                self.output.print(f"✓ {current_item.name} set to: {current_item.value}")
            except ValueError:
                self.output.print(f"❌ Invalid value: {user_input}")
        else:
            self.output.print("✗ Input cancelled")

        self.input_mode = False
        self.need_redraw = True

    def _handle_action(self, action):
        self.need_redraw = True

        if action == "up":
            self.selected_index = (self.selected_index - 1) % len(self.current_menu)
        elif action == "down":
            self.selected_index = (self.selected_index + 1) % len(self.current_menu)
        elif action == "enter":
            self._handle_enter()
        elif action == "back":
            self._handle_back()
        elif action == "left" and self.editing and self.encoder_edit_mode:
            self._change_value(-1)
        elif action == "right" and self.editing and self.encoder_edit_mode:
            self._change_value(1)

    def _handle_enter(self):
        current_item = self.current_menu[self.selected_index]

        if self.editing:
            # Для терминала Enter уже обработан в _handle_terminal_action
            return

        if current_item.editable:
            self.editing = True
            self.output.print(f"✎ Editing: {current_item.name} = {current_item.value}")
        elif current_item.submenu:
            self.menu_stack.append((self.current_menu, self.selected_index))
            self.current_menu = current_item.submenu
            self.selected_index = 0
            self.output.print(f"↪ Entered submenu: {current_item.name}")
        elif current_item.action:
            # Вызываем действие если оно есть
            current_item.action()
        else:
            # Если действия нет, выполняем общее действие по имени
            self._execute_action(current_item.name)

    def _handle_back(self):
        if self.input_mode:
            self.input_mode = False
            self.output.print("✗ Input cancelled")
            return

        if self.encoder_edit_mode:
            self.encoder_edit_mode = False
            self.editing = False
            self.output.print("✗ Edit cancelled (encoder)")
            return

        if self.editing:
            self.editing = False
            self.output.print("✗ Editing cancelled")
        elif self.menu_stack:
            self.current_menu, self.selected_index = self.menu_stack.pop()
            self.output.print("↩ Returned to previous menu")
        else:
            self.output.print("🔄 Rebooting device...")
            time.sleep(1)
            machine.reset()

    def _change_value(self, delta):
        current_item = self.current_menu[self.selected_index]
        if current_item.editable and current_item.value_type in ["int", "float"]:
            current_item.value = max(current_item.min_val,
                                     min(current_item.max_val, current_item.value + delta))
            self.settings.set(current_item.settings_key, current_item.value)
            self.output.print(f"↔ {current_item.name} = {current_item.value}")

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