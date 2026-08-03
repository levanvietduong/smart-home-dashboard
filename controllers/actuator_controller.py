from PyQt5.QtCore import QDateTime, Qt
from PyQt5.QtWidgets import QMessageBox

from models.device_model import DeviceModel
from models.actuator_model import ActuatorModel


class ActuatorController:
    def __init__(self, view, role_name, assigned_zone_id=None, mqtt_client=None, control_limit=None, username=None):
        # Khởi tạo controller điều khiển actuator và đồng bộ lệnh qua MQTT.
        self.view = view
        self.role_name = role_name
        self.assigned_zone_id = assigned_zone_id
        self.mqtt_client = mqtt_client
        self._loading = False
        self.control_limit = control_limit
        self.username = username
        self.target_device_id = None

        self.view.lbl_status.setText("Trạng thái: sẵn sàng đồng bộ MQTT")

        self.view.combo_green.currentIndexChanged.connect(lambda: self.handle_mode_change("green_led", self.view.combo_green))
        self.view.combo_red.currentIndexChanged.connect(lambda: self.handle_mode_change("red_led", self.view.combo_red))
        self.view.combo_buzzer.currentIndexChanged.connect(lambda: self.handle_mode_change("buzzer", self.view.combo_buzzer))
        self.view.cb_target_device.currentIndexChanged.connect(self.handle_target_device_change)
        self.load_device_options()

    def load_device_options(self):
        # Nạp danh sách ESP thật mà người dùng hiện tại được phép điều khiển.
        devices = DeviceModel.get_controllable_hardware_devices(
            self.role_name,
            self.assigned_zone_id,
            self.username,
        )
        self.view.set_device_options(devices)
        self.target_device_id = self.view.get_selected_device_id() or (devices[0][0] if devices else None)

        if self.target_device_id:
            self.view.lbl_status.setText(f"Trạng thái: sẵn sàng đồng bộ MQTT tới {self.target_device_id}")
            self.view.set_controls_enabled(True)
        else:
            self.view.lbl_status.setText("Trạng thái: không có ESP nào được cấp quyền điều khiển")
            self.view.set_controls_enabled(False)

    def handle_target_device_change(self, *args):
        # Cập nhật ESP đích khi người dùng đổi thiết bị điều khiển.
        self.target_device_id = self.view.get_selected_device_id()
        if self.target_device_id:
            self.view.lbl_status.setText(f"Trạng thái: sẵn sàng đồng bộ MQTT tới {self.target_device_id}")

    def load_actuator_states(self):
        # Nạp trạng thái actuator từ database và hiển thị lên giao diện.
        self._loading = True
        try:
            rows = ActuatorModel.get_actuators()
            for actuator_key, _, mode, _, _ in rows:
                self.view.set_actuator_mode(actuator_key, mode)
        finally:
            self._loading = False

    def handle_mode_change(self, actuator_key, combo):
        # Lưu trạng thái actuator và publish lệnh MQTT tới ESP đích.
        if self._loading:
            return

        if not self.target_device_id:
            QMessageBox.warning(self.view, "Thiếu ESP đích", "Không có ESP nào được cấp quyền điều khiển.")
            return

        mode = combo.currentData()
        success, message = ActuatorModel.update_actuator_mode(actuator_key, mode, self.assigned_zone_id)
        if not success:
            QMessageBox.critical(self.view, "Lỗi", message)
            self.load_actuator_states()
            return

        payload = {
            "type": "actuator_control",
            "target": actuator_key,
            "mode": mode,
            "zone_id": self.assigned_zone_id,
            "issued_by": self.role_name,
            "timestamp": QDateTime.currentDateTime().toString(Qt.ISODate)
        }

        try:
            if self.mqtt_client:
                self.mqtt_client.publish_command(self.target_device_id, payload)
            self.view.lbl_status.setText(f"Trạng thái: đã gửi {actuator_key} -> {mode} qua MQTT")
            self.view.lbl_status.setStyleSheet("color: #27ae60; font-weight: bold;")
        except Exception as exc:
            QMessageBox.warning(self.view, "Cảnh báo MQTT", f"Đã lưu trạng thái nhưng không thể publish MQTT: {exc}")