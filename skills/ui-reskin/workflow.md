# Pro Team UI Reskin

Reskin UI được chỉ định trong game hiện có. Artist định hướng, kiểm tra trực quan và phê duyệt. AI phân tích reference ban đầu, đề xuất concept, triển khai source sau khi concept được duyệt, đồng bộ nhóm và kiểm tra kỹ thuật. Giữ gameplay, save data, giá, unlock, phần thưởng, callback và luồng tương tác. Chỉ suy ra chi tiết nhỏ theo chuẩn hiện có. Mọi chỉnh sửa UI ngoài yêu cầu cần có căn cứ từ phạm vi đồng bộ được mô tả dưới đây.

## Gate duyệt concept và reference mới

Mục này đứng trên mọi bước khác. "Tự làm hết", "tự chọn" hoặc lời giao việc tương tự không mở gate.

- **Khi nào cần gate.** Task đặt ra hoặc đổi hướng visual: reskin mới, nhóm UI chưa có concept được duyệt trong `concept.md`, hoặc user đổi theme. Task chỉ sửa trong concept và Design System đã duyệt (feedback kích thước, căn chỉnh, lỗi hiển thị) đi thẳng từ bước 4 trong đúng phạm vi đó.
- **Trước khi gate mở**, chỉ được đọc, chụp screenshot, phân tích và tạo concept. Không sửa source, asset, token, prefab hay stylesheet, không ghi chuẩn vào Design System và không cập nhật Gallery.

| Bước gate | Hiển thị cho user | Mở bằng | Tiếp theo |
|---|---|---|---|
| A. Chọn concept | 3 ảnh concept đánh số 1-3, mỗi ảnh một dòng pitch | user nêu số ("chọn số 2") | Bước B |
| B. Bắt đầu reskin | tóm tắt concept đã chọn: palette, font, chất liệu, màn hình và nhóm UI sẽ sửa, những gì giữ nguyên | **"bắt đầu reskin"** hoặc xác nhận thuần | Bước 4 |

Một bước gate chỉ mở khi tin nhắn cuối của AI kết thúc bằng câu hỏi của bước đó và user trả lời đúng:
- Bước A cần một số 1-3. "ok" không kèm số chưa phải lựa chọn; hỏi lại số mấy.
- Bước B cần xác nhận thuần ("bắt đầu reskin" / "bat dau reskin", "ok", "duyệt", "chốt", "làm đi", "bắt đầu", "yes", "go"), không kèm yêu cầu sửa và không kèm ảnh mới.
- Xác nhận kèm yêu cầu sửa ("số 2 nhưng nút đổi xanh", "ok nhưng font đậm hơn") là yêu cầu sửa: sửa concept, hiển thị lại và hỏi lại đúng câu của bước đó, bao nhiêu vòng cũng được.
- Một xác nhận chỉ mở bước đang hỏi, không mở bước sau: "số 2, bắt đầu reskin" chỉ mở Bước A.

Kết thúc tin nhắn bằng câu hỏi của bước, bằng tiếng Việt, rồi dừng:
- Bước A: "Bạn chọn concept số mấy (1/2/3)?"
- Bước B: "Duyệt thì nói **bắt đầu reskin** (hoặc ok / duyệt / chốt / làm đi) để mình thực thi."

**Reference mới.** Bất cứ khi nào user gửi ảnh hoặc link reference mới, kể cả trong cùng tin nhắn có "ok" hoặc "bắt đầu reskin", reference thắng: dừng bước hiện tại và không triển khai.
1. Chuyển ảnh concept hiện tại vào `round-<n>/` (n trống tiếp theo) để không mất gì. Chép reference vào `refs/` và cập nhật `concept.md`: reference mới thay reference cũ trừ khi user nói thêm hoặc kết hợp ("thêm", "kết hợp"); giữ đường dẫn cũ trong lịch sử.
2. Mọi lựa chọn và xác nhận gate trước đó của phạm vi bị ảnh hưởng mất hiệu lực. Tạo 3 concept mới là biến thể của reference (ví dụ bám sát reference, đậm hơn, ấm hoặc lạnh hơn) rồi chạy lại Bước A và Bước B.
3. Nếu đang triển khai dở (đã qua Bước B): dừng sửa ngay và không tự revert phần đã làm. Sau khi concept mới được duyệt, làm lại theo hướng mới; scope đã Approve trong Gallery bị sửa sẽ chuyển thành Modified.
4. Nếu user chỉ rõ reference cho một nhóm hoặc màn hình ("ref cho popup shop"), chỉ phạm vi đó qua gate lại; nhóm khác giữ concept đã duyệt.

Có hai tầng duyệt. Gate concept mở bằng chat và chỉ cho phép bắt đầu làm. Kết quả triển khai chỉ được phê duyệt bền vững bằng nút Approve trong Gallery (bước 8). Token rút ra từ concept là đề xuất cho đến khi đó.

## Quy trình 8 bước

1. **Đọc dự án và xác định phạm vi.** Đọc bàn giao, source, build và hệ UI ở mức tổng quan một lần. Ghi lại bản gốc, công nghệ, điểm vào, tài nguyên dùng chung và lệnh build/run. Mỗi lần tiếp theo chỉ đọc sâu nhóm, state, màn hình, token, dependency và trạng thái duyệt bị ảnh hưởng. Phân biệt yêu cầu trực tiếp với tài liệu và hình tham khảo. Đọc `concept.md` của phạm vi nếu có để biết gate đã mở chưa.
2. **Phân tích reference.** Xem ảnh chưa gán vai trò như một moodboard chung. Tôn trọng vai trò từng ảnh khi Artist chỉ định. Áp dụng Analyze Once – Reuse – Verify. Trích thông số một lần, lưu để dùng lại, kiểm tra thông số bằng công cụ và giao đối chiếu trực quan cho Artist. Đọc [reference và asset](references/reference-assets.md) khi nhận mẫu mới hoặc sản xuất asset.
3. **Gate concept.** Bỏ qua khi phạm vi đã có concept được duyệt và task không đổi hướng visual. Nếu không, làm theo mục Gate ở trên:
   - Chọn một màn hình đại diện, là màn hình chứa nhiều UI thuộc phạm vi nhất, và chụp screenshot thật từ build hoặc runtime. Nếu phạm vi gồm các màn hình rất khác nhau (ví dụ HUD gameplay và popup shop), mỗi concept có tối đa 2 ảnh cùng một hướng. Khi không chạy được build để chụp, báo giới hạn và dùng screenshot user cung cấp hoặc hỏi.
   - Mỗi concept là bản sửa trên screenshot thật, không vẽ tự do. Giữ bố cục, vị trí, kích thước tương đối và số lượng phần tử UI; chỉ đổi style (palette, chất liệu, shape, font, kiểu icon). Loại và tạo lại ảnh làm xê dịch, thêm hoặc bớt phần tử. Chữ và số trong ảnh chỉ để minh hoạ, không phải spec. Kèm một dòng pitch: tên hướng, họ màu, chất liệu.
   - Có reference: 3 concept là biến thể của reference. Chưa có: làm theo quy tắc reference chung, rồi đưa 3 hướng khác nhau phù hợp game và art direction đã duyệt.
   - Công cụ tạo ảnh: hỏi một lần và ghi vào `concept.md` dịch vụ nào được nhận screenshot và reference của game (công cụ tạo ảnh có sẵn của Codex, OpenAI API, Gemini qua `ck:ai-multimodal`), hoặc chỉ viết prompt. Mặc định là công cụ tạo ảnh có sẵn của Codex khi phiên hiện tại có, nếu không thì chỉ viết prompt để user dán vào ChatGPT kèm screenshot. Provider bên ngoài cần được cho phép cả provider lẫn ảnh gửi đi. Khi công cụ đã chọn không dùng được, báo lại và đưa prompt, không tự đổi provider.
   - Lưu vào `.gamekit/tasks/<task>/ui-concepts/`, hoặc `ui-concepts/` ở gốc dự án khi không có task: ảnh vòng hiện tại `concept-1.png` đến `concept-3.png`, các vòng cũ trong `round-<n>/`, reference trong `refs/` và `concept.md`. `concept.md` ghi phạm vi (nhóm, màn hình), pitch từng concept, reference cùng link nguồn và phần mỗi reference dùng để tham chiếu, công cụ tạo ảnh, số được chọn, tóm tắt Bước B, nguyên văn câu trả lời của user ở mỗi bước và thời điểm. Phiên sau đọc `concept.md` để biết gate đã mở cho phạm vi nào, không dựa vào lịch sử chat.
   - Chưa qua Bước B thì không sang bước 4.
4. **Tạo và duy trì UI Design System.** Khởi tạo từ [UI_DESIGN_SYSTEM.md](assets/templates/UI_DESIGN_SYSTEM.md) và lấy concept đã duyệt làm đầu vào. Đọc [nhóm UI và đồng bộ](references/design-system.md) cho mỗi nhóm cần sửa. Đọc [layout](references/layout.md) khi thay đổi hoặc kiểm tra bố cục, vùng chạm, responsive hoặc nội dung động. Lưu token mặc định đã điều chỉnh theo game và các chuẩn được Artist duyệt. Tách quy chuẩn đang đề xuất khỏi bản đã duyệt; token rút ra từ concept là đề xuất cho đến khi được Approve trong Gallery.
5. **Thay hoặc tạo asset.** Dùng Hybrid UI. Ưu tiên component/code và asset có sẵn cho chi tiết đơn giản. Dùng image asset hoặc sprite cho phần cần chất liệu và minh hoạ. Giữ tỷ lệ, alpha, vùng hiển thị và hiệu ứng ngoài biên. Tái sử dụng asset đã duyệt. Sau khi hoàn tất bước 4, dùng [quy trình triển khai tinh gọn](references/lean-ui.md) để bổ sung phần mapping còn thiếu, liên kết chuẩn component và giới hạn layout với Design System. Dùng 9-slice và atlas khi renderer phù hợp. Với bố cục động, áp dụng [Auto Layout V3](references/deep-qa.md#v3--auto-layout-sau-bước-4) theo quy chuẩn đã duyệt. Dùng lại token, chọn chính sách kích thước, direction, grid, wrap và vùng bảo vệ. Dùng [quy tắc nút và tab V4](references/deep-qa.md#v4--nút-và-tab-sau-bước-4) trong cùng Layout Contract, không suy ra art từ quy tắc hình học.
6. **Triển khai trực tiếp trong source.** Sửa module, prefab, stylesheet hoặc token thật trên một source chính. Tự đồng bộ thuộc tính dùng chung cho đúng nhóm khi yêu cầu thiết lập chuẩn mới. Giữ biến thể, thuộc tính ngoài yêu cầu và hành vi gốc. Cập nhật [UI Preview Gallery](references/gallery-approval.md) bằng component, asset và stylesheet thực của game. Chỉ đổi thuộc tính và phạm vi đã yêu cầu. Dùng biến thể cho thay đổi riêng, kiểm tra các nơi kế thừa khi sửa chuẩn chung. Giữ Gallery gốc và cơ chế Approve hiện tại. Dùng [layout.js](assets/layout.js) cho DOM hoặc Canvas khi cần, một cơ chế bố trí cho mỗi container. Tính lại khi thay đổi dữ liệu, font hoặc viewport, rồi đồng bộ vùng chạm. Với nhóm nút hoặc tab, dùng controls của layout.js hoặc ánh xạ vào renderer hiện hữu. Dùng chung cỡ chữ và chiều cao theo chức năng, kể cả nhãn khác số dòng. Giới hạn tab mỗi nhóm hiển thị là 8, hoặc 7 khi chỉ định. Khi thay đổi nhóm dùng chung hoặc tab nhiều cấp, áp dụng [kiểm tra V4.1](references/deep-qa.md) trong cùng lượt triển khai.
7. **Xử lý feedback và QA.** Artist kiểm tra thị giác trong Gallery. AI xử lý lỗi nhỏ ngay và gom lỗi liên quan về style, layout hoặc cùng nhóm. Feedback đổi hướng visual hoặc kèm reference mới quay lại gate. Chạy [Technical QA](references/technical-qa.md) trên phạm vi thay đổi và dependency, chấm rubric trong [chất lượng UI](references/ui-quality.md#3-chất-lượng-thị-giác-icon-nền-nhân-vật-rubric) cho bản gốc và bản mới, rồi cập nhật Gallery. Với toàn game, đối chiếu độ phủ bằng `check_ui_coverage.py` của [ui-audit](../ui-audit/workflow.md) trên đúng build; mục bị bỏ sót quay lại bước 5–6. Feedback cần dời nút hoặc đổi vùng chạm ngoài phương án đã duyệt quay lại bước L bên dưới. Chỉ đọc lại ảnh khi Artist gửi feedback cần đối chiếu hoặc thay reference liên quan. Dùng chung một kế hoạch QA cho hình ảnh, layout và hành vi. Lần đầu kiểm đủ, sau đó chỉ kiểm phần ảnh hưởng khi có bằng chứng hợp lệ. Dùng [kiểm tra tự động](references/deep-qa.md) để chọn Standard hoặc Deep theo rủi ro, kiểm đúng phạm vi đổi, hình học, mask, thao tác và layout bằng cùng dữ liệu runtime. Kiểm reflow theo cây đã khóa, thử nhiều số lượng item, chữ dài và vùng chạm sau cuộn. Báo riêng số kiểm mới, dùng lại và phần chưa xác minh. Hiệu ứng chuyển động, hit-stop, haptic và phản hồi thưởng đi qua skill [vfx](../vfx/workflow.md), vì ảnh tĩnh và Gallery không đánh giá được chuyển động. Đối chiếu cỡ chữ thực ở mọi trạng thái, toàn bộ nội dung, vùng bấm, dấu tiếng Việt và tab cuối sau cuộn. Không tự bỏ tab hay cắt giá.
8. **Build, bàn giao và quản lý duyệt.** Đọc [Gallery và Approval](references/gallery-approval.md) và [phiên bản và bàn giao](references/delivery.md). Chỉ nút Approve trong Gallery của Artist tạo phê duyệt bền vững. AI đọc lại dữ liệu dự án và chỉ chuyển phạm vi thay đổi sang trạng thái cần duyệt. Tạo checkpoint khi cả nhóm được duyệt hoặc trước thay đổi lớn. Loại Gallery và Approval khỏi bản release. Chỉ export HTML standalone khi được yêu cầu. Đối chiếu đúng revision và đủ phạm vi trước bàn giao. Gắn chuẩn component với phạm vi Artist đã Approve. Không dùng kết quả Deep còn PENDING hoặc BLOCKED để bàn giao. Kiểm bản xuất riêng nếu có. Chỉ kèm runtime layout mà game sử dụng, tách dữ liệu QA và demo. Kiểm hồi quy nút và tab trên bản đóng gói cùng các kiểm thử Auto Layout hiện có.

Duy trì [UI_APPROVALS.json](assets/templates/UI_APPROVALS.json) và ghi bài học có giá trị tái sử dụng trong [UI_LESSONS_LEARNED.md](assets/templates/UI_LESSONS_LEARNED.md). Khi thiếu source, build hoặc runtime, ghi chính xác giới hạn bằng chứng và những kiểm tra còn thiếu.

## Kiểm kê toàn game, bước L và Autopilot

Mục này bổ sung cho Gate ở đầu tài liệu và áp dụng trước bước 4. Phần Gate gốc giữ nguyên.

**Kiểm kê và phân tích gameplay (bước 1–3).** Reskin toàn game là mặc định khi nhận "reskin UI" hoặc "đổi theme"; chỉ thu hẹp khi user chỉ định rõ màn hình, nhóm hoặc thuộc tính. Một màn gameplay chỉ là mẫu style, không phải phạm vi. Trước khi dựng concept, kiểm kê mọi màn hình, popup, state và asset, rồi phân tích vùng cần nhìn, vùng input và vị trí nút theo [ui-audit](../ui-audit/workflow.md). Ghi mã danh mục vào `concept.md`; bước B chốt danh mục, không thu nhỏ theo phần đã làm.

**Bước L, duyệt layout.** Bắt buộc trước khi đổi vị trí, anchor, kích thước ngoài, khoảng cách giữa phần tử, nhóm hoặc thứ tự, hiển thị theo state, vùng chạm hay quy tắc responsive. Một lựa chọn style không duyệt việc dời nút, kể cả khi feedback đến sau khi style đã duyệt. Thứ tự trong bảng Gate trở thành A → L (nếu có đề xuất đổi layout) → B → bước 4. Task chỉ sửa layout trên style đã duyệt đi L → bước 4. Giữ nguyên layout thì ghi "giữ nguyên" vào `concept.md` và bỏ qua L.

| Bước gate | Hiển thị cho user | Mở bằng | Tiếp theo |
|---|---|---|---|
| L. Duyệt layout | ảnh gốc cạnh phương án trên cùng viewport và state, mã phương án, ID nút, trước → sau, lý do theo [phân tích gameplay](../ui-audit/references/gameplay-layout.md), phạm vi tác động, điểm chưa đo, phần giữ nguyên | **"duyệt layout"** hoặc **"giữ layout gốc"** (có thể kèm mã phương án, không phân biệt hoa thường hay dấu) | Bước B |

- Kết thúc tin nhắn bằng "Bạn chọn **duyệt layout** cho phương án này hay **giữ layout gốc**?" rồi dừng. "ok", việc chọn concept hay "bắt đầu reskin" không phải duyệt L.
- Giữ layout gốc vẫn phải đổi style mọi mục đã chốt. Nếu style không triển khai an toàn trong giới hạn đó, đưa phương án khác và chờ quyết định.
- Quyết định chỉ áp dụng cho đúng phiên bản và phạm vi đã trình. Cần dời thêm nút, đổi hit area, lan sang nhóm khác hoặc bản gốc thay đổi thì dừng phần đó và trình lại L. Không tự mở rộng để chữa lỗi QA.
- `concept.md` ghi thêm mã bản gốc, phiên bản đề xuất, quyết định L, nguyên văn câu trả lời và thời điểm. Reference mới chạy lại A, L (nếu có), B.

**Autopilot (ủy quyền thường trực).** Ngoại lệ duy nhất cho câu "Tự làm hết không mở gate" ở đầu tài liệu. Chỉ áp dụng khi `concept.md` hoặc brief task ghi sẵn ai ủy quyền, ngày và phạm vi. Khi đó AI tự trả lời các gate trung gian thay vì dừng chờ, chỉ trong phạm vi đã ghi:

- **A:** chấm 3 concept bằng rubric và concept-fit gate trong [chất lượng UI](references/ui-quality.md), chọn bản điểm cao nhất không có blocker. Ba concept vẫn là bản sửa trên screenshot thật và bám reference hoặc concept art của Artist.
- **L:** giữ layout gốc. Chỉ đề xuất đổi khi số đo `check_layout.py` có lỗi, và đề xuất đó vẫn ghi theo đúng mẫu bước L.
- **B:** bắt đầu ngay sau A và L.
- Ghi mọi quyết định vào `concept.md` dưới nhãn "auto-decision (standing authorization)" kèm điểm số, lý do và thời điểm. Không ghi thành câu trả lời của user.
- AI không bao giờ ghi `approvals[]` thay Artist. Kết quả QA tự động ghi vào `auto_qa[]` của [UI_APPROVALS.json](assets/templates/UI_APPROVALS.json) với `approver` là `agent-autoqa`. Chỉ nút Approve của người trong Gallery tạo phê duyệt bền vững.
- Reference mới của user vẫn thắng và đưa quy trình về bước A. Thiếu screenshot thật, build hoặc runtime thì ghi giới hạn bằng chứng, không suy diễn.
