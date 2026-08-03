# Smart Home Dashboard

Ứng dụng desktop quản lý thiết bị và khu vực trong nhà thông minh, được xây dựng bằng Python và PyQt5.

## Demo

![Demo screenshot](assets/demo-screenshot.png)

## Tính năng

- Quản lý người dùng
- Quản lý thiết bị và actuator
- Quản lý khu vực/zone
- Giao diện dashboard trực quan
- Hỗ trợ kết nối MQTT

## Cài đặt

1. Tạo môi trường ảo:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Cài đặt các thư viện cần thiết:

   ```bash
   pip install -r requirements.txt
   ```

3. Chạy ứng dụng:
   ```bash
   python main.py
   ```

## Cấu trúc thư mục

- controllers/: xử lý logic điều khiển
- models/: định nghĩa model và kết nối dữ liệu
- views/: giao diện người dùng
- threads/: worker chạy ngầm
- docs/: tài liệu và báo cáo

## Ghi chú

Dự án này đang được phát triển và có thể cần bổ sung các dependency trong file requirements.txt.
