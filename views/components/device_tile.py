# views/components/device_tile.py
from PyQt5.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

class DeviceTileWidget(QFrame):
    clicked = pyqtSignal(str, int)

    def __init__(self, device_id, is_virtual):
        super().__init__()
        self.device_id = device_id
        self.is_virtual = is_virtual
        self.initUI()
        
    def initUI(self):
        self.setFixedSize(110, 100)
        self.setFrameShape(QFrame.StyledPanel)
        self.setCursor(Qt.PointingHandCursor)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(4)
        
        self.lbl_id = QLabel(self.device_id)
        self.lbl_id.setAlignment(Qt.AlignCenter)
        self.lbl_id.setFont(QFont("Arial", 9, QFont.Bold))
        
        self.lbl_type = QLabel("HARDWARE" if self.is_virtual == 0 else "VIRTUAL")
        self.lbl_type.setAlignment(Qt.AlignCenter)
        self.lbl_type.setFont(QFont("Arial", 8))
        self.lbl_type.setStyleSheet("color: #7f8c8d;" if self.is_virtual == 1 else "color: #2980b9; font-weight: bold;")
        
        self.lbl_data = QLabel("--°C | -- ppm")
        self.lbl_data.setAlignment(Qt.AlignCenter)
        self.lbl_data.setFont(QFont("Arial", 8))
        
        layout.addWidget(self.lbl_id)
        layout.addWidget(self.lbl_type)
        layout.addWidget(self.lbl_data)
        
        self.set_normal_state()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.device_id, self.is_virtual)

    def set_normal_state(self):
        if self.is_virtual == 0:
            self.setStyleSheet("DeviceTileWidget { background-color: #e8f4f8; border: 2px solid #3498db; border-radius: 6px; color: #2c3e50; }")
        else:
            self.setStyleSheet("DeviceTileWidget { background-color: #f8f9fa; border: 1px solid #dcdde1; border-radius: 6px; color: #2c3e50; }")

    def set_alert_state(self, temp, gas):
        self.lbl_data.setText(f"{temp}°C | {gas}ppm")
        self.setStyleSheet("""
            DeviceTileWidget { background-color: #ff7675; border: 2px solid #d63031; border-radius: 6px; color: white; }
            QLabel { color: white; }
        """)

    def update_data(self, temp, gas):
        self.lbl_data.setText(f"{temp}°C | {gas}ppm")
        self.set_normal_state()