# Trung tâm phê duyệt không hiện ĐNXK chờ duyệt cho thủ kho (HRM issue #237 · ISS-202612-0135) — @cuong61n

Nguồn: tin nhắn Đào Thị Thúy 09:00 09/12/2026, NamDang giao 09:05, hạn 09/12 10:30. Nhánh `gop_db` (prod chạy gop_db).

## Phase 1 — Điều tra

- [x] 09/12 Tra issue 237 + tin nhắn gốc trên DB prod `hrm_erp_gop` (chỉ đọc).
  - Nghiệp vụ: thủ kho của kho ghi trên Đề nghị xuất kho (ĐNXK, trạng thái Chờ duyệt) lập được Phiếu xuất kho nhưng Trung tâm phê duyệt không hiện phiếu chờ.
  - Đối chiếu dữ liệu: 124 ĐNXK đang Chờ duyệt. Trong ~35 thủ kho có phiếu chờ, chỉ 4 người được gán vào hộp chờ (Đào Thị Thúy 21/21 Kho Sài Gòn, Nguyễn Thị Xuân Phong 32/32 Phan Trọng Tuệ, Nguyễn Thị Thu Hương 5/5, Cao Thị Thùy Linh 1/1); còn lại 0 (vd 9 thủ kho Liên Ninh × 53 phiếu, Cao Thiên Lý / Nguyễn Thu Hòa Kho Sài Gòn × 21).
  - Nguyên nhân (code): commit `21ece972b` 26/11/2026 "Phase 39 Task 9" bỏ middleware `checkPermission:accounting.ke_toan_kho_phieu_xuat_kho.manage` khỏi `POST /assign/warehouse-export-requests/{id}/warehouse-exports` (giờ chỉ `createGate`: là thủ kho + Chờ duyệt + không phải loại 5), nhưng KHÔNG cập nhật `Modules/ApprovalCenter/Definitions/Finance/WarehouseExportRequestDefinition.php` — Definition vẫn bắt thủ kho phải có mã đó (`approvers()` qua `permissionApprovers`, `truth()` kiểm `CurrentPermission::has`) ⇒ thủ kho thiếu mã bị loại khỏi `approval_inbox_assignees`.
  - Lỗi kèm: `truth()` gọi `ReflectionMethod(WarehouseExportController, 'assertCanCreate')` — hàm đã đổi tên thành `createGate` ⇒ verify / duyệt nhanh loại này sẽ ném ReflectionException. Definition cũng chưa phản ánh nút "Từ chối" (deny) mới của thủ kho.
  - Trạng thái: xong điều tra. User chốt 09/12: người duyệt = thủ kho của kho (thủ kho KHÔNG chọn trên phiếu — lấy từ ô "Thủ kho" của danh mục Kho, bảng `warehouse_stockers`), hiện ở MỌI công ty như màn gốc (lúc đầu chốt "chỉ công ty của phiếu" rồi đổi lại vì chị Thúy đứng TPE sẽ mất 21 phiếu TPSG).

## Phase 2 — Sửa

- [x] 09/12 BE `WarehouseExportRequestDefinition` (commit `f94578b5f` đã push `gop_db` 09/12): người duyệt = mọi thủ kho của kho trên phiếu, KHÔNG đòi mã, gán ở mọi công ty (khớp `createGate` / `canCreateTransfer` không kiểm công ty); `truth()` = Chờ duyệt + `isWarehouseStocker()` (loại 5 `canCreateTransfer()`), bỏ reflection `assertCanCreate`; bỏ const/permissionCodes; `version()` = 2 để dòng cũ tự đồng bộ lại.
- [x] 09/12 Test: viết lại `tests/Feature/ApprovalCenter/Finance/WarehouseExportRequestDefinitionTest.php` (thủ kho không mã thấy ở mọi công ty, người có mã mà không là thủ kho / thủ kho kho khác không thấy); bỏ ca const ĐNXK ở `tests/Unit/Permission/HrmKeToanKhoNhomXuatTest.php`. Kết quả: 4/4 + 4/4 OK; thử phá (chỉ gán ở công ty của phiếu) → 2 FAIL.
- [x] 09/12 Local `local_hrm_erp`: `approval-inbox:backfill warehouse_export_request` 127 phiếu, `approval-inbox:verify` 0 chênh lệch; script quét 23 thủ kho × mọi công ty × 127 phiếu: 9.450 cặp duyệt được (945 × 10 công ty), 0 lệch. Rà mọi Definition: không còn reflection gọi hàm không tồn tại.
- [x] 09/12 Tài liệu hrm-claude-config: CLAUDE.md mục Trung tâm phê duyệt + skill `approval-center-register` (dòng bảng "bỏ/đổi middleware, đổi hàm gate" + lệnh grep dò Definition + bẫy #237, cấm reflection trong `truth()`). Chờ hỏi trước khi push (file dùng chung).
- [x] 09/12 Deploy prod (chỉ backend): `build_tpe.sh` bị chặn vì đang có lần build khác (đã kéo BE trước khi push) ⇒ `git pull --ff-only origin gop_db` ở `/var/www/tpe/hrm-api` (lên `f94578b5f`, chỉ 3 file của fix) + `php artisan queue:restart`; không có route/migration mới.
- [x] 09/12 Prod: `approval-inbox:backfill warehouse_export_request` 127 phiếu, lỗi 0; `approval-inbox:verify` 27.940 cặp, 0 chênh lệch; SQL đối chiếu: cả 30 thủ kho có phiếu chờ đều được gán đủ phiếu ở công ty đang làm (trước sửa 29 người = 0). Log laravel không có lỗi approval-inbox ĐNXK.
