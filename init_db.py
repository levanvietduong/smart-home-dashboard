import hashlib
import sqlite3


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def initialize_database():
    # Kết nối đến file database (nếu chưa có sẽ tự tạo mới)
    conn = sqlite3.connect('smarthome.db')
    cursor = conn.cursor()

    # 🔥 BẮT BUỘC: Kích hoạt tính năng kiểm tra Khóa Ngoại (Foreign Keys) trên SQLite
    # Nếu không có dòng này, SQLite sẽ lờ đi các ràng buộc FOREIGN KEY
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Tạo bảng Quyền hạn (Roles)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roles (
            role_id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name TEXT NOT NULL UNIQUE
        )
    ''')

    # 2. Tạo bảng Khu vực (Zones)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS zones (
            zone_id INTEGER PRIMARY KEY AUTOINCREMENT,
            zone_name TEXT NOT NULL
        )
    ''')

    # 3. Tạo bảng Người dùng (Users) - Có khóa ngoại liên kết tới Roles và Zones
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role_id INTEGER,
            assigned_zone_id INTEGER,
            controlled_esp_limit INTEGER DEFAULT 0,
            FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE SET NULL,
            FOREIGN KEY (assigned_zone_id) REFERENCES zones(zone_id) ON DELETE SET NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_device_permissions (
            username TEXT NOT NULL,
            device_id TEXT NOT NULL,
            PRIMARY KEY (username, device_id),
            FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE,
            FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE
        )
    ''')

    # 4. Tạo bảng Thiết bị (Devices) - Có khóa ngoại liên kết tới Zones
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS devices (
            device_id TEXT PRIMARY KEY,
            mac_address TEXT,
            zone_id INTEGER,
            is_virtual INTEGER,          -- 0: Thật (ESP32), 1: Ảo (Simulator)
            threshold_temp REAL DEFAULT 35.0,
            threshold_humidity REAL DEFAULT 80.0,
            threshold_gas INTEGER DEFAULT 2000,
            FOREIGN KEY (zone_id) REFERENCES zones(zone_id) ON DELETE CASCADE
        )
    ''')

    # 5. Tạo bảng lưu trạng thái điều khiển ngoại vi
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS actuators (
            actuator_key TEXT PRIMARY KEY,
            actuator_name TEXT NOT NULL,
            mode TEXT NOT NULL DEFAULT 'OFF',
            zone_id INTEGER,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (zone_id) REFERENCES zones(zone_id) ON DELETE SET NULL
        )
    ''')

    # 🔥 Xóa dữ liệu cũ theo đúng thứ tự để tránh xung đột ràng buộc khóa ngoại (Dọn từ bảng con lên bảng cha)
    print("⏳ Đang làm sạch dữ liệu cũ...")
    cursor.execute("DELETE FROM actuators")
    cursor.execute("DELETE FROM devices")
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM user_device_permissions")
    cursor.execute("DELETE FROM zones")
    cursor.execute("DELETE FROM roles")

    # 5. Nạp dữ liệu mẫu cho bảng Quyền hạn (Roles)
    print("📦 Đang khởi tạo danh mục Quyền hạn...")
    roles_data = [("Admin",), ("Manager",), ("Viewer",)]
    cursor.executemany("INSERT INTO roles (role_name) VALUES (?)", roles_data)

    # 6. Thêm 10 Khu vực mẫu (Zones)
    print("📦 Đang tạo 10 khu vực quản lý...")
    for z in range(1, 11):
        cursor.execute("INSERT INTO zones (zone_name) VALUES (?)", (f"Khu vực {z}",))
    
    # 7. Nạp các tài khoản người dùng mẫu (Users) ứng với các nhóm quyền
    # ID mặc định sau khi tạo tự tăng: Admin (1), Manager (2), Viewer (3)
    print("📦 Đang cấu hình các tài khoản phân quyền mẫu...")
    users_data = [
        ("admin", hash_password("admin123"), 1, None, None),          # Toàn quyền hệ thống, không thuộc riêng zone nào
        ("manager1", hash_password("manager123"), 2, 1, None),       # Quản lý cục bộ: Chỉ được xem/khiển Khu vực 1
        ("viewer1", hash_password("viewer123"), 3, None, 1)        # Khách: Xem toàn bộ hệ thống nhưng bị khóa nút điều khiển
    ]
    cursor.executemany('''
        INSERT INTO users (username, password, role_id, assigned_zone_id, controlled_esp_limit) 
        VALUES (?, ?, ?, ?, ?)
    ''', users_data)

    # 8. Thêm THIẾT BỊ THẬT (device_001) vào Khu vực 1
    print("📦 Đang cấu hình thiết bị phần cứng (ESP32)...")
    cursor.execute('''
        INSERT INTO devices (device_id, mac_address, zone_id, is_virtual) 
        VALUES (?, ?, ?, ?)
    ''', ("device_001", "24:0A:C4:XX:XX:XX", 1, 0))

    # 9. Tự động sinh dữ liệu cho 999 THIẾT BỊ ẢO (device_002 đến device_1000)
    print("📦 Đang giả lập hàng loạt 999 thiết bị ảo mạng lưới...")
    virtual_devices = []
    for d in range(2, 1001):
        dev_id = f"device_{d:03d}"
        zone_id = (d % 10) + 1  # Chia đều 1000 thiết bị vào 10 khu vực (~100 nút/vùng)
        virtual_devices.append((dev_id, "VIRTUAL_MAC", zone_id, 1))

    cursor.executemany('''
        INSERT INTO devices (device_id, mac_address, zone_id, is_virtual) 
        VALUES (?, ?, ?, ?)
    ''', virtual_devices)

    # 10. Nạp trạng thái mặc định cho cụm điều khiển ngoại vi
    print("📦 Đang khởi tạo cụm điều khiển ngoại vi...")
    actuator_rows = [
        ("green_led", "Đèn LED Xanh", "OFF", None),
        ("red_led", "Đèn LED Đỏ", "OFF", None),
        ("buzzer", "Còi báo (Buzzer)", "OFF", None),
    ]
    cursor.executemany('''
        INSERT OR REPLACE INTO actuators (actuator_key, actuator_name, mode, zone_id)
        VALUES (?, ?, ?, ?)
    ''', actuator_rows)

    # Xác nhận lưu mọi thay đổi xuống ổ đĩa
    conn.commit()
    
    # --- KIỂM TRA THỐNG KÊ SAU KHI NẠP ---
    cursor.execute("SELECT COUNT(*) FROM devices")
    total_devices = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM actuators")
    total_actuators = cursor.fetchone()[0]
    
    conn.close()
    
    print("="*60)
    print(f"🎉 KHỞI TẠO CƠ SỞ DỮ LIỆU 'smarthome.db' TRỌN VẸN THÀNH CÔNG!")
    print(f"🔹 Tổng số nhóm quyền (Roles): 3 (Admin, Manager, Viewer)")
    print(f"🔹 Tổng số tài khoản mẫu: {total_users} (admin, manager1, viewer1)")
    print(f"🔹 Tổng số khu vực giám sát (Zones): 10")
    print(f"🔹 Tổng số thiết bị (Devices) đã nạp: {total_devices}/1000")
    print(f"🔹 Tổng số actuator đã nạp: {total_actuators}/3")
    print(f"   👉 Thiết bị thật (Phần cứng ESP32): 1  (device_001 tại Khu vực 1)")
    print(f"   👉 Thiết bị ảo (Mạng lưới giả lập): 999 (device_002 -> device_1000)")
    print("="*60)

if __name__ == "__main__":
    initialize_database()