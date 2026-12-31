# Đề xuất bố cục

- Màn hình, phạm vi, bản gốc, mã phương án, nguồn bằng chứng và giới hạn
- Vòng chơi, mục tiêu phải thấy, camera, input, tay sử dụng, hệ tọa độ và quy đổi
- Ảnh gốc và phương án trên cùng state/viewport, chú thích vùng bảo vệ

| State / viewport / fixture | Vùng nhìn, input và chủ điều khiển | Biên / nguồn đo | Rủi ro gốc và thay đổi |
|---|---|---|---|

| ID / P0–P4 / tần suất | Visual, hit, anchor gốc → đề xuất | Ứng viên bị loại và lý do | Tác động, phần giữ nguyên |
|---|---|---|---|

| Case dự kiến | Kiểm tra tự động | Kiểm tra runtime | PASS / FAIL / WARNING / UNVERIFIED và bằng chứng |
|---|---|---|---|

Quyết định L và phạm vi có hiệu lực tra trong `concept.md`. Chưa có quyết định thì giữ nguyên game. Sau triển khai đối chiếu đúng mã phương án với bản đo thực tế.
