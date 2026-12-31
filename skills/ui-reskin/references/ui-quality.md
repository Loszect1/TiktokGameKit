# Chất lượng UI: concept fit, thể loại, thị giác

Dùng ở bước 2 và 3 của [workflow](../workflow.md) trước khi tạo 3 concept, rồi ở bước 5 và 7. Bằng chứng, số đo và nguồn: `docs/game-ui-research-2026.md`. Ngưỡng ghi `[khởi điểm]` cần playtest; còn lại có nguồn.

## 1. Concept fit: UI phải thuộc về thế giới game

Lỗi hay gặp: UI đúng kỹ thuật nhưng là bộ khung chung (panel phẳng, nút bo tròn đồng nhất, khung bê từ game khác) và chỉ thay icon hoặc nền. ### Concept DNA (ghi vào Design System mục 2)

| Trường | Nội dung |
|---|---|
| Bối cảnh, thời đại, mood, ánh sáng | |
| 3–5 chất liệu có thật trong thế giới | ví dụ gỗ phủ tuyết, dây thừng, băng mờ |
| Motif hình dạng | ví dụ cung/tên/cá, chòm sao, bánh răng |
| Người chơi, động từ gameplay | |
| Nền tảng đích | TikTok Mini Games, playable, Android: ghi rõ hoặc "chưa chốt" |

Ánh xạ sang: chất liệu khung, hình dạng nút, font title/logo, palette (neo vào palette cảnh, ví dụ qua `skills/model-3d/scripts/palette.mjs`), hoạ tiết viền/góc, kiểu icon, hiệu ứng mở popup và nhấn. Mọi giá trị suy ra từ ảnh cảnh/art direction là **đề xuất**, chưa phải đã duyệt. Giữ ngắn: một trang là đủ.

### Concept-fit gate (cho từng concept và nhóm component)

1. Chất liệu và hình dạng này có trong thế giới game không?
2. Che logo đi, nhìn riêng UI có đoán được thể loại và bối cảnh không?
3. Palette UI có neo vào palette cảnh và có đúng một màu nhấn cho hành động/thưởng không?
4. Khung có giống game khác trong cùng bộ sản phẩm không? Chỉ tái dùng layout và logic, không tái dùng skin.
5. Title/logo có xử lý riêng (motif, chất liệu) thay vì chữ hệ thống không?

**Khả năng đọc có quyền phủ quyết.** Concept hợp thế giới nhưng làm chữ, icon hoặc nút vi phạm tiêu chí blocker của [mục 3](#3-chất-lượng-thị-giác-icon-nền-nhân-vật-rubric) thì bị loại. Dễ đọc quan trọng hơn đẹp.

### Luật cho 3 concept ở gate

3 concept phải khác nhau về **chất liệu khung, shape và font**, không chỉ palette hay glyph icon. Chạy gate trên cả ba trước khi trình user. Vẫn giữ luật của workflow: sửa trên screenshot thật, giữ bố cục, vị trí và số lượng phần tử. Nếu bản "mockup" chỉ đổi icon hoặc nền và điểm concept-fit không đổi so với bản gốc, báo là chưa giải quyết vấn đề khung.

### Anti-pattern

UI dashboard/web chung chung trên game có thế giới rõ; bê khung từ game khác; palette UI tách rời cảnh; màu trạng thái lạc tông (ví dụ hồng cho thua trong thế giới lạnh); chỉ thay icon khi khung đã lạc concept; lưới/bản đồ level là ô tròn chung chung; dùng font độc quyền của game khác (chọn font có license rõ, ưu tiên OFL).

### Phạm vi

Nếu yêu cầu chỉ giới hạn icon hoặc nền nhưng gate cho thấy khung lạc concept, vẫn làm đúng phạm vi và **báo riêng** đề xuất đổi khung để Artist quyết định; không tự đổi phần đã duyệt. UI có thể dùng shape language khác môi trường 3D để nổi bật, miễn cùng họ chất liệu và mood. Tham chiếu để học nguyên tắc, không sao chép game khác (không look-alike, không logo).

## 2. Playbook theo cơ chế

Điểm khởi đầu, không phải chuẩn bắt buộc: điều chỉnh theo game và ghi token vào Design System. **Phân loại theo cơ chế quan sát được trong gameplay/source, không theo theme hay tên game**; chưa chắc thì ghi "cần xác nhận với GD/build" và hỏi. Tên nhóm khớp [presets monetization](../../monetization/references/presets/index.md) khi có. Số px theo đơn vị thiết kế. Bằng chứng và nguồn: `docs/game-ui-research-2026.md`. Chạy [mục 1](#1-concept-fit-ui-phải-thuộc-về-thế-giới-game) trước: playbook quyết định bố cục, concept quyết định chất liệu.

### Nguyên tắc chung
- Mục tiêu chạm hay dùng ≥44 pt, menu ≥28 pt; chữ ≥11 pt; tối đa 5–6 điều khiển hiện cùng lúc; khoảng cách giữa nút quan trọng ngang kích thước.
- Điều khiển chính gần ngón cái dưới; điều khiển phụ/menu ở trên; joystick nổi (xuất hiện nơi ngón chạm). Ẩn hoặc thu gọn nav khi đang chơi; hint và tên màn là transient, tự ẩn.
- Mở dần tính năng theo tiến độ thay vì hiện hết từ phút đầu.
- Mỗi màn một CTA chính lớn nhất. Quảng cáo là CTA thứ cấp: thưởng hiển thị trước, có nhãn Ads, no-fill thì hiện unavailable/disable, không giấu icon Ads (xem [ads](../../monetization/references/ads.md)).
- Chừa vùng dành riêng của nền tảng (capsule, safeArea, dải playable) theo [layout](layout.md).

### Nhóm
- **Action-RPG / simulator lai (hub + combat):** joystick nổi trái; Attack lớn nhất (khởi điểm 88–96), Jump/Special nhỏ hơn xếp cung; HUD trên ≤9% chiều cao; nav chỉ ở hub; so chỉ số với mức đề xuất bằng màu **và** icon; popup nhân vật: chân dung lớn, viền theo rarity, Equip là nút thật, Equipped có badge.
- **Physics / launcher:** thao tác kéo trực tiếp trên cảnh; HUD tối giản (đạn, mạng, sao); Pause: Resume lớn nhất, ad là chip riêng; thắng ấm + celebration, thua tông lạnh, không dùng chung ribbon.
- **Walk-around tycoon** (preset `walk-around-tycoon`): tiền ở trên-trái; joystick nổi; ad là pad/cổng có nhãn trong thế giới hoặc nút gọn; popup thưởng reward-first: icon + số lượng nổi, nút ad nhỏ hơn, hàng khoá là trạng thái khoá chứ không phải nút ad xám.
- **Puzzle / rescue:** HUD level + retry + settings; hint có nhãn Ads và thưởng rõ; lưới level theo thế giới (đường nối, bản đồ), không ô tròn chung chung; nhân vật phản ứng cảm xúc theo tình huống.
- **Crowd/gate runner, merge-launch, merge-battle arena, combat racing:** dùng recognition signals và placement trong [presets](../../monetization/references/presets/index.md); phần bố cục HUD theo nguyên tắc chung ở trên. Chưa có bằng chứng nghiên cứu riêng cho các nhóm này.

## 3. Chất lượng thị giác: icon, nền, nhân vật, rubric

Ngưỡng nào ghi `[khởi điểm]` là điểm bắt đầu cần playtest; còn lại có nguồn trong `docs/game-ui-research-2026.md`.

### Icon
- Icon là silhouette cộng một gợi ý. Tô đen 100% mà vẫn nhận ra là qua. Giữ một đặc điểm chủ đạo, bỏ chi tiết mảnh. Khe/nét tối thiểu 2 px ở cỡ hiển thị thật.
- Tác giả ở 2–4× kích thước thật, scale số nguyên. Đo **bên trong slot** (viền rarity, bevel, padding ăn vài px), không đo ô ngoài.
- Cùng hướng sáng, góc nhìn, độ dày và màu viền, canvas và safe area cho cả bộ. Viền tối tách icon khỏi ô `[khởi điểm: 2–4 px ở 128 px]`.
- Tương phản icon–nền ≥3:1. Kiểm trên cảnh sáng nhất và tối nhất, thang xám, ở cỡ thật (32/48/64), rồi để người chưa thấy gọi tên (cold naming).
- Mã màu chức năng trong cùng một họ chất liệu (tăng/nâng cấp, chiến đấu, di chuyển, hiếm) thay vì cùng một hue; không dùng màu làm thông tin duy nhất.
- Alpha sạch: kiểm RGB sót ở alpha gần 0 (halo/chấm màu), composite trên nền tối **và** sáng. Cách sửa: bleed màu thân ra vùng alpha thấp rồi xoá alpha rất thấp.

### Asset AI (ImageGen)
Dùng `skills/model-3d/scripts/gen-image.mjs` (ảnh `--ref` đầu tiên là ảnh được chỉnh) hoặc công cụ đã chọn ở gate. Concept cả màn làm ref → sheet icon theo lô nhỏ cùng style ref, hướng sáng, góc nhìn, viền → tách nền (sinh trên nền key đơn sắc không có trong icon, tách và despill) → đo slot-interior, 3:1, thang xám, cold naming. Ảnh concept chỉ minh hoạ hình học; triển khai theo rect nguồn.

### Nền, title, nhân vật
- **Value structure** (thang 0–100, light-on-dark, `[khởi điểm]`): nền xa 15–35, midground 25–50, mặt phẳng chơi 20–40, props 45–75, nhân vật 55–90, interface 30–70. Tương phản cục bộ tối thiểu: nhân vật–tường ≥15, nhân vật–sàn ≥12, interactable–bề mặt ≥12, interface–nền ≥20; cặp chạm nhau chênh <10 là fail. Xa nhạt, ít bão hoà hơn.
- Test: ảnh ở kích thước thật có HUD (cảnh bận nhất, tối nhất, nhiều UI nhất, combat, màn đầu) → thang xám/blur → mặt phẳng chơi và nhân vật vẫn nổi.
- Title: lớp từ sau ra trước (nền, hiệu ứng, nhân vật, logo, menu); logo, nhân vật, nền tạo riêng, phần tử trong suốt; vùng cấm theo nền tảng ([layout](layout.md)). Logo là xử lý riêng theo Concept DNA. Mở rộng nền cho 9:16–9:21.
- Nhân vật: silhouette tô đen nhận ra; hình tròn = thân thiện, vuông = vững, tam giác = nhanh/nguy hiểm, có thể pha trộn; rim light cùng hướng ánh sáng cảnh; crop an toàn theo tỷ lệ; chừa vùng trống cho logo/CTA.

### Rubric trước khi giao Artist (0–5, Concept fit ×2)
1. Concept fit · 2. Readability · 3. Phân cấp (1 CTA chính) · 4. Che gameplay · 5. Công thái học ngón cái · 6. Nhất quán · 7. Phản hồi/juice (chuyển động chấm bằng skill [vfx](../../vfx/workflow.md), không chấm từ ảnh tĩnh) · 8. Trung thực monetization.

**Blocker (đo được, không thương lượng):** ≤5–6 điều khiển hiện cùng lúc; chạm hay dùng ≥44 pt, menu ≥28 pt; chữ ≥11 pt; tương phản chữ 4.5:1 (chữ lớn/inactive 3:1) đo ở vùng nền xấu nhất; không phần tử tương tác trong vùng capsule, dải playable, ngoài safeArea; icon qua test tô đen + thang xám; nhãn Ads + thưởng hiển thị trước + trạng thái unavailable.

Mục ≤2 là blocker; tổng <70% thì xem lại hướng thay vì chỉnh chi tiết. **Chấm cả bản gốc và bản đề xuất**: nếu điểm gần như không đổi thì đề xuất chưa đủ thay đổi. Điểm là phán đoán từ ảnh/build, ghi kèm bằng chứng và để Artist hiệu chuẩn.
