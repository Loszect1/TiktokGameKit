# Playbook VFX theo cơ chế

Phân loại theo cơ chế quan sát được, không theo theme hay tên game (cùng nguyên tắc `monetization/references/presets/index.md`). Chưa chắc thì ghi "cần xác nhận với GD". Mọi giá trị là `[khởi điểm]` cần playtest, không phải chuẩn. Cách hiểu từng nhóm xem `docs/game-vfx-research-2026.md` §7 và §10.

## Nguyên tắc chung
- Ưu tiên cái người chơi cần để quyết định: ở nhóm hành động là thời điểm trúng và vùng nguy hiểm; ở nhóm tycoon/puzzle là kết quả và bước tiếp theo.
- Phản hồi bậc cao đi kèm đúng một điểm nhấn thêm (rung, hit-stop, hoặc zoom ngắn), không cộng dồn cả ba cho mọi sự kiện.
- Không đặt hiệu ứng sáng lên vùng HUD, nút, nhãn Ads; không che capsule hoặc dải playable ([layout](../../ui-reskin/references/layout.md)).
- Thưởng: hiệu ứng thể hiện giá trị thật (số, icon) và bay tới ô chứa trong HUD `[V]` (Royal Match). Hiệu ứng thưởng không che hoặc làm nút "Ads" trông như miễn phí ([ads](../../monetization/references/ads.md)).

## Nhóm
- **Action / combat (action-RPG, shooter, brawler):** đủ bậc cho đòn nhẹ, nặng, kết liễu, chí mạng; hit-stop phân bậc; số sát thương cùng bộ font HUD; vùng nguy hiểm của kẻ địch rõ trước khi trúng (anticipation); rung camera nhỏ và chỉ cho bậc cao; đừng để hiệu ứng che nhân vật. Trong cảnh đông, giảm hạt của đồng minh trước.
- **Physics / launcher / draw-solve:** vệt bay theo hình đạn; va chạm vỡ vụn theo chất liệu; slow-mo ngắn ở cú kết liễu; tắt rung khi người chơi đang ngắm. Thắng bằng chuỗi sao/vụn có nhịp rõ nhưng ≤3 nhịp sáng/giây.
- **Walk-around tycoon / idle:** tiền, đồ vật bay vào HUD; pad build/unlock phát sáng nhẹ; mua/nâng cấp có pop ngắn; không chớp liên tục vì cảnh chạy lâu. Hiệu ứng môi trường (hơi, bụi, nước) ở độ phủ thấp.
- **Puzzle / rescue / merge:** phản hồi theo bước (chọn, nối, ghép, combo) tăng dần theo chuỗi nhưng có trần; kết quả thắng/thua khác hẳn về nhịp và tông, thua dùng tông lạnh, mờ dần, **không flash đỏ**; cảnh báo không dùng hiệu ứng nhấp nháy để gây áp lực.
- **Runner / crowd / gate:** hiệu ứng cổng (cộng/nhân) đọc được ngay từ xa bằng màu và hình theo chức năng; va chạm đám đông gom lại thành một hiệu ứng thay vì hạt cho từng nhân vật.
- **Merge-battle / racing / các preset khác:** theo [presets](../../monetization/references/presets/index.md) để xác định cơ chế, rồi áp nguyên tắc chung; ghi giả định.
