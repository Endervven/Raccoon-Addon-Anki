"""Onigiri-inspired Bento UI redesign, sidebar, SVG rings, heatmap, and custom deck cards."""

from __future__ import annotations

from datetime import date, timedelta
import html
import json
from typing import Dict, List

from .companion_state import ACCESSORY_CATALOG, CompanionState
from .theme_engine import ThemePalette


DEFAULT_BENTO_ORDER = ["goal_ring", "heatmap", "companion_lounge", "decks", "weekly_chart"]


def _base_vars(p: ThemePalette, radius: int = 18) -> str:
    r = max(8, min(28, int(radius)))
    return f"""
    :root {{
        --rc-bg: {p.bg};
        --rc-surface: {p.surface};
        --rc-surface-alt: {p.surface_alt};
        --rc-surface-hover: {p.surface_hover};
        --rc-border: {p.border};
        --rc-text: {p.text};
        --rc-muted: {p.text_muted};
        --rc-accent: {p.accent};
        --rc-accent-hover: {p.accent_hover};
        --rc-accent-text: {p.accent_text};
        --rc-secondary: {p.secondary};
        --rc-again: {p.again};
        --rc-hard: {p.hard};
        --rc-good: {p.good};
        --rc-easy: {p.easy};
        --rc-new: {p.new_badge};
        --rc-learn: {p.learn_badge};
        --rc-due: {p.due_badge};
        --rc-shadow: {p.shadow};
        --rc-radius: {r}px;
    }}
    """


def _toolbar_css(p: ThemePalette, focus_mode: bool, radius: int) -> str:
    opacity_rule = "opacity: 0.42; transition: opacity 0.2s ease;" if focus_mode else ""
    hover_rule = "body:hover { opacity: 1; }" if focus_mode else ""
    return f"""
    {_base_vars(p, radius)}
    body {{
        background: var(--rc-surface) !important;
        color: var(--rc-text) !important;
        border-bottom: 1px solid var(--rc-border) !important;
        font-family: "Segoe UI", "Inter", system-ui, sans-serif !important;
        padding: 4px 12px !important;
        {opacity_rule}
    }}
    {hover_rule}
    #header {{
        background: transparent !important;
        border: none !important;
    }}
    .hitem {{
        display: inline-block;
        padding: 5px 14px !important;
        margin: 2px 4px !important;
        border-radius: 999px !important;
        color: var(--rc-text) !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        text-decoration: none !important;
        transition: background 0.16s ease, color 0.16s ease, transform 0.12s ease;
    }}
    .hitem:hover {{
        background: var(--rc-surface-hover) !important;
        color: var(--rc-accent) !important;
        transform: translateY(-1px);
    }}
    """


def _deckbrowser_css(p: ThemePalette, radius: int) -> str:
    return f"""
    {_base_vars(p, radius)}
    * {{
        box-sizing: border-box;
    }}
    html, body {{
        background: var(--rc-bg) !important;
        color: var(--rc-text) !important;
        font-family: "Segoe UI", "Inter", system-ui, sans-serif !important;
        margin: 0 !important;
        padding: 0 !important;
        min-height: 100vh;
    }}
    .rc-shell {{
        display: flex;
        min-height: 100vh;
        width: 100%;
        gap: 18px;
        padding: 16px 20px 88px 18px;
        max-width: 1380px;
        margin: 0 auto;
        align-items: flex-start;
    }}
    /* --- ONIGIRI-STYLE LEFT SIDEBAR --- */
    .rc-sidebar {{
        width: 242px;
        flex-shrink: 0;
        background: var(--rc-surface);
        border: 1px solid var(--rc-border);
        border-radius: var(--rc-radius);
        box-shadow: 0 10px 28px var(--rc-shadow);
        padding: 16px 14px;
        display: flex;
        flex-direction: column;
        gap: 14px;
        position: sticky;
        top: 14px;
    }}
    .rc-sidebar.collapsed {{
        width: 66px;
        padding: 14px 8px;
        align-items: center;
    }}
    .rc-sidebar.collapsed .rc-hide-on-collapse {{
        display: none !important;
    }}
    .rc-profile-box {{
        background: linear-gradient(145deg, var(--rc-surface-alt), var(--rc-surface));
        border: 1px solid var(--rc-border);
        border-radius: calc(var(--rc-radius) - 4px);
        padding: 12px;
        display: flex;
        flex-direction: column;
        gap: 8px;
    }}
    .rc-profile-top {{
        display: flex;
        align-items: center;
        gap: 10px;
    }}
    .rc-avatar {{
        width: 42px;
        height: 42px;
        border-radius: 13px;
        background: linear-gradient(135deg, var(--rc-accent), var(--rc-secondary));
        color: var(--rc-accent-text);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        flex-shrink: 0;
        box-shadow: 0 4px 12px var(--rc-shadow);
    }}
    .rc-username {{
        font-size: 14px;
        font-weight: 700;
        color: var(--rc-text);
        line-height: 1.2;
    }}
    .rc-bio {{
        font-size: 11.5px;
        color: var(--rc-muted);
        margin-top: 2px;
    }}
    .rc-xp-bar {{
        height: 7px;
        width: 100%;
        background: var(--rc-bg);
        border-radius: 999px;
        overflow: hidden;
        border: 1px solid var(--rc-border);
    }}
    .rc-xp-fill {{
        height: 100%;
        background: linear-gradient(90deg, var(--rc-accent), var(--rc-secondary));
        border-radius: 999px;
    }}
    .rc-wallet-row {{
        display: flex;
        justify-content: space-between;
        font-size: 11.5px;
        font-weight: 600;
        color: var(--rc-muted);
    }}
    .rc-nav-group {{
        display: flex;
        flex-direction: column;
        gap: 4px;
    }}
    .rc-nav-label {{
        font-size: 10.5px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--rc-muted);
        font-weight: 700;
        padding: 4px 8px 2px 8px;
    }}
    .rc-nav-btn {{
        appearance: none;
        width: 100%;
        border: 1px solid transparent;
        background: transparent;
        color: var(--rc-text);
        border-radius: 11px;
        padding: 8px 10px;
        font-size: 13px;
        font-weight: 600;
        display: flex;
        align-items: center;
        gap: 10px;
        cursor: pointer;
        text-align: left;
        transition: background 0.14s ease, border-color 0.14s ease, transform 0.1s ease;
    }}
    .rc-nav-btn:hover {{
        background: var(--rc-surface-hover);
        border-color: var(--rc-border);
        color: var(--rc-accent);
        transform: translateX(2px);
    }}
    .rc-nav-btn.active {{
        background: color-mix(in srgb, var(--rc-accent) 16%, var(--rc-surface));
        border-color: color-mix(in srgb, var(--rc-accent) 45%, var(--rc-border));
        color: var(--rc-accent);
    }}

    /* --- MAIN BENTO WORKSPACE --- */
    .rc-main {{
        flex: 1;
        min-width: 0;
        display: flex;
        flex-direction: column;
        gap: 14px;
    }}
    .rc-topbar-strip {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        background: var(--rc-surface);
        border: 1px solid var(--rc-border);
        border-radius: var(--rc-radius);
        padding: 10px 16px;
        box-shadow: 0 6px 18px var(--rc-shadow);
    }}
    .rc-topbar-title {{
        font-size: 16px;
        font-weight: 700;
        display: flex;
        align-items: center;
        gap: 8px;
    }}
    .rc-topbar-sub {{
        font-size: 12px;
        color: var(--rc-muted);
    }}
    .rc-bento-grid {{
        display: grid;
        grid-template-columns: repeat(12, minmax(0, 1fr));
        gap: 14px;
    }}
    .rc-bento-box {{
        grid-column: span 4;
        background: var(--rc-surface);
        border: 1px solid var(--rc-border);
        border-radius: var(--rc-radius);
        box-shadow: 0 8px 24px var(--rc-shadow);
        padding: 15px 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        transition: transform 0.16s ease, border-color 0.16s ease, opacity 0.16s ease;
    }}
    .rc-bento-box.span-6 {{
        grid-column: span 6;
    }}
    .rc-bento-box.span-12 {{
        grid-column: 1 / -1;
    }}
    .rc-bento-box.dragging {{
        opacity: 0.45;
        transform: scale(0.98);
    }}
    .rc-bento-box.drag-over {{
        border-color: var(--rc-accent);
        box-shadow: 0 0 0 2px color-mix(in srgb, var(--rc-accent) 40%, transparent);
    }}
    @media (max-width: 1040px) {{
        .rc-bento-box {{ grid-column: span 6; }}
        .rc-bento-box.span-6 {{ grid-column: span 12; }}
    }}
    @media (max-width: 740px) {{
        .rc-shell {{ flex-direction: column; }}
        .rc-sidebar {{ width: 100%; position: static; }}
        .rc-bento-box, .rc-bento-box.span-6 {{ grid-column: 1 / -1; }}
    }}
    .rc-box-head {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }}
    .rc-box-title {{
        font-size: 13.5px;
        font-weight: 700;
        color: var(--rc-text);
        display: flex;
        align-items: center;
        gap: 7px;
    }}
    .rc-drag-handle {{
        cursor: grab;
        color: var(--rc-muted);
        font-size: 14px;
        padding: 2px 6px;
        border-radius: 7px;
        user-select: none;
    }}
    .rc-drag-handle:hover {{
        background: var(--rc-surface-hover);
        color: var(--rc-text);
    }}

    /* --- CUSTOM GOAL RING --- */
    .rc-ring-row {{
        display: flex;
        align-items: center;
        gap: 14px;
    }}
    .rc-ring-wrap {{
        position: relative;
        width: 82px;
        height: 82px;
        flex-shrink: 0;
    }}
    .rc-ring-center {{
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 15px;
    }}
    .rc-ring-center small {{
        font-size: 10px;
        color: var(--rc-muted);
        font-weight: 600;
    }}
    .rc-stat-chips {{
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
    }}
    .rc-chip {{
        padding: 4px 9px;
        border-radius: 999px;
        font-size: 11.5px;
        font-weight: 600;
        background: var(--rc-surface-alt);
        border: 1px solid var(--rc-border);
        color: var(--rc-text);
    }}

    /* --- ACTIVITY HEATMAP --- */
    .rc-heatmap-grid {{
        display: grid;
        grid-template-columns: repeat(12, minmax(0, 1fr));
        gap: 4px;
    }}
    .rc-heatmap-col {{
        display: flex;
        flex-direction: column;
        gap: 4px;
    }}
    .rc-hm-cell {{
        width: 100%;
        aspect-ratio: 1 / 1;
        border-radius: 3.5px;
        background: var(--rc-surface-alt);
        border: 1px solid color-mix(in srgb, var(--rc-border) 55%, transparent);
    }}
    .rc-hm-1 {{ background: color-mix(in srgb, var(--rc-accent) 28%, var(--rc-surface-alt)); }}
    .rc-hm-2 {{ background: color-mix(in srgb, var(--rc-accent) 52%, var(--rc-surface-alt)); }}
    .rc-hm-3 {{ background: color-mix(in srgb, var(--rc-accent) 78%, var(--rc-surface-alt)); }}
    .rc-hm-4 {{ background: var(--rc-accent); }}

    /* --- WEEKLY BARS --- */
    .rc-week-bars {{
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 8px;
        height: 88px;
        padding-top: 8px;
    }}
    .rc-wbar-col {{
        flex: 1;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 4px;
        height: 100%;
        justify-content: flex-end;
    }}
    .rc-wbar-track {{
        width: 100%;
        max-width: 24px;
        flex: 1;
        background: var(--rc-surface-alt);
        border-radius: 6px;
        display: flex;
        align-items: flex-end;
        overflow: hidden;
    }}
    .rc-wbar-fill {{
        width: 100%;
        background: linear-gradient(180deg, var(--rc-accent), var(--rc-secondary));
        border-radius: 6px;
    }}
    .rc-wbar-lbl {{
        font-size: 10px;
        color: var(--rc-muted);
        font-weight: 600;
    }}

    /* --- CUSTOM BUTTONS --- */
    .rc-btn {{
        appearance: none;
        border: 1px solid var(--rc-border);
        background: var(--rc-surface-alt);
        color: var(--rc-text);
        border-radius: 10px;
        padding: 6px 11px;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.14s ease;
    }}
    .rc-btn:hover {{
        border-color: var(--rc-accent);
        background: var(--rc-surface-hover);
        color: var(--rc-accent);
        transform: translateY(-1px);
    }}
    .rc-btn-primary {{
        background: linear-gradient(135deg, var(--rc-accent), var(--rc-secondary));
        color: var(--rc-accent-text);
        border-color: transparent;
    }}
    .rc-btn-primary:hover {{
        color: var(--rc-accent-text);
        filter: brightness(1.06);
    }}

    /* --- CUSTOM DECK CARDS --- */
    .rc-deck-toolbar {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        flex-wrap: wrap;
    }}
    .rc-search {{
        flex: 1;
        min-width: 180px;
        background: var(--rc-bg);
        color: var(--rc-text);
        border: 1px solid var(--rc-border);
        border-radius: 11px;
        padding: 7px 12px;
        font-size: 13px;
        outline: none;
    }}
    .rc-search:focus {{
        border-color: var(--rc-accent);
    }}
    .rc-decks-container {{
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
        gap: 10px;
    }}
    .rc-decks-container.list-mode {{
        grid-template-columns: 1fr;
        gap: 7px;
    }}
    .rc-deck-card {{
        background: var(--rc-surface-alt);
        border: 1px solid var(--rc-border);
        border-radius: 14px;
        padding: 12px 14px;
        display: flex;
        flex-direction: column;
        gap: 9px;
        cursor: pointer;
        transition: transform 0.14s ease, border-color 0.14s ease, background 0.14s ease;
    }}
    .rc-deck-card:hover {{
        transform: translateY(-2px);
        border-color: var(--rc-accent);
        background: var(--rc-surface-hover);
    }}
    .rc-deck-card.current {{
        border-color: var(--rc-accent);
        box-shadow: 0 0 0 1px color-mix(in srgb, var(--rc-accent) 35%, transparent);
    }}
    .rc-deck-card.is-subdeck {{
        margin-left: calc(var(--depth, 1) * 14px);
        background: color-mix(in srgb, var(--rc-surface) 70%, var(--rc-surface-alt));
    }}
    .rc-decks-container.list-mode .rc-deck-card {{
        flex-direction: row;
        align-items: center;
        justify-content: space-between;
        padding: 10px 14px;
    }}
    .rc-deck-head {{
        display: flex;
        align-items: center;
        gap: 6px;
        min-width: 0;
    }}
    .rc-deck-collapse {{
        border: none;
        background: var(--rc-surface);
        color: var(--rc-muted);
        border-radius: 6px;
        width: 22px;
        height: 22px;
        font-size: 11px;
        cursor: pointer;
        flex-shrink: 0;
    }}
    .rc-deck-name {{
        font-size: 14px;
        font-weight: 700;
        color: var(--rc-text);
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }}
    .rc-deck-counts {{
        display: flex;
        align-items: center;
        gap: 6px;
        flex-wrap: wrap;
    }}
    .rc-cnt-pill {{
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
    }}
    .rc-cnt-new {{
        background: color-mix(in srgb, var(--rc-new) 18%, transparent);
        color: var(--rc-new);
    }}
    .rc-cnt-learn {{
        background: color-mix(in srgb, var(--rc-learn) 18%, transparent);
        color: var(--rc-learn);
    }}
    .rc-cnt-due {{
        background: color-mix(in srgb, var(--rc-due) 18%, transparent);
        color: var(--rc-due);
    }}
    .rc-cnt-zero {{
        background: var(--rc-surface);
        color: var(--rc-muted);
        opacity: 0.55;
    }}
    .rc-deck-foot {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }}
    .rc-deck-gear {{
        border: 1px solid var(--rc-border);
        background: var(--rc-surface);
        color: var(--rc-muted);
        border-radius: 8px;
        padding: 4px 8px;
        font-size: 12px;
        cursor: pointer;
    }}
    .rc-deck-gear:hover {{
        color: var(--rc-accent);
        border-color: var(--rc-accent);
    }}
    .rc-native-hidden {{
        display: none !important;
    }}
    """


def _overview_css(p: ThemePalette, radius: int) -> str:
    return f"""
    {_base_vars(p, radius)}
    html, body {{
        background: var(--rc-bg) !important;
        color: var(--rc-text) !important;
        font-family: "Segoe UI", "Inter", system-ui, sans-serif !important;
        padding: 24px 16px !important;
    }}
    body > center {{
        max-width: 580px;
        margin: 14px auto !important;
        padding: 28px 32px;
        background: var(--rc-surface);
        border: 1px solid var(--rc-border);
        border-radius: var(--rc-radius);
        box-shadow: 0 12px 32px var(--rc-shadow);
    }}
    h3 {{
        font-size: 22px !important;
        font-weight: 800 !important;
        color: var(--rc-text) !important;
        margin-bottom: 16px !important;
    }}
    table {{
        width: 100%;
        background: var(--rc-surface-alt);
        border: 1px solid var(--rc-border);
        border-radius: 14px;
        padding: 10px 14px;
        margin-bottom: 16px;
    }}
    #study {{
        background: linear-gradient(135deg, var(--rc-accent), var(--rc-secondary)) !important;
        color: var(--rc-accent-text) !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 12px 34px !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        cursor: pointer !important;
        box-shadow: 0 8px 20px var(--rc-shadow) !important;
        transition: transform 0.14s ease, filter 0.14s ease !important;
    }}
    #study:hover {{
        transform: translateY(-2px);
        filter: brightness(1.06);
    }}
    button {{
        background: var(--rc-surface-alt) !important;
        color: var(--rc-text) !important;
        border: 1px solid var(--rc-border) !important;
        border-radius: 10px !important;
        padding: 6px 14px !important;
        font-weight: 600 !important;
        cursor: pointer;
    }}
    button:hover {{
        border-color: var(--rc-accent) !important;
    }}
    """


def _reviewer_css(p: ThemePalette, modern_cards: bool, focus_mode: bool, radius: int) -> str:
    card_frame = ""
    if modern_cards:
        card_frame = """
        #qa {
            max-width: 780px;
            margin: 18px auto !important;
            padding: 30px 32px !important;
            background: var(--rc-surface);
            border: 1px solid var(--rc-border);
            border-radius: var(--rc-radius);
            box-shadow: 0 12px 32px var(--rc-shadow);
            animation: rcFadeIn 0.2s ease-out;
        }
        @keyframes rcFadeIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }
        """
    focus_css = (
        """
        #qa {
            max-width: 720px;
            box-shadow: 0 20px 50px var(--rc-shadow) !important;
        }
        """
        if focus_mode
        else ""
    )
    return f"""
    {_base_vars(p, radius)}
    html, body {{
        background: var(--rc-bg) !important;
        color: var(--rc-text) !important;
        font-family: "Segoe UI", "Inter", system-ui, sans-serif !important;
    }}
    {card_frame}
    {focus_css}
    """


def _bottom_bar_css(p: ThemePalette, pill_buttons: bool, radius: int) -> str:
    btn_radius = "999px" if pill_buttons else "10px"
    return f"""
    {_base_vars(p, radius)}
    html, body {{
        background: var(--rc-surface) !important;
        color: var(--rc-text) !important;
        border-top: 1px solid var(--rc-border) !important;
        font-family: "Segoe UI", "Inter", system-ui, sans-serif !important;
        padding: 5px 12px !important;
    }}
    button, .stat {{
        font-family: "Segoe UI", "Inter", system-ui, sans-serif !important;
    }}
    button {{
        background: var(--rc-surface-alt) !important;
        color: var(--rc-text) !important;
        border: 1px solid var(--rc-border) !important;
        border-radius: {btn_radius} !important;
        padding: 7px 20px !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        cursor: pointer !important;
        transition: transform 0.12s ease, border-color 0.15s ease, background 0.15s ease !important;
    }}
    button:hover {{
        transform: translateY(-1px);
        background: var(--rc-surface-hover) !important;
        border-color: var(--rc-accent) !important;
    }}
    button#ansbut {{
        background: linear-gradient(135deg, var(--rc-accent), var(--rc-secondary)) !important;
        color: var(--rc-accent-text) !important;
        border-color: transparent !important;
        padding: 9px 30px !important;
    }}
    button[onclick*="easeCard(1)"] {{
        border-color: color-mix(in srgb, var(--rc-again) 55%, var(--rc-border)) !important;
        color: var(--rc-again) !important;
    }}
    button[onclick*="easeCard(2)"] {{
        border-color: color-mix(in srgb, var(--rc-hard) 55%, var(--rc-border)) !important;
        color: var(--rc-hard) !important;
    }}
    button[onclick*="easeCard(3)"] {{
        border-color: color-mix(in srgb, var(--rc-good) 55%, var(--rc-border)) !important;
        color: var(--rc-good) !important;
    }}
    button[onclick*="easeCard(4)"] {{
        border-color: color-mix(in srgb, var(--rc-easy) 55%, var(--rc-border)) !important;
        color: var(--rc-easy) !important;
    }}
    .nobold {{
        color: var(--rc-muted) !important;
        font-weight: 600 !important;
    }}
    """


def _build_heatmap_html(state: CompanionState) -> str:
    today = date.today()
    start = today - timedelta(days=83)
    goal = max(1, state.daily_goal)
    cols: List[str] = []
    for week in range(12):
        cells: List[str] = []
        for day in range(7):
            d = start + timedelta(days=week * 7 + day)
            iso = d.isoformat()
            cnt = int(state.daily_history.get(iso, 0))
            lvl = ""
            if cnt > 0:
                ratio = cnt / goal
                if ratio >= 1.0:
                    lvl = "rc-hm-4"
                elif ratio >= 0.6:
                    lvl = "rc-hm-3"
                elif ratio >= 0.25:
                    lvl = "rc-hm-2"
                else:
                    lvl = "rc-hm-1"
            cells.append(f'<div class="rc-hm-cell {lvl}" title="{iso}: {cnt}"></div>')
        cols.append(f'<div class="rc-heatmap-col">{"".join(cells)}</div>')
    return f'<div class="rc-heatmap-grid">{"".join(cols)}</div>'


def _build_weekly_bars_html(state: CompanionState) -> str:
    today = date.today()
    vals = []
    for offset in range(6, -1, -1):
        d = today - timedelta(days=offset)
        vals.append((d.strftime("%d.%m"), int(state.daily_history.get(d.isoformat(), 0))))
    max_v = max(state.daily_goal, max((v for _, v in vals), default=1), 10)
    cols = []
    for lbl, v in vals:
        pct = min(100, int(round((v / max_v) * 100))) if v > 0 else 0
        cols.append(
            f'<div class="rc-wbar-col" title="{lbl}: {v}">'
            f'<div class="rc-wbar-track"><div class="rc-wbar-fill" style="height:{pct}%"></div></div>'
            f'<span class="rc-wbar-lbl">{lbl}</span></div>'
        )
    return f'<div class="rc-week-bars">{"".join(cols)}</div>'


def build_onigiri_shell_html(
    state: CompanionState,
    redesign_cfg: dict,
    profile_cfg: dict,
) -> str:
    de = state.language != "en"
    username = html.escape(str(profile_cfg.get("username", "Lern-Waschbär" if de else "Study Raccoon")))
    bio = html.escape(str(profile_cfg.get("bio", "Jeden Tag ein paar Karten!" if de else "A few cards every day!")))
    acc_icon = str(ACCESSORY_CATALOG.get(state.accessory, {}).get("icon", "🦝"))

    today = state.today_cards
    goal = max(1, state.daily_goal)
    goal_pct = min(100, int(round((today / goal) * 100)))
    circ = 2 * 3.14159 * 33.0
    dash_offset = circ * (1.0 - goal_pct / 100.0)

    deck_view = str(redesign_cfg.get("deck_view_mode", "grid"))
    hidden = set(redesign_cfg.get("hidden_widgets", []) or [])
    order = [w for w in (redesign_cfg.get("bento_order") or DEFAULT_BENTO_ORDER) if w in DEFAULT_BENTO_ORDER]
    for w in DEFAULT_BENTO_ORDER:
        if w not in order:
            order.append(w)

    sidebar_html = ""

    widgets: Dict[str, str] = {}

    widgets["goal_ring"] = f"""
    <section class="rc-bento-box" draggable="true" data-widget-id="goal_ring">
        <div class="rc-box-head">
            <div class="rc-box-title">🎯 {"Tagesziel & Serie" if de else "Daily Goal & Streak"}</div>
            <span class="rc-drag-handle" title="{"Ziehen zum Umordnen" if de else "Drag to rearrange"}">⋮⋮</span>
        </div>
        <div class="rc-ring-row">
            <div class="rc-ring-wrap">
                <svg width="82" height="82" viewBox="0 0 82 82">
                    <circle cx="41" cy="41" r="33" fill="none" stroke="var(--rc-surface-alt)" stroke-width="8"/>
                    <circle cx="41" cy="41" r="33" fill="none" stroke="var(--rc-accent)" stroke-width="8"
                        stroke-linecap="round" stroke-dasharray="{circ:.2f}" stroke-dashoffset="{dash_offset:.2f}"
                        transform="rotate(-90 41 41)"/>
                </svg>
                <div class="rc-ring-center">{goal_pct}%<small>{today}/{goal}</small></div>
            </div>
            <div class="rc-stat-chips">
                <span class="rc-chip">🔥 {state.streak} {"Serie" if de else "Streak"}</span>
                <span class="rc-chip">🌰 {state.acorns} {"Eicheln" if de else "Acorns"}</span>
                <span class="rc-chip">⏱ {state.pomodoros_completed} Pomo</span>
                <span class="rc-chip">🃏 {state.session_cards} {"Sitzung" if de else "Session"}</span>
            </div>
        </div>
    </section>
    """

    widgets["heatmap"] = f"""
    <section class="rc-bento-box" draggable="true" data-widget-id="heatmap">
        <div class="rc-box-head">
            <div class="rc-box-title">🟩 {"12-Wochen Aktivität" if de else "12-Week Heatmap"}</div>
            <span class="rc-drag-handle" title="{"Ziehen zum Umordnen" if de else "Drag to rearrange"}">⋮⋮</span>
        </div>
        {_build_heatmap_html(state)}
        <div style="font-size:11.5px;color:var(--rc-muted);display:flex;justify-content:space-between;">
            <span>{"Heute" if de else "Today"}: {today}</span>
            <span>{"Ziel" if de else "Goal"}: {goal}/d</span>
        </div>
    </section>
    """

    pomo_btn = f"{'⏸' if state.pomodoro.running else '▶'} {state.pomodoro.formatted()}"
    widgets["companion_lounge"] = f"""
    <section class="rc-bento-box" draggable="true" data-widget-id="companion_lounge">
        <div class="rc-box-head">
            <div class="rc-box-title">{acc_icon} {"Waschbär Lounge" if de else "Raccoon Lounge"}</div>
            <span class="rc-drag-handle" title="{"Ziehen zum Umordnen" if de else "Drag to rearrange"}">⋮⋮</span>
        </div>
        <div style="font-size:12.5px;color:var(--rc-muted);">
            Lv.{state.level} · {html.escape(state.title)} · ♥ {state.pets}
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
            <button class="rc-btn" onclick="pycmd('raccoon:pet')">♥ {"Streicheln" if de else "Pet"}</button>
            <button class="rc-btn" onclick="pycmd('raccoon:feed')">🍓 {"Snack" if de else "Treat"}</button>
            <button class="rc-btn" onclick="pycmd('raccoon:wash')">✨ {"Waschen" if de else "Wash"}</button>
            <button class="rc-btn rc-btn-primary" onclick="pycmd('raccoon:toggle_pomo')">{pomo_btn}</button>
        </div>
    </section>
    """

    widgets["weekly_chart"] = f"""
    <section class="rc-bento-box span-6" draggable="true" data-widget-id="weekly_chart">
        <div class="rc-box-head">
            <div class="rc-box-title">📈 {"7-Tage Lernverlauf" if de else "7-Day Study History"}</div>
            <span class="rc-drag-handle" title="{"Ziehen zum Umordnen" if de else "Drag to rearrange"}">⋮⋮</span>
        </div>
        {_build_weekly_bars_html(state)}
    </section>
    """

    widgets["decks"] = f"""
    <section class="rc-bento-box span-12" draggable="true" data-widget-id="decks">
        <div class="rc-box-head">
            <div class="rc-box-title">📚 {"Deine Stapel" if de else "Your Decks"}</div>
            <div style="display:flex;align-items:center;gap:6px;">
                <button class="rc-btn" onclick="rcSetDeckView('grid')">⊞ {"Kacheln" if de else "Grid"}</button>
                <button class="rc-btn" onclick="rcSetDeckView('list')">☰ {"Liste" if de else "List"}</button>
                <span class="rc-drag-handle" title="{"Ziehen zum Umordnen" if de else "Drag to rearrange"}">⋮⋮</span>
            </div>
        </div>
        <div class="rc-deck-toolbar">
            <input id="rc-deck-search" class="rc-search" type="search"
                placeholder="{"Stapel durchsuchen…" if de else "Filter decks…"}"
                oninput="rcFilterDecks(this.value)"/>
        </div>
        <div id="rc-decks-container" class="rc-decks-container {"list-mode" if deck_view == "list" else ""}"></div>
    </section>
    """

    rendered_boxes = [widgets[w] for w in order if w in widgets and w not in hidden]
    if not redesign_cfg.get("show_deck_dashboard", True):
        rendered_boxes = [widgets["decks"]]

    top_title = f"Willkommen zurück, {username}!" if de else f"Welcome back, {username}!"
    top_sub = (
        "Ziehe die Boxen am ⋮⋮-Griff, um dein Dashboard frei anzuordnen."
        if de
        else "Drag boxes by the ⋮⋮ handle to rearrange your workspace."
    )

    shell = f"""
    <div class="rc-shell">
        {sidebar_html}
        <main class="rc-main">
            <div class="rc-topbar-strip">
                <div>
                    <div class="rc-topbar-title">✨ {top_title}</div>
                    <div class="rc-topbar-sub">{top_sub}</div>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;">
                    <button class="rc-btn" onclick="pycmd('raccoon:toggle_focus')">🧘 {"Fokus" if de else "Focus"}</button>
                    <button class="rc-btn rc-btn-primary" onclick="pycmd('raccoon:open_studio')">⚙️ {"Studio & Layout" if de else "Studio & Layout"}</button>
                </div>
            </div>
            <div class="rc-bento-grid" id="rc-bento-grid">
                {"".join(rendered_boxes)}
            </div>
        </main>
    </div>
    """

    script = f"""
    <script>
    (function() {{
        const DE = {"true" if de else "false"};
        window.rcToggleSidebar = function() {{
            const sb = document.getElementById("rc-sidebar");
            if (sb) sb.classList.toggle("collapsed");
        }};
        window.rcSetDeckView = function(mode) {{
            const c = document.getElementById("rc-decks-container");
            if (c) {{
                c.classList.toggle("list-mode", mode === "list");
            }}
            if (typeof pycmd === "function") {{
                pycmd("raccoon:toggle_deck_view:" + mode);
            }}
        }};
        window.rcFilterDecks = function(q) {{
            const term = (q || "").trim().toLowerCase();
            document.querySelectorAll(".rc-deck-card").forEach(function(card) {{
                const name = (card.dataset.deckName || "").toLowerCase();
                card.style.display = !term || name.includes(term) ? "" : "none";
            }});
        }};

        function buildDeckCards() {{
            const container = document.getElementById("rc-decks-container");
            if (!container) return;
            const rows = Array.from(document.querySelectorAll("tr.deck"));
            if (!rows.length) return;

            const nativeTable = rows[0].closest("table");
            const nativeCenter = nativeTable ? nativeTable.closest("center") || nativeTable : null;
            if (nativeCenter) nativeCenter.classList.add("rc-native-hidden");

            container.innerHTML = "";
            rows.forEach(function(row) {{
                const openLink = row.querySelector("a.deck");
                if (!openLink) return;

                const firstTd = row.querySelector("td");
                let depth = 0;
                if (firstTd) {{
                    const rawHtml = firstTd.innerHTML || "";
                    const nbspMatch = rawHtml.match(/^(&nbsp;|\\u00a0|\\s)+/);
                    if (nbspMatch) {{
                        const count = (nbspMatch[0].match(/&nbsp;|\\u00a0/g) || []).length;
                        depth = Math.min(4, Math.floor(count / 3));
                    }}
                }}

                const collapseLink = row.querySelector("a[onclick*='collapse']");
                const gearLink = row.querySelector("a[onclick*='opts'], td.opts a, a.opts");

                const nEl = row.querySelector(".new-count");
                const lEl = row.querySelector(".learn-count");
                const rEl = row.querySelector(".review-count");
                const newVal = nEl ? nEl.textContent.trim() : "0";
                const lrnVal = lEl ? lEl.textContent.trim() : "0";
                const dueVal = rEl ? rEl.textContent.trim() : "0";

                const card = document.createElement("div");
                card.className = "rc-deck-card" + (row.classList.contains("current") ? " current" : "") + (depth > 0 ? " is-subdeck" : "");
                if (depth > 0) card.style.setProperty("--depth", String(depth));
                card.dataset.deckName = openLink.textContent.trim();

                const head = document.createElement("div");
                head.className = "rc-deck-head";
                if (collapseLink) {{
                    const colBtn = document.createElement("button");
                    colBtn.className = "rc-deck-collapse";
                    colBtn.textContent = collapseLink.textContent.trim() || "▾";
                    colBtn.onclick = function(ev) {{
                        ev.stopPropagation();
                        collapseLink.click();
                    }};
                    head.appendChild(colBtn);
                }}
                const title = document.createElement("div");
                title.className = "rc-deck-name";
                title.textContent = openLink.textContent.trim();
                head.appendChild(title);

                const counts = document.createElement("div");
                counts.className = "rc-deck-counts";
                const mkPill = function(val, cls, lbl) {{
                    const s = document.createElement("span");
                    s.className = "rc-cnt-pill " + (val === "0" ? "rc-cnt-zero" : cls);
                    s.textContent = lbl + " " + val;
                    return s;
                }};
                counts.appendChild(mkPill(newVal, "rc-cnt-new", DE ? "Neu" : "New"));
                counts.appendChild(mkPill(lrnVal, "rc-cnt-learn", DE ? "Lern" : "Lrn"));
                counts.appendChild(mkPill(dueVal, "rc-cnt-due", DE ? "Fällig" : "Due"));

                const foot = document.createElement("div");
                foot.className = "rc-deck-foot";
                const studyBtn = document.createElement("button");
                studyBtn.className = "rc-btn rc-btn-primary";
                studyBtn.textContent = DE ? "Lernen ▶" : "Study ▶";
                studyBtn.onclick = function(ev) {{
                    ev.stopPropagation();
                    openLink.click();
                }};
                foot.appendChild(studyBtn);

                if (gearLink) {{
                    const gBtn = document.createElement("button");
                    gBtn.className = "rc-deck-gear";
                    gBtn.textContent = "⚙";
                    gBtn.onclick = function(ev) {{
                        ev.stopPropagation();
                        gearLink.click();
                    }};
                    foot.appendChild(gBtn);
                }}

                card.appendChild(head);
                card.appendChild(counts);
                card.appendChild(foot);
                card.onclick = function() {{ openLink.click(); }};
                container.appendChild(card);
            }});
        }}

        function enableBentoDragDrop() {{
            const grid = document.getElementById("rc-bento-grid");
            if (!grid) return;
            let dragged = null;
            grid.querySelectorAll(".rc-bento-box").forEach(function(box) {{
                box.addEventListener("dragstart", function(e) {{
                    dragged = box;
                    box.classList.add("dragging");
                    if (e.dataTransfer) e.dataTransfer.effectAllowed = "move";
                }});
                box.addEventListener("dragend", function() {{
                    box.classList.remove("dragging");
                    grid.querySelectorAll(".rc-bento-box").forEach(b => b.classList.remove("drag-over"));
                    dragged = null;
                }});
                box.addEventListener("dragover", function(e) {{
                    e.preventDefault();
                    if (dragged && dragged !== box) box.classList.add("drag-over");
                }});
                box.addEventListener("dragleave", function() {{
                    box.classList.remove("drag-over");
                }});
                box.addEventListener("drop", function(e) {{
                    e.preventDefault();
                    box.classList.remove("drag-over");
                    if (!dragged || dragged === box) return;
                    const boxes = Array.from(grid.children);
                    const fromIdx = boxes.indexOf(dragged);
                    const toIdx = boxes.indexOf(box);
                    if (fromIdx < toIdx) {{
                        grid.insertBefore(dragged, box.nextSibling);
                    }} else {{
                        grid.insertBefore(dragged, box);
                    }}
                    const newOrder = Array.from(grid.querySelectorAll(".rc-bento-box")).map(b => b.dataset.widgetId);
                    if (typeof pycmd === "function") {{
                        pycmd("raccoon:save_layout:" + JSON.stringify(newOrder));
                    }}
                }});
            }});
        }}

        if (document.readyState === "loading") {{
            document.addEventListener("DOMContentLoaded", function() {{
                buildDeckCards();
                enableBentoDragDrop();
            }});
        }} else {{
            buildDeckCards();
            enableBentoDragDrop();
        }}
    }})();
    </script>
    """
    return shell + script


def apply_webview_redesign(
    web_content: object,
    context: object,
    palette: ThemePalette,
    redesign_cfg: dict,
    state: CompanionState,
    profile_cfg: dict | None = None,
) -> None:
    """Inject Onigiri-inspired Bento UI, custom components, and CSS into Anki webviews."""
    if not redesign_cfg.get("enabled", True):
        return

    ctx_name = type(context).__name__
    focus_mode = bool(redesign_cfg.get("focus_mode", False))
    modern_cards = bool(redesign_cfg.get("modern_cards", True))
    pill_buttons = bool(redesign_cfg.get("pill_buttons", True))
    radius = int(redesign_cfg.get("card_radius", 18))

    css = ""
    if ctx_name in ("Toolbar", "TopToolbar"):
        css = _toolbar_css(palette, focus_mode, radius)
    elif ctx_name == "DeckBrowser":
        css = _deckbrowser_css(palette, radius)
        shell_html = build_onigiri_shell_html(state, redesign_cfg, profile_cfg or {})
        web_content.body = shell_html + getattr(web_content, "body", "")
    elif ctx_name == "Overview":
        css = _overview_css(palette, radius)
    elif ctx_name == "Reviewer":
        css = _reviewer_css(palette, modern_cards=modern_cards, focus_mode=focus_mode, radius=radius)
    elif ctx_name in ("ReviewerBottomBar", "BottomBar", "DeckBrowserBottomBar", "OverviewBottomBar"):
        css = _bottom_bar_css(palette, pill_buttons=pill_buttons, radius=radius)

    if css:
        style_tag = f'<style id="raccoon-studio-css">{css}</style>'
        web_content.head = getattr(web_content, "head", "") + style_tag
