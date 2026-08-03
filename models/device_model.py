# models/device_model.py
import sqlite3

from models.db_utils import sqlite_connection


class DeviceModel:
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

    @staticmethod
    def get_devices(role_name, assigned_zone_id=None, username=None):
        # Lấy danh sách thiết bị theo quyền và phạm vi truy cập hiện tại.
        if role_name == "Admin":
            query = "SELECT device_id, mac_address, zone_id, is_virtual, threshold_temp, threshold_humidity, threshold_gas FROM devices"
            return DeviceModel._fetch_all(query, error_message="Không thể lấy danh sách thiết bị")

        if role_name == "Manager":
            if assigned_zone_id is None:
                return []
            query = "SELECT device_id, mac_address, zone_id, is_virtual, threshold_temp, threshold_humidity, threshold_gas FROM devices WHERE zone_id = ?"
            return DeviceModel._fetch_all(query, (assigned_zone_id,), "Không thể lấy danh sách thiết bị")

        if role_name == "Viewer":
            if not username:
                return []
            query = '''
                SELECT devices.device_id, devices.mac_address, devices.zone_id, devices.is_virtual,
                       devices.threshold_temp, devices.threshold_humidity, devices.threshold_gas
                FROM devices
                JOIN user_device_permissions ON devices.device_id = user_device_permissions.device_id
                WHERE user_device_permissions.username = ?
                ORDER BY devices.device_id ASC
            '''
            return DeviceModel._fetch_all(query, (username,), "Không thể lấy danh sách thiết bị")

        return []

    @staticmethod
    def get_device_by_id(device_id):
        # Truy vấn thông tin chi tiết của một thiết bị cụ thể.
        query = "SELECT device_id, mac_address, zone_id, is_virtual, threshold_temp, threshold_humidity, threshold_gas FROM devices WHERE device_id = ?"
        return DeviceModel._fetch_one(query, (device_id,), f"Không thể truy vấn thiết bị {device_id}")

    @staticmethod
    def get_all_hardware_devices():
        # Lấy toàn bộ thiết bị thật để phục vụ màn quản trị quyền.
        query = "SELECT device_id, zone_id FROM devices WHERE is_virtual = 0 ORDER BY device_id ASC"
        return DeviceModel._fetch_all(query, error_message="Không thể lấy danh sách thiết bị thật")

    @staticmethod
    def get_primary_hardware_device(zone_id=None):
        # Lấy thiết bị phần cứng thật đầu tiên, ưu tiên theo zone nếu được chỉ định.
        if zone_id is None:
            query = "SELECT device_id FROM devices WHERE is_virtual = 0 ORDER BY device_id ASC LIMIT 1"
            row = DeviceModel._fetch_one(query, error_message="Không thể lấy thiết bị phần cứng chính")
        else:
            query = "SELECT device_id FROM devices WHERE is_virtual = 0 AND zone_id = ? ORDER BY device_id ASC LIMIT 1"
            row = DeviceModel._fetch_one(query, (zone_id,), "Không thể lấy thiết bị phần cứng chính")
        return row[0] if row else None

    @staticmethod
    def get_controllable_hardware_devices(role_name, assigned_zone_id=None, username=None):
        # Lấy danh sách ESP thật mà user có thể điều khiển.
        if role_name == "Admin":
            query = "SELECT device_id, zone_id FROM devices WHERE is_virtual = 0 ORDER BY device_id ASC"
            return DeviceModel._fetch_all(query, error_message="Không thể lấy danh sách ESP điều khiển")

        if role_name == "Manager":
            if assigned_zone_id is None:
                return []
            query = "SELECT device_id, zone_id FROM devices WHERE is_virtual = 0 AND zone_id = ? ORDER BY device_id ASC"
            return DeviceModel._fetch_all(query, (assigned_zone_id,), "Không thể lấy danh sách ESP điều khiển")

        if role_name == "Viewer":
            if not username:
                return []
            query = '''
                SELECT devices.device_id, devices.zone_id
                FROM devices
                JOIN user_device_permissions ON devices.device_id = user_device_permissions.device_id
                WHERE devices.is_virtual = 0 AND user_device_permissions.username = ?
                ORDER BY devices.device_id ASC
            '''
            return DeviceModel._fetch_all(query, (username,), "Không thể lấy danh sách ESP điều khiển")

        return []

    @staticmethod
    def update_thresholds(device_id, temp_limit, humidity_limit, gas_limit):
        # Cập nhật ngưỡng cảnh báo nhiệt độ, độ ẩm và gas cho thiết bị.
        query = "UPDATE devices SET threshold_temp = ?, threshold_humidity = ?, threshold_gas = ? WHERE device_id = ?"
        rowcount = DeviceModel._execute_write(
            query,
            (temp_limit, humidity_limit, gas_limit, device_id),
            f"Không thể cập nhật ngưỡng cho {device_id}"
        )
        return rowcount > 0

    @staticmethod
    def get_device_count_by_zone(zone_id):
        # Đếm số thiết bị theo zone_id.
        row = DeviceModel._fetch_one(
            "SELECT COUNT(*) FROM devices WHERE zone_id = ?",
            (zone_id,),
            "Lỗi truy vấn đếm thiết bị"
        )
        return row[0] if row else 0

    @staticmethod
    def add_device(device_id, mac_address, zone_id, is_virtual=1, threshold_temp=35.0, threshold_humidity=80.0, threshold_gas=2000.0):
        # Đăng ký một thiết bị mới vào hệ thống.
        query = """
            INSERT INTO devices (device_id, mac_address, zone_id, is_virtual, threshold_temp, threshold_humidity, threshold_gas)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        try:
            rowcount = DeviceModel._execute_write(
                query,
                (device_id, mac_address, zone_id, is_virtual, threshold_temp, threshold_humidity, threshold_gas),
                f"Không thể thêm thiết bị {device_id}"
            )
            if rowcount > 0:
                return True, f"Thêm thiết bị '{device_id}' thành công!"
            return False, f"Lỗi cơ sở dữ liệu khi thêm thiết bị '{device_id}'"
        except sqlite3.IntegrityError as e:
            err_msg = str(e).lower()
            if 'device_id' in err_msg:
                return False, f"Mã ID '{device_id}' đã tồn tại!"
            if 'mac_address' in err_msg:
                return False, f"Địa chỉ MAC '{mac_address}' đã được sử dụng!"
            return False, "Lỗi trùng lặp dữ liệu."
        except sqlite3.Error as e:
            return False, f"Lỗi cơ sở dữ liệu: {e}"

    @staticmethod
    def update_device_info(old_device_id, new_device_id, mac_address, zone_id, is_virtual, threshold_temp=None, threshold_humidity=None, threshold_gas=None):
        # Cập nhật thông tin cơ bản của thiết bị và ngưỡng nếu cần.
        try:
            if threshold_temp is None or threshold_humidity is None or threshold_gas is None:
                query = """
                    UPDATE devices
                    SET device_id = ?, mac_address = ?, zone_id = ?, is_virtual = ?
                    WHERE device_id = ?
                """
                rowcount = DeviceModel._execute_write(
                    query,
                    (new_device_id, mac_address, zone_id, is_virtual, old_device_id),
                    f"Không thể cập nhật thiết bị {old_device_id}"
                )
            else:
                query = """
                    UPDATE devices
                    SET device_id = ?, mac_address = ?, zone_id = ?, is_virtual = ?, threshold_temp = ?, threshold_humidity = ?, threshold_gas = ?
                    WHERE device_id = ?
                """
                rowcount = DeviceModel._execute_write(
                    query,
                    (new_device_id, mac_address, zone_id, is_virtual, threshold_temp, threshold_humidity, threshold_gas, old_device_id),
                    f"Không thể cập nhật thiết bị {old_device_id}"
                )

            if rowcount == 0:
                return False, f"Không tìm thấy thiết bị '{old_device_id}' để cập nhật."

            return True, "Cập nhật thiết bị thành công!"
        except sqlite3.IntegrityError:
            return False, "Lỗi cập nhật: Mã ID hoặc MAC bị trùng với thiết bị khác!"
        except sqlite3.Error as e:
            return False, f"Lỗi cơ sở dữ liệu: {e}"

    @staticmethod
    def delete_device(device_id):
        # Xóa hoàn toàn một thiết bị khỏi hệ thống.
        rowcount = DeviceModel._execute_write(
            "DELETE FROM devices WHERE device_id = ?",
            (device_id,),
            f"Không thể xóa thiết bị {device_id}"
        )

        if rowcount == 0:
            return False, f"Không tìm thấy thiết bị '{device_id}'."

        return True, f"Đã xóa thiết bị '{device_id}'."
