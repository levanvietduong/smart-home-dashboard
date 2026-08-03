#include <Wire.h>
#include <WiFi.h>
#include <WiFiClientSecure.h> // 1. Thêm thư viện mạng bảo mật TLS
#include <PubSubClient.h>
#include <DHT.h>
#include <ArduinoJson.h>
#include <WiFiManager.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// --- CẤU HÌNH OLED (GIỮ NGUYÊN) ---
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

// --- CẤU HÌNH PHẦN CỨNG (GIỮ NGUYÊN 100%) ---
#define DHTPIN 4
#define DHTTYPE DHT11
#define GAS_ANALOG_PIN 34 // Chân AO của cảm biến Gas (MQ2)
#define LED_GREEN_PIN 18  // Đèn Xanh
#define LED_RED_PIN 19    // Đèn Đỏ
#define BUZZER_PIN 23     // Còi báo động

// --- NGƯỠNG CẢNH BÁO LOCAL (GIỮ NGUYÊN) ---
#define TEMP_LIMIT 35
#define HUM_LIMIT 80
#define GAS_LIMIT 2000

float temp_limit = TEMP_LIMIT;
float hum_limit = HUM_LIMIT;
int gas_limit = GAS_LIMIT;

// --- CẤU HÌNH MQTT CLOUD MỚI ---
#define DEVICE_ID "device_001"
const char *mqtt_server = "79031c00a6a4450897ddfa300bdd4f3d.s1.eu.hivemq.cloud";
const int mqtt_port = 8883; // Cổng SSL bảo mật
const char *mqtt_user = "esp32_user";
const char *mqtt_pass = "12345678aA";

char topic_telemetry[80];
char topic_command[80];

// --- KHỞI TẠO ĐỐI TƯỢNG ---
DHT dht(DHTPIN, DHTTYPE);
WiFiClientSecure espClient; // 2. Đổi sang Client Secure để chạy cổng 8883
PubSubClient client(espClient);

String greenLedMode = "AUTO";
String redLedMode = "AUTO";
String buzzerMode = "AUTO";

bool greenLedState = false;
bool redLedState = false;
bool buzzerState = false;
bool lastAlertState = false;

unsigned long lastMsgTime = 0;
const unsigned long interval = 3000; // Cập nhật màn hình & gửi MQTT định kỳ mỗi 3 giây

// --- HÀM TỰ ĐỘNG CẤU HÌNH VÀ KẾT NỐI WIFI (GIỮ NGUYÊN) ---
void setup_wifi()
{
  WiFiManager wm;

  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("CHE DO CAU HINH WIFI");
  display.println("");
  display.println("Ket noi vao WiFi:");
  display.println("ESP32_SmartHome_AP");
  display.println("Pass: 12345678");
  display.display();

  wm.setConfigPortalTimeout(180);

  if (!wm.autoConnect("ESP32_SmartHome_AP", "12345678"))
  {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("KET NOI THAT BAI!");
    display.println("Dang khoi dong lai...");
    display.display();
    delay(3000);
    ESP.restart();
  }

  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("WIFI CONNECTED!");
  display.print("IP: ");
  display.println(WiFi.localIP());
  display.display();
  delay(1500);
}

// --- HÀM XỬ LÝ LỆNH TỪ APP DESKTOP - NHẬN JSON (GIỮ NGUYÊN) ---
void callback(char *topic, byte *payload, unsigned int length)
{
  StaticJsonDocument<256> doc;
  DeserializationError error = deserializeJson(doc, payload, length);

  if (error)
  {
    Serial.print("Loi giai ma JSON: ");
    Serial.println(error.c_str());
    return;
  }

  const char *type = doc["type"];
  if (type != nullptr && strcmp(type, "config") == 0)
  {
    temp_limit = doc["threshold_temp"] | temp_limit;
    hum_limit = doc["threshold_humidity"] | hum_limit;
    gas_limit = doc["threshold_gas"] | gas_limit;

    Serial.printf("Config MQTT nhan duoc: Temp=%.1f, Hum=%.1f, Gas=%d\n", temp_limit, hum_limit, gas_limit);
    return;
  }

  if (type != nullptr && strcmp(type, "actuator_control") == 0)
  {
    const char *target = doc["target"] | "";
    const char *mode = doc["mode"] | "AUTO";

    if (strcmp(target, "green_led") == 0)
    {
      greenLedMode = mode;
      Serial.printf("Nhan lenh LED Xanh -> %s\n", greenLedMode.c_str());
    }
    else if (strcmp(target, "red_led") == 0)
    {
      redLedMode = mode;
      Serial.printf("Nhan lenh LED Do -> %s\n", redLedMode.c_str());
    }
    else if (strcmp(target, "buzzer") == 0)
    {
      buzzerMode = mode;
      Serial.printf("Nhan lenh Buzzer -> %s\n", buzzerMode.c_str());
    }
    else
    {
      Serial.printf("Lenh actuator khong hop le: %s\n", target);
      return;
    }

    auto applyActuator = [&](const String &modeValue, int pin, bool autoOn, bool isTone)
    {
      if (modeValue == "ON")
      {
        if (isTone)
          tone(pin, 1000);
        else
          digitalWrite(pin, HIGH);
        return true;
      }
      if (modeValue == "OFF")
      {
        if (isTone)
          noTone(pin);
        else
          digitalWrite(pin, LOW);
        return false;
      }

      if (modeValue == "AUTO")
      {
        if (autoOn)
        {
          if (isTone)
            tone(pin, 1000);
          else
            digitalWrite(pin, HIGH);
          return true;
        }
        if (isTone)
          noTone(pin);
        else
          digitalWrite(pin, LOW);
        return false;
      }

      return false;
    };

    bool gasAlert = false;
    if (doc.containsKey("gas_alert"))
    {
      gasAlert = doc["gas_alert"] | false;
    }

    applyActuator(greenLedMode, LED_GREEN_PIN, !gasAlert && !lastAlertState, false);
    applyActuator(redLedMode, LED_RED_PIN, gasAlert || lastAlertState, false);
    applyActuator(buzzerMode, BUZZER_PIN, gasAlert || lastAlertState, true);

    greenLedState = digitalRead(LED_GREEN_PIN);
    redLedState = digitalRead(LED_RED_PIN);
    buzzerState = (redLedMode == "ON" || redLedMode == "AUTO" || buzzerMode == "ON" || buzzerMode == "AUTO") ? true : false;
    return;
  }

  const char *device = doc["device"];
  const char *action = doc["action"];

  Serial.printf("Lenh tu App -> Thiet bi: %s, Hanh dong: %s\n", device, action);

  if (strcmp(device, "led_green") == 0)
  {
    digitalWrite(LED_GREEN_PIN, (strcmp(action, "ON") == 0) ? HIGH : LOW);
  }
  else if (strcmp(device, "led_red") == 0)
  {
    digitalWrite(LED_RED_PIN, (strcmp(action, "ON") == 0) ? HIGH : LOW);
  }
  else if (strcmp(device, "buzzer") == 0)
  {
    if (strcmp(action, "ON") == 0)
      tone(BUZZER_PIN, 1000);
    else
      noTone(BUZZER_PIN);
  }
}

void apply_auto_or_manual_outputs(bool canhBao)
{
  if (greenLedMode == "ON")
  {
    digitalWrite(LED_GREEN_PIN, HIGH);
    greenLedState = true;
  }
  else if (greenLedMode == "OFF")
  {
    digitalWrite(LED_GREEN_PIN, LOW);
    greenLedState = false;
  }
  else
  {
    digitalWrite(LED_GREEN_PIN, canhBao ? LOW : HIGH);
    greenLedState = !canhBao;
  }

  if (redLedMode == "ON")
  {
    digitalWrite(LED_RED_PIN, HIGH);
    redLedState = true;
  }
  else if (redLedMode == "OFF")
  {
    digitalWrite(LED_RED_PIN, LOW);
    redLedState = false;
  }
  else
  {
    digitalWrite(LED_RED_PIN, canhBao ? HIGH : LOW);
    redLedState = canhBao;
  }

  if (buzzerMode == "ON")
  {
    tone(BUZZER_PIN, 1000);
    buzzerState = true;
  }
  else if (buzzerMode == "OFF")
  {
    noTone(BUZZER_PIN);
    buzzerState = false;
  }
  else
  {
    if (canhBao)
    {
      tone(BUZZER_PIN, 1000);
      buzzerState = true;
    }
    else
    {
      noTone(BUZZER_PIN);
      buzzerState = false;
    }
  }
}

// --- HÀM KẾT NỐI LẠI MQTT BROKER (CẬP NHẬT TRUYỀN USER/PASS) ---
void reconnect()
{
  while (!client.connected())
  {
    if (WiFi.status() != WL_CONNECTED)
      return;

    Serial.print("Dang ket noi HiveMQ Cloud...");

    // 3. Kết nối kèm User và Password của Cloud Broker
    if (client.connect(DEVICE_ID, mqtt_user, mqtt_pass))
    {
      Serial.println("Thành công");
      client.subscribe(topic_command);
    }
    else
    {
      Serial.print("Thất bại, rc=");
      Serial.print(client.state());
      Serial.println(" Thử lại sau 5 giây");
      delay(5000);
    }
  }
}

// --- HÀM XỬ LÝ CHÍNH: ĐỌC SENSOR, UPDATE OLED & GỬI DATA JSON (GIỮ NGUYÊN) ---
void handle_system_update()
{
  float nhietDo = dht.readTemperature();
  float doAm = dht.readHumidity();
  int gas = analogRead(GAS_ANALOG_PIN);

  if (isnan(nhietDo) || isnan(doAm))
  {
    Serial.println("Loi doc DHT11");
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("LOI CAM BIEN DHT11");
    display.display();
    return;
  }

  bool canhBao = false;
  if (nhietDo > temp_limit || doAm > hum_limit || gas > gas_limit)
  {
    canhBao = true;
  }

  lastAlertState = canhBao;

  apply_auto_or_manual_outputs(canhBao);

  // Cập nhật OLED
  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("GIAM SAT MOI TRUONG");
  display.setCursor(0, 16);
  display.printf("Nhiet do: %.1f C", nhietDo);
  display.setCursor(0, 30);
  display.printf("Do am:    %.1f %%", doAm);
  display.setCursor(0, 44);
  display.printf("Gas:      %d", gas);
  display.setCursor(0, 56);
  if (canhBao)
    display.println("TRANG THAI: CANH BAO!");
  else
    display.println("TRANG THAI: AN TOAN");
  display.display();

  // Đóng gói dữ liệu JSON gửi lên MQTT
  StaticJsonDocument<384> doc;
  doc["type"] = "telemetry";
  doc["device_id"] = DEVICE_ID;
  doc["uptime"] = millis() / 1000;

  JsonObject sensors = doc["sensors"].to<JsonObject>();
  sensors["temperature"] = nhietDo;
  sensors["humidity"] = doAm;
  sensors["gas_value"] = gas;
  sensors["gas_alert"] = canhBao;

  JsonObject states = doc["states"].to<JsonObject>();
  states["led_red"] = redLedState ? "ON" : "OFF";
  states["led_green"] = greenLedState ? "ON" : "OFF";
  states["buzzer"] = buzzerState ? "ON" : "OFF";

  JsonObject actuatorModes = doc["actuator_modes"].to<JsonObject>();
  actuatorModes["led_red"] = redLedMode;
  actuatorModes["led_green"] = greenLedMode;
  actuatorModes["buzzer"] = buzzerMode;

  char buffer[512];
  size_t payloadSize = serializeJson(doc, buffer, sizeof(buffer));
  bool publishOk = client.publish(topic_telemetry, buffer, payloadSize);
  if (!publishOk)
  {
    Serial.println("Loi publish telemetry MQTT");
  }

  Serial.printf("Moi truong -> T: %.1f C | H: %.1f %% | Gas: %d | Alert: %s\n",
                nhietDo, doAm, gas, canhBao ? "YES" : "NO");
}

// --- KHỞI TẠO HỆ THỐNG ---
void setup()
{
  Serial.begin(115200);

  pinMode(LED_GREEN_PIN, OUTPUT);
  pinMode(LED_RED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(GAS_ANALOG_PIN, INPUT);

  dht.begin();
  Wire.begin(21, 22); // OLED I2C giữ nguyên chân 21, 22

  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C))
  {
    Serial.println("OLED ERROR");
    while (true)
      ;
  }

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  setup_wifi();

  // Build standard MQTT topics from device ID
  snprintf(topic_telemetry, sizeof(topic_telemetry), "smarthome/%s/telemetry", DEVICE_ID);
  snprintf(topic_command, sizeof(topic_command), "smarthome/%s/command", DEVICE_ID);

  // 4. Bật chế độ Insecure để bỏ qua xác thực chứng chỉ SSL thủ công
  espClient.setInsecure();

  client.setServer(mqtt_server, mqtt_port);
  client.setBufferSize(512);
  client.setCallback(callback);
}

void loop()
{
  if (WiFi.status() == WL_CONNECTED)
  {
    if (!client.connected())
    {
      reconnect();
    }
    client.loop();

    unsigned long now = millis();
    if (now - lastMsgTime > interval)
    {
      lastMsgTime = now;
      handle_system_update();
    }
  }
  else
  {
    Serial.println("Mat kết nối WiFi. Đang chờ tự động kết nối lại...");
    delay(1000);
  }
}