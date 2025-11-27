import json
import os
import config


class SettingsManager:
    def __init__(self, filename='settings.json'):
        self.filename = filename
        self.settings = self._get_defaults_from_config()
        self._load()

    def _get_defaults_from_config(self):
        """Рекурсивно извлекает значения по умолчанию из структуры меню."""
        defaults = {}

        def recurse_structure(structure):
            for key, item in structure.items():
                if "submenu" in item:
                    for sub_item in item["submenu"]:
                        if "key" in sub_item and "default" in sub_item:
                            defaults[sub_item["key"]] = sub_item["default"]
                elif "key" in item and "default" in item:
                    defaults[item["key"]] = item["default"]

        recurse_structure(config.MENU_STRUCTURE)
        return defaults

    def load_defaults(self):
        """Загружает настройки по умолчанию и сохраняет их."""
        self.settings = self._get_defaults_from_config()
        self.save()
        print("INFO: Default settings loaded and saved.")

    def _load(self):
        """Загружает настройки из файла."""
        try:
            with open(self.filename, 'r') as f:
                saved_settings = json.load(f)
                self.settings.update(saved_settings)
        except (OSError, ValueError):
            # Если файл не существует или поврежден, сохраняем текущие (по умолчанию)
            self.save()

    def save(self):
        """Сохраняет текущие настройки в файл."""
        with open(self.filename, 'w') as f:
            json.dump(self.settings, f)

    def get(self, key, default=None):
        """Получает значение по ключу."""
        return self.settings.get(key, default)

    def set(self, key, value):
        """Устанавливает значение и немедленно сохраняет."""
        self.settings[key] = value
        self.save()
