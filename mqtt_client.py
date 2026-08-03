import json
import time
import ssl
import paho.mqtt.client as mqtt

# Thông tin kết nối mặc định tới broker MQTT.
# Đây là nơi app sẽ kết nối để nhận dữ liệu từ thiết bị và gửi lệnh về thiết bị.
DEFAULT_BROKER = "79031c00a6a4450897ddfa300bdd4f3d.s1.eu.hivemq.cloud"
DEFAULT_PORT = 8883
DEFAULT_USERNAME = "esp32_user"
DEFAULT_PASSWORD = "12345678aA"
DEFAULT_TOPIC_PREFIX = "smarthome"


class MQTTCommandClient:
    # Khởi tạo client MQTT.
    # broker, port, username, password và topic_prefix là các thông số cấu hình kết nối.
    def __init__(
        self,
        broker=DEFAULT_BROKER,
        port=DEFAULT_PORT,
        username=DEFAULT_USERNAME,
        password=DEFAULT_PASSWORD,
        topic_prefix=DEFAULT_TOPIC_PREFIX,
        use_tls=True,
    ):
        # Lưu cấu hình kết nối vào các thuộc tính của đối tượng.
        self.server = broker or DEFAULT_BROKER
        self.port = int(port) if port else DEFAULT_PORT
        self.username = username
        self.password = password
        self.topic_prefix = topic_prefix or DEFAULT_TOPIC_PREFIX
        self.use_tls = use_tls
        self.connected = False
        self.telemetry_callback = None

        # Tạo một client MQTT mới với ID duy nhất cho mỗi lần chạy app.
        self.client = mqtt.Client(client_id=f"SmartHome_App_{int(time.time())}")
        if self.username and self.password:
            # Đăng nhập bằng username/password nếu broker yêu cầu.
            self.client.username_pw_set(self.username, self.password)

        if self.use_tls:
            # Bật TLS để kết nối bảo mật qua HTTPS/MQTT over TLS.
            self.client.tls_set()
            self.client.tls_insecure_set(True)

        # Gắn các hàm xử lý sự kiện MQTT.
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    # Hàm này được gọi khi kết nối MQTT thành công.
    # Mục đích: đăng ký lắng nghe các topic telemetry của tất cả thiết bị.
    def _on_connect(self, client, userdata, flags, rc):
        self.connected = (rc == 0)
        if self.connected:
            # Subscribe vào topic theo mẫu: smarthome/+/telemetry
            # Dấu + đại diện cho device_id, ví dụ smarthome/device1/telemetry.
            self.client.subscribe(f"{self.topic_prefix}/+/telemetry", qos=1)
        else:
            print(f"❌ MQTT connect failed with rc={rc}")

    # Hàm này được gọi khi mất kết nối MQTT.
    def _on_disconnect(self, client, userdata, rc):
        self.connected = False
        print("⚠️ MQTT disconnected")

    # Hàm kết nối tới broker MQTT.
    def connect(self):
        try:
            self.client.connect(self.server, self.port, 60)
            self.client.loop_start()  # Bắt đầu vòng lặp nhận dữ liệu nền.
            return True
        except Exception as exc:
            print(f"❌ Không thể kết nối MQTT Broker: {exc}")
            self.connected = False
            return False

    # Cho phép controller/view đăng ký một hàm callback để xử lý dữ liệu telemetry khi nhận được.
    def set_telemetry_callback(self, callback):
        self.telemetry_callback = callback

    # Hàm này được gọi mỗi khi có tin nhắn đến từ broker.
    # Nó parse JSON payload và chuyển dữ liệu cảm biến cho app xử lý tiếp.
    def _on_message(self, client, userdata, msg):
        try:
            # Chuyển dữ liệu bytes nhận được thành chuỗi JSON.
            payload = json.loads(msg.payload.decode("utf-8"))
        except Exception as exc:
            print(f"⚠️ Không thể parse telemetry MQTT: {exc}")
            return

        # Tách topic thành các phần, ví dụ: smarthome/device1/telemetry -> [smarthome, device1, telemetry]
        parts = msg.topic.split("/")
        if len(parts) >= 3 and parts[0] == self.topic_prefix:
            # Lấy ID thiết bị từ phần thứ hai của topic.
            device_id = parts[1]
            sensors = payload.get("sensors", {})
            temperature = sensors.get("temperature")
            humidity = sensors.get("humidity")
            gas_value = sensors.get("gas_value")

            # Nếu thiếu dữ liệu quan trọng thì bỏ qua.
            if temperature is None or gas_value is None:
                return

            # Gửi dữ liệu đã parse cho tầng controller/view xử lý.
            if self.telemetry_callback:
                humidity_value = float(humidity) if humidity is not None else float("nan")
                self.telemetry_callback(device_id, float(temperature), humidity_value, int(gas_value), msg.topic)

    # Gửi lệnh điều khiển từ app xuống thiết bị qua MQTT.
    def publish_command(self, device_id, payload):
        if not self.connected:
            self.connect()
            if not self.connected:
                raise RuntimeError("MQTT client không kết nối")

        # Topic gửi lệnh có dạng: smarthome/<device_id>/command
        topic = f"{self.topic_prefix}/{device_id}/command"
        message = json.dumps(payload)
        result = self.client.publish(topic, message, qos=1)
        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"MQTT publish failed rc={result.rc}")
        return True

    # Ngắt kết nối MQTT khi app thoát hoặc đăng xuất.
    def disconnect(self):
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            pass

    # Cập nhật lại cấu hình kết nối mà không cần khởi động lại app.
    def update_settings(self, broker, port, topic_prefix):
        self.server = broker or DEFAULT_BROKER
        self.port = int(port) if port else DEFAULT_PORT
        self.topic_prefix = topic_prefix or DEFAULT_TOPIC_PREFIX
        self.connect()
