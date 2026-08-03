# controllers/dashboard_controller.py
from models.device_model import DeviceModel
from models.zone_model import ZoneModel
from mqtt_client import MQTTCommandClient
from mqtt_client import DEFAULT_TOPIC_PREFIX
from views.dashboard_view import DashboardView
from views.components.device_tile import DeviceTileWidget
from views.dialogs.device_detail import DeviceDetailDialog

from controllers.zone_controller import ZoneController
from controllers.device_controller import DeviceController
from controllers.actuator_controller import ActuatorController
from controllers.user_controller import UserController
from PyQt5.QtWidgets import QMessageBox
from models.user_model import UserModel
from threads.mock_worker import MQTTTelemetryMockThread

class DashboardController:
    def __init__(self, user_data, on_logout=None):
        # Khởi tạo màn hình điều hành trung tâm và nạp toàn bộ controller con.
        self.username, self.role_name, self.assigned_zone_id = user_data
        self.on_logout = on_logout
        
        self.view = DashboardView(self.username, self.role_name, self.assigned_zone_id)
        self.device_widgets = {}
        self.device_thresholds = {}
        self.active_detail_dialog = None
        self.mock_thread = None
        self._setup_services()
        self._wire_signals()
        self._load_initial_state()

    def _setup_services(self):
        # Khởi tạo các service và controller con mà dashboard cần sử dụng.
        self.control_limit = UserModel.get_user_control_limit(self.username)
        self.zone_controller = ZoneController(self.view, self.role_name)
        self.mqtt_client = MQTTCommandClient()
        self.device_controller = DeviceController(
            self.view.page_devices,
            self.role_name,
            self.assigned_zone_id,
            self.mqtt_client,
        )
        self.actuator_controller = ActuatorController(
            self.view.page_actuators,
            self.role_name,
            self.assigned_zone_id,
            self.mqtt_client,
            self.control_limit,
            self.username,
        )
        self.user_controller = UserController(self.view) if self.role_name == "Admin" else None

    def _wire_signals(self):
        # Gắn các signal giao diện với các handler xử lý tương ứng.
        self.view.btn_menu_overview.clicked.connect(lambda: self.view.stacked_widget.setCurrentWidget(self.view.page_overview))
        self.view.btn_menu_devices.clicked.connect(self.switch_to_device_page)
        self.view.btn_menu_actuators.clicked.connect(self.switch_to_actuator_page)
        if getattr(self.view, "btn_menu_zones", None):
            self.view.btn_menu_zones.clicked.connect(self.switch_to_zone_page)
        if getattr(self.view, "btn_menu_users", None):
            self.view.btn_menu_users.clicked.connect(self.switch_to_user_page)
        if getattr(self.view, "btn_menu_settings", None):
            self.view.btn_menu_settings.clicked.connect(lambda: self.view.stacked_widget.setCurrentWidget(self.view.page_settings))
        self.view.btn_logout.clicked.connect(self.handle_logout)
        self.view.page_settings.btn_save.clicked.connect(self.save_system_settings)
        self.mqtt_client.set_telemetry_callback(self.handle_incoming_telemetry)
        self.mqtt_client.connect()
        self.view.destroyed.connect(self.stop_mock_telemetry)
        self.view.txt_search.textChanged.connect(self.filter_devices_by_id)

    def _load_initial_state(self):
        # Nạp dữ liệu ban đầu cho các trang và thiết bị hiển thị.
        if self.role_name == "Manager" and self.assigned_zone_id is not None:
            zone_name = ZoneModel.get_zone_name_by_id(self.assigned_zone_id)
            self.view.lbl_scope.setText(f"Phạm vi giám sát: Chi nhánh {zone_name}")

        self.build_device_grid_layout()
        self.device_controller.load_device_table(self.role_name, self.assigned_zone_id, self.username)
        self.actuator_controller.load_actuator_states()
        self.start_mock_telemetry_for_virtual_devices()
        if self.user_controller:
            self.user_controller.load_user_table()

    def _show_page(self, page_widget, refresh_callback=None):
        # Chuyển sang trang được chỉ định và gọi hàm nạp lại dữ liệu nếu có.
        self.view.stacked_widget.setCurrentWidget(page_widget)
        if refresh_callback:
            refresh_callback()

    def switch_to_device_page(self):
        # Chuyển sang trang quản lý thiết bị và nạp lại dữ liệu thiết bị.
        self._show_page(self.view.page_devices, lambda: self.device_controller.load_device_table(self.role_name, self.assigned_zone_id, self.username))

    def switch_to_actuator_page(self):
        # Chuyển sang trang điều khiển actuator và nạp lại trạng thái ngoại vi.
        self._show_page(self.view.page_actuators, self.actuator_controller.load_actuator_states)

    def switch_to_zone_page(self):
        # Chuyển sang trang khu vực và nạp lại danh sách zone từ database.
        self._show_page(self.view.page_zones, self.zone_controller.load_zone_table_data)

    def switch_to_user_page(self):
        # Chuyển sang trang quản trị người dùng nếu tài khoản có quyền Admin.
        if self.user_controller:
            self._show_page(self.view.page_users, self.user_controller.load_user_table)

    def _device_threshold_from_row(self, dev_data):
        # Tách ngưỡng cảnh báo nhiệt và gas từ một dòng dữ liệu thiết bị.
        temp_limit = dev_data[4] if len(dev_data) > 4 and dev_data[4] is not None else 35.0
        gas_limit = dev_data[6] if len(dev_data) > 6 and dev_data[6] is not None else 2000
        return float(temp_limit), int(gas_limit)

    def _register_device_widget(self, dev_data):
        # Tạo widget hiển thị cho một thiết bị và lưu ngưỡng của nó vào bộ nhớ.
        dev_id = dev_data[0]
        is_virtual = dev_data[3]
        temp_limit, gas_limit = self._device_threshold_from_row(dev_data)

        tile = DeviceTileWidget(dev_id, is_virtual)
        tile.clicked.connect(self.open_device_detail_screen)

        self.view.grid_container.add_widget(tile)
        self.device_widgets[dev_id] = tile
        self.device_thresholds[dev_id] = (temp_limit, gas_limit)

    def _collect_virtual_device_ids(self):
        # Lấy danh sách các thiết bị ảo để phục vụ mô phỏng telemetry.
        return [device_id for device_id, tile in self.device_widgets.items() if tile.is_virtual == 1]

    def build_device_grid_layout(self):
        # Dựng lại lưới thiết bị trên trang tổng quan từ dữ liệu database.
        self.device_widgets.clear()
        self.view.grid_container.clear_widgets()

        devices = DeviceModel.get_devices(self.role_name, self.assigned_zone_id, self.username)
        for dev_data in devices:
            self._register_device_widget(dev_data)

        self.view.grid_container.rearrange()

    def start_mock_telemetry_for_virtual_devices(self):
        # Khởi động luồng giả lập telemetry cho các thiết bị ảo.
        self.stop_mock_telemetry()

        virtual_device_ids = self._collect_virtual_device_ids()

        if not virtual_device_ids:
            return

        self.mock_thread = MQTTTelemetryMockThread(virtual_device_ids, topic_prefix=self.mqtt_client.topic_prefix)
        self.mock_thread.telemetry_signal.connect(self.handle_incoming_telemetry)
        self.mock_thread.start()

    def stop_mock_telemetry(self):
        # Dừng luồng giả lập telemetry nếu đang chạy.
        if self.mock_thread:
            self.mock_thread.stop()
            self.mock_thread = None

    def handle_logout(self):
        # Ngắt các luồng nền, đóng dashboard và gọi callback đăng xuất.
        self.stop_mock_telemetry()
        if self.active_detail_dialog:
            self.active_detail_dialog.close()
            self.active_detail_dialog = None
        try:
            self.mqtt_client.disconnect()
        except Exception:
            pass
        self.view.close()
        if self.on_logout:
            self.on_logout()

    def open_device_detail_screen(self, device_id, is_virtual):
        # Mở hộp thoại chi tiết cho thiết bị được chọn.
        if self.active_detail_dialog:
            self.active_detail_dialog.close()
            
        self.active_detail_dialog = DeviceDetailDialog(device_id, is_virtual, self.view)
        self.active_detail_dialog.finished.connect(self.clear_active_dialog_pointer)
        self.active_detail_dialog.show()

    def clear_active_dialog_pointer(self):
        # Xóa tham chiếu tới hộp thoại chi tiết khi nó đóng lại.
        self.active_detail_dialog = None

    def handle_incoming_telemetry(self, device_id, temperature, humidity, gas_value, topic=None):
        # Cập nhật tile và cửa sổ chi tiết khi nhận telemetry MQTT từ thiết bị.
        if topic is None:
            topic = f"{self.mqtt_client.topic_prefix}/{device_id}/telemetry"

        if device_id in self.device_widgets:
            tile = self.device_widgets[device_id]
            temp_limit, gas_limit = self.device_thresholds.get(device_id, (35.0, 2000))
            if temperature > temp_limit or gas_value > gas_limit:
                tile.set_alert_state(temperature, gas_value)
            else:
                tile.update_data(temperature, gas_value)
                
        if self.active_detail_dialog and self.active_detail_dialog.device_id == device_id:
            self.active_detail_dialog.update_dialog_metrics(temperature, humidity, gas_value, topic)

    def filter_devices_by_id(self, search_text):
        # Lọc hiển thị các tile thiết bị theo chuỗi tìm kiếm người dùng nhập.
        search_text = search_text.strip().lower()
        for device_id, tile_widget in self.device_widgets.items():
            if search_text in device_id.lower() or not search_text:
                tile_widget.setVisible(True)
            else:
                tile_widget.setVisible(False)
        self.view.grid_container.rearrange()

    def save_system_settings(self):
        # Đọc cấu hình MQTT trên giao diện và publish lại cho các thiết bị thật.
        settings = self._read_settings_form()
        if settings is None:
            return

        broker, port, topic, temp_limit, gas_limit = settings
        self.mqtt_client.update_settings(broker, port, topic)

        if self.mock_thread:
            self.start_mock_telemetry_for_virtual_devices()

        published_targets = self._publish_hardware_config(topic, temp_limit, gas_limit)

        QMessageBox.information(
            self.view,
            "Cấu hình hệ thống",
            f"🚀 Đã lưu và đồng bộ thông số thành công!\n\n"
            f"• MQTT Broker: {broker}:{port}\n"
            f"• Subscribe Topic: {topic}\n"
            f"• Ngưỡng an toàn: Temp < {temp_limit}°C | Gas < {gas_limit} ppm"
            f"\n• Thiết bị nhận cấu hình: {len(published_targets)}"
        )

    def _read_settings_form(self):
        # Đọc và kiểm tra dữ liệu cấu hình hệ thống từ form Settings.
        broker = self.view.page_settings.txt_broker.text().strip()
        port = self.view.page_settings.txt_port.text().strip()
        topic = self.view.page_settings.txt_topic.text().strip()
        max_temp = self.view.page_settings.txt_max_temp.text().strip()
        max_gas = self.view.page_settings.txt_max_gas.text().strip()

        if topic and topic != DEFAULT_TOPIC_PREFIX:
            topic = DEFAULT_TOPIC_PREFIX
            self.view.page_settings.txt_topic.setText(DEFAULT_TOPIC_PREFIX)

        try:
            temp_limit = float(max_temp)
            gas_limit = float(max_gas)
        except ValueError:
            QMessageBox.warning(self.view, "Cấu hình hệ thống", "Ngưỡng nhiệt độ hoặc gas không hợp lệ.")
            return None

        return broker, port, topic, temp_limit, gas_limit

    def _publish_hardware_config(self, topic, temp_limit, gas_limit):
        # Gửi cấu hình ngưỡng mới tới toàn bộ thiết bị phần cứng thật.
        config_payload = {
            "type": "config",
            "threshold_temp": temp_limit,
            "threshold_humidity": 80.0,
            "threshold_gas": gas_limit,
            "topic_prefix": topic,
        }

        published_targets = []
        for device_id, _zone_id in DeviceModel.get_all_hardware_devices():
            try:
                self.mqtt_client.publish_command(device_id, config_payload)
                published_targets.append(device_id)
            except Exception:
                continue

        return published_targets

    def show_view(self):
        # Hiển thị cửa sổ dashboard chính.
        self.view.show()