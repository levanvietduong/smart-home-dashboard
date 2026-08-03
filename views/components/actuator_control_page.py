from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QGroupBox, QFormLayout
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class ActuatorControlPageWidget(QWidget):
    def __init__(self, role_name="Viewer", parent=None):
        super().__init__(parent)
        self.role_name = role_name
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        lbl_title = QLabel("🎛️ CỤM ĐIỀU KHIỂN NGOẠI VI")
        lbl_title.setFont(QFont("Arial", 13, QFont.Bold))
        lbl_title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(lbl_title)

        self.lbl_hint = QLabel("Điều khiển 3 ngõ ra chấp hành qua MQTT: LED Xanh, LED Đỏ và Còi báo.")
        self.lbl_hint.setWordWrap(True)
        self.lbl_hint.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(self.lbl_hint)

        group = QGroupBox("Bảng điều khiển trạng thái")
        form_layout = QFormLayout(group)
        form_layout.setVerticalSpacing(12)

        self.cb_target_device = QComboBox()
        self.cb_target_device.setCursor(Qt.PointingHandCursor)
        self.cb_target_device.setStyleSheet("padding: 6px; border: 1px solid #dcdde1; border-radius: 4px;")

        self.combo_green = QComboBox()
        self.combo_red = QComboBox()
        self.combo_buzzer = QComboBox()

        self._setup_combo(self.combo_green)
        self._setup_combo(self.combo_red)
        self._setup_combo(self.combo_buzzer)

        form_layout.addRow("ESP đích:", self.cb_target_device)
        form_layout.addRow("Đèn LED Xanh:", self.combo_green)
        form_layout.addRow("Đèn LED Đỏ:", self.combo_red)
        form_layout.addRow("Còi báo (Buzzer):", self.combo_buzzer)
        layout.addWidget(group)

        self.lbl_status = QLabel("Trạng thái: sẵn sàng đồng bộ MQTT")
        self.lbl_status.setStyleSheet("color: #27ae60; font-weight: bold;")
        layout.addWidget(self.lbl_status)
        layout.addStretch()

        self.set_controls_enabled(True)

    def _setup_combo(self, combo):
        combo.addItem("TẮT", "OFF")
        combo.addItem("BẬT", "ON")
        combo.addItem("AUTO", "AUTO")
        combo.setCursor(Qt.PointingHandCursor)
        combo.setStyleSheet("padding: 6px; border: 1px solid #dcdde1; border-radius: 4px;")

    def set_controls_enabled(self, enabled):
        self.combo_green.setEnabled(enabled)
        self.combo_red.setEnabled(enabled)
        self.combo_buzzer.setEnabled(enabled)
        self.cb_target_device.setEnabled(enabled)
        if not enabled:
            self.lbl_status.setText("Trạng thái: tài khoản Viewer chỉ được xem")
            self.lbl_status.setStyleSheet("color: #c0392b; font-weight: bold;")

    def set_device_options(self, devices):
        current_data = self.cb_target_device.currentData()
        self.cb_target_device.blockSignals(True)
        self.cb_target_device.clear()
        for device_id, zone_id in devices:
            self.cb_target_device.addItem(f"{device_id} (zone {zone_id})", device_id)
        if current_data is not None:
            index = self.cb_target_device.findData(current_data)
            if index >= 0:
                self.cb_target_device.setCurrentIndex(index)
        self.cb_target_device.blockSignals(False)

    def get_selected_device_id(self):
        return self.cb_target_device.currentData()

    def set_actuator_mode(self, actuator_key, mode):
        combo = self._combo_for_key(actuator_key)
        if combo is None:
            return
        index = combo.findData(mode)
        if index >= 0:
            combo.blockSignals(True)
            combo.setCurrentIndex(index)
            combo.blockSignals(False)

    def _combo_for_key(self, actuator_key):
        if actuator_key == "green_led":
            return self.combo_green
        if actuator_key == "red_led":
            return self.combo_red
        if actuator_key == "buzzer":
            return self.combo_buzzer
        return None