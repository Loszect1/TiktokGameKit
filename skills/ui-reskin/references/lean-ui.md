# Triển khai UI sau Design System

Chỉ dùng từ bước 5 của [workflow](../workflow.md). Không thêm lượt hỏi, duyệt mẫu hoặc đổi công cụ tạo concept. Giữ các kiểm tra bắt buộc của dự án. Nếu chưa có adapter, dùng phép đo tương đương của engine và ghi rõ phần chưa có bằng chứng. Không tạo số đo giả để qua kiểm tra.

Xem [Deep QA](deep-qa.md) để trích xuất mapping, kiểm phạm vi sửa và kiểm từng lớp. Dùng các lệnh dưới đây cho kỹ thuật chung. Với Master có phiên bản, dùng bind_ui thay vì chép lại tham số vào master nội tuyến.

## 5. Dùng lại kết quả phân tích

- Tận dụng danh mục màn, token và tài nguyên đã có. Bổ sung các state thiếu như loading, locked, disabled, lỗi, overlay có HUD phía sau và cùng popup mở từ hai route khác nhau. So danh mục với đường điều hướng thực của game và Gallery. Mỗi state có một ID ổn định.
- Giữ token tại source chính của game. Design System trỏ tới đó. Dùng master trong map làm bản trích xuất cho QA, không duy trì thêm bản thông số sửa tay song song. Ghi phiên bản dự thảo cho từng bộ quy tắc. Chỉ gắn trạng thái đã duyệt với revision và phạm vi có Approve trong Gallery gốc. Sửa màu cục bộ không tạo lại phiên bản chuẩn.
- Đo theo vai trò chức năng, không suy ra từ màu. Dùng ngưỡng theo thiết kế của game cho margin, padding, gap, biên an toàn, chiều cao, radius, độ dày viền và vùng chạm. Khóa một giá trị bằng min = max khi phép đo ổn định. Cho phép sai số theo quy tắc đã thống nhất trong dự án. Không thêm panel, hàng trống hoặc nút vào popup thiếu vai trò đó.
- Dùng Hybrid UI như workflow gốc. Tái sử dụng tài nguyên đạt yêu cầu. Với Canvas, no-DOM hoặc engine có hỗ trợ, ưu tiên 9-slice cho nền co giãn và atlas cho icon UI. Web có thể giữ CSS, engine có pipeline sẵn dùng công cụ bản địa. Không ép thay renderer.

### Quản lý asset ngay trong bước 5

Dùng chỉ mục asset hiện có của game hoặc phần asset của Design System. Với mỗi ID, ghi nguồn và quyền dùng, nhóm/state, đường dẫn hoặc atlas + rect, tỷ lệ và pivot, nơi sử dụng, revision và lựa chọn reuse/code/generate. Trỏ tới thông số đã có. Kiểm kê asset trước khi tạo, chọn đầu ra theo renderer ngay lần đầu. Dùng lại nền cho các nút cùng family. Chỉ sản xuất biến thể cần thiết. Xem alpha, viền trắng, khoảng trống, độ nét, stroke, shadow, hướng sáng, chất liệu và độ khớp concept ở tỷ lệ thật. Tự động hóa phần đo được, chuyển phần thẩm mỹ cho Artist tại Gallery.

### Đóng gói tùy chọn

Cần Pillow >= 9.1 khi chạy sprite9.py. Cung cấp PNG thật, không dùng tên file để suy đoán loại tài nguyên. Ví dụ sprites.json đặt cạnh PNG

~~~json
{"id":"puzzle","maxSize":2048,
 "sliceScope":["play"],"slices":[{"id":"play","kind":"ui-slice","file":"play.png","insets":[12,12,12,12],"density":1}],
 "iconScope":["coin"],"icons":[{"id":"coin","kind":"ui-icon","file":"coin.png","pivot":[0.5,0.5]}]}
~~~

Chạy từ thư mục scripts của skill với đường dẫn phù hợp

~~~sh
python sprite9.py sprites.json --out packed-v1
~~~

Thư mục đích phải mới. Kết quả gồm hai cặp ui-icons và ui-slices PNG/JSON cùng sprite9-runtime.js. insets theo trái, trên, phải, dưới bằng pixel nguồn. rect tùy chọn theo x,y,w,h. Giữ sourceSize, offset, pivot khi ảnh bị trim. Không đưa nhân vật, pet hoặc ảnh môi trường vào danh mục. Tách text, icon và vùng chạm khỏi nền. Dùng GKS9.load(readJSON, readImage, root) hoặc bộ nạp của engine. Kiểm góc, alpha, pixel, kích thước tối thiểu và input trên đích thực. Không đóng gói công cụ dev vào game.

## 6. Sửa đúng phạm vi

Đối chiếu yêu cầu với thuộc tính cũ và nơi sử dụng. Nếu sửa riêng Play, ghi đè đúng thuộc tính tại biến thể Play. Nếu sửa cả nhóm, sửa chuẩn một lần và rà các nơi kế thừa. Giữ các thuộc tính khác, nhất là hitbox, font, viền, bevel và callback. So diff source với yêu cầu, hoàn tác riêng thay đổi ngoài ý muốn do mình tạo. Chỉ tăng phiên bản chuẩn và lưu checkpoint khi thay chuẩn. Cập nhật Gallery gốc bằng cùng component thật. Không thay đổi cơ chế ghi Approve.

## 7. Một kế hoạch kiểm tra cho mỗi lần sửa

Dùng [Technical QA](technical-qa.md) và check_layout.py cho hình học. Tận dụng cùng lần chạy và ảnh cho nhiều phép kiểm tra. Có thể dùng các công cụ kèm theo với Python 3.10+. Dữ liệu dưới đây minh họa cấu trúc, phải thay bằng dữ liệu game. Lưu bên ngoài source và bản xuất.

map.json chứa dependency lấy từ source. Đưa font, thiết lập responsive và mã adapter dùng chung vào nhóm global nếu ảnh hưởng toàn game. Đặt mappingComplete=false khi chưa xác định được phạm vi.

~~~json
{"schema":1,"game":"puzzle","revision":"r1","mappingComplete":true,"unmappedChanges":[],
 "units":{"play":{"impact":"local","uses":["font"]},"font":{"impact":"global-font","uses":[]}},
 "master":{"version":"draft1","families":{"primary":{"height":{"min":80,"max":80},"gap":{"min":16,"max":32}}}},
 "states":{"home":{"route":"home","uses":["play"],"fixture":{},"actions":["play"],
 "expect":{"screen":"Home","action:play":"Gameplay"},"checks":{"overflow":{"max":0}},
 "instances":{"play":{"family":"primary"}}}}}
~~~

Map dùng giá trị trong cùng hệ tọa độ với adapter. Adapter trả metrics như play.height, play.gap và overflow. Với ngoại lệ đã xác định, dùng override bên cạnh family cho đúng thuộc tính, ví dụ {"family":"primary","override":{"height":{"min":88,"max":88}}}. Kiểm soát màu, nội dung và các giá trị phi số bằng expect, diff source và đối chiếu thị giác. Master đổi làm mất hiệu lực toàn bộ cache. Biến thể riêng chỉ ảnh hưởng các state liên quan.

index.json lấy độc lập từ router hoặc engine, bao phủ đủ viewport thật

~~~json
{"schema":1,"game":"puzzle","revision":"r1","views":{"mobile":{"width":390,"height":844,"safeInsets":[0,0,0,0]}},"states":{"home":["mobile"]}}
~~~

bindings.json khai báo đầy đủ thư mục nguồn cần theo dõi và file của từng unit. Đường dẫn tương đối với gốc game

~~~json
{"schema":1,"game":"puzzle","include":["src","fonts"],"files":{"play":["src/play.js"],"font":["fonts/ui.ttf"]}}
~~~

Ví dụ chạy lần đầu từ scripts, thay game và adapter bằng đường dẫn thực. Mỗi lượt dùng run và đường dẫn đầu ra mới

~~~sh
python snapshot_inputs.py --root game --bindings bindings.json --map map.json --out mapped1.json --snapshot inputs1.json
python ui_review.py plan --map mapped1.json --index index.json --evidence-root evidence --event baseline --run r1a --out plan1.json
node capture-plan.cjs plan1.json mapped1.json index.json evidence adapter.cjs fresh1.json
python ui_review.py verify --map mapped1.json --index index.json --evidence-root evidence --event baseline --run r1a --receipts fresh1.json --out ledger1.json
~~~

Node 18+ chỉ cần cho runner mẫu. Dùng adapter cục bộ đã kiểm tra của dự án. Adapter export open({route,fixture,view}), trả session với settle(), inspect(), png(), exercise(actions), errors(), close(). inspect trả game, revision, route, view, devicePixelRatio, observed và metrics đo từ runtime sau khi font, ảnh và layout ổn định. png trả ảnh viewport thật. exercise trả kết quả từng thao tác theo tên. Cô lập save, SDK và giao dịch. Không lấy giá trị kỳ vọng làm kết quả. Xem capture-plan.cjs để biết định dạng khi dùng runner khác.

- Feedback dùng --prior inputs1.json cho snapshot, --previous ledger1.json và --event edit cho cả plan và verify. Cập nhật revision ở map và index. Chỉ chụp danh sách capture. Nếu rỗng, dùng {} làm fresh receipts. Không xóa ảnh cũ đang được dùng lại.
- Kiểm đủ khi thay font chung, camera, renderer, responsive, master, adapter, thiếu mapping hoặc không rõ tác động. Rà thay đổi file ngoài các thư mục đã khai báo. Khai báo unmappedChanges nếu có. Dùng retiredCaptures với lý do rõ ràng khi loại state@viewport.
- Kiểm chuẩn gồm layout, chữ, responsive, callback, hitbox sau resize/scroll và lỗi runtime. Khi đổi chuẩn hoặc nghi ngờ sai lệch, so thêm silhouette, góc, viền, bevel, alpha và pixel ở cùng viewport, DPR, locale và frame. Dùng python ui_review.py diff before.png after.png với Pillow khi cần. Đối chiếu trực quan vùng thay đổi. Không dùng số pixel làm phê duyệt thẩm mỹ.
- Báo số mới kiểm, số dùng lại, lỗi, phần còn thiếu và nhóm ảnh giống nhau cần xem lại. EVIDENCE_VERIFIED chỉ xác nhận các tiêu chí khai báo. Không dùng thay Artist Approve hay bằng chứng chạy trên máy đích.

### Xử lý feedback trong cùng lượt kiểm

- Dùng lại phân tích reference, source, asset và các ngoại lệ nếu chưa thay đổi. Chỉ đọc module hoặc đoạn có liên quan. Với HTML tự chứa, tránh đưa toàn bộ base64, atlas, log và ảnh vào ngữ cảnh. Giữ bản gốc và xác thực lại tài nguyên nhúng sau build.
- Xác định ảnh hưởng trước khi thay đổi. Lần sửa nhỏ dùng dữ liệu làm việc tạm cho diff và QA. Giữ bằng chứng còn cần để tái sử dụng, không tạo nhật ký dài, checkpoint hoặc phiên bản Master mới cho từng góp ý. Khi đổi chuẩn hay sửa diện rộng thì lưu thông số trước/sau và điểm khôi phục.
- Đối chiếu nhiều ngôn ngữ, số lớn, text dài, các state nhấn, khóa, vô hiệu, loading và lỗi nếu game có. So pixel vùng liên quan ở cùng điều kiện. Không chạy hai vòng chụp riêng chỉ vì có hai phép đo. Khi kết quả mâu thuẫn, điều tra trên ảnh gốc trước khi kết luận.
- Phản hồi ngắn gọn gồm phần đã sửa, số ca kiểm mới/dùng lại, lỗi và phần chờ xác minh. Không hứa tỷ lệ giảm token nếu chưa đo.

## 8. Bàn giao

Đọc lại UI_APPROVALS.json và [delivery](delivery.md). Dùng --event export để buộc kiểm đủ. Chỉ dùng --event release-check với --previous khi vừa kiểm đủ đúng revision, cùng đầu vào và bản chạy tương đương. Công cụ kiểm lại ảnh và yêu cầu chạy đủ nếu mất điều kiện tái sử dụng. Không bàn giao với mapping thiếu. Luôn mở thử bản xuất riêng, kiểm tài nguyên, điều hướng và việc loại Gallery/dev tools. Nếu renderer hay tài nguyên thay đổi khi đóng gói, kiểm đủ trên bản xuất. Không xuất tự động.
