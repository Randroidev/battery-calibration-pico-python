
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
