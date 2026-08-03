# main.py

import sys
import os

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt

from controllers.login_controller import LoginController
from views.app_icon import create_app_icon


def main():
    # 1. Kiểm tra file database
    if not os.path.exists("smarthome.db"):
        error_app = QApplication(sys.argv)

        QMessageBox.critical(
            None,
            "Thiếu Cơ Sở Dữ Liệu",
            "Không tìm thấy file 'smarthome.db' ở thư mục gốc!\n\n"
            "Vui lòng chạy file 'init_db.py' trước."
        )

        sys.exit(1)

    # 2. Khởi tạo ứng dụng PyQt5
    try:
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    except AttributeError:
        pass

    try:
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    except AttributeError:
        pass

    app = QApplication(sys.argv)
    app.setWindowIcon(create_app_icon())

    # 3. Khởi tạo Login Controller
    login_ctrl = LoginController()

    # 4. Hiển thị giao diện đăng nhập
    login_ctrl.show_view()

    # 5. Chạy vòng lặp sự kiện
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()