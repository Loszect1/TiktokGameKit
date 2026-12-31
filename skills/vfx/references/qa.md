# QA VFX

## Bằng chứng
- Chuỗi frame hoặc video quay từ **build đang chạy** trên thiết bị đích (hoặc máy dev, ghi rõ), cho mỗi sự kiện đại diện mỗi bậc; cả ba chế độ đầy đủ, giảm, tắt. Ảnh tĩnh và mockup không phải bằng chứng.
- Mọi tuyên bố "đã tối ưu" cần số TRƯỚC và SAU (draw call, cấp phát gradient mỗi frame, thời gian frame) đo trên cùng cảnh và thiết bị, không suy từ đọc code.
- Số đo cùng cảnh và thiết bị với bản gốc: hạt sống đỉnh, độ phủ màn hình (0–1), số lớp overdraw, draw call, thời gian frame, thời lượng hiệu ứng, hit-stop (ms), số nhịp sáng/giây. Ghi thiết bị, preset chất lượng, revision, viewport.
- Ghi riêng: đã đo trên thiết bị thật, trên trình duyệt hay trên máy dev; phần chưa chạy và lý do. Thiếu runtime hoặc thiết bị là BLOCKED hoặc NOT_RUN, không bao giờ PASS.

## An toàn (blocker)
- Không hiệu ứng nào nhấp nháy quá **3 lần/giây** ở kích thước đáng kể `[V]` (WCAG 2.3.1, mức A; XAG 118). Ngưỡng chi tiết: đổi độ sáng tương đối ≥10% với phía tối hơn dưới 0,8; flash đỏ khi một cực bão hoà đỏ (R/(R+G+B) ≥ 0,8). Hai nguồn nêu diện tích khác nhau (≈20% màn hình; ≈25% trường nhìn 10°), nên dùng quy tắc chặt: không vượt 3/s bất kể diện tích.
- Cách sửa `[V]`: giảm tương phản giữa phần sáng và tối nhất, giảm tần số, giảm diện tích, giảm bão hoà đỏ. Công cụ kiểm tra: PEAT (Trace Center) hoặc Harding FPA; script của repo không thay thế chúng.
- Hash trạng thái chạy/save giống từng byte khi bật và khi tắt lớp hiệu ứng (đo bằng cùng seed và cùng chuỗi input); lệch là lỗi.
- Hiệu ứng có rung camera, blur hoặc flash phải có biến thể giảm và cho người chơi tắt `[V]` (XAG 117, khuyến nghị; repo đặt thành blocker vì chi phí thấp).
- Haptic phải tuỳ chọn.

## Rubric trước khi giao Artist (0–5)
1. VFX fit (đúng Style DNA/concept) · 2. Đọc được gameplay · 3. Phân bậc · 4. Timing · 5. An toàn và tuỳ chọn · 6. Hiệu năng · 7. Nhất quán style · 8. Âm/haptic đồng bộ.

Mục 2, 5, 6 ≤2 là blocker. Tổng <70% thì xem lại hướng thay vì chỉnh chi tiết. **Chấm cả bản gốc và bản mới**: điểm gần như không đổi thì đề xuất chưa đủ thay đổi. Điểm là phán đoán trên bằng chứng chuyển động; ghi kèm bằng chứng để Artist hiệu chuẩn.

## Kiểm các ràng buộc khai báo
`python scripts/check_vfx.py path/to/vfx-measurements.json` (Python 3.9+, thư viện chuẩn, chỉ đọc). Đầu vào do adapter hoặc người đo điền từ số đo runtime. Script **không** phân tích video: nó kiểm các con số đã khai.

```json
{
  "cases": [
    {
      "id": "combat-iphone-se-full",
      "limits": {"peak_alive_particles": 150, "screen_coverage": 0.2, "overdraw_layers": 3, "duration_ms": 600},
      "effects": {
        "hit.light": {"flashes_per_second": 0, "shake": false, "reduced_variant": true, "hitstop_ms": 30, "peak_alive_particles": 24, "screen_coverage": 0.04, "overdraw_layers": 1, "duration_ms": 220},
        "hit.heavy": {"flashes_per_second": 2, "shake": true, "reduced_variant": true, "hitstop_ms": 70, "peak_alive_particles": 90, "screen_coverage": 0.12, "overdraw_layers": 2, "duration_ms": 420}
      },
      "monotonic": [{"metric": "hitstop_ms", "effects": ["hit.light", "hit.heavy"]}]
    }
  ]
}
```

- Mỗi effect bắt buộc có `flashes_per_second` (≤3), `shake` và `reduced_variant` (nếu `shake` là true thì `reduced_variant` phải true).
- `limits` là ngưỡng **do dự án khai** từ `runtime-budget.json`; script không có số mặc định. Với mỗi giới hạn khai, mọi effect phải cung cấp số đo tương ứng, thiếu thì đầu vào lỗi. Không khai thì không kiểm, và phải ghi "chưa xác minh" trong báo cáo.
- `monotonic`: giá trị metric phải tăng nghiêm ngặt theo thứ tự effect (phân bậc, ví dụ hit-stop nhẹ < nặng).
- Mã thoát 0 khi đạt, 1 khi vi phạm, 2 khi đầu vào lỗi.
