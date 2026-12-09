# Mẫu in báo giá thiếu SĐT khách + SĐT/Email kinh doanh so với ERP (issue HRM #226 · ISS-202612-0124) — @cuong61n

Nguồn: /assign/issues?open_issue=226 (prod). Chị Lệ tạo 08/12 từ tin nhắn nhóm, giao Nguyễn Minh Hằng, ưu tiên critical, SLA 1 ngày, trạng thái `assigned`.
Yêu cầu (2 ảnh đính kèm): bản in báo giá (vd BG #1108) phải có **Điện thoại/Email khách hàng** ở đầu và **khối người kinh doanh: Tên + Điện thoại + Email dưới "ĐẠI DIỆN KINH DOANH"** như ERP.

## Phase 1 — Kiểm tra (09/12)
- [x] 09/12 Đọc issue + 2 ảnh trên prod (tinker, chỉ đọc).
- [x] 09/12 Đối chiếu code: commit `051769748` (client) + `55e2dd41f` (api) của nguyentrancu97 08/12 17:10 đã thêm `sales_rep_phone` + tách dòng "Đại diện kinh doanh" / "Điện thoại/ Email" ở khối đầu `QuotationPrintPreview.vue`; prod (client `1d0327bab`, api `4aa8dd590`) đã có 2 commit này.
- [x] 09/12 Kiểm dữ liệu BG id 1108 (BG-2026-01106) qua `DetailQuotationResource` trên prod: `customer_contact_phone`=0978690456, `sales_rep_name/phone/email` đủ → khối đầu bản in đã hiện SĐT khách + SĐT/Email KD. `customer_contact_name` = null (dữ liệu, không phải lỗi in).
- [x] 09/12 Còn lệch ERP: khối chữ ký cuối trang HRM chỉ in tên (`QuotationPrintPreview.vue` ~dòng 265–269); ERP (`project_quotations/exports/extra_content.blade.php` + ảnh 2) in Tên + Điện thoại + Email dưới "ĐẠI DIỆN KINH DOANH".
- [x] 09/12 User chốt sửa luôn.

## Phase 2 — Sửa khối chữ ký (09/12)
- [x] 09/12 FE `components/assign/quotation/QuotationPrintPreview.vue`: dưới "ĐẠI DIỆN KINH DOANH" in tên (đậm như ERP) + `Điện thoại: {sales_rep_phone}` + `Email: {salesEmail}`, mỗi dòng `v-if` (màn dùng chung không có dữ liệu — summary-quotations, prospective-projects — tự ẩn). Không đổi BE (Resource đã trả `sales_rep_*`). Chuyển bản sửa sang worktree `gop_db-client` (cổng 3002, API 8003 = worktree `gop_db-api`) theo ý user; trả lại hrm-client sạch.
- [x] 09/12 Test Playwright :3002, BG local id 3013 (TEST-BG-6b00fc9c819d2) → Cấu hình in → Xem trước: khối chữ ký "ĐẠI DIỆN KINH DOANH / **Nguyễn Đức Tuân** / Điện thoại: 0971287381 / Email: tuannd.kd1@tanphat.com"; khối đầu vẫn "Điện thoại/ Email: 0971287381 / tuannd.kd1@tanphat.com". Đạt.
- [x] 09/12 Commit `f01749db7` push hrm-client gop_db.
- [x] 09/12 Deploy prod bằng `~/build_tpe.sh` (exit 0, hrm-client-tpe restart, HEAD `f01749db7`); kiểm bundle prod `.nuxt/dist/client/bd4f6f616d69ea2aae28.js` (12:22) đã có dòng `Điện thoại:`/`Email:` ở khối chữ ký; https://hrm.eteksofts.com trả 200. Chưa mở bản in BG 1108 trên prod bằng trình duyệt (không có tài khoản prod trong phiên). Đã deploy prod 09/12.
