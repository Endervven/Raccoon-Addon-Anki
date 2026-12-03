"""Qt5 / Qt6 compatibility helpers for Anki add-ons using aqt.qt."""

from __future__ import annotations

from aqt.qt import *  # noqa: F401, F403


def event_local_pos(event: QMouseEvent) -> QPointF:
    """Return local mouse position as QPointF across PyQt5 and PyQt6."""
    if hasattr(event, "position"):
        return event.position()
    return QPointF(event.pos())


def event_global_pos(event: QMouseEvent) -> QPoint:
    """Return global mouse position as QPoint across PyQt5 and PyQt6."""
    if hasattr(event, "globalPosition"):
        return event.globalPosition().toPoint()
    return event.globalPos()


def qt_exec(obj: object) -> int:
    """Call exec() on QDialog/QMenu safely across PyQt5 and PyQt6."""
    if hasattr(obj, "exec"):
        return obj.exec()
    return obj.exec_()


def enum_or(*flags: object) -> int:
    """Combine Qt5/PyQt6 enum flags into an integer bitmask safely."""
    result = 0
    for f in flags:
        result |= f.value if hasattr(f, "value") else int(f)
    return result


def no_dock_features() -> object:
    """Return NoDockWidgetFeatures across PyQt5 and PyQt6."""
    cls = getattr(QDockWidget, "DockWidgetFeature", QDockWidget)
    return cls.NoDockWidgetFeatures
