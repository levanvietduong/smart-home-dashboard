# controllers/device_controller.py
from PyQt5.QtWidgets import QMessageBox
from models.device_model import DeviceModel
from models.zone_model import ZoneModel
from views.dialogs.device_editor_dialog import DeviceEditorDialog

class DeviceController:
    def __init__(self, view, role_name, assigned_zone_id=None, mqtt_client=None):
        # Khởi tạo controller quản lý thêm/sửa/xóa thiết bị và đồng bộ MQTT.
        self.view = view
        self.role_name = role_name
        self.assigned_zone_id = assigned_zone_id
        self.mqtt_client = mqtt_client
        self.username = None
        self.zone_map = {}
        self.init_connections()

    def init_connections(self):
        # Gắn các nút trên giao diện thiết bị với handler tương ứng.
        self.view.btn_refresh.clicked.connect(self.refresh_data)
        self.view.btn_add.clicked.connect(self.handle_add_device)
        self.view.btn_edit.clicked.connect(self.handle_edit_device)
        self.view.btn_delete.clicked.connect(self.handle_delete_device)

    def load_device_table(self, role, zone_id, username=None):
        # Nạp dữ liệu thiết bị từ model và đưa vào bảng hiển thị.
        self.username = username
        self.zone_map = {zone_id: zone_name for zone_id, zone_name in ZoneModel.get_all_zones()}
        devices = DeviceModel.get_devices(role, zone_id, self.username)
        self.view.populate_devices(devices, self.zone_map)
        self.view.table.clearSelection()

    def refresh_data(self):
        # Tải lại toàn bộ danh sách thiết bị theo quyền hiện tại.
        self.load_device_table(self.role_name, self.assigned_zone_id, self.username)

    def _ensure_manage_access(self):
        # Kiểm tra tài khoản hiện tại có quyền quản lý thiết bị hay không.
        if self.role_name == "Viewer":
            QMessageBox.warning(self.view, "Không đủ quyền", "Tài khoản Viewer chỉ có thể xem dữ liệu thiết bị.")
            return False
        return True

    def handle_add_device(self):
        # Mở form và tạo mới một thiết bị trong database.
        if not self._ensure_manage_access():
            return

        zones = ZoneModel.get_all_zones()
        if self.role_name == "Manager" and self.assigned_zone_id is not None:
            zones = [(self.assigned_zone_id, ZoneModel.get_zone_name_by_id(self.assigned_zone_id))]
        dialog = DeviceEditorDialog(zone_list=zones, parent=self.view)
        
        if dialog.exec_():
            data = dialog.get_form_data()
            success, msg = DeviceModel.add_device(
                data["device_id"], data["mac_address"],
                data["zone_id"], data["is_virtual"],
                data["threshold_temp"], data["threshold_humidity"], data["threshold_gas"]
            )
            if success:
                QMessageBox.information(self.view, "Thành công", msg)
                self.refresh_data()
            else:
                QMessageBox.critical(self.view, "Lỗi", msg)

    def handle_edit_device(self):
        # Mở form và cập nhật thông tin của thiết bị đang chọn.
        if not self._ensure_manage_access():
            return

        # 1. Lấy thiết bị đang chọn
        selected_id = self.view.get_selected_device_id()
        if not selected_id:
            QMessageBox.warning(self.view, "Cảnh báo", "Vui lòng chọn một thiết bị!")
            return

        # 2. Lấy dữ liệu cũ
        device_data = DeviceModel.get_device_by_id(selected_id)
        if not device_data:
            return

        if self.role_name == "Manager" and self.assigned_zone_id is not None and device_data[2] != self.assigned_zone_id:
            QMessageBox.warning(self.view, "Không đủ quyền", "Bạn chỉ có thể chỉnh sửa thiết bị thuộc khu vực được phân công.")
            return

        # Chuyển đổi tuple DB thành dict cho dialog
        data_dict = {
            "device_id": device_data[0],
            "mac_address": device_data[1],
            "zone_id": device_data[2],
            "is_virtual": device_data[3],
            "threshold_temp": device_data[4],
            "threshold_humidity": device_data[5],
            "threshold_gas": device_data[6]
        }

        # 3. Mở Dialog
        zones = ZoneModel.get_all_zones()
        if self.role_name == "Manager" and self.assigned_zone_id is not None:
            zones = [(self.assigned_zone_id, ZoneModel.get_zone_name_by_id(self.assigned_zone_id))]
        dialog = DeviceEditorDialog(zone_list=zones, device_data=data_dict, parent=self.view)
        
        if dialog.exec_():
            new_data = dialog.get_form_data()
            success, msg = DeviceModel.update_device_info(
                selected_id, new_data["device_id"], new_data["mac_address"],
                new_data["zone_id"], new_data["is_virtual"],
                new_data["threshold_temp"], new_data["threshold_humidity"], new_data["threshold_gas"]
            )
            if success:
                QMessageBox.information(self.view, "Thành công", msg)
                if self.mqtt_client and device_data[3] == 0:
                    try:
                        self.mqtt_client.publish_command(
                            selected_id,
                            {
                                "type": "config",
                                "threshold_temp": new_data["threshold_temp"],
                                "threshold_humidity": new_data["threshold_humidity"],
                                "threshold_gas": new_data["threshold_gas"]
                            }
                        )
                    except Exception as exc:
                        QMessageBox.warning(self.view, "Cảnh báo MQTT", f"Không thể đồng bộ cấu hình tới thiết bị phần cứng: {exc}")
                self.refresh_data()
            else:
                QMessageBox.critical(self.view, "Lỗi", msg)

    def handle_delete_device(self):
        # Xóa thiết bị đang chọn sau khi người dùng xác nhận.
        if not self._ensure_manage_access():
            return

        selected_id = self.view.get_selected_device_id()
        if not selected_id:
            QMessageBox.warning(self.view, "Cảnh báo", "Vui lòng chọn thiết bị để xóa!")
            return

        device_data = DeviceModel.get_device_by_id(selected_id)
        if self.role_name == "Manager" and self.assigned_zone_id is not None and device_data and device_data[2] != self.assigned_zone_id:
            QMessageBox.warning(self.view, "Không đủ quyền", "Bạn chỉ có thể xóa thiết bị thuộc khu vực được phân công.")
            return

        confirm = QMessageBox.question(self.view, "Xác nhận", 
                                       f"Bạn có chắc muốn xóa thiết bị {selected_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            success, msg = DeviceModel.delete_device(selected_id)
            if success:
                self.refresh_data()
            else:
                QMessageBox.critical(self.view, "Lỗi", msg)