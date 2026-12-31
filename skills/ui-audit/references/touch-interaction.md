# Vùng chạm và tương tác

Đo visual, phần nhận pointer thực tế (bao gồm vùng mở rộng), khoảng cách giữa hai hit và layer chặn input. Xác nhận nền trang trí hoặc UI ẩn không bắt thao tác ngoài chủ đích. Kiểm tra cả trạng thái pressed, disabled, cooldown và loading.

## Đơn vị

Ưu tiên chuẩn game và nền tảng đã xác minh. Nếu chưa có, dùng mốc tham khảo cho vùng chạm iOS 44 × 44 pt, Android 48 × 48 dp và thử gap 8 dp trong ngữ cảnh Android. Đây là gợi ý cho thiết bị tương ứng. Không dùng chung một con số pixel cho canvas, web, PC và mobile. Ghi đơn vị và phép đổi. Ví dụ khi có 3 pixel hiển thị/dp và 2 pixel hiển thị/đơn vị canvas, 48 dp tương ứng 72 đơn vị canvas. Khi thiếu tỷ lệ đáng tin cậy, ghi UNVERIFIED cho kích thước vật lý. Không suy DPI từ kích thước screenshot.

Có thể đề xuất hit lớn hơn icon nếu đủ khoảng trống. Kiểm tra lại với hit lân cận, gesture hệ thống và vùng gameplay trước bước L. Nếu cần phản hồi nhấn, thay đổi hình trong khung ổn định, giữ điểm bắt và vị trí nút bên cạnh.

## Tay và luồng input

- Một tay dọc: so sánh tầm với trái/phải theo cách cầm thực tế, xem ngón cái có che mục tiêu hay không. Vùng dưới chỉ là ứng viên khi không dành cho kéo, vuốt hoặc gesture hệ thống.
- Hai tay ngang: giữ joystick hết biên đồng thời nhấn, giữ, thả action và đổi hướng. Kiểm tra hai pointer độc lập. Giữ lựa chọn tay thuận hoặc cấu hình điều khiển hiện có.
- Ghi đối tượng nhận down → move → up/cancel. Thử bắt đầu trong và ngoài hit, kéo qua mép, thả trên nút khác, nhấn nhanh, mở/đóng popup giữa thao tác. Kiểm tra mất focus và tap xuyên lớp sau khi đóng. Không phát sinh click, mua, thưởng hoặc dừng điều khiển trái ý.
- Với chuột, bàn phím, gamepad kiểm tra focus, hover, select/back theo cơ chế gốc, không áp mốc ngón tay máy móc. Ghi bằng chứng runtime riêng với phép kiểm hình chữ nhật.
