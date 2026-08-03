# threads/mock_worker.py
import random
from PyQt5.QtCore import QThread, pyqtSignal
from mqtt_client import DEFAULT_TOPIC_PREFIX


class MQTTTelemetryMockThread(QThread):
    telemetry_signal = pyqtSignal(str, float, float, int, str)

    def __init__(self, device_ids, cycle_interval_ms=3000, alert_device_count=10, topic_prefix=DEFAULT_TOPIC_PREFIX):
        super().__init__()
        self.device_ids = list(device_ids or [])
        self.cycle_interval_ms = cycle_interval_ms
        self.alert_device_count = max(1, alert_device_count)
        self.topic_prefix = topic_prefix or DEFAULT_TOPIC_PREFIX
        self.is_running = True
        self.flash_phase = False

    def run(self):
        while self.is_running:
            if not self.device_ids:
                self.msleep(250)
                continue

            self.flash_phase = not self.flash_phase
            alert_device_ids = set(
                random.sample(self.device_ids, min(self.alert_device_count, len(self.device_ids)))
            )

            for target_device in self.device_ids:
                if not self.is_running:
                    break

                if target_device in alert_device_ids and self.flash_phase:
                    temperature = round(random.uniform(36.0, 48.0), 1)
                    humidity = round(random.uniform(75.0, 95.0), 1)
                    gas_value = random.randint(2100, 3500)
                else:
                    temperature = round(random.uniform(24.0, 31.0), 1)
                    humidity = round(random.uniform(40.0, 65.0), 1)
                    gas_value = random.randint(200, 800)

                topic = f"{self.topic_prefix}/{target_device}/telemetry"
                self.telemetry_signal.emit(target_device, temperature, humidity, gas_value, topic)
                self.msleep(2)

            elapsed = 0
            while elapsed < self.cycle_interval_ms and self.is_running:
                self.msleep(100)
                elapsed += 100

    def stop(self):
        self.is_running = False
        self.wait()