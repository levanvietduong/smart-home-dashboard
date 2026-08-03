# models/zone_model.py
import sqlite3

from models.db_utils import sqlite_connection


class ZoneModel:
    @staticmethod
    def _fetch_all(query, params=(), error_message="Lỗi truy vấn dữ liệu"):
        # Thực thi truy vấn lấy nhiều dòng và trả về toàn bộ kết quả.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] {error_message}: {e}")
            return []

    @staticmethod
    def _fetch_one(query, params=(), error_message="Lỗi truy vấn dữ liệu"):
        # Thực thi truy vấn lấy một dòng dữ liệu duy nhất.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return cursor.fetchone()
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] {error_message}: {e}")
            return None

    @staticmethod
    def _execute_write(query, params=(), error_message="Lỗi ghi dữ liệu"):
        # Thực thi truy vấn ghi dữ liệu và trả về số dòng bị ảnh hưởng.
        try:
            with sqlite_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
                return cursor.rowcount
        except sqlite3.Error as e:
            print(f"❌ [Lỗi SQLite] {error_message}: {e}")
            return -1

    # Đọc toàn bộ danh sách khu vực để đổ vào combobox hoặc bảng hiển thị
    @staticmethod
    def get_all_zones():
        return ZoneModel._fetch_all(
            "SELECT zone_id, zone_name FROM zones ORDER BY zone_id ASC",
            error_message="Không thể lấy danh sách khu vực"
        )

    # Lấy tên khu vực theo ID để hiển thị đúng nhãn cũ trên giao diện
    @staticmethod
    def get_zone_name_by_id(zone_id):
        if zone_id is None:
            return "Toàn hệ thống"

        result = ZoneModel._fetch_one(
            "SELECT zone_name FROM zones WHERE zone_id = ?",
            (zone_id,),
            f"Không thể lấy tên khu vực cho ID {zone_id}"
        )

        if result:
            return result[0]
        return f"Khu vực {zone_id} (Không tồn tại)"

    # =========================================================================
    # 🔥 CÁC PHƯƠNG THỨC BỔ SUNG ĐỂ PHỤC VỤ CHO ZONE_CONTROLLER (CƠ CHẾ CRUD)
    # =========================================================================

    # Thêm một khu vực mới vào database
    @staticmethod
    def add_zone(zone_name):
        rowcount = ZoneModel._execute_write(
            "INSERT INTO zones (zone_name) VALUES (?)",
            (zone_name,),
            f"Không thể thêm khu vực '{zone_name}'"
        )
        return rowcount >= 0

    # Cập nhật tên của một khu vực theo ID
    @staticmethod
    def update_zone(zone_id, new_name):
        rowcount = ZoneModel._execute_write(
            "UPDATE zones SET zone_name = ? WHERE zone_id = ?",
            (new_name, zone_id),
            f"Không thể cập nhật tên cho khu vực ID {zone_id}"
        )
        return rowcount >= 0

    # Xóa khu vực và để database cascade xóa các thiết bị liên quan
    @staticmethod
    def delete_zone(zone_id):
        rowcount = ZoneModel._execute_write(
            "DELETE FROM zones WHERE zone_id = ?",
            (zone_id,),
            f"Không thể xóa khu vực ID {zone_id}"
        )
        return rowcount >= 0
