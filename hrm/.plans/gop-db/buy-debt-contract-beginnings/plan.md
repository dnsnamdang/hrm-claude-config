# Plan — Danh mục hợp đồng mua đầu kỳ (port ERP → HRM)

**Người phụ trách:** @khoipv · Design: [design.md](design.md)

## Phase 1 — Port màn (2026-12-02)

### Khảo sát
- [x] Đọc ERP: `Contract\BuyDebtBeginningController`, model `BuyDebtContractBeginning`, 2 FormRequest, blade index/form/show, class JS, import, mẫu in 402, menu (Danh mục › Mua hàng `?type=all`)
- [x] Rà DB: 1.431 HĐ, `company_id` luôn NULL; 11 bảng tham chiếu morph; 1.404 HĐ đã được dùng, 516 HĐ ERP vẫn cho sửa/xóa (lỗi nhầm class)
- [x] Chốt 3 câu hỏi với user (chặn sửa/xóa khi đã dùng · phân cấp như ERP · quyền ghi như ERP)

### BE (`hrm-api/Modules/Purchase`)
- [x] Catalog quyền: thêm `hrm` vào `purchase.hop_dong_mua_dau_ky.view`
- [x] Entity `BuyDebtContractBeginning` (USAGE_REFERENCES 11 bảng, usedIds)
- [x] Service: phạm vi `owner_members`, lọc, sort, tạo/sửa/xóa + lịch sử, NCC, import, in mẫu 402
- [x] FormRequest (số HĐ unique 5 bảng như ERP, ngày ký, NCC tồn tại)
- [x] Resource + Controller + routes; `ExportColumnRegistry` + `CatalogHistoryService::TABLES`

### FE (`hrm-client`)
- [x] `pages/purchase/buy-debt-contract-beginnings/` index · add · `_id/index` · `_id/edit` + form dùng chung (khuôn màn anh em `pages/sale/opening-contracts`)
- [x] Menu `components/subsystem-menu/purchase.js`

### ERP (sửa lỗi cả 2 bên)
- [x] `BuyDebtContractBeginning::checkCanEdit()` dò đúng class morph — 4 truy vấn đổi `BuyDebtBeginningRequest::class` → `BuyDebtContractBeginning::class`; riêng `account_details` đổi luôn cột `invoiceable_*` → `contractable_*` (dữ liệu thật: 4.248 bút toán ghi HĐ ở `contractable_*`, `invoiceable_*` = 0)

### Verify
- [x] `php -l` + smoke API
- [x] Compile FE + grep checklist

### Kết quả verify (2026-12-02)
- `php -l` BE + ERP OK; compile FE (vue-template-compiler + babel) 5 file + menu OK; Nuxt dev build lại không thêm cảnh báo, 4 route trả 200; grep `can*=true` sạch.
- Smoke API qua HTTP kernel trong transaction (rollback, DB sạch — 0 dòng `ZZ-%`, 0 dòng cấp mã):
  - Không có mã → chỉ HĐ của mình (1 dòng), meta toàn false. Cấp mã mức 4 → 1.431 dòng, `is_big_boss`; mức 1 → 12 dòng (bộ phận), HĐ ngoài phạm vi → 404.
  - Lọc từ khoá / NCC / người tạo / khoảng ngày ký / phòng ban khớp SQL; sort ngày ký, NCC.
  - 422 đủ 3 ô cùng lúc; trùng số HĐ ở bảng HĐ mua khác (chữ thường) → 422 "Đã tồn tại"; ngày dd/mm/yyyy + KH không phải NCC → 422.
  - Tạo → số HĐ viết HOA, tự điền địa chỉ/SĐT NCC, company/department theo người tạo; sửa; lịch sử create/update.
  - HĐ đã khai công nợ → sửa/xóa 400; HĐ ERP vẫn cho xóa (chỉ có bút toán) → HRM 400.
  - Xuất Excel OK; in danh sách (mẫu 402) có số HĐ; import 207 (1 ghi / 3 lỗi đúng câu, người tạo = mã NV trong file); xóa → 404.
- Chưa mở trình duyệt.

### Fix Redmine #12408 (03/12/2026)
- [x] 1. Icon sort cột Ngày tạo ở trạng thái mặc định: FE đặt sẵn `sort_by: 'created_at' desc` -> icon mũi tên xuống như
  thể user đã bấm sort. Sửa theo khuôn màn anh em Mua hàng: `sort_by: ''` (icon trung tính), BE vẫn mặc định Ngày tạo
  giảm dần. Bộ lọc đã lưu localStorage mang đúng mặc định cũ `created_at desc` -> quy về rỗng khi khôi phục.
- [x] 2. Số hợp đồng theo chuẩn mã (chữ không dấu, số, `-`, `_`, tối đa 50). Dữ liệu: 1.090/1.432 HĐ hiện có KHÔNG khớp
  (có "/", dấu cách, ".", 11 số > 50 ký tự). User chốt: chỉ áp khi Tạo mới / Import / Sửa có ĐỔI số HĐ; Sửa giữ nguyên số
  cũ vẫn lưu được (`max:255`). FE `codeRules` (so `originalCode`), BE `codeFormatRules()` trong FormRequest (so số HĐ đang
  lưu), Import `validateImportData` thêm `CodeChars` + 50.
- [x] 3. Check phạm vi (ERP 2 phiếu / HRM > 1000): logic HRM giống ERP 1:1 (`searchByFilter` nhánh `type=all`: scope 4 thấy
  hết, 3 công ty, 2 phòng ban, 1 bộ phận theo đơn vị NGƯỜI TẠO, không mã = HĐ mình tạo). Lệch là do (a) tài khoản / mức
  quyền khác nhau giữa 2 lần thử, hoặc (b) ERP vào màn qua nút "Quay lại" / chuyển trang sau Lưu (`buyDebtBeginning.index`
  KHÔNG kèm `?type=all`) -> ERP chỉ lọc HĐ do mình tạo bất kể mức quyền. Không sửa code; cần QA báo tài khoản + URL ERP.
  Local không có tài khoản "Nguyễn Minh Hằng" để thử lại.
- [x] Verify: `php -l` 2 file · tinker FormRequest: tạo `AB/1` 422, `zz-test_99` qua, 51 ký tự 422 "Tối đa 50 ký tự";
  sửa id 1 `CR/2526/020` giữ số qua, đổi `X/Y99` 422, đổi `ZZ-OK-12408` qua · import: `AB/1` + 51 ký tự báo lỗi, mã chuẩn
  hợp lệ · compile FE 2 file. CHƯA mở trình duyệt.

### Fix Redmine #12409 (03/12/2026)
- [x] 1. Tạo thủ công không có Mã nhân viên nhưng file Import có (chép ERP: Mã NV = người tạo). User chốt: BỎ cột Mã NV
  khỏi Import, người tạo = người bấm Import. FE `importColumns` / `importRequiredFields` / `mapImportRow` bỏ `EmployeeCode`;
  BE `validateImportData` + `validateRows` + `import()` bỏ mã NV, xoá hàm `employeeIdsByCode` (hết chỗ dùng).
  Placeholder mẫu "HDM-2024/001" -> "HDM-2024-001" (dấu "/" trái rule mã #12408).
- [x] 2. Import chặn Ngày ký tương lai, Tạo/Sửa không (ERP cũng lệch). User chốt: chặn cả Tạo/Sửa — BE
  `before_or_equal:today` ("Ngày ký không được là ngày tương lai"), FE lịch khoá ngày sau hôm nay (`isFutureDate`).
  Dữ liệu hiện có 0 HĐ ngày ký tương lai.
- [x] 3. Rule số HĐ cho Import: đã làm ở #12408 (CodeChars + tối đa 50).
- [x] Verify: `php -l` 2 file · tinker: FormRequest hôm nay qua, ngày mai 422 đúng câu; validate import không còn mã NV,
  ngày mai báo lỗi; import thật trong transaction (rollback, 0 dòng ZZ-) -> created_by = người đăng nhập (13) · compile FE
  2 file. CHƯA mở trình duyệt.

### Checkpoint — 2026-12-03 16:40
Vừa hoàn thành: Fix #12408 (sort, rule số HĐ, check phạm vi) + #12409 (bỏ Mã NV import, chặn ngày ký tương lai)
Đang làm dở: —
Bước tiếp theo: user kiểm trình duyệt (tải lại file mẫu import — file cũ còn cột Mã NV thì cột đó bị bỏ qua); hỏi QA tài khoản + URL ERP cho ý 3 #12408
Blocked:
