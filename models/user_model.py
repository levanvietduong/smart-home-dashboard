# models/user_model.py
import hashlib
import sqlite3

from models.db_utils import sqlite_connection


class UserModel:
    @staticmethod
    def hash_password(password):
        # Băm mật khẩu bằng SHA-256 trước khi lưu vào cơ sở dữ liệu.
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    @staticmethod
    def _verify_password(password, stored_password):
        # So sánh mật khẩu người dùng nhập với mật khẩu đã lưu.
        hashed = UserModel.hash_password(password)
        return stored_password == hashed or stored_password == password

    @staticmethod
    def _is_hashed_password(value):
        # Kiểm tra chuỗi đầu vào có phải là mật khẩu đã băm dạng SHA-256 hay không.
        return isinstance(value, str) and len(value) == 64 and all(ch in "0123456789abcdef" for ch in value.lower())

    @staticmethod
    def _upgrade_legacy_password(username, plaintext_password):
        # Nâng cấp mật khẩu cũ dạng plaintext sang dạng đã băm.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE users SET password = ? WHERE username = ?",
                    (UserModel.hash_password(plaintext_password), username)
                )
                conn.commit()
        except sqlite3.Error as e:
            print(f"⚠️ Không thể nâng cấp mật khẩu cho {username}: {e}")

    @staticmethod
    def _get_role_id(cursor, role_name):
        # Lấy role_id theo tên quyền để phục vụ các thao tác CRUD người dùng.
        cursor.execute("SELECT role_id FROM roles WHERE role_name = ?", (role_name,))
        row = cursor.fetchone()
        return row[0] if row else None

    @staticmethod
    def authenticate(username, password):
        # Xác thực tài khoản và trả về thông tin đăng nhập cần thiết.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                query = '''
                    SELECT users.username, users.password, roles.role_name, users.assigned_zone_id, users.controlled_esp_limit
                    FROM users
                    JOIN roles ON users.role_id = roles.role_id
                    WHERE users.username = ?
                '''
                cursor.execute(query, (username,))
                user_data = cursor.fetchone()
            if not user_data:
                return None

            stored_username, stored_password, role_name, assigned_zone_id, _ = user_data
            if not UserModel._verify_password(password, stored_password):
                return None

            if not UserModel._is_hashed_password(stored_password):
                UserModel._upgrade_legacy_password(stored_username, password)

            return stored_username, role_name, assigned_zone_id
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] Thất bại khi xác thực người dùng: {e}")
            return None

    @staticmethod
    def register_user(username, password, role_name="Viewer", assigned_zone_id=None):
        # Tạo tài khoản mới với vai trò và khu vực được chỉ định.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                role_id = UserModel._get_role_id(cursor, role_name) or UserModel._get_role_id(cursor, "Viewer")
                if role_id is None:
                    return False, "Không tìm thấy vai trò Viewer trong hệ thống."

                hashed_password = UserModel.hash_password(password)
                controlled_esp_limit = 0 if role_name == "Viewer" else None
                cursor.execute(
                    "INSERT INTO users (username, password, role_id, assigned_zone_id, controlled_esp_limit) VALUES (?, ?, ?, ?, ?)",
                    (username, hashed_password, role_id, assigned_zone_id, controlled_esp_limit)
                )
                conn.commit()
            return True, "Tạo tài khoản mới thành công!"
        except sqlite3.IntegrityError:
            return False, f"Tên đăng nhập '{username}' đã tồn tại."
        except sqlite3.Error as e:
            return False, f"Lỗi cơ sở dữ liệu: {e}"

    @staticmethod
    def get_roles():
        # Lấy toàn bộ danh sách vai trò trong hệ thống.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT role_id, role_name FROM roles ORDER BY role_id ASC")
                return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] Không thể lấy danh sách vai trò: {e}")
            return []

    @staticmethod
    def get_all_users():
        # Lấy danh sách người dùng kèm vai trò, khu vực và số quyền thiết bị.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                query = '''
                    SELECT users.username, roles.role_name, users.assigned_zone_id, zones.zone_name,
                           users.controlled_esp_limit,
                           COALESCE(COUNT(user_device_permissions.device_id), 0) AS device_permission_count
                    FROM users
                    JOIN roles ON users.role_id = roles.role_id
                    LEFT JOIN zones ON users.assigned_zone_id = zones.zone_id
                    LEFT JOIN user_device_permissions ON users.username = user_device_permissions.username
                    GROUP BY users.username, roles.role_name, users.assigned_zone_id, zones.zone_name, users.controlled_esp_limit
                    ORDER BY users.username ASC
                '''
                cursor.execute(query)
                return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] Không thể lấy danh sách người dùng: {e}")
            return []

    @staticmethod
    def update_user_role(username, role_name, assigned_zone_id=None, controlled_esp_limit=None):
        # Cập nhật quyền, khu vực và giới hạn ESP của một tài khoản.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                role_id = UserModel._get_role_id(cursor, role_name)
                if role_id is None:
                    return False, f"Không tìm thấy vai trò '{role_name}'."

                if role_name == "Manager":
                    controlled_esp_limit = None
                elif role_name == "Viewer":
                    controlled_esp_limit = max(0, int(controlled_esp_limit or 0))
                else:
                    assigned_zone_id = None
                    controlled_esp_limit = None

                cursor.execute(
                    "UPDATE users SET role_id = ?, assigned_zone_id = ?, controlled_esp_limit = ? WHERE username = ?",
                    (role_id, assigned_zone_id, controlled_esp_limit, username)
                )
                conn.commit()
                if cursor.rowcount == 0:
                    return False, f"Không tìm thấy tài khoản '{username}'."
            return True, "Cập nhật quyền người dùng thành công!"
        except sqlite3.Error as e:
            return False, f"Lỗi cơ sở dữ liệu: {e}"

    @staticmethod
    def get_user_device_permissions(username):
        # Lấy danh sách thiết bị mà người dùng Viewer được phép điều khiển.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT device_id FROM user_device_permissions WHERE username = ? ORDER BY device_id ASC",
                    (username,)
                )
                return [row[0] for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] Không thể lấy quyền thiết bị của {username}: {e}")
            return []

    @staticmethod
    def set_user_device_permissions(username, device_ids):
        # Gán lại toàn bộ quyền thiết bị cho người dùng Viewer.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM user_device_permissions WHERE username = ?", (username,))
                for device_id in device_ids:
                    cursor.execute(
                        "INSERT OR IGNORE INTO user_device_permissions (username, device_id) VALUES (?, ?)",
                        (username, device_id)
                    )
                conn.commit()
            return True, "Cập nhật quyền thiết bị thành công!"
        except sqlite3.Error as e:
            return False, f"Lỗi cơ sở dữ liệu: {e}"

    @staticmethod
    def clear_user_device_permissions(username):
        # Xóa toàn bộ quyền thiết bị của người dùng Viewer.
        return UserModel.set_user_device_permissions(username, [])

    @staticmethod
    def get_user_role_details(username):
        # Lấy chi tiết quyền hạn của một người dùng cụ thể.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                query = '''
                    SELECT roles.role_name, users.assigned_zone_id, users.controlled_esp_limit
                    FROM users
                    JOIN roles ON users.role_id = roles.role_id
                    WHERE users.username = ?
                '''
                cursor.execute(query, (username,))
                return cursor.fetchone()
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] Không thể lấy quyền của {username}: {e}")
            return None

    @staticmethod
    def get_user_control_limit(username):
        # Lấy giới hạn số ESP mà người dùng Viewer được phép điều khiển.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT controlled_esp_limit FROM users WHERE username = ?", (username,))
                row = cursor.fetchone()
            return row[0] if row else None
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] Không thể lấy hạn mức ESP của {username}: {e}")
            return None

    @staticmethod
    def get_user_device_permission_count(username):
        # Đếm số thiết bị mà người dùng đang có quyền điều khiển.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT COUNT(*) FROM user_device_permissions WHERE username = ?",
                    (username,)
                )
                row = cursor.fetchone()
            return row[0] if row else 0
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] Không thể đếm quyền thiết bị của {username}: {e}")
            return 0
