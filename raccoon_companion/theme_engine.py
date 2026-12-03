"""Curated design system themes and Qt stylesheet generator for Anki UI redesign."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ThemePalette:
    key: str
    is_dark: bool
    name_de: str
    name_en: str
    bg: str
    surface: str
    surface_alt: str
    surface_hover: str
    border: str
    text: str
    text_muted: str
    accent: str
    accent_hover: str
    accent_text: str
    secondary: str
    again: str
    hard: str
    good: str
    easy: str
    new_badge: str
    learn_badge: str
    due_badge: str
    shadow: str


THEMES: Dict[str, ThemePalette] = {
    "cozy_dark": ThemePalette(
        key="cozy_dark",
        is_dark=True,
        name_de="Waschbär Nacht (Dunkel)",
        name_en="Cozy Raccoon Night (Dark)",
        bg="#151820",
        surface="#1e222d",
        surface_alt="#262b38",
        surface_hover="#2d3342",
        border="#333a4b",
        text="#f3efe6",
        text_muted="#9aa4b8",
        accent="#68c39b",
        accent_hover="#7cd3ad",
        accent_text="#0f1d17",
        secondary="#f4a261",
        again="#eb6f7d",
        hard="#f0a354",
        good="#58c488",
        easy="#5ca8ee",
        new_badge="#62a8ea",
        learn_badge="#f29f67",
        due_badge="#68c39b",
        shadow="rgba(0, 0, 0, 0.36)",
    ),
    "cozy_light": ThemePalette(
        key="cozy_light",
        is_dark=False,
        name_de="Warmes Papier (Hell)",
        name_en="Warm Paper (Light)",
        bg="#f5f1e8",
        surface="#ffffff",
        surface_alt="#efe9dc",
        surface_hover="#e7dfd0",
        border="#dfd6c5",
        text="#232832",
        text_muted="#6b7280",
        accent="#2f8f6b",
        accent_hover="#257859",
        accent_text="#ffffff",
        secondary="#e07a5f",
        again="#d94f5c",
        hard="#d9822b",
        good="#2f8f6b",
        easy="#3182ce",
        new_badge="#3182ce",
        learn_badge="#d97706",
        due_badge="#2f8f6b",
        shadow="rgba(35, 40, 50, 0.10)",
    ),
    "midnight_indigo": ThemePalette(
        key="midnight_indigo",
        is_dark=True,
        name_de="Mitternachts-Studio (Dunkel)",
        name_en="Midnight Studio (Dark)",
        bg="#10131d",
        surface="#181d2c",
        surface_alt="#20263a",
        surface_hover="#283049",
        border="#2d3652",
        text="#eef2ff",
        text_muted="#93a0c2",
        accent="#56cfe1",
        accent_hover="#72dce9",
        accent_text="#0b1d24",
        secondary="#a78bfa",
        again="#f47285",
        hard="#f5a65b",
        good="#4fd19b",
        easy="#60a5fa",
        new_badge="#60a5fa",
        learn_badge="#f59e0b",
        due_badge="#4fd19b",
        shadow="rgba(0, 0, 0, 0.42)",
    ),
    "matcha_mint": ThemePalette(
        key="matcha_mint",
        is_dark=False,
        name_de="Matcha & Wald (Hell)",
        name_en="Matcha Forest (Light)",
        bg="#ecf3ed",
        surface="#ffffff",
        surface_alt="#e1ece3",
        surface_hover="#d5e5d8",
        border="#c8dccb",
        text="#1d2b23",
        text_muted="#556b5e",
        accent="#369672",
        accent_hover="#2b7e5f",
        accent_text="#ffffff",
        secondary="#e09f3e",
        again="#d64550",
        hard="#d9822b",
        good="#369672",
        easy="#3b82f6",
        new_badge="#3b82f6",
        learn_badge="#d97706",
        due_badge="#369672",
        shadow="rgba(29, 43, 35, 0.10)",
    ),
    "catppuccin_mocha": ThemePalette(
        key="catppuccin_mocha",
        is_dark=True,
        name_de="Catppuccin Mocha (Dunkel)",
        name_en="Catppuccin Mocha (Dark)",
        bg="#1e1e2e",
        surface="#24273a",
        surface_alt="#313244",
        surface_hover="#3b3e54",
        border="#45475a",
        text="#cdd6f4",
        text_muted="#a6adc8",
        accent="#cba6f7",
        accent_hover="#d8b9fa",
        accent_text="#11111b",
        secondary="#f5c2e7",
        again="#f38ba8",
        hard="#fab387",
        good="#a6e3a1",
        easy="#89b4fa",
        new_badge="#89b4fa",
        learn_badge="#fab387",
        due_badge="#a6e3a1",
        shadow="rgba(17, 17, 27, 0.45)",
    ),
    "nordic_frost": ThemePalette(
        key="nordic_frost",
        is_dark=True,
        name_de="Nordic Frost (Dunkel)",
        name_en="Nordic Frost (Dark)",
        bg="#242933",
        surface="#2e3440",
        surface_alt="#3b4252",
        surface_hover="#434c5e",
        border="#4c566a",
        text="#eceff4",
        text_muted="#aeb8cc",
        accent="#88c0d0",
        accent_hover="#8fbcbb",
        accent_text="#242933",
        secondary="#ebcb8b",
        again="#bf616a",
        hard="#d08770",
        good="#a3be8c",
        easy="#81a1c1",
        new_badge="#81a1c1",
        learn_badge="#ebcb8b",
        due_badge="#a3be8c",
        shadow="rgba(15, 19, 26, 0.42)",
    ),
}


def resolve_theme(theme_key: str, night_mode: bool = False) -> ThemePalette:
    if theme_key == "auto" or theme_key not in THEMES:
        return THEMES["cozy_dark"] if night_mode else THEMES["cozy_light"]
    return THEMES[theme_key]


def build_qt_stylesheet(p: ThemePalette) -> str:
    """Build cohesive modern QSS for Anki's Qt window, menus, dialogs, and controls."""
    return f"""
    QMainWindow, QDialog {{
        background-color: {p.bg};
        color: {p.text};
        font-family: "Segoe UI", "Inter", system-ui, sans-serif;
    }}
    QMenuBar {{
        background-color: {p.surface};
        color: {p.text};
        border-bottom: 1px solid {p.border};
        padding: 3px 6px;
    }}
    QMenuBar::item {{
        background: transparent;
        padding: 5px 10px;
        border-radius: 6px;
    }}
    QMenuBar::item:selected {{
        background-color: {p.surface_hover};
    }}
    QMenu {{
        background-color: {p.surface};
        color: {p.text};
        border: 1px solid {p.border};
        border-radius: 10px;
        padding: 6px;
    }}
    QMenu::item {{
        padding: 6px 22px 6px 12px;
        border-radius: 6px;
    }}
    QMenu::item:selected {{
        background-color: {p.surface_hover};
        color: {p.accent};
    }}
    QMenu::separator {{
        height: 1px;
        background: {p.border};
        margin: 4px 8px;
    }}
    QPushButton {{
        background-color: {p.surface_alt};
        color: {p.text};
        border: 1px solid {p.border};
        border-radius: 9px;
        padding: 6px 14px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {p.surface_hover};
        border-color: {p.accent};
    }}
    QPushButton:pressed {{
        background-color: {p.surface};
    }}
    QPushButton[accent="true"] {{
        background-color: {p.accent};
        color: {p.accent_text};
        border: none;
    }}
    QPushButton[accent="true"]:hover {{
        background-color: {p.accent_hover};
    }}
    QLineEdit, QSpinBox, QComboBox, QTextEdit, QPlainTextEdit {{
        background-color: {p.surface};
        color: {p.text};
        border: 1px solid {p.border};
        border-radius: 8px;
        padding: 5px 9px;
        selection-background-color: {p.accent};
        selection-color: {p.accent_text};
    }}
    QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{
        border: 1px solid {p.accent};
    }}
    QTabWidget::pane {{
        border: 1px solid {p.border};
        border-radius: 12px;
        background-color: {p.surface};
        padding: 8px;
    }}
    QTabBar::tab {{
        background-color: {p.surface_alt};
        color: {p.text_muted};
        border: 1px solid {p.border};
        padding: 7px 14px;
        margin-right: 4px;
        border-top-left-radius: 9px;
        border-top-right-radius: 9px;
        font-weight: 600;
    }}
    QTabBar::tab:selected {{
        background-color: {p.surface};
        color: {p.accent};
        border-bottom-color: {p.surface};
    }}
    QProgressBar {{
        background-color: {p.surface_alt};
        border: 1px solid {p.border};
        border-radius: 7px;
        text-align: center;
        color: {p.text};
        min-height: 14px;
    }}
    QProgressBar::chunk {{
        background-color: {p.accent};
        border-radius: 6px;
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        background: {p.surface_alt};
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {p.accent};
        width: 16px;
        height: 16px;
        margin: -5px 0;
        border-radius: 8px;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 9px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {p.border};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {p.text_muted};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QStatusBar {{
        background-color: {p.surface};
        color: {p.text_muted};
        border-top: 1px solid {p.border};
    }}
    """
