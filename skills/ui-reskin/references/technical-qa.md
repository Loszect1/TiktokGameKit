# Technical QA

Artist thực hiện Visual Verification và đánh giá thẩm mỹ, chất liệu, màu, biến dạng, responsive trực quan và thao tác. AI kiểm tra kỹ thuật bằng source, số đo, công cụ và runtime. Gom lỗi component/same group, style và layout có liên quan. Xử lý lỗi nhỏ và lỗi tương tác trực tiếp trong phạm vi đã duyệt, rồi chạy lại kiểm tra phù hợp và cập nhật Gallery. Với asset change, thay đúng tài nguyên. Với responsive issue, kiểm tra lại các tỷ lệ và trạng thái liên quan.

1. Kiểm tra diff và design token thực tế, state coverage và propagation của shared components. Kiểm tra layout theo [layout](layout.md) và đối chiếu geometry với ngưỡng của game. Kiểm tra tham số 9-slice (góc, slice border, size min, padding), anchoring/pivot, font size tối thiểu, spacing và responsive.
2. Dùng test runner, browser hoặc API đo của engine để lấy hình học sau layout và font/asset load. Đo biên hiển thị đã cộng hiệu ứng, clipping, nội dung, safe area, hit area và vùng gameplay trong cùng hệ toạ độ. Test các fixture và viewport phù hợp. Script [check_layout.py](../scripts/check_layout.py) kiểm tra số đo chuẩn hóa theo contract bên dưới. Dùng phép đo/API bản địa để xác minh các tiêu chí nằm ngoài hình chữ nhật. Với game có vùng dành riêng của nền tảng ([layout](layout.md)), xuất rect capsule hoặc dải playable vào `rects` và kiểm `separate` với mọi phần tử tương tác; kiểm `min_size` 44×44 cho nút hay dùng và 28×28 cho menu (đơn vị pt/design unit đã quy đổi); đo tương phản chữ ở vùng nền xấu nhất sau chữ (4.5:1, chữ lớn 3:1). Contract không có phép đo tương phản; dùng công cụ ngoài hoặc ghi chưa xác minh.
3. Build và mở phiên bản runtime đúng revision nếu có. Kiểm tra console, asset/font, click/touch, điều kiện mở/đóng popup, điều hướng/focus, states, loading → PLAY → gameplay khi liên quan, save/reward/unlock và gameplay bị ảnh hưởng. Dùng save/fixture cách ly cho kịch bản thử. Gallery kiểm tra UI và state; chạy game thật để có bằng chứng tích hợp.
4. Ghi revision, môi trường, lệnh, viewport/inset, state/fixture, kết quả và giới hạn. Phân biệt kiểm tra source, đo fixture, Gallery runtime và game runtime. Ghi phần chưa chạy và lý do. Khi chưa có Artist Approve, ghi trạng thái đọc được từ dự án.

## Độ phủ toàn game

Trước khi kết luận, chạy [đối chiếu danh mục](../../ui-audit/references/ui-inventory.md) trên đúng build, độc lập với các phép đo layout bên dưới. Xác minh lại từng state và nơi dùng asset trên UI thật. Tìm các đường dẫn/tên sprite, token cũ, style hardcode, animation đổi sprite và override còn sót. Đặc biệt so sánh loading, Home, kết quả và các modal với HUD. Khi một mục xuất hiện ở source nhưng thiếu trong Gallery hoặc game runtime, giữ UNVERIFIED đúng ID. Dù mọi phép đo HUD đều PASS vẫn phải xử lý phần còn lại.

## Contract JSON cho script

Chạy `python scripts/check_layout.py path/to/layout-measurements.json` (Python 3.9+, thư viện chuẩn). Đầu vào đo từ adapter của game, theo từng screen/viewport/state. Script chỉ đọc. Check nào không được adapter xuất ra cần kiểm tra bằng công cụ khác hoặc ghi chưa xác minh.

```json
{
  "cases": [
    {
      "id": "hud-9x19.5-large-currency",
      "rects": {
        "safe": [0, 30, 360, 740],
        "wallet.visual": [16, 48, 112, 42],
        "wallet.inner": [20, 52, 104, 34],
        "wallet.content": [27, 58, 88, 22],
        "score.visual": [146, 48, 68, 42]
      },
      "contains": [
        {"outer": "safe", "inner": "wallet.visual", "padding": [16, 16, 16, 16]},
        {"outer": "wallet.inner", "inner": "wallet.content", "padding": [6, 6, 6, 6]}
      ],
      "separate": [
        {"a": "wallet.visual", "b": "score.visual", "axis": "x", "gap": 12}
      ],
      "min_size": [
        {"rect": "wallet.visual", "width": 104, "height": 40}
      ]
    }
  ]
}
```

Bounds dùng `[x, y, width, height]` với x sang phải, y xuống dưới. Padding dùng `[left, top, right, bottom]`. Với `axis` là `x` hoặc `y`, hai rect phải cách nhau ít nhất gap trên trục đó. Với `either`, tách trên ít nhất một trục. Với gap 0, cạnh trùng nhau được coi là không overlap; dùng gap dương ở nơi không được chạm. Xuất check riêng cho biên hiển thị, hit area và vùng gameplay. Với overlap chủ đích, chỉ bỏ phép đo va chạm tương ứng và ghi cặp/ràng buộc trong Design System. Có thể dùng `contains` để kiểm tra clip và padding, `min_size` để kiểm tra kích thước nút và 9-slice; dùng phép đo native bổ sung cho anchor, distortion và sự đồng nhất kích thước. Không có `plan`, PASS chỉ xác nhận check đã kê khai. Không dùng kết quả này để kết luận đã đo đủ gameplay.

## QA gameplay có kế hoạch

Khi có thay đổi HUD hoặc input, lập `plan` từ [phân tích](../../ui-audit/references/gameplay-layout.md) trước khi lấy mẫu. Bảng dự kiến độc lập với danh sách case thu được. Mỗi tệp dành cho một màn hình, revision, hệ đơn vị và tập control cùng hiện diện. Chia tệp nếu tập control hoặc quy tắc khác nhau. Liệt kê các tệp dự kiến trong hồ sơ để phát hiện cả tệp bị thiếu. Dùng nhãn state riêng cho biến thể fixture hoặc mẫu chuyển động. Viewport bao gồm kích thước, hướng và insets. Không gộp số đo các viewport khác nhau.

Ví dụ đơn vị canvas giả lập. Thay bằng ngưỡng và hình học thực tế. Chạy cùng lệnh như trên.

```json
{
  "plan": {
    "states": ["idle", "pull-left"],
    "viewports": ["360x780"],
    "gap": 8,
    "size_tolerance": 2,
    "controls": {
      "shop": {"hit": [48, 48], "stable": 1, "group": "utility"},
      "pause": {"hit": [48, 48], "stable": 1, "group": "utility"},
      "score": {"hit": null}
    },
    "zones": {
      "player": {"kind": "visual"},
      "pull": {"kind": "input", "states": ["pull-left"]},
      "flight": {"kind": "advisory", "states": ["pull-left"]}
    }
  },
  "cases": [
    {
      "id": "rest", "state": "idle", "viewport": "360x780",
      "rects": {
        "safe": [0, 30, 360, 730], "player": [145, 450, 70, 90],
        "shop.visual": [294, 110, 44, 44], "shop.hit": [290, 106, 52, 52],
        "pause.visual": [294, 46, 44, 44], "pause.hit": [290, 42, 52, 52],
        "score.visual": [125, 48, 110, 36]
      }
    },
    {
      "id": "left", "state": "pull-left", "viewport": "360x780",
      "rects": {
        "safe": [0, 30, 360, 730], "player": [100, 510, 70, 90],
        "pull": [60, 470, 234, 208], "flight": [180, 200, 140, 230],
        "shop.visual": [294, 110, 44, 44], "shop.hit": [290, 106, 52, 52],
        "pause.visual": [294, 46, 44, 44], "pause.hit": [290, 42, 52, 52],
        "score.visual": [114, 48, 132, 36]
      }
    }
  ]
}
```

| Khai báo | Kiểm tra tự động |
|---|---|
| `states` × `viewports` | Mỗi cặp đúng một case. Thiếu cặp hoặc thiếu rect bắt buộc của plan → UNVERIFIED. Trùng hoặc thừa cặp → dữ liệu lỗi |
| `controls.ID.hit` | Cặp kích thước tối thiểu cho ID.hit hoặc null chỉ khi không nhận input. Luôn đo ID.visual kể cả hiệu ứng. Cả hai biên phải trong safe |
| `gap` | Khoảng cách tối thiểu trên ít nhất một trục giữa mọi cặp hit. Kiểm tra gap visual, clip và padding bằng rule cũ trong từng case |
| `zones` | Tên zone là key trong rects. visual tránh mọi visual. input tránh mọi hit trừ chính control khai báo bằng owner nếu có. advisory cảnh báo khi chồng visual. states tùy chọn giới hạn các pha có hiệu lực |
| `stable` | Sai số dịch tâm tối đa mỗi trục cho visual và hit riêng qua các state cùng viewport. Chỉ đặt cho control phải đứng yên |
| `group` | Cảnh báo nếu kích thước visual cùng nhóm trong một case lệch hơn size_tolerance (mặc định 0). Chỉ nhóm các phần tử cần đồng cỡ |

Dành hậu tố `.visual` và `.hit` cho biên control trong plan. Nếu xuất thêm biên với hậu tố này mà chưa đưa vào plan, kết quả là UNVERIFIED. Dùng `"zones": {}` chỉ khi đã xác minh không có vùng cần bảo vệ. Chia quỹ đạo thành nhiều zone. Ví dụ joystick có thể sở hữu vùng input bằng `"owner": "stick"` nếu stick là ID control tương tác, các hit khác vẫn phải tách. Không miễn trừ vùng nhìn hoặc tự xóa case lỗi. Dùng phép đo native cho hình cong, raycast, z-order, tầm với, tương phản và [luồng input](../../ui-audit/references/touch-interaction.md). Tọa độ hit chạm đường nhìn chỉ là dấu hiệu cần kiểm tra, không chứng minh hình ảnh che khuất.

Mã thoát 2 khi sai contract (kể cả rule thủ công tham chiếu rect không tồn tại), 1 nếu FAIL, 3 nếu còn UNVERIFIED mà không có FAIL, 0 cho PASS hoặc WARNING. Báo riêng mọi cảnh báo và dữ liệu thiếu ngay cả khi có lỗi. PASS chỉ phản ánh hình học đã khai báo. Đối chiếu danh mục nút, vùng, phase và thiết bị với game, đánh dấu riêng bằng chứng runtime chưa có. Khi sửa cần thay layout ngoài phạm vi đã duyệt, dừng và quay lại L.

Từ gốc plugin chạy `python -m unittest discover -s tests -p test_layout_plan.py` để kiểm tra script và hai ví dụ JSON ở trên.
