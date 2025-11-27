# Configuration file for editable parameters

# Menu structure configuration
MENU_STRUCTURE = {
    "Charge": {"action": "charge"},
    "Discharge": {"action": "discharge"},
    "Calibration": {"action": "calibration"},
    "Demo": {"action": "demo"},
    "Settings": {
        "submenu": [
            {"name": "Voltage Max", "key": "voltage_max", "type": "int", "min": 0, "max": 500, "default": 420},
            {"name": "Current Limit", "key": "current_limit", "type": "int", "min": 0, "max": 50, "default": 20},
            {"name": "Timeout", "key": "timeout", "type": "int", "min": 1, "max": 3600, "default": 300},
            {"name": "Load Defaults", "action": "load_defaults"}
        ]
    }
}

# Hardware configuration
HARDWARE_CONFIG = {
    "display": {
        "cs_pin": 17,
        "dc_pin": 15,
        "rst_pin": 14,
        "mosi_pin": 11,
        "sclk_pin": 10
    },
    "encoder": {
        "clk_pin": 8,
        "dt_pin": 9,
        "sw_pin": 12,
        "back_pin": 13
    }
}

# System configuration
SYSTEM_CONFIG = {
    "encoder_debounce_delay": 100,
    "encoder_rotation_delay": 200,
    "terminal_escape_timeout": 100
}
