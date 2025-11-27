import json
import os


class SettingsManager:
    def __init__(self, filename='settings.json'):
        self.filename = filename
        self.settings = self._load_defaults()
        self._load()

    def _load_defaults(self):
        return {
            'voltage_max': 420,
            'current_limit': 20,
            'timeout': 300
        }

    def _load(self):
        try:
            with open(self.filename, 'r') as f:
                saved_settings = json.load(f)
                self.settings.update(saved_settings)
        except:
            self.save()  # Создаем файл с настройками по умолчанию

    def save(self):
        with open(self.filename, 'w') as f:
            json.dump(self.settings, f)

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
