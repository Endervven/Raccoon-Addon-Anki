"""Floating Study HUD pill widget showing daily goal, Pomodoro timer, and quick toggles."""

from __future__ import annotations

from typing import Callable, Optional

from .companion_state import CompanionState
from .qt_compat import (
    QEvent,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMouseEvent,
    QObject,
    QPoint,
    QProgressBar,
    QPushButton,
    QWidget,
    Qt,
    event_global_pos,
)
from .theme_engine import ThemePalette


class StudyHudWidget(QFrame):
    """Compact floating study pill anchored in the Anki main window."""

    def __init__(
        self,
        parent: QWidget,
        state: CompanionState,
        palette: ThemePalette,
        on_open_studio: Callable[[], None],
        on_toggle_focus: Callable[[], None],
        on_toggle_pomo: Callable[[], None],
        on_reset_pomo: Callable[[], None],
        get_left_inset: Optional[Callable[[], int]] = None,
    ) -> None:
        super().__init__(parent)
        self._state = state
        self._palette = palette
        self._on_open_studio = on_open_studio
        self._on_toggle_focus = on_toggle_focus
        self._on_toggle_pomo = on_toggle_pomo
        self._on_reset_pomo = on_reset_pomo
        self._get_left_inset = get_left_inset
        self._collapsed = False
        self._dragging = False
        self._custom_pos: Optional[QPoint] = None
        self._drag_press_global = QPoint()
        self._drag_start_widget = QPoint()

        self.setObjectName("RaccoonStudyHud")
        parent.installEventFilter(self)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)

        self.btn_studio = QPushButton()
        self.btn_studio.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_studio.clicked.connect(self._on_open_studio)
        layout.addWidget(self.btn_studio)

        self.lbl_goal = QLabel()
        layout.addWidget(self.lbl_goal)

        self.prg_goal = QProgressBar()
        self.prg_goal.setTextVisible(False)
        self.prg_goal.setFixedWidth(56)
        self.prg_goal.setFixedHeight(8)
        layout.addWidget(self.prg_goal)

        self.btn_pomo = QPushButton()
        self.btn_pomo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pomo.clicked.connect(self._on_toggle_pomo)
        layout.addWidget(self.btn_pomo)

        self.btn_pomo_reset = QPushButton("↺")
        self.btn_pomo_reset.setFixedWidth(26)
        self.btn_pomo_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pomo_reset.clicked.connect(self._on_reset_pomo)
        layout.addWidget(self.btn_pomo_reset)

        self.btn_focus = QPushButton("🧘")
        self.btn_focus.setFixedWidth(30)
        self.btn_focus.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_focus.clicked.connect(self._on_toggle_focus)
        layout.addWidget(self.btn_focus)

        self.btn_collapse = QPushButton("−")
        self.btn_collapse.setFixedWidth(24)
        self.btn_collapse.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_collapse.clicked.connect(self._toggle_collapse)
        layout.addWidget(self.btn_collapse)

        self.apply_palette(palette)
        self.refresh_values()

    def _toggle_collapse(self) -> None:
        self._collapsed = not self._collapsed
        for w in (self.lbl_goal, self.prg_goal, self.btn_pomo, self.btn_pomo_reset, self.btn_focus):
            w.setVisible(not self._collapsed)
        self.btn_collapse.setText("+" if self._collapsed else "−")
        self.adjustSize()
        self.reposition()

    def apply_palette(self, p: ThemePalette) -> None:
        self._palette = p
        self.setStyleSheet(
            f"""
            QFrame#RaccoonStudyHud {{
                background-color: {p.surface};
                color: {p.text};
                border: 1px solid {p.border};
                border-radius: 16px;
            }}
            QFrame#RaccoonStudyHud QLabel {{
                color: {p.text};
                font-size: 12px;
                font-weight: 600;
            }}
            QFrame#RaccoonStudyHud QPushButton {{
                background-color: {p.surface_alt};
                color: {p.text};
                border: 1px solid {p.border};
                border-radius: 9px;
                padding: 3px 8px;
                font-size: 12px;
                font-weight: 600;
            }}
            QFrame#RaccoonStudyHud QPushButton:hover {{
                background-color: {p.surface_hover};
                border-color: {p.accent};
                color: {p.accent};
            }}
            QFrame#RaccoonStudyHud QProgressBar {{
                background-color: {p.bg};
                border: 1px solid {p.border};
                border-radius: 4px;
            }}
            QFrame#RaccoonStudyHud QProgressBar::chunk {{
                background-color: {p.accent};
                border-radius: 3px;
            }}
            """
        )

    def refresh_values(self) -> None:
        s = self._state
        self.btn_studio.setText(f"🦝 Lv.{s.level} · 🌰 {s.acorns}")

        goal = max(1, s.daily_goal)
        today = s.today_cards
        self.lbl_goal.setText(f"🎯 {today}/{goal}")
        self.prg_goal.setMaximum(goal)
        self.prg_goal.setValue(min(goal, today))

        icon = "☕" if s.pomodoro.mode == "break" else ("⏸" if s.pomodoro.running else "▶")
        self.btn_pomo.setText(f"{icon} {s.pomodoro.formatted()}")

        if s.language == "en":
            self.btn_studio.setToolTip("Open Raccoon Studio Hub (Ctrl+Shift+W)")
            self.btn_focus.setToolTip("Toggle Focus / Zen Mode (Ctrl+Shift+Z)")
            self.btn_pomo.setToolTip("Start / Pause Pomodoro")
            self.btn_pomo_reset.setToolTip("Reset Pomodoro")
        else:
            self.btn_studio.setToolTip("Waschbär Studio Hub öffnen (Strg+Umschalt+W)")
            self.btn_focus.setToolTip("Fokus- / Zen-Modus (Strg+Umschalt+Z)")
            self.btn_pomo.setToolTip("Pomodoro starten / pausieren")
            self.btn_pomo_reset.setToolTip("Pomodoro zurücksetzen")

        self.btn_focus.setText("🧘 Zen" if s.focus_mode else "🧘")
        self.btn_focus.setProperty("accent", "true" if s.focus_mode else "false")
        try:
            self.btn_focus.style().unpolish(self.btn_focus)
            self.btn_focus.style().polish(self.btn_focus)
        except Exception:
            pass
        self.adjustSize()

    def reposition(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        self.adjustSize()
        pw = max(self.width(), parent.width())
        ph = max(self.height(), parent.height())
        left_inset = max(0, int(self._get_left_inset())) if self._get_left_inset else 0
        min_x = min(pw - self.width() - 8, left_inset + 14)
        if self._custom_pos is not None:
            x = max(min_x, min(pw - self.width() - 8, self._custom_pos.x()))
            y = max(36, min(ph - self.height() - 8, self._custom_pos.y()))
        else:
            x = min_x
            y = max(40, ph - self.height() - 16)
        self.move(x, y)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.parentWidget() and event.type() in (
            QEvent.Type.Resize,
            QEvent.Type.Show,
            QEvent.Type.LayoutRequest,
        ):
            self.reposition()
            if self.isVisible():
                self.raise_()
        return super().eventFilter(watched, event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._drag_press_global = event_global_pos(event)
            self._drag_start_widget = self.pos()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._dragging:
            delta = event_global_pos(event) - self._drag_press_global
            parent = self.parentWidget()
            new_pos = self._drag_start_widget + delta
            if parent is not None:
                nx = max(8, min(parent.width() - self.width() - 8, new_pos.x()))
                ny = max(36, min(parent.height() - self.height() - 8, new_pos.y()))
                self._custom_pos = QPoint(nx, ny)
                self.move(self._custom_pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def cleanup(self) -> None:
        parent = self.parentWidget()
        if parent is not None:
            parent.removeEventFilter(self)
        self.deleteLater()
