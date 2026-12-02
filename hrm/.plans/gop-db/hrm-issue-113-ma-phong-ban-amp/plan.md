# Mã dự án TKT lệch "EG_R&AMP;D" (HRM issue #113, ISS-202612-0011) — @cuong61n

Nguồn: issue 113 trên hrm.eteksofts.com (tạo 01/12 từ tin nhắn Nguyễn Thị Lệ, giao Đoàn Thị Lan Vy, trạng thái Đã giao).
Hiện tượng: cùng NV Nguyễn Mạnh Linh tạo 3 dự án TKT, mã DA001/DA002 = `EG_R&D…`, DA003 = `EG_R&AMP;D…`.

## Điều tra (02/12/2026 — chỉ đọc prod)
- [x] 02/12 Mã dự án TKT = mã phòng ban + mã ứng dụng + năm + DAnnn (`ProspectiveProject::generateProspectiveProjectCode`) — code HRM không đổi ký tự
- [x] 02/12 Gốc: `departments` id 136 (EG, "Phòng Giải pháp công nghệ và phát triển sản phẩm") đang lưu mã `EG_R&AMP;D`, updated_at 04/11/2026 14:42 ⇒ mọi chứng từ sinh mã theo phòng sau ngày đó đều lệch
- [x] 02/12 Chỗ sinh lỗi (ERP TanPhatDev, màn Danh mục phòng ban): `DepartmentsController::searchData` dùng yajra datatables, config `escape => '*'`, cột `code` không nằm trong rawColumns ⇒ trả `EG_R&amp;D`; nút Sửa lấy nguyên dữ liệu dòng (`table.row().data()`) đổ vào form ⇒ bấm Lưu ghi `&amp;` vào DB. Chữ viết hoa "AMP" chưa lần ra nguồn (log nginx prod chỉ còn từ 18/11, không có lịch sử sửa phòng ban)
- [x] 02/12 Quét mọi cột *code* trên prod chứa `R&AMP;D`: 4 dòng — departments 136, prospective_projects 649 (`EG_R&AMP;D.UD.0005.2026.DA003`), firm_quotations 63431 (`BGDA_EG_EG_R&AMP;D_26_0001`), firm_contracts 31050 (`HĐDA_EG_EG_R&AMP;D_26_0001_0726/TPE-EG/PO3200374723`). Phòng 100 `SG_XNSX&LR`, 135 `EG_MKT&TT` đúng

## Sửa (02/12/2026, user "oke sửa cho tôi")
- [x] 02/12 Sửa dữ liệu PROD (backup `~/backup_issue113_20261202_104047.json` trên hrm-prod): phòng 136 `EG_R&D`; dự án TKT 649 `EG_R&D.UD.0005.2026.DA003`; báo giá 63431 `BGDA_EG_EG_R&D_26_0001`; hợp đồng 31050 `HĐDA_EG_EG_R&D_26_0001_0726/TPE-EG/PO3200374723` (kiểm không trùng mã trước khi đổi)
- [x] 02/12 Sửa code ERP (TanPhatDev nhánh gop_db, CHƯA commit): `resources/views/common/departments/index.blade.php` nút Sửa copy dữ liệu dòng + giải mã HTML các cột chuỗi (trừ name/action/regulations là rawColumns) trước khi đổ vào form
- [x] 02/12 Test ERP local :8001 (DB chung local_hrm_erp với stack HRM 3002/8003), phòng 135 `MKT&TT`: danh sách trả `MKT&amp;TT` (tái hiện) → bấm Sửa ô hiện `MKT&TT` → Lưu → DB giữ `MKT&TT`. Đối chứng hành vi cũ (đổ nguyên dữ liệu dòng) → DB thành `MKT&AMP;TT` y như prod ⇒ đúng nguyên nhân (bước viết hoa nằm ở luồng lưu ERP). Đã trả dữ liệu local. API HRM `human/departments/{id}` trả mã gốc ⇒ màn phòng ban HRM không dính
- [x] 02/12 Commit `886a3adda6` push ERP gop_db + deploy ERP prod (git pull --ff-only trên erp-prod, chỉ đổi đúng 1 file blade)
- [ ] Cập nhật issue #113 trên HRM
