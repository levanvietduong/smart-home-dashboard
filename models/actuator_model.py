import sqlite3

from models.db_utils import sqlite_connection


class ActuatorModel:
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

    @staticmethod
    def get_actuators():
        # Lấy danh sách toàn bộ actuator đang có trong hệ thống.
        return ActuatorModel._fetch_all(
            "SELECT actuator_key, actuator_name, mode, zone_id, updated_at FROM actuators ORDER BY actuator_key ASC",
            error_message="Không thể lấy danh sách actuator"
        )

    @staticmethod
    def update_actuator_mode(actuator_key, mode, zone_id=None):
        # Cập nhật chế độ hoạt động của actuator và đồng bộ thời điểm cập nhật.
        rowcount = ActuatorModel._execute_write(
            "UPDATE actuators SET mode = ?, zone_id = ?, updated_at = CURRENT_TIMESTAMP WHERE actuator_key = ?",
            (mode, zone_id, actuator_key),
            f"Không thể cập nhật actuator '{actuator_key}'"
        )
        if rowcount == 0:
            return False, f"Không tìm thấy actuator '{actuator_key}'."
        if rowcount < 0:
            return False, "Lỗi cơ sở dữ liệu khi cập nhật actuator."
        return True, "Cập nhật trạng thái actuator thành công."
