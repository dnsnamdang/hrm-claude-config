# Lập phụ lục GIẢM + phụ lục BỔ SUNG HĐ dịch vụ SC-BD-BT trên HRM (port ERP) — @cuong61n

> User chốt "làm đúng như ERP". Nhánh gop_db — worktree riêng `worktrees/annex-api` + `worktrees/annex-client` (nhánh `annex-wr-service`, từ origin/gop_db), API :8043 / FE :3043. Chưa commit.
> Nguồn ERP: `WarrantyRepairContractAnnexController` (PL giảm), `WarrantyRepairContractAdditionAnnexController` (PL bổ sung), `app/Model/Customers/WrServiceContract.php`, views `warranty_repair_contract_annexs/`, `warranty_repair_contract_addition_annexs/`.

## Phase 1 — Phụ lục GIẢM (type 4)

### BE
- [ ] Entity con `WrServiceContractDecreaseAnnex` (cùng bảng, scope type 4): trạng thái STATUSES_ANNEX, cờ sửa/xoá/duyệt (ERP canEdit :635, canApprove :608), viewCode PL giảm, docType Trung tâm phê duyệt riêng
- [ ] Service: danh sách (ERP searchByFilter :871 nhánh all / for-approve), dữ liệu lập (ERP getForAnnex :2529 — SL còn giảm được), checkCreate (:144), lưu / sửa / xoá, duyệt (validateProductsAndCosts :1762 + updateAnnexQty :1662), không duyệt, thông báo
- [ ] Controller + FormRequest + route `customer-care/wr-service-contract-annexes`
- [ ] Trung tâm phê duyệt: Definition PL giảm "Chờ duyệt" + `approval-inbox:verify`
- [ ] Catalog: thêm platform `hrm` cho mã `customer_care.pl_giam_hop_dong_dich_vu_sc_bh.view`

### FE
- [ ] Danh sách `/customer-care/wr-service-decrease-annexes` (?type=all | for-approve)
- [ ] Lập / Sửa / Chi tiết (Duyệt, Không duyệt, In)

### Test
- [ ] Lưu thật nhiều tài khoản (u65 lập, u224 duyệt, u826 ẩn giá, u105/u658 không quyền), đối chiếu số với ERP, dọn dữ liệu test

## Phase 2 — Phụ lục BỔ SUNG (type 3)
- [ ] (đọc ERP AdditionAnnexController + HTHT rồi chia task)
