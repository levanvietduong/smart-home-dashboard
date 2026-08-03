# dialogs/device_editor_dialog.py
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, 
                             QLineEdit, QComboBox, QDialogButtonBox, QCheckBox, QMessageBox)
from PyQt5.QtCore import Qt

class DeviceEditorDialog(QDialog):
    def __init__(self, zone_list, device_data=None, parent=None):
        """
        zone_list: Danh sách tuple [(zone_id, zone_name), ...]
        device_data: Dictionary chứa thông tin thiết bị nếu đang ở chế độ Sửa. Nếu là None -> Thêm mới.
        """
        super().__init__(parent)
        self.zone_list = zone_list
        self.device_data = device_data
        self.is_edit_mode = device_data is not None
        
        title = "Chỉnh sửa Thiết bị" if self.is_edit_mode else "Đăng ký Thiết bị Mới"
        self.setWindowTitle(title)
        self.setMinimumWidth(400)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        # 1. Mã ID Thiết bị
        self.txt_device_id = QLineEdit()
        self.txt_device_id.setPlaceholderText("VD: device_001")
        if self.is_edit_mode:
            # Không cho phép sửa ID gốc nếu bạn muốn dùng nó làm khóa chính cố định
            # Tuy nhiên theo hàm update_device_info của bạn, ta cho phép đổi ID
            self.txt_device_id.setText(self.device_data.get("device_id", ""))

        # 2. Địa chỉ MAC
        self.txt_mac = QLineEdit()
        self.txt_mac.setPlaceholderText("VD: A1:B2:C3:D4:E5:F6")

        # 3. Khu vực
        self.cb_zone = QComboBox()
        for zone_id, zone_name in self.zone_list:
            # Lưu zone_id ẩn ở dưới mỗi lựa chọn
            self.cb_zone.addItem(zone_name, zone_id)

        # 4. Trạng thái mô phỏng (Virtual)
        self.chk_virtual = QCheckBox("Đây là thiết bị mô phỏng (Virtual)")
        self.chk_virtual.setChecked(False)  # Mặc định là thiết bị thật (ESP32 thực)

        # 5. Ngưỡng cảnh báo
        self.txt_threshold_temp = QLineEdit("35.0")
        self.txt_threshold_temp.setPlaceholderText("Ngưỡng nhiệt độ (°C)")
        self.txt_threshold_humidity = QLineEdit("80.0")
        self.txt_threshold_humidity.setPlaceholderText("Ngưỡng độ ẩm (%)")
        self.txt_threshold_gas = QLineEdit("2000")
        self.txt_threshold_gas.setPlaceholderText("Ngưỡng khí gas (ppm)")

        # Đưa vào Form Layout
        form_layout.addRow("Mã thiết bị (ID):", self.txt_device_id)
        form_layout.addRow("Địa chỉ MAC:", self.txt_mac)
        form_layout.addRow("Thuộc khu vực:", self.cb_zone)
        form_layout.addRow("", self.chk_virtual)
        form_layout.addRow("Ngưỡng nhiệt (°C):", self.txt_threshold_temp)
        form_layout.addRow("Ngưỡng độ ẩm (%):", self.txt_threshold_humidity)
        form_layout.addRow("Ngưỡng gas (ppm):", self.txt_threshold_gas)

        layout.addLayout(form_layout)

        # --- ĐỔ DỮ LIỆU NẾU LÀ CHẾ ĐỘ SỬA ---
        if self.is_edit_mode:
            self.txt_mac.setText(self.device_data.get("mac_address", ""))
            self.txt_threshold_temp.setText(str(self.device_data.get("threshold_temp", 35.0)))
            self.txt_threshold_humidity.setText(str(self.device_data.get("threshold_humidity", 80.0)))
            self.txt_threshold_gas.setText(str(self.device_data.get("threshold_gas", 2000)))
            
            # Đặt lại Combobox cho đúng khu vực cũ
            target_zone_id = self.device_data.get("zone_id")
            for i in range(self.cb_zone.count()):
                if self.cb_zone.itemData(i) == target_zone_id:
                    self.cb_zone.setCurrentIndex(i)
                    break
            
            # Đặt lại Checkbox
            self.chk_virtual.setChecked(bool(self.device_data.get("is_virtual", 1)))

        # Nút Lưu / Hủy
        self.button_box = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.validate_and_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def validate_and_accept(self):
        """Kiểm tra dữ liệu trước khi đóng form"""
        if not self.txt_device_id.text().strip() or not self.txt_mac.text().strip():
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ Mã ID và Địa chỉ MAC!")
            return

        try:
            float(self.txt_threshold_temp.text().strip() or 35.0)
            float(self.txt_threshold_humidity.text().strip() or 80.0)
            int(self.txt_threshold_gas.text().strip() or 2000)
        except ValueError:
            QMessageBox.warning(self, "Lỗi", "Ngưỡng phải là số hợp lệ. Vui lòng kiểm tra lại.")
            return

        self.accept()

    def get_form_data(self):
        """Trả về dữ liệu để Controller lấy đi lưu"""
        return {
            "device_id": self.txt_device_id.text().strip(),
            "mac_address": self.txt_mac.text().strip(),
            "zone_id": self.cb_zone.currentData(),
            "is_virtual": 1 if self.chk_virtual.isChecked() else 0,
            "threshold_temp": float(self.txt_threshold_temp.text().strip() or 35.0),
            "threshold_humidity": float(self.txt_threshold_humidity.text().strip() or 80.0),
            "threshold_gas": int(self.txt_threshold_gas.text().strip() or 2000)
        }