# VFX và juice

Thiết kế, rà soát hoặc triển khai hiệu ứng chuyển động trong game: va chạm, trúng đòn, nhặt đồ, thưởng, mở khoá, thắng/thua, phản hồi UI, hiệu ứng môi trường, haptic. Artist định hướng và phê duyệt. AI phân tích, đề xuất, triển khai sau khi được duyệt và kiểm tra bằng runtime. Giữ gameplay, hitbox, save data, giá, phần thưởng và luồng quảng cáo. Nguồn và độ tin cậy của từng con số: `docs/game-vfx-research-2026.md`. Nhãn: `[V]` đã đọc nguồn, `[H]` kinh nghiệm cần playtest, `[khởi điểm]` giá trị mặc định chờ đo.

**Chuyển động không đánh giá được từ ảnh tĩnh.** Không chấm đạt, không duyệt và không báo PASS dựa trên mockup hay ảnh chụp một frame.

1. **Đọc dự án.** Engine và phiên bản Phaser/three.js đóng gói trong game, nền tảng đích, thiết bị thấp nhất cần chạy, `runtime-budget.json`, art direction và Concept DNA nếu có. Xác định thể loại theo cơ chế quan sát được, không theo theme hay tên (xem [playbook](references/playbooks.md)). Thiếu thiết bị hoặc ngân sách thì ghi rõ: phần đo bị BLOCKED, không tự đặt số.
2. **Kiểm kê sự kiện và xếp bậc.** Lập bảng mọi sự kiện cần phản hồi (đánh, trúng, giết, nhặt, thưởng, mở khoá, thắng, thua, bấm nút) với bậc quan trọng 1–10 và hiệu ứng gốc đang có. Hiệu ứng thấp không được lấn át hiệu ứng cao ([nguyên lý](references/principles.md)).
3. **VFX Style DNA và mẫu.** Từ Concept DNA (chất liệu, motif, màu chức năng của game) suy ra hình hạt, màu lõi/viền, kiểu tan. Trình bày bảng sự kiện, Style DNA và storyboard chuỗi frame cho một sự kiện đại diện mỗi bậc. **Dừng chờ Artist duyệt**; không tự coi là đã duyệt. Đổi hướng hoặc reference mới thì làm lại bước này.
4. **Triển khai.** Theo [triển khai](references/implementation.md): một lớp hiệu ứng tách khỏi logic, có chế độ giảm/tắt, pool, giới hạn hạt sống lấy từ ngân sách dự án, ưu tiên additive và diện tích nhỏ, không phát nhấp nháy quá ngưỡng. Không sửa logic game, hitbox hay thời điểm tính sát thương.
5. **Âm và haptic.** Đồng bộ với hình, phân bậc theo tầm quan trọng, haptic tuỳ chọn và bọc kiểm tra hàm tồn tại (TikTok `vibrateShort`/`vibrateLong`).
6. **QA.** Theo [QA](references/qa.md): chụp chuỗi frame hoặc video từ build thật, đo ngân sách, chạy `scripts/check_vfx.py` trên số đo, chấm rubric cho bản gốc và bản mới. Mục đọc được, an toàn, hiệu năng ≤2 là blocker.
7. **Bàn giao.** Ghi revision, thiết bị, lệnh, số đo, chuỗi frame/video, phần chưa chạy và lý do. Phân biệt đo trên thiết bị thật, trình duyệt và máy dev. Gắn kết quả với phạm vi Artist đã duyệt.
