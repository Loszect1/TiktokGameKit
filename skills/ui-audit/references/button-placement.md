# Chọn vị trí nút

Tra [vai trò nút](../data/button-priority.csv) theo state. Ghi tần suất, độ khẩn, hậu quả chạm nhầm, tay sử dụng, thao tác đồng thời và nhóm liên quan. P0–P4 là thứ tự ưu tiên khi tranh chỗ, không phải chỉ thị đổi màu, đổi chức năng hay tự ẩn P4. Upgrade có thể là P0 trong Idle. Nhiều điều khiển cùng lúc có thể cùng P0.

1. Giữ gốc làm mốc. Khi có xung đột, thử chỉnh trong cùng cụm rồi thử vùng khả dụng kế tiếp. Không mặc định ép nút vào góc hoặc ép hai bên đối xứng.
2. Loại vị trí vi phạm vùng nhìn bắt buộc, input, safe area, kích thước chạm tối thiểu hoặc che thông tin bắt buộc ở bất kỳ state hỗ trợ nào. Chưa có số đo thì ghi chưa xác minh. Đối chiếu [lỗi thường gặp](../data/ui-anti-patterns.csv).
3. Trong các vị trí hợp lệ, ưu tiên thao tác liên tục và ổn định, sau đó khả năng đọc, quan hệ nhóm, ít thay đổi thói quen, cuối cùng là cân đối thị giác. Tránh đặt mua, thoát, quảng cáo sát vùng thao tác lặp. Tránh để nút mới xuất hiện ngay dưới ngón tay đang giữ hoặc vừa thả.
4. Đánh giá [vùng thuận tay](touch-interaction.md), phản hồi khi nhấn và độ tương phản trên nền game sáng, tối, nhiều chuyển động. Giữ phong cách Artist, không tăng độ nổi của nút phụ lấn át mục tiêu.
5. Nếu thiếu chỗ, thử co gap trong token, đổi anchor của cụm phụ, đổi cách xếp theo breakpoint. Thay nhóm hoặc ẩn theo state chỉ được đề xuất nếu vẫn tiếp cận được chức năng và giữ luồng gốc. Nếu cần đổi hành vi thì báo vượt phạm vi. Trình thay đổi ở L, kể cả chỉ sửa vùng chạm.

| Ví dụ Shop | Quan sát | Kết luận |
|---|---|---|
| Giữa phải | Giao đường ngắm lúc kéo hết lực | Loại |
| Dưới phải | Đè vùng thả dù icon cách xa | Loại |
| Trên trái | Cạnh cụm tiện ích, cần thử tiền dài | Ứng viên nếu đủ gap với wallet |

Ghi anchor, pivot, khoảng cách theo safe area và giới hạn scale thay vì lấy pixel từ một ảnh rồi nhân tuyến tính. Không di chuyển nút dưới ngón tay để né một vật thể đang chạy.
