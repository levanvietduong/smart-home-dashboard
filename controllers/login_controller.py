# controllers/login_controller.py
from PyQt5.QtWidgets import QMessageBox
from models.user_model import UserModel
from views.login_view import LoginView
from controllers.dashboard_controller import DashboardController
from controllers.register_controller import RegisterController

class LoginController:
    def __init__(self):
        # Khởi tạo màn hình đăng nhập và gắn signal đăng nhập/đăng ký.
        self.view = LoginView()
        self.dashboard_ctrl = None
        
        # Kết nối sự kiện (Signal) Click nút bấm ở bên View với hàm xử lý logic (Slot) ở Controller
        self.view.btn_login.clicked.connect(self.handle_login_event)
        self.view.btn_register.clicked.connect(self.handle_register_event)

    def show_view(self):
        # Hiển thị cửa sổ đăng nhập.
        self.view.show()

    def handle_login_event(self):
        # Xác thực người dùng và mở dashboard nếu thông tin hợp lệ.
        username = self.view.txt_username.text().strip()
        password = self.view.txt_password.text().strip()

        # 1. Kiểm tra nhanh dữ liệu đầu vào (Validation)
        if not username or not password:
            QMessageBox.warning(self.view, "Cảnh báo", "Vui lòng nhập đầy đủ tài khoản và mật khẩu!")
            return

        # 2. Gọi xuống tầng Model để xác thực thông tin từ Database
        user_data = UserModel.authenticate(username, password)

        # 3. Điều hướng dựa trên kết quả trả về từ Model
        if user_data:
            # Đăng nhập thành công -> Khởi tạo bộ điều khiển Dashboard và truyền thông tin user sang
            self.dashboard_ctrl = DashboardController(user_data, on_logout=self.handle_logout_event)
            self.dashboard_ctrl.show_view()
            
            # Đóng (hoặc ẩn) cửa sổ Đăng nhập hiện tại
            self.view.close()
        else:
            # Đăng nhập thất bại -> Thông báo lỗi trực tiếp lên giao diện
            QMessageBox.critical(self.view, "Lỗi đăng nhập", "Tài khoản hoặc mật khẩu không chính xác!")

    def handle_logout_event(self):
        # Khôi phục màn hình đăng nhập sau khi người dùng đăng xuất.
        self.dashboard_ctrl = None
        self.view.txt_password.clear()
        self.view.show()
        self.view.raise_()
        self.view.activateWindow()
        self.view.txt_username.setFocus()

    def handle_register_event(self):
        # Mở hộp thoại đăng ký tài khoản mới.
        register_ctrl = RegisterController(self.view)
        register_ctrl.exec_and_register()