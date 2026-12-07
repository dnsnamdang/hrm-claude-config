# BOM: Excel tải về sai thứ tự so với màn xem chi tiết (HRM issue ISS-202612-0027 / #129) — @cuong61n

Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=129 — Nguyễn Thị Lệ báo 08:53 03/12, kèm 2 ảnh (prnt.sc): bản in BOM-2026-00033 (thứ tự đúng) và file Excel tải về (thứ tự đảo).

## Phase 1 — Điều tra

- [x] 07/12 Đọc issue trên DB prod `hrm_erp_gop` (issues id 129, không có bình luận), tải 2 ảnh. File lỗi là file "Xuất Excel" kiểu khuôn import của BOM (`BomListController::export` → `BomListExport::withFlatFormat` → blade `exports/bom_list_import_format.blade.php`).
- [x] 07/12 Nguyên nhân: blade duyệt `$bomList->groups->sortBy('sort_order')` PHẲNG, mà `bom_list_groups.sort_order` là thứ tự TRONG CÙNG CHA (mỗi nhóm cấp 2 đều bắt đầu từ 0) → mọi nhóm có sort_order 0 của các cha khác nhau dồn lên đầu. Màn xem (`BomBuilderTableCard::renderGroups`) và bản in (`BomPrintPreview::groupedData`) duyệt theo CÂY: Cấp 1 → hàng của nó → các nhóm Cấp 2. BOM-2026-00033 (id 33): 30 nhóm cấp 1 + 58 nhóm cấp 2, 171 hàng.

## Phase 2 — Sửa (hrm-api, nhánh `fix/issue-129-bom-export-order` từ origin/gop_db `ab91167ed`, worktree `worktrees/issue129-api`)

- [x] 07/12 `resources/views/exports/bom_list_import_format.blade.php`: đổi vòng nhóm sang duyệt cây (Cấp 1 theo sort_order, id → hàng của Cấp 1 → nhóm Cấp 2 theo sort_order, id); hàng không nhóm vẫn đứng đầu như cũ; nhóm con mồ côi xuất cuối để không mất hàng khi nạp lại.
- [x] 07/12 Kiểm: dựng blade cũ + mới bằng Laravel local với dữ liệu thật BOM 33 lấy từ prod (chỉ đọc) — blade mới khớp 171/171 dòng với thứ tự cây của màn xem; blade cũ lệch từ dòng 14 (HHB003271 thay vì HHB003261), tái hiện đúng lỗi. Chưa test bấm nút Xuất Excel trên giao diện.
- [x] 07/12 User yêu cầu sửa luôn file Excel Báo giá + test kỹ + deploy prod. Mở rộng:
  - `app/ExcelExport/BomListExport.php`: thêm `groupTree()` (xếp nhóm theo cây, nhãn I / I.1, hoà sort_order theo id, nhóm con mồ côi xếp cuối) + `romanNumber()` (hết giới hạn XX — trước ra "21", "22"…). Dùng chung cho: blade khuôn import BOM, blade báo cáo `exports/bom_list.blade.php` (xuất Excel báo giá), `orderedProductRows()` (chèn ảnh) và `orderedProducts` của templateMode (mở khoá ô) để số dòng luôn khớp blade.
  - `QuotationController::exportExcel`: nhóm ảo truyền thêm `parent_id` (trước bỏ mất → nhóm cấp 2 bị đánh La Mã như cấp 1, xếp xen kẽ).
  - `QuotationExcelExport` (Xuất dữ liệu báo giá theo file mẫu) đã duyệt cây từ trước — không sửa.
- [x] 07/12 Test local (class thật chạy trong Laravel, dữ liệu prod chỉ đọc, so code cũ origin/gop_db vs mới, đọc lại file .xlsx): BOM-2026-00033 khớp 171/171 (cũ lệch từ dòng 14); BG-2026-00111 (23 nhóm, 21 nhóm cấp 2, 271 hàng/72 con) khớp 294/294 dòng + nhãn I/I.1…II.8 (cũ ra I..XXIII xen kẽ); BOM/báo giá chỉ có nhóm cấp 1 → file cũ = mới (chỉ khác nhãn >20: "21" → "XXI"); dòng chèn ảnh khớp ô thực tế 271/271; ô mở khoá templateMode không đổi so với cũ; 9 ca biên groupTree (rỗng, thiếu parent_id, hoà sort, sort âm, cha mồ côi, parent_id chuỗi, mảng thường, 25 nhóm) đúng.
- [x] 07/12 Commit `3255225db` + push hrm-api origin/gop_db (đã xoá worktree + nhánh tạm).
- [x] 07/12 Deploy PROD bằng `~/build_tpe.sh` (BE pull 1 commit, route:cache, queue:restart; FE không đổi nên không build). Kiểm trên PROD bằng hàm xuất thật với DB `hrm_erp_gop`: BOM-2026-00033 khớp 171/171, BG-2026-00111 (gọi `QuotationController::exportExcel` thật) khớp 294/294 + nhãn đúng. Lỗi `array_search` 14:33 trong laravel.log là do script test truyền `fields` dạng chuỗi (user 45), không phải người dùng.
- [x] 07/12 User yêu cầu sửa tiếp: Excel báo giá bỏ mất hàng KHÔNG thuộc nhóm khi báo giá có nhóm. Thêm `BomListExport::reportGroupNodes()` (groupTree + khối "Không nhóm" đứng ĐẦU, không số La Mã — như `quotations/_id/index.vue::groupedRows`) + `parentsOfNode()`; dùng chung cho blade `exports/bom_list.blade.php`, `orderedProductRows()` (chèn ảnh), templateMode.
- [x] 07/12 Test local (dữ liệu BG-2026-00111 bỏ nhóm của 3 hàng cha, 1 hàng có 2 con): code cũ thiếu 7/271 hàng; code mới đủ 271/271, khối "Không nhóm" đầu file, STT 1 / 1.1 / 1.2… khớp màn xem; chèn ảnh lệch 0; báo giá không có hàng không nhóm → file giống hệt bản 3255225db (3 kiểu xuất).
- [x] 07/12 Commit `4139027d4` + push hrm-api origin/gop_db; deploy PROD bằng `~/build_tpe.sh` (BE fast-forward 3255225db..4139027d4, FE không đổi). Kiểm PROD bằng `QuotationController::exportExcel` thật: BG-2026-00111 giống hệt lần kiểm trước (303 dòng); báo giá 591 (không nhóm) xuất bình thường. Prod hiện chưa có báo giá nào vừa có nhóm vừa có hàng không nhóm nên ca này chỉ kiểm được bằng dữ liệu dựng ở local.
- [ ] Báo lại issue #129 trên HRM cho người báo kiểm lại.
- Còn tồn (có sẵn từ trước, không caller nào bật): templateMode mở khoá nhầm dòng tiêu đề "Dịch vụ bổ sung".
