# TPHP.PKT0726.00029 (bill_adjust_dept 12463) — dòng Thu Hương hạch toán sang TPE (04/12/2026)

## Hiện trạng (prod, chỉ SELECT)
- PKT 30/06 "HT giảm thưởng thực hiện HĐ" HĐ 20581 (HĐ_TPHP_HP_HCNS_26_0038_GMPD): Nợ 3351 / Có 6411 — Thu Hương (157) 105.000, Khánh Ly (332) 245.000.
- Dòng 968071 (Hương) employee_company_id=1, employee_department_id=52 (TPE / KD vật tư bôi trơn). Nguyên nhân: `AccountDetail` boot (dòng 148-166) lấy phòng NV theo ImplementEmployee của HĐ; Hương không phải NV thực hiện HĐ 20581 → fallback hồ sơ NS (cty 1, phòng 52). Các bút toán trước của Hương trên HĐ này (PXH-28904, QTHD.01276, KCCPPT.00013) đều 2/72.
- Sổ chi tiết công nợ NV ở CN HP lọc `employee_company_id = cty đang làm việc` → không thấy.
- TPE.KCCPPT2026.00056 (closing_entries 163, 31/07) đã kết chuyển: 1023884 Có 3351 105.000 + 1024754 Nợ 33481 105.000 (Hương, cty 1); closing_entry_details 608 (work 12) debt_money 39.525.908 = 39.630.908 − 105.000.
- Phía HP: Khánh Ly đã được kế toán HP (emp 333) kết chuyển 30/06 bằng TPHP.KCCPPT2026.00020 (03/12) + đảo kỳ 09 bằng .00021; Hương chưa có.

- TPHP.PKT0726.00041 (20/07, Nợ 33481 / Có 6428 105.000 Hương) cũng rơi TPE (984236); tương ứng PKT0726.00040 của Khánh Ly ở HP. Kế toán chủ ý ghi 2 phiếu (3351 và 33481) cho cả 2 người.

## Sửa (user duyệt 05/12 "chuyển cả 00041 về HP")
- [x] 968071 (00029) + 984236 (00041): employee_company_id 1→2, employee_department_id 52→72.
- [x] Xoá 1023884 + 1024754 khỏi TPE.KCCPPT2026.00056; closing_entry_details 608 debt_money 39.525.908 → 39.630.908. KCCPPT56 vẫn cân Nợ = Có 214.722.027.
- 1 transaction PDO có guard giá trị cũ, đọc lại khớp. Backup scratchpad `backup_pkt12463_account_details.tsv`, `backup_pkt12463_closing_entry_details.tsv`.
- [ ] Kế toán HP lập phiếu kết chuyển CPPT ngày 30/06 (như KCCPPT.00020 của Khánh Ly) → Có 3351 / Nợ 33481 105.000 Hương tại HP.
## Code: thêm ô "Phòng ban NV" trên dòng chi tiết phiếu kế toán (user chọn 05/12 "cho chọn thêm phòng ban nv")
Để trống = như cũ (AccountDetail boot: NV thực hiện HĐ → hồ sơ NS). Chọn phòng → truyền `employee_department_id` khi hạch toán, công ty NV = công ty của phòng. Không sửa AccountDetail (hàm dùng chung).
- [x] Migration `2026_12_05_090000_add_employee_department_id_to_bill_adjust_dept_details` (nullable, idempotent) — đã chạy local erp_hrm_check.
- [x] BillAdjustDeptDetail fillable + relation `employee_department`; `syncDetails` lưu (chỉ dòng NV); `getDataForEdit` eager load.
- [x] `validateDetails`: phòng phải thuộc công ty lập phiếu (`Department::isOfCompany`).
- [x] `saveAccountsDetail`: truyền `employee_department_id` + `employee_company_id` (công ty của phòng — vì boot AccountDetail ưu tiên công ty phòng thực hiện HĐ nếu NV có trong HĐ).
- [x] FE form: cột "Phòng ban NV" sau "Tên khách" (select phòng công ty phiếu, "Tự động" = để trống, chỉ hiện dòng NV; đổi đối tượng → reset); submit_data.
- [x] FE show: cột "Phòng ban NV".
- [x] Test local (tinker, rollback): phiếu 12463 để trống → Hương 1/52 (như cũ); chọn 72 → 2/72; validate phòng 52 → chặn "không thuộc công ty lập phiếu"; render edit/show OK (4 phòng HP, có 72).
- [ ] Chưa bấm thử UI: tài khoản test local namdangit không đăng nhập được ERP.
- [x] 05/12 push: develop_02 `2ab3e1e601`, gop_db `2952467ada` (cherry-pick qua worktree tạm, đã xoá).
- [ ] Deploy + `php artisan migrate` (user).

### Checkpoint — 2026-12-05 (wrap up tự động)
Vừa hoàn thành: sửa data prod (dòng 968071/984236 → HP/72, bỏ cặp dòng khỏi TPE.KCCPPT2026.00056, backup scratchpad); code ô "Phòng ban NV" trên dòng chi tiết phiếu kế toán ✓push develop_02 `2ab3e1e601` + gop_db `2952467ada`.
Đang dở: chưa bấm thử UI (không đăng nhập được ERP local).
Bước tiếp theo: deploy + `php artisan migrate` (cột `bill_adjust_dept_details.employee_department_id`); kế toán HP lập phiếu kết chuyển CPPT 30/06 cho Thu Hương (Có 3351 / Nợ 33481 105.000); báo kế toán chọn phòng cho NV làm 2 công ty.
