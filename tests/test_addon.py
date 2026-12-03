"""Unit and smoke tests for the Waschbär Study Studio & Companion Anki add-on."""

from __future__ import annotations

import compileall
import json
from pathlib import Path
import random
import sys
import types
import unittest
import zipfile


ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = ROOT / "raccoon_companion"
sys.path.insert(0, str(ROOT))

from build_ankiaddon import build_package  # noqa: E402


class _DummyEnumGroup:
    def __init__(self, **values: int) -> None:
        for k, v in values.items():
            setattr(self, k, _DummyFlag(v))


class _DummyFlag:
    def __init__(self, value: int) -> None:
        self.value = value


class _DummyObj:
    def __init__(self, *args: object, **kwargs: object) -> None:
        self._args = args

    def __getattr__(self, name: str) -> object:
        return _DummyCallable()

    def translated(self, *args: object) -> "_DummyObj":
        return _DummyObj()

    def adjusted(self, *args: object) -> "_DummyObj":
        return _DummyObj()

    def united(self, *args: object) -> "_DummyObj":
        return _DummyObj()

    def boundingRect(self, *args: object) -> "_DummyRect":
        return _DummyRect()

    def width(self) -> float:
        return 100.0

    def height(self) -> float:
        return 30.0

    def opacity(self) -> float:
        return 1.0


class _DummyRect(_DummyObj):
    pass


class _DummyCallable:
    def __call__(self, *args: object, **kwargs: object) -> "_DummyObj":
        return _DummyObj()

    def connect(self, *args: object, **kwargs: object) -> None:
        return None


def _install_aqt_stubs() -> None:
    if "aqt" in sys.modules:
        return
    qt_mod = types.ModuleType("aqt.qt")
    qt_mod.Qt = types.SimpleNamespace(
        PenStyle=_DummyEnumGroup(NoPen=0, SolidLine=1),
        PenCapStyle=_DummyEnumGroup(RoundCap=0x20),
        PenJoinStyle=_DummyEnumGroup(RoundJoin=0x80),
        BrushStyle=_DummyEnumGroup(NoBrush=0),
        TextFlag=_DummyEnumGroup(TextWordWrap=0x1000),
        AlignmentFlag=_DummyEnumGroup(AlignCenter=0x84),
        WidgetAttribute=_DummyEnumGroup(WA_TranslucentBackground=120, WA_NoSystemBackground=14),
        CursorShape=_DummyEnumGroup(PointingHandCursor=13, ClosedHandCursor=18),
        MouseButton=_DummyEnumGroup(LeftButton=1),
        DockWidgetArea=_DummyEnumGroup(LeftDockWidgetArea=1),
        EventType=_DummyEnumGroup(),
        Orientation=_DummyEnumGroup(Horizontal=1),
    )
    qt_mod.QEvent = types.SimpleNamespace(Type=_DummyEnumGroup(Resize=14, Show=17, LayoutRequest=76))
    qt_mod.QDialogButtonBox = types.SimpleNamespace(
        StandardButton=_DummyEnumGroup(Ok=1, Apply=2, Cancel=4)
    )

    class _Font(_DummyObj):
        Weight = _DummyEnumGroup(Bold=75, DemiBold=63)

    class _Painter(_DummyObj):
        RenderHint = _DummyEnumGroup(Antialiasing=1, SmoothPixmapTransform=4)

    class _DockWidget(_DummyObj):
        DockWidgetFeature = _DummyEnumGroup(NoDockWidgetFeatures=0)

    qt_mod.QFont = _Font
    qt_mod.QPainter = _Painter
    qt_mod.QDockWidget = _DockWidget
    for name in (
        "QAction",
        "QBrush",
        "QCheckBox",
        "QColor",
        "QComboBox",
        "QContextMenuEvent",
        "QDialog",
        "QFontMetricsF",
        "QFormLayout",
        "QFrame",
        "QGridLayout",
        "QGroupBox",
        "QHBoxLayout",
        "QKeySequence",
        "QLabel",
        "QLineEdit",
        "QLinearGradient",
        "QMenu",
        "QMouseEvent",
        "QObject",
        "QPainterPath",
        "QPen",
        "QPoint",
        "QPointF",
        "QProgressBar",
        "QPushButton",
        "QRectF",
        "QShortcut",
        "QSlider",
        "QSpinBox",
        "QTabWidget",
        "QTimer",
        "QVBoxLayout",
        "QWidget",
    ):
        setattr(qt_mod, name, _DummyObj)

    aqt_mod = types.ModuleType("aqt")
    aqt_mod.qt = qt_mod
    aqt_mod.gui_hooks = types.SimpleNamespace(
        main_window_did_init=[],
        webview_will_set_content=[],
        webview_did_receive_js_message=[],
        reviewer_did_answer_card=[],
        state_did_change=[],
        profile_will_close=[],
    )
    aqt_mod.mw = types.SimpleNamespace()
    sys.modules["aqt"] = aqt_mod
    sys.modules["aqt.qt"] = qt_mod


_install_aqt_stubs()

from raccoon_companion.companion_state import (  # noqa: E402
    AccessoryKind,
    CompanionState,
    PomodoroTimer,
    RaccoonAction,
    TreatKind,
)
from raccoon_companion.raccoon_painter import paint_raccoon  # noqa: E402
from raccoon_companion.sidebar_widget import RaccoonSidebarDock  # noqa: E402
from raccoon_companion.theme_engine import THEMES, build_qt_stylesheet, resolve_theme  # noqa: E402
from raccoon_companion.webview_redesign import apply_webview_redesign  # noqa: E402


class TestAddonMetadata(unittest.TestCase):
    def test_manifest_has_required_keys(self) -> None:
        manifest = json.loads((ADDON_DIR / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["package"], "raccoon_companion")
        self.assertTrue(manifest["name"].strip())

    def test_config_has_expected_defaults(self) -> None:
        cfg = json.loads((ADDON_DIR / "config.json").read_text(encoding="utf-8"))
        for key in (
            "enabled",
            "language",
            "position_mode",
            "size",
            "opacity",
            "profile",
            "ui_redesign",
            "hud",
            "companion",
            "stats",
        ):
            self.assertIn(key, cfg)
        self.assertTrue(cfg["ui_redesign"]["enabled"])
        self.assertTrue(cfg["ui_redesign"]["show_sidebar"])
        self.assertTrue(cfg["ui_redesign"]["replace_topbar"])
        self.assertEqual(cfg["ui_redesign"]["deck_view_mode"], "grid")
        self.assertIn("decks", cfg["ui_redesign"]["bento_order"])
        self.assertTrue(cfg["hud"]["enabled"])
        self.assertIn("accessory", cfg["companion"])

    def test_all_python_files_compile(self) -> None:
        self.assertTrue(compileall.compile_dir(str(ADDON_DIR), quiet=1))


class TestCompanionProgressionAndPomodoro(unittest.TestCase):
    def setUp(self) -> None:
        self.state = CompanionState(
            language="de", sleep_after_seconds=10.0, daily_goal=3, rng=random.Random(42)
        )

    def test_pet_feed_and_gourmet_treats(self) -> None:
        self.state.pet()
        self.assertEqual(self.state.action, RaccoonAction.HAPPY)
        self.assertEqual(self.state.pets, 1)
        self.assertGreater(self.state.xp, 0)

        start_acorns = self.state.acorns
        self.assertTrue(self.state.buy_and_feed_treat(TreatKind.MATCHA_CAKE))
        self.assertEqual(self.state.current_treat, TreatKind.MATCHA_CAKE)
        self.assertEqual(self.state.acorns, start_acorns - 5)

        self.state.acorns = 0
        self.assertFalse(self.state.buy_and_feed_treat(TreatKind.GOLDEN_BERRY))

    def test_accessory_unlock_and_equip(self) -> None:
        self.state.acorns = 20
        ok, status = self.state.unlock_or_equip_accessory(AccessoryKind.SCARF)
        self.assertTrue(ok)
        self.assertEqual(status, "unlocked")
        self.assertEqual(self.state.accessory, AccessoryKind.SCARF)
        self.assertEqual(self.state.acorns, 5)

        ok2, status2 = self.state.unlock_or_equip_accessory(AccessoryKind.HEADPHONES)
        self.assertFalse(ok2)
        self.assertEqual(status2, "insufficient_acorns")

    def test_daily_goal_xp_level_up_and_pomodoro(self) -> None:
        for _ in range(3):
            self.state.on_card_answered(3)
        self.assertEqual(self.state.today_cards, 3)
        self.assertGreaterEqual(self.state.level, 2)

        pomo = PomodoroTimer(focus_minutes=1, break_minutes=1)
        pomo.toggle()
        evt = None
        for _ in range(65):
            evt = pomo.step(1.0)
            if evt:
                break
        self.assertEqual(evt, "focus_done")
        self.assertEqual(pomo.mode, "break")
        self.assertEqual(pomo.completed_focus_blocks, 1)

    def test_sleep_and_wake_lifecycle(self) -> None:
        for _ in range(120):
            self.state.step(0.1)
        self.assertEqual(self.state.action, RaccoonAction.SLEEPING)
        self.assertTrue(self.state.wake_if_sleeping(speak=True))
        self.assertEqual(self.state.action, RaccoonAction.WAKING)


class TestThemeAndWebviewRedesign(unittest.TestCase):
    def test_themes_and_qss_generation(self) -> None:
        self.assertEqual(resolve_theme("auto", night_mode=True).key, "cozy_dark")
        self.assertEqual(resolve_theme("auto", night_mode=False).key, "cozy_light")
        self.assertEqual(len(THEMES), 6)
        for key, pal in THEMES.items():
            qss = build_qt_stylesheet(pal)
            self.assertIn(pal.bg, qss, msg=key)
            self.assertIn("QPushButton", qss)

    def test_webview_redesign_targets_each_screen(self) -> None:
        state = CompanionState(rng=random.Random(7))
        pal = THEMES["catppuccin_mocha"]
        cfg = {
            "enabled": True,
            "show_sidebar": True,
            "show_deck_dashboard": True,
            "deck_view_mode": "grid",
            "modern_cards": True,
            "pill_buttons": True,
            "focus_mode": True,
            "card_radius": 20,
            "bento_order": ["decks", "goal_ring", "heatmap", "companion_lounge", "weekly_chart"],
        }
        profile = {"username": "Sosthene", "bio": "Anki Studio"}

        for cls_name in ("Toolbar", "DeckBrowser", "Overview", "Reviewer", "ReviewerBottomBar"):
            ctx_cls = type(cls_name, (), {})
            wc = types.SimpleNamespace(head="", body="<div>content</div>")
            apply_webview_redesign(wc, ctx_cls(), pal, cfg, state, profile_cfg=profile)
            self.assertIn("raccoon-studio-css", wc.head, msg=cls_name)
            if cls_name == "DeckBrowser":
                self.assertNotIn('id="rc-sidebar"', wc.body)
                self.assertIn("rc-bento-grid", wc.body)
                self.assertIn("rc-heatmap-grid", wc.body)
                self.assertIn("rc-decks-container", wc.body)
                self.assertIn("Sosthene", wc.body)
                self.assertIn("raccoon:save_layout:", wc.body)

    def test_persistent_sidebar_dock_smoke(self) -> None:
        state = CompanionState(rng=random.Random(3))
        pal = THEMES["cozy_dark"]
        dock = RaccoonSidebarDock(
            parent=_DummyObj(),
            state=state,
            palette=pal,
            profile_cfg={"username": "Tester", "bio": "Bio"},
            collapsed=False,
            callbacks={},
        )
        self.assertEqual(dock.current_width(), RaccoonSidebarDock.EXPANDED_WIDTH)
        dock.set_collapsed(True)
        self.assertEqual(dock.current_width(), RaccoonSidebarDock.COLLAPSED_WIDTH)


class TestPainterAndPackagingSmoke(unittest.TestCase):
    def test_paint_raccoon_all_actions_accessories_and_treats(self) -> None:
        state = CompanionState(rng=random.Random(1))
        for acc in AccessoryKind:
            state.accessory = acc
            for action in RaccoonAction:
                state.action = action
                state.speech_text = "Test"
                state.speech_timer = 1.0
                paint_raccoon(_DummyObj(), state, 220.0, 230.0, 132.0, 1.0)
        state.action = RaccoonAction.EATING
        for treat in TreatKind:
            state.current_treat = treat
            paint_raccoon(_DummyObj(), state, 220.0, 230.0, 132.0, 1.0)

    def test_build_ankiaddon_archive_layout(self) -> None:
        out = build_package()
        self.assertTrue(out.is_file())
        with zipfile.ZipFile(out, "r") as zf:
            names = zf.namelist()
        for expected in (
            "manifest.json",
            "__init__.py",
            "theme_engine.py",
            "webview_redesign.py",
            "sidebar_widget.py",
            "study_hud.py",
            "studio_dialog.py",
        ):
            self.assertIn(expected, names)
        self.assertFalse(any(n.startswith("raccoon_companion/") for n in names))
        self.assertFalse(any("__pycache__" in n for n in names))


if __name__ == "__main__":
    unittest.main()
