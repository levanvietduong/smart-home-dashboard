# views/components/settings_page.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QFormLayout, QLineEdit, QPushButton, QLabel, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class SettingsPageWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # Tiêu đề trang
        lbl_title = QLabel("⚙️ CẤU HÌNH THÔNG SỐ TOÀN CỤC")
        lbl_title.setFont(QFont("Arial", 13, QFont.Bold))
        lbl_title.setStyleSheet("color: #2c3e50; margin-bottom: 5px;")
        layout.addWidget(lbl_title)

        # 1. Khung cấu hình MQTT Broker
        group_mqtt = QGroupBox("Cấu hình kết nối MQTT Broker (HiveMQ)")
        group_mqtt.setFont(QFont("Arial", 10, QFont.Bold))
        mqtt_layout = QFormLayout(group_mqtt)
        mqtt_layout.setVerticalSpacing(10)
        
        self.txt_broker = QLineEdit("79031c00a6a4450897ddfa300bdd4f3d.s1.eu.hivemq.cloud")
        self.txt_port = QLineEdit("8883")
        self.txt_topic = QLineEdit("smarthome")
        self.lbl_topic_hint = QLabel("Mỗi thiết bị dùng topic: <prefix>/{device_id}/telemetry")
        self.lbl_topic_hint.setStyleSheet("color: #7f8c8d; font-size: 11px; margin-top: 4px;")
        self.lbl_topic_hint.setWordWrap(True)
        
        mqtt_layout.addRow("Địa chỉ Broker:", self.txt_broker)
        mqtt_layout.addRow("Cổng kết nối (Port):", self.txt_port)
        mqtt_layout.addRow("Topic prefix:", self.txt_topic)
        layout.addWidget(group_mqtt)
        layout.addWidget(self.lbl_topic_hint)

        # 2. Khung cấu hình ngưỡng an toàn
        group_thresholds = QGroupBox("Thiết lập ngưỡng cảnh báo rủi ro")
        group_thresholds.setFont(QFont("Arial", 10, QFont.Bold))
        thresh_layout = QFormLayout(group_thresholds)
        thresh_layout.setVerticalSpacing(10)
        
        self.txt_max_temp = QLineEdit("35.0")
        self.txt_max_gas = QLineEdit("2000")
        
        thresh_layout.addRow("Ngưỡng nhiệt độ tối đa (°C):", self.txt_max_temp)
        thresh_layout.addRow("Ngưỡng khí Gas nguy hiểm (ppm):", self.txt_max_gas)
        layout.addWidget(group_thresholds)

        # Định dạng chung cho các ô nhập liệu QLineEdit
        for input_field in [self.txt_broker, self.txt_port, self.txt_topic, self.txt_max_temp, self.txt_max_gas]:
            input_field.setStyleSheet("padding: 6px; border: 1px solid #dcdde1; border-radius: 4px; font-weight: normal;")

        # Nút lưu cấu hình
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.btn_save = QPushButton("💾 Lưu toàn bộ cấu hình")
        self.btn_save.setStyleSheet("""
            QPushButton { background-color: #27ae60; color: white; padding: 8px 20px; font-size: 11px; font-weight: bold; border-radius: 4px; }
            QPushButton:hover { background-color: #219a52; }
        """)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)
        layout.addStretch() # Đẩy toàn bộ cấu hình lên nửa trên màn hình