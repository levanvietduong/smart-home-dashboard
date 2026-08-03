from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class DevicePageWidget(QWidget):
    def __init__(self, role_name="Viewer", parent=None):
        super().__init__(parent)
        self.role_name = role_name
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        header_layout = QHBoxLayout()
        self.lbl_title = QLabel("🔧 QUẢN LÝ THIẾT BỊ")
        if self.role_name == "Manager":
            self.lbl_title.setText("🛠️ QUẢN LÝ THIẾT BỊ THEO KHU VỰC")
        elif self.role_name == "Viewer":
            self.lbl_title.setText("👁️ XEM THÔNG TIN THIẾT BỊ")
        self.lbl_title.setFont(QFont("Arial", 13, QFont.Bold))
        self.lbl_title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(self.lbl_title)
        header_layout.addStretch()

        self.btn_refresh = QPushButton("🔄 Làm mới thiết bị")
        self.btn_refresh.setStyleSheet("background-color: #3498db; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        self.btn_add = QPushButton("➕ Thêm Thiết bị")
        self.btn_add.setStyleSheet("background-color: #2ecc71; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        self.btn_edit = QPushButton("✏️ Sửa Thiết bị")
        self.btn_edit.setStyleSheet("background-color: #f39c12; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        self.btn_delete = QPushButton("❌ Xóa Thiết bị")
        self.btn_delete.setStyleSheet("background-color: #e74c3c; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")

        header_layout.addWidget(self.btn_refresh)
        header_layout.addWidget(self.btn_add)
        header_layout.addWidget(self.btn_edit)
        header_layout.addWidget(self.btn_delete)
        layout.addLayout(header_layout)

        self.btn_add.setVisible(False)
        if self.role_name == "Viewer":
            self.btn_edit.setVisible(False)
            self.btn_delete.setVisible(False)
        else:
            self.btn_edit.setVisible(True)
            self.btn_delete.setVisible(True)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Mã Thiết bị", "Địa chỉ MAC", "Khu vực", "Loại", "Ngưỡng Nhiệt (°C)", "Ngưỡng Độ Ẩm (%)", "Ngưỡng Gas (ppm)"
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        self.table.setEditTriggers(self.table.NoEditTriggers)
        self.table.setStyleSheet("""
            QTableWidget { background-color: white; border: 1px solid #dcdde1; gridline-color: #f1f2f6; }
            QHeaderView::section { background-color: #2c3e50; color: white; padding: 8px; font-weight: bold; border: none; }
            QTableWidget::item { padding: 8px; color: #2c3e50; }
        """)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)

        layout.addWidget(self.table)

    def populate_devices(self, devices, zone_map=None):
        self.table.setRowCount(0)
        zone_map = zone_map or {}

        for row_index, device in enumerate(devices):
            self.table.insertRow(row_index)
            device_id, mac, zone_id, is_virtual, threshold_temp, threshold_humidity, threshold_gas = device

            zone_name = zone_map.get(zone_id, f"Khu vực {zone_id}")
            device_type = "Thiết bị ảo" if is_virtual == 1 else "Thiết bị thật"

            item_id = QTableWidgetItem(device_id)
            item_mac = QTableWidgetItem(mac or "")
            item_zone = QTableWidgetItem(zone_name)
            item_type = QTableWidgetItem(device_type)
            item_temp = QTableWidgetItem(str(threshold_temp))
            item_humidity = QTableWidgetItem(str(threshold_humidity))
            item_gas = QTableWidgetItem(str(threshold_gas))

            item_zone.setTextAlignment(Qt.AlignCenter)
            item_type.setTextAlignment(Qt.AlignCenter)
            item_temp.setTextAlignment(Qt.AlignCenter)
            item_humidity.setTextAlignment(Qt.AlignCenter)
            item_gas.setTextAlignment(Qt.AlignCenter)

            self.table.setItem(row_index, 0, item_id)
            self.table.setItem(row_index, 1, item_mac)
            self.table.setItem(row_index, 2, item_zone)
            self.table.setItem(row_index, 3, item_type)
            self.table.setItem(row_index, 4, item_temp)
            self.table.setItem(row_index, 5, item_humidity)
            self.table.setItem(row_index, 6, item_gas)

    def get_selected_device_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.text() if item else None
