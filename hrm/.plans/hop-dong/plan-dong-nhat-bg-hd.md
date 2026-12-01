# Đồng nhất Báo giá ↔ Hợp đồng — Implementation Plan (user "làm" 25/11: cả 3 đợt, lần lượt)

Spec (quyết định user): `ra-soat-dong-nhat-bao-gia-hd.md` mục "25/11 câu 1…7" + "Phạm vi code đề xuất".
Bằng chứng file:dòng từng mục: `ra-soat-B-2511.md` (B*), `ra-soat-CD-2511.md` (C*, D*). Ký hiệu: QE/QV/QL = quotations `_id/edit.vue` / `_id/index.vue` / `index.vue`;
CE/CV/CL = contracts tương ứng; QC = `components/assign/quotation` hoặc `components/quotation` (grep tên file).

Worktree: `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-dong-nhat-bg-hd/{hrm-api,hrm-client}`, nhánh `gop_db-dong-nhat-bg-hd`
(từ origin/gop_db-xuat-hang-cha-con api e68e8882a · client 9acfa0381).

## Global Constraints
- KHÔNG migration, KHÔNG chạy gì vào DB (ngoài test PHPUnit trên rehearsal như mọi task trước). Cần migration ⇒ dừng, báo.
- KHÔNG git commit / stash / checkout. Không đọc vendor/ node_modules/. Không tự bật server, không kill tiến trình.
- Quy ước FE HRM/CLAUDE.md + skill button-convention, modal-popup, form-validate: V2Base*, popup `V2BaseModal`, xác nhận `$confirm`,
  chính tả "Xóa/Hủy", nút luôn khai `size`, Sửa = `ri-edit-line`, nút ẩn không disable, số `toLocaleString('en-US')`, không `.text-muted`.
- Không đổi hành vi nghiệp vụ ngoài mục được giao. Không đổi tên khoá API (D1 giữ).
- Env test BE: `export DB_DATABASE=hrm_erp_rbac_rehearsal DB_DATABASE_SECOND=hrm_erp_rbac_rehearsal DB_DATABASE_TPE=hrm_erp_rbac_rehearsal`.
- FE kiểm tĩnh: vue-template-compiler/babel parse + eslint (Node 20 `PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH"`). Playwright do controller chạy.

## Đợt 1 — HĐ theo Báo giá (màn HĐ)

### Task 1: HĐ — mục C nhỏ + HĐ trái quy tắc
CE/CV/CL + component HĐ:
- C1 tiêu đề màn Sửa: "Sửa hợp đồng: <mã> (<tên trạng thái>)"; Lập giữ "Lập hợp đồng".
- C3 khối Bên B: tách "Người liên hệ" và "SĐT liên hệ" thành 2 ô (như QE:231-299 / QV:145-157); nhãn "Email liên hệ" → "Email khách hàng". Cả CE và CV.
- C4 Bên B thêm ô "Địa chỉ" (`customer_address`, đã có trong state/payload CE:1036, 2386) — CE (sửa được như BG QE:225) và CV (chỉ đọc). Bố cục mỗi hàng đủ 12 cột.
- C5 nhãn Nhóm ngành ghi "(theo Dự án TKT)" như QV:129 / QE:200.
- C11 đang tải: chữ "Đang tải..." như QV:4; hộp cảnh báo dùng `alert alert-*` như QV:8 / QE:7 thay `note-callout` (CV:15-61, CE tương ứng).
- C12 danh sách HĐ `per_page` 20 (CL:361).
- C15 nhãn menu "In" → "In hợp đồng" (CL:869); CV:1645 và CV:1738 `msgBoxConfirm` → `$confirm`.
- C8 icon Thanh lý thống nhất `ri-file-shred-line` (CV ~777 đang `ri-file-shield-2-line`).
- C9 "Xoá/Huỷ" → "Xóa/Hủy" toàn bộ chữ hiển thị trong màn/compo HĐ (CV:718, 832, 1647-1648, 1741…; grep).
- C20 3 `b-modal` → `V2BaseModal`: CV:815, `ContractExportRequestModal.vue`, `ContractQuotationSearchModal.vue` (giữ nguyên hành vi, theo skill modal-popup).

### Task 2: HĐ — bảng hàng hoá theo BG (B7, B8, B12, B13, B14, B17, B23)
CE + CV (bảng hàng hoá; khuôn QE/QV):
- B7 cột "Đơn giá sau GG" (QE:628, QV:311).
- B8 dòng nhóm: số La Mã `romanLabel` (I, I.1), tổng nhóm Thành tiền / Sau VAT, nút thu gọn nhóm (QE:718-730, groupTotals QE:2235, QV:1443-1447).
- B12 nút Ẩn con/Hiện con cho hàng cha ERP + `visibleChildren` (QE:812-816, 4054; QV:1850). Cột `hrm_contract_product_prices.show_children` ĐÃ có (default 1)
  nhưng BE chưa dùng — USER CHO PHÉP (25/11 câu 8) sửa hrm-api, KHÔNG migration: (a) lập HĐ từ BG chép `show_children` của dòng BG
  (`quotation_product_prices.show_children`) sang dòng HĐ (ContractService ~:346 tạo ContractProductPrice); (b) Sửa HĐ nhận + lưu `show_children`
  (Store/UpdateRequest `products.*.show_children nullable|in:0,1`, nơi cập nhật dòng ~:686); (c) `DetailContractResource` trả `show_children`
  (int, mặc định 1); (d) bản in HĐ (ContractPrintService) ẩn con khi cha có `erp_product_id` + show_children=0 nếu bản in BG làm vậy (kiểm
  khuôn BG/BomListExport:447 trước); (e) test PHPUnit (lập chép đúng · sửa lưu · resource trả). Nút chỉ hiện ở dòng cha có `erp_product_id` + có con.
- B13 mã hàng có link ERP `erpProductUrl` (KHÔNG cảnh báo đổi giá) (QE:768-785, QV:339-350).
- B14 badge `DV` theo `product_type===2` cho dòng hàng (QE:787-790); không ghi chú nội bộ, không ảnh.
- B17 `QuotationVatSummary` (tổng hợp VAT) như QE/QV.
- B23 `V2BaseTableScroll` max-height 500px; tfoot TỔNG luôn hiện; "(n dòng)" như QE:1083/1213.

## Đợt 2 — HĐ chờ duyệt + nhóm D

### Task 3: BE HĐ chờ duyệt + D2/D3
- `GET assign/contracts/pending-approval` (+ `/export`) theo khuôn `QuotationController::pendingApproval/pendingApprovalExport` + `QuotationService::getPendingApproval`.
  Scope truy vấn tương đương `ContractService::canActOnApprovalStep` (TP: quyền PERM_APPROVE_TP + department_id ∈ listManageDepartmentIds; Pháp chế:
  quyền + công ty đang chọn; BGĐ: quyền + công ty + bgd_approver_id = auth id) cho từng `approvalStep()` — đọc Contract::approvalStep để dịch ra điều kiện cột.
  Không N+1. Test: 3 bước có quyền thấy đúng, không quyền/không đúng phòng/không đúng BGĐ không thấy; khớp `is_can_approve` từng dòng.
- D2 nhãn ContractHistoryService theo BG ("GG (%)", "Phân bổ GG", "Phân bổ GG vận chuyển" nếu có); `actor_id`: so dữ liệu rehearsal `currentEmployeeId()` vs `auth()->id()` — chỉ báo, không sửa.
- D3 `DetailQuotationResource` đọc `price_types` (như `DetailContractResource::resolvePriceTypeName`) thay hằng.
- D4 CHỈ khảo sát: HĐ lập từ BG có mất `discount_input_mode` không (lần tới gốc, dữ liệu) — ghi report, KHÔNG sửa.

### Task 4: FE HĐ chờ duyệt
Trang `pages/assign/contracts/pending-approval/index.vue` theo khuôn `pages/assign/quotations/pending-approval/index.vue` (bộ cột/lọc theo danh sách HĐ CL),
link menu "Danh sách HĐ chờ duyệt" (`components/subsystem-menu/sale-hub.js:357`, và `menu-sidebar.js` nếu BG có ở đó), mở chi tiết `?from=pending-approval`.

## Đợt 3 — BG theo quy tắc + lịch sử

### Task 5: BG nhóm nhỏ + C13 + C19
- C7 QE:1554 Quay lại → `goBack` như QV:1648. C8 QV:884 icon Sửa `ri-edit-line`; mọi nút khai `size`. C9 Xóa/Hủy toàn BG. C13 nhãn "Người lập" → "Người tạo" (QL:541).
- C15 QL:1298, QV:1693 `msgBoxConfirm` → `$confirm`. C17 QuotationRejectModal `<button>` → `V2BaseButton` (popup đổi V2BaseModal ở Task 7).
- C19 BG: nút "Lịch sử" góc phải hàng tab QV + QE (khi có id), popup như HĐ (CE:322-325, `CatalogHistoryModal` hoặc `QuotationHistoryModal` đang dùng ở QL:310 — chọn cái
  đang đúng nguồn dữ liệu BG); QV chuyển khối `SystemInfoSection` cuối trang thành tab "Lịch sử" (khuôn CV:679-690).

### Task 6: C14 cờ quyền BE cho BG
`QuotationResource` trả `is_can_edit/is_can_delete/is_can_copy/...` cùng công thức FE đang tự tính (QL:1161 isOwnerDraft, :1294 canDeleteQuotation, canCopyQuotation…),
dùng chung danh sách ↔ chi tiết (`DetailQuotationResource`); FE QL/QV đọc cờ. Test BE các cờ.

### Task 7: C18/C20 BG popup → V2BaseModal
~15 `b-modal` (QC: LowPriceWarning, VatFirstEntryPrompt, PrintConfig, PrintPreview, Submit, Reject; QE 1579/1598/1646; QuotationProductEditModal,
QuotationImportModal ×3, QuotationCopyPreviewModal) → `V2BaseModal`, giữ nguyên hành vi (mở/đóng, ref, size, sự kiện).

### Task 8: C6 V2Footer cho BG + HĐ
Thanh nút QE `.pricing-footer`, QV `.footer-bar`, CE/CV `.contract-actionbar` → `V2Footer` (khuôn `support-accounting.vue`). Không đè nội dung (đo DOM).

## Trạng thái — 26/11/2026
- [x] Task 1–8 code xong (worktree wt-dong-nhat-bg-hd, nhánh gop_db-dong-nhat-bg-hd, CHƯA COMMIT; api 19 file, client 45 file; không migration).
- [x] Review từng task (sdd: .superpowers/sdd/plan-dong-nhat-bg-hd/task-*-review.md) + Playwright (e2e-dot1-report.md mục 1–8).
- Quyết định user bổ sung: câu 8–20 trong ra-soat-dong-nhat-bao-gia-hd.md.
- E2E: contracts-dong-nhat-bg 12 · contracts-pending-approval 10 · quotations-dong-nhat 16 — xanh. Đỏ còn lại chỉ ca có sẵn (F12, DLV-1, EXP-1, P23-L1, EX-1, P24-M2, HIS-2, S5, quotation-unit-select ×2).
- Chưa chạy: bao-gia-bom-tu-chua (beforeAll ghi fixture vào DB rehearsal). prospective-projects-filter 7a/7b đỏ — file màn lọc dự án không nằm trong diff, CHƯA KIỂM XONG nguyên nhân.
- Ngoài luồng mới: BG chờ duyệt bước BGĐ dùng công ty gốc (QuotationService:4515); BG chờ duyệt không gate quyền (menu + route); BG tổng ở danh sách thiếu In/Xuất Excel/Sao chép; D4 mode GG không cập nhật khi sửa HĐ.
- Deploy TPE: mục menu mới "Danh sách HĐ chờ duyệt" nằm ở `components/subsystem-menu/sale-hub.js` (KHÔNG ở menu-sidebar.js) — phải thêm vào Cài đặt phân hệ / allowedLinks, nếu không khi USE_VERSION bật middleware/checkPermission.js đẩy sang /feature-unavailable.
- Commit nhớ git add 7 file mới: client QuotationRowOutputModals.vue, contracts/components/contractGoodsGroups.js, contracts/pending-approval/index.vue; api ContractPendingApprovalTest, ContractShowChildrenTest, QuotationActionFlagsTest, QuotationPriceTypeNameTest.

### Checkpoint — 26/11/2026
Vừa hoàn thành: 3 đợt đồng nhất BG↔HĐ (Task 1–8) + Playwright.
Đang làm dở: không.
Bước tiếp theo: user báo commit / merge gop_db-xuat-hang-cha-con / deploy hrm_crm.
Blocked:
- [x] 26/11 (user yêu cầu): menu Bán hàng › Bán hàng › Hợp đồng bán hàng — "Hợp đồng (dự án TKT)" lên đầu nhóm (`components/subsystem-menu/sale-hub.js:53-59`). Đo Playwright :3060: mục ở y=188, "Danh sách HĐ" y=226 (ảnh scratchpad after-click.png).
- **Ngoài luồng ERP (26/11, security review sau push, controller đã kiểm):** Phase 29 (ERP 6b545fc64d) chỉ chặn ở giao diện: (1) "Tạo phiếu chuyển kho" từ ĐNXK loại 20/21 ẩn nút (WarehouseExportRequestsController:143) nhưng WarehouseTransfersController@create/@store KHÔNG chặn server; (2) kho lắp ráp HĐ (is_contract_assembly) chỉ lọc ở JS product_exports/create.blade.php — store/update PXH/PNK không kiểm. Nên sửa trước khi ERP prod dùng.
- **26/11 ĐÃ MERGE gop_db + DEPLOY PROD TPE:** api `fce5eb91b` · client `39beaea4a` (merge gop_db-dong-nhat-bg-hd, gồm cả gop_db-xuat-hang-cha-con: HĐ bán HRM + Phase 38). 17 migration chạy đúng danh sách đã duyệt (0 chờ), site 200. Backup trước deploy: VPS ~/backup/tpe_truoc_deploy_dong_nhat_20261126_0856.sql (departments, payment_conditions, hrm_contract_process_payments).
- ERP: gop_db `5ea0ae9692` ĐÃ PUSH (Phase 29 + Phase 38) — CHƯA DEPLOY ERP prod (user tự deploy). Việc tay: Cài đặt phân hệ cho mục "Danh sách HĐ chờ duyệt"; cấp quyền duyệt HĐ ở /admin/roles nếu cần.
- **26/11 ERP gop_db `0a425ab7a9` ĐÃ PUSH:** vá chặn server Phase 29 (chuyển kho từ ĐNXK 20/21; kho lắp ráp ở PXH/PNK + id kho phải số nguyên thuần). Chưa deploy ERP prod (user tự làm). Đính chính: chuyển kho từ ĐNXK 20/21 vốn đã bị chặn gián tiếp (`canCreateTransfer` chỉ loại 5).
- **26/11 VPS prod HRM: PHP 8.3 nâng 8.3.33 → 8.3.37** (gồm vá PHP2Shell CVE-2026-109618/109619 từ 8.3.36), restart php8.3-fpm 11:19; help.eteksofts.com + hrm 200. PHP 8.1.34-9 / 7.4.33-31 đã có bản vá backport từ 03–04/11. Server ERP (Apache riêng) CHƯA kiểm PHP.
- **26/11 12:06 VPS ERP (erptpe, :2223): PHP 7.4 nâng 7.4.33-10 → 7.4.33-37** (mod_php Apache; có backport vá PHP2Shell), restart Apache, 4 site ERP mã trả về như trước. Lần hẹn 12:05 tự dừng vì PPA đổi nhãn ("deprecated") — chạy lại với `--allow-releaseinfo-change`.
- **Ngoài luồng (có sẵn, không do đợt này):** hrm.etekgreen.com 502 từ ít nhất 25/11 02:16 — socket Nuxt `/var/run/hrm-client-green.sock` không tồn tại (client bộ etekgreen trên VPS HRM không chạy). Chưa đụng (bộ etekgreen ngoài phạm vi).
