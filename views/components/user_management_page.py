from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QGroupBox, QFormLayout, QComboBox, QFrame,
    QSpinBox, QTableWidgetSelectionRange
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class UserManagementPageWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        header_layout = QHBoxLayout()
        lbl_title = QLabel("🛡️ QUẢN TRỊ NGƯỜI DÙNG & PHÂN QUYỀN")
        lbl_title.setFont(QFont("Arial", 13, QFont.Bold))
        lbl_title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(lbl_title)
        header_layout.addStretch()

        self.btn_refresh = QPushButton("🔄 Làm mới")
        self.btn_refresh.setStyleSheet("background-color: #3498db; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        header_layout.addWidget(self.btn_refresh)
        layout.addLayout(header_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Tên đăng nhập", "Vai trò", "Zone ID", "Khu vực", "Số ESP được cấp"])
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
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        layout.addWidget(self.table)

        group = QGroupBox("Cập nhật quyền tài khoản")
        form_layout = QFormLayout(group)
        form_layout.setVerticalSpacing(10)

        self.lbl_selected_user = QLabel("Chưa chọn tài khoản")
        self.lbl_selected_user.setStyleSheet("font-weight: bold; color: #2c3e50;")
        form_layout.addRow("Tài khoản đang chọn:", self.lbl_selected_user)

        self.cb_role = QComboBox()
        self.cb_role.addItem("Admin", "Admin")
        self.cb_role.addItem("Manager", "Manager")
        self.cb_role.addItem("Viewer", "Viewer")

        self.cb_zone = QComboBox()
        self.cb_zone.addItem("-- Không áp dụng --", None)

        self.lbl_zone_hint = QLabel("Zone chỉ bắt buộc khi gán vai trò Manager.")
        self.lbl_zone_hint.setStyleSheet("color: #7f8c8d; font-size: 11px;")

        self.zone_row_frame = QFrame()
        self.zone_row_layout = QHBoxLayout(self.zone_row_frame)
        self.zone_row_layout.setContentsMargins(0, 0, 0, 0)
        self.zone_row_layout.addWidget(self.cb_zone)

        form_layout.addRow("Vai trò mới:", self.cb_role)
        form_layout.addRow("Zone quản lý:", self.zone_row_frame)
        form_layout.addRow("Ghi chú:", self.lbl_zone_hint)

        action_frame = QFrame()
        action_layout = QHBoxLayout(action_frame)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.addStretch()
        self.btn_save = QPushButton("💾 Lưu thay đổi")
        self.btn_save.setStyleSheet("background-color: #27ae60; color: white; padding: 7px 14px; border-radius: 4px; font-weight: bold;")
        action_layout.addWidget(self.btn_save)
        form_layout.addRow("", action_frame)

        layout.addWidget(group)

        permission_group = QGroupBox("Cấp quyền điều khiển ESP cho Viewer")
        permission_layout = QVBoxLayout(permission_group)

        permission_header = QHBoxLayout()
        self.lbl_permission_user = QLabel("Chưa chọn Viewer")
        self.lbl_permission_user.setStyleSheet("font-weight: bold; color: #2c3e50;")
        permission_header.addWidget(self.lbl_permission_user)
        permission_header.addStretch()
        self.btn_reload_permissions = QPushButton("🔄 Tải quyền")
        self.btn_reload_permissions.setStyleSheet("background-color: #3498db; color: white; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        permission_header.addWidget(self.btn_reload_permissions)
        permission_layout.addLayout(permission_header)

        self.permission_table = QTableWidget()
        self.permission_table.setColumnCount(4)
        self.permission_table.setHorizontalHeaderLabels(["Chọn", "Device ID", "Khu vực", "Ghi chú"])
        self.permission_table.setSelectionMode(self.permission_table.NoSelection)
        self.permission_table.setEditTriggers(self.permission_table.NoEditTriggers)
        self.permission_table.setAlternatingRowColors(True)
        self.permission_table.setStyleSheet("""
            QTableWidget { background-color: white; border: 1px solid #dcdde1; gridline-color: #f1f2f6; }
            QHeaderView::section { background-color: #34495e; color: white; padding: 8px; font-weight: bold; border: none; }
            QTableWidget::item { padding: 8px; color: #2c3e50; }
        """)
        perm_header = self.permission_table.horizontalHeader()
        perm_header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        perm_header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        perm_header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        perm_header.setSectionResizeMode(3, QHeaderView.Stretch)
        permission_layout.addWidget(self.permission_table)

        self.btn_save_permissions = QPushButton("💾 Lưu quyền ESP cho Viewer")
        self.btn_save_permissions.setStyleSheet("background-color: #e67e22; color: white; padding: 7px 14px; border-radius: 4px; font-weight: bold;")
        permission_layout.addWidget(self.btn_save_permissions)
        layout.addWidget(permission_group)
        self.lbl_selected_username = None
        self.current_permission_username = None
        self.cb_role.currentTextChanged.connect(self._toggle_zone_visibility)
        self._toggle_zone_visibility(self.cb_role.currentText())

    def set_zone_options(self, zones):
        current_data = self.cb_zone.currentData()
        self.cb_zone.blockSignals(True)
        self.cb_zone.clear()
        self.cb_zone.addItem("-- Chọn zone --", None)
        for zone_id, zone_name in zones:
            self.cb_zone.addItem(f"{zone_name} (#{zone_id})", zone_id)
        if current_data is not None:
            index = self.cb_zone.findData(current_data)
            if index >= 0:
                self.cb_zone.setCurrentIndex(index)
        self.cb_zone.blockSignals(False)

    def populate_users(self, users):
        self.table.setRowCount(0)
        for row_index, user in enumerate(users):
            username, role_name, assigned_zone_id, zone_name, controlled_esp_limit, device_permission_count = user
            self.table.insertRow(row_index)

            item_username = QTableWidgetItem(username)
            item_role = QTableWidgetItem(role_name)
            item_zone_id = QTableWidgetItem("" if assigned_zone_id is None else str(assigned_zone_id))
            item_zone_name = QTableWidgetItem(zone_name or "--")
            item_limit = QTableWidgetItem(
                str(device_permission_count) if role_name == "Viewer" else "Tất cả"
            )

            item_username.setTextAlignment(Qt.AlignCenter)
            item_role.setTextAlignment(Qt.AlignCenter)
            item_zone_id.setTextAlignment(Qt.AlignCenter)
            item_zone_name.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            self.table.setItem(row_index, 0, item_username)
            self.table.setItem(row_index, 1, item_role)
            self.table.setItem(row_index, 2, item_zone_id)
            self.table.setItem(row_index, 3, item_zone_name)
            self.table.setItem(row_index, 4, item_limit)

    def set_selected_user(self, username, role_name, zone_id):
        self.lbl_selected_username = username
        self.lbl_selected_user.setText(username or "Chưa chọn tài khoản")
        self.current_permission_username = username if role_name == "Viewer" else None
        role_index = self.cb_role.findData(role_name)
        if role_index >= 0:
            self.cb_role.blockSignals(True)
            self.cb_role.setCurrentIndex(role_index)
            self.cb_role.blockSignals(False)
        self._toggle_zone_visibility(role_name)
        if zone_id is not None:
            zone_index = self.cb_zone.findData(zone_id)
            if zone_index >= 0:
                self.cb_zone.setCurrentIndex(zone_index)

        if role_name == "Viewer" and username:
            self.permission_table.setVisible(True)
            self.btn_reload_permissions.setVisible(True)
            self.btn_save_permissions.setVisible(True)
            self.lbl_permission_user.setText(f"Viewer đang chỉnh: {username}")
        else:
            self.permission_table.setVisible(False)
            self.btn_reload_permissions.setVisible(False)
            self.btn_save_permissions.setVisible(False)
            self.lbl_permission_user.setText("Chỉ áp dụng cho Viewer")

    def get_selected_username(self):
        return self.lbl_selected_username

    def _toggle_zone_visibility(self, role_name):
        visible = role_name == "Manager"
        self.zone_row_frame.setVisible(visible)
        self.lbl_zone_hint.setVisible(visible)

    def populate_device_permissions(self, devices, granted_device_ids):
        self.permission_table.setRowCount(0)
        granted_device_ids = set(granted_device_ids or [])

        for row_index, device in enumerate(devices):
            device_id, zone_id = device
            self.permission_table.insertRow(row_index)

            check_item = QTableWidgetItem()
            check_item.setFlags(check_item.flags() | Qt.ItemIsUserCheckable)
            check_item.setCheckState(Qt.Checked if device_id in granted_device_ids else Qt.Unchecked)

            item_device = QTableWidgetItem(device_id)
            item_zone = QTableWidgetItem(str(zone_id))
            item_note = QTableWidgetItem("ESP thật có thể cấp quyền cho Viewer")

            item_device.setTextAlignment(Qt.AlignCenter)
            item_zone.setTextAlignment(Qt.AlignCenter)
            item_note.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            self.permission_table.setItem(row_index, 0, check_item)
            self.permission_table.setItem(row_index, 1, item_device)
            self.permission_table.setItem(row_index, 2, item_zone)
            self.permission_table.setItem(row_index, 3, item_note)

    def get_selected_permission_devices(self):
        selected = []
        for row in range(self.permission_table.rowCount()):
            check_item = self.permission_table.item(row, 0)
            device_item = self.permission_table.item(row, 1)
            if check_item and device_item and check_item.checkState() == Qt.Checked:
                selected.append(device_item.text())
        return selected