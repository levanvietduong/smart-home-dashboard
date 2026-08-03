from PyQt5.QtWidgets import QMessageBox

from models.user_model import UserModel
from models.device_model import DeviceModel
from models.zone_model import ZoneModel


class UserController:
    def __init__(self, view):
        # Khởi tạo controller quản lý người dùng, quyền và quyền thiết bị.
        self.view = view
        self.page = self.view.page_users
        self._selected_username = None

        self.page.btn_refresh.clicked.connect(self.load_user_table)
        self.page.btn_save.clicked.connect(self.save_changes)
        self.page.btn_reload_permissions.clicked.connect(self.reload_selected_permissions)
        self.page.btn_save_permissions.clicked.connect(self.save_device_permissions)
        self.page.table.itemSelectionChanged.connect(self.sync_form_from_selection)

    def _get_selected_user_details(self):
        # Lấy thông tin quyền của tài khoản đang được chọn trên bảng.
        if not self._selected_username:
            QMessageBox.warning(self.view, "Thông báo", "Vui lòng chọn một tài khoản trước.")
            return None

        details = UserModel.get_user_role_details(self._selected_username)
        if not details:
            QMessageBox.warning(self.view, "Thông báo", "Không thể tải thông tin tài khoản.")
            return None

        return details

    def _require_viewer_selected(self, warning_message):
        # Đảm bảo tài khoản đang chọn là Viewer trước khi thao tác quyền thiết bị.
        details = self._get_selected_user_details()
        if not details:
            return None

        role_name, assigned_zone_id, controlled_esp_limit = details
        if role_name != "Viewer":
            QMessageBox.information(self.view, "Thông báo", warning_message)
            return None

        return role_name, assigned_zone_id, controlled_esp_limit

    def _reload_permission_grid(self, username):
        # Nạp lại danh sách thiết bị được phép cho một Viewer.
        devices = DeviceModel.get_all_hardware_devices()
        granted = UserModel.get_user_device_permissions(username)
        self.page.populate_device_permissions(devices, granted)

    def load_user_table(self):
        # Nạp danh sách người dùng và reset trạng thái form quyền.
        self.page.set_zone_options(ZoneModel.get_all_zones())
        self.page.populate_users(UserModel.get_all_users())
        self.page.table.clearSelection()
        self.page.set_selected_user(None, "Admin", None)
        self._selected_username = None
        self.page.permission_table.setRowCount(0)

    def sync_form_from_selection(self):
        # Đồng bộ form chi tiết theo dòng đang được chọn trong bảng.
        row = self.page.table.currentRow()
        if row < 0:
            return

        username_item = self.page.table.item(row, 0)
        role_item = self.page.table.item(row, 1)
        zone_id_item = self.page.table.item(row, 2)

        if not username_item or not role_item:
            return

        username = username_item.text()
        role_name = role_item.text()
        zone_id = int(zone_id_item.text()) if zone_id_item and zone_id_item.text() else None

        self._selected_username = username
        self.page.set_selected_user(username, role_name, zone_id)

        if role_name == "Viewer":
            self._reload_permission_grid(username)
        else:
            self.page.permission_table.setRowCount(0)

    def reload_selected_permissions(self):
        # Tải lại danh sách thiết bị được cấp quyền cho Viewer đang chọn.
        viewer_context = self._require_viewer_selected("Chức năng này chỉ áp dụng cho Viewer.")
        if not viewer_context:
            return

        self._reload_permission_grid(self._selected_username)

    def save_device_permissions(self):
        # Lưu danh sách thiết bị được phép điều khiển cho Viewer.
        viewer_context = self._require_viewer_selected("Chỉ Viewer mới được gán quyền điều khiển từng device.")
        if not viewer_context:
            return

        selected_devices = self.page.get_selected_permission_devices()
        success, message = UserModel.set_user_device_permissions(self._selected_username, selected_devices)
        if success:
            QMessageBox.information(self.view, "Thành công", message)
            self.load_user_table()
        else:
            QMessageBox.critical(self.view, "Lỗi", message)

    def save_changes(self):
        # Cập nhật vai trò, zone và hạn mức điều khiển cho tài khoản đã chọn.
        if not self._selected_username:
            QMessageBox.warning(self.view, "Thông báo", "Vui lòng chọn một tài khoản cần cập nhật.")
            return

        details = UserModel.get_user_role_details(self._selected_username)
        if not details:
            QMessageBox.warning(self.view, "Thông báo", "Không thể tải thông tin tài khoản.")
            return

        current_role_name, _, _ = details
        role_name = self.page.cb_role.currentData()
        zone_id = self.page.cb_zone.currentData()
        controlled_esp_limit = self.page.spin_esp_limit.value() if role_name == "Viewer" else None

        if role_name == "Manager" and zone_id is None:
            QMessageBox.warning(self.view, "Thiếu zone", "Khi gán Manager, bạn phải chọn zone quản lý cụ thể.")
            return

        success, message = UserModel.update_user_role(self._selected_username, role_name, zone_id, controlled_esp_limit)
        if success:
            if role_name == "Viewer":
                selected_devices = self.page.get_selected_permission_devices()
                perm_success, perm_message = UserModel.set_user_device_permissions(self._selected_username, selected_devices)
                if not perm_success:
                    QMessageBox.warning(self.view, "Cảnh báo quyền thiết bị", perm_message)
            else:
                UserModel.clear_user_device_permissions(self._selected_username)
            QMessageBox.information(self.view, "Thành công", message)
            self.load_user_table()
        else:
            QMessageBox.critical(self.view, "Lỗi", message)