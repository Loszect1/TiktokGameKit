# UI/UX game mobile theo cơ chế + hợp concept (2026-12-31)

Mục đích: cho `ui-reskin` một chuẩn thẩm mỹ + UX đo được, và một cách làm UI **thuộc về thế giới của game** thay vì bộ khung chung. Bản rút gọn dùng trong quy trình: `skills/ui-reskin/references/ui-quality.md`.

## 0. Cách đọc

| Nhãn | Nghĩa | Dùng làm blocker? |
|---|---|---|
| `[V]` | Đã mở và đọc trang nguồn (mục 11) | Có |
| `[M]` | Đo bằng pixel trên ảnh người dùng gửi (khung 390×844, quy 1:1 ra px; cách đo ở mục 9) | Có |
| `[R]` | Luật nội bộ của repo GameKit (`monetization/references/ads.md`, `presets/index.md`…) | Có |
| `[H]` | Phán đoán/heuristic của người viết, cần Artist hoặc playtest xác nhận | Không |

Điểm rubric ở mục 8 là **đánh giá có căn cứ từ ảnh tĩnh**, không phải số đo. Nền tảng đích (TikTok Mini Games hay playable ad hay Android) **chưa được xác nhận cho từng game**; mọi ràng buộc nền tảng ở mục 1 là có điều kiện.

## 1. Ràng buộc nền tảng (đứng trước mọi quyết định bố cục)

- **TikTok Mini Games** `[V]`: nút capsule nằm ở góc **trên-phải**; `TTMinis.game.getMenuButtonBoundingClientRect()` trả `width, height, top, right, bottom, left` (px, gốc trên-trái). Doc không nêu kích thước mặc định → **phải đo lúc chạy**, không hard-code. `getSystemInfo` có `safeArea` và `statusBarHeight` từ SDK 0.2.0 (TikTok 42.8.0); doc dặn "kiểm tra có tồn tại trước khi dùng; nếu không, dùng layout dự phòng đã test" → thiết kế phải có **layout dự phòng khi thiếu `safeArea`**.
- **Acceptance TikTok** `[V]`: không màn đen/trắng, "UI/game interface is fully displayed", tương thích nhiều thiết bị, quảng cáo thưởng không ảnh hưởng trải nghiệm chơi. Trang không có quy định về safe area/kích thước nút.
- **Quảng cáo TikTok** `[V]`: rewarded (bắt buộc có) và interstitial (từ TikTok 42.9.0; phải kiểm tra API, nếu không có thì **ẩn placement hoặc hiện phương án không-quảng-cáo**).
- **Playable ad (Unity)** `[V]`: dải **trên và dưới** màn hình dành cho countdown, nút đóng, UI consent của mạng; **không đặt text, nút, nội dung tương tác ở đó**; cấm nút đóng/UI hệ thống giả; CTA mở store chỉ sau khi người chơi tương tác; <5 MB; cần cả dọc và ngang.
- **Hệ quả cho 4 game** `[M]+[H]`: nút Pause của Sapwheel (≈26×26 px, góc trên-phải) và nút SUPPLIES của Aurora (104×49 px, trên-phải) nằm trong vùng thường bị capsule chiếm; nút Settings của Starline cũng ở trên-phải. Quy tắc đề xuất: chuyển điều khiển phụ sang **trên-trái**, chừa rect capsule đọc từ API.

## 2. Phương pháp Concept DNA + cổng concept-fit

**Vấn đề** `[M]`: 4 bộ UI hiện có đều đúng kỹ thuật nhưng là khung chung — panel phẳng, nút bo tròn đồng nhất. Starline dùng popup kem–vàng và nút viên kẹo giống Candy Fort trên nền vũ trụ tím; các bản "Proposal/Mockup" gần như không khác bản gốc vì chỉ đổi glyph icon hoặc nền, không đổi chất liệu khung.

**Bằng chứng ngành**
- Roblox `[V]`: màu theme có chức năng, icon có thể khác shape 3D nhưng phải bổ sung thế giới; không dựa riêng vào màu (mù màu); **"dễ đọc quan trọng hơn đẹp"**; phân cấp primary/secondary/tertiary.
- Beastieball `[V]`: một motif hình (hình bình hành, "sporty") + palette chỉ mục + hoạ tiết cuộn nhẹ, dùng cho **mọi** thứ; cảnh báo ý tưởng quá khó truyền đạt qua UI là thừa.
- UI art bible `[V]`: pillars (thường gồm accessibility), tham chiếu, theme/lore (diegetic hay không), màu có nghĩa, typography, shape, iconography, states, motion, spacing, "beautiful corners"; giữ ngắn.
- Royal Match `[V]`: nhân vật vua ở đầu màn hình phản ứng theo tình huống; tài nguyên bay từ nơi nhận tới ô chứa; hub chỉ 2 hành động chính; animation truyền đạt trạng thái thay chữ. (Trang Game UI Database trả 403, không dùng làm bằng chứng vật liệu.)

**Concept DNA** (lập trước khi trích reference ở bước 2; hướng dẫn ở `reference-assets.md` vì workflow bước 1–4 bị test ghim mã băm): bối cảnh/thời đại · 3–5 chất liệu có thật trong thế giới · motif hình · mood + ánh sáng · người chơi · động từ gameplay → ánh xạ sang: chất liệu khung, hình nút, font title, palette (neo vào cảnh), hoạ tiết viền, kiểu icon, hiệu ứng mở popup/nhấn.

**Cổng concept-fit** (áp lên từng concept ở bước 3): (1) chất liệu/hình có trong thế giới game? (2) che logo, nhìn riêng UI có đoán được thể loại + bối cảnh? (3) palette neo vào cảnh + đúng 1 màu nhấn cho hành động/thưởng? (4) khung có trùng game khác trong bộ sản phẩm không (chỉ tái dùng layout/logic, không tái dùng skin)? (5) title/logo có xử lý riêng? **Quyền phủ quyết của khả năng đọc**: concept hợp thế giới nhưng làm chữ/icon/nút vi phạm mục 8 thì bị loại.

**Luật 3 concept** (bổ sung cho cổng 0.1.6): 3 concept phải khác nhau về **chất liệu khung + shape + font**, không chỉ palette hay glyph icon; vẫn giữ bố cục, vị trí, số phần tử như luật cổng.

### Concept DNA đề xuất (chờ Artist duyệt)

| Game | Chất liệu thế giới | Motif | Khung / nút | Màu nhấn duy nhất |
|---|---|---|---|---|
| Aurora Bowfishing | gỗ ván phủ tuyết, dây thừng, băng mờ, kim loại xỉn | cung/tên/cá, bông tuyết | biển gỗ treo dây, viền tuyết; ô băng cho inset; nút gỗ sáng | cam đèn lồng (tiền/thưởng) |
| Starline Sanctuary | kính mờ tím–xanh đêm, ánh sao, tinh vân | chòm sao, trăng khuyết | panel kính viền sao; nút phát sáng mềm; thua = tông lạnh lavender, thắng = vàng sao | mint (CTA chính) |
| Sapwheel | gỗ, đồng thau, đinh tán, bánh răng phế liệu | bánh răng, đinh tán | tấm gỗ–đồng thau 9-slice; header khắc; giữ bộ icon vàng–xanh | cam gỉ (chiến đấu) |
| Candy Fort | bánh quy, kẹo, kem | sọc kẹo, bánh răng cưa | giữ hướng hiện tại | đỏ kẹo |

## 3. HUD, điều khiển, progressive disclosure

- **Cỡ chạm** `[V]` Apple: nút hay dùng ≥44×44 pt, menu ≥28×28 pt; di chuyển bên trái, camera bên phải; nút hay dùng gần ngón cái, tránh vùng joystick; điều khiển phụ (menu) ở trên; ẩn/hiện điều khiển theo ngữ cảnh; trạng thái nhấn thấy được cả khi ngón che; dùng biểu tượng thể hiện hành động. Menu phải hợp nhiều tỷ lệ (16:10, 19.5:9, 4:3).
- **Mật độ** `[V]` Epic: tối đa **5–6 điều khiển** hiện cùng lúc; joystick **động** (xuất hiện nơi ngón chạm). Wandr `[V]`: khoảng cách quan trọng ngang kích thước; phản hồi chạm không đặt dưới ngón; HUD phình ra theo từng event nếu không kiểm soát.
- **Archero/Habby** `[V]`: joystick sinh nơi chạm, bắn tự động; home bắt đầu tối giản, mở dần tính năng nhiều ngày ("drip-feed"). Apple onboarding `[V]`: dạy từng bước, bắt đầu ngay khi mở app, hoãn tác vụ không thiết yếu.
- **Cỡ chữ** `[V]`: Apple iOS tối thiểu 11 pt; Epic: dưới 18 pt đọc kém trên điện thoại. Đề xuất `[H]`: chữ chức năng ≥12 pt, số/tiêu đề quan trọng ≥16–18 pt. **Tương phản** `[V]` Xbox: 4.5:1 chữ thường, 3:1 chữ lớn/inactive; đo ở vùng nền **xấu nhất** sau chữ; chữ trên cảnh động cần viền hoặc nền đặc; không dùng màu làm thông tin duy nhất.

## 4. Popup, kết quả, thưởng, quảng cáo

- Thưởng nêu **trước** quảng cáo, opt-in, không ép, chỉ hiện nút khi quảng cáo đã tải, đáng ~30 giây, có giới hạn tần suất `[V]`. Chỗ hợp lý: hồi sinh ở màn thua, nhân đôi ở màn thắng, mở rương, bỏ chờ `[V]`.
- Luật repo `[R]`: có nhãn/biểu tượng Ads rõ; thưởng hiển thị trước; **không giấu icon Ads để nút trông như miễn phí**; no-fill → trạng thái "unavailable"/disable; Continue/Next/Home luôn miễn phí.
- Khoảnh khắc thưởng ≈400 ms `[V]`: xác nhận lúc nhấn (t=0), giá trị hiện ≈80 ms, số chạy ≈140 ms; dải 60–150 ms là "phản hồi mà vẫn đọc được". Royal Match `[V]`: tài nguyên bay tới ô chứa. Happy Glass `[V]`: xu bay vào bộ đếm, nút có animation nhấn, mặt cốc đổi theo mức nước, 1–3 sao, bấm Start nhảy thẳng vào màn.
- Thắng/thua `[H]`: thắng ấm/vàng + celebration; thua tông lạnh, **không dùng chung ribbon**; mỗi màn 1 CTA chính lớn nhất; nút ad là chip thứ cấp tách khỏi điều hướng.

## 5. Icon + pipeline asset AI

- **Quy tắc** `[V]` Makko: icon là silhouette + gợi ý; tô đen 100% còn nhận ra là qua; mắt đọc viền ngoài → lỗ lớn → màu; khe/nét tối thiểu 2 px thật; tác giả ở 2–4× kích thước thật, scale số nguyên; đo **bên trong slot** (viền rarity/bevel/padding ăn vài px); cùng hướng sáng, góc nhìn, độ dày–màu viền, canvas + safe area; tương phản ≥3:1 (WCAG 1.4.11); test trên cảnh sáng nhất/tối nhất, grayscale, và "người lạ gọi tên".
- **Bộ icon vàng–xanh** `[M]`: sheet 16 icon 1254×1254 RGBA. Thân icon có alpha ≈250–253 (không phải 255). **23.216 px đỏ-trội chỉ có alpha 1–8/255**, trong đó 3.762 px nằm cách thân icon >12 px; không có px đỏ-trội nào ở alpha ≥9 ngoài thân icon. Tức là dư RGB đỏ còn sót của matte/key ở alpha gần 0: vô hình khi alpha-composite đúng, nhưng hiện thành chấm đỏ ở trình xem không composite đúng hoặc trên nền đen (chấm đỏ trong ảnh người dùng gửi có thể do trình xem). Cách sửa `[H]`: bleed màu thân ra vùng alpha 0–8 rồi xoá alpha <9; kiểm composite trên nền tối **và** sáng ở cỡ thật. Render ở 32/48/64 px trên nền xanh đậm và kem: silhouette vẫn phân biệt được cặp lớn (chest, calendar, film, trophy) nhưng 16 icon **cùng một hue vàng** nên bấm nhầm theo màu; chi tiết mảnh (lá, đinh, ngón tay) mất ở 32 px. Đề xuất `[H]`: giữ chất liệu, thêm màu chức năng (xanh lá = tăng/nâng cấp, cam/đỏ = chiến đấu, xanh dương = di chuyển/bản đồ, tím = hiếm), dày viền tối, giản lược chi tiết.
- **Pipeline** `[H]` (dùng `skills/model-3d/scripts/gen-image.mjs`; ảnh `--ref` đầu tiên là ảnh được chỉnh): ảnh concept cả màn làm ref → sheet icon theo lô nhỏ cùng style ref/hướng sáng/góc nhìn/viền (Scenario `[V]` cũng dùng ref + lô nhỏ) → tách nền: sinh trên nền key đơn sắc không có trong icon, tách + despill → kiểm halo trên nền tối **và** sáng ở cỡ thật → đo slot-interior, 3:1, grayscale, cold naming. Ảnh concept chỉ minh hoạ hình học; triển khai theo rect nguồn.
- Font `[H]`: dùng font có license rõ (ưu tiên OFL), không dùng font độc quyền của game khác; kiểm license trước khi đưa vào build.

## 6. Ảnh nền, title, nhân vật

- **Value structure** `[V]`: mỗi lớp một dải value (thang 0–100, light-on-dark): nền xa 15–35, midground 25–50, mặt phẳng chơi 20–40, props/interactable 45–75, nhân vật 55–90, interface 30–70; khoảng cách tâm dải 5–15 điểm. Tương phản cục bộ tối thiểu: nhân vật–tường ≥15, nhân vật–sàn ≥12, interactable–bề mặt ≥12, interface–nền ≥20; cặp chạm nhau chênh <~10 là fail. Perspective khí quyển: xa 60% haze, giữa 25%, mặt chơi 0%. Test: 5 screenshot ở kích thước thật có HUD (phòng bận nhất, tối nhất, nhiều UI nhất, combat, màn đầu) → grayscale → nhìn 2 giây xem mắt rơi đâu → lần theo silhouette nhân vật → eyedropper các cặp chạm → xem góc cuối. (Các ngưỡng là của một nguồn; coi là điểm khởi đầu.)
- **Title** `[V]/[H]`: lớp từ sau ra trước: nền → hiệu ứng → nhân vật → logo → menu; logo tạo riêng, nền trong suốt; vùng cấm theo **nền tảng** (mục 1) thay vì con số cố định. Backdrop cực quang + hồ băng của Aurora (mockup) đúng hướng `[M]` nhưng một mình không sửa lỗi khung lạc concept; title hiện tại chỉ là chữ trên nền phẳng, nút PLAY 130×54 px (33% chiều ngang).
- **Nhân vật** `[V]` Pixune: tròn = thân thiện/ấm, vuông = mạnh/vững, tam giác = nguy hiểm/nhanh; silhouette tô đen để kiểm; kết hợp hình để pha tính cách. `[H]`: pose đọc được silhouette, rim light cùng hướng ánh sáng cảnh, crop an toàn 9:16–9:21, chừa vùng trống cho logo/CTA, tách lớp nhân vật/logo/nền.

## 7. Phân loại theo cơ chế (bám `monetization/references/presets/index.md`)

Nguyên tắc `[R]`: phân loại theo **cơ chế quan sát được**, không theo theme/tên. Dưới đây là tín hiệu thấy trên ảnh; chưa chắc → ghi "cần xác nhận với GD/build".

| Game | Tín hiệu quan sát `[M]` | Nhóm tạm | Độ chắc | Preset repo |
|---|---|---|---|---|
| Sapwheel | hub có Heroes/Pets/Rebirth/Worlds/Daily; combat có MOVE + SPECIAL/JUMP/ATTACK; "power per hit", trophies, level 1/10, boss + crowd, "Recommended 125" | action-RPG/simulator lai | trung bình | chưa khớp preset nào |
| Candy Fort | đạn (kẹo) "AMMO GONE", 3 tim, sao, điểm, chọn "FORT", pháo đài | physics/launcher siege | trung bình–cao | không |
| Aurora Bowfishing | số tiền, "DRAG TO MOVE", "BUILD YOUR HARBOR", giao cá/steak/súp, mở "soup district", SUPPLIES (ad) | walk-around tycoon | trung bình–cao (cơ chế bắn cung chưa thấy) | `walk-around-tycoon` |
| Starline Sanctuary | level 3/150, hint (+1 HINT), revive 2/10 s, "ROBOT HIT", sao, level khoá có ad | puzzle/rescue-platform | thấp–trung bình | không |

### Playbook khởi điểm theo nhóm `[H]` (ngoài các điểm `[V]` ở mục 3–4)

- **Action-RPG/simulator lai:** joystick nổi; Attack lớn nhất, nút phụ vòng cung; HUD gọn; nav chỉ ở hub, mở dần; popup nhân vật có khung rarity + Equip là nút thật.
- **Physics/launcher:** thao tác kéo trực tiếp; HUD tối giản (đạn, tim, sao); Pause: Resume lớn nhất; ad là chip riêng.
- **Walk-around tycoon:** tiền ở trên-trái; điều khiển 1 ngón (joystick động); ad dạng **pad/cổng có nhãn trong thế giới hoặc nút gọn**, thưởng hiển thị trước `[R]`; phần thưởng là tâm điểm, CTA ad là thứ cấp.
- **Puzzle/rescue:** HUD level + retry + settings; hint có nhãn Ads và giá/thưởng rõ; thua = tông lạnh; lưới level theo thế giới.

## 8. Rubric đo được + chấm 4 game

**Chỉ báo kiểm tra nhanh (blocker nếu vi phạm):** ≤5–6 điều khiển hiện cùng lúc `[V]`; mục tiêu chạm ≥44 pt, menu ≥28 pt `[V]`; chữ ≥11 pt `[V]`; tương phản 4.5:1/3:1 ở vùng nền xấu nhất `[V]`; không phần tử tương tác trong vùng capsule/dải playable/ngoài safeArea `[V]`; 1 CTA chính/màn `[H]`; nhãn Ads + thưởng hiển thị trước + trạng thái unavailable `[R]`; icon qua test tô đen + grayscale + slot-interior `[V]`.

**8 tiêu chí (0–5; Concept fit ×2):** 1 Concept fit · 2 Readability · 3 Phân cấp · 4 Che gameplay · 5 Công thái học ngón cái · 6 Nhất quán · 7 Phản hồi/juice · 8 Trung thực monetization. Ngưỡng: mục ≤2 là blocker; tổng <70% thì xem lại hướng thay vì chỉnh chi tiết.

| Tiêu chí | Sapwheel gốc | Aurora gốc | Aurora mockup | Starline gốc | Starline proposal | Candy Fort gốc | Candy Fort concept |
|---|---|---|---|---|---|---|---|
| 1 Concept fit (×2) | 2 | 1 | 1 | 1 | 1 | 4 | 4 |
| 2 Readability | 3 | 3 | 3 | 3 | 3 | 3 | 4 |
| 3 Phân cấp | 2 | 2 | 2 | 3 | 3 | 2 | 4 |
| 4 Che gameplay | 2 | 3 | 3 | 4 | 4 | 4 | 4 |
| 5 Ngón cái | 2 | 3 | 3 | 3 | 3 | 3 | 4 |
| 6 Nhất quán | 3 | 3 | 3 | 3 | 3 | 4 | 4 |
| 7 Juice | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| 8 Monetization | 3 | 2 | 3 | 3 | 3 | 3 | 4 |
| **Tổng /45** (đã nhân đôi tiêu chí 1) | **21** (47%) | **20** (44%) | **21** (47%) | **23** (51%) | **23** (51%) | **29** (64%) | **34** (76%) |

Rubric phải phân biệt được "gốc" với "đề xuất": **Starline proposal = gốc (23 = 23)** và **Aurora mockup chỉ hơn gốc 1 điểm (21 so với 20)** → hai đề xuất đó chưa giải quyết vấn đề cốt lõi (khung lạc concept); Candy Fort concept hơn gốc 5 điểm (34 so với 29) nhờ phân cấp nút và chữ lớn hơn, và là bản duy nhất qua ngưỡng 70%. Điểm là phán đoán từ ảnh tĩnh, cần Artist hiệu chuẩn.

## 9. Số đo trên ảnh người dùng `[M]`

Ảnh Sapwheel và Aurora là khung 390×844 (1:1); Starline quy từ tile 228 px về 390 (×1.71); Candy Fort đo tỉ lệ trong khung 317×685. Đo bằng Python (PIL + numpy): mặt nạ màu viền vàng/xanh + thành phần liên thông; script không lưu trong repo.

| Phép đo | Kết quả |
|---|---|
| Sapwheel — chồng HUD trên (combat) | 3 khối: viền ngoài y=3–127, phần nền y=5–122 → **120–125 px = 14,2–14,8%** chiều cao |
| Sapwheel — nút SPECIAL/JUMP/ATTACK | mỗi nút **39×38 px**, cách nhau 2–3 px, sát nhau ở góc dưới-phải |
| Sapwheel — thanh nav 6 tab | mỗi tab **56×39 px**, y=800–838, ngay dưới cụm hành động (khoảng cách dọc ≈20 px) và vẫn hiện trong combat |
| Sapwheel — nút Pause | ≈**26×26 px** (dưới 44 pt) |
| Sapwheel — nhãn nav | cap-height **6 px** (≈ font 8–9 px, dưới sàn 11 pt `[H]` quy đổi); tương phản chữ kem/nền = **9,96:1** (đạt) |
| Sapwheel — ô joystick | hộp cố định ≈70×70 px (không phải joystick nổi) |
| Aurora — nút "Watch ad" | 3 nút xanh **104×44 px** y=283/344/404 (+1 nút thứ 4 disabled) → 3 CTA ngang hàng lấn át dòng thưởng |
| Aurora — SUPPLIES | **104×49 px**, trên-phải (x=272–375, y=12–60) |
| Aurora — PLAY (title) | **130×54 px** (33% chiều ngang), y=496–549 |
| Starline — NEXT (màn thắng) | ≈215×39 px (55% chiều ngang); PLAY title ≈236×47 px (61%); RETRY/REVIVE/HOME chưa đo, nhìn bằng mắt nhỏ hơn |
| Candy Fort — pause | 2 nút xanh đo được **50% chiều ngang × 3,8% chiều cao** (RESUME, AD +1 CANDY); 3 nút nâu còn lại (RESTART, FORTS, SETTINGS) cùng kích thước theo mắt → 5 nút xếp dọc cùng cấp |
| Icon sheet | xem mục 5 |

## 10. Bản đề xuất theo game (chờ Artist duyệt)

Quy ước: ô 3×3 = (trên/giữa/dưới) × (trái/giữa/phải); "CAP" = vùng capsule TikTok (đọc từ API). Mọi kích thước là điểm khởi đầu `[H]` cần playtest, trừ ngưỡng `[V]`.

### 10.1 Sapwheel (action-RPG lai)
- **Lỗi** `[M]`: HUD 14,8%; 3 nút hành động 39 px; nav còn trong combat; Pause 26 px ở vùng CAP; nhãn nav ≈8–9 px; hint thường trực; khung panel phẳng chưa theo concept; popup lodge: "EQUIP" là chữ, chân dung nhỏ, thiếu khung rarity.
- **Bản tốt nhất:** một dải trên ≤9% chiều cao: `[Pause 44]` `[Power chip]` `[Trophies chip]`, chừa CAP bên phải; thanh tiến độ mảnh dưới dải; tên world/hint/mục tiêu là **transient** (hiện ~3 giây rồi ẩn, hint chỉ 3 lần đầu); ẩn nav trong combat. Dưới-trái: joystick **nổi** (vùng chạm 45% chiều ngang × 40% chiều cao, vẽ khi chạm). Dưới-phải: **ATTACK ≈88–96 px**, JUMP và SPECIAL 56 px xếp cung phía trên-trái; tổng điều khiển hiện: Pause + Attack + Jump + Special + joystick = 5 `[V]`. Hub: tab mở dần theo tiến độ `[V Habby]`, mỗi tab ≥48 px cao, nhãn ≥11 pt. So "Recommended" với "Power": số đỏ khi thiếu, xanh khi đủ, kèm icon (không chỉ màu).
- **Khung:** gỗ–đồng thau–đinh tán, header khắc, 9-slice; icon giữ chất liệu vàng + màu chức năng; Attack = cam gỉ (màu nhấn duy nhất của combat).
- **Popup Guardian lodge:** thẻ ≥ 2 cột, chân dung ≥96 px, viền theo rarity, "Equipped" = badge + viền sáng, "Equip" = nút 44 px; chỉ số dạng icon + số.

```
COMBAT 390x844                         HUB (nav chỉ ở hub)
+----------------------------------+   +----------------------------------+
|[II][⚡ 125][🏆 0]  ......  [CAP] |   |[II][⚡ 125][🏆 0]  ......  [CAP] |
|----------- level 1/10 ----------|   |                                  |
|      (mục tiêu chip, 3 giây)     |   |        hero + pets (cảnh)        |
|                                  |   |                                  |
|        vùng chơi (trống)         |   |                    [SUPPLIES]    |
|                                  |   | [Heroes][Pets][Worlds][Daily]    |
|   (joystick nổi)    [JUMP][SPC]  |   +----------------------------------+
|                         [ATTACK] |
+----------------------------------+
```

### 10.2 Aurora Bowfishing (walk-around tycoon)
- **Lỗi** `[M]`: khung navy phẳng; 3 CTA ad 104×44 cùng cỡ cạnh tranh thưởng; hàng 4 là nút ad bị disable thay vì trạng thái khoá; SUPPLIES ở vùng CAP; "DRAG TO MOVE" chữ lớn xám trên nền tuyết `[H]`; title chữ phẳng.
- **Bản tốt nhất:** popup = biển gỗ treo dây, viền tuyết; mỗi hàng: **icon 40 px + số lượng 18 pt đậm** (tâm điểm), CTA "Watch ad" là chip nhỏ có glyph Ads + nhãn thưởng cạnh nút `[R]`; hàng khoá: icon khoá + "Mở soup district" (không phải nút ad xám); nút đóng "X" 44 px ở góc popup; dòng "Optional rewards – keep playing for free" giữ `[R]`. SUPPLIES chuyển sang trên-trái dưới ô tiền, hoặc thành pad quảng cáo có nhãn trong thế giới `[R]`. "DRAG TO MOVE" thành hint tay một lần, tắt sau lần kéo đầu `[V Apple]`.
- **Title:** giữ backdrop cực quang + hồ băng; logo "AURORA BOWFISHING" khắc gỗ/băng có motif cung–tên–cá; PLAY gỗ sáng viền cam đèn lồng, rộng ≥50% chiều ngang, ở 1/3 dưới, tránh dải playable `[V]`.

```
REWARD POPUP (biển gỗ)
+-----------------------------[X]--+
|        REWARD SUPPLIES           |
| [💵]  +15 cash        [▶ Ads]   |
| [🐟]  +2 raw fish     [▶ Ads]   |
| [🥩]  +3 steaks       [▶ Ads]   |
| [🍲]  +3 soup bowls   [🔒 Soup district] |
|  Optional rewards – keep playing |
+----------------------------------+
```

### 10.3 Candy Fort (physics/launcher)
- **Lỗi** `[M]`: 5 nút cùng cấp (mỗi nút 50% × 3,8%); thắng/thua cùng ribbon đỏ; "FORT STANDS!" trên màn hết đạn dễ hiểu ngược `[H]` (hỏi GD); HUD trên nhỏ `[H]`.
- **Bản tốt nhất:** Pause: RESUME full-width xanh lớn nhất; chip "▶ Ads +1 candy" riêng; hàng phụ 3 nút icon + nhãn (Restart, Forts, Settings) ≥44 px. Thắng: ribbon vàng + sao nảy + confetti, NEXT lớn nhất; thua: ribbon tông lạnh/trầm, RETRY lớn nhất, chip ad "+2 rockets" tách; coin/sao bay vào HUD `[V]`. Concept hiện tại đúng hướng icon-led, đã nâng phân cấp (điểm 34/45).

### 10.4 Starline Sanctuary (puzzle/rescue)
- **Lỗi** `[M]`: popup kem–vàng + nút viên kẹo bê từ Candy Fort; ribbon hồng "ROBOT HIT!" lạc tông; HOME/REVIVE nhỏ, ghost; Settings trên-phải (vùng CAP); lưới level là ô tròn chung chung; proposal chỉ đổi glyph.
- **Bản tốt nhất:** popup kính mờ indigo viền sao; thua = header lavender lạnh, thắng = vàng sao; REVIVE/NEXT/RETRY là CTA chính mint 215×39 → tăng chiều cao lên ≥48; HOME là icon 44 px; chip ad có nhãn "+1 hint"/"revive" `[R]`; Settings sang trên-trái; lưới level dạng bản đồ chòm sao (đường nối các nút level); nhân vật Starline phản ứng cảm xúc theo tình huống `[V Royal Match]`.

## 11. Nguồn đã đọc `[V]`

- TikTok: https://developers.tiktok.com/docs/en/mini-games-sdk-ui · https://developers.tiktok.com/docs/en/tiktok-minis-navigation-bar · https://developers.tiktok.com/docs/en/mini-games-sdk-system · https://developers.tiktok.com/docs/en/acceptance-testing-guidlines · https://developers.tiktok.com/docs/en/in-app-ads
- Unity playable: https://docs.unity.com/en-us/grow/acquire/creatives/playable/specifications
- Apple: https://developer.apple.com/design/human-interface-guidelines/game-controls.md · https://developer.apple.com/design/human-interface-guidelines/designing-for-games.md · https://developer.apple.com/app-store/onboarding-for-games/
- Epic Fortnite mobile: https://dev.epicgames.com/documentation/fortnite/designing-for-mobile-in-fortnite · Wandr: https://www.wandr.studio/blog/mobile-game-ui-design · Rewarded ads: https://aplusgamesstudio.com/blog/rewarded-ads-design
- Roblox: https://create.roblox.com/docs/tutorials/user-interface-design/choose-an-art-style (trang https://create.roblox.com/docs/production/game-design/ui-ux-design đã đọc nhưng không có số đo mobile)
- UI theme: https://www.gamedeveloper.com/art/deep-dive-developing-a-clear-and-consistent-visual-language-in-the-ui-of-beastieball · https://designcaitlin.substack.com/p/how-to-write-a-ui-art-bible
- Icon/giá trị/hình dạng: https://blog.makko.ai/game-icons-that-read-small/ · https://blog.makko.ai/item-icons-that-read-small/ · https://blog.makko.ai/value-structure-in-game-art/ · https://islandclass.org/2026/09/26/game-environment-art-layout-colour-layers/ · https://pixune.com/blog/shape-language-technique/
- Royal Match: https://funovus.com/blogs/royal-match-dominates-match-3-what-can-all-designers-learn · https://naavik.co/deep-dives/royal-match/
- Habby/Archero: https://mobilegamer.biz/the-design-secrets-powering-habbys-hit-machine/ · https://www.deconstructoroffun.com/blog/2019/8/9/why-archero-banked-25m-but-leaves-25m-hanging-hlx9n
- Khả năng tiếp cận: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 · https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102
- Phản hồi thưởng/asset AI/puzzle: https://dev.to/patilrb/the-reward-moment-is-the-product-43h6 · https://help.scenario.com/articles/4516993982-designing-icons-for-a-match-3-game · https://www.gamedeveloper.com/design/happy-glass-design-analysis

Đã thử nhưng **không dùng**: Medium (Mighty Bear) và Game UI Database (lỗi tải/403), h-idris và seeles (404), gamejuice (trang chờ), uxplanet (403), ironSource Medium (lỗi TLS), getgengui (chỉ mục lục).

## 12. Giới hạn và câu hỏi mở

- Chỉ có ảnh tĩnh; chưa chạy game. Mỗi khung trong ảnh Sapwheel/Aurora đo đúng 390×844 px nên được coi là chụp 1:1 từ viewport 390×844; đây là **suy luận từ kích thước**, chưa xác nhận với người chụp. Nếu ảnh đã scale, mọi số px ở mục 9 phải nhân lại.
- Chưa tìm được nguồn đọc được cho UI của arcade-idle/walk-around tycoon; playbook nhóm này là `[H]` + luật repo `[R]`.
- Vùng capsule thật chỉ biết lúc chạy; doc TikTok không có số kích thước.
- Điểm rubric (mục 8) và mọi kích thước ở mục 10 cần Artist/playtest hiệu chuẩn.
- Câu hỏi cho GD/Artist: nền tảng đích từng game? cơ chế thật của Aurora (bắn cung) và Starline? ý nghĩa chữ "FORT STANDS!" trên màn hết đạn? chấp nhận đổi chất liệu khung (vượt phạm vi "icons only") hay không?
