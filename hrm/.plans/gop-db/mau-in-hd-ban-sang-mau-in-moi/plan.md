# Plan — Chuyển mẫu in HĐ bán sang "Quản lý mẫu in (mới)"

Nhánh: `feat/mau-in-hd-ban-sang-mau-in-moi` (tách từ `gop_db`, chỉ hrm-api; hrm-client không đổi). Thiết kế: [design.md](design.md).

## Việc đã làm (11/12/2026, @junfoke)

- [x] 4 biến người ký / người duyệt + chức vụ cho HĐ bán và HĐ dịch vụ (đã chép sang worktree `gop_db` để user đẩy trước; migration `2026_12_11_000001`)
- [x] `PrintTemplate` (Administration): thêm loại 14/15/16 + map loại con HĐ bán → loại
- [x] Helper `Modules/Assign/Support/SaleContractTemplates` — mọi chỗ đọc mẫu HĐ bán đi qua đây (danh sách, lời văn, nhãn, rule kiểm hợp lệ)
- [x] Sửa HĐ bán / HĐ nguyên tắc / phụ lục / biên bản giao nhận / lịch sử / resource sang helper
- [x] Panel biến màn (mới): loại 1/14/15/16/17 dùng bộ biến HĐ bán HRM; loại 12 giữ nguyên bộ ERP
- [x] Màn HC-NS bỏ loại 7 (danh sách, form, request), bỏ mẫu xem trước loại 107
- [x] Migration `2026_12_11_000002` chuyển dữ liệu (có bảng sao lưu `bk_hrm_print_templates_hd_ban`, có `down`)
- [x] Test: `SaleContractTemplatesMoveTest` (6) + sửa test cũ; 8 bộ test màn mẫu in qua
- [x] Kiểm giao diện: màn (mới) hiện loại 14/15/16, form sửa PLG đúng lời văn + panel biến; màn HC-NS không còn loại HĐ bán

- [x] Kiểm ảnh hưởng (11/12): rà code HRM + ERP đọc 2 bảng mẫu in, user chạy 4 SQL trên prod ⇒ HĐNT/PLBS HĐNT mặc định không đổi, 0 HĐ trỏ sai; BBBG-03A khác ERP ⇒ tách biên bản HĐ bán sang loại 17 (YCXH giữ nguyên 8 mẫu loại 12)

- [x] Test toàn bộ (12/12): nhánh feature + worktree gop_db fast-forward lên origin/gop_db `e930d4573`; sửa `nguoiDaDuyet` (HĐ dịch vụ) vì #341 xoá `WrServiceContract::NO_QR_STATUSES` (cả 2 nơi). Chạy từng file Assign/CustomerCare/Human/Sale/tests: 51 file lỗi đều lỗi y hệt trên gop_db gốc (dữ liệu local thiếu), 0 lỗi do thay đổi này. Migration down/up 2 chiều OK. UI: màn mẫu in mới (loại 17), tạo HĐ bán, popup biên bản YCXH (8 mẫu), in HĐ dịch vụ, form Quyết định, màn HC-NS

## Checkpoint deploy

1. `php artisan migrate` (chạy 2 migration `2026_12_11_000001`, `2026_12_11_000002`)
2. Sau migrate: lọc màn (mới) theo mã `%_HRM` → so với bản ERP cùng tên, xoá bản thừa (~11 cặp trên prod)
3. Ổn định vài tuần thì drop `bk_hrm_print_templates_hd_ban`

### Checkpoint — 2026-12-11 14:55
Vừa hoàn thành: code BE + migration + test + kiểm giao diện màn (mới) và màn HC-NS
Đang làm dở: không
Bước tiếp theo: user đẩy 4 biến lên `gop_db` → merge `gop_db` vào nhánh feature → user review rồi đẩy
Blocked:

## Còn treo

- 11/12: đã chạy 34 migration local còn thiếu ⇒ toàn bộ test HĐ nguyên tắc, LayoutFlag, AnnexPrint, ContractPrint* đều qua
- `PrincipleOrderExportTest` hỏng 2/13 (YCXH: `show()` đổi chữ ký, câu báo "Vượt số lượng còn.") — không liên quan mẫu in
