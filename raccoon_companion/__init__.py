"""Anki add-on entry point for the Waschbär Study Studio & Raccoon Companion."""

from __future__ import annotations

import json
from typing import Any, Optional, Tuple

from aqt import gui_hooks, mw

from .qt_compat import QAction, QKeySequence, QShortcut, Qt, qt_exec
from .raccoon_widget import RaccoonOverlayWidget
from .sidebar_widget import RaccoonSidebarDock
from .studio_dialog import StudioHubDialog
from .study_hud import StudyHudWidget
from .theme_engine import ThemePalette, build_qt_stylesheet, resolve_theme
from .webview_redesign import apply_webview_redesign


_companion_widget: Optional[RaccoonOverlayWidget] = None
_sidebar_dock: Optional[RaccoonSidebarDock] = None
_study_hud: Optional[StudyHudWidget] = None
_toggle_action: Optional[QAction] = None
_focus_action: Optional[QAction] = None
_studio_shortcut: Optional[QShortcut] = None
_focus_shortcut: Optional[QShortcut] = None
_last_hud_refresh_tick = 0
_orig_toolbar_hide_cond: Any = None
_toolbar_cond_saved = False


def _is_night_mode() -> bool:
    try:
        from aqt.theme import theme_manager

        return bool(getattr(theme_manager, "night_mode", False))
    except Exception:
        return False


def _get_config() -> dict:
    cfg = mw.addonManager.getConfig(__name__)
    return dict(cfg) if isinstance(cfg, dict) else {}


def _save_config(cfg: dict) -> None:
    mw.addonManager.writeConfig(__name__, cfg)


def _current_palette(cfg: Optional[dict] = None) -> ThemePalette:
    c = cfg if cfg is not None else _get_config()
    ui_cfg = c.get("ui_redesign", {}) or {}
    return resolve_theme(str(ui_cfg.get("theme", "auto")), night_mode=_is_night_mode())


def _get_sidebar_inset() -> int:
    if _sidebar_dock is not None and _sidebar_dock.isVisible():
        return _sidebar_dock.current_width()
    return 0


def _reposition_overlays() -> None:
    if _study_hud is not None and _study_hud.isVisible():
        _study_hud.reposition()
        _study_hud.raise_()
    if _companion_widget is not None:
        _companion_widget.reposition()
        if _companion_widget.isVisible():
            _companion_widget.raise_()


def _sync_topbar_and_sidebar(cfg: dict) -> None:
    global _orig_toolbar_hide_cond, _toolbar_cond_saved
    ui_cfg = cfg.get("ui_redesign", {}) or {}
    profile_cfg = cfg.get("profile", {}) or {}
    ui_enabled = bool(ui_cfg.get("enabled", True))
    show_sidebar = ui_enabled and bool(ui_cfg.get("show_sidebar", True))
    replace_topbar = show_sidebar and bool(ui_cfg.get("replace_topbar", True))
    focus_mode = bool(ui_cfg.get("focus_mode", False))

    if _sidebar_dock is not None:
        _sidebar_dock.setVisible(show_sidebar)
        if show_sidebar:
            collapsed = True if focus_mode else bool(ui_cfg.get("sidebar_collapsed", False))
            _sidebar_dock.set_collapsed(collapsed)
            _sidebar_dock.refresh_values(
                profile_cfg=profile_cfg,
                anki_state=getattr(mw, "state", "deckBrowser"),
            )

    toolbar_web = getattr(mw, "toolbarWeb", None)
    if toolbar_web is not None:
        if not _toolbar_cond_saved:
            _orig_toolbar_hide_cond = getattr(toolbar_web, "hide_condition", None)
            _toolbar_cond_saved = True
        try:
            if replace_topbar:
                toolbar_web.hide_condition = lambda: True
                toolbar_web.hide()
            else:
                if _orig_toolbar_hide_cond is not None:
                    toolbar_web.hide_condition = _orig_toolbar_hide_cond
                toolbar_web.show()
        except Exception:
            pass

    _reposition_overlays()


def _refresh_anki_views() -> None:
    """Safely re-render active Anki webviews when theme or HUD state changes."""
    for target, method in (
        (getattr(mw, "toolbar", None), "draw"),
        (getattr(mw, "deckBrowser", None), "refresh"),
        (getattr(mw, "overview", None), "refresh"),
    ):
        try:
            if target is not None and hasattr(target, method):
                getattr(target, method)()
        except Exception:
            pass
    try:
        if getattr(mw, "state", None) == "review" and getattr(mw, "reviewer", None) is not None:
            mw.reviewer.bottom.draw()
    except Exception:
        pass


def _apply_qt_theme(cfg: dict) -> None:
    ui_cfg = cfg.get("ui_redesign", {}) or {}
    palette = _current_palette(cfg)
    if ui_cfg.get("enabled", True):
        mw.setStyleSheet(build_qt_stylesheet(palette))
    else:
        mw.setStyleSheet("")
    if _study_hud is not None:
        _study_hud.apply_palette(palette)
    if _sidebar_dock is not None:
        _sidebar_dock.apply_palette(palette)


def _sync_menu_labels(cfg: dict) -> None:
    lang = str(cfg.get("language", "de"))
    enabled = bool(cfg.get("enabled", True))
    focus_mode = bool((cfg.get("ui_redesign", {}) or {}).get("focus_mode", False))
    if _toggle_action is not None:
        if lang == "en":
            _toggle_action.setText("Hide Raccoon" if enabled else "Show Raccoon")
        else:
            _toggle_action.setText("Waschbär ausblenden" if enabled else "Waschbär einblenden")
    if _focus_action is not None:
        if lang == "en":
            _focus_action.setText("Exit Focus Mode 🧘" if focus_mode else "Focus / Zen Mode 🧘")
        else:
            _focus_action.setText("Fokus-Modus beenden 🧘" if focus_mode else "Fokus- / Zen-Modus 🧘")


def _apply_new_config(cfg: dict) -> None:
    _save_config(cfg)
    if _companion_widget is not None:
        _companion_widget.apply_config(cfg)
    _apply_qt_theme(cfg)
    _sync_topbar_and_sidebar(cfg)
    if _study_hud is not None:
        hud_enabled = bool((cfg.get("hud", {}) or {}).get("enabled", True))
        _study_hud.setVisible(hud_enabled)
        _study_hud.refresh_values()
        if hud_enabled:
            _study_hud.reposition()
            _study_hud.raise_()
    _sync_menu_labels(cfg)
    _refresh_anki_views()


def _open_studio() -> None:
    if _companion_widget is None:
        return
    cfg = _get_config()
    dlg = StudioHubDialog(mw, cfg, _companion_widget.state, _current_palette(cfg), _apply_new_config)
    qt_exec(dlg)


def _toggle_companion() -> None:
    cfg = _get_config()
    cfg["enabled"] = not bool(cfg.get("enabled", True))
    _apply_new_config(cfg)


def _toggle_focus_mode() -> None:
    cfg = _get_config()
    ui_cfg = cfg.setdefault("ui_redesign", {})
    ui_cfg["focus_mode"] = not bool(ui_cfg.get("focus_mode", False))
    _apply_new_config(cfg)


def _toggle_pomodoro() -> None:
    if _companion_widget is None:
        return
    _companion_widget.state.pomodoro.toggle()
    if _study_hud is not None:
        _study_hud.refresh_values()
    if _sidebar_dock is not None:
        _sidebar_dock.refresh_values(anki_state=getattr(mw, "state", "deckBrowser"))
    _refresh_anki_views()


def _reset_pomodoro() -> None:
    if _companion_widget is None:
        return
    _companion_widget.state.pomodoro.reset()
    if _study_hud is not None:
        _study_hud.refresh_values()
    if _sidebar_dock is not None:
        _sidebar_dock.refresh_values(anki_state=getattr(mw, "state", "deckBrowser"))
    _refresh_anki_views()


def _on_sidebar_collapse_toggled() -> None:
    if _sidebar_dock is None:
        return
    cfg = _get_config()
    ui_cfg = cfg.setdefault("ui_redesign", {})
    if not ui_cfg.get("focus_mode", False):
        ui_cfg["sidebar_collapsed"] = _sidebar_dock.is_collapsed
        _save_config(cfg)
    _reposition_overlays()


def _nav_to(target: str) -> None:
    try:
        if target == "decks":
            mw.moveToState("deckBrowser")
        elif target == "overview":
            mw.moveToState("overview")
        elif target == "add":
            mw.onAddCard()
        elif target == "browse":
            mw.onBrowse()
        elif target == "stats":
            mw.onStats()
        elif target == "sync":
            mw.onSync()
    except Exception:
        pass


def _on_companion_tick() -> None:
    global _last_hud_refresh_tick
    _last_hud_refresh_tick += 1
    if _last_hud_refresh_tick >= 15:  # ~0.5s clock refresh
        _last_hud_refresh_tick = 0
        if _study_hud is not None and _study_hud.isVisible():
            _study_hud.refresh_values()
        if _sidebar_dock is not None and _sidebar_dock.isVisible():
            _sidebar_dock.refresh_values(anki_state=getattr(mw, "state", "deckBrowser"))


def _on_main_window_init() -> None:
    global _companion_widget, _sidebar_dock, _study_hud, _toggle_action, _focus_action, _studio_shortcut, _focus_shortcut

    if _companion_widget is not None:
        return

    cfg = _get_config()
    palette = _current_palette(cfg)
    ui_cfg = cfg.get("ui_redesign", {}) or {}
    profile_cfg = cfg.get("profile", {}) or {}

    _companion_widget = RaccoonOverlayWidget(
        parent=mw,
        config=cfg,
        on_save_config=_save_config,
        on_open_settings=_open_studio,
        on_toggle_focus=_toggle_focus_mode,
        on_tick_callback=_on_companion_tick,
        get_left_inset=_get_sidebar_inset,
    )

    _sidebar_dock = RaccoonSidebarDock(
        parent=mw,
        state=_companion_widget.state,
        palette=palette,
        profile_cfg=profile_cfg,
        collapsed=bool(ui_cfg.get("sidebar_collapsed", False)),
        callbacks={
            "nav_decks": lambda: _nav_to("decks"),
            "nav_overview": lambda: _nav_to("overview"),
            "nav_add": lambda: _nav_to("add"),
            "nav_browse": lambda: _nav_to("browse"),
            "nav_stats": lambda: _nav_to("stats"),
            "nav_sync": lambda: _nav_to("sync"),
            "open_studio": _open_studio,
            "toggle_focus": _toggle_focus_mode,
            "toggle_pomo": _toggle_pomodoro,
            "toggle_companion": _toggle_companion,
            "on_collapse_toggled": _on_sidebar_collapse_toggled,
            "on_sidebar_resized": _reposition_overlays,
        },
    )
    mw.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, _sidebar_dock)

    _study_hud = StudyHudWidget(
        parent=mw,
        state=_companion_widget.state,
        palette=palette,
        on_open_studio=_open_studio,
        on_toggle_focus=_toggle_focus_mode,
        on_toggle_pomo=_toggle_pomodoro,
        on_reset_pomo=_reset_pomodoro,
        get_left_inset=_get_sidebar_inset,
    )
    hud_enabled = bool((cfg.get("hud", {}) or {}).get("enabled", True))
    _study_hud.setVisible(hud_enabled)

    _apply_qt_theme(cfg)
    _sync_topbar_and_sidebar(cfg)

    # Tools submenu
    lang = str(cfg.get("language", "de"))
    menu_title = "Raccoon Studio 🦝" if lang == "en" else "Waschbär Studio 🦝"
    submenu = mw.form.menuTools.addMenu(menu_title)

    act_studio = QAction("Open Studio Hub ✨" if lang == "en" else "Studio Hub öffnen ✨", submenu)
    act_studio.triggered.connect(_open_studio)
    submenu.addAction(act_studio)

    _focus_action = QAction(submenu)
    _focus_action.triggered.connect(_toggle_focus_mode)
    submenu.addAction(_focus_action)

    _toggle_action = QAction(submenu)
    _toggle_action.triggered.connect(_toggle_companion)
    submenu.addAction(_toggle_action)
    _sync_menu_labels(cfg)

    submenu.addSeparator()

    act_pet = QAction("Pet ♥" if lang == "en" else "Streicheln ♥", submenu)
    act_pet.triggered.connect(lambda: _companion_widget and _companion_widget.state.pet())
    submenu.addAction(act_pet)

    act_feed = QAction("Feed Treat 🍓" if lang == "en" else "Leckerli geben 🍓", submenu)
    act_feed.triggered.connect(lambda: _companion_widget and _companion_widget.state.feed())
    submenu.addAction(act_feed)

    try:
        _studio_shortcut = QShortcut(QKeySequence("Ctrl+Shift+W"), mw)
        _studio_shortcut.activated.connect(_open_studio)
        _focus_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Z"), mw)
        _focus_shortcut.activated.connect(_toggle_focus_mode)
    except Exception:
        pass

    mw.addonManager.setConfigAction(__name__, _open_studio)


def _on_webview_will_set_content(web_content: Any, context: Any) -> None:
    if _companion_widget is None:
        return
    cfg = _get_config()
    redesign_cfg = cfg.get("ui_redesign", {}) or {}
    profile_cfg = cfg.get("profile", {}) or {}
    palette = _current_palette(cfg)
    apply_webview_redesign(
        web_content,
        context,
        palette,
        redesign_cfg,
        _companion_widget.state,
        profile_cfg=profile_cfg,
    )


def _on_webview_js_message(handled: Tuple[bool, Any], message: str, context: Any) -> Tuple[bool, Any]:
    if not message.startswith("raccoon:"):
        return handled
    cmd = message.split(":", 1)[1]
    if cmd == "open_studio":
        _open_studio()
        return (True, None)
    if cmd == "toggle_focus":
        _toggle_focus_mode()
        return (True, None)
    if cmd == "toggle_pomo":
        _toggle_pomodoro()
        return (True, None)
    if cmd == "pet":
        if _companion_widget is not None:
            _companion_widget.state.pet()
        if _study_hud is not None:
            _study_hud.refresh_values()
        if _sidebar_dock is not None:
            _sidebar_dock.refresh_values()
        return (True, None)
    if cmd == "feed":
        if _companion_widget is not None:
            _companion_widget.state.feed()
        if _study_hud is not None:
            _study_hud.refresh_values()
        if _sidebar_dock is not None:
            _sidebar_dock.refresh_values()
        return (True, None)
    if cmd == "wash":
        if _companion_widget is not None:
            _companion_widget.state.wash_paws()
        return (True, None)
    if cmd.startswith("nav:"):
        _nav_to(cmd.split(":", 1)[1])
        return (True, None)
    if cmd.startswith("save_layout:"):
        raw = cmd.split(":", 1)[1]
        try:
            order = json.loads(raw)
            if isinstance(order, list):
                cfg = _get_config()
                cfg.setdefault("ui_redesign", {})["bento_order"] = [str(x) for x in order]
                _save_config(cfg)
        except Exception:
            pass
        return (True, None)
    if cmd.startswith("toggle_deck_view:"):
        mode = cmd.split(":", 1)[1]
        if mode in ("grid", "list"):
            cfg = _get_config()
            cfg.setdefault("ui_redesign", {})["deck_view_mode"] = mode
            _save_config(cfg)
        return (True, None)
    return handled


def _on_card_answered(reviewer: object, card: object, ease: int) -> None:
    if _companion_widget is None:
        return
    cfg = _get_config()
    if cfg.get("react_to_reviews", True):
        _companion_widget.state.on_card_answered(int(ease))
    if _study_hud is not None:
        _study_hud.refresh_values()
    if _sidebar_dock is not None:
        _sidebar_dock.refresh_values(anki_state=getattr(mw, "state", "review"))


def _on_state_did_change(new_state: str, old_state: str) -> None:
    cfg = _get_config()
    _sync_topbar_and_sidebar(cfg)
    if _sidebar_dock is not None:
        _sidebar_dock.refresh_values(
            profile_cfg=cfg.get("profile", {}) or {},
            anki_state=new_state,
        )
    if _study_hud is not None and _study_hud.isVisible():
        _study_hud.refresh_values()

    if old_state == "review" and new_state == "overview":
        if cfg.get("react_to_reviews", True) and getattr(mw, "col", None) is not None and _companion_widget is not None:
            try:
                counts = mw.col.sched.counts()
                if sum(counts) == 0:
                    _companion_widget.state.on_deck_finished()
            except Exception:
                pass


def _on_profile_will_close() -> None:
    if _companion_widget is not None:
        _companion_widget.state.session_cards = 0
        _companion_widget.state.streak = 0


gui_hooks.main_window_did_init.append(_on_main_window_init)
gui_hooks.webview_will_set_content.append(_on_webview_will_set_content)
gui_hooks.webview_did_receive_js_message.append(_on_webview_js_message)
gui_hooks.reviewer_did_answer_card.append(_on_card_answered)
gui_hooks.state_did_change.append(_on_state_did_change)
gui_hooks.profile_will_close.append(_on_profile_will_close)
