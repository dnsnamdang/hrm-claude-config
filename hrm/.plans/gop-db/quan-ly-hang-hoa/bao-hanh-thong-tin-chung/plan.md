# ISS-202612-0063 (issue #165) — Hàng hóa: chuyển Bảo hành + Đơn vị bảo hành sang Thông tin chung

> @khoipv · nhánh `gop_db` (cả 2 repo) · nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=165
> Người tạo: Đào Thị Thúy · người duyệt: Nguyễn Thị Lệ · hạn 05/12/2026 17:30

## Yêu cầu

- Chuyển 2 trường **Bảo hành** + **Đơn vị bảo hành** từ tab *Quản trị hàng hoá* (riêng từng công ty, `product_company_coefficients`)
  sang bước *Thông tin chung* (1 giá trị chung, `products.guarantee` / `guarantee_type`).
- Sau đó chạy đồng bộ để toàn hệ thống dùng chung 1 giá trị bảo hành.

## Quyết định (user chốt 05/12)

1. Đồng bộ lấy giá trị của **công ty quản lý** (`products.company_id`, dòng có status) → trống thì giữ cột chung → vẫn trống thì
   lấy công ty khác đầu tiên có giá trị. Ghi đè cùng 1 giá trị xuống MỌI dòng công ty (ERP đọc dòng công ty vẫn khớp).
2. Bảo hành đi theo quy tắc Thông tin chung: **chỉ công ty quản lý sửa**; công ty lấy về chỉ xem.
3. Lệnh đồng bộ **ghi lịch sử hàng hoá** cho từng hàng bị đổi, người thực hiện "Hệ thống", ghi chú nêu rõ đồng bộ theo công ty quản lý.

## Tasks

### BE (hrm-api)
- [x] `AdminData`: bảo hành đọc từ `products` (guaranteeText, mediaAndGuarantee, formValues bỏ 2 ô bảo hành)
- [x] `ProductRequest`: rule `guarantee`/`guarantee_type` lên cấp chung; bỏ khỏi `adminRules()`
- [x] `ProductWriteService`: `fillCommon` ghi 2 cột + mirror xuống mọi dòng công ty; `writeAdmin` / `sameAsShown` bỏ bảo hành
- [x] `ProductFormResource` + `ProductDetailResource`: trả bảo hành ở phần chung
- [x] `ProductExportService`, `ProductPickerService`, `ProductLifecycleService`: đọc / chép bảo hành theo cột chung
- [x] Import Excel: bảo hành thành trường chung (bỏ khỏi FOREIGN_EDITABLE)
- [x] Lịch sử: khoá `guarantee` ("Bảo hành") ở phần chung, bỏ khoá công ty
- [x] Lệnh `products:sync-guarantee` (`--dry-run`) + ghi lịch sử
- [x] Sửa test cũ dính bảo hành theo công ty + thêm `ProductGuaranteeCommonTest` (16 case)

### FE (hrm-client)
- [x] `ProductFormGeneral`: thêm 2 ô Bảo hành / Đơn vị bảo hành; `ProductFormAdmin` bỏ 2 ô
- [x] `productFormModel` + validate `ProductForm`: khoá `guarantee` cấp chung
- [x] Chi tiết: `ProductTabGeneral` hiện Bảo hành, `ProductTabAdmin` bỏ

### Verify
- [x] php -l + chạy test MasterData liên quan (16 file)
- [x] E2E Playwright local 16/16 (chi tiết, form sửa, lỗi 1001, lưu 2 năm, lịch sử, hàng lấy về chỉ xem)
- [x] Dọn dữ liệu test local theo id (hàng 48811, cây loại SP 176/126/127/126, NV 1759, role 101342)
- [x] Compile FE (vue-template-compiler)
- [x] Chạy lệnh đồng bộ `--dry-run` trên DB local

### Kết quả test BE (05/12)
- ĐẠT: ProductGuaranteeCommon 16/16, AdminDataNullStatus, PriceAskingTempProduct, ProductCopyApi, ProductTakeApi, ProductImportForeignProduct, ProductImportSheet1, ProductImportValidateAdd, ProductWriteApi (case bảo hành sửa xong chạy lại đạt), ProductLifecycle `khoa_mo_khoa_dong_that` + Hardening `n14` (chạy riêng đạt — lỗi lúc đầu là deadlock do chạy song song)
- Lỗi KHÔNG liên quan bảo hành (đã có trước, không sửa):
  - ProductHistoryApi `co_quyen_xem…`: test còn mong 'Khóa'/'Mở khóa', code đã đổi thành 'Thay đổi trạng thái' từ #12113
  - ProductLifecycleApi: FK `accounting_stocks.product_id` lệch information_schema, `fk_1451` 200 vs 422
  - ProductReadApi: URL ảnh ERP, N+1 42 vs 40 query · ProductExportApi: khoá `price_coefficients_text` · CompanyPriceBackfill: FK company 9 · ImportWriteUpdate: FK business_policy_id = 0 (dữ liệu local)

### Checkpoint — 2026-12-05 11:35
Vừa hoàn thành: test BE + E2E, dọn dữ liệu test local
Đang làm dở: —
Bước tiếp theo: deploy BE + FE → `php artisan products:sync-guarantee --dry-run` xem số liệu → chạy thật (ghi lịch sử "Hệ thống")
Blocked: ERP (develop_02) vẫn sửa bảo hành ở dòng công ty — chưa đụng
