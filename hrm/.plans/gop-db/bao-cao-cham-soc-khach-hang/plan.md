# Plan — Báo cáo chăm sóc khách hàng (@junfoke)

Design: `design.md` cùng thư mục. Nhánh `feat/bao-cao-cham-soc-khach-hang` (api + client, worktree `.worktrees/bc-cham-soc-kh`).
Khuôn bám: `pages/customer-care/report/install-delivery-repair` (cùng phân hệ, đã có trên gop_db) + skill report-styles;
ô tổ chức bám `pages/assign/report/potential-customer-care` (`V2BaseCompanyDepartmentFilter`).
Lưu ý: bộ dùng chung mới (`reportAutoSearchMixin`, `reportDrillListPrintMixin`, `ServesDrillListPrint`) mới có ở `develop`,
CHƯA có trên `gop_db` ⇒ không dùng; khi gop_db nhận các bộ này thì chuyển sang.

## Phase 1 — BE (hrm-api)
- [x] Catalog: mã `customer_care.bao_cao_cham_soc_khach_hang.view` (scopes 1-4, platforms hrm)
- [x] Route nhóm `customer-care/report/customer-care` + `checkPermission` (6 endpoint chỉ đọc)
- [x] `CustomerCareBillReportService`: index (summary + trang KH), item-list (`metric`, `customer_id`, `p_feedback`, `q` không dấu), filter-options; phạm vi `owner_members` theo người tạo phiếu
- [x] `CustomerCareBillReportPrintService` + 2 blade in (bảng theo KH / danh sách lần gọi), chọn cột `cols`
- [x] `CustomerCareBillReportExport` (Excel bảng + Excel danh sách; số thật `#,##0`, tỉ lệ `0.00"%"`)
- [x] `CustomerCareBillReportController`

## Phase 2 — FE (hrm-client)
- [x] `pages/customer-care/report/customer-care/` index + ReportSummary + ReportTable (phẳng) + ItemListModal + DrillNum/ReportPagination (chép khuôn) + api/format
- [x] Menu CSKH › Báo cáo: gắn link + `codes`

## Phase 3 — Kiểm (01/12/2026)
- [x] `php -l` 7 file PHP; `permission:catalog-sync --dry-run` thấy mã mới (KHÔNG chạy thật: catalog gop_db làm "ngừng dùng" 11 mã của develop trong DB local dùng chung — chỉ INSERT riêng 1 dòng `permissions` cho mã mới, giữ lại trong DB local)
- [x] API (php -S 8101 bằng router nạp code worktree) với 10 phiếu mẫu `[TEST-CSKH]`: tổng 10 lần / 4 KH / 60%; lọc PB CSKH 5 lần, VINAMOTOR 2/3 = 66.67%; popup 4 lần gọi đúng thứ tự + số lần gọi; Excel 2 loại đúng định dạng; bản in chọn cột đúng
- [x] Phạm vi: mức 3 bỏ phiếu công ty khác (10 → 7), `can_change_company` false; mức 2 ra 7 vì TK test quản lý 39 phòng (đúng); không quyền → 403
- [x] Giao diện (Nuxt 3101, 1366px, playwright-b): bố cục khuôn rsum, popup tìm không dấu, In danh sách / In báo cáo xem trước đúng, đổi Phòng ban = 1 request, Xóa lọc = 1 request
- [x] Dọn: xoá 10 phiếu mẫu, gỡ quyền tạm của vai trò TPE_Super Admin, tắt server 8101/3101, đóng browser

## Phase 3b — Kiểm nốt (01/12/2026 chiều, user yêu cầu "kiểm nốt hết") — prod xác nhận `customer_care_bills` 0 dòng
- [x] Màn TRỐNG (0 phiếu): khối tổng hợp số 0 + ẩn Tỉ lệ, bảng "Không có dữ liệu phù hợp.", không có ô bấm; In + Xuất Excel ra file/bản in rỗng đúng khuôn
- [x] Phân trang (33 phiếu / 27 KH): 20 dòng, trang 2 STT 21–27, đổi 10 dòng → 3 trang, dòng TỔNG giữ nguyên
- [x] Cấu hình cột: 3 cột khoá, ẩn "Thiết bị" thì TỔNG + dòng cùng bớt, F5 vẫn giữ; trả lại đủ 9 cột
- [x] Ô Khách hàng: 1 ký tự báo "nhập thêm", gõ "vina" ra VINAMOTOR, chọn → 1 request, bảng còn 1 KH
- [x] Popup: lọc Phản hồi KH = NV kỹ thuật (7/33), sắp Ngày gọi tăng/giảm, nút Xuất Excel danh sách đúng 7 dòng + dòng điều kiện
- [x] SỬA: In / Excel danh sách chưa theo thứ tự đang sắp của popup (skill report-styles 4c) → popup gửi `sort`/`dir`, BE `sortRows()` sắp y FE (ô trống cuối, số so số, chữ Collator vi, bằng nhau giữ thứ tự). Kiểm: Excel ra đúng thứ tự Khách hàng giảm dần như popup
- [x] Ô Công ty (mức 4): chọn Tân Phát Sài Gòn → 2 KH / 3 lần, 1 request
- [x] Mức 3: ô Công ty ẩn, dữ liệu 33 → 30
- [x] Không quyền: mở thẳng địa chỉ → trang 404 "không được cấp quyền", không gọi API; trang Tổng quan CSKH ẩn mục; cấp lại thì mục hiện, bấm mở đúng màn
- [x] Mức 2 / 1 bằng NV khác (tinker `auth()->setUser`): NV 235 (QL phòng CSKH) 28 phiếu = SQL mong đợi; NV 242 (QL bộ phận 3, 6) 26 phiếu, không có phiếu NV 237 ngoài bộ phận; cả hai không đổi công ty được
- [x] Dọn: xoá 33 phiếu mẫu, gỡ quyền tạm của 3 vai trò (100002, 100031, 100086), tắt 8101/3101, đóng browser
- Ghi nhận ngoài phạm vi: bấm vào phần đệm ô tiêu đề popup (ngoài chữ) không sắp — hành vi vỏ dùng chung `V2BaseReportModal`, các báo cáo khác cũng vậy

## Phase 4 — Đưa lên
- [x] Commit + push nhánh `feat/bao-cao-cham-soc-khach-hang`: api `12ab9241d`, client `7ca7e501f`
- [x] User chọn CHỈ commit báo cáo lên develop (nhánh kéo theo 20 commit api / 2 commit client của gop_db): cherry-pick -x ở worktree tạm, không xung đột, `php -l` + kiểm phụ thuộc trên bản develop, push develop: api `a17952262`, client `b2814f129`
- [ ] Deploy server dev (`catalog-sync` + build) — người có quyền server làm
- [ ] Lên gop_db — chờ user

### Checkpoint — 01/12/2026 15:00
Vừa hoàn thành: code BE + FE, kiểm API + giao diện local.
Đang làm dở: —
Bước tiếp theo: user review → commit/push nhánh `feat/bao-cao-cham-soc-khach-hang` → merge gop_db; deploy cần `permission:catalog-sync` + admin cấp mã mới ở `/admin/roles`.
Blocked: dữ liệu thật — `customer_care_bills` rỗng ở mọi DB local; ERP không có menu tạo phiếu CSKH (`customerCareBills.*`) ⇒ prod có thể cũng rỗng, cần user kiểm.
