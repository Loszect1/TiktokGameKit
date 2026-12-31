# Nguyên lý VFX

Bằng chứng và nguồn: `docs/game-vfx-research-2026.md` §1–§4.

## 1. Phục vụ gameplay trước
- Hiệu ứng trả lời được 3 câu `[V]` (Riot): đây là gì, nó làm gì, tác động lớn cỡ nào.
- Điều quan trọng nhất ở thời điểm đó phải thu hút chú ý nhất; nhiễu cộng dồn làm khó phản ứng `[V]`. Chiêu mạnh: to hơn, sáng hơn, hình sắc hơn, timing rõ hơn `[V]`.
- Skin hoặc reskin không được làm mất "clarity parity" với bản gốc `[V]`: người chơi vẫn nhận ra sự kiện, vùng ảnh hưởng và thời điểm né/trúng như trước.
- Màu theo chức năng `[V]`: hồi/thưởng một họ màu, nguy hiểm một họ màu; hình bổ trợ (hồi máu không được đe doạ, hất tung có yếu tố dọc). Không dùng màu làm thông tin duy nhất.

## 2. Bảng bậc sự kiện (làm ở bước 2 workflow)
Mỗi sự kiện một dòng: bậc 1–10 · ai cần thấy (người chơi, đồng minh, kẻ địch, tất cả) · hiệu ứng gốc · mục tiêu thay đổi. Hiệu ứng bậc thấp không dùng hình hoặc màu của bậc cao; vùng ảnh hưởng chỉ hiện cho bên cần thấy để giảm nhiễu `[V]`.

## 3. Cấu trúc và thời gian
Trình tự anticipation → impact → dissipation `[H]`; tác động mạnh nhất ở đỉnh, phần tan nhạt dần để không giành chú ý.

| Việc | Giá trị | Mức tin cậy |
|---|---|---|
| Khung hit-effect ngắn | ≈100 ms | `[V]` 80.lv (một ý kiến nghề) |
| Hit-stop | ≤6 frame ở 60 fps (≈100 ms) "often less"; 60–80 ms cho xác nhận quan trọng | `[V]` asidehouse, valdemird |
| Hit-stop phân bậc | đòn nhẹ < đòn nặng < đòn kết liễu; nếu bằng nhau thì cả hai nhạt | `[V]` asidehouse |
| Khoảnh khắc thưởng | ≈400 ms: xác nhận t=0, giá trị ≈80 ms, số chạy ≈140 ms | báo cáo UI §4 |
| Chuyển động UI mobile | ≈300 ms, vào 225 ms, rời 195 ms; trên 400 ms bắt đầu chậm | `[V]` Material m1 |
| Haptic | keyclick 10–20 ms; TikTok `vibrateShort` 15 ms, `vibrateLong` 400 ms | `[V]` |

Các số trên là điểm khởi đầu. Con số cuối cùng của game do Artist/GD chốt qua playtest.

## 4. Style DNA
Suy từ Concept DNA (xem [chất lượng UI](../../ui-reskin/references/ui-quality.md#1-concept-fit-ui-phải-thuộc-về-thế-giới-game)): chất liệu có thật trong thế giới quyết định hình hạt, màu lõi/viền và kiểu tan (gỗ → mảnh vụn, băng → tinh thể, kẹo → giọt và vụn đường, kính → lấp lánh). Vòng tròn sáng chung chung là dấu hiệu lạc concept `[H]`. Một game dùng một họ hình và một bảng màu hiệu ứng.

## 5. Lớp của một cú va chạm `[H]`
Lõi sáng ngắn → viền bão hoà → mảnh/tia → khói hoặc bụi tan chậm → rung/hit-stop nhẹ theo bậc. Mỗi lớp một mục đích; bỏ lớp nào không đổi cảm nhận thì bỏ.

## 6. Tái dùng
Texture trắng-đen và đổi màu theo vòng đời `[V]`; một burst gốc biến thể bằng vận tốc, màu, texture `[V]`. Giữ số texture ít để batch và atlas.

## 7. Juice vừa đủ
Thêm phản hồi giúp trải nghiệm `[V]` (haptic: có rung tốt hơn không rung, mức thấp và cao không khác đáng kể), nhưng hiệu ứng nặng không đồng nghĩa tốt hơn `[V]` asidehouse: hit-stop quá nhiều làm game chậm. Dùng đủ theo bậc.
