# views/components/trend_chart.py
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QPointF, QRectF, QSize
from PyQt5.QtGui import QPainter, QPen, QColor, QBrush, QFont, QFontMetrics, QPainterPath, QLinearGradient, QPolygonF

class TrendChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(220)
        self.history_data = []
        self.series_name = "Nhiệt độ"
        self.series_unit = "°C"
        self.max_points = 30
        self._padding_x = 18
        self._padding_top = 18
        self._padding_bottom = 26

    def sizeHint(self):
        return QSize(420, 240)

    def add_point(self, value):
        self.history_data.append(value)
        if len(self.history_data) > self.max_points:
            self.history_data.pop(0)
        self.update()

    def _format_value(self, value):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        if isinstance(value, int):
            return str(value)
        return f"{value:.1f}"

    def _chart_area(self):
        rect = self.rect().adjusted(self._padding_x, self._padding_top, -self._padding_x, -self._padding_bottom)
        top = rect.top() + 28
        bottom = rect.bottom() - 14
        left = rect.left() + 48
        right = rect.right() - 18
        return QRectF(left, top, max(1, right - left), max(1, bottom - top))

    def _value_to_y(self, value, min_val, max_val, area):
        value_range = max(max_val - min_val, 1e-6)
        normalized = (value - min_val) / value_range
        return area.bottom() - normalized * area.height()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#eef3f8"))
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 14, 14)

        area = self._chart_area()
        if area.width() <= 1 or area.height() <= 1:
            return

        painter.setBrush(QColor("#ffffff"))
        painter.setPen(QPen(QColor("#d9e2ec"), 1))
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 14, 14)

        painter.setPen(QColor("#1f2d3d"))
        title_font = QFont("Segoe UI", 10, QFont.Bold)
        painter.setFont(title_font)
        painter.drawText(18, 28, f"{self.series_name} gần nhất")

        if len(self.history_data) < 2:
            painter.setPen(QColor("#7f8c8d"))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(area, Qt.AlignCenter, "Đang chờ dữ liệu đầu tiên để vẽ xu hướng")
            return

        min_val = min(self.history_data)
        max_val = max(self.history_data)
        current_val = self.history_data[-1]
        chart_min = min_val
        chart_max = max_val
        if chart_min == chart_max:
            chart_min -= 1
            chart_max += 1

        painter.setFont(QFont("Segoe UI", 9))
        painter.setPen(QColor("#51606f"))
        trend_delta = current_val - self.history_data[0]
        trend_text = f"Hiện tại: {self._format_value(current_val)} {self.series_unit}"
        delta_text = f"• Biến động: {trend_delta:+.1f} {self.series_unit}"
        painter.drawText(self.rect().adjusted(18, 0, -18, 0), Qt.AlignTop | Qt.AlignRight, f"{trend_text}  {delta_text}")

        painter.setPen(QPen(QColor("#e5ecf3"), 1))
        painter.setBrush(QColor("#fbfdff"))
        painter.drawRoundedRect(area.adjusted(-6, -6, 6, 6), 10, 10)

        fm = QFontMetrics(QFont("Segoe UI", 9))
        grid_pen = QPen(QColor("#d8e1ea"), 1)
        grid_pen.setStyle(Qt.DashLine)
        painter.setPen(grid_pen)

        grid_steps = 4
        for i in range(grid_steps + 1):
            y = area.top() + (area.height() * i / grid_steps)
            painter.drawLine(int(area.left()), int(y), int(area.right()), int(y))
            value = chart_max - ((chart_max - chart_min) * i / grid_steps)
            label = self._format_value(value)
            label_rect = QRectF(6, y - fm.height() / 2, 36, fm.height())
            painter.setPen(QColor("#8291a1"))
            painter.drawText(label_rect, Qt.AlignRight | Qt.AlignVCenter, label)
            painter.setPen(grid_pen)

        painter.setPen(QColor("#8291a1"))
        painter.setFont(QFont("Segoe UI", 8))
        painter.drawText(QRectF(area.left(), area.bottom() + 6, 70, 16), Qt.AlignLeft, "Cũ hơn")
        painter.drawText(QRectF(area.right() - 70, area.bottom() + 6, 70, 16), Qt.AlignRight, "Mới nhất")

        plot_points = []
        point_count = len(self.history_data)
        step_x = area.width() / (point_count - 1) if point_count > 1 else 0

        for index, value in enumerate(self.history_data):
            x = area.left() + (index * step_x if point_count > 1 else area.width() / 2)
            y = self._value_to_y(value, chart_min, chart_max, area)
            plot_points.append(QPointF(x, y))

        area_path = QPainterPath()
        area_path.moveTo(plot_points[0])
        for point in plot_points[1:]:
            area_path.lineTo(point)
        area_path.lineTo(plot_points[-1].x(), area.bottom())
        area_path.lineTo(plot_points[0].x(), area.bottom())
        area_path.closeSubpath()

        gradient = QLinearGradient(0, area.top(), 0, area.bottom())
        gradient.setColorAt(0, QColor(0, 210, 211, 80))
        gradient.setColorAt(1, QColor(0, 210, 211, 8))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawPath(area_path)

        line_path = QPainterPath()
        line_path.moveTo(plot_points[0])
        for point in plot_points[1:]:
            line_path.lineTo(point)

        painter.setPen(QPen(QColor("#00a8a8"), 2.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(line_path)

        for point in plot_points:
            painter.setPen(QPen(QColor("#ffffff"), 1.5))
            painter.setBrush(QColor("#00a8a8"))
            painter.drawEllipse(point, 3.5, 3.5)

        min_index = self.history_data.index(min_val)
        max_index = self.history_data.index(max_val)
        highlights = [
            (plot_points[min_index], "Thấp nhất", QColor("#5f6b7a")),
            (plot_points[max_index], "Cao nhất", QColor("#d35400")),
            (plot_points[-1], "Hiện tại", QColor("#0984e3")),
        ]

        for point, label, color in highlights:
            bubble_rect = QRectF(point.x() - 30, point.y() - 28, 60, 18)
            if label == "Hiện tại":
                bubble_rect.moveTop(point.y() - 34)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(bubble_rect, 9, 9)
            painter.setPen(QColor("#ffffff"))
            painter.drawText(bubble_rect, Qt.AlignCenter, label)