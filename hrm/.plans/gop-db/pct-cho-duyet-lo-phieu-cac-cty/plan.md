# Màn "Phiếu đi công tác chờ duyệt" thấy phiếu của mọi công ty — @cuong61n

> Nguồn: báo trên nhóm chat 01/12/2026 — TP Kinh doanh 1 (a Tuân) mở cửa sổ duyệt thấy hết phiếu các công ty. Chưa có số Redmine.

## Phase 1 — Điều tra
- [x] 01/12 Lần code màn `/timesheet/business_trip_assigns/approve` → API `GET timesheet/business_trip_assigns/approve` → `BusinessTripAssignService::approve()` (hrm-api `Modules/Timesheet/Services/BusinessTripAssignService.php:450`).
  - Nghiệp vụ: màn duyệt không lọc theo công ty đang thao tác, cũng không lọc theo người cần duyệt → ai mở cũng thấy toàn bộ phiếu (trừ phiếu đang tạo) của mọi công ty, gồm cả phiếu Đã duyệt / Đã huỷ chứ không chỉ "chờ duyệt".
  - Kỹ thuật: (1) thiếu `where company_id = CurrentCompany::id()` (màn `index()` có, dòng 177); (2) `$query = $this->model; $query->where('created_by', …)` không gán lại → điều kiện bị bỏ. Đã kiểm bằng tinker: SQL ra `select * from business_trip_assigns where status != ?` — mất hẳn `created_by`. Nghĩa là kể cả người KHÔNG có quyền `assign.phieu_di_cong_tac.manage` cũng thấy hết. (3) Không lọc trạng thái chờ duyệt.
  - Lỗi có từ lâu (cùng code trên `origin/tpe`), không phải do gộp DB.
- [x] 01/12 User chốt: (1) lọc theo phòng ban người duyệt quản lý, (2) chỉ hiện phiếu chờ duyệt, (3) không chặn quyền ở API duyệt.

## Phase 2 — Sửa BE
- [x] 01/12 `BusinessTripAssignService::approve()`: chỉ phiếu `status = Gửi duyệt`; người xem phải có quyền `assign.phieu_di_cong_tac.manage` và phiếu có NV đi công tác thuộc phòng ban người xem quản lý (`listManageDepartmentIds()` — công ty đang thao tác, gồm cờ "quản lý tất cả phòng ban"); không quyền / không quản lý phòng nào → rỗng. Cùng luật với người nhận thông báo "Chờ duyệt" lúc Gửi duyệt (controller `store`). FE không đổi.
- [x] 01/12 Kiểm bằng tinker trên DB local (220 phiếu chờ duyệt / 10.471 phiếu): 9 tài khoản, đối chiếu danh sách màn với tập người nhận thông báo của từng phiếu → 8 khớp tuyệt đối; 1 người lệch 4 phiếu, đều thuộc công ty 4 trong khi đang thao tác công ty 1 → đúng thiết kế (đổi công ty sẽ thấy). Không còn phiếu khác công ty / phiếu đã duyệt-huỷ.
- [x] 01/12 Commit hrm-api `279e72452` đẩy thẳng `gop_db` (qua worktree tạm từ origin, không đụng nhánh local `gop_db-main`).
- [x] 01/12 Đã deploy PROD (`~/build_tpe.sh` trên hrm-prod, Nothing to migrate, FE không đổi). Kiểm trên prod bằng tinker: a Nguyễn Đức Tuân (10610027, chỉ quản lý HN_KD1) còn 69 phiếu — toàn bộ cty 1, trạng thái Gửi duyệt (trước: thấy phiếu mọi công ty, mọi trạng thái; toàn hệ thống có 274 phiếu chờ duyệt).
