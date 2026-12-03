"""Transparent overlay QWidget hosting the animated Raccoon Companion inside Anki."""

from __future__ import annotations

from typing import Callable, Dict, Optional

from .companion_state import AccessoryKind, CompanionState, RaccoonAction, TreatKind
from .qt_compat import (
    QAction,
    QColor,
    QContextMenuEvent,
    QEvent,
    QMenu,
    QMouseEvent,
    QObject,
    QPainter,
    QPoint,
    QRectF,
    QTimer,
    QWidget,
    Qt,
    event_global_pos,
    event_local_pos,
    qt_exec,
)
from .raccoon_painter import paint_raccoon


LABELS: Dict[str, Dict[str, str]] = {
    "de": {
        "studio": "Waschbär Studio öffnen ✨",
        "focus_toggle": "Fokus-Modus umschalten 🧘",
        "pet": "Streicheln ♥",
        "feed": "Leckerli geben 🍓",
        "strawberry": "Erdbeere 🍓",
        "cookie": "Keks 🍪",
        "acorn": "Eichel 🌰",
        "apple": "Apfel 🍎",
        "wash": "Pfötchen waschen ✨",
        "nap": "Schlafen legen 💤",
        "wake": "Aufwecken ☀️",
        "reset_pos": "Position zurücksetzen",
        "settings": "Einstellungen...",
        "hide": "Waschbär ausblenden",
    },
    "en": {
        "studio": "Open Raccoon Studio ✨",
        "focus_toggle": "Toggle Focus Mode 🧘",
        "pet": "Pet Raccoon ♥",
        "feed": "Feed Treat 🍓",
        "strawberry": "Strawberry 🍓",
        "cookie": "Cookie 🍪",
        "acorn": "Acorn 🌰",
        "apple": "Apple 🍎",
        "wash": "Wash Paws ✨",
        "nap": "Take a Nap 💤",
        "wake": "Wake Up ☀️",
        "reset_pos": "Reset Position",
        "settings": "Settings...",
        "hide": "Hide Raccoon",
    },
}


class RaccoonOverlayWidget(QWidget):
    """Floating transparent child widget attached to Anki's main window."""

    def __init__(
        self,
        parent: QWidget,
        config: dict,
        on_save_config: Callable[[dict], None],
        on_open_settings: Callable[[], None],
        on_toggle_focus: Optional[Callable[[], None]] = None,
        on_tick_callback: Optional[Callable[[], None]] = None,
        get_left_inset: Optional[Callable[[], int]] = None,
    ) -> None:
        super().__init__(parent)
        self._config = dict(config)
        self._on_save_config = on_save_config
        self._on_open_settings = on_open_settings
        self._on_toggle_focus = on_toggle_focus
        self._on_tick_callback = on_tick_callback
        self._get_left_inset = get_left_inset

        lang = str(self._config.get("language", "de"))
        hud_cfg = self._config.get("hud", {}) or {}
        redesign_cfg = self._config.get("ui_redesign", {}) or {}
        comp_cfg = self._config.get("companion", {}) or {}
        stats = self._config.get("stats", {}) or {}

        self.state = CompanionState(
            language=lang,
            sleep_after_seconds=float(self._config.get("sleep_after_seconds", 90)),
            enable_wandering=bool(self._config.get("enable_wandering", True)),
            show_speech_bubbles=bool(self._config.get("show_speech_bubbles", True)),
            daily_goal=int(hud_cfg.get("daily_goal", 50)),
            focus_mode=bool(redesign_cfg.get("focus_mode", False)),
        )
        self.state.pomodoro.configure(
            int(hud_cfg.get("pomodoro_focus_min", 25)),
            int(hud_cfg.get("pomodoro_break_min", 5)),
        )
        self.state.xp = int(comp_cfg.get("xp", 0))
        self.state.level = max(1, int(comp_cfg.get("level", 1)))
        self.state.acorns = int(comp_cfg.get("acorns", 15))
        unlocked = comp_cfg.get("unlocked_accessories") or ["none", "glasses", "flower"]
        self.state.unlocked_accessories = list(unlocked)
        acc_val = str(comp_cfg.get("accessory", "glasses"))
        try:
            self.state.accessory = AccessoryKind(acc_val)
        except ValueError:
            self.state.accessory = AccessoryKind.GLASSES

        self.state.pets = int(stats.get("pets", 0))
        self.state.treats = int(stats.get("treats", 0))
        self.state.cards_celebrated = int(stats.get("cards_celebrated", 0))
        self.state.pomodoros_completed = int(stats.get("pomodoros_completed", 0))
        self.state.daily_history = dict(stats.get("daily_history", {}) or {})
        self.state.session_cards = 0
        self.state.on_stats_changed = self._persist_stats

        self._hit_rect = QRectF(0, 0, 100, 100)
        self._dragging = False
        self._drag_moved = False
        self._drag_press_global = QPoint()
        self._drag_start_widget = QPoint()
        self._last_drag_x = 0

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setAutoFillBackground(False)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        parent.installEventFilter(self)

        self._timer = QTimer(self)
        self._timer.setInterval(33)  # ~30 FPS smooth animation
        self._timer.timeout.connect(self._on_tick)

        self.apply_config(self._config)
        if self._config.get("enabled", True):
            self.show()
            self.raise_()
            self._timer.start()
            self.state.greet()
        else:
            self.hide()

    def _tr(self, key: str) -> str:
        lang = self.state.language
        return LABELS.get(lang, LABELS["de"]).get(key, key)

    def _persist_stats(self) -> None:
        stats = self._config.setdefault("stats", {})
        stats["pets"] = self.state.pets
        stats["treats"] = self.state.treats
        stats["cards_celebrated"] = self.state.cards_celebrated
        stats["pomodoros_completed"] = self.state.pomodoros_completed
        stats["daily_history"] = dict(self.state.daily_history)

        comp = self._config.setdefault("companion", {})
        comp["xp"] = self.state.xp
        comp["level"] = self.state.level
        comp["acorns"] = self.state.acorns
        comp["accessory"] = self.state.accessory.value
        comp["unlocked_accessories"] = list(self.state.unlocked_accessories)
        self._on_save_config(self._config)

    def apply_config(self, config: dict) -> None:
        self._config = dict(config)
        hud_cfg = self._config.get("hud", {}) or {}
        redesign_cfg = self._config.get("ui_redesign", {}) or {}
        comp_cfg = self._config.get("companion", {}) or {}

        self.state.set_language(str(self._config.get("language", "de")))
        self.state.sleep_after_seconds = max(0.0, float(self._config.get("sleep_after_seconds", 90)))
        self.state.enable_wandering = bool(self._config.get("enable_wandering", True))
        self.state.show_speech_bubbles = bool(self._config.get("show_speech_bubbles", True))
        self.state.daily_goal = max(1, int(hud_cfg.get("daily_goal", 50)))
        self.state.focus_mode = bool(redesign_cfg.get("focus_mode", False))
        self.state.pomodoro.configure(
            int(hud_cfg.get("pomodoro_focus_min", 25)),
            int(hud_cfg.get("pomodoro_break_min", 5)),
        )
        if comp_cfg.get("accessory"):
            try:
                self.state.accessory = AccessoryKind(str(comp_cfg["accessory"]))
            except ValueError:
                pass
        if not self.state.show_speech_bubbles:
            self.state.clear_speech()

        char_size = max(72, min(220, int(self._config.get("size", 132))))
        canvas_w = max(210, int(char_size * 1.65))
        canvas_h = max(195, int(char_size * 1.78))
        self.setFixedSize(canvas_w, canvas_h)
        self.reposition()

        enabled = bool(self._config.get("enabled", True))
        if enabled:
            self.show()
            self.raise_()
        else:
            self.hide()
        if not self._timer.isActive():
            self._timer.start()
        self.update()

    def reposition(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        pw = max(self.width(), parent.width())
        ph = max(self.height(), parent.height())
        left_inset = max(0, int(self._get_left_inset())) if self._get_left_inset else 0
        mode = str(self._config.get("position_mode", "bottom_right"))
        ox = int(self._config.get("offset_x", 20))
        oy = int(self._config.get("offset_y", 20))

        if mode == "bottom_left":
            x = left_inset + ox
            y = ph - self.height() - oy
        elif mode == "top_right":
            x = pw - self.width() - ox
            y = oy + 18
        elif mode == "top_left":
            x = left_inset + ox
            y = oy + 18
        elif mode == "custom":
            x = ox
            y = oy
        else:  # bottom_right
            x = pw - self.width() - ox
            y = ph - self.height() - oy

        x = max(min(left_inset, pw - self.width()), min(pw - self.width(), x))
        y = max(0, min(ph - self.height(), y))
        self.move(x, y)

    def _on_tick(self) -> None:
        self.state.step(0.033)
        if self.isVisible():
            self.update()
        if self._on_tick_callback is not None:
            self._on_tick_callback()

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

    def paintEvent(self, event: object) -> None:
        painter = QPainter(self)
        char_size = max(72.0, min(220.0, float(self._config.get("size", 132))))
        opacity = max(0.25, min(1.0, float(self._config.get("opacity", 1.0))))
        self._hit_rect = paint_raccoon(
            painter,
            self.state,
            float(self.width()),
            float(self.height()),
            char_size,
            opacity=opacity,
        )

    def enterEvent(self, event: object) -> None:
        self.state.is_hovered = True
        super().enterEvent(event)

    def leaveEvent(self, event: object) -> None:
        self.state.is_hovered = False
        self.state.target_look_x = 0.0
        self.state.target_look_y = 0.0
        super().leaveEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        local = event_local_pos(event)
        gpos = event_global_pos(event)
        if self._dragging:
            delta = gpos - self._drag_press_global
            if delta.manhattanLength() > 5:
                self._drag_moved = True
                self.state.start_drag()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
            if self._drag_moved:
                dx = gpos.x() - self._last_drag_x
                self._last_drag_x = gpos.x()
                self.state.update_drag_velocity(float(dx))
                parent = self.parentWidget()
                new_pos = self._drag_start_widget + delta
                if parent is not None:
                    nx = max(0, min(parent.width() - self.width(), new_pos.x()))
                    ny = max(0, min(parent.height() - self.height(), new_pos.y()))
                    self.move(nx, ny)
                else:
                    self.move(new_pos)
            event.accept()
            return

        # Eye tracking toward cursor
        cx = self._hit_rect.center().x()
        cy = self._hit_rect.center().y()
        if cx > 0 and cy > 0:
            self.state.target_look_x = max(-1.0, min(1.0, (local.x() - cx) / 70.0))
            self.state.target_look_y = max(-1.0, min(1.0, (local.y() - cy) / 70.0))
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.raise_()
            if self._config.get("enable_dragging", True):
                self._dragging = True
                self._drag_moved = False
                self._drag_press_global = event_global_pos(event)
                self._drag_start_widget = self.pos()
                self._last_drag_x = self._drag_press_global.x()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            was_moved = self._drag_moved
            self._dragging = False
            self._drag_moved = False
            self.setCursor(Qt.CursorShape.PointingHandCursor)

            if was_moved:
                self.state.end_drag()
                self._config["position_mode"] = "custom"
                self._config["offset_x"] = self.x()
                self._config["offset_y"] = self.y()
                self._on_save_config(self._config)
            else:
                if not self.state.wake_if_sleeping(speak=True):
                    self.state.pet()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.state.feed()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:
        menu = QMenu(self)

        act_studio = QAction(self._tr("studio"), menu)
        act_studio.triggered.connect(self._on_open_settings)
        menu.addAction(act_studio)

        if self._on_toggle_focus is not None:
            act_focus = QAction(self._tr("focus_toggle"), menu)
            act_focus.triggered.connect(self._on_toggle_focus)
            menu.addAction(act_focus)

        menu.addSeparator()

        act_pet = QAction(self._tr("pet"), menu)
        act_pet.triggered.connect(self.state.pet)
        menu.addAction(act_pet)

        feed_menu = menu.addMenu(self._tr("feed"))
        for treat_kind, key in (
            (TreatKind.STRAWBERRY, "strawberry"),
            (TreatKind.COOKIE, "cookie"),
            (TreatKind.ACORN, "acorn"),
            (TreatKind.APPLE, "apple"),
        ):
            act = QAction(self._tr(key), feed_menu)
            act.triggered.connect(lambda _checked=False, t=treat_kind: self.state.feed(t))
            feed_menu.addAction(act)

        act_wash = QAction(self._tr("wash"), menu)
        act_wash.triggered.connect(self.state.wash_paws)
        menu.addAction(act_wash)

        if self.state.action == RaccoonAction.SLEEPING:
            act_sleep = QAction(self._tr("wake"), menu)
            act_sleep.triggered.connect(lambda: self.state.wake_if_sleeping(speak=True))
        else:
            act_sleep = QAction(self._tr("nap"), menu)
            act_sleep.triggered.connect(lambda: self.state.set_action(RaccoonAction.SLEEPING, 0.0))
        menu.addAction(act_sleep)

        menu.addSeparator()

        act_reset = QAction(self._tr("reset_pos"), menu)
        act_reset.triggered.connect(self._reset_position)
        menu.addAction(act_reset)

        act_settings = QAction(self._tr("settings"), menu)
        act_settings.triggered.connect(self._on_open_settings)
        menu.addAction(act_settings)

        act_hide = QAction(self._tr("hide"), menu)
        act_hide.triggered.connect(self._hide_companion)
        menu.addAction(act_hide)

        qt_exec(menu)

    def _reset_position(self) -> None:
        self._config["position_mode"] = "bottom_right"
        self._config["offset_x"] = 20
        self._config["offset_y"] = 20
        self.state.wander_x = 0.0
        self._on_save_config(self._config)
        self.reposition()

    def _hide_companion(self) -> None:
        self._config["enabled"] = False
        self._on_save_config(self._config)
        self.apply_config(self._config)

    def cleanup(self) -> None:
        self._timer.stop()
        parent = self.parentWidget()
        if parent is not None:
            parent.removeEventFilter(self)
        self.deleteLater()
