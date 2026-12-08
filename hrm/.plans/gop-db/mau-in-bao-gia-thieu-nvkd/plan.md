# Mẫu in báo giá không hiện Đại diện kinh doanh (hỗ trợ vận hành, chưa có số Redmine) — @cuong61n

Nguồn: nhóm "TPE - Hỗ trợ phần mềm" 08/12 — Vũ Ngọc Nam (HN_KDXM) báo: báo giá in ra chỉ có thông tin
khách hàng, không có thông tin nhân viên kinh doanh. Nguyễn Thị Lệ chuyển cho bên mình xử lý.

## Phase 1 — Điều tra

- [x] 08/12 Lần nguồn dòng "Đại diện kinh doanh/ Email" + chỗ ký cuối trang trên mẫu in
  `components/assign/quotation/QuotationPrintPreview.vue` (origin/gop_db 0eafc3b6e). Mẫu CÓ dòng này,
  giá trị lấy từ prop `salesEmployeeName/Email` do nơi mở bản in truyền vào. 4 nơi mở bản in:
  - Màn chi tiết báo giá `pages/assign/quotations/_id` → dùng `item.sales_rep_name/email` do BE trả
    (`DetailQuotationResource::salesRepInfo`: NVKD chính của dự án, không có thì NGƯỜI LẬP) → ra tên đúng.
  - Nút In ở dòng màn danh sách báo giá (`QuotationRowOutputModals.vue`), màn báo giá tổng hợp
    (`summary-quotations/_id`) → FE tự tra `project.main_sale_employee_id` trong store, KHÔNG lùi về người
    lập → báo giá không gắn dự án là RỖNG.
  - Tab báo giá con trong dự án (`ProspectiveProjectParentQuotationsTab.vue`) → không truyền prop → luôn RỖNG.
- [x] 08/12 Đối chiếu DB PROD `hrm_erp_gop` (chỉ đọc): 2 báo giá của Vũ Ngọc Nam hôm nay
  BG-2026-00767, BG-2026-00748 đều `project_id = NULL`; từ 27/10 có 186/250 báo giá không gắn dự án →
  in từ nút In ở danh sách đều mất dòng Đại diện kinh doanh. PROD đã có trường `sales_rep_name` (709d27dd6).

## Phase 2 — Sửa (user chốt 08/12: sửa trên nhánh gop_db; không dự án thì in người lập)

- [x] 08/12 FE `QuotationPrintPreview.vue` (worktree `gop_db-client`, nền origin/gop_db 0eafc3b6e): thêm
  computed `salesName/salesEmail` ưu tiên `item.sales_rep_name/email` của BE, prop chỉ dự phòng; thay ở dòng
  "Đại diện kinh doanh/ Email", chỗ ký cuối trang và biến điều khoản báo giá → cả 4 nơi mở bản in ra
  NVKD chính dự án, không có thì người lập. 4 nơi đều đã gọi `assign/quotations/{id}` nên có sẵn trường này
  (màn tổng hợp spread `...detail`). Đã push gop_db `70c1e4051` 08/12.
- [x] 08/12 Test local Playwright (:3002 → API :8003 worktree gop_db-api, DB local_hrm_erp, TK namdangit), mở
  "Xem trước" và đọc dòng Đại diện kinh doanh + chỗ ký — đều ĐẠT:
  - Chi tiết BG-2026-00221 (không dự án, tạm đặt người lập = Nguyễn Đức Tuân) → "Nguyễn Đức Tuân / tuannd.kd1@…".
  - Nút In dòng danh sách: BG-2026-00221 → Nguyễn Đức Tuân (trước sửa: trống); BG-2026-00091 (dự án, NVKD chính
    Vũ Tuấn Việt, người lập DNS Admin) → Vũ Tuấn Việt.
  - Báo giá tổng hợp TEST-BGT-6afbe156aa366 đã duyệt (tạm đặt người lập = Vũ Tuấn Việt) → Vũ Tuấn Việt.
  - Tab Báo giá dự án cha #157 (tạm gắn dự án #5 làm con) → BG-2026-00091 ra Vũ Tuấn Việt (trước sửa: luôn trống).
  - Console chỉ có cảnh báo Vue sẵn có của TktTab/SolutionApprovalModal, không liên quan. Đã trả lại dữ liệu test.
- [x] 08/12 Deploy PROD tpe (`~/build_tpe.sh`, hrm-client 70c1e4051, exit 0; bundle mới đã có `sales_rep_email`, site 200).
- [ ] Báo lại nhóm hỗ trợ (Vũ Ngọc Nam / Nguyễn Thị Lệ) — user tự báo.
