# Issue #174 (ISS-202612-0072) — Chức vụ Hội đồng kiểm kê lấy theo hồ sơ nhân sự @khoipv

> Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=174 (Đào Thị Thúy, 05/12/2026, hạn 08/12)
> "Chức vụ hiển thị trên kế hoạch kiểm kê, phiếu kiểm kê phải hiển thị theo hồ sơ nhân sự. Bug: đang hiển thị theo vai trò phân quyền."

## Nguyên nhân
Ô "Chức vụ" của Hội đồng kiểm kê lấy danh sách từ VAI TRÒ phân quyền (`employee_has_roles` → `roles`)
ở `PositionInventoryTreeService::rolesOfEmployees()` (HRM) / `employee.roles` (ERP), lưu `role_id` + `role_name`.
Hồ sơ nhân sự: chức vụ = `employee_infos.employee_work_position_id` → `working_positions`
(+ kiêm nhiệm `employee_concurrently_department_has_positions.working_position_id`).

## User chốt (07/12)
- Giữ ô chọn; danh sách = chức vụ chính + kiêm nhiệm trong hồ sơ; chọn NV tự điền chức vụ chính.
- Cột `role_id` (bảng chung ERP) từ nay lưu id `working_positions`, `role_name` = tên chức vụ. Sửa cả ERP.
- Dữ liệu cũ không sửa (không sửa dữ liệu nghiệp vụ): phiếu cũ vẫn hiện `role_name` đã chụp lúc lưu.

## Task
- [x] BE HRM: `PositionInventoryTreeService::rolesOfEmployees()` đọc chức vụ hồ sơ (chính đầu tiên + kiêm nhiệm) — chung cho 4 màn kiểm kê (KH/Phiếu theo vị trí, KH/Phiếu theo hàng hoá); thêm `positionNames()` + `memberRoleId()`
- [x] BE HRM: 3 chỗ ghi hội đồng (`syncMembers`, `SelfInventoryWriteService`, `SelfInventoryRequestWriteService`) lấy `role_name` từ `working_positions`
- [x] BE HRM: 3 FormRequest `members.*.role_id` → `exists:working_positions,id` (PositionInventoryResultStoreRequest kế thừa)
- [x] BE HRM: 3 hàm `membersOf` bỏ ánh xạ +100000; id đã lưu khớp (id + tên) chức vụ hồ sơ thì giữ, không thì chọn sẵn chức vụ chính (form Sửa). Chi tiết / in vẫn hiện `role_name` đã chụp
- [x] ERP (nhánh gop_db, chưa commit): `Employee::getForSelectWithWorkPositions()` + `workPositionsOf()` (không đụng `getForSelect()` dùng chung); 3 class JS thành viên `get roles()` đọc `positions`; 3 `syncMembers` lấy tên từ `working_positions`; validate 2 controller → `exists:working_positions,id`
- [x] Verify: php -l sạch; tinker HRM `rolesOfEmployees` NV 13/34/36/100 ra đúng chức vụ hồ sơ, dòng cũ (vai trò "Kế toán bán hàng") → chọn sẵn chức vụ chính, validator chặn id vai trò cũ; `formOptions` 554 NV (543 có chức vụ). Tinker ERP ra cùng kết quả
- [ ] Chưa mở trình duyệt (HRM + ERP). Không sửa FE HRM (khoá `roles`/`role_id` giữ nguyên)

### Bug 07/12 — Lưu phiếu kiểm kê trên dev nổ SQLSTATE[23000] 1452 `position_inventory_members_role_id_foreign`
Nguyên nhân: 4 bảng hội đồng (`position_inventory_members`, `self_inventory_members`, `self_inventory_request_members`, `inventory_members`) có FK `role_id → roles` (migration ERP 2020) — #174 đổi `role_id` sang id `working_positions` nhưng chưa gỡ FK. DB local import không có FK nên không lộ.
- [x] Migration `2026_12_07_000001_drop_role_fk_from_inventory_member_tables` — gỡ mọi FK của cột `role_id` trỏ `roles` ở 4 bảng (dò tên constraint qua information_schema). Không thêm FK sang `working_positions` (dữ liệu cũ còn id vai trò). down() không tạo lại FK (dữ liệu mới là id chức vụ sẽ làm nổ)
- [x] Push hrm-api: `gop_db` 66b0d92a0, cherry-pick `develop` 96b1ff915 (07/12)
- [x] Check phản hồi Issue #178 (ISS-202612-0076, task của lỗi FK này): 11:27 bị Từ chối, comment "Thông báo rõ ràng hàng nào, phiếu nào" + ảnh toast "Còn phiếu xuất nhập dở dang…". Lỗi FK đã qua (lưu tới bước chặn). Toast chung là của tính năng chặn phiếu dở dang (nguyentrancu97, api f56438e8f / client a80a79abc): popup bảng phiếu (Số phiếu, Loại, Hàng hóa, Người tạo, Trạng thái) đã có trong code; FE dev build 11:45 (sau lúc test 11:26) mới có popup → cần user test lại. Không sửa code
- [x] Issue #178 — "Thông báo rõ ràng hàng nào, phiếu nào" (verify: php -l, tinker message() với 2 PNK thật + 7 dòng giả, FE compile 5 file; chưa mở trình duyệt, chưa commit; ERP chưa sửa): BE `PendingWarehouseDocumentService::message($rows)` ghi số phiếu (loại – trạng thái) + mã hàng (tối đa 5 phiếu, còn lại "… và N phiếu khác"), 4 controller dùng thay `MESSAGE`; FE modal thêm `openBlocked(error)` toast câu BE + mở popup, 4 form gọi hàm này
- [x] #178 chỉnh theo user (07/12): toast liệt kê cả mã hàng "không hợp lý" → toast NGẮN "Còn N phiếu xuất nhập dở dang: PNK-…, PNK-… (tối đa 3, … và N phiếu khác). Xem chi tiết hàng hóa trong bảng."; popup giữ câu chung + bảng (mã hàng). Đã chụp ảnh local (gọi openBlocked với dữ liệu thật 2 PNK, không ghi dữ liệu)
- [x] #178 test trình duyệt thật (local, user yêu cầu): Kế hoạch KK vị trí, kho Liên Ninh, vị trí LN-N1-D3-K2-T2-R4 → Lưu và gửi → POST 422, toast "Còn 1 phiếu xuất nhập dở dang: PNK-06288. Xem chi tiết hàng hóa trong bảng." + popup bảng; không tạo bản ghi (count position_inventories mới = 0)
- [x] Push #178 (07/12): hrm-api gop_db ab91167ed / develop b10555343; hrm-client gop_db 6fa5bfb07 / develop 2cb0f8f17. ERP chưa sửa
- [ ] Chạy `php artisan migrate` trên dev (DB `hrm_erp_test`) rồi lưu lại phiếu

### Checkpoint — 2026-12-07
Vừa hoàn thành: sửa BE HRM + ERP cho chức vụ Hội đồng kiểm kê theo hồ sơ nhân sự
Đang làm dở: —
Bước tiếp theo: user mở form Thêm/Sửa 4 màn kiểm kê kiểm ô Chức vụ; commit khi được yêu cầu
Blocked:
