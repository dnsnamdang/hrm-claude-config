# Plan — Báo cáo số lượt SC - BD cho 1 khách hàng

## Phase 1 — BE (hrm-api, Modules/Sale)
- [x] Service `WarrantyRepairByCustomerReportService` (quyền/phạm vi, lượt SC + BD, gom thiết bị, summary, item-list)
- [x] Print service + blade in + Excel export + blade Excel
- [x] Controller + route `v1/sale/reports/warranty-repair-by-customer` + `checkPermission` 2 mã
- [x] Catalog `sale.php`: thêm `hrm` vào `platforms` 2 mã
- [x] Kiểm số liệu bằng SQL độc lập (khách nhiều lượt), phạm vi 4 mức, 403 khi không quyền

## Phase 2 — FE (hrm-client)
- [x] `pages/sale/warranty-repair-by-customer-report/index.vue` + Summary + Table + VisitModal
- [x] Menu `sale-hub.js` → link + quyền
- [x] Verify trình duyệt 1366px: chưa chọn khách, chọn khách, đổi kỳ, popup, In, Excel

## Phase 3 — Bàn giao
- [x] Commit nhánh feat, cập nhật STATUS + memory

### Checkpoint — 2026-11-16 (xong, chưa push)
Vừa hoàn thành: BE + FE + verify trình duyệt 1366px (chưa chọn khách, chọn khách, popup lượt, In popup, In chính bỏ cột, Excel,
403 khi không quyền, 4 mức phạm vi, đối chiếu SQL độc lập khách 29TPHXDO-60: 37 lượt SC / 33 lượt BD / 59 thiết bị).
Commit `feat/bc-so-luot-sc-bd-khach-hang`: api `90c284aac`, client `58343d85d`.
Bước tiếp theo: user check → push + merge `develop`. Deploy `permission:catalog-sync`.

### Checkpoint — 2026-11-16 (merge develop)
Vừa hoàn thành: push `feat/bc-so-luot-sc-bd-khach-hang` + merge vào `develop` (api `d51632a4c`, client `f9b8ced17`). Merge kéo theo 8 commit đã có trên gop_db mà develop chưa có (7 commit trợ lý agent của dnsnamdang, 1 commit "Giao cho tôi" của Manh Cuong).
Bước tiếp theo: QA trên dev (HRM `/sale/warranty-repair-by-customer-report`, ERP `/admin/report/warranty_repair_service_by_customer`); dev chạy `permission:catalog-sync`; lên gop_db khi user bảo.
Blocked:

## Ngày 17/11/2026 (@junfoke)
- [x] 17/11/2026 — Hỗ trợ check route ERP `warranty_repair_service_by_customer` + quyền: URL đúng là `/admin/reports/...` (gõ `report` sẽ 404); route và menu ERP không chặn quyền, ai đăng nhập cũng mở được — quyền chỉ quyết phạm vi dữ liệu: `sale.bao_cao_so_luot_sua_chua_bao_duong_cho_1_khach_hang.view` (≥ GROUP tất cả công ty / ≥ COMPANY công ty mình), `..._theo_nhan_vien.view` (≥ DEPARTMENT phòng / ≥ PART bộ phận).

## Ngày 18/11/2026 — phản hồi QA (@junfoke)
- [x] 18/11/2026 — Lỗi #12215 (BC số lượt SC - BD cho 1 khách hàng):
  - Thêm Tùy chỉnh cột (nút đầu cụm; cột STT + Công ty / Tên hàng khoá không tắt được).
  - Phân cấp Công ty / Tên hàng: công ty lấy theo công ty của HĐ dịch vụ (`wr.company_id`, tên `companies.name`), dòng công ty có tổng riêng, bấm số mở danh sách lượt của cả công ty; thiết bị đánh STT 1.1, 1.2… liên tục qua các trang. Áp cả In và Excel (Excel ghi STT kiểu chữ để "1.10" không thành 1.1).
  - Bỏ làm tròn tiền (ra 2,289,999.6 như ERP) ở bảng, khối tổng hợp, popup, In, Excel.
  - Ngày tạo trong popup danh sách lượt thêm giờ (dd/mm/yyyy hh:mm); thu hẹp cột Serial, SL, Giá trị; bỏ khoảng trắng dưới bảng; số dòng/trang 10/20/50/100 ở bảng chính + popup.
  - Cột NCC giữ nguyên theo user: HRM hiện "Tân Phát" là đúng (ERP so nhầm mã nên ghi "Khác") — đã soạn câu trả lời QA.
  - File: FE 4 file `pages/sale/warranty-repair-by-customer-report/`; BE `WarrantyRepairByCustomerReportService`, `...PrintService`, `WarrantyRepairByCustomerReportExport`. Kiểm local 2 khách hàng (1366px, In chọn cột, Excel).
- [x] 19/11/2026 — Commit + push #12215 lên `develop`: api `0e7c6a3a1`, client `4074d86c5` (đi kèm 2 commit chặn gửi tự khai `55585ddb1` / `57eb9a078`). Câu trả lời QA (#12215 cột NCC, #12218) đã soạn để user dán Redmine.

## Ngày 30/11/2026 (@junfoke)
- [ ] 30/11/2026 — Lỗi #12337 #12338: [ERP => HRM] BC số lượt sửa chữa - bảo dưỡng cho 1 KH — đã đọc yêu cầu + ảnh; #12337 cần ⓘ tiêu đề nhiều dòng (cùng câu hỏi header chung với #12356), đang chờ user chốt. Chưa sửa. → xong 01/12 (dòng dưới).

## Ngày 01/12/2026 (@junfoke)
- [x] 01/12/2026 — Lỗi #12337 #12338: [ERP => HRM] BC số lượt sửa chữa - bảo dưỡng cho 1 KH — ⓘ tiêu đề cùng chữ ⓘ bộ lọc (dùng header chung đã sửa ở #12356 + `utils/report-purpose.js`); placeholder ô khách hàng → "Tìm kiếm mã / tên khách hàng..."; ô Khách hàng rộng hơn, ô Thời gian hẹp lại (CSS riêng trang); bảng phân cấp có mũi tên bung/thu từng công ty + ô chọn "Đến công ty / Đến thiết bị"; dòng TỔNG bỏ "N thiết bị"; mọi số thống kê bấm được (Thiết bị / số HĐ / Tổng giá trị → tất cả lượt; giá trị SC / BD → lượt loại đó). Kiểm local (KH 29TPHPTH-1). Ghi chú QA: "cắt khoảng trắng thừa cuối bảng" đã thử 1000/1200/1366/1600px không thấy ⇒ nhờ QA chụp khoanh chỗ. Commit + push `develop`: client `736462010`.

## Ngày 02/12/2026 (@junfoke)
- [x] 02/12/2026 — Fix phản hồi #12215 (QA 28/11: chưa thấy bảng dạng cây, muốn link ở mọi số thống kê): đối chiếu code `develop` ⇒ đã làm trong #12337/#12338 (client `736462010`, 01/12), ảnh QA chụp trước commit đó. Không sửa code, soạn ghi chú nhờ QA test lại bản mới.

## Ngày 07/12/2026 (@junfoke)
- [x] 07/12/2026 — Tính năng #12495: BC số lượt SC-BD cho 1 khách hàng — thêm bộ lọc Công ty (theo công ty của hợp đồng dịch vụ), áp cho bảng, khối tổng hợp, popup chi tiết, In và Excel. Đầu file Excel (báo cáo chính + popup danh sách lượt) thêm dòng "Công ty: …" ngay dưới dòng Khách hàng khi có lọc; popup mở theo dòng công ty cụ thể thì tên công ty đã ở dòng phụ "Công ty: … · Thiết bị: …" nên không lặp (bản in popup cũng vậy). Popup xem chi tiết đã có sẵn từ trước. Thử khách có HĐ ở 3 công ty (lọc công ty 4 ra đúng tên). Đã push develop: api `6ef116ea4`, client `f1673ca9b`.

## Ngày 08/12/2026 — Fix phản hồi #12495 (@junfoke)
- [x] 08/12/2026 — Fix phản hồi #12495: bộ lọc Công ty đứng trước Khách hàng và khoá được; DS Khách hàng chỉ hiện khách thuộc công ty đang chọn (= có báo giá của công ty đó, user chốt); đổi công ty mà khách đang chọn không thuộc thì tự xoá ô Khách hàng, không thông báo (user chốt), báo cáo tự tải lại. Ghi chú QA: ai đã lưu thứ tự bộ lọc riêng phải khôi phục mặc định. Chưa xem lại trên màn sau sửa cuối. Push `develop`: api `a0980675f`, client `cb5ef49bf`.

## Ngày 10/12/2026 (@junfoke)
- [x] 10/12/2026 — Gộp mã quyền "theo nhân viên" vào mã chính đủ 4 mức (cùng đợt với BC Làm dịch vụ BH-SC-BD — chi tiết ở `bao-cao-lam-dich-vu-bh-sc-bd`). Push `gop_db` api `6ef94abeb`, client `b3bbb2461`, ERP `ad31117dfe`.
