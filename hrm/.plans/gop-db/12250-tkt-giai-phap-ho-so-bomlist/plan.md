# #12250 Quản lý dự án TKT — tab Giải pháp: Hạng mục trong dự án + tab con Hồ sơ + Bomlist (@junfoke)

Nhánh `task_12250` (api + client, tách `origin/gop_db`). Lên `develop` bằng cherry-pick riêng commit (nhánh kéo theo 28 commit gop_db develop chưa có).

## Ngày 03/12/2026 (@junfoke)
- [x] 03/12/2026 — Tính năng mới #12250: tab "Giải pháp" màn Quản lý dự án TKT có 4 tab con (Thông tin giải pháp · Yêu cầu điều chỉnh GP · Hồ sơ · Bomlist).
  - Phân vùng "Hạng mục trong dự án" dưới Thông tin giải pháp, chỉ hiện khi giải pháp tích "Có hạng mục"; dùng lại `CategoriesTable` + API `solutions/{id}/manager/modules` của màn Quản lý giải pháp.
  - Tab Hồ sơ chuyển từ thanh trên xuống tab con: liệt kê hồ sơ cả Giải pháp lẫn Hạng mục, mọi trạng thái trừ Nháp (cũ chỉ hồ sơ GP đã duyệt) — viết lại `ProspectiveProjectService::getReviewProfiles`; 13 cột, lọc thêm Loại / Trạng thái / Hạng mục; giữ cột "Yêu cầu XD Giá" + nút Yêu cầu xây dựng giá / Tạo báo giá; cột Người duyệt lấy từ Trung tâm phê duyệt (hồ sơ cũ lấy người cập nhật cuối lúc Duyệt / Không duyệt).
  - Tab Bomlist: dùng lại API BOM List (theo phạm vi quyền BOM List), 6 ô lọc (API thêm lọc riêng `code` / `name`), 11 cột, Mã BOM bấm sang chi tiết; Version GP / hạng mục là version hiện tại như màn BOM List.
  - Thử local: dự án 113 hiện 3 hạng mục; dự án 273 tab Hồ sơ 2 dòng đủ cột + popup xem đúng, Bomlist 1 BOM, lọc Mã BOM không khớp ra rỗng. Local không có hồ sơ hạng mục ⇒ QA cần test kỹ phần này.
- [x] 03/12/2026 — Push nhánh: api `88e47f2c7`, client `52664622a`; cherry-pick lên `develop`: api `6280fc8c4`, client `3fb0279ed` (không xung đột, đã kiểm develop có đủ phụ thuộc). Server client local 3000 hết bộ nhớ sau hot-reload ⇒ bật lại với heap 8 GB.

### Checkpoint — 03/12/2026 15:00
Vừa hoàn thành: #12250 lên develop.
Đang làm dở: —
Bước tiếp theo: QA test trên dev (chú ý hồ sơ hạng mục). Chưa lên gop_db.
Blocked:

## Ngày 04/12/2026 (@junfoke)
- [x] 04/12/2026 — #12250 lên cổng chính theo yêu cầu user: merge `task_12250` vào `gop_db` cả 2 repo — api `ea07d25e1..049a8a65f`, client `08c39bccd..06faad2b2` (đã push). Không xung đột; các commit mới trên gop_db không đụng file của #12250; PHP qua kiểm cú pháp.
