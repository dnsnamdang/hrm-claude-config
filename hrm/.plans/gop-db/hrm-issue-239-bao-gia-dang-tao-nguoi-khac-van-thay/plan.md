# Báo giá "Đang tạo" của người khác vẫn thấy ở danh sách (HRM issue ISS-202612-0137 / #239) — @cuong61n

Người báo: Nguyễn Thị Thu Huyền (employee 867), 09/12 09:18 · hạn 17:30 09/12 · màn Báo giá (/assign/quotations).

## Phase 1 — Điều tra
- [x] 09/12 Đọc issue trên PROD (chỉ đọc) — trạng thái `assigned`, người xử lý @cuong61n
- [x] 09/12 Lần code: `QuotationService::getListForUser()` chỉ lọc theo phạm vi mã `presale.danh_sach_bao_gia.view` (`PresaleViewScope::applyWithColumn`, cột `created_by`) — KHÔNG có luật riêng ẩn phiếu "Đang tạo" (status 1) của người khác ở bất kỳ mức phạm vi nào; màn chi tiết (`findViewableQuotation`) dùng cùng phạm vi
- [x] 09/12 Kiểm PROD bằng tinker (code de7494d59): Huyền có scope = 4 (Tổng công ty) do giữ vai trò Super Admin của 7 công ty (TPE_Super admin (DNS DÙNG), TPE/EG/TPV/TPSG/TPHP/DTTDETEK_Super Admin) → thấy 669 báo giá, trong đó 104 phiếu "Đang tạo" của người khác (vd BG-2026-01354, 01351, 01346…). 65 lượt gán vai trò trên PROD có phạm vi Tổng công ty cho mã này
- [x] 09/12 Kết luận: KHÔNG phải lỗi code — đúng thiết kế phân quyền hiện tại (quyền Xem cấp Tổng công ty = thấy mọi trạng thái). Muốn ẩn phiếu nháp của người khác là THAY ĐỔI NGHIỆP VỤ → chờ user chốt
- [x] 09/12 User chốt (b): báo giá "Đang tạo" CHỈ người tạo thấy, không ngoại lệ (kể cả Super Admin / quyền Tổng công ty)

## Phase 2 — Sửa BE (worktree gop_db-api, nhánh gop_db, base 3edf9731d)
- [x] 09/12 Nghiệp vụ: phiếu Đang tạo (status 1, cả báo giá thường lẫn báo giá tổng) của người khác không hiện ở danh sách Báo giá, xuất Excel danh sách, chi tiết / xuất file / sao chép (404), tab Báo giá của dự án, tab Báo giá dự án cha (khu vực 1 báo giá con + khu vực 2 báo giá tổng), chi tiết báo giá tổng. Luồng hệ thống (đóng theo dự án, hết hiệu lực, chọn BG gộp — chỉ lấy Đã duyệt/Trúng thầu) không đổi
- [x] 09/12 Kỹ thuật: scope `Quotation::scopeHideOthersDraft()` (status != 1 OR created_by = auth()->id()); gắn vào `QuotationService::getListForUser()` + `scopedQuotationQuery()`, `QuotationController::byProject()` + `childrenQuotations()`, `SummaryQuotationController::childQuotations()` + `index()`; `show()` báo giá tổng trả 404 nếu nháp của người khác
- [x] 09/12 Kiểm: tinker DB local_hrm_erp — user 867 (scope 4): danh sách 0 phiếu nháp của người khác (trước sửa thấy 17), chi tiết BG nháp #48 của user 27 → không tìm thấy, tab dự án 102 không có; người tạo 27 vẫn thấy cả 2 nơi. Sửa `QuotationActionFlagsTest` theo luật mới (draft_other phải vắng ở danh sách + chi tiết 404) → 11/11 OK. Chạy 14 file test Quotation*: 11 OK, 3 file (BomQuotationGolden, QuotationDirectExportShowChildren, QuotationIndustryScope) lỗi Y HỆT bản chưa sửa — lỗi có sẵn, không do thay đổi này
- [x] 09/12 Commit `fe95e05cc` (merge `4aa8dd590`) đẩy `origin/gop_db` (hrm-api) theo lệnh user
- [x] 09/12 Deploy PROD `~/build_tpe.sh` (log `~/build_tpe_20261209_issue239.log`): BE ở `4aa8dd590`, Nothing to migrate; opcache revalidate 2s. Kiểm PROD bằng tinker: Huyền (867) danh sách 567 BG, 0 phiếu nháp người khác (trước sửa 104), mở BG-2026-01354 → không thấy; người tạo 553 vẫn thấy 4 phiếu nháp của mình + mở được BG-2026-01354
