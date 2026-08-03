from PyQt5.QtWidgets import QMessageBox

from models.user_model import UserModel
from views.dialogs.register_dialog import RegisterDialog


class RegisterController:
    def __init__(self, parent=None):
        self.parent = parent
        self.dialog = RegisterDialog(parent)

    def exec_and_register(self):
        if self.dialog.exec_():
            data = self.dialog.get_form_data()
            success, message = UserModel.register_user(data["username"], data["password"], role_name="Viewer")
            if success:
                QMessageBox.information(self.parent, "Đăng ký thành công", message)
                return True
            QMessageBox.critical(self.parent, "Đăng ký thất bại", message)
        return False