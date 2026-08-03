# views/dashboard_view.py
from PyQt5.QtWidgets import (QMainWindow, QWidget, QLabel, QPushButton, 
                             QVBoxLayout, QHBoxLayout, QScrollArea, QGridLayout, QStackedWidget, QLineEdit)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from views.app_icon import create_app_icon
from views.components.responsive_grid import ResponsiveGridContainer
from views.components.zone_page import ZonePageWidget
from views.components.device_page import DevicePageWidget
from views.components.actuator_control_page import ActuatorControlPageWidget
from views.components.user_management_page import UserManagementPageWidget
from views.components.settings_page import SettingsPageWidget

class DashboardView(QMainWindow):
    def __init__(self, username, role_name, assigned_zone_id):
        super().__init__()
        self.username = username
        self.role_name = role_name
        self.assigned_zone_id = assigned_zone_id
        self.initUI()

    def initUI(self):
        self.setWindowTitle("HUST SmartHome System - Điều Hành Trung Tâm")
        self.setWindowIcon(create_app_icon())
        self.resize(1024, 680)
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        root_layout = QHBoxLayout(main_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # 1. SIDEBAR
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet("background-color: #2c3e50; color: white;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)

        lbl_logo = QLabel("HUST SMARTHOME")
        lbl_logo.setFont(QFont("Arial", 12, QFont.Bold))
        lbl_logo.setAlignment(Qt.AlignCenter)
        lbl_logo.setStyleSheet("color: #ecf0f1; margin-bottom: 20px;")
        sidebar_layout.addWidget(lbl_logo)

        self.btn_menu_overview = QPushButton("📊 Tổng Quan Hệ Thống")
        self.btn_menu_devices = QPushButton("📱 Quản Lý Thiết bị")
        self.btn_menu_actuators = QPushButton("🎛️ Điều Khiển Ngoại Vi")

        menu_buttons = [self.btn_menu_overview, self.btn_menu_devices, self.btn_menu_actuators]
        if self.role_name == "Admin":
            self.btn_menu_zones = QPushButton("🏢 Quản Lý Khu Vực")
            self.btn_menu_users = QPushButton("🛡️ Quản Trị Người Dùng")
            self.btn_menu_settings = QPushButton("⚙️ Cấu Hình Hệ Thống")
            menu_buttons.extend([self.btn_menu_zones, self.btn_menu_users, self.btn_menu_settings])
        else:
            self.btn_menu_zones = None
            self.btn_menu_users = None
            self.btn_menu_settings = None
        for btn in menu_buttons:
            btn.setFont(QFont("Arial", 10))
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton { text-align: left; padding: 10px; border: none; border-radius: 4px; color: #b8c7ce; }
                QPushButton:checked { background-color: #34495e; color: white; font-weight: bold; }
                QPushButton:hover { background-color: #34495e; color: white; }
            """)
            sidebar_layout.addWidget(btn)
            
        self.btn_menu_overview.setChecked(True)
        sidebar_layout.addStretch()
        
        lbl_user = QLabel(f"Tài khoản:<br><b>{self.username}</b><br>({self.role_name})")
        lbl_user.setFont(QFont("Arial", 9))
        lbl_user.setStyleSheet("color: #bdc3c7; border-top: 1px solid #34495e; padding-top: 10px;")
        sidebar_layout.addWidget(lbl_user)

        lbl_role_hint = QLabel(
            "Vai trò: Admin toàn quyền" if self.role_name == "Admin"
            else "Vai trò: Quản lý khu vực" if self.role_name == "Manager"
            else "Vai trò: Người dùng xem"
        )
        lbl_role_hint.setFont(QFont("Arial", 8))
        lbl_role_hint.setStyleSheet("color: #95a5a6; margin-top: 6px;")
        sidebar_layout.addWidget(lbl_role_hint)

        self.btn_logout = QPushButton("🚪 Đăng Xuất")
        self.btn_logout.setFont(QFont("Arial", 10, QFont.Bold))
        self.btn_logout.setCursor(Qt.PointingHandCursor)
        self.btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #c0392b;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 4px;
                margin-top: 12px;
            }
            QPushButton:hover {
                background-color: #e74c3c;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
        """)
        sidebar_layout.addWidget(self.btn_logout)
        root_layout.addWidget(sidebar)

        # 2. STACKED WIDGET
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("background-color: #f5f6fa;")
        
        # Trang Tổng quan
        self.page_overview = QWidget()
        overview_layout = QVBoxLayout(self.page_overview)
        overview_layout.setContentsMargins(15, 15, 15, 15)
        
        top_bar = QHBoxLayout()
        self.lbl_scope = QLabel("Phạm vi giám sát: Toàn hệ thống")
        self.lbl_scope.setFont(QFont("Arial", 11, QFont.Bold))
        top_bar.addWidget(self.lbl_scope)
        
        top_bar.addStretch() # Đẩy thanh tìm kiếm về phía bên phải
        
        # Tạo thanh tìm kiếm nhanh
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("🔍 Nhập mã ID thiết bị để tìm nhanh...")
        self.txt_search.setFixedWidth(280)
        self.txt_search.setStyleSheet("""
            QLineEdit {
                padding: 6px 10px;
                border: 1px solid #dcdde1;
                border-radius: 15px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
            }
        """)
        top_bar.addWidget(self.txt_search)
        
        overview_layout.addLayout(top_bar)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        # Tắt thanh cuộn ngang để ép các thiết bị tràn xuống hàng dưới
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff) 
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        # Thay thế QWidget thường bằng ResponsiveGridContainer của chúng ta
        self.grid_container = ResponsiveGridContainer()
        
        scroll_area.setWidget(self.grid_container)
        overview_layout.addWidget(scroll_area)

        self.stacked_widget.addWidget(self.page_overview)

        # 2. Trang Quản lý Thiết bị
        self.page_devices = DevicePageWidget(self.role_name, self)
        self.stacked_widget.addWidget(self.page_devices)

        # 3. Trang Điều Khiển Ngoại Vi
        self.page_actuators = ActuatorControlPageWidget(self.role_name, self)
        self.stacked_widget.addWidget(self.page_actuators)

        # 4. Trang Quản lý Khu vực
        self.page_zones = ZonePageWidget(self.role_name, self)
        self.stacked_widget.addWidget(self.page_zones)

        # 5. Trang Quản trị Người dùng
        self.page_users = UserManagementPageWidget(self)
        self.page_users.setVisible(self.role_name == "Admin")
        self.stacked_widget.addWidget(self.page_users)

        # 6. Trang Cấu hình hệ thống
        self.page_settings = SettingsPageWidget()
        self.stacked_widget.addWidget(self.page_settings)

        root_layout.addWidget(self.stacked_widget)