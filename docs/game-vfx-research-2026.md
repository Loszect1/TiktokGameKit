# Nghiên cứu VFX / effect trong game (2026)

Phục vụ skill `vfx` và bước phản hồi/juice của `ui-reskin`. Bản rút gọn dùng trong quy trình: `skills/vfx/references/`. Báo cáo này nói rõ cái gì đã kiểm chứng, cái gì là kinh nghiệm chung, và cái gì chưa biết.

## 0. Cách đọc

- `[V]` trang đã mở và đọc được nội dung. `[S]` chỉ có tóm tắt/snippet hoặc trang render phía client, không trích được nguyên văn. `[R]` luật có sẵn trong repo. `[H]` kinh nghiệm nghề chưa có nguồn đã mở: dùng làm điểm khởi đầu, cần playtest và Artist hiệu chuẩn.
- Chỉ `[V]` và `[R]` được làm lý do chặn (blocker). Con số `[H]` ghi `[khởi điểm]`.
- **Giới hạn lớn nhất:** chuyển động không thể đánh giá từ ảnh tĩnh. Các ảnh UI người dùng gửi không chứa hiệu ứng, nên phần "đề xuất theo game" ở §10 chỉ là hướng thiết kế, chưa có số đo và chưa được xem chạy. Muốn chấm VFX thật cần chuỗi frame hoặc video quay từ build đang chạy.
- Không tìm được nguồn đọc được cho: số hạt/số hệ thống hạt an toàn trên mobile, timing anticipation/dissipation cụ thể, paper gốc về juiciness (CHI PLAY 2019). Các chỗ đó để trống hoặc ghi `[khởi điểm]`, không điền số cho đẹp.

## 1. Hiệu ứng phục vụ gameplay trước, thẩm mỹ sau

- Riot `[V]`: hiệu ứng phải cho thấy điều quan trọng nhất ở thời điểm đó; nhiễu thị giác cộng dồn nhanh và làm khó phản ứng trong giao tranh; giữ nhiễu ở mức tối thiểu; skin không được phá "clarity parity" với bản gốc.
- Ba câu hỏi mỗi hiệu ứng phải trả lời được `[V]`: đây là gì, nó làm gì, tác động lớn cỡ nào.
- Kích thước tương ứng tầm quan trọng `[V]`: chiêu gây nhiều sát thương "bigger, brighter, more threatening, sharper shapes, more attention-grabbing timing". Riot chấm mức quan trọng 1–10 trong một "Visual Hierarchy document", tách riêng cho người chơi, đồng minh, kẻ địch.
- Màu theo chức năng `[V]`: hồi máu xanh lá và hình không đe doạ; khiên có đường chạy xuống; hất tung có yếu tố dọc mạnh; trói có vòng dưới sàn. Vùng ảnh hưởng chỉ hiện cho bên cần thấy để giảm nhiễu cho đồng đội.
- Ubisoft Toronto `[V]`: VFX là tín hiệu thời gian thực cho thành tích chiến đấu; spawn đúng thời điểm thì giao tranh mới "responsive"; màu bão hoà đậm làm nổi cú va chạm quan trọng; điểm sáng nhất nổi nhất trong môi trường tối nhất.
- 80.lv `[V]`: chia hiệu ứng đạn thành ba phần: cast, projectile, hit; "hot point" của đạn phải rõ và chính xác vì người chơi né/trúng theo nó; một burst tia lửa có thể tái dùng cho mọi burst bằng cách đổi vận tốc, màu, texture.
- **Áp dụng:** mỗi game lập bảng "VFX hierarchy" 1–10 cho từng sự kiện trước khi làm đồ hoạ; hiệu ứng ở mức thấp không được lấn át mức cao.

## 2. Giải phẫu và thời gian

Cấu trúc **anticipation → impact → dissipation** là nguyên tắc hoạt hình chung `[H]`; các trang đã mở không nêu số cho từng pha. Các con số có nguồn:

| Con số | Nguồn |
|---|---|
| Khung hit-effect ≈ 0,1 s (tác giả gọi là "my favorite"); "very fast", thu hút sự chú ý | 80.lv `[V]` |
| Hit-stop: sáu frame ở 60 fps = 0,1 s, "often less"; dừng càng lâu vật càng nặng; đổi theo từng đòn, trúng/chặn, đòn kết liễu | asidehouse `[V]` |
| Hit-stop 60–80 ms cho xác nhận quan trọng; demo dùng 90 ms; squash ≈420 ms; shake 600 ms (đây là ví dụ của một blog, không phải chuẩn) | valdemird `[V]` |
| Chuyển động UI trên mobile ≈300 ms; vào màn 225 ms; rời màn 195 ms; trên 400 ms bắt đầu chậm | Material m1 `[V]` |
| Khoảnh khắc thưởng ≈400 ms (xác nhận t=0, giá trị ≈80 ms, số chạy ≈140 ms) | báo cáo UI `docs/game-ui-research-2026.md` §4 |
| Haptic: keyclick 10–20 ms (Android); `vibrateShort` 15 ms, `vibrateLong` 400 ms (TikTok) | Android, TikTok `[V]` |

- Cảnh báo `[V]` (asidehouse): hit-stop quá nhiều làm game "sluggish"; nếu đòn nhẹ dừng bằng đòn kết liễu thì cả hai đều nhạt. Phải **phân bậc**.
- Hit-stop dùng cho game có va chạm/đòn đánh. Với tycoon/puzzle, thay bằng nhấn nhịp ngắn (pop, nảy) `[H]`.

## 3. Juice: bằng chứng và giới hạn

- Haptic juice (Singhal & Schneider, CHI 2021) `[V]`: 38 người chơi sáu phiên bản Breakout; có rung (juice thấp hoặc cao) cải thiện trải nghiệm so với không rung; **không khác biệt đáng kể giữa mức thấp và cao** ngoài độ biểu cảm của haptic.
- Juicy Text `[V]` (45 người): hạt là lựa chọn mặc định hợp lý cho truyền đạt thông tin; kết hợp chữ+hạt tăng engagement mà không hại hiệu suất.
- Paper gốc Hicks et al. (CHI PLAY 2019) **không đọc được** (403 và PDF hỏng). Một blog nêu con số "3.018 người chơi, bản không hiệu ứng hoặc hiệu ứng tối đa được chơi ít hơn bản vừa phải" chỉ là snippet `[S]`: không dùng làm căn cứ.
- **Kết luận có thể bảo vệ:** thêm feedback giúp, nhưng đã có dấu hiệu bão hoà và rủi ro lố. Vì vậy skill dùng nguyên tắc "đủ theo bậc quan trọng", không "càng nhiều càng tốt".
- Hiệu ứng là lớp có thể tắt `[V]` (valdemird): game vẫn chơi giống hệt khi gỡ hết hiệu ứng; hỗ trợ `prefers-reduced-motion`.

## 4. "Đẹp" có hệ thống

Phần lớn là kinh nghiệm nghề `[H]`; chỉ các ý có nhãn `[V]` ở §1 là có nguồn.

- **VFX Style DNA** suy từ Concept DNA của game (xem `skills/ui-reskin/references/ui-quality.md` mục 1): chất liệu có thật trong thế giới (gỗ, đồng, băng, kẹo, kính) quyết định hình hạt, màu lõi/viền, kiểu tan (khói, bụi, mảnh vỡ, lấp lánh). Hiệu ứng "chung chung" (vòng tròn sáng) là dấu hiệu lạc concept.
- **Cấu trúc lớp** cho một cú va chạm `[H]`: lõi sáng ngắn → viền bão hoà → mảnh/tia → khói hoặc bụi tan chậm → rung/hit-stop nhẹ. Mỗi lớp một mục đích, bỏ lớp nào không đổi được cảm nhận.
- **Value** `[H]`, khớp Ubisoft `[V]`: điểm sáng nhất của hiệu ứng ở đỉnh tác động, nền quanh nó tối hơn hoặc ít bão hoà hơn; phần tan có value thấp và bão hoà thấp để không giành chú ý.
- **Silhouette** `[V]` (Riot): hiệu ứng nhận ra được bằng hình khối chính/phụ; thử tô đen hiệu ứng để xem hình còn đọc được không `[H]`.
- **Tái dùng và màu theo vòng đời** `[V]` (80.lv): texture trắng-đen để đổi màu theo vòng đời trong hệ hạt, không vẽ lại khi đổi màu; một bộ burst biến thể bằng thông số.
- **Màu cảnh báo** `[H]`: chỉ dùng một màu nhấn cho "nguy hiểm" và một cho "thưởng"; không dùng màu làm thông tin duy nhất (đi kèm hình/âm).

## 5. Hiệu năng trên mobile

- Chi phí lấp pixel `[V]` (Unity 2018.3): "fillrate = screen pixels × shader complexity × overdraw"; giữ diện tích alpha-blend nhỏ; bỏ phần texel trong suốt hoàn toàn khỏi sprite; dùng atlas.
- Overdraw `[V]` (Android, thegamedev.guru): vẽ cùng một pixel nhiều lần là overdraw; trong suốt đắt hơn trên phần cứng mobile; hệ hạt xếp chồng tạo overdraw ở chỗ đông; nên tránh nhiều lớp trong suốt chồng nhau. Nếu không giảm được overdraw, **additive rẻ hơn alpha blend nhiều** (nêu là hướng dẫn, không phải số đo). Mốc tham khảo từ công cụ Nordeus được trích: mục tiêu ≈1x, tránh 2x, không quá 3x.
- Alpha test (cutout) vs alpha blend `[V]` (Android): test cho cạnh sắc, rẻ hơn nhưng răng cưa; blend đẹp hơn; "benchmark to see".
- Shader `[V]`: tránh phép toán đắt (pow, exp, log, sin, cos, tan) ở fragment; chuyển tính toán sang vertex khi được.
- Đo `[V]`: Unity overdraw view, RenderDoc "Quad Overdraw", Snapdragon Profiler.
- **Không tìm được nguồn đọc được cho số hạt hoặc số hệ thống hạt tối đa.** Các con số "200–500 hạt" thấy trên một blog chỉ ở mức snippet `[S]`. Skill yêu cầu ngân sách do **dự án** khai trong `runtime-budget.json` sau khi đo trên thiết bị đích, và script kiểm không đặt số mặc định.
- Phaser `[V]`: `lifespan` tính bằng ms; `frequency: -1` là chế độ nổ (explode), `>=0` là chế độ chảy; `quantity` là số hạt mỗi chu kỳ; `maxAliveParticles` giới hạn số hạt đang sống trên màn mà không dừng phát; `maxParticles` giới hạn tổng; `blendMode: 'ADD'`; `reserve` cấp trước hạt chết vào pool; `emitting` dừng phát nhưng hạt đang sống chạy tới hết `lifespan`; một số thuộc tính không cập nhật sau khi phát (`speed`, `lifespan`, `quantity`…). **Kiểm tra phiên bản Phaser đóng gói trong game**, vì API đổi giữa các bản.
- three.js `[S]` (trang docs render phía client): `InstancedMesh` với `setMatrixAt`, `setColorAt` và cờ cập nhật trên `instanceMatrix`/`instanceColor`; vật liệu hạt: `transparent`, `depthWrite: false`, `blending: THREE.AdditiveBlending`. Xác minh theo bản three.js đóng gói trong game trước khi dùng.

## 6. An toàn và tuỳ chọn

- **Nhấp nháy `[V]`:** WCAG 2.3.1 (mức A): không có nội dung nào nhấp nháy quá ba lần trong một giây, hoặc nằm dưới ngưỡng flash chung và flash đỏ. XAG 118: đổi độ sáng tương đối từ 10% trở lên, với phía tối hơn dưới 0,8; ngưỡng tần số xấp xỉ hơn ba lần/giây; flash đỏ tính khi một cực bão hoà đỏ (R/(R+G+B) ≥ 0,8). Hai nguồn nêu diện tích khác nhau (XAG ≈20% màn hình; WCAG qua accessibility.build ≈25% của trường nhìn 10°, ≈341×256 px CSS), nên skill dùng quy tắc chặt hơn: **không hiệu ứng nào nhấp nháy quá 3 lần/giây ở bất kỳ kích thước đáng kể nào**.
- Cách giảm `[V]` (XAG 118): giảm tương phản giữa phần sáng và tối nhất, giảm tần số, giảm diện tích, giảm bão hoà đỏ. Công cụ kiểm tra được nêu: Harding FPA; PEAT từ Trace Center.
- **Rung camera/blur/chuyển động `[V]` (XAG 117):** nên cho người chơi tắt rung camera, camera bobbing, motion blur; ví dụ Halo Infinite có thanh 0–100% cho blur. XAG dùng "should" nên đây là khuyến nghị; skill chọn làm blocker cho hiệu ứng có rung hoặc flash vì chi phí thấp.
- **Haptic `[V]`:** Apple: làm haptic tuỳ chọn, bổ trợ phản hồi khác, khớp cường độ/độ sắc với animation đi kèm, tránh lạm dụng. Android: ưu tiên "clear" và "rich" hơn "buzzy"; cường độ tương xứng tầm quan trọng và tần suất; thiết kế chung với hình và âm.
- **TikTok `[V]`:** `TTMinis.game.vibrateShort({ type })` với `type` là `heavy`, `medium` hoặc `light`, 15 ms; `vibrateLong` 400 ms; có callback `success`, `fail`, `complete`. Trang không nêu phiên bản SDK tối thiểu và không có fallback: **kiểm tra hàm tồn tại và bọc try/catch**. Âm thanh: `InnerAudioContext` và `WebAudioContext`; trang không nêu luật autoplay hay gián đoạn nên cần thử trên thiết bị.

## 7. Playbook theo cơ chế

Phân loại theo cơ chế quan sát được (cùng nguyên tắc `monetization/references/presets/index.md`), không theo theme. Chi tiết: `skills/vfx/references/playbooks.md`. Mọi giá trị trong đó là `[khởi điểm]`.

## 8. QA

- Bằng chứng VFX là **chuỗi frame hoặc video từ runtime thật** ở thiết bị đích, kèm số đo (số hạt sống, độ phủ màn hình, số lớp overdraw, draw call, thời gian frame so với bản gốc). Ảnh tĩnh và mockup không phải bằng chứng.
- `skills/vfx/scripts/check_vfx.py` kiểm các ràng buộc **khai báo** theo cùng cách `check_layout.py`: nhấp nháy ≤3/s, hiệu ứng có rung/flash phải có biến thể giảm, và mọi ngưỡng ngân sách do dự án khai. Script không phân tích video và không thay PEAT/Harding.
- Rubric 8 mục (§ `qa.md`): VFX fit · Đọc được gameplay · Phân bậc · Timing · An toàn/tuỳ chọn · Hiệu năng · Nhất quán style · Âm/haptic đồng bộ; mục ≤2 ở đọc được, an toàn, hiệu năng là blocker.

## 9. Điều chưa biết

- Chưa xem hiệu ứng chạy của bất kỳ game nào trong 4 game của người dùng; chưa biết engine, phiên bản Phaser/three.js, thiết bị đích và ngân sách thực.
- Chưa có số hạt/độ phủ an toàn có nguồn; cần đo trên máy thấp nhất mà dự án hỗ trợ.
- Chưa đọc được paper gốc về juiciness, style guide PDF của Riot, Material 3 motion tokens, Apple/Arm page đầy đủ.
- Thứ tự ưu tiên thể loại, và việc chọn VFX Style DNA cho từng game, cần Artist/GD duyệt.

## 10. Đề xuất VFX Style DNA cho 4 game (hướng thiết kế, chờ Artist duyệt)

Kế thừa Concept DNA ở báo cáo UI. Đây là hướng, không có hình chạy; mức độ chắc: thấp.

| Game (cơ chế) | Chất liệu nguồn | Hạt/hình đặc trưng | Màu nhấn | Việc cần chốt |
|---|---|---|---|---|
| Sapwheel (action-RPG/simulator lai) | gỗ, đồng thau, bánh răng | tia lửa đồng, mảnh răng cưa, hơi nước ngắn; số sát thương bằng chữ cùng bộ font HUD | cam gỉ cho đòn, vàng đồng cho thưởng | độ sáng đỉnh khi đánh cận cảnh có làm mất HUD không |
| Candy Fort (physics/launcher) | bánh quy, kẹo | vụn bánh, đường lấp lánh, giọt kẹo; vệt bay có hình theo đạn | màu kẹo cho sao/thưởng | độ dài slow-mo cú kết liễu |
| Aurora (walk-around tycoon) | gỗ, dây, băng, đèn lồng | bụi băng, hơi ấm đèn, tiền bay vào HUD; pad build phát sáng | cam đèn lồng cho thưởng | nhãn Ads trên pad vẫn rõ khi pad phát sáng |
| Starline (puzzle/rescue) | kính mờ, chòm sao | lấp lánh sao theo đường nối; thua = tông lạnh, mờ dần, **không flash đỏ** | mint cho thành công | chuỗi sao thắng không quá 3 nhịp sáng/giây |

## 11. Nguồn

Đã mở và đọc được `[V]`:

- https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/
- https://realtimevfx.com/t/anatomy-of-a-league-of-legends-missile-part-2-what-are-we-communicating-with-our-vfx/13062
- https://toronto.ubisoft.com/game-dev-pov-developing-combat-systems-that-pack-a-punch-from-the-pov-of-a-vfx-artist/
- https://80.lv/articles/constructing-vfx-worthy-of-league-of-legends/
- https://asidehouse.com/respawn/hit-stop-the-frames-that-make-a-blow-land/
- https://valdemird.com/blog/game-feel-on-the-web/
- https://gamedesign.gg/watch/art-of-screenshake/ (chỉ trang giới thiệu bài nói, không có số)
- https://uwaterloo.ca/haptic-experience-lab/projects/juicy-haptic-design-vibrotactile-embellishments-can-improve
- https://arxiv.org/html/2512.13695
- https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117
- https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118
- https://www.thewcag.com/criteria/2.3.1
- https://accessibility.build/wcag/2-3-1
- https://developers.tiktok.com/docs/en/mini-games-sdk-vibration
- https://developers.tiktok.com/docs/en/mini-games-sdk-media
- https://developer.android.com/develop/ui/views/haptics/haptics-principles
- https://developer.apple.com/design/human-interface-guidelines/playing-haptics.md
- https://developer.android.com/games/optimize/materials
- https://thegamedev.guru/unity-gpu-performance/overdraw-optimization/
- https://docs.unity3d.com/kr/2018.3/Manual/MobileOptimisation.html
- https://phaser.io/oss/docs/phaser/concepts/gameobjects/particles
- https://phaser.io/oss/docs/api-documentation/class/gameobjects-particles-particleemitter
- https://m1.material.io/motion/duration-easing.html

Chỉ tóm tắt `[S]`: https://threejs.org/docs/#api/en/objects/InstancedMesh (docs render phía client).

Không dùng được: style guide PDF của Riot (chuyển về trang chủ), paper Hicks et al. 2019 (403, PDF hỏng), WCAG Understanding trên w3.org (403), gameaccessibilityguidelines.com (404), Arm best practices và Arm Mali (chỉ tiêu đề), Unity Learn (đã gỡ), UWA blog (timeout), three.js manual (404), Material 3 tokens (render phía client), Unity Manual bản tiếng Anh (404).
