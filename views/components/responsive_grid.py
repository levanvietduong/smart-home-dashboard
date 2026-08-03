# views/components/responsive_grid.py
from PyQt5.QtWidgets import QWidget, QGridLayout
from PyQt5.QtCore import Qt

class ResponsiveGridContainer(QWidget):
    """Container tự động tính toán và xếp lại các Widget con khi màn hình thay đổi kích thước"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.grid_layout = QGridLayout(self)
        self.grid_layout.setSpacing(10)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.widgets = [] # Danh sách lưu trữ các ô thiết bị

    def add_widget(self, widget):
        """Hàm dùng để đẩy thiết bị vào danh sách quản lý"""
        self.widgets.append(widget)
        self.grid_layout.addWidget(widget) # Thêm tạm vào layout

    def clear_widgets(self):
        """Xóa toàn bộ widget cũ khỏi container và reset trạng thái."""
        for widget in self.widgets:
            self.grid_layout.removeWidget(widget)
            widget.setParent(None)
        self.widgets = []

    def resizeEvent(self, event):
        """Bắt sự kiện khi người dùng kéo thả thay đổi kích thước cửa sổ"""
        super().resizeEvent(event)
        self.rearrange()

    def rearrange(self):
        # Lọc ra danh sách các widget ĐANG HIỂN THỊ (không bị ẩn)
        visible_widgets = [w for w in self.widgets if w.isVisible()]
        
        if not visible_widgets: 
            return
        
        # Tính toán dựa trên các ô đang hiển thị
        widget_width = visible_widgets[0].width() + self.grid_layout.spacing()
        available_width = self.width()
        columns = max(1, available_width // widget_width)
        
        # Gỡ sạch các widget cũ ra khỏi lưới
        for i in reversed(range(self.grid_layout.count())):
            item = self.grid_layout.itemAt(i)
            if item.widget():
                self.grid_layout.removeWidget(item.widget())
        
        # Chỉ xếp những ô đang hiển thị vào tọa độ mới
        for idx, widget in enumerate(visible_widgets):
            row = idx // columns
            col = idx % columns
            self.grid_layout.addWidget(widget, row, col)