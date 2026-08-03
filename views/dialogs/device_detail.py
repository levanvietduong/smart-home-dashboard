# views/dialogs/device_detail.py
from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QLabel,
    QPushButton,
)
from PyQt5.QtCore import Qt, QTimer, QDateTime
from PyQt5.QtGui import QFont
import math
from views.components.trend_chart import TrendChartWidget

class DeviceDetailDialog(QDialog):
    def __init__(self, device_id, is_virtual, parent=None):
        super().__init__(parent)
        self.device_id = device_id
        self.is_virtual = is_virtual
        self.initUI()

    def initUI(self):
        self.resize(640, 500)
        main_layout = QVBoxLayout(self)
        self.last_telemetry_ts = None
        self.last_known_status = "inactive"
        
        if self.is_virtual == 0:
            self.setWindowTitle(f"🚨 HỒ SƠ PHẦN CỨNG THẬT - [{self.device_id}]")
            lbl_title = QLabel(f"THIẾT BỊ PHẦN CỨNG THẬT: {self.device_id}")
            lbl_title.setStyleSheet("color: #2980b9; font-size: 16px; font-weight: bold;")
        else:
            self.setWindowTitle(f"⚙️ Thông Số Thiết Bị Giả Lập - [{self.device_id}]")
            lbl_title = QLabel(f"Nút Mạng Giả Lập Ảo: {self.device_id}")
            lbl_title.setStyleSheet("color: #7f8c8d; font-size: 15px; font-weight: bold;")
            
        main_layout.addWidget(lbl_title)

        # Khung Metadata
        group_meta = QGroupBox("Thông số cấu hình cấu trúc")
        meta_layout = QGridLayout(group_meta)
        meta_layout.addWidget(QLabel("<b>Mã định danh:</b>"), 0, 0)
        meta_layout.addWidget(QLabel(self.device_id), 0, 1)
        meta_layout.addWidget(QLabel("<b>Kiểu kết nối:</b>"), 0, 2)
        meta_layout.addWidget(QLabel("ESP32 Hardware Link" if self.is_virtual == 0 else "MQTT Simulation Node"), 0, 3)
        meta_layout.addWidget(QLabel("<b>Loại Cảm Biến:</b>"), 1, 0)
        meta_layout.addWidget(QLabel("DHT11 & MQ2 Thật" if self.is_virtual == 0 else "Virtual Telemetry"), 1, 1)
        meta_layout.addWidget(QLabel("<b>Trạng thái:</b>"), 1, 2)
        self.lbl_status = QLabel("Thiết bị chưa hoạt động")
        self.lbl_status.setStyleSheet("color: #95a5a6; font-weight: bold;")
        meta_layout.addWidget(self.lbl_status, 1, 3)
        main_layout.addWidget(group_meta)

        # Khung Live Telemetry
        group_live = QGroupBox("Dữ liệu cảm biến thời gian thực")
        live_layout = QHBoxLayout(group_live)
        self.lbl_temp_box = QLabel("-- °C")
        self.lbl_temp_box.setFont(QFont("Arial", 22, QFont.Bold))
        self.lbl_temp_box.setAlignment(Qt.AlignCenter)
        self.lbl_temp_box.setStyleSheet("background-color: #2c3e50; color: #ff9f43; border-radius: 8px; padding: 10px;")

        self.lbl_humidity_box = QLabel("-- %")
        self.lbl_humidity_box.setFont(QFont("Arial", 22, QFont.Bold))
        self.lbl_humidity_box.setAlignment(Qt.AlignCenter)
        self.lbl_humidity_box.setStyleSheet("background-color: #2c3e50; color: #54a0ff; border-radius: 8px; padding: 10px;")
        
        self.lbl_gas_box = QLabel("-- ppm")
        self.lbl_gas_box.setFont(QFont("Arial", 22, QFont.Bold))
        self.lbl_gas_box.setAlignment(Qt.AlignCenter)
        self.lbl_gas_box.setStyleSheet("background-color: #2c3e50; color: #1dd1a1; border-radius: 8px; padding: 10px;")
        
        live_layout.addWidget(self.lbl_temp_box)
        live_layout.addWidget(self.lbl_humidity_box)
        live_layout.addWidget(self.lbl_gas_box)
        main_layout.addWidget(group_live)

        # Khung Đồ thị
        group_chart = QGroupBox("Đồ thị diễn biến nhiệt độ (°C) thời gian thực")
        chart_layout = QVBoxLayout(group_chart)
        self.chart_widget = TrendChartWidget()
        chart_layout.addWidget(self.chart_widget)
        main_layout.addWidget(group_chart)

        self.status_timer = QTimer(self)
        self.status_timer.timeout.connect(self.refresh_activity_status)
        self.status_timer.start(1000)
        
        btn_close = QPushButton("Đóng cửa sổ giám sát")
        btn_close.clicked.connect(self.close)
        main_layout.addWidget(btn_close)

    def update_dialog_metrics(self, temp, humidity, gas, topic=None):
        self.lbl_temp_box.setText(f"{temp} °C")
        if humidity is None or (isinstance(humidity, float) and math.isnan(humidity)):
            self.lbl_humidity_box.setText("-- %")
        else:
            self.lbl_humidity_box.setText(f"{humidity} %")
        self.lbl_gas_box.setText(f"{gas} ppm")
        self.chart_widget.add_point(temp)
        self.last_telemetry_ts = QDateTime.currentDateTime()
        self.last_known_status = "active"
        
        humidity_over_limit = humidity is not None and not (isinstance(humidity, float) and math.isnan(humidity)) and humidity > 80.0
        if temp > 35.0 or gas > 2000 or humidity_over_limit:
            self.lbl_status.setText("Thiết bị đang hoạt động - ⚠️ CẢNH BÁO NGUY HIỂM VƯỢT NGƯỠNG")
            self.lbl_status.setStyleSheet("color: #d35400; font-weight: bold;")
        else:
            self.lbl_status.setText("Thiết bị đang hoạt động")
            self.lbl_status.setStyleSheet("color: #27ae60; font-weight: bold;")

    def refresh_activity_status(self):
        if self.last_telemetry_ts is None:
            self.lbl_status.setText("Thiết bị chưa hoạt động")
            self.lbl_status.setStyleSheet("color: #95a5a6; font-weight: bold;")
            self.last_known_status = "inactive"
            return

        elapsed_ms = self.last_telemetry_ts.msecsTo(QDateTime.currentDateTime())
        if elapsed_ms > 5000:
            self.lbl_status.setText("Thiết bị chưa hoạt động")
            self.lbl_status.setStyleSheet("color: #95a5a6; font-weight: bold;")
            self.last_known_status = "inactive"