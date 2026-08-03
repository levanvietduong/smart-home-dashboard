# Use Case Diagram - SmartHome

## Mục lục đề tài đã chỉnh sửa

MỤC LỤC

CHƯƠNG I. TỔNG QUAN ĐỀ TÀI 1
1.1 Giới thiệu đề tài 1
1.2 Tổng quan về hệ thống nhà thông minh và Internet of Things 1
1.3 Mô hình hệ thống Smart Home sử dụng thiết bị ESP32 thật 2
1.4 Yêu cầu về kết nối, cấu hình và truyền dữ liệu 2
1.4.1 Yêu cầu về kết nối mạng 2
1.4.2 Yêu cầu về cấu hình thiết bị và MQTT Broker 3
1.5 Mục đích của đề tài 3
1.6 Phạm vi của đề tài 4
1.7 Đối tượng sử dụng và phân hệ tác nhân 4
1.8 Công nghệ sử dụng 5
1.8.1 Phần cứng và cảm biến 5
1.8.2 Ngôn ngữ lập trình và framework 5
1.8.3 Cơ sở dữ liệu và giao thức truyền thông 6
1.8.4 Bảo mật và an toàn hệ thống 7
1.8.5 Kiến trúc phần mềm và mô hình điều khiển 8
1.9 Kết luận chương 8

CHƯƠNG II. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG SMART HOME IOT 10
2.1 Xác định yêu cầu hệ thống 10
2.1.1 Yêu cầu chức năng 10
2.1.2 Yêu cầu phi chức năng 10
2.2 Biểu đồ Use Case 11
2.2.1 Bảng mô tả Use Case 11
2.2.2 Biểu đồ Use Case tổng quát 11
2.2.3 Biểu đồ Use Case chi tiết từng chức năng 12
2.3 Xây dựng kịch bản hoạt động 13
2.3.1 Kịch bản 1: Người dùng điều khiển thiết bị qua giao diện 13
2.3.2 Kịch bản 2: Quản trị viên phân quyền thiết bị cho người dùng 14
2.3.3 Kịch bản 3: Thu nhận dữ liệu cảm biến real-time từ ESP32 15
2.4 Thiết kế kiến trúc hệ thống 16
2.5 Thiết kế cơ sở dữ liệu 17
2.6 Thiết kế luồng điều khiển và truyền dữ liệu MQTT 18
2.7 Kết luận chương 19

CHƯƠNG III. CÀI ĐẶT HỆ THỐNG QUẢN LÝ THIẾT BỊ ESP32 21
3.1 Môi trường cài đặt và các công cụ sử dụng 21
3.1.1 Yêu cầu phần cứng và phần mềm 21
3.1.2 Công cụ phát triển 21
3.1.3 Thư viện và dependency cần cài đặt 22
3.1.4 Cấu hình MQTT Broker và topic truyền dữ liệu 22
3.1.5 Cấu trúc thư mục dự án 23
3.2 Quá trình cài đặt và triển khai hệ thống 24
3.2.1 Cài đặt firmware cho ESP32 24
3.2.2 Cài đặt backend và giao diện quản lý 24
3.2.3 Giao diện ứng dụng và chức năng chính 25
3.2.4 Kết quả thử nghiệm và giám sát hoạt động 26
3.3 Kết luận chương 27

TÀI LIỆU THAM KHẢO 29

---

## Nhận xét tổng quan

Sau khi xem qua cấu trúc code, các phần bạn liệt kê là đúng các use case chính của hệ thống. Chúng phản ánh rõ các chức năng cốt lõi trong các controller chính như đăng nhập/đăng ký, dashboard, quản lý thiết bị, điều khiển actuator, quản trị người dùng/zone và cấu hình hệ thống.

## Actors chính

- Người dùng
- Quản trị (Admin)
- Hệ thống / Thiết bị MQTT

## Các use case chính

- Đăng ký
- Đăng nhập / Đăng xuất
- Xem Dashboard
- Xem danh sách thiết bị
- Xem chi tiết thiết bị
- Điều khiển thiết bị
- Chỉnh sửa / Thêm thiết bị (Admin)
- Quản lý người dùng (Admin)
- Quản lý zone (Admin)
- Cấu hình hệ thống / Cài đặt
- Nhận cảnh báo / Thông báo thời gian thực

## Sơ đồ tổng hợp chung

```mermaid
usecaseDiagram
  actor "Người dùng" as User
  actor "Quản trị" as Admin
  actor "Hệ thống / MQTT" as System

  rectangle "Hệ thống SmartHome" {
    usecase "Đăng ký tài khoản" as Register
    usecase "Đăng nhập / Đăng xuất" as Auth
    usecase "Xem Dashboard" as Dashboard
    usecase "Xem danh sách thiết bị" as ViewDevices
    usecase "Xem chi tiết thiết bị" as ViewDeviceDetail
    usecase "Điều khiển thiết bị" as ControlDevice
    usecase "Quản lý thiết bị" as ManageDevices
    usecase "Quản lý người dùng" as ManageUsers
    usecase "Quản lý zone" as ManageZones
    usecase "Cấu hình hệ thống / Cài đặt" as Settings
    usecase "Nhận cảnh báo / Thông báo thời gian thực" as Alerts
  }

  User --> Register
  User --> Auth
  User --> Dashboard
  User --> ViewDevices
  User --> ViewDeviceDetail
  User --> ControlDevice
  User --> Alerts

  Admin --> Auth
  Admin --> Dashboard
  Admin --> ViewDevices
  Admin --> ViewDeviceDetail
  Admin --> ControlDevice
  Admin --> ManageDevices
  Admin --> ManageUsers
  Admin --> ManageZones
  Admin --> Settings
  Admin --> Alerts

  System --> Alerts
  System --> ViewDeviceDetail
  System --> ControlDevice
```

## Sơ đồ từng use case bằng Mermaid

### 1) Đăng ký

```mermaid
usecaseDiagram
  actor "Người dùng" as User
  usecase "Đăng ký tài khoản" as Register
  User --> Register
```

### 2) Đăng nhập / Đăng xuất

```mermaid
usecaseDiagram
  actor "Người dùng" as User
  actor "Quản trị" as Admin
  usecase "Đăng nhập" as Login
  usecase "Đăng xuất" as Logout
  User --> Login
  User --> Logout
  Admin --> Login
  Admin --> Logout
```

### 3) Xem Dashboard

```mermaid
usecaseDiagram
  actor "Người dùng" as User
  actor "Quản trị" as Admin
  usecase "Xem Dashboard" as Dashboard
  User --> Dashboard
  Admin --> Dashboard
```

### 4) Xem danh sách thiết bị

```mermaid
usecaseDiagram
  actor "Người dùng" as User
  actor "Quản trị" as Admin
  usecase "Xem danh sách thiết bị" as ViewDevices
  User --> ViewDevices
  Admin --> ViewDevices
```

### 5) Xem chi tiết thiết bị

```mermaid
usecaseDiagram
  actor "Người dùng" as User
  actor "Quản trị" as Admin
  usecase "Xem chi tiết thiết bị" as ViewDeviceDetail
  User --> ViewDeviceDetail
  Admin --> ViewDeviceDetail
```

### 6) Điều khiển thiết bị

```mermaid
usecaseDiagram
  actor "Người dùng" as User
  actor "Quản trị" as Admin
  usecase "Điều khiển thiết bị" as ControlDevice
  User --> ControlDevice
  Admin --> ControlDevice
```

### 7) Chỉnh sửa / Thêm thiết bị (Admin)

```mermaid
usecaseDiagram
  actor "Quản trị" as Admin
  usecase "Thêm thiết bị" as AddDevice
  usecase "Sửa thiết bị" as EditDevice
  usecase "Xóa thiết bị" as DeleteDevice
  Admin --> AddDevice
  Admin --> EditDevice
  Admin --> DeleteDevice
```

### 8) Quản lý người dùng (Admin)

```mermaid
usecaseDiagram
  actor "Quản trị" as Admin
  usecase "Quản lý người dùng" as ManageUsers
  Admin --> ManageUsers
```

### 9) Quản lý zone (Admin)

```mermaid
usecaseDiagram
  actor "Quản trị" as Admin
  usecase "Quản lý zone" as ManageZones
  Admin --> ManageZones
```

### 10) Cấu hình hệ thống / Cài đặt

```mermaid
usecaseDiagram
  actor "Quản trị" as Admin
  usecase "Cấu hình hệ thống / Cài đặt" as Settings
  Admin --> Settings
```

### 11) Nhận cảnh báo / Thông báo thời gian thực

```mermaid
usecaseDiagram
  actor "Thiết bị / MQTT" as Device
  actor "Người dùng" as User
  usecase "Nhận cảnh báo / Thông báo thời gian thực" as Alerts
  Device --> Alerts
  User --> Alerts
```

---

File này đã được cập nhật để phản ánh đúng các use case chính của dự án SmartHome.
