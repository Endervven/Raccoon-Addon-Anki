"""Tabbed Waschbär Study Studio Hub: Dashboard, Wardrobe & Snacks, UI Redesign, and Settings."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Callable, Dict, List, Tuple

from .companion_state import (
    ACCESSORY_CATALOG,
    GOURMET_TREAT_COSTS,
    AccessoryKind,
    CompanionState,
    TreatKind,
)
from .qt_compat import (
    QCheckBox,
    QColor,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPainter,
    QProgressBar,
    QPushButton,
    QRectF,
    QSlider,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
    Qt,
)
from .theme_engine import THEMES, ThemePalette


class WeeklyHistoryChart(QWidget):
    """Clean 7-day review bar chart painted with QPainter."""

    def __init__(self, history: Dict[str, int], daily_goal: int, palette: ThemePalette) -> None:
        super().__init__()
        self._history = history
        self._goal = max(1, daily_goal)
        self._palette = palette
        self.setMinimumHeight(115)

    def paintEvent(self, event: object) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        today = date.today()
        days: List[Tuple[str, int]] = []
        for offset in range(6, -1, -1):
            d = today - timedelta(days=offset)
            days.append((d.strftime("%d.%m"), int(self._history.get(d.isoformat(), 0))))

        max_val = max(self._goal, max((v for _, v in days), default=1), 10)
        w = float(self.width())
        h = float(self.height())
        pad_x = 16.0
        chart_top = 18.0
        chart_bottom = h - 22.0
        usable_h = max(20.0, chart_bottom - chart_top)
        slot_w = (w - pad_x * 2) / 7.0
        bar_w = min(28.0, slot_w * 0.56)

        accent = QColor(self._palette.accent)
        muted_bar = QColor(self._palette.surface_alt)
        text_col = QColor(self._palette.text_muted)
        val_col = QColor(self._palette.text)

        for idx, (label, val) in enumerate(days):
            cx = pad_x + slot_w * (idx + 0.5)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(muted_bar)
            painter.drawRoundedRect(QRectF(cx - bar_w * 0.5, chart_top, bar_w, usable_h), 5.0, 5.0)

            bar_h = (val / max_val) * usable_h if val > 0 else 0.0
            if bar_h > 0:
                painter.setBrush(accent)
                painter.drawRoundedRect(
                    QRectF(cx - bar_w * 0.5, chart_bottom - bar_h, bar_w, bar_h), 5.0, 5.0
                )

            painter.setPen(val_col)
            painter.drawText(
                QRectF(cx - slot_w * 0.5, 0, slot_w, 16),
                int(Qt.AlignmentFlag.AlignCenter.value if hasattr(Qt.AlignmentFlag.AlignCenter, "value") else Qt.AlignmentFlag.AlignCenter),
                str(val),
            )
            painter.setPen(text_col)
            painter.drawText(
                QRectF(cx - slot_w * 0.5, chart_bottom + 3, slot_w, 18),
                int(Qt.AlignmentFlag.AlignCenter.value if hasattr(Qt.AlignmentFlag.AlignCenter, "value") else Qt.AlignmentFlag.AlignCenter),
                label,
            )


class StudioHubDialog(QDialog):
    """All-in-one Waschbär Study Studio Hub & Settings Dialog."""

    def __init__(
        self,
        parent: QWidget,
        config: dict,
        state: CompanionState,
        palette: ThemePalette,
        on_apply: Callable[[dict], None],
    ) -> None:
        super().__init__(parent)
        self._config = dict(config)
        self._state = state
        self._palette = palette
        self._on_apply = on_apply
        self._lang = str(self._config.get("language", "de"))
        self._de = self._lang != "en"

        self.setWindowTitle(
            "Waschbär Study Studio 🦝" if self._de else "Raccoon Study Studio 🦝"
        )
        self.setMinimumSize(540, 520)

        root = QVBoxLayout(self)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        self._build_dashboard_tab()
        self._build_wardrobe_tab()
        self._build_ui_tab()
        self._build_companion_tab()

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Apply
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_ok)
        apply_btn = buttons.button(QDialogButtonBox.StandardButton.Apply)
        if apply_btn is not None:
            apply_btn.clicked.connect(self._apply_changes)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _build_dashboard_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        s = self._state

        # Companion level card
        box_lvl = QGroupBox("Begleiter-Status" if self._de else "Companion Status")
        v_lvl = QVBoxLayout(box_lvl)
        self.lbl_level = QLabel(
            f"🦝 Level {s.level} — {s.title}   |   🌰 {s.acorns} "
            + ("Eicheln" if self._de else "Acorns")
        )
        v_lvl.addWidget(self.lbl_level)

        prg_xp = QProgressBar()
        prg_xp.setMaximum(s.xp_to_next_level)
        prg_xp.setValue(min(s.xp_to_next_level, s.xp))
        prg_xp.setFormat(f"XP: {s.xp} / {s.xp_to_next_level}")
        v_lvl.addWidget(prg_xp)
        layout.addWidget(box_lvl)

        # Daily goal & stats
        box_goal = QGroupBox("Heutiger Lernfortschritt" if self._de else "Today's Progress")
        v_goal = QVBoxLayout(box_goal)
        goal = max(1, s.daily_goal)
        prg_goal = QProgressBar()
        prg_goal.setMaximum(goal)
        prg_goal.setValue(min(goal, s.today_cards))
        prg_goal.setFormat(
            f"{s.today_cards} / {goal} " + ("Karten heute" if self._de else "cards today")
        )
        v_goal.addWidget(prg_goal)

        stats_line = QLabel(
            f"🔥 {'Serie' if self._de else 'Streak'}: {s.streak}   •   "
            f"⏱ Pomodoros: {s.pomodoros_completed}   •   "
            f"♥ {'Streicheleinheiten' if self._de else 'Headpats'}: {s.pets}   •   "
            f"🍓 Snacks: {s.treats}"
        )
        stats_line.setWordWrap(True)
        v_goal.addWidget(stats_line)
        layout.addWidget(box_goal)

        # 7-Day chart
        box_hist = QGroupBox("Letzte 7 Tage" if self._de else "Last 7 Days")
        v_hist = QVBoxLayout(box_hist)
        v_hist.addWidget(WeeklyHistoryChart(s.daily_history, s.daily_goal, self._palette))
        layout.addWidget(box_hist)

        # Quick actions
        row_act = QHBoxLayout()
        btn_pet = QPushButton("Streicheln ♥" if self._de else "Pet ♥")
        btn_pet.clicked.connect(self._quick_pet)
        btn_wash = QPushButton("Pfötchen waschen ✨" if self._de else "Wash Paws ✨")
        btn_wash.clicked.connect(s.wash_paws)
        row_act.addWidget(btn_pet)
        row_act.addWidget(btn_wash)
        layout.addLayout(row_act)

        self.tabs.addTab(tab, "Dashboard 📊" if self._de else "Dashboard 📊")

    def _build_wardrobe_tab(self) -> None:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        self.lbl_wallet = QLabel()
        self._refresh_wallet_label()
        layout.addWidget(self.lbl_wallet)

        box_acc = QGroupBox("Kleiderschrank" if self._de else "Wardrobe")
        grid = QGridLayout(box_acc)
        self._acc_buttons: Dict[AccessoryKind, QPushButton] = {}
        for idx, acc in enumerate(AccessoryKind):
            meta = ACCESSORY_CATALOG[acc]
            name = str(meta["de"] if self._de else meta["en"])
            icon = str(meta["icon"])
            btn = QPushButton(f"{icon} {name}")
            btn.clicked.connect(lambda _c=False, a=acc: self._click_accessory(a))
            self._acc_buttons[acc] = btn
            grid.addWidget(btn, idx // 2, idx % 2)
        self._refresh_accessory_buttons()
        layout.addWidget(box_acc)

        box_snacks = QGroupBox("Snack-Bar & Gourmet-Leckerlis" if self._de else "Snack Bar & Gourmet Treats")
        s_grid = QGridLayout(box_snacks)
        treat_labels = {
            TreatKind.STRAWBERRY: ("🍓 Erdbeere", "🍓 Strawberry"),
            TreatKind.COOKIE: ("🍪 Keks", "🍪 Cookie"),
            TreatKind.ACORN: ("🌰 Eichel", "🌰 Acorn"),
            TreatKind.APPLE: ("🍎 Apfel", "🍎 Apple"),
            TreatKind.MATCHA_CAKE: ("🍵 Matcha-Kuchen", "🍵 Matcha Cake"),
            TreatKind.RAMEN: ("🍜 Ramen-Schale", "🍜 Ramen Bowl"),
            TreatKind.GOLDEN_BERRY: ("✨ Goldbeere", "✨ Golden Berry"),
        }
        for idx, treat in enumerate(TreatKind):
            cost = GOURMET_TREAT_COSTS[treat]
            de_lbl, en_lbl = treat_labels[treat]
            base = de_lbl if self._de else en_lbl
            txt = f"{base} (🌰 {cost})" if cost > 0 else f"{base} ({'Gratis' if self._de else 'Free'})"
            btn = QPushButton(txt)
            btn.clicked.connect(lambda _c=False, t=treat: self._click_treat(t))
            s_grid.addWidget(btn, idx // 2, idx % 2)
        layout.addWidget(box_snacks)
        layout.addStretch(1)

        self.tabs.addTab(tab, "Kleiderschrank & Snacks 🧣" if self._de else "Wardrobe & Snacks 🧣")

    def _build_ui_tab(self) -> None:
        tab = QWidget()
        form = QFormLayout(tab)
        ui_cfg = self._config.get("ui_redesign", {}) or {}
        hud_cfg = self._config.get("hud", {}) or {}
        prof_cfg = self._config.get("profile", {}) or {}

        self.txt_username = QLineEdit(
            str(prof_cfg.get("username", "Lern-Waschbär" if self._de else "Study Raccoon"))
        )
        form.addRow("Profilname" if self._de else "Profile Name", self.txt_username)

        self.txt_bio = QLineEdit(
            str(prof_cfg.get("bio", "Jeden Tag ein paar Karten!" if self._de else "A few cards every day!"))
        )
        form.addRow("Profil-Motto / Bio" if self._de else "Profile Bio", self.txt_bio)

        self.chk_ui_enabled = QCheckBox()
        self.chk_ui_enabled.setChecked(bool(ui_cfg.get("enabled", True)))
        form.addRow(
            "Komplettes UI-Redesign aktivieren" if self._de else "Enable Full UI Redesign",
            self.chk_ui_enabled,
        )

        self.cmb_theme = QComboBox()
        self.cmb_theme.addItem("Automatisch (Hell/Dunkel)" if self._de else "Auto (Light/Dark)", "auto")
        for key, pal in THEMES.items():
            self.cmb_theme.addItem(pal.name_de if self._de else pal.name_en, key)
        idx_t = self.cmb_theme.findData(ui_cfg.get("theme", "auto"))
        if idx_t >= 0:
            self.cmb_theme.setCurrentIndex(idx_t)
        form.addRow("Farbschema / Theme" if self._de else "Theme", self.cmb_theme)

        self.chk_sidebar = QCheckBox()
        self.chk_sidebar.setChecked(bool(ui_cfg.get("show_sidebar", True)))
        form.addRow(
            "Linke Onigiri-Seitenleiste" if self._de else "Left Onigiri Sidebar",
            self.chk_sidebar,
        )

        self.chk_replace_topbar = QCheckBox()
        self.chk_replace_topbar.setChecked(bool(ui_cfg.get("replace_topbar", True)))
        form.addRow(
            "Standard-Topbar durch Seitenleiste ersetzen" if self._de else "Replace Standard Topbar with Sidebar",
            self.chk_replace_topbar,
        )

        self.chk_dashboard = QCheckBox()
        self.chk_dashboard.setChecked(bool(ui_cfg.get("show_deck_dashboard", True)))
        form.addRow(
            "Bento-Widgets (Ring, Heatmap, Lounge)" if self._de else "Bento Widgets (Ring, Heatmap, Lounge)",
            self.chk_dashboard,
        )

        self.cmb_deck_view = QComboBox()
        self.cmb_deck_view.addItem("Kacheln (Grid)" if self._de else "Cards Grid", "grid")
        self.cmb_deck_view.addItem("Kompakte Liste" if self._de else "Compact List", "list")
        idx_dv = self.cmb_deck_view.findData(ui_cfg.get("deck_view_mode", "grid"))
        if idx_dv >= 0:
            self.cmb_deck_view.setCurrentIndex(idx_dv)
        form.addRow("Stapel-Ansicht" if self._de else "Deck View", self.cmb_deck_view)

        rad_row = QHBoxLayout()
        self.sld_radius = QSlider(Qt.Orientation.Horizontal)
        self.sld_radius.setRange(8, 28)
        cur_rad = max(8, min(28, int(ui_cfg.get("card_radius", 18))))
        self.sld_radius.setValue(cur_rad)
        self.lbl_radius = QLabel(f"{cur_rad} px")
        self.sld_radius.valueChanged.connect(lambda v: self.lbl_radius.setText(f"{v} px"))
        rad_row.addWidget(self.sld_radius)
        rad_row.addWidget(self.lbl_radius)
        form.addRow("Box-Abrundung" if self._de else "Box Corner Radius", rad_row)

        self.chk_modern_cards = QCheckBox()
        self.chk_modern_cards.setChecked(bool(ui_cfg.get("modern_cards", True)))
        form.addRow(
            "Moderne Karten-Box beim Lernen" if self._de else "Modern Card Frame in Reviewer",
            self.chk_modern_cards,
        )

        self.chk_pills = QCheckBox()
        self.chk_pills.setChecked(bool(ui_cfg.get("pill_buttons", True)))
        form.addRow(
            "Farbige Pill-Antwortbuttons" if self._de else "Colored Pill Rating Buttons",
            self.chk_pills,
        )

        self.chk_focus = QCheckBox()
        self.chk_focus.setChecked(bool(ui_cfg.get("focus_mode", False)))
        form.addRow(
            "Fokus- / Zen-Modus (Strg+Umschalt+Z)" if self._de else "Focus / Zen Mode (Ctrl+Shift+Z)",
            self.chk_focus,
        )

        self.chk_hud = QCheckBox()
        self.chk_hud.setChecked(bool(hud_cfg.get("enabled", True)))
        form.addRow(
            "Schwebende Study-HUD-Leiste" if self._de else "Floating Study HUD Pill",
            self.chk_hud,
        )

        btn_reset_layout = QPushButton(
            "Bento-Reihenfolge zurücksetzen" if self._de else "Reset Bento Layout Order"
        )
        btn_reset_layout.clicked.connect(self._reset_bento_layout)
        form.addRow("", btn_reset_layout)

        self.tabs.addTab(tab, "UI-Design & Themes 🎨" if self._de else "UI Design & Themes 🎨")

    def _build_companion_tab(self) -> None:
        tab = QWidget()
        form = QFormLayout(tab)
        hud_cfg = self._config.get("hud", {}) or {}

        self.chk_enabled = QCheckBox()
        self.chk_enabled.setChecked(bool(self._config.get("enabled", True)))
        form.addRow("Waschbär anzeigen" if self._de else "Show Raccoon", self.chk_enabled)

        self.cmb_lang = QComboBox()
        self.cmb_lang.addItem("Deutsch", "de")
        self.cmb_lang.addItem("English", "en")
        idx_l = self.cmb_lang.findData(self._lang)
        if idx_l >= 0:
            self.cmb_lang.setCurrentIndex(idx_l)
        form.addRow("Sprache / Language", self.cmb_lang)

        self.cmb_pos = QComboBox()
        positions = [
            ("bottom_right", "Unten rechts" if self._de else "Bottom Right"),
            ("bottom_left", "Unten links" if self._de else "Bottom Left"),
            ("top_right", "Oben rechts" if self._de else "Top Right"),
            ("top_left", "Oben links" if self._de else "Top Left"),
            ("custom", "Benutzerdefiniert" if self._de else "Custom (Dragged)"),
        ]
        for val, lbl in positions:
            self.cmb_pos.addItem(lbl, val)
        idx_p = self.cmb_pos.findData(self._config.get("position_mode", "bottom_right"))
        if idx_p >= 0:
            self.cmb_pos.setCurrentIndex(idx_p)
        form.addRow("Position", self.cmb_pos)

        size_row = QHBoxLayout()
        self.sld_size = QSlider(Qt.Orientation.Horizontal)
        self.sld_size.setRange(72, 210)
        cur_size = max(72, min(210, int(self._config.get("size", 132))))
        self.sld_size.setValue(cur_size)
        self.lbl_size = QLabel(f"{cur_size} px")
        self.sld_size.valueChanged.connect(lambda v: self.lbl_size.setText(f"{v} px"))
        size_row.addWidget(self.sld_size)
        size_row.addWidget(self.lbl_size)
        form.addRow("Größe" if self._de else "Size", size_row)

        op_row = QHBoxLayout()
        self.sld_opacity = QSlider(Qt.Orientation.Horizontal)
        self.sld_opacity.setRange(25, 100)
        cur_op = max(25, min(100, int(round(float(self._config.get("opacity", 1.0)) * 100))))
        self.sld_opacity.setValue(cur_op)
        self.lbl_opacity = QLabel(f"{cur_op}%")
        self.sld_opacity.valueChanged.connect(lambda v: self.lbl_opacity.setText(f"{v}%"))
        op_row.addWidget(self.sld_opacity)
        op_row.addWidget(self.lbl_opacity)
        form.addRow("Deckkraft" if self._de else "Opacity", op_row)

        self.chk_bubbles = QCheckBox()
        self.chk_bubbles.setChecked(bool(self._config.get("show_speech_bubbles", True)))
        form.addRow("Sprechblasen" if self._de else "Speech bubbles", self.chk_bubbles)

        self.chk_reviews = QCheckBox()
        self.chk_reviews.setChecked(bool(self._config.get("react_to_reviews", True)))
        form.addRow("Auf Karten reagieren" if self._de else "React to reviews", self.chk_reviews)

        self.chk_drag = QCheckBox()
        self.chk_drag.setChecked(bool(self._config.get("enable_dragging", True)))
        form.addRow("Per Maus verschiebbar" if self._de else "Allow dragging", self.chk_drag)

        self.chk_wander = QCheckBox()
        self.chk_wander.setChecked(bool(self._config.get("enable_wandering", True)))
        form.addRow("Pfötchen waschen & Trippeln" if self._de else "Paw washing & wandering", self.chk_wander)

        self.spn_sleep = QSpinBox()
        self.spn_sleep.setRange(0, 3600)
        self.spn_sleep.setSingleStep(15)
        self.spn_sleep.setValue(int(self._config.get("sleep_after_seconds", 90)))
        form.addRow("Einnicken (Sek., 0 = aus)" if self._de else "Nap after (sec, 0 = off)", self.spn_sleep)

        self.spn_goal = QSpinBox()
        self.spn_goal.setRange(1, 2000)
        self.spn_goal.setSingleStep(5)
        self.spn_goal.setValue(int(hud_cfg.get("daily_goal", 50)))
        form.addRow("Tagesziel (Karten)" if self._de else "Daily Goal (cards)", self.spn_goal)

        self.spn_pomo_focus = QSpinBox()
        self.spn_pomo_focus.setRange(1, 120)
        self.spn_pomo_focus.setValue(int(hud_cfg.get("pomodoro_focus_min", 25)))
        form.addRow("Pomodoro Fokus (Min.)" if self._de else "Pomodoro Focus (min)", self.spn_pomo_focus)

        self.spn_pomo_break = QSpinBox()
        self.spn_pomo_break.setRange(1, 60)
        self.spn_pomo_break.setValue(int(hud_cfg.get("pomodoro_break_min", 5)))
        form.addRow("Pomodoro Pause (Min.)" if self._de else "Pomodoro Break (min)", self.spn_pomo_break)

        self.tabs.addTab(tab, "Waschbär & Timer ⚙️" if self._de else "Raccoon & Timer ⚙️")

    def _quick_pet(self) -> None:
        self._state.pet()
        self._refresh_wallet_label()

    def _refresh_wallet_label(self) -> None:
        self.lbl_wallet.setText(
            f"🌰 {'Verfügbare Eicheln' if self._de else 'Available Acorns'}: {self._state.acorns}"
        )

    def _refresh_accessory_buttons(self) -> None:
        for acc, btn in self._acc_buttons.items():
            meta = ACCESSORY_CATALOG[acc]
            name = str(meta["de"] if self._de else meta["en"])
            icon = str(meta["icon"])
            cost = int(meta["cost"])
            unlocked = acc.value in self._state.unlocked_accessories
            equipped = self._state.accessory == acc
            if equipped:
                suffix = " ✓"
            elif unlocked:
                suffix = ""
            else:
                suffix = f" (🌰 {cost})"
            btn.setText(f"{icon} {name}{suffix}")
            btn.setProperty("accent", "true" if equipped else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _click_accessory(self, acc: AccessoryKind) -> None:
        ok, _ = self._state.unlock_or_equip_accessory(acc)
        if ok:
            comp = self._config.setdefault("companion", {})
            comp["accessory"] = self._state.accessory.value
            comp["unlocked_accessories"] = list(self._state.unlocked_accessories)
            comp["acorns"] = self._state.acorns
        self._refresh_wallet_label()
        self._refresh_accessory_buttons()

    def _click_treat(self, treat: TreatKind) -> None:
        self._state.buy_and_feed_treat(treat)
        self._refresh_wallet_label()

    def _reset_bento_layout(self) -> None:
        ui_cfg = self._config.setdefault("ui_redesign", {})
        ui_cfg["bento_order"] = ["goal_ring", "heatmap", "companion_lounge", "decks", "weekly_chart"]
        ui_cfg["hidden_widgets"] = []

    def _collect_config(self) -> dict:
        new_pos = self.cmb_pos.currentData()
        old_pos = self._config.get("position_mode", "bottom_right")

        self._config["enabled"] = self.chk_enabled.isChecked()
        self._config["language"] = self.cmb_lang.currentData()
        self._config["position_mode"] = new_pos
        if new_pos != "custom" and old_pos == "custom":
            self._config["offset_x"] = 20
            self._config["offset_y"] = 20
        self._config["size"] = self.sld_size.value()
        self._config["opacity"] = round(self.sld_opacity.value() / 100.0, 2)
        self._config["show_speech_bubbles"] = self.chk_bubbles.isChecked()
        self._config["react_to_reviews"] = self.chk_reviews.isChecked()
        self._config["enable_dragging"] = self.chk_drag.isChecked()
        self._config["enable_wandering"] = self.chk_wander.isChecked()
        self._config["sleep_after_seconds"] = self.spn_sleep.value()

        prof_cfg = self._config.setdefault("profile", {})
        prof_cfg["username"] = self.txt_username.text().strip() or ("Lern-Waschbär" if self._de else "Study Raccoon")
        prof_cfg["bio"] = self.txt_bio.text().strip()

        ui_cfg = self._config.setdefault("ui_redesign", {})
        ui_cfg["enabled"] = self.chk_ui_enabled.isChecked()
        ui_cfg["theme"] = self.cmb_theme.currentData()
        ui_cfg["show_sidebar"] = self.chk_sidebar.isChecked()
        ui_cfg["replace_topbar"] = self.chk_replace_topbar.isChecked()
        ui_cfg["show_deck_dashboard"] = self.chk_dashboard.isChecked()
        ui_cfg["deck_view_mode"] = self.cmb_deck_view.currentData()
        ui_cfg["card_radius"] = self.sld_radius.value()
        ui_cfg["modern_cards"] = self.chk_modern_cards.isChecked()
        ui_cfg["pill_buttons"] = self.chk_pills.isChecked()
        ui_cfg["focus_mode"] = self.chk_focus.isChecked()

        hud_cfg = self._config.setdefault("hud", {})
        hud_cfg["enabled"] = self.chk_hud.isChecked()
        hud_cfg["daily_goal"] = self.spn_goal.value()
        hud_cfg["pomodoro_focus_min"] = self.spn_pomo_focus.value()
        hud_cfg["pomodoro_break_min"] = self.spn_pomo_break.value()

        comp = self._config.setdefault("companion", {})
        comp["accessory"] = self._state.accessory.value
        comp["unlocked_accessories"] = list(self._state.unlocked_accessories)
        comp["acorns"] = self._state.acorns
        comp["xp"] = self._state.xp
        comp["level"] = self._state.level
        return self._config

    def _apply_changes(self) -> None:
        cfg = self._collect_config()
        self._on_apply(cfg)

    def _on_ok(self) -> None:
        self._apply_changes()
        self.accept()


# Backward compatibility alias
RaccoonSettingsDialog = StudioHubDialog
