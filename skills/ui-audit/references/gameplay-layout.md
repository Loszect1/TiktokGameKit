# Phân tích gameplay trước khi dựng concept

Đọc ở bước 1 và khi thay HUD, vùng chạm, scale hoặc overlay. Dùng [mẫu phân tích](../assets/templates/UI_LAYOUT_ANALYSIS.md) cho màn hình bị ảnh hưởng, ghi trong hồ sơ đề xuất. Với việc nhỏ, chỉ điền hàng liên quan. Quyền triển khai theo [workflow](../../ui-reskin/workflow.md).

## Từ hành động đến vùng bảo vệ

1. Ghi bản gốc, thiết bị, hướng màn hình, cách cầm, input, camera, vòng chơi và thông tin người chơi phải thấy. Đọc logic nhận input, thứ tự lớp UI, scale và anchor. Ghép ID trong source với screenshot thật. Khi thiếu bằng chứng chỉ ghi ước lượng hoặc UNVERIFIED.
2. Tra [thể loại](../data/game-genres.csv), chọn theo cơ chế thực tế, ghép nhiều hàng cho game lai. Lấy quy tắc chung và hàng trùng cơ chế trong [quy tắc bố cục](../data/gameplay-layout-rules.csv). Xác minh từng gợi ý trên game. Nếu không khớp, suy từ thao tác và camera, ghi giả định.
3. Lập danh sách state × viewport hỗ trợ trước khi đo. Chọn trạng thái bình thường và biên, gồm chuyển cảnh, thao tác tối đa, mục tiêu sát mép, camera dịch/zoom, số dài, badge, banner, popup và bàn tay thứ hai nếu liên quan. So sánh cùng state, camera, fixture và viewport giữa bản gốc với đề xuất.
4. Đưa tọa độ world qua camera và canvas về cùng hệ màn hình với UI, kể cả letterbox, scale và insets. Vẽ vùng trên ảnh theo từng state, ghi nguồn và sai số. Dùng lưới 3×3 để gọi tên vị trí, dùng biên đo thật để kết luận. Không lấy riêng hình Idle làm đại diện.

| Vùng | Đo gì | Cách dùng |
|---|---|---|
| Cần nhìn | Silhouette, đường ngắm, vật cản, mục tiêu, chỉ báo bắt buộc | Tách khỏi visual gồm stroke, glow và shadow |
| Nhận input | Điểm bắt đầu, quỹ đạo kéo/giữ, điểm thả, miền joystick | Tách khỏi vùng bắt input không liên quan, đo cả lớp trong suốt |
| Di chuyển | Vị trí theo thời gian khi nhân vật/camera dịch | Lấy nhiều mẫu hoặc chia hành lang thành nhiều rect nhỏ, tránh dùng một hộp lớn cho đường chéo |
| Điều khiển | Cụm nút và phạm vi ngón tay | Bảo vệ đúng chủ điều khiển và tầm quan sát khi che ngón tay |
| Thiết bị | Vùng an toàn và cạnh có gesture hệ thống | Bảo vệ cả hit và visual, khai báo cutout riêng nếu cần |
| Có thể đặt HUD | Phần còn lại sau đối chiếu các state | Đánh giá ứng viên theo [vị trí nút](button-placement.md) |

Vùng di chuyển bắt buộc phải thấy là vùng cần nhìn. Vùng ít quan trọng có thể cảnh báo. Với game tap toàn màn hình, xác định vùng thực sự dành riêng cho gameplay, kiểm tra ưu tiên dispatch ở phần chia sẻ. Không cấm toàn bộ HUD hay miễn toàn bộ xung đột. Xác nhận modal có thực sự chặn hoặc tạm dừng game. Không tự thay input, camera hay cơ chế pause để làm layout đạt.

## Trình Artist

Tách lỗi sẵn có khỏi lỗi do reskin. So sánh giữ gốc với phương án ít thay đổi nhất. Hiển thị cả trạng thái xấu nhất và lý do loại vị trí khác nếu hữu ích. Trình thay đổi theo [bước L](../../ui-reskin/workflow.md) trước triển khai. Nếu thiếu số đo, dùng sơ đồ có nhãn giả định, không tuyên bố đã kiểm chứng. Sau duyệt, chuyển ràng buộc và bảng case sang Design System và [QA](../../ui-reskin/references/technical-qa.md).

Ví dụ Slingshot: Shop ở mép phải không đè nhân vật khi đứng yên. Khi kéo chéo, hit Shop lấn vùng bắt đầu kéo. Thử dịch trong cụm tiện ích, đo lại cả hướng kéo ngược và đường bay khi camera follow. Giữ vị trí qua các pha, trừ chuyển trạng thái đã duyệt. Nếu vẫn vướng, trình phương án khác thay vì tự ẩn Shop.
