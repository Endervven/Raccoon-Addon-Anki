"""Persistent Qt Left Sidebar replacing Anki's standard horizontal top bar."""

from __future__ import annotations

from typing import Callable, Dict, Optional

from .companion_state import ACCESSORY_CATALOG, CompanionState
from .qt_compat import (
    QDockWidget,
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
    Qt,
    no_dock_features,
)
from .theme_engine import ThemePalette


class RaccoonSidebarDock(QDockWidget):
    """Onigiri-inspired persistent navigation & profile sidebar docked on the left of Anki."""

    EXPANDED_WIDTH = 232
    COLLAPSED_WIDTH = 64

    def __init__(
        self,
        parent: QWidget,
        state: CompanionState,
        palette: ThemePalette,
        profile_cfg: dict,
        collapsed: bool,
        callbacks: Dict[str, Callable[[], None]],
    ) -> None:
        super().__init__("", parent)
        self._state = state
        self._palette = palette
        self._profile_cfg = dict(profile_cfg)
        self._collapsed = bool(collapsed)
        self._callbacks = callbacks
        self._anki_state = "deckBrowser"

        self.setObjectName("RaccoonSidebarDock")
        self.setFeatures(no_dock_features())
        self.setTitleBarWidget(QWidget(self))

        container = QFrame()
        container.setObjectName("RaccoonSidebarFrame")
        self._root = QVBoxLayout(container)
        self._root.setContentsMargins(10, 12, 10, 12)
        self._root.setSpacing(10)

        # Header row
        head_row = QHBoxLayout()
        head_row.setContentsMargins(2, 0, 2, 0)
        self.lbl_brand = QLabel("🦝 Waschbär UI")
        self.lbl_brand.setObjectName("SidebarBrand")
        self.btn_collapse = QPushButton("☰")
        self.btn_collapse.setFixedSize(32, 30)
        self.btn_collapse.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_collapse.clicked.connect(self.toggle_collapsed)
        head_row.addWidget(self.lbl_brand)
        head_row.addStretch(1)
        head_row.addWidget(self.btn_collapse)
        self._root.addLayout(head_row)

        # Profile card
        self.profile_box = QFrame()
        self.profile_box.setObjectName("SidebarProfileBox")
        p_lay = QVBoxLayout(self.profile_box)
        p_lay.setContentsMargins(10, 10, 10, 10)
        p_lay.setSpacing(6)

        p_top = QHBoxLayout()
        p_top.setSpacing(8)
        self.lbl_avatar = QLabel("👓")
        self.lbl_avatar.setObjectName("SidebarAvatar")
        self.lbl_avatar.setFixedSize(36, 36)
        self.lbl_avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        p_names = QVBoxLayout()
        p_names.setSpacing(1)
        self.lbl_username = QLabel()
        self.lbl_username.setObjectName("SidebarUsername")
        self.lbl_bio = QLabel()
        self.lbl_bio.setObjectName("SidebarBio")
        self.lbl_bio.setWordWrap(True)
        p_names.addWidget(self.lbl_username)
        p_names.addWidget(self.lbl_bio)

        p_top.addWidget(self.lbl_avatar)
        p_top.addLayout(p_names)
        p_lay.addLayout(p_top)

        self.lbl_level_wallet = QLabel()
        self.lbl_level_wallet.setObjectName("SidebarMeta")
        p_lay.addWidget(self.lbl_level_wallet)

        self.prg_xp = QProgressBar()
        self.prg_xp.setTextVisible(False)
        self.prg_xp.setFixedHeight(7)
        p_lay.addWidget(self.prg_xp)
        self._root.addWidget(self.profile_box)

        # Navigation section
        self.lbl_nav_sec = QLabel()
        self.lbl_nav_sec.setObjectName("SidebarSection")
        self._root.addWidget(self.lbl_nav_sec)

        self._nav_buttons: Dict[str, QPushButton] = {}
        nav_defs = [
            ("decks", "🗂️", "nav_decks"),
            ("overview", "📋", "nav_overview"),
            ("add", "➕", "nav_add"),
            ("browse", "🔍", "nav_browse"),
            ("stats", "📊", "nav_stats"),
            ("sync", "🔄", "nav_sync"),
        ]
        for key, icon, cb_name in nav_defs:
            btn = QPushButton()
            btn.setObjectName("SidebarNavBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setProperty("icon_only", icon)
            if cb_name in callbacks:
                btn.clicked.connect(callbacks[cb_name])
            self._nav_buttons[key] = btn
            self._root.addWidget(btn)

        # Studio & Tools section
        self.lbl_studio_sec = QLabel("STUDIO")
        self.lbl_studio_sec.setObjectName("SidebarSection")
        self._root.addWidget(self.lbl_studio_sec)

        self.btn_studio = QPushButton()
        self.btn_studio.setObjectName("SidebarNavBtn")
        self.btn_studio.setCursor(Qt.CursorShape.PointingHandCursor)
        if "open_studio" in callbacks:
            self.btn_studio.clicked.connect(callbacks["open_studio"])
        self._root.addWidget(self.btn_studio)

        self.btn_focus = QPushButton()
        self.btn_focus.setObjectName("SidebarNavBtn")
        self.btn_focus.setCursor(Qt.CursorShape.PointingHandCursor)
        if "toggle_focus" in callbacks:
            self.btn_focus.clicked.connect(callbacks["toggle_focus"])
        self._root.addWidget(self.btn_focus)

        self.btn_pomo = QPushButton()
        self.btn_pomo.setObjectName("SidebarNavBtn")
        self.btn_pomo.setCursor(Qt.CursorShape.PointingHandCursor)
        if "toggle_pomo" in callbacks:
            self.btn_pomo.clicked.connect(callbacks["toggle_pomo"])
        self._root.addWidget(self.btn_pomo)

        self._root.addStretch(1)

        # Quick companion action bar at bottom
        quick_row = QHBoxLayout()
        quick_row.setSpacing(6)
        self.btn_pet = QPushButton("♥")
        self.btn_pet.setObjectName("SidebarMiniBtn")
        self.btn_pet.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pet.clicked.connect(self._state.pet)

        self.btn_feed = QPushButton("🍓")
        self.btn_feed.setObjectName("SidebarMiniBtn")
        self.btn_feed.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_feed.clicked.connect(lambda: self._state.feed())

        self.btn_toggle_rac = QPushButton("🦝")
        self.btn_toggle_rac.setObjectName("SidebarMiniBtn")
        self.btn_toggle_rac.setCursor(Qt.CursorShape.PointingHandCursor)
        if "toggle_companion" in callbacks:
            self.btn_toggle_rac.clicked.connect(callbacks["toggle_companion"])

        self.quick_bar = QWidget()
        self.quick_bar.setLayout(quick_row)
        quick_row.setContentsMargins(0, 0, 0, 0)
        quick_row.addWidget(self.btn_pet)
        quick_row.addWidget(self.btn_feed)
        quick_row.addWidget(self.btn_toggle_rac)
        self._root.addWidget(self.quick_bar)

        self.setWidget(container)
        self.apply_palette(palette)
        self.refresh_values(profile_cfg, anki_state=self._anki_state)
        self.set_collapsed(self._collapsed)

    def current_width(self) -> int:
        if not self.isVisible():
            return 0
        return self.COLLAPSED_WIDTH if self._collapsed else self.EXPANDED_WIDTH

    def set_collapsed(self, collapsed: bool) -> None:
        self._collapsed = bool(collapsed)
        w = self.COLLAPSED_WIDTH if self._collapsed else self.EXPANDED_WIDTH
        self.setFixedWidth(w)
        self.lbl_brand.setVisible(not self._collapsed)
        self.profile_box.setVisible(not self._collapsed)
        self.lbl_nav_sec.setVisible(not self._collapsed)
        self.lbl_studio_sec.setVisible(not self._collapsed)
        self.quick_bar.setVisible(not self._collapsed)
        self._update_button_texts()
        cb = self._callbacks.get("on_sidebar_resized")
        if cb is not None:
            cb()

    def toggle_collapsed(self) -> None:
        self.set_collapsed(not self._collapsed)
        cb = self._callbacks.get("on_collapse_toggled")
        if cb is not None:
            cb()

    @property
    def is_collapsed(self) -> bool:
        return self._collapsed

    def apply_palette(self, p: ThemePalette) -> None:
        self._palette = p
        self.setStyleSheet(
            f"""
            QDockWidget#RaccoonSidebarDock {{
                border: none;
                background: {p.surface};
            }}
            QFrame#RaccoonSidebarFrame {{
                background-color: {p.surface};
                border-right: 1px solid {p.border};
                color: {p.text};
            }}
            QLabel#SidebarBrand {{
                font-size: 14px;
                font-weight: 800;
                color: {p.text};
            }}
            QFrame#SidebarProfileBox {{
                background-color: {p.surface_alt};
                border: 1px solid {p.border};
                border-radius: 13px;
            }}
            QLabel#SidebarAvatar {{
                background-color: {p.accent};
                color: {p.accent_text};
                border-radius: 11px;
                font-size: 18px;
            }}
            QLabel#SidebarUsername {{
                font-size: 13px;
                font-weight: 700;
                color: {p.text};
            }}
            QLabel#SidebarBio, QLabel#SidebarMeta {{
                font-size: 11px;
                color: {p.text_muted};
            }}
            QLabel#SidebarSection {{
                font-size: 10px;
                font-weight: 700;
                color: {p.text_muted};
                padding: 4px 6px 0px 6px;
                letter-spacing: 1px;
            }}
            QPushButton#SidebarNavBtn {{
                background-color: transparent;
                color: {p.text};
                border: 1px solid transparent;
                border-radius: 10px;
                padding: 8px 10px;
                text-align: left;
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton#SidebarNavBtn:hover {{
                background-color: {p.surface_hover};
                border-color: {p.border};
                color: {p.accent};
            }}
            QPushButton#SidebarNavBtn[active="true"] {{
                background-color: {p.surface_alt};
                border-color: {p.accent};
                color: {p.accent};
            }}
            QPushButton#SidebarMiniBtn {{
                background-color: {p.surface_alt};
                color: {p.text};
                border: 1px solid {p.border};
                border-radius: 9px;
                padding: 6px;
                font-size: 13px;
            }}
            QPushButton#SidebarMiniBtn:hover {{
                background-color: {p.surface_hover};
                border-color: {p.accent};
            }}
            QProgressBar {{
                background-color: {p.bg};
                border: 1px solid {p.border};
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background-color: {p.accent};
                border-radius: 3px;
            }}
            """
        )

    def _update_button_texts(self) -> None:
        de = self._state.language != "en"
        labels = {
            "decks": ("🗂️", "Stapel" if de else "Decks"),
            "overview": ("📋", "Übersicht" if de else "Overview"),
            "add": ("➕", "Hinzufügen" if de else "Add"),
            "browse": ("🔍", "Durchsuchen" if de else "Browse"),
            "stats": ("📊", "Statistiken" if de else "Stats"),
            "sync": ("🔄", "Sync" if de else "Sync"),
        }
        for key, btn in self._nav_buttons.items():
            icon, txt = labels[key]
            btn.setText(icon if self._collapsed else f"{icon}  {txt}")
            btn.setToolTip(txt)
            is_active = (key == "decks" and self._anki_state == "deckBrowser") or (
                key == "overview" and self._anki_state in ("overview", "review")
            )
            btn.setProperty("active", "true" if is_active else "false")
            try:
                btn.style().unpolish(btn)
                btn.style().polish(btn)
            except Exception:
                pass

        studio_txt = "Studio Hub"
        focus_txt = "Fokus-Modus" if de else "Focus Mode"
        pomo_icon = "☕" if self._state.pomodoro.mode == "break" else ("⏸" if self._state.pomodoro.running else "⏱")
        pomo_txt = self._state.pomodoro.formatted()

        self.btn_studio.setText("✨" if self._collapsed else f"✨  {studio_txt}")
        self.btn_studio.setToolTip(studio_txt)

        self.btn_focus.setText("🧘" if self._collapsed else f"🧘  {focus_txt}")
        self.btn_focus.setToolTip(focus_txt)
        self.btn_focus.setProperty("active", "true" if self._state.focus_mode else "false")
        try:
            self.btn_focus.style().unpolish(self.btn_focus)
            self.btn_focus.style().polish(self.btn_focus)
        except Exception:
            pass

        self.btn_pomo.setText(pomo_icon if self._collapsed else f"{pomo_icon}  {pomo_txt}")
        self.btn_pomo.setToolTip(f"Pomodoro ({pomo_txt})")

        self.lbl_nav_sec.setText("NAVIGATION" if not de else "NAVIGATION")
        self.btn_pet.setToolTip("Streicheln ♥" if de else "Pet ♥")
        self.btn_feed.setToolTip("Leckerli geben 🍓" if de else "Feed Treat 🍓")
        self.btn_toggle_rac.setToolTip("Waschbär ein/aus" if de else "Toggle Raccoon")

    def refresh_values(self, profile_cfg: Optional[dict] = None, anki_state: Optional[str] = None) -> None:
        if profile_cfg is not None:
            self._profile_cfg = dict(profile_cfg)
        if anki_state is not None:
            self._anki_state = anki_state

        de = self._state.language != "en"
        username = str(self._profile_cfg.get("username", "Lern-Waschbär" if de else "Study Raccoon"))
        bio = str(self._profile_cfg.get("bio", "Jeden Tag ein paar Karten!" if de else "A few cards every day!"))
        acc_icon = str(ACCESSORY_CATALOG.get(self._state.accessory, {}).get("icon", "🦝"))

        self.lbl_avatar.setText(acc_icon)
        self.lbl_username.setText(username)
        self.lbl_bio.setText(bio)
        self.lbl_level_wallet.setText(
            f"Lv.{self._state.level} · {self._state.title}  |  🌰 {self._state.acorns}"
        )
        self.prg_xp.setMaximum(max(1, self._state.xp_to_next_level))
        self.prg_xp.setValue(min(self._state.xp_to_next_level, self._state.xp))
        self._update_button_texts()
