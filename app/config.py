import os
import json
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'data', 'medical_store.db').replace(os.sep, '/')}"
SECRET_KEY = "med-store-secret-key-change-in-production"

DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_EMAIL = "admin@medstore.com"
DEFAULT_ADMIN_PASSWORD = "admin123"
DEFAULT_ADMIN_ROLE = "Admin"

APP_NAME = "Medical Store Management System"
APP_VERSION = "1.0.0"
BACKUP_DIR = os.path.join(BASE_DIR, "data", "backups")
LOG_DIR = os.path.join(BASE_DIR, "data", "logs")


class Config:
    DB_URL = DATABASE_URL
    SECRET_KEY = SECRET_KEY
    APP_NAME = APP_NAME
    APP_VERSION = APP_VERSION
    BACKUP_DIR = BACKUP_DIR
    LOG_DIR = LOG_DIR
    SESSION_EXPIRY = timedelta(hours=8)
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = timedelta(minutes=15)
    LOW_STOCK_THRESHOLD = 10
    EXPIRY_WARNING_DAYS = 30


THEMES = [
    {
        "name": "Classic Blue",
        "icon": "🌊",
        "PRIMARY": "#2563EB", "SECONDARY": "#0EA5E9",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#0F172A", "SURFACE_DARK": "#1E293B",
        "TEXT_DARK": "#F1F5F9", "TEXT_MUTED_DARK": "#64748B",
        "BORDER_DARK": "#334155", "HOVER_DARK": "#334155",
        "BG_LIGHT": "#F8FAFC", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#E2E8F0", "HOVER_LIGHT": "#F1F5F9",
        "HEADER_GRADIENT_L": (41, 99, 235),
    },
    {
        "name": "Emerald Green",
        "icon": "🌿",
        "PRIMARY": "#059669", "SECONDARY": "#34D399",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#0C1F17", "SURFACE_DARK": "#1A3A2A",
        "TEXT_DARK": "#ECFDF5", "TEXT_MUTED_DARK": "#6EE7B7",
        "BORDER_DARK": "#1A3A2A", "HOVER_DARK": "#1A3A2A",
        "BG_LIGHT": "#F0FDF4", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#D1FAE5", "HOVER_LIGHT": "#D1FAE5",
        "HEADER_GRADIENT_L": (5, 150, 105),
    },
    {
        "name": "Royal Purple",
        "icon": "🔮",
        "PRIMARY": "#7C3AED", "SECONDARY": "#A78BFA",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#1E112B", "SURFACE_DARK": "#2E1A40",
        "TEXT_DARK": "#F5F3FF", "TEXT_MUTED_DARK": "#A78BFA",
        "BORDER_DARK": "#2E1A40", "HOVER_DARK": "#2E1A40",
        "BG_LIGHT": "#F5F3FF", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#EDE9FE", "HOVER_LIGHT": "#EDE9FE",
        "HEADER_GRADIENT_L": (124, 58, 237),
    },
    {
        "name": "Ruby Red",
        "icon": "❤️",
        "PRIMARY": "#DC2626", "SECONDARY": "#F87171",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#DC2626",
        "BG_DARK": "#1F0A0A", "SURFACE_DARK": "#3B1515",
        "TEXT_DARK": "#FEF2F2", "TEXT_MUTED_DARK": "#FCA5A5",
        "BORDER_DARK": "#3B1515", "HOVER_DARK": "#3B1515",
        "BG_LIGHT": "#FEF2F2", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#FEE2E2", "HOVER_LIGHT": "#FEE2E2",
        "HEADER_GRADIENT_L": (220, 38, 38),
    },
    {
        "name": "Amber Orange",
        "icon": "🧡",
        "PRIMARY": "#EA580C", "SECONDARY": "#F97316",
        "SUCCESS": "#10B981", "WARNING": "#EA580C", "DANGER": "#EF4444",
        "BG_DARK": "#1F0F06", "SURFACE_DARK": "#3A1F0E",
        "TEXT_DARK": "#FFF7ED", "TEXT_MUTED_DARK": "#FDBA74",
        "BORDER_DARK": "#3A1F0E", "HOVER_DARK": "#3A1F0E",
        "BG_LIGHT": "#FFF7ED", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#FFEDD5", "HOVER_LIGHT": "#FFEDD5",
        "HEADER_GRADIENT_L": (234, 88, 12),
    },
    {
        "name": "Teal Cyan",
        "icon": "💎",
        "PRIMARY": "#0D9488", "SECONDARY": "#2DD4BF",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#0D1B19", "SURFACE_DARK": "#19322E",
        "TEXT_DARK": "#F0FDFA", "TEXT_MUTED_DARK": "#5EEAD4",
        "BORDER_DARK": "#19322E", "HOVER_DARK": "#19322E",
        "BG_LIGHT": "#F0FDFA", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#CCFBF1", "HOVER_LIGHT": "#CCFBF1",
        "HEADER_GRADIENT_L": (13, 148, 136),
    },
    {
        "name": "Pink Rose",
        "icon": "🌸",
        "PRIMARY": "#DB2777", "SECONDARY": "#F472B6",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#1F0D18", "SURFACE_DARK": "#3B1A2C",
        "TEXT_DARK": "#FDF2F8", "TEXT_MUTED_DARK": "#F9A8D4",
        "BORDER_DARK": "#3B1A2C", "HOVER_DARK": "#3B1A2C",
        "BG_LIGHT": "#FDF2F8", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#FCE7F3", "HOVER_LIGHT": "#FCE7F3",
        "HEADER_GRADIENT_L": (219, 39, 119),
    },
    {
        "name": "Deep Indigo",
        "icon": "🔷",
        "PRIMARY": "#4338CA", "SECONDARY": "#818CF8",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#12102A", "SURFACE_DARK": "#1E1B45",
        "TEXT_DARK": "#EEF2FF", "TEXT_MUTED_DARK": "#A5B4FC",
        "BORDER_DARK": "#1E1B45", "HOVER_DARK": "#1E1B45",
        "BG_LIGHT": "#EEF2FF", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#E0E7FF", "HOVER_LIGHT": "#E0E7FF",
        "HEADER_GRADIENT_L": (67, 56, 202),
    },
    {
        "name": "Slate Gray",
        "icon": "⚡",
        "PRIMARY": "#475569", "SECONDARY": "#94A3B8",
        "SUCCESS": "#10B981", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#0F1117", "SURFACE_DARK": "#1E2028",
        "TEXT_DARK": "#F1F5F9", "TEXT_MUTED_DARK": "#64748B",
        "BORDER_DARK": "#2D3039", "HOVER_DARK": "#2D3039",
        "BG_LIGHT": "#F8FAFC", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#E2E8F0", "HOVER_LIGHT": "#E2E8F0",
        "HEADER_GRADIENT_L": (71, 85, 105),
    },
    {
        "name": "Forest Pine",
        "icon": "🌲",
        "PRIMARY": "#15803D", "SECONDARY": "#4ADE80",
        "SUCCESS": "#15803D", "WARNING": "#F59E0B", "DANGER": "#EF4444",
        "BG_DARK": "#0A1A10", "SURFACE_DARK": "#132B1A",
        "TEXT_DARK": "#F0FDF4", "TEXT_MUTED_DARK": "#86EFAC",
        "BORDER_DARK": "#132B1A", "HOVER_DARK": "#132B1A",
        "BG_LIGHT": "#F0FDF4", "SURFACE_LIGHT": "#FFFFFF",
        "TEXT_LIGHT": "#0F172A", "TEXT_MUTED_LIGHT": "#64748B",
        "BORDER_LIGHT": "#BBF7D0", "HOVER_LIGHT": "#BBF7D0",
        "HEADER_GRADIENT_L": (21, 128, 61),
    },
]


def _darken(hex_color, factor=0.85):
    c = hex_color.lstrip("#")
    r = min(255, max(0, int(int(c[0:2], 16) * factor)))
    g = min(255, max(0, int(int(c[2:4], 16) * factor)))
    b = min(255, max(0, int(int(c[4:6], 16) * factor)))
    return f"#{r:02X}{g:02X}{b:02X}"


def _lighten(hex_color, factor=1.15):
    c = hex_color.lstrip("#")
    r = min(255, max(0, int(int(c[0:2], 16) * factor)))
    g = min(255, max(0, int(int(c[2:4], 16) * factor)))
    b = min(255, max(0, int(int(c[4:6], 16) * factor)))
    return f"#{r:02X}{g:02X}{b:02X}"


def _rgb(hex_color):
    c = hex_color.lstrip("#")
    return int(c[0:2], 16), int(c[3:5], 16), int(c[5:7], 16)


class ThemeManager:
    _current = 0
    _custom_overrides = {}
    _CONFIG_FILE = os.path.join(BASE_DIR, "data", "theme_config.json")

    @classmethod
    def _load_config(cls):
        try:
            if os.path.exists(cls._CONFIG_FILE):
                with open(cls._CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                idx = data.get("theme_index", 0)
                cls._current = int(idx) if 0 <= int(idx) < len(THEMES) else 0
                custom = data.get("custom_colors", {})
                cls._custom_overrides = {k.upper(): v for k, v in custom.items()}
        except Exception:
            pass

    @classmethod
    def _save_config(cls):
        try:
            os.makedirs(os.path.dirname(cls._CONFIG_FILE), exist_ok=True)
            data = {
                "theme_index": cls._current,
                "custom_colors": cls._custom_overrides,
            }
            with open(cls._CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    @classmethod
    def current_theme(cls):
        t = dict(THEMES[cls._current])
        t.update(cls._custom_overrides)
        return t

    @classmethod
    def set_theme(cls, index):
        if 0 <= index < len(THEMES):
            cls._current = index
            cls._custom_overrides = {}
            cls._sync_theme_config()
            cls._save_config()

    @classmethod
    def set_custom_colors(cls, colors):
        cls._custom_overrides = {}
        for key, val in colors.items():
            cls._custom_overrides[key.upper()] = val
        cls._sync_theme_config()
        cls._save_config()

    @classmethod
    def get_theme_list(cls):
        return [(i, t["name"], t["icon"], t["PRIMARY"]) for i, t in enumerate(THEMES)]

    @classmethod
    def _sync_theme_config(cls):
        t = cls.current_theme()
        for key, val in t.items():
            if hasattr(ThemeConfig, key.upper()):
                setattr(ThemeConfig, key.upper(), val)

    @classmethod
    def get_3d_button_style(cls, color=None, radius=10, height=40):
        if color is None:
            color = cls.current_theme()["PRIMARY"]
        darker = _darken(color, 0.75)
        light = _lighten(color, 1.3)
        return (
            f"QPushButton {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
            f"    stop:0 {light}, stop:0.3 {color}, stop:1 {darker});"
            f"  color: #FFFFFF; border: none;"
            f"  border-top: 1px solid {_lighten(color, 1.4)};"
            f"  border-radius: {radius}px;"
            f"  font-size: 13px; font-weight: bold;"
            f"  padding: 8px 20px;"
            f"}}"
            f"QPushButton:hover {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
            f"    stop:0 {_lighten(color, 1.5)}, stop:0.3 {_lighten(color, 1.1)}, stop:1 {color});"
            f"}}"
            f"QPushButton:pressed {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
            f"    stop:0 {darker}, stop:1 {_darken(color, 0.65)});"
            f"  border-top: 2px solid {darker};"
            f"  padding-top: 2px;"
            f"}}"
        )

    @classmethod
    def get_outline_button_style(cls, color=None, radius=10):
        if color is None:
            color = cls.current_theme()["PRIMARY"]
        return (
            f"QPushButton {{"
            f"  background-color: transparent; color: {color};"
            f"  border: 2px solid {color};"
            f"  border-radius: {radius}px;"
            f"  font-size: 12px; font-weight: bold;"
            f"  padding: 6px 16px;"
            f"}}"
            f"QPushButton:hover {{"
            f"  background-color: {color}15;"
            f"}}"
            f"QPushButton:pressed {{"
            f"  background-color: {color}30;"
            f"}}"
        )

    @classmethod
    def get_danger_button_style(cls, radius=10):
        return cls.get_3d_button_style(color="#EF4444", radius=radius)

    @classmethod
    def get_success_button_style(cls, radius=10):
        return cls.get_3d_button_style(color="#10B981", radius=radius)

    @classmethod
    def get_warning_button_style(cls, radius=10):
        return cls.get_3d_button_style(color="#F59E0B", radius=radius)


class ThemeConfig:
    PRIMARY = "#2563EB"
    SECONDARY = "#0EA5E9"
    SUCCESS = "#10B981"
    WARNING = "#F59E0B"
    DANGER = "#EF4444"
    BG_DARK = "#0F172A"
    SURFACE_DARK = "#1E293B"
    BG_LIGHT = "#F8FAFC"
    SURFACE_LIGHT = "#FFFFFF"
    TEXT_DARK = "#F1F5F9"
    TEXT_LIGHT = "#0F172A"
    TEXT_MUTED_DARK = "#64748B"
    TEXT_MUTED_LIGHT = "#64748B"
    BORDER_DARK = "#334155"
    BORDER_LIGHT = "#E2E8F0"
    HOVER_DARK = "#334155"
    HOVER_LIGHT = "#F1F5F9"
    HEADER_GRADIENT_L = (41, 99, 235)
    BORDER = "#E2E8F0"
    HOVER = "#DBEAFE"
    BG = "#F8FAFC"
    TEXT = "#0F172A"
    TEXT_MUTED = "#64748B"
    SURFACE = "#FFFFFF"
    BG_SURFACE = "#FFFFFF"

    _custom_colors = {}

    @classmethod
    def set_custom_colors(cls, colors):
        ThemeManager.set_custom_colors(colors)

    @classmethod
    def get_custom_colors(cls):
        return cls._custom_colors.copy()

    @classmethod
    def reset(cls):
        ThemeManager.set_theme(0)

    @classmethod
    def get_header_gradient(cls):
        t = ThemeManager.current_theme()
        r, g, b = t.get("HEADER_GRADIENT_L", (41, 99, 235))
        r2 = min(255, r + 30)
        g2 = min(255, g + 30)
        b2 = min(255, b + 30)
        return f"qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgb({r},{g},{b}), stop:1 rgb({r2},{g2},{b2}))"


ThemeManager._load_config()
ThemeManager._sync_theme_config()
