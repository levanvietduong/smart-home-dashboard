# views/login_view.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from views.app_icon import create_app_icon

class LoginView(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        # 1. Cấu hình tổng thể cửa sổ
        self.setWindowTitle("HUST SmartHome - Đăng nhập")
        self.setWindowIcon(create_app_icon())
        self.setFixedSize(380, 250)
        
        # Sử dụng Vertical Layout để xếp các thành phần từ trên xuống dưới
        layout = QVBoxLayout()
        layout.setSpacing(15)  # Khoảng cách giữa các widget
        layout.setContentsMargins(25, 20, 25, 20)  # Căn lề lề trái, trên, phải, dưới

        # 2. Tiêu đề ứng dụng
        lbl_title = QLabel("HỆ THỐNG GIÁM SÁT IOT")
        lbl_title.setFont(QFont("Arial", 16, QFont.Bold))
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(lbl_title)

        # 3. Ô nhập Tên tài khoản (Public attribute để Controller có thể đọc giá trị)
        self.txt_username = QLineEdit()
        self.txt_username.setPlaceholderText("Tên đăng nhập (admin, manager1, viewer1)")
        self.txt_username.setFont(QFont("Arial", 10))
        self.txt_username.setStyleSheet("padding: 6px; border: 1px solid #bdc3c7; border-radius: 4px;")
        layout.addWidget(self.txt_username)

        # 4. Ô nhập Mật khẩu (Chế độ Password ẩn ký tự)
        self.txt_password = QLineEdit()
        self.txt_password.setEchoMode(QLineEdit.Password)
        self.txt_password.setPlaceholderText("Mật khẩu (admin123, manager123, viewer123)")
        self.txt_password.setFont(QFont("Arial", 10))
        self.txt_password.setStyleSheet("padding: 6px; border: 1px solid #bdc3c7; border-radius: 4px;")
        layout.addWidget(self.txt_password)

        # 5. Cụm nút Đăng nhập / Đăng ký
        button_row = QHBoxLayout()

        self.btn_login = QPushButton("Đăng Nhập")
        self.btn_login.setFont(QFont("Arial", 11, QFont.Bold))
        self.btn_login.setCursor(Qt.PointingHandCursor)
        self.btn_login.setStyleSheet("""
            QPushButton {
                background-color: #2980b9;
                color: white;
                padding: 8px;
                border-radius: 4px;
                border: none;
            }
            QPushButton:hover {
                background-color: #3498db;
            }
            QPushButton:pressed {
                background-color: #2171a3;
            }
        """)

        self.btn_register = QPushButton("Đăng Ký")
        self.btn_register.setFont(QFont("Arial", 11, QFont.Bold))
        self.btn_register.setCursor(Qt.PointingHandCursor)
        self.btn_register.setStyleSheet("""
            QPushButton {
                background-color: #8e44ad;
                color: white;
                padding: 8px;
                border-radius: 4px;
                border: none;
            }
            QPushButton:hover {
                background-color: #9b59b6;
            }
            QPushButton:pressed {
                background-color: #7d3c98;
            }
        """)

        button_row.addWidget(self.btn_login)
        button_row.addWidget(self.btn_register)
        layout.addLayout(button_row)

        self.setLayout(layout)