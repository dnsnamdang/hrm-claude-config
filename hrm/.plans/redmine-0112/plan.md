# Plan — Đợt Redmine 01/12/2026 (23 vé Mới, dự án fix-bug-dao-tao-danh-gia)

Mô tả vé + ảnh: scratchpad session 43f4415d `rm/new.txt`, `rm/img/`.
Không commit / push cho tới khi user bảo. Không migration nếu chưa hỏi.

| Nhóm | Màn (hrm-client) | Vé |
|---|---|---|
| A | Phiếu xuất hàng — tạo mới `pages/finance/product-exports` | 12377 12376 12375 12374 (lỗi Lưu nháp sau chọn phiếu) |
| B | Yêu cầu xuất hàng `pages/finance/product-export-requests` (DS, chi tiết, sửa, in, popup HĐ) | 12373 12372 12371 12370 12369 12367 12366 12365 |
| C | YC xuất bán hàng mượn + Phiếu xuất bán hàng mượn `pages/finance/borrow-sell-requests`, `borrow-sells` | 12363 12362 12361 12360 12359 (số tiền luôn 0 → không tạo được) |
| D | BC tổng hợp bán hàng `pages/finance/sale-summary-report` | 12358 |
| E | BC doanh số theo NVKD `pages/sale/by-sales-staff-report` | 12355 12354 12353 (chậm) 12352 |
| F | Chuyển phân hệ xuất/nhập | 12351 — đã làm ở `.plans/menu-luong-xuat-nhap` (menu đủ link + phạm vi thủ kho) |

Mỗi nhóm: đọc vé + ảnh → so ERP khi cần → sửa → kiểm Playwright (127.0.0.1:3000) → ghi kết quả từng vé vào bảng dưới.

## Kết quả

Chưa commit. Playwright MCP treo trong lúc 4 agent chạy song song → phần UI CHƯA kiểm trực quan, chỉ kiểm curl/tinker/biên dịch Vue.

**A (12374–12377)** — ✓ code
- 12374 BUG Lưu nháp: YCXH theo HĐ HRM có `firm_contract_id` NULL → `syncTabs()` ghi NULL vào cột NOT NULL. Sửa `ProductExportService.php:2194` NULL→0. Trọn luồng local còn kẹt migration chưa chạy `2026_11_09_000001_add_hrm_contract_product_id_to_export_detail_tables` (môi trường).
- Bỏ tab → 3 khối; Xuất thẳng căn giữa; Người yêu cầu "Tên - Mã phòng" (BE trả `export_request_department_code`); ô KH col-md-3 + tooltip.
- 12377 placeholder, cặp nút ×/+, Người thực hiện theo khuôn `employeeOptionText` (Tên - Mã phòng - Mã NV, theo skill, không theo vé).
- 12375/12376 viết lại 2 popup: lọc Loại (+Người tạo), Tìm kiếm/Làm mới, link mã phiếu, ô trống để trống, màu header MISA, không đè menu; BE trả `type_options` + lọc `type`.

**C (12359–12363)** — ✓ code
- 12359 BUG: FE gửi loại HĐ vào trường `type` (= loại phiếu 1 bán/2 KM) + BE đặt giá 0 cho mọi HĐ không phải hãng/HRM. Sửa store luôn type=1, chỉ bỏ giá khi type=2 (y ERP); `BorrowSellService::computeHeaderSums` bỏ điều kiện HĐ hãng. Test `BorrowSellStoreTest` sửa kỳ vọng, CHƯA chạy.
- 12360 bản in viết lại theo mẫu ERP (banner, Người tạo/Ngày tạo, khối thanh toán HĐ); từ chối: lý do * + lỗi inline; lịch sử → SystemInfoSection cuối trang.
- 12361 link đồng bộ, tổng tiền thành dòng tổng trong bảng. 12362 ô Bán nhỏ lại; "Lưu và tiếp tục" chỉ YCXBHM. 12363 lọc Người duyệt; bỏ trường thừa + khoảng trắng.
- Mở: PXBHM "Lưu và tiếp tục" (ERP không có, cần chốt hành vi); khối thanh toán HĐ in phần lớn = 0 như ERP; dữ liệu cũ type 2 trên dev/prod cần kiểm; `BorrowSellRequestHistoryModal.vue` mồ côi.

**D (12358)** — ✓ code: bỏ tìm KH ở ô search; "Ngày chứng từ"; KH trống trong popup do chỉ lấy `pe.customer_id` → fallback KH của HĐ (cache key v4); giãn cột. Component `sale-by-product-report/*` dùng chung với `/sale/sale-by-product-report` (ảnh hưởng cả màn đó). Chưa xác minh trên dữ liệu dev.

**E (12352–12355)** — ✓ code
- 12352/12355 Chỉ tiêu mặc định `''` (Làm mới xoá hết); số 0 để trống; Phối hợp Có/Không; popup HĐ sort.
- 12353 perf: `firstContractIds()` tính 1 lần + bỏ `whereDate`. index 01/01–30/11: 70,0s → 15,6s; export 31,3s → 12,3s; tổng tiền/số dòng khớp tuyệt đối. Đề xuất (chưa làm) index phủ `account_details(contractable_type, account_id, contractable_id, invoiceable_date_accounting)`.
- 12354 in: banner + Người lập; excel: tên file `bao_cao_doanh_so_theo_nhan_vien_kinh_doanh.xlsx`, banner, chữ đen, 0 để trống.

**B (12365–12373)** — đang chạy.

**F (12351)** — đã xong ở `.plans/menu-luong-xuat-nhap` (commit hrm-api `aeadd5652`, hrm-client `970e68fbf`).

### Checkpoint — 2026-12-01 18:00 (wrap up)
Vừa hoàn thành: nhóm A, C, D, E đã sửa code (chi tiết bảng trên); F (#12351) xong ở `menu-luong-xuat-nhap`.
Đang làm dở: nhóm B (#12365–#12373, YCXH) — agent còn chạy lúc 16:54, hrm-client đã có sửa ở `product-export-requests` (index, ProductExportRequestForm) nhưng CHƯA ghi kết quả từng vé ở đây. Toàn bộ A–E CHƯA commit (hrm-api + hrm-client working tree develop, thêm file mới `product-exports/components/_source-picker-table.scss`). UI chưa kiểm Playwright (MCP treo). `BorrowSellStoreTest` sửa kỳ vọng nhưng chưa chạy.
Bước tiếp theo: chờ nhóm B xong → ghi kết quả; mở lại Playwright kiểm từng màn; chạy phpunit liên quan (tuần tự); local chạy migration `2026_11_09_000001_add_hrm_contract_product_id_to_export_detail_tables` để kiểm trọn #12374; user cho commit/push.
Blocked: chờ user quyết — PXBHM có nút "Lưu và tiếp tục" không; khối thanh toán HĐ trên bản in YCXBHM lấy số thật hay y ERP; chấp nhận thay đổi component dùng chung `sale-by-product-report/*` (ảnh hưởng `/sale/sale-by-product-report`); kiểm dữ liệu cũ YCXBHM type sai trên dev/prod; có thêm index `account_details` cho #12353 không.
