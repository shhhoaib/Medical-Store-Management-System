from app.config import ThemeManager


def theme_colors(is_dark):
    t = ThemeManager.current_theme()
    p = t["PRIMARY"]
    r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
    if is_dark:
        colors = {
            "bg": t["BG_DARK"],
            "surface": t["SURFACE_DARK"],
            "text": t["TEXT_DARK"],
            "text_muted": t["TEXT_MUTED_DARK"],
            "border": t["BORDER_DARK"],
            "hover": t["HOVER_DARK"],
            "input_bg": t["BORDER_DARK"],
            "input_text": t["TEXT_DARK"],
        }
    else:
        colors = {
            "bg": t["BG_LIGHT"],
            "surface": t["SURFACE_LIGHT"],
            "text": t["TEXT_LIGHT"],
            "text_muted": t["TEXT_MUTED_LIGHT"],
            "border": t["BORDER_LIGHT"],
            "hover": t["HOVER_LIGHT"],
            "input_bg": t["SURFACE_LIGHT"],
            "input_text": t["TEXT_LIGHT"],
        }
    colors["p"] = p
    colors["p_light"] = f"#{min(255,r+40):02X}{min(255,g+40):02X}{min(255,b+40):02X}"
    colors["p_dark"] = f"#{max(0,r-30):02X}{max(0,g-30):02X}{max(0,b-30):02X}"
    colors["p_hover"] = colors["p_light"]
    return colors


def primary_3d_button(p, p_light, p_dark, radius=8, font_size=12, padding="8px 16px"):
    return f"""
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
        color: #FFFFFF; border: none;
        border-top: 1px solid {p_light};
        border-radius: {radius}px;
        padding: {padding}; font-size: {font_size}px; font-weight: bold;
    """


def primary_3d_button_hover(p_light, p):
    return f"""
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {p_light}, stop:0.3 {p_light}, stop:1 {p});
    """


def primary_3d_button_pressed(p_dark):
    return f"""
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {p_dark}, stop:1 {p_dark});
        padding-top: 2px;
    """


def secondary_button(colors, radius=8, padding="8px 16px", font_size=12):
    return f"""
        background-color: {colors['surface']}; color: {colors['text_muted']};
        border: 1px solid {colors['border']};
        border-radius: {radius}px;
        padding: {padding}; font-size: {font_size}px; font-weight: bold;
    """


def secondary_button_hover(colors):
    return f"background-color: {colors['hover']}; border-color: {colors['p']}; color: {colors['p']};"


def input_style(colors, radius=8, padding="8px 14px", font_size=12):
    return f"""
        background-color: {colors['input_bg']}; color: {colors['input_text']};
        border: 1px solid {colors['border']};
        border-radius: {radius}px; padding: {padding}; font-size: {font_size}px;
    """


def input_focus(colors):
    return f"border: 2px solid {colors['p']};"


def menu_style(colors, radius=8, padding="4px"):
    return f"""
        background-color: {colors['surface']}; border: 1px solid {colors['border']};
        border-radius: {radius}px; padding: {padding};
    """


def menu_item_selected(colors):
    return f"background-color: {colors['hover']}; color: {colors['p']};"
