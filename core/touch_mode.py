# Touch-friendly mode – tablet layout helper
# Toggles between desktop and touch-optimized sizes

TOUCH_CONFIG = {
    "desktop": {
        "button_height": 28,
        "button_font": ("Segoe UI", 9),
        "padding": 4,
        "notebook_tab_height": 30,
        "info_bar_height": 24,
        "slider_height": 20,
        "tree_row_height": 22,
        "canvas_touch_increment": 5,
    },
    "touch": {
        "button_height": 42,
        "button_font": ("Segoe UI", 12),
        "padding": 8,
        "notebook_tab_height": 40,
        "info_bar_height": 32,
        "slider_height": 30,
        "tree_row_height": 32,
        "canvas_touch_increment": 15,
    },
}

class TouchMode:
    _enabled = False

    @classmethod
    def is_enabled(cls) -> bool:
        return cls._enabled

    @classmethod
    def toggle(cls) -> bool:
        cls._enabled = not cls._enabled
        return cls._enabled

    @classmethod
    def set_enabled(cls, enabled: bool):
        cls._enabled = enabled

    @classmethod
    def get_config(cls) -> dict:
        mode = "touch" if cls._enabled else "desktop"
        return TOUCH_CONFIG[mode]

    @classmethod
    def apply_to_style(cls, style):
        cfg = cls.get_config()
        # Available for UI to call after toggling
        return cfg
