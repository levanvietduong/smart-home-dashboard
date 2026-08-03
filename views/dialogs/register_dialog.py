from PyQt5.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QDialogButtonBox, QMessageBox


class RegisterDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Đăng ký tài khoản mới")
        self.setMinimumWidth(380)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        self.txt_username = QLineEdit()
        self.txt_username.setPlaceholderText("Tên đăng nhập")

        self.txt_password = QLineEdit()
        self.txt_password.setEchoMode(QLineEdit.Password)
        self.txt_password.setPlaceholderText("Mật khẩu")

        self.txt_confirm = QLineEdit()
        self.txt_confirm.setEchoMode(QLineEdit.Password)
        self.txt_confirm.setPlaceholderText("Xác nhận mật khẩu")

        form_layout.addRow("Tên đăng nhập:", self.txt_username)
        form_layout.addRow("Mật khẩu:", self.txt_password)
        form_layout.addRow("Xác nhận mật khẩu:", self.txt_confirm)
        layout.addLayout(form_layout)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.validate_and_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def validate_and_accept(self):
        username = self.txt_username.text().strip()
        password = self.txt_password.text().strip()
        confirm = self.txt_confirm.text().strip()

        if not username or not password or not confirm:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ thông tin đăng ký.")
            return

        if password != confirm:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu xác nhận không khớp.")
            return

        if len(password) < 6:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu phải có ít nhất 6 ký tự.")
            return

        self.accept()

    def get_form_data(self):
        return {
            "username": self.txt_username.text().strip(),
            "password": self.txt_password.text().strip(),
        }