# Kiểm kê và đối chiếu toàn bộ UI

Dùng cho yêu cầu reskin toàn game, kể cả khi lần trước chỉ làm HUD. Với sửa cục bộ, tra các ID liên quan và nơi dùng chung, chỉ báo kết quả cục bộ. Không dùng danh mục cục bộ làm mẫu số của toàn game.

## 1. Quét trước khi dựng concept

Tạo bản đề xuất từ [UI_INVENTORY.json](../assets/templates/UI_INVENTORY.json) trong `ui-concepts/`. Chỉ đọc dự án, dùng công cụ có sẵn và dữ liệu đã được phép truy cập. Ghi đường dẫn, truy vấn, bản xuất hoặc log thật cho từng nguồn trong `discovery`.

| Nguồn | Cách tìm phần dễ bỏ sót |
|---|---|
| entry_points | Liệt kê toàn bộ scene trong build, route, menu, UI root, screen/popup manager, prefab/template kể cả inactive, biến thể, view con, đối tượng tạo hoặc nạp muộn từ code. Theo luồng chuyển màn và các nhánh quay lại |
| bindings | Lần từ mỗi view qua component, slot, style, theme, animation và callback đổi sprite theo state. Kiểm tra override cục bộ, fallback, bảng cấu hình, tài nguyên theo ngôn ngữ và tải bằng key động |
| catalog | Liệt kê tài nguyên UI độc lập với cây màn hình. Xem từng sprite con trong atlas, ảnh, icon, font và font material, panel 9-slice, mask, shader, hiệu ứng, clip, style sinh bằng code, package và bundle. Truy ngược nơi dùng cho từng mục, kể cả ngoài thư mục UI |
| outside_gameplay | Đối chiếu các luồng ngoài HUD qua source và runtime có sẵn. Ghi bằng chứng tìm UI ngoài gameplay dù game chỉ có một scene |

Với Unity, kiểm tra scene/prefab, nested prefab, Canvas, UI Toolkit, TMP, SpriteAtlas, Resources, Addressables và tham chiếu GUID + fileID khi có. Với web, kiểm tra route, template, portal, modal, CSS và canvas. Không chọn engine mặc định. Tách phần hình ảnh của UI khỏi đồ họa thế giới game.

Đi qua các bề mặt thực sự tồn tại. Checklist gợi ý gồm splash, loading, đăng nhập, Home, chọn level, onboarding, gameplay, pause, settings, shop, inventory, nâng cấp, nhiệm vụ, thưởng ngày, revive, thắng/thua, result, credits, popup xác nhận, quảng cáo, lỗi mạng, thông báo, tooltip, toast và world-space UI. So sánh normal, pressed, selected, disabled, locked/unlocked, loading, empty, error, success, trạng thái điều kiện và skin/biến thể có hình khác. Mở các state khó đạt bằng fixture an toàn khi có. Không giao dịch thật, ghi save thật hoặc tự mở khóa.

Xem lần lượt asset qua preview, bảng thumbnail có ID hoặc nguồn sinh hình, kể cả ảnh không xuất hiện trong screenshot. Đối chiếu cả hai chiều **màn hình → state → component/slot → asset** và **asset → mọi nơi dùng**. Ghi asset chưa truy ra chủ, nội dung từ xa không truy cập được và nguồn chưa quét vào `unresolved`. Chưa thấy khi chơi thử không chứng minh asset đã bỏ. Không tạo màn hình giả cho đủ danh sách.

## 2. Chốt danh mục với các gate hiện có

Trước khi chọn ảnh mẫu, chốt số liệu `discovery.totals` từ kết quả quét độc lập. Đếm màn hình gồm cả popup/overlay, số cặp màn hình–state và số ID tài nguyên duy nhất sau khi khử trùng, gồm cả mục cần phân loại hoặc loại trừ. Lưu kết quả quét để dò ID thiếu. Không tính ngược từ danh sách đã triển khai, Gallery hoặc trường screens/assets nhập tay. Chưa đo được thì để null và ghi nguyên nhân. Nếu chỉ tìm thấy HUD, kiểm tra lại menu, popup, scene khác, UI nạp động và ghi bằng chứng cụ thể trước khi kết luận game chỉ có HUD.

Dùng ID ổn định cho màn hình, popup, component và slot. Mỗi state ánh xạ tới danh sách ID asset sử dụng. Ghi đường dẫn component/slot cụ thể trong source hoặc bảng liên kết đi kèm. Mỗi biến thể hình ảnh hoặc style tạo bằng code có ID riêng. Dùng cùng ID cho tài nguyên chung, liệt kê ở mọi state có sử dụng. Không gộp cả atlas, cả thư mục hay cả màn hình thành một asset.

Ví dụ rút gọn minh họa cấu trúc, thay số liệu và bằng chứng bằng dữ liệu thật.

```json
{
  "inventory_id": "game-r17-v1",
  "baseline": "r17",
  "discovery": {
    "entry_points": "Build/Scenes + UI/Router",
    "bindings": "UI/HUD + UI/Shop/Buy",
    "catalog": "UI/Atlas + UI/Theme",
    "outside_gameplay": "Router.OpenShop và Shop.prefab",
    "totals": {"screens": 2, "states": 3, "assets": 4}
  },
  "screens": {
    "hud": {"source": "UI/HUD", "states": {"play": ["coin"]}},
    "shop": {"source": "UI/Shop", "states": {
      "ready": ["coin", "buy"], "locked": ["coin", "buy.locked"]
    }}
  },
  "assets": {
    "coin": {"source": "UI/Atlas#coin", "action": "reskin"},
    "buy": {"source": "UI/Shop/Buy.normal", "action": "reskin"},
    "buy.locked": {"source": "UI/Shop/Buy.disabled", "action": "reskin"},
    "old": {"source": "UI/Atlas#old", "action": "exclude", "reason": "Đã gỡ trong r12, kiểm tra cả key động và build catalog"}
  },
  "unresolved": []
}
```

- `reskin` là mặc định cho mọi asset UI đang dùng. Với asset chung UI và gameplay, tách biến thể UI hoặc override đúng slot để tránh sửa đồ họa gameplay. Xác minh từng consumer sau thay đổi.
- `reuse` cần lý do và bằng chứng khớp chính xác style đã duyệt. `preserve` chỉ cho ngoại lệ đã được chốt rõ như logo cần giữ. Cả hai vẫn phải xuất hiện trong các state và QA. Không tự miễn cả một nhóm, giữ layout không miễn reskin.
- `exclude` chỉ áp dụng cho mục đã chứng minh không thuộc UI đang dùng, nêu căn cứ. Không xóa file. Mọi ID còn được tham chiếu đều phải có hành động trong phạm vi. Mục chưa rõ để trong `unresolved`, không loại khỏi báo cáo.

Chạy từ thư mục skill với đường dẫn đến hồ sơ dự án. Lệnh một tệp chỉ kiểm tra danh mục, không xác nhận triển khai.

```text
python -B scripts/check_ui_coverage.py path/to/UI_INVENTORY.json
```

Sửa lỗi cấu trúc, rà soát ID thiếu. Khi chưa đủ nguồn, nêu phần chưa xác minh tại A/B, tiếp tục phần đủ căn cứ. Trình bảng tổng hợp kèm liên kết danh mục đầy đủ, preview theo nhóm và danh sách ngoại lệ tại A/B. Không thêm lượt duyệt riêng. Chốt bản danh mục ở B, không thu nhỏ theo những phần đã làm. Nếu chỉ có duyệt gameplay từ trước, giữ phần đó và áp dụng gate cho phần mở rộng theo [workflow](../../ui-reskin/workflow.md).

## 3. Triển khai và kiểm thử toàn game

Sau các gate, dùng [UI_COVERAGE.json](../assets/templates/UI_COVERAGE.json) trong hồ sơ QA ngoài release. Đối chiếu với danh mục gốc sau mỗi nhóm. Kiểm tra source thực sự gắn asset mới vào mọi nơi dùng, bao gồm override, state ít gặp và UI tạo động. Không coi việc tạo asset, sửa token chung hoặc hoàn tất HUD là đủ.

Quét lại source, build catalog và luồng chạy **độc lập** với danh sách việc đã làm. Xuất cả ID mới phát hiện trong `screens` và `assets`, kể cả khi chưa có bằng chứng. Dùng ID logic ban đầu cho asset thay thế, ghi đường dẫn/revision mới ở evidence. Với ID mới bị bỏ sót, lưu bản cũ và bổ sung bản danh mục kế tiếp, áp dụng đúng gate nếu thay đổi phạm vi, style hoặc layout. Không tự chép kết quả cũ sang build mới.

```json
{
  "inventory_id": "game-r17-v1",
  "review_build": "r21",
  "rescan": "r21/reports/router-bindings-and-atlas",
  "screens": {
    "hud": {"play": {"assets": ["coin"], "gallery": "r21/gallery/hud", "runtime": "r21/play/01", "status": "pass"}},
    "shop": {
      "ready": {"assets": ["coin", "buy"], "gallery": "r21/gallery/shop", "runtime": "r21/shop/02", "status": "pass"},
      "locked": {"assets": ["coin", "buy.locked"], "gallery": "r21/gallery/locked", "runtime": "r21/shop/03", "status": "pass"}
    }
  },
  "assets": {
    "coin": {"action": "reskin", "evidence": "r21/Atlas#coin, HUD và Shop"},
    "buy": {"action": "reskin", "evidence": "r21/Shop/Buy.normal"},
    "buy.locked": {"action": "reskin", "evidence": "r21/Shop/Buy.disabled"},
    "old": {"action": "exclude", "evidence": "r21/reports/unused#old"}
  },
  "unresolved": []
}
```

Dùng status `pass` khi đã kiểm tra đúng style và hành vi, `fail` khi còn lỗi, `pending` nếu chưa đo. Gallery và runtime là hai nguồn bằng chứng riêng. Khi chưa có, bỏ trường hoặc để trống, không điền dữ liệu mẫu. Chạy với ID build thực đang review.

```text
python -B scripts/check_ui_coverage.py path/to/UI_INVENTORY.json path/to/UI_COVERAGE.json --build r21
```

Mã 0 cho danh mục hợp lệ hoặc đối chiếu đầy đủ tùy chế độ, 1 cho sai lệch, 2 cho dữ liệu lỗi, 3 cho thiếu bằng chứng. Xử lý mọi ID tồn đọng. Script chỉ đối chiếu dữ liệu khai báo, không tự quét engine, mở ảnh, kiểm chứng nội dung bằng chứng hoặc phê duyệt. Kiểm tra thủ công nguồn quét, liên kết, hình ảnh và revision thật. Kết hợp [QA kỹ thuật](../../ui-reskin/references/technical-qa.md) và [Gallery](../../ui-reskin/references/gallery-approval.md) trước bàn giao.
