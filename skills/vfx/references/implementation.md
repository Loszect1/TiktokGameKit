# Triển khai và hiệu năng

Nguồn: `docs/game-vfx-research-2026.md` §5–§6. Kiểm tra phiên bản engine thật đóng gói trong game trước khi dùng API dưới đây.

## Cấu trúc
- Một module hiệu ứng riêng, gọi từ sự kiện của game; không viết hiệu ứng vào logic sát thương hay vật lý.
- Ba mức: **đầy đủ / giảm / tắt**. Bản giảm bỏ rung, flash và hạt phụ; bản tắt thì game chơi giống hệt `[V]`. Cho người chơi tuỳ chọn trong cài đặt; tôn trọng `prefers-reduced-motion` khi chạy trong trình duyệt.
- Tái dùng hiệu ứng và pool đối tượng; không tạo đối tượng mới mỗi lần phát.
- Hiệu ứng đọc dữ liệu từ bảng bậc sự kiện ([nguyên lý](principles.md)), không nhúng hằng số rải rác.

## Chi phí vẽ trên mobile
- Chi phí lấp pixel `[V]`: `fillrate = pixel màn hình × độ phức tạp shader × overdraw`. Giữ diện tích alpha-blend nhỏ; hệ hạt xếp chồng tạo overdraw ở chỗ đông `[V]`.
- Nếu không giảm được overdraw, additive rẻ hơn alpha blend nhiều (hướng dẫn, không phải số đo) `[V]`. Alpha test cho cạnh sắc, rẻ hơn nhưng răng cưa: benchmark `[V]`.
- Bỏ texel trong suốt hoàn toàn khỏi sprite; dùng atlas `[V]`. Tránh `pow/exp/log/sin/cos/tan` ở fragment; chuyển tính toán sang vertex khi được `[V]`.
- Đo overdraw bằng công cụ của engine hoặc RenderDoc "Quad Overdraw"; mốc tham khảo ≈1x, tránh 2x, không quá 3x `[V]` (hướng dẫn của một nguồn, không phải luật).
- **Không có nguồn đọc được cho số hạt tối đa.** Ngân sách (hạt sống, độ phủ màn hình, số lớp overdraw, thời gian frame) do dự án khai ở `runtime-budget.json` sau khi đo trên thiết bị thấp nhất; đừng chép số từ blog.

## Phaser (HUD, 2D)
Kiểm tra bản Phaser đóng gói. Theo docs đã đọc `[V]`: `lifespan` tính ms; `frequency: -1` là chế độ nổ, `>=0` là chế độ chảy; `quantity` hạt mỗi chu kỳ; `maxAliveParticles` giới hạn số hạt sống mà không dừng phát; `maxParticles` giới hạn tổng; `blendMode: 'ADD'`; `reserve` cấp trước hạt vào pool; `emitting` dừng phát nhưng hạt đang sống chạy hết; `speed`, `lifespan`, `quantity` không cập nhật sau khi phát.

## three.js (cảnh 3D)
`[S]` (docs render phía client, cần xác minh theo bản đóng gói): dùng `InstancedMesh` cho nhiều hạt cùng hình (`setMatrixAt`, `setColorAt` và đánh dấu cập nhật); hạt trong suốt: `transparent: true`, `depthWrite: false`, `blending: THREE.AdditiveBlending`. Với game một file HTML, thêm hiệu ứng qua hook sẵn có của repo (`__THREE_DEVTOOLS__`, xem `model-3d/references/game-formats.md`) và giữ byte code game không đổi ngoài phần chèn, như quy trình model-3d.

## TikTok: haptic và âm thanh
- `TTMinis.game.vibrateShort({ type })` với `type` là `heavy`, `medium` hoặc `light` (15 ms); `vibrateLong` (400 ms); callback `success`, `fail`, `complete` `[V]`. Trang không nêu phiên bản SDK tối thiểu và không có fallback: kiểm tra hàm tồn tại, bọc try/catch, không để lỗi dừng gameplay.
- Haptic tuỳ chọn, ngắn, khớp cường độ với hình ảnh, không lạm dụng `[V]` Apple/Android; ưu tiên cảm giác "clear/rich" hơn "buzzy" `[V]` Android.
- Âm thanh: `InnerAudioContext` hoặc `WebAudioContext` `[V]`; luật autoplay/gián đoạn không có trong docs: thử trên thiết bị.

## An toàn
Xem [QA](qa.md) mục An toàn: ≤3 nhịp sáng/giây, giảm flash đỏ, biến thể giảm.
