"""Procedural vector QPainter renderer for the animated Raccoon Companion."""

from __future__ import annotations

import math
from typing import Tuple

from .companion_state import AccessoryKind, CompanionState, Particle, RaccoonAction, TreatKind
from .qt_compat import (
    QBrush,
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPointF,
    QRectF,
    Qt,
    enum_or,
)


# Warm, soft palette
OUTLINE = QColor("#2c313b")
FUR_BASE = QColor("#7b8494")
FUR_MID = QColor("#677080")
FUR_LIGHT = QColor("#aeb6c4")
BELLY_CREAM = QColor("#f5f0e6")
MASK_DARK = QColor("#323743")
PAW_DARK = QColor("#353a46")
PAW_PAD = QColor("#f3a5b8")
EAR_PINK = QColor("#f6a9bb")
BLUSH_PINK = QColor("#ff7b9c")
EYE_DARK = QColor("#1a1d24")
NOSE_DARK = QColor("#20242d")


def _draw_heart(painter: QPainter, cx: float, cy: float, size: float, color: QColor) -> None:
    painter.save()
    painter.translate(cx, cy)
    s = size * 0.5
    path = QPainterPath()
    path.moveTo(0, s * 0.65)
    path.cubicTo(-s * 1.3, -s * 0.15, -s * 0.75, -s * 1.1, 0, -s * 0.35)
    path.cubicTo(s * 0.75, -s * 1.1, s * 1.3, -s * 0.15, 0, s * 0.65)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    painter.drawPath(path)
    painter.restore()


def _draw_star(painter: QPainter, cx: float, cy: float, size: float, color: QColor, rot: float = 0.0) -> None:
    painter.save()
    painter.translate(cx, cy)
    painter.rotate(rot)
    r_outer = size * 0.55
    r_inner = size * 0.24
    path = QPainterPath()
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        r = r_outer if i % 2 == 0 else r_inner
        px = math.cos(angle) * r
        py = math.sin(angle) * r
        if i == 0:
            path.moveTo(px, py)
        else:
            path.lineTo(px, py)
    path.closeSubpath()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    painter.drawPath(path)
    painter.restore()


def _draw_sparkle(painter: QPainter, cx: float, cy: float, size: float, color: QColor, rot: float = 0.0) -> None:
    painter.save()
    painter.translate(cx, cy)
    painter.rotate(rot)
    r = size * 0.55
    c = size * 0.12
    path = QPainterPath()
    path.moveTo(0, -r)
    path.quadTo(c, -c, r, 0)
    path.quadTo(c, c, 0, r)
    path.quadTo(-c, c, -r, 0)
    path.quadTo(-c, -c, 0, -r)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    painter.drawPath(path)
    painter.restore()


def _draw_treat(painter: QPainter, kind: TreatKind, cx: float, cy: float, scale: float) -> None:
    painter.save()
    painter.translate(cx, cy)
    painter.scale(scale, scale)
    outline_pen = QPen(OUTLINE, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

    if kind == TreatKind.STRAWBERRY:
        body = QPainterPath()
        body.moveTo(0, 9)
        body.cubicTo(-9, 5, -10, -5, 0, -7)
        body.cubicTo(10, -5, 9, 5, 0, 9)
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#ff4d6d"))
        painter.drawPath(body)
        # Leaf cap
        painter.setBrush(QColor("#52b788"))
        painter.drawEllipse(QRectF(-5.5, -9.5, 11, 4.5))
        # Seeds
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#ffe5ec"))
        for sx, sy in ((-3, -1), (3, -1), (0, 2), (-2, 4.5), (2, 4.5)):
            painter.drawEllipse(QPointF(sx, sy), 0.8, 1.0)

    elif kind == TreatKind.COOKIE:
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#dda15e"))
        painter.drawEllipse(QPointF(0, 0), 8.5, 8.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#5c3a21"))
        for sx, sy in ((-3, -3), (3, -2), (-2, 3), (3, 3), (0, 0)):
            painter.drawEllipse(QPointF(sx, sy), 1.4, 1.4)

    elif kind == TreatKind.ACORN:
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#bc6c25"))
        painter.drawEllipse(QRectF(-6.5, -4, 13, 13))
        painter.setBrush(QColor("#6c4529"))
        painter.drawRoundedRect(QRectF(-7.5, -7.5, 15, 6), 3, 3)
        painter.drawLine(QPointF(0, -7.5), QPointF(1.5, -10.5))

    elif kind == TreatKind.MATCHA_CAKE:
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#74c69d"))
        painter.drawRoundedRect(QRectF(-8.5, -5.0, 17.0, 12.0), 2.5, 2.5)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#fffdf7"))
        painter.drawRect(QRectF(-7.5, -0.5, 15.0, 3.0))
        painter.setBrush(QColor("#ff4d6d"))
        painter.drawEllipse(QPointF(0.0, -6.5), 3.2, 3.0)

    elif kind == TreatKind.RAMEN:
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#f4a261"))
        bowl = QPainterPath()
        bowl.moveTo(-9, -1)
        bowl.cubicTo(-9, 8, 9, 8, 9, -1)
        bowl.closeSubpath()
        painter.drawPath(bowl)
        painter.setBrush(QColor("#ffe8b6"))
        painter.drawEllipse(QRectF(-8.5, -3.5, 17.0, 5.0))
        painter.setPen(QPen(QColor("#8d5b4c"), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(-2, -3), QPointF(8, -9))
        painter.drawLine(QPointF(1, -2.5), QPointF(10, -6.5))

    elif kind == TreatKind.GOLDEN_BERRY:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 215, 90, 90))
        painter.drawEllipse(QPointF(0, 0), 11.5, 11.5)
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#ffd166"))
        painter.drawEllipse(QPointF(0, 1), 8.0, 8.5)
        painter.setBrush(QColor("#52b788"))
        painter.drawEllipse(QRectF(-4.5, -9.5, 9, 4))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#ffffff"))
        painter.drawEllipse(QPointF(-2.5, -2.0), 2.0, 2.5)

    else:  # APPLE
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#e63946"))
        painter.drawEllipse(QPointF(0, 1), 8.5, 8.0)
        painter.setPen(QPen(QColor("#5c3a21"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(0, -6.5), QPointF(1.5, -10.5))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#52b788"))
        painter.drawEllipse(QRectF(1, -10, 6, 3.5))
        painter.setBrush(QColor(255, 255, 255, 130))
        painter.drawEllipse(QPointF(-3.5, -2), 1.8, 3.0)

    painter.restore()


def _draw_head_accessory(painter: QPainter, accessory: AccessoryKind) -> None:
    """Draw wearable accessories anchored to the head coordinate space."""
    if accessory == AccessoryKind.NONE or accessory == AccessoryKind.SCARF:
        return

    painter.save()
    outline_pen = QPen(OUTLINE, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

    if accessory == AccessoryKind.GLASSES:
        painter.setPen(QPen(QColor("#d9a441"), 1.9, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(QColor(215, 242, 255, 55))
        painter.drawEllipse(QPointF(-13.5, -2.0), 7.2, 6.8)
        painter.drawEllipse(QPointF(13.5, -2.0), 7.2, 6.8)
        painter.drawLine(QPointF(-6.2, -2.5), QPointF(6.2, -2.5))
        painter.drawLine(QPointF(-20.8, -2.5), QPointF(-27.0, -5.0))
        painter.drawLine(QPointF(20.8, -2.5), QPointF(27.0, -5.0))

    elif accessory == AccessoryKind.FLOWER:
        painter.translate(19.0, -17.0)
        painter.setPen(QPen(QColor("#c96b86"), 1.2))
        painter.setBrush(QColor("#ffb3c6"))
        for i in range(5):
            ang = math.radians(i * 72)
            painter.drawEllipse(QPointF(math.cos(ang) * 4.5, math.sin(ang) * 4.5), 3.6, 3.6)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#ffd166"))
        painter.drawEllipse(QPointF(0, 0), 2.5, 2.5)

    elif accessory == AccessoryKind.HEADPHONES:
        # Headband arc
        painter.setPen(QPen(QColor("#48bfe3"), 3.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        arc = QPainterPath()
        arc.moveTo(-29.0, -4.0)
        arc.cubicTo(-30.0, -33.0, 30.0, -33.0, 29.0, -4.0)
        painter.drawPath(arc)
        # Ear cups
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#56cfe1"))
        for side in (-1, 1):
            painter.drawRoundedRect(QRectF(side * 28.0 - 4.5, -9.0, 9.0, 16.0), 4.0, 4.0)
            painter.setBrush(QColor("#e0fbfc"))
            painter.drawRoundedRect(QRectF(side * 28.0 - 2.3, -6.0, 4.6, 10.0), 2.0, 2.0)
            painter.setBrush(QColor("#56cfe1"))

    elif accessory == AccessoryKind.GRAD_CAP:
        painter.translate(0.0, -24.5)
        painter.setPen(outline_pen)
        painter.setBrush(QColor("#2c3347"))
        board = QPainterPath()
        board.moveTo(0, -10)
        board.lineTo(23, -3)
        board.lineTo(0, 4)
        board.lineTo(-23, -3)
        board.closeSubpath()
        painter.drawPath(board)
        painter.drawRoundedRect(QRectF(-11, 0, 22, 6), 2, 2)
        # Gold tassel
        painter.setPen(QPen(QColor("#ffd166"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(0, -3), QPointF(16, 1))
        painter.drawLine(QPointF(16, 1), QPointF(17, 11))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#ffd166"))
        painter.drawEllipse(QPointF(0, -3), 2.2, 1.5)

    painter.restore()


def _draw_neck_accessory(painter: QPainter, accessory: AccessoryKind) -> None:
    if accessory != AccessoryKind.SCARF:
        return
    painter.save()
    outline_pen = QPen(OUTLINE, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    painter.setPen(outline_pen)
    painter.setBrush(QColor("#e76f51"))
    painter.drawRoundedRect(QRectF(-18.5, -39.5, 37.0, 9.5), 4.5, 4.5)
    # Hanging scarf tail
    tail = QPainterPath()
    tail.moveTo(6.0, -32.0)
    tail.lineTo(15.0, -32.0)
    tail.lineTo(17.5, -16.0)
    tail.lineTo(8.0, -17.5)
    tail.closeSubpath()
    painter.drawPath(tail)
    # Stripe detail
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#f4a261"))
    painter.drawRoundedRect(QRectF(9.5, -21.0, 6.2, 2.2), 1.0, 1.0)
    painter.restore()


def _draw_particle(painter: QPainter, p: Particle, anchor_x: float, anchor_y: float, char_size: float) -> None:
    alpha = int(255 * p.alpha)
    if alpha <= 0:
        return
    color = QColor(p.color)
    color.setAlpha(alpha)
    px = anchor_x + p.x * char_size
    py = anchor_y + p.y * char_size
    size = p.size * (char_size / 132.0)

    if p.kind == "heart":
        _draw_heart(painter, px, py, size, color)
    elif p.kind == "star":
        _draw_star(painter, px, py, size, color, p.rotation)
    elif p.kind == "sparkle":
        _draw_sparkle(painter, px, py, size, color, p.rotation)
    elif p.kind == "bubble":
        painter.save()
        pen = QPen(color, 1.5)
        painter.setPen(pen)
        fill = QColor(color)
        fill.setAlpha(int(alpha * 0.28))
        painter.setBrush(fill)
        r = size * 0.45
        painter.drawEllipse(QPointF(px, py), r, r)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, int(alpha * 0.75)))
        painter.drawEllipse(QPointF(px - r * 0.35, py - r * 0.35), r * 0.25, r * 0.25)
        painter.restore()
    elif p.kind == "confetti":
        painter.save()
        painter.translate(px, py)
        painter.rotate(p.rotation)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(-size * 0.4, -size * 0.22, size * 0.8, size * 0.44), 1.2, 1.2)
        painter.restore()
    elif p.kind == "crumb":
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawEllipse(QPointF(px, py), size * 0.4, size * 0.4)
        painter.restore()
    elif p.kind == "zzz":
        painter.save()
        font = QFont("Segoe UI", max(8, int(size * 0.9)), QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(color)
        painter.drawText(QPointF(px, py), "z")
        painter.restore()


def _draw_speech_bubble(
    painter: QPainter,
    text: str,
    timer: float,
    max_timer: float,
    widget_w: float,
    head_top_y: float,
    char_cx: float,
) -> None:
    if not text or timer <= 0.0:
        return
    elapsed = max_timer - timer
    fade = 1.0
    if elapsed < 0.2:
        fade = max(0.0, elapsed / 0.2)
    elif timer < 0.45:
        fade = max(0.0, timer / 0.45)

    painter.save()
    painter.setOpacity(painter.opacity() * fade)
    font = QFont("Segoe UI", 9, QFont.Weight.DemiBold)
    painter.setFont(font)
    fm = QFontMetricsF(font)

    max_text_w = min(195.0, max(120.0, widget_w - 24.0))
    flags = enum_or(Qt.TextFlag.TextWordWrap, Qt.AlignmentFlag.AlignCenter)
    text_rect = fm.boundingRect(QRectF(0, 0, max_text_w, 120), flags, text)

    pad_x = 12.0
    pad_y = 8.0
    bw = text_rect.width() + pad_x * 2
    bh = text_rect.height() + pad_y * 2

    bx = max(6.0, min(widget_w - bw - 6.0, char_cx - bw * 0.5))
    by = max(4.0, head_top_y - bh - 12.0)

    bubble_rect = QRectF(bx, by, bw, bh)

    # Soft shadow
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(20, 24, 34, 45))
    painter.drawRoundedRect(bubble_rect.translated(0, 2.0), 11.0, 11.0)

    # Bubble body + pointer
    tail_x = max(bx + 14.0, min(bx + bw - 14.0, char_cx))
    path = QPainterPath()
    path.addRoundedRect(bubble_rect, 11.0, 11.0)

    tail = QPainterPath()
    tail.moveTo(tail_x - 6.0, by + bh - 1.0)
    tail.lineTo(tail_x, by + bh + 8.0)
    tail.lineTo(tail_x + 6.0, by + bh - 1.0)
    tail.closeSubpath()

    painter.setPen(QPen(QColor("#39404d"), 1.6))
    painter.setBrush(QColor("#fffdf9"))
    painter.drawPath(path.united(tail))

    painter.setPen(QColor("#242933"))
    painter.drawText(bubble_rect.adjusted(pad_x, pad_y - 1, -pad_x, -pad_y + 1), flags, text)
    painter.restore()


def _compute_pose(state: CompanionState) -> Tuple[float, float, float, float, float]:
    """Compute (bounce_y, tilt_deg, tail_angle, squash_x, squash_y) for current state."""
    t = state.time
    act = state.action
    bounce_y = 0.0
    tilt_deg = 0.0
    tail_angle = math.sin(t * 2.6) * 11.0
    squash_x = 1.0
    squash_y = 1.0

    if act == RaccoonAction.IDLE:
        breath = math.sin(t * 2.3)
        squash_y = 1.0 + breath * 0.018
        squash_x = 1.0 - breath * 0.012
    elif act == RaccoonAction.WASHING:
        bounce_y = -abs(math.sin(t * 6.5)) * 2.5
        tilt_deg = math.sin(t * 5.0) * 3.5
        tail_angle = math.sin(t * 4.5) * 15.0
    elif act == RaccoonAction.HAPPY:
        hop = abs(math.sin(t * 7.5))
        bounce_y = -hop * 10.0
        tilt_deg = math.sin(t * 6.0) * 5.0
        tail_angle = math.sin(t * 10.0) * 22.0
        squash_y = 1.0 + (hop - 0.5) * 0.06
        squash_x = 1.0 - (hop - 0.5) * 0.05
    elif act == RaccoonAction.EXCITED:
        hop = abs(math.sin(t * 9.5))
        bounce_y = -hop * 17.0
        tilt_deg = math.sin(t * 8.0) * 8.0
        tail_angle = math.sin(t * 14.0) * 28.0
        squash_y = 1.0 + (hop - 0.5) * 0.09
        squash_x = 1.0 - (hop - 0.5) * 0.07
    elif act == RaccoonAction.EATING:
        chew = abs(math.sin(t * 8.5))
        squash_y = 1.0 - chew * 0.03
        squash_x = 1.0 + chew * 0.025
        tail_angle = math.sin(t * 6.0) * 18.0
    elif act == RaccoonAction.ENCOURAGE:
        tilt_deg = math.sin(t * 3.5) * 5.0
        tail_angle = math.sin(t * 2.0) * 8.0
    elif act == RaccoonAction.SLEEPING:
        breath = math.sin(t * 1.4)
        squash_y = 0.92 + breath * 0.025
        squash_x = 1.06 - breath * 0.02
        bounce_y = 6.0
        tail_angle = -22.0 + math.sin(t * 1.4) * 3.0
    elif act == RaccoonAction.WAKING:
        squash_y = 1.08
        squash_x = 0.94
        bounce_y = -3.0
    elif act == RaccoonAction.DRAGGING:
        tilt_deg = state.drag_tilt + math.sin(t * 9.0) * 3.0
        tail_angle = math.sin(t * 11.0) * 24.0
        bounce_y = -6.0
        squash_y = 1.05
        squash_x = 0.96
    elif act == RaccoonAction.WALKING:
        step = abs(math.sin(t * 11.0))
        bounce_y = -step * 5.0
        tilt_deg = math.sin(t * 11.0) * 6.0
        tail_angle = math.sin(t * 7.0) * 18.0
    elif act == RaccoonAction.STUDYING:
        breath = math.sin(t * 2.1)
        squash_y = 1.0 + breath * 0.014
        tilt_deg = math.sin(t * 1.6) * 2.5
        tail_angle = math.sin(t * 3.0) * 10.0

    return bounce_y, tilt_deg, tail_angle, squash_x, squash_y


def paint_raccoon(
    painter: QPainter,
    state: CompanionState,
    widget_w: float,
    widget_h: float,
    char_size: float,
    opacity: float = 1.0,
) -> QRectF:
    """Paint the full raccoon character, particles, and optional speech bubble.

    Returns the approximate bounding QRectF of the character for hit-testing.
    """
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    painter.setOpacity(max(0.1, min(1.0, opacity)))

    # Anchor bottom-center of raccoon inside widget canvas
    # Leave room at top for speech bubble & jump/particles
    scale = char_size / 100.0
    ground_y = widget_h - 12.0 * scale
    center_x = widget_w * 0.5 + state.wander_x

    bounce_y, tilt_deg, tail_angle, squash_x, squash_y = _compute_pose(state)

    # 1. Ground shadow
    if state.action != RaccoonAction.DRAGGING:
        shadow_scale = max(0.55, 1.0 + bounce_y / 45.0)
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(20, 24, 34, 48))
        painter.drawEllipse(
            QPointF(center_x, ground_y + 2.0 * scale),
            30.0 * scale * shadow_scale,
            6.5 * scale * shadow_scale,
        )
        painter.restore()

    # 2. Character coordinate space: origin at bottom-center (0, 0), normalized to 100px
    painter.save()
    painter.translate(center_x, ground_y + bounce_y * scale)
    painter.scale(scale * squash_x, scale * squash_y)
    painter.rotate(tilt_deg)

    # Flip horizontally if walking left
    facing = -1.0 if (state.action == RaccoonAction.WALKING and state.wander_dir < 0) else 1.0
    painter.scale(facing, 1.0)

    stroke = QPen(OUTLINE, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

    # --- TAIL (drawn behind body) ---
    painter.save()
    painter.translate(-16.0, -18.0)
    painter.rotate(tail_angle)
    tail_path = QPainterPath()
    tail_path.moveTo(0, 2)
    tail_path.cubicTo(-18, 6, -34, -4, -30, -20)
    tail_path.cubicTo(-28, -28, -16, -26, -12, -16)
    tail_path.cubicTo(-9, -9, -4, -5, 2, -4)
    tail_path.closeSubpath()

    painter.save()
    painter.setClipPath(tail_path)
    painter.fillPath(tail_path, FUR_BASE)
    # Stripes on tail
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(MASK_DARK)
    for rx, ry, rw, rh, ang in (
        (-12, -10, 9, 18, -25),
        (-21, -16, 8, 19, -38),
        (-31, -24, 10, 17, -55),
    ):
        painter.save()
        painter.translate(rx, ry)
        painter.rotate(ang)
        painter.drawRoundedRect(QRectF(-rw * 0.5, -rh * 0.5, rw, rh), 3, 3)
        painter.restore()
    painter.restore()

    painter.setPen(stroke)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(tail_path)
    painter.restore()

    # --- BODY ---
    body_rect = QRectF(-22.0, -40.0, 44.0, 38.0)
    body_grad = QLinearGradient(0, -40, 0, -2)
    body_grad.setColorAt(0.0, FUR_BASE)
    body_grad.setColorAt(1.0, FUR_MID)
    painter.setPen(stroke)
    painter.setBrush(QBrush(body_grad))
    painter.drawRoundedRect(body_rect, 20.0, 18.0)

    # Creamy belly patch
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(BELLY_CREAM)
    painter.drawEllipse(QRectF(-13.5, -33.0, 27.0, 26.0))

    # --- HIND FEET ---
    foot_offset = math.sin(state.time * 11.0) * 3.0 if state.action == RaccoonAction.WALKING else 0.0
    for side, fx in ((-1, -12.0), (1, 12.0)):
        fy = -4.0 + (foot_offset * side if state.action == RaccoonAction.WALKING else 0.0)
        painter.save()
        painter.translate(fx, fy)
        painter.setPen(stroke)
        painter.setBrush(PAW_DARK)
        painter.drawEllipse(QPointF(0, 0), 7.2, 4.6)
        if state.action == RaccoonAction.DRAGGING:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(PAW_PAD)
            painter.drawEllipse(QPointF(0, 0.8), 3.0, 2.0)
        painter.restore()

    # --- HEAD ---
    head_y = -55.0 if state.action != RaccoonAction.SLEEPING else -48.0
    painter.save()
    painter.translate(0.0, head_y)

    # Ears
    for side in (-1, 1):
        twitch = 0.0
        if state.ear_twitch_side == side and state.ear_twitch_timer > 0.0:
            twitch = math.sin((state.ear_twitch_timer / 0.24) * math.pi) * 14.0 * side

        painter.save()
        painter.translate(side * 20.0, -18.0)
        painter.rotate(side * 22.0 + twitch)

        ear = QPainterPath()
        ear.moveTo(-9, 6)
        ear.cubicTo(-10, -10, -3, -17, 0, -17)
        ear.cubicTo(3, -17, 10, -10, 9, 6)
        ear.closeSubpath()

        painter.setPen(stroke)
        painter.setBrush(FUR_MID)
        painter.drawPath(ear)

        # Pale fur rim & pink inner ear
        inner = QPainterPath()
        inner.moveTo(-5, 3)
        inner.cubicTo(-5.5, -6, -1.5, -11.5, 0, -11.5)
        inner.cubicTo(1.5, -11.5, 5.5, -6, 5, 3)
        inner.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(BELLY_CREAM)
        painter.drawPath(inner)

        pink_ear = QPainterPath()
        pink_ear.moveTo(-3.2, 2.5)
        pink_ear.cubicTo(-3.5, -3.5, -1, -8, 0, -8)
        pink_ear.cubicTo(1, -8, 3.5, -3.5, 3.2, 2.5)
        pink_ear.closeSubpath()
        painter.setBrush(EAR_PINK)
        painter.drawPath(pink_ear)
        painter.restore()

    # Head base (chubby rounded oval with soft cheeks)
    head_path = QPainterPath()
    head_path.moveTo(0, -25)
    head_path.cubicTo(22, -25, 32, -11, 31, 4)
    head_path.cubicTo(30, 17, 17, 23, 0, 23)
    head_path.cubicTo(-17, 23, -30, 17, -31, 4)
    head_path.cubicTo(-32, -11, -22, -25, 0, -25)
    head_path.closeSubpath()

    painter.setPen(stroke)
    painter.setBrush(FUR_BASE)
    painter.drawPath(head_path)

    # Cream lower cheeks / muzzle area
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(BELLY_CREAM)
    cheek_path = QPainterPath()
    cheek_path.moveTo(0, -1)
    cheek_path.cubicTo(8, -2, 22, 1, 26, 9)
    cheek_path.cubicTo(22, 19, 11, 21.5, 0, 21.5)
    cheek_path.cubicTo(-11, 21.5, -22, 19, -26, 9)
    cheek_path.cubicTo(-22, 1, -8, -2, 0, -1)
    cheek_path.closeSubpath()
    painter.drawPath(cheek_path)

    # Signature raccoon eye mask (left & right patches)
    painter.setBrush(MASK_DARK)
    for side in (-1, 1):
        painter.save()
        painter.scale(side, 1.0)
        mask = QPainterPath()
        mask.moveTo(4.0, -3.0)
        mask.cubicTo(5.0, -12.0, 16.0, -14.0, 23.0, -8.0)
        mask.cubicTo(27.5, -4.0, 28.0, 4.0, 22.0, 7.5)
        mask.cubicTo(15.0, 10.5, 6.0, 6.5, 4.0, -3.0)
        mask.closeSubpath()
        painter.drawPath(mask)
        painter.restore()

    # Cute white bridge stripe & forehead tuft
    painter.setBrush(BELLY_CREAM)
    bridge = QPainterPath()
    bridge.moveTo(0, -14)
    bridge.cubicTo(3.2, -9, 3.8, -1, 5.0, 4)
    bridge.lineTo(-5.0, 4)
    bridge.cubicTo(-3.8, -1, -3.2, -9, 0, -14)
    bridge.closeSubpath()
    painter.drawPath(bridge)

    # Little white eyebrow dots (extra expressive!)
    for side in (-1, 1):
        painter.drawEllipse(QPointF(side * 12.5, -13.5), 2.3, 1.4)

    # Rosy blush
    blush = QColor(BLUSH_PINK)
    blush.setAlpha(int(145 * state.blush))
    painter.setBrush(blush)
    for side in (-1, 1):
        painter.drawEllipse(QPointF(side * 19.5, 8.5), 4.6, 2.7)

    # --- EYES ---
    is_blinking = state.blink_timer > 0.0
    lx = state.look_x * 1.8 * facing
    ly = state.look_y * 1.4

    for side in (-1, 1):
        ex = side * 13.5
        ey = -2.0
        if state.action == RaccoonAction.SLEEPING:
            painter.setPen(QPen(BELLY_CREAM, 2.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            arc = QPainterPath()
            arc.moveTo(ex - 4.2, ey)
            arc.quadTo(ex, ey + 4.2, ex + 4.2, ey)
            painter.drawPath(arc)
        elif is_blinking:
            painter.setPen(QPen(BELLY_CREAM, 2.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(QPointF(ex - 4.2, ey + 1.0), QPointF(ex + 4.2, ey + 1.0))
        elif state.action in (RaccoonAction.HAPPY, RaccoonAction.EXCITED):
            # Joyful ^ ^ curved eyes!
            painter.setPen(QPen(BELLY_CREAM, 2.3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            arc = QPainterPath()
            arc.moveTo(ex - 4.4, ey + 2.0)
            arc.quadTo(ex, ey - 4.5, ex + 4.4, ey + 2.0)
            painter.drawPath(arc)
        else:
            # Big shiny kawaii eyes
            eye_r = 5.0 if state.action == RaccoonAction.DRAGGING else 4.6
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#ffffff") if state.action == RaccoonAction.DRAGGING else EYE_DARK)
            painter.drawEllipse(QPointF(ex, ey), eye_r, eye_r * 1.08)
            if state.action == RaccoonAction.DRAGGING:
                painter.setBrush(EYE_DARK)
                painter.drawEllipse(QPointF(ex + lx * 0.4, ey + ly * 0.4), 2.8, 3.0)
            # Specular catchlights
            painter.setBrush(QColor("#ffffff"))
            painter.drawEllipse(QPointF(ex - 1.5 + lx * 0.5, ey - 1.6 + ly * 0.5), 1.8, 1.8)
            painter.drawEllipse(QPointF(ex + 1.5 + lx * 0.3, ey + 1.6 + ly * 0.3), 0.85, 0.85)

    # --- NOSE, MOUTH & WHISKERS ---
    # Nose
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(NOSE_DARK)
    painter.drawEllipse(QPointF(0.0, 5.2), 3.6, 2.6)
    painter.setBrush(QColor(255, 255, 255, 160))
    painter.drawEllipse(QPointF(-1.0, 4.4), 1.0, 0.7)

    # Mouth
    painter.setPen(QPen(OUTLINE, 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if state.action == RaccoonAction.EATING:
        chew = abs(math.sin(state.time * 8.5))
        painter.setBrush(QColor("#e06d83"))
        painter.drawEllipse(QPointF(0.0, 10.5), 2.8, 1.6 + chew * 2.2)
    elif state.action == RaccoonAction.WAKING:
        painter.setBrush(QColor("#e06d83"))
        painter.drawEllipse(QPointF(0.0, 10.8), 2.6, 3.2)
    elif state.action == RaccoonAction.ENCOURAGE:
        m = QPainterPath()
        m.moveTo(-3.5, 10.5)
        m.quadTo(0.0, 8.8, 3.5, 10.5)
        painter.drawPath(m)
    else:
        # Cute :3 smile
        m = QPainterPath()
        m.moveTo(-4.8, 9.2)
        m.quadTo(-2.4, 12.2, 0.0, 9.5)
        m.quadTo(2.4, 12.2, 4.8, 9.2)
        painter.drawPath(m)

    # Delicate whiskers
    painter.setPen(QPen(QColor("#484f5e"), 1.15, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    for side in (-1, 1):
        painter.drawLine(QPointF(side * 16.0, 6.5), QPointF(side * 27.0, 4.5))
        painter.drawLine(QPointF(side * 16.0, 9.5), QPointF(side * 27.5, 10.2))

    _draw_head_accessory(painter, state.accessory)

    painter.restore()  # End head

    _draw_neck_accessory(painter, state.accessory)

    # --- FRONT PAWS & TREAT (drawn in front of body) ---
    if state.action == RaccoonAction.WASHING:
        # Rubbing paws together!
        rub = math.sin(state.time * 12.0)
        for side, phase in ((-1, 0.0), (1, math.pi)):
            px = side * 5.0 + math.sin(state.time * 12.0 + phase) * 3.2
            py = -25.0 + math.cos(state.time * 12.0 + phase) * 2.5
            painter.save()
            painter.translate(px, py)
            painter.setPen(stroke)
            painter.setBrush(PAW_DARK)
            painter.drawEllipse(QPointF(0, 0), 5.6, 4.6)
            painter.restore()
    elif state.action == RaccoonAction.EATING:
        # Holding treat up to mouth!
        munch_bob = math.sin(state.time * 8.5) * 1.6
        _draw_treat(painter, state.current_treat, 0.0, -33.0 + munch_bob, 0.85)
        for side in (-1, 1):
            painter.save()
            painter.translate(side * 8.5, -30.0 + munch_bob)
            painter.rotate(side * -22.0)
            painter.setPen(stroke)
            painter.setBrush(PAW_DARK)
            painter.drawEllipse(QPointF(0, 0), 5.2, 4.2)
            painter.restore()
    elif state.action in (RaccoonAction.HAPPY, RaccoonAction.EXCITED):
        # Cheerful raised paws!
        wave = math.sin(state.time * 12.0) * 10.0
        for side in (-1, 1):
            painter.save()
            painter.translate(side * 21.0, -34.0)
            painter.rotate(side * (-38.0 + wave))
            painter.setPen(stroke)
            painter.setBrush(PAW_DARK)
            painter.drawEllipse(QPointF(0, 0), 6.2, 4.6)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(PAW_PAD)
            painter.drawEllipse(QPointF(0, 0.5), 2.5, 1.8)
            painter.restore()
    elif state.action == RaccoonAction.STUDYING:
        # Holding a tiny flashcard!
        bob = math.sin(state.time * 2.5) * 1.2
        painter.save()
        painter.translate(0.0, -25.0 + bob)
        painter.setPen(stroke)
        painter.setBrush(QColor("#fffdf8"))
        painter.drawRoundedRect(QRectF(-10.0, -7.5, 20.0, 15.0), 3.0, 3.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#4ea8de"))
        painter.drawRoundedRect(QRectF(-6.5, -3.0, 13.0, 2.2), 1.0, 1.0)
        painter.setBrush(QColor("#9aa5b5"))
        painter.drawRoundedRect(QRectF(-5.0, 1.5, 10.0, 1.8), 0.9, 0.9)
        painter.restore()
        for side in (-1, 1):
            painter.save()
            painter.translate(side * 11.5, -23.0 + bob)
            painter.rotate(side * -14.0)
            painter.setPen(stroke)
            painter.setBrush(PAW_DARK)
            painter.drawEllipse(QPointF(0, 0), 5.3, 4.2)
            painter.restore()
    elif state.action == RaccoonAction.DRAGGING:
        for side in (-1, 1):
            painter.save()
            painter.translate(side * 19.0, -22.0)
            painter.rotate(side * 24.0)
            painter.setPen(stroke)
            painter.setBrush(PAW_DARK)
            painter.drawEllipse(QPointF(0, 0), 5.5, 4.3)
            painter.restore()
    else:
        # Cozy resting paws on tummy
        for side in (-1, 1):
            painter.save()
            painter.translate(side * 12.5, -24.0)
            painter.rotate(side * 15.0)
            painter.setPen(stroke)
            painter.setBrush(PAW_DARK)
            painter.drawEllipse(QPointF(0, 0), 5.8, 4.4)
            painter.restore()

    painter.restore()  # End character transform

    # 3. Particles (drawn in widget coordinates around character)
    anchor_y = ground_y - char_size * 0.55 + bounce_y * scale
    for p in state.particles:
        _draw_particle(painter, p, center_x, anchor_y, char_size)

    # 4. Speech bubble
    head_top_y = ground_y + bounce_y * scale - (82.0 if state.action != RaccoonAction.SLEEPING else 72.0) * scale
    _draw_speech_bubble(
        painter,
        state.speech_text,
        state.speech_timer,
        state.speech_max_timer,
        widget_w,
        head_top_y,
        center_x,
    )

    painter.restore()

    # Return hit-test rectangle around the raccoon body & head
    hit_w = char_size * 0.92
    hit_h = char_size * 0.96
    return QRectF(center_x - hit_w * 0.5, ground_y - hit_h + bounce_y * scale, hit_w, hit_h)
