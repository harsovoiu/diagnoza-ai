# Light/Dark theme definitions for ODIS-style UI

THEMES = {
    "dark": {
        "BG_PRIMARY": "#0d1117",
        "BG_SECONDARY": "#161b22",
        "BG_TERTIARY": "#21262d",
        "FG_PRIMARY": "#c9d1d9",
        "FG_SECONDARY": "#8b949e",
        "ACCENT_BLUE": "#58a6ff",
        "ACCENT_GREEN": "#3fb950",
        "ACCENT_RED": "#da3633",
        "ACCENT_ORANGE": "#d29922",
        "ACCENT_TEAL": "#1f6feb",
        "BORDER": "#30363d",
    },
    "light": {
        "BG_PRIMARY": "#ffffff",
        "BG_SECONDARY": "#f6f8fa",
        "BG_TERTIARY": "#eaeef2",
        "FG_PRIMARY": "#24292f",
        "FG_SECONDARY": "#656d76",
        "ACCENT_BLUE": "#0969da",
        "ACCENT_GREEN": "#116329",
        "ACCENT_RED": "#cf222e",
        "ACCENT_ORANGE": "#9a6700",
        "ACCENT_TEAL": "#0969da",
        "BORDER": "#d0d7de",
    },
}

class ThemeManager:
    _current = "dark"

    @classmethod
    def get(cls) -> str:
        return cls._current

    @classmethod
    def toggle(cls) -> str:
        cls._current = "light" if cls._current == "dark" else "dark"
        return cls._current

    @classmethod
    def set(cls, theme: str):
        if theme in THEMES:
            cls._current = theme

    @classmethod
    def get_colors(cls) -> dict:
        return THEMES.get(cls._current, THEMES["dark"])

    @classmethod
    def available(cls) -> list:
        return list(THEMES.keys())
