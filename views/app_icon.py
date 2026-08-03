import os
import sys
from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QBrush, QColor, QIcon, QPainter, QPainterPath, QPixmap


# Tìm đường dẫn động của thư mục assets
if hasattr(os, 'BUNDLED') or getattr(sys, 'frozen', False):
    # PyInstaller bundled
    base_dir = sys._MEIPASS if getattr(sys, 'frozen', False) else os.getcwd()
else:
    # Chạy bình thường từ script
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

APP_ICON_PATH = Path(base_dir) / "assets" / "logo.jpg"


def create_app_icon():
    if APP_ICON_PATH.exists():
        source_pixmap = QPixmap(str(APP_ICON_PATH))
        if not source_pixmap.isNull():
            icon_pixmap = QPixmap(64, 64)
            icon_pixmap.fill(Qt.transparent)

            painter = QPainter(icon_pixmap)
            painter.setRenderHint(QPainter.Antialiasing)

            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(255, 255, 255, 245))
            painter.drawRoundedRect(2, 2, 60, 60, 14, 14)

            scaled_pixmap = source_pixmap.scaled(56, 56, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = (64 - scaled_pixmap.width()) // 2
            y = (64 - scaled_pixmap.height()) // 2
            painter.drawPixmap(x, y, scaled_pixmap)
            painter.end()

            return QIcon(icon_pixmap)

    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#1f4e79"))
    painter.drawRoundedRect(6, 6, 52, 52, 12, 12)

    painter.setBrush(QColor("#ecf0f1"))
    painter.drawRoundedRect(14, 24, 36, 26, 4, 4)

    roof = QPainterPath()
    roof.moveTo(16, 28)
    roof.lineTo(32, 14)
    roof.lineTo(48, 28)
    roof.closeSubpath()
    painter.fillPath(roof, QBrush(QColor("#ecf0f1")))

    painter.setBrush(QColor("#1f4e79"))
    painter.drawRoundedRect(28, 34, 8, 16, 2, 2)
    painter.drawRoundedRect(19, 31, 6, 6, 1, 1)
    painter.drawRoundedRect(39, 31, 6, 6, 1, 1)

    painter.end()
    return QIcon(pixmap)