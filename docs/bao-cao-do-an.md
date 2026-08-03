# BÁO CÁO ĐỒ ÁN: HỆ THỐNG SMART HOME IOT

## MỤC LỤC

CHƯƠNG I. TỔNG QUAN ĐỀ TÀI
1.1 Giới thiệu đề tài
1.2 Tổng quan về hệ thống nhà thông minh và Internet of Things
1.3 Tình hình nghiên cứu trong và ngoài nước
1.4 Mục đích và phạm vi của đề tài
1.5 Đối tượng và phương pháp nghiên cứu
1.6 Công nghệ và linh kiện sử dụng
1.6.1 Vi điều khiển ESP32
1.6.2 Cảm biến và thiết bị chấp hành
1.6.3 Giao thức truyền thông (WiFi, MQTT)
1.6.4 Nền tảng phần mềm (backend, CSDL, giao diện điều khiển)
1.7 Kết luận chương

CHƯƠNG II. THIẾT KẾ HỆ THỐNG SMART HOME IOT
2.1 Yêu cầu hệ thống
2.1.1 Yêu cầu chức năng
2.1.2 Yêu cầu phi chức năng
2.2 Thiết kế kiến trúc tổng thể hệ thống
2.2.1 Sơ đồ khối hệ thống
2.2.2 Nguyên lý hoạt động tổng quát
2.3 Thiết kế phần cứng
2.3.1 Sơ đồ nguyên lý khối nguồn
2.3.2 Sơ đồ nguyên lý khối xử lý trung tâm (ESP32)
2.3.3 Sơ đồ đấu nối cảm biến và thiết bị chấp hành
2.3.4 Tính toán, lựa chọn linh kiện
2.4 Thiết kế phần mềm điều khiển
2.4.1 Lưu đồ giải thuật chương trình ESP32
2.4.2 Thiết kế luồng truyền dữ liệu MQTT
2.5 Phân tích chức năng người dùng (Use Case)
2.6 Thiết kế cơ sở dữ liệu
2.7 Kết luận chương

CHƯƠNG III. THI CÔNG VÀ TRIỂN KHAI HỆ THỐNG
3.1 Môi trường và công cụ phát triển
3.1.1 Yêu cầu phần cứng, phần mềm
3.1.2 Công cụ, thư viện và dependency
3.2 Thi công phần cứng
3.2.1 Lắp ráp mạch và đấu nối thực tế
3.2.2 Kiểm tra, đo đạc thông số kỹ thuật mạch
3.3 Lập trình firmware và hệ thống phần mềm
3.3.1 Lập trình firmware ESP32
3.3.2 Xây dựng backend và giao diện quản lý
3.4 Kết quả thử nghiệm
3.4.1 Kết quả đo đạc thông số vận hành
3.4.2 Đánh giá độ ổn định và độ chính xác hệ thống
3.5 Kết luận chương

CHƯƠNG IV. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN
4.1 Kết luận chung
4.2 Hạn chế của đề tài
4.3 Hướng phát triển

TÀI LIỆU THAM KHẢO
PHỤ LỤC

---

# CHƯƠNG I. TỔNG QUAN ĐỀ TÀI

## 1.1 Giới thiệu đề tài

Đồ án này xây dựng một hệ thống Smart Home IoT sử dụng vi điều khiển ESP32 để thu thập dữ liệu môi trường, giám sát trạng thái thiết bị và điều khiển từ xa thông qua giao thức MQTT. Hệ thống được triển khai với một ứng dụng desktop bằng Python và PyQt5, kết hợp với cơ sở dữ liệu SQLite để lưu trữ thông tin người dùng, thiết bị, khu vực và trạng thái điều khiển.

Mục tiêu của đề tài là xây dựng một mô hình nhà thông minh nhỏ gọn, có thể mở rộng, giúp người dùng theo dõi nhiệt độ, độ ẩm và mức khí gas, đồng thời điều khiển đèn LED và còi báo qua mạng nội bộ hoặc môi trường Internet.

## 1.2 Tổng quan về hệ thống nhà thông minh và Internet of Things

Hệ thống nhà thông minh là một giải pháp tích hợp phần cứng, phần mềm và mạng kết nối nhằm tự động hóa và tối ưu hóa môi trường sống. Trong bối cảnh Internet of Things, các thiết bị được kết nối với nhau và trao đổi dữ liệu qua mạng, giúp con người giám sát và điều khiển từ xa một cách thuận tiện.

Ứng dụng trong đồ án này thể hiện rõ các đặc trưng của IoT như thu thập dữ liệu thời gian thực từ cảm biến, truyền dữ liệu qua MQTT, xử lý và hiển thị trên giao diện quản lý, và điều khiển thiết bị chấp hành thông qua các lệnh điều khiển.

## 1.3 Tình hình nghiên cứu trong và ngoài nước

Trong và ngoài nước, nhiều nghiên cứu đã tập trung vào các hệ thống nhà thông minh dựa trên ESP32, Arduino, Raspberry Pi và các nền tảng IoT như Home Assistant, OpenHAB, Blynk hay ThingsBoard. Những hệ thống này thường có ưu điểm là dễ triển khai, chi phí thấp và hỗ trợ nhiều giao thức. Tuy nhiên, phần lớn các giải pháp này hướng tới quy mô lớn hoặc cần cấu hình phức tạp.

Đồ án này chọn hướng tiếp cận nhẹ, phù hợp với môi trường học tập và thử nghiệm, với trọng tâm là một mô hình có thể chạy được trên phần cứng thực tế, kết nối qua MQTT và quản lý bằng ứng dụng desktop.

## 1.4 Mục đích và phạm vi của đề tài

Mục đích của đề tài là thiết kế và triển khai một hệ thống giám sát và điều khiển thiết bị nhà thông minh cơ bản, bao gồm:

- thu thập dữ liệu từ cảm biến môi trường;
- truyền dữ liệu thời gian thực lên hệ thống quản lý;
- cho phép người dùng điều khiển các thiết bị chấp hành như LED và buzzer;
- lưu trữ trạng thái và cấu hình trong cơ sở dữ liệu.

Phạm vi đề tài tập trung vào một nút ESP32 thực tế kết nối với cảm biến DHT11, cảm biến khí MQ-2 và các thiết bị chấp hành, cùng với ứng dụng desktop quản lý dữ liệu và điều khiển thiết bị.

## 1.5 Đối tượng và phương pháp nghiên cứu

Đối tượng nghiên cứu bao gồm:

- vi điều khiển ESP32;
- cảm biến nhiệt độ, độ ẩm và khí gas;
- giao thức WiFi và MQTT;
- ứng dụng desktop quản lý bằng Python/PyQt5;
- cơ sở dữ liệu SQLite.

Phương pháp nghiên cứu gồm:

- phân tích yêu cầu hệ thống;
- thiết kế kiến trúc phần cứng và phần mềm;
- lập trình firmware và ứng dụng quản lý;
- thử nghiệm và đánh giá hiệu suất hệ thống.

## 1.6 Công nghệ và linh kiện sử dụng

### 1.6.1 Vi điều khiển ESP32

ESP32 là vi điều khiển có tích hợp WiFi và Bluetooth, phù hợp cho các ứng dụng IoT nhờ khả năng kết nối mạng tốt, xử lý linh hoạt và tiêu thụ điện thấp. Trong đồ án, ESP32 đóng vai trò là nút thu thập dữ liệu và điều khiển thiết bị chấp hành.

### 1.6.2 Cảm biến và thiết bị chấp hành

- Cảm biến DHT11: đo nhiệt độ và độ ẩm.
- Cảm biến MQ-2: đo mức khí gas.
- LED xanh và LED đỏ: thể hiện trạng thái và cảnh báo.
- Buzzer: phát tín hiệu cảnh báo khi vượt ngưỡng.
- OLED SSD1306: hiển thị thông tin trực tiếp trên thiết bị.

### 1.6.3 Giao thức truyền thông (WiFi, MQTT)

Thiết bị kết nối với mạng WiFi thông qua ESP32, sau đó giao tiếp với broker MQTT để truyền telemetry và nhận lệnh điều khiển. Giao thức MQTT phù hợp cho IoT vì nhẹ, ít băng thông và hỗ trợ publish/subscribe.

### 1.6.4 Nền tảng phần mềm (backend, CSDL, giao diện điều khiển)

- Backend: ngôn ngữ Python, module MQTT client và các controller xử lý logic.
- Cơ sở dữ liệu: SQLite.
- Giao diện điều khiển: PyQt5, hiển thị dashboard, danh sách thiết bị, màn hình điều khiển actuator và quản trị người dùng.

## 1.7 Kết luận chương

Chương I đã giới thiệu tổng quan về đề tài, vai trò của hệ thống nhà thông minh trong bối cảnh IoT và các công nghệ chính được sử dụng trong đồ án. Đây là nền tảng để tiến tới thiết kế và triển khai hệ thống ở các chương tiếp theo.

---

# CHƯƠNG II. THIẾT KẾ HỆ THỐNG SMART HOME IOT

## 2.1 Yêu cầu hệ thống

### 2.1.1 Yêu cầu chức năng

Hệ thống cần đáp ứng các chức năng sau:

- đăng nhập, đăng ký và phân quyền người dùng;
- hiển thị dashboard và dữ liệu cảm biến thời gian thực;
- quản lý thiết bị và khu vực;
- điều khiển các actuator thông qua giao diện ứng dụng;
- lưu trữ và đồng bộ cấu hình ngưỡng cảnh báo;
- hiển thị cảnh báo khi nhiệt độ, độ ẩm hoặc gas vượt ngưỡng.

### 2.1.2 Yêu cầu phi chức năng

- hệ thống hoạt động ổn định trong thời gian dài;
- giao diện phản hồi nhanh và dễ sử dụng;
- truyền dữ liệu MQTT tin cậy và ít trễ;
- hệ thống có thể mở rộng thêm nhiều cảm biến và thiết bị mới.

## 2.2 Thiết kế kiến trúc tổng thể hệ thống

### 2.2.1 Sơ đồ khối hệ thống

Sơ đồ khối gồm 4 tầng chính:

1. Tầng cảm biến và thiết bị chấp hành: ESP32, DHT11, MQ-2, LED, buzzer, OLED.
2. Tầng kết nối: WiFi và MQTT Broker.
3. Tầng ứng dụng quản lý: ứng dụng Python/PyQt5.
4. Tầng dữ liệu: SQLite lưu cấu hình, người dùng, thiết bị và trạng thái.

Biểu đồ tự thể hệ thống được thể hiện như sau:

```plantuml
@startuml
left to right direction
skinparam componentStyle rectangle

actor User
component "Ứng dụng desktop\nPyQt5" as UI
component Controllers
component Models
database "SQLite\nsmarthome.db" as DB
component "MQTT Client" as MQTT
component "MQTT Broker" as Broker
component "ESP32 Firmware" as ESP32
component "Cảm biến DHT11, MQ-2" as Sensors
component "LED, Buzzer, OLED" as Actuators

User --> UI
UI --> Controllers
Controllers --> Models
Models --> DB
UI --> MQTT
MQTT --> Broker
Broker --> ESP32
ESP32 --> Sensors
ESP32 --> Actuators
ESP32 --> Broker : Telemetry / lệnh
MQTT --> Broker : Publish / Subscribe
@enduml
```

### 2.2.2 Nguyên lý hoạt động tổng quát

ESP32 đọc dữ liệu cảm biến và gửi dữ liệu lên topic MQTT. Ứng dụng desktop đăng ký nhận telemetry, và khi phát hiện tình huống bất thường sẽ cập nhật giao diện và gửi lệnh điều khiển ngược lại về ESP32. Người dùng cũng có thể chỉnh ngưỡng cảnh báo và điều khiển actuator trực tiếp từ giao diện.

## 2.3 Thiết kế phần cứng

### 2.3.1 Sơ đồ nguyên lý khối nguồn

Hệ thống sử dụng nguồn cấp ổn định cho ESP32 và các thiết bị ngoại vi. ESP32 cung cấp các chân GPIO để điều khiển LED và buzzer, đồng thời nhận tín hiệu analog từ MQ-2 và tín hiệu số từ DHT11.

### 2.3.2 Sơ đồ nguyên lý khối xử lý trung tâm (ESP32)

ESP32 thực hiện các nhiệm vụ chính: đọc cảm biến, điều khiển màn hình OLED, kết nối WiFi, kết nối MQTT và xử lý lệnh điều khiển từ ứng dụng.

### 2.3.3 Sơ đồ đấu nối cảm biến và thiết bị chấp hành

- DHT11 kết nối với GPIO4.
- MQ-2 kết nối với chân ADC GPIO34.
- LED xanh nối vào GPIO18.
- LED đỏ nối vào GPIO19.
- Buzzer nối vào GPIO23.
- OLED SSD1306 dùng giao thức I2C.

### 2.3.4 Tính toán, lựa chọn linh kiện

ESP32 được lựa chọn vì tích hợp WiFi, đủ pin GPIO và có thể xử lý tốt tác vụ MQTT. DHT11 phù hợp cho mô hình giám sát nhiệt độ/độ ẩm cơ bản. MQ-2 cho phép phát hiện khí gas ở mức thử nghiệm. Các LED và buzzer dùng để cảnh báo trực quan.

## 2.4 Thiết kế phần mềm điều khiển

### 2.4.1 Lưu đồ giải thuật chương trình ESP32

Chương trình ESP32 thực hiện tuần tự các bước:

1. khởi tạo các chân GPIO và thiết bị ngoại vi;
2. kết nối WiFi qua WiFiManager;
3. kết nối tới MQTT Broker;
4. đọc dữ liệu từ cảm biến;
5. gửi dữ liệu telemetry lên broker;
6. lắng nghe lệnh điều khiển từ broker;
7. thực hiện điều khiển actuator hoặc cập nhật ngưỡng cảnh báo.

### 2.4.2 Thiết kế luồng truyền dữ liệu MQTT

Luồng dữ liệu gồm hai hướng:

- hướng lên: ESP32 publish dữ liệu telemetry lên topic dạng smarthome/{device_id}/telemetry;
- hướng xuống: ứng dụng desktop publish lệnh điều khiển lên topic smarthome/{device_id}/command.

## 2.5 Phân tích chức năng người dùng (Use Case)

Một số use case chính của hệ thống gồm:

- người dùng đăng nhập và xem dashboard;
- admin quản lý thiết bị, khu vực và người dùng;
- người dùng điều khiển các thiết bị chấp hành;
- hệ thống gửi cảnh báo khi giá trị cảm biến vượt ngưỡng.

## 2.6 Thiết kế cơ sở dữ liệu

Cơ sở dữ liệu SQLite bao gồm các bảng chính:

- roles: lưu vai trò người dùng.
- zones: lưu các khu vực giám sát.
- users: lưu tài khoản và phân quyền.
- devices: lưu thông tin thiết bị và ngưỡng cảnh báo.
- actuators: lưu trạng thái của LED và buzzer.
- user_device_permissions: lưu quyền điều khiển thiết bị của từng người dùng.

Thiết kế này giúp hệ thống phân quyền rõ ràng và dễ mở rộng.

Lược đồ cơ sở dữ liệu của hệ thống được minh họa như sau:

```plantuml
@startuml
hide circle
skinparam linetype ortho
skinparam classAttributeIconSize 0

entity ROLES {
  * role_id : int <<PK>>
  --
  role_name : string
}

entity ZONES {
  * zone_id : int <<PK>>
  --
  zone_name : string
}

entity USERS {
  * username : string <<PK>>
  --
  password : string
  role_id : int <<FK>>
  assigned_zone_id : int <<FK>>
  controlled_esp_limit : int
}

entity DEVICES {
  * device_id : string <<PK>>
  --
  mac_address : string
  zone_id : int <<FK>>
  is_virtual : int
  threshold_temp : float
  threshold_humidity : float
  threshold_gas : int
}

entity ACTUATORS {
  * actuator_key : string <<PK>>
  --
  actuator_name : string
  mode : string
  zone_id : int <<FK>>
  updated_at : string
}

entity USER_DEVICE_PERMISSIONS {
  * username : string <<FK>>
  * device_id : string <<FK>>
}

ROLES ||--o{ USERS : assigns
ZONES ||--o{ USERS : assigned_to
ZONES ||--o{ DEVICES : contains
ZONES ||--o{ ACTUATORS : controls
USERS ||--o{ USER_DEVICE_PERMISSIONS : has
DEVICES ||--o{ USER_DEVICE_PERMISSIONS : granted_to
@enduml
```

## 2.7 Kết luận chương

Chương II đã trình bày đầy đủ thiết kế hệ thống từ yêu cầu, kiến trúc, phần cứng, phần mềm, use case cho tới thiết kế cơ sở dữ liệu. Đây là cơ sở để tiến hành thi công thực tế ở chương tiếp theo.

---

# CHƯƠNG III. THI CÔNG VÀ TRIỂN KHAI HỆ THỐNG

## 3.1 Môi trường và công cụ phát triển

### 3.1.1 Yêu cầu phần cứng, phần mềm

- Máy tính chạy Windows.
- Python 3.x.
- Arduino IDE để nạp firmware cho ESP32.
- Thiết bị ESP32 và các linh kiện cảm biến/điện tử.

### 3.1.2 Công cụ, thư viện và dependency

- PyQt5 cho giao diện desktop.
- paho-mqtt cho kết nối MQTT từ Python.
- sqlite3 cho cơ sở dữ liệu.
- PubSubClient, ArduinoJson, WiFiManager, DHT sensor library cho firmware ESP32.

## 3.2 Thi công phần cứng

### 3.2.1 Lắp ráp mạch và đấu nối thực tế

Sau khi lựa chọn linh kiện, mạch được lắp ráp với ESP32 làm trung tâm điều khiển. Các cảm biến và thiết bị chấp hành được nối đúng chân GPIO và chân nguồn để đảm bảo hoạt động.

### 3.2.2 Kiểm tra, đo đạc thông số kỹ thuật mạch

Quá trình kiểm tra bao gồm:

- kiểm tra nguồn cấp;
- kiểm tra tín hiệu đầu ra của cảm biến;
- kiểm tra hoạt động của LED, buzzer và OLED;
- xác nhận kết nối WiFi và MQTT.

## 3.3 Lập trình firmware và hệ thống phần mềm

### 3.3.1 Lập trình firmware ESP32

Firmware được viết bằng C++ trên Arduino IDE. Chương trình thực hiện các chức năng: khởi tạo cảm biến, kết nối mạng, gửi telemetry, nhận lệnh điều khiển và kích hoạt actuator.

### 3.3.2 Xây dựng backend và giao diện quản lý

Backend được tổ chức theo cấu trúc MVC nhẹ: controllers xử lý hành vi, models thao tác dữ liệu, views hiển thị giao diện. Ứng dụng cho phép người dùng đăng nhập, quản lý thiết bị, điều khiển actuator và cấu hình ngưỡng cảnh báo.

## 3.4 Kết quả thử nghiệm

### 3.4.1 Kết quả đo đạc thông số vận hành

Trong quá trình thử nghiệm, ESP32 gửi dữ liệu nhiệt độ, độ ẩm và mức khí gas tới hệ thống. Các giá trị được hiển thị trên dashboard và cập nhật theo chu kỳ.

### 3.4.2 Đánh giá độ ổn định và độ chính xác hệ thống

Hệ thống cho thấy khả năng hoạt động ổn định khi kết nối mạng tốt. Cảnh báo được kích hoạt khi giá trị vượt ngưỡng đã cài đặt. Tuy nhiên, độ chính xác còn phụ thuộc vào chất lượng cảm biến thực tế và môi trường thử nghiệm.

## 3.5 Kết luận chương

Chương III đã thể hiện toàn bộ quá trình triển khai hệ thống từ phần cứng, firmware, phần mềm cho tới thử nghiệm thực tế. Kết quả cho thấy mô hình đã hoạt động đúng mục tiêu đề ra.

---

# CHƯƠNG IV. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 4.1 Kết luận chung

Đề tài đã hoàn thành việc xây dựng một hệ thống Smart Home IoT cơ bản với các chức năng thu thập dữ liệu, truyền dữ liệu thời gian thực, điều khiển thiết bị và quản lý người dùng. Hệ thống có thể được sử dụng như một mô hình học tập và phát triển tiếp cho các ứng dụng IoT thực tế.

## 4.2 Hạn chế của đề tài

- phạm vi mới chỉ triển khai một nút ESP32;
- hệ thống chưa tích hợp nhiều loại cảm biến nâng cao;
- bảo mật mạng và xác thực người dùng vẫn còn ở mức cơ bản;
- giao diện phần mềm chủ yếu hướng tới môi trường desktop.

## 4.3 Hướng phát triển

- mở rộng thêm nhiều thiết bị và cảm biến như đèn thông minh, cửa tự động, máy hút ẩm;
- phát triển ứng dụng mobile và web để điều khiển từ xa;
- tích hợp cơ sở dữ liệu đám mây hoặc MQTT broker riêng cho hệ thống lớn hơn;
- tăng cường bảo mật bằng xác thực token, HTTPS và mã hóa dữ liệu;
- nâng cấp với trí tuệ nhân tạo để dự đoán và tự động điều chỉnh môi trường.

---

# TÀI LIỆU THAM KHẢO

1. ESP32 Technical Reference Manual.
2. MQTT Protocol Specification.
3. DHT11 Datasheet.
4. MQ-2 Gas Sensor Datasheet.
5. PyQt5 Documentation.
6. ArduinoJson Library Documentation.
7. PubSubClient Library Documentation.
8. WiFiManager Library Documentation.

---

# PHỤ LỤC

## Phụ lục A. Hướng dẫn chạy dự án

1. Cài đặt Python 3 và các thư viện cần thiết.
2. Chạy tập lệnh khởi tạo cơ sở dữ liệu: python init_db.py
3. Chạy ứng dụng giao diện: python main.py
4. Nạp firmware từ file sketch.cpp vào ESP32 bằng Arduino IDE.
5. Đảm bảo ESP32 kết nối được với mạng WiFi và MQTT Broker.

## Phụ lục B. Các file chính trong dự án

- main.py: điểm khởi chạy ứng dụng desktop.
- mqtt_client.py: client MQTT cho ứng dụng Python.
- sketch.cpp: firmware cho ESP32.
- init_db.py: khởi tạo cơ sở dữ liệu SQLite.
- controllers/: các lớp điều khiển cho đăng nhập, thiết bị, actuator, dashboard.
- models/: các lớp truy vấn dữ liệu và logic nghiệp vụ.
- views/: giao diện người dùng.
