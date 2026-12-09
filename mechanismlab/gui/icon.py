"""A small drawn application icon, so the window does not depend on an image file."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap


def app_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor("#0F4C81"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 12, 12)
    pen = QPen(QColor("#F8FAFC"), 4)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    painter.drawLine(16, 40, 32, 18)
    painter.drawLine(32, 18, 48, 36)
    painter.setBrush(QColor("#F59E0B"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(12, 36, 8, 8)
    painter.drawEllipse(28, 14, 8, 8)
    painter.drawEllipse(44, 32, 8, 8)
    painter.end()
    return QIcon(pixmap)
