# UI Design System

## 1. Phạm vi và các mốc phiên bản

- Dự án, Original, Working, Review, checkpoint
- Source UI, công nghệ, điểm vào, lệnh build/run, Gallery, Approval data
- Nhóm hoặc màn hình trong phạm vi, hành vi giữ nguyên, constraint gameplay

- Mã và link UI_INVENTORY.json đã chốt ở B, baseline, ngoại lệ và ID còn thiếu
- Link UI_COVERAGE.json theo review build, báo cáo QA và Gallery tương ứng

## 2. Concept DNA, reference và định hướng

- Concept DNA: bối cảnh/mood/ánh sáng · 3–5 chất liệu có thật trong thế giới · motif hình · người chơi/động từ gameplay · thể loại theo cơ chế · nền tảng đích; ánh xạ sang chất liệu khung, hình nút, font, palette, hoạ tiết, kiểu icon, hiệu ứng, và kết quả concept-fit gate (xem [chất lượng UI](../../references/ui-quality.md)).

| Nguồn | Vai trò do Artist gán hoặc moodboard | Nhóm | Thông số suy ra và giả định |
|---|---|---|---|

## 3. Palette, material và hiệu ứng

| Token | Giá trị / đơn vị | Nhóm / state | Nguồn | Đề xuất / đã duyệt |
|---|---|---|---|---|

Ghi palette và biến thể theo khu/rarity, gradient, opacity, stroke trong/ngoài, radius, shadow, bevel và extrusion.

## 4. Typography

| Nhóm | Font / weight / size tối thiểu | Màu / outline | Alignment / overflow | Ngoại lệ |
|---|---|---|---|---|

## 5. Nhóm và biến thể

| Nhóm | ID thành viên và source | Component/token dùng chung | Biến thể / state | Revision đã duyệt |
|---|---|---|---|---|

Ghi button, icon và icon button, popup, frame, HUD, slider/progress, rarity và các nhóm thực tế. Ghi width popup và icon container theo nhóm.

## 6. Layout, spacing và padding

| Token theo nhóm | Đơn vị thiết kế | Padding từng cạnh | Margin / gap | Kích thước min/max | Anchor / alignment / pivot |
|---|---|---|---|---|---|

- Safe area và screen margin riêng, viewport mục tiêu và breakpoint
- Phân vùng trái/giữa/phải × trên/giữa/dưới, vùng gameplay, vùng control
- Padding các vùng chứa nội dung, visual bounds có hiệu ứng và hit area
- 9-slice border, content padding, minimum size, text safe area và hit area riêng
- Ngoại lệ overlap theo cặp và state
- Vùng dành riêng của nền tảng (capsule, safeArea, dải playable) và layout dự phòng khi thiếu safeArea

### 6.1. Ràng buộc theo gameplay

| Màn hình / state / viewport | ID / P0–P4 | Vùng nhìn, input, owner | Anchor / giới hạn dịch | Min hit, gap, phép đổi | Nguồn kế thừa / ngoại lệ / lý do |
|---|---|---|---|---|---|

- Bản gốc, mã phương án L hoặc giữ gốc, phạm vi và hồ sơ quyết định trong concept.md
- Danh mục plan QA, fixture, tệp đo, trạng thái thiếu dữ liệu và bằng chứng runtime
- Tách duyệt phương án khỏi revision đã Approve trong Gallery

## 7. Dynamic content và trạng thái

| Nhóm / state | Fixture biên | Quy tắc fallback | Bounds / quan hệ cần giữ |
|---|---|---|---|

## 8. Asset

| ID asset và source | Component / slot / token | Màn hình / state | Hành động, lý do | Đầu ra / pipeline / alpha / crop | Bằng chứng |
|---|---|---|---|---|---|

Liên kết bảng chi tiết từ danh mục khi có nhiều nơi dùng chung. Ghi cả biến thể và override.

## 9. Kiểm tra và thay đổi quy chuẩn

| Revision | Nhóm / thuộc tính | QA bằng công cụ | Approval / checkpoint | Giới hạn |
|---|---|---|---|---|
