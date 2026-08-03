# controllers/zone_controller.py
from models.zone_model import ZoneModel
from models.device_model import DeviceModel
from PyQt5.QtWidgets import QMessageBox, QInputDialog

class ZoneController:
    def __init__(self, view, role_name):
        # view: thực thể của DashboardView hoặc màn hình chính chứa page_zones.
        # role_name: phân quyền của tài khoản (Admin, Manager, Viewer).
        # Khởi tạo controller quản lý khu vực và gắn các thao tác CRUD theo quyền.
        self.view = view
        self.role_name = role_name
        self.page = self.view.page_zones  # Tham chiếu thẳng tới UI của trang Zone

        # Kết nối sự kiện cốt lõi: Làm mới dữ liệu
        self.page.btn_refresh.clicked.connect(self.load_zone_table_data)

        # Nếu là Admin mới có quyền kết nối các sự kiện CRUD
        if self.role_name == "Admin":
            self.page.btn_add.clicked.connect(self.handle_add_zone)
            self.page.btn_edit.clicked.connect(self.handle_edit_zone)
            self.page.btn_delete.clicked.connect(self.handle_delete_zone)

    def load_zone_table_data(self):
        # Nạp danh sách khu vực kèm số thiết bị để hiển thị lên bảng.
        raw_zones = ZoneModel.get_all_zones()
        
        zone_list_data = []
        for z in raw_zones:
            zone_id, zone_name = z
            
            # Đếm chính xác số thiết bị thực tế trong vùng
            device_count = DeviceModel.get_device_count_by_zone(zone_id)
            
            zone_list_data.append({
                'id': zone_id,
                'name': zone_name,
                'device_count': device_count
            })
            
        self.page.populate_zones(zone_list_data)

    def handle_add_zone(self):
        # Thêm một khu vực mới từ hộp thoại nhập tên.
        name, ok = QInputDialog.getText(self.view, "Thêm khu vực", "Nhập tên khu vực mới:")
        if ok and name.strip():
            if ZoneModel.add_zone(name.strip()):
                QMessageBox.information(self.view, "Thành công", f"Đã thêm khu vực '{name}'!")
                self.load_zone_table_data()
            else:
                QMessageBox.critical(self.view, "Thất bại", "Không thể thêm khu vực mới.")

    def handle_edit_zone(self):
        # Đổi tên khu vực đang được chọn trong bảng.
        table = self.page.table
        current_row = table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self.view, "Thông báo", "Vui lòng chọn một khu vực để sửa!")
            return
            
        zone_id = int(table.item(current_row, 0).text())
        old_name = table.item(current_row, 1).text()
        
        new_name, ok = QInputDialog.getText(self.view, "Sửa tên khu vực", f"Chỉnh sửa tên cho [{old_name}]:", text=old_name)
        if ok and new_name.strip() and new_name.strip() != old_name:
            if ZoneModel.update_zone(zone_id, new_name.strip()):
                QMessageBox.information(self.view, "Thành công", "Cập nhật tên khu vực thành công!")
                self.load_zone_table_data()
            else:
                QMessageBox.critical(self.view, "Thất bại", "Không thể cập nhật tên khu vực.")

    def handle_delete_zone(self):
        # Xóa khu vực đang chọn và cảnh báo số thiết bị sẽ bị xóa theo cascade.
        table = self.page.table
        current_row = table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self.view, "Thông báo", "Vui lòng chọn một khu vực để xóa!")
            return
            
        zone_id = int(table.item(current_row, 0).text())
        zone_name = table.item(current_row, 1).text()
        device_count = table.item(current_row, 2).text()
        
        confirm = QMessageBox.warning(
            self.view,
            "CẢNH BÁO NGUY HIỂM",
            f"Bạn có chắc chắn muốn xóa hẳn '{zone_name}' không?\n\n"
            f"🚨 HÀNH ĐỘNG NÀY SẼ XÓA SẠCH {device_count} THIẾT BỊ THUỘC KHU VỰC NÀY!",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            if ZoneModel.delete_zone(zone_id):
                QMessageBox.information(self.view, "Thành công", f"Đã xóa khu vực {zone_name}.");
                self.load_zone_table_data()
            else:
                QMessageBox.critical(self.view, "Thất bại", "Không thể xóa khu vực này.")