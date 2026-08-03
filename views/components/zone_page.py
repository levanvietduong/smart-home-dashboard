# views/components/zone_page.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QHeaderView
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class ZonePageWidget(QWidget):
    def __init__(self, role_name="Viewer", parent=None):
        super().__init__(parent)
        self.role_name = role_name  # 2. Lưu lại để sử dụng
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        # Thanh tiêu đề trang
        header_layout = QHBoxLayout()
        lbl_title = QLabel("🏢 QUẢN LÝ DANH SÁCH KHU VỰC / CHI NHÁNH")
        lbl_title.setFont(QFont("Arial", 13, QFont.Bold))
        lbl_title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(lbl_title)
        header_layout.addStretch()
        
        # --- CÁC NÚT BẤM CRUD ---
        self.btn_refresh = QPushButton("🔄 Làm mới dữ liệu")
        self.btn_refresh.setStyleSheet("background-color: #3498db; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        
        self.btn_add = QPushButton("➕ Thêm Vùng")
        self.btn_add.setStyleSheet("background-color: #2ecc71; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        
        self.btn_edit = QPushButton("✏️ Sửa Tên")
        self.btn_edit.setStyleSheet("background-color: #f39c12; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        
        self.btn_delete = QPushButton("❌ Xóa Vùng")
        self.btn_delete.setStyleSheet("background-color: #e74c3c; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")

        header_layout.addWidget(self.btn_refresh)
        header_layout.addWidget(self.btn_add)
        header_layout.addWidget(self.btn_edit)
        header_layout.addWidget(self.btn_delete)
        
        # --- PHÂN QUYỀN ---
        # Kiểm tra self.role_name đã được lưu ở __init__
        if self.role_name != "Admin":
            self.btn_add.setVisible(False)
            self.btn_edit.setVisible(False)
            self.btn_delete.setVisible(False)
        
        layout.addLayout(header_layout)

        # Bảng hiển thị
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Mã Khu Vực", "Tên Khu Vực / Chi Nhánh", "Số Lượng Nút Mạng", "Trạng Thái"])
        
        # Cấu hình giao diện bảng
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget { background-color: white; border: 1px solid #dcdde1; gridline-color: #f1f2f6; }
            QHeaderView::section { background-color: #2c3e50; color: white; padding: 6px; font-weight: bold; border: none; }
            QTableWidget::item { padding: 10px; color: #2c3e50; }
        """)
        
        # Tự động co giãn kích thước các cột
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        
        layout.addWidget(self.table)

    def populate_zones(self, zone_list_data):
        """Hàm đổ dữ liệu từ Controller vào bảng"""
        self.table.setRowCount(0)
        for idx, zone in enumerate(zone_list_data):
            self.table.insertRow(idx)
            
            # Cài đặt dữ liệu từng ô
            item_id = QTableWidgetItem(str(zone['id']))
            item_name = QTableWidgetItem(zone['name'])
            item_count = QTableWidgetItem(f"{zone['device_count']} thiết bị")
            item_status = QTableWidgetItem("🟢 Đang kết nối")
            
            # Căn giữa các cột số liệu/trạng thái
            item_id.setTextAlignment(Qt.AlignCenter)
            item_count.setTextAlignment(Qt.AlignCenter)
            item_status.setTextAlignment(Qt.AlignCenter)
            
            self.table.setItem(idx, 0, item_id)
            self.table.setItem(idx, 1, item_name)
            self.table.setItem(idx, 2, item_count)
            self.table.setItem(idx, 3, item_status)