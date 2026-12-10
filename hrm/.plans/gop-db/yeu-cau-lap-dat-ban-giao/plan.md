# Plan — Phiếu yêu cầu lắp đặt, bàn giao (ERP → HRM) — @khoipv

## Phase 0 — Khảo sát & chốt
- [x] Đọc ERP: controller, model, StoreRequest, blade index/form/show/edit, JS class, `FirmContract::getInstallableAvailableQty`, popup HĐ
- [x] Đối chiếu HRM: entity `AssemblyRequest` (PGV đọc), quyền catalog có sẵn, menu, màn khuôn `assign-other-requests`
- [x] Chốt: 2 nguồn HĐ · phân quyền y ERP · sửa/xoá y ERP · subagent Opus 5.5
- [x] Chốt: ĐƯỢC sửa hàm dùng chung `AssignOtherContractSourceService::contracts()` (thêm tham số tùy chọn bỏ lọc "HĐ đã có phiếu", mặc định giữ hành vi cũ) · HĐ HRM chỉ lấy `need_install = 1`

## Phase 1 — BE (hrm-api `Modules/CustomerCare`)
- [x] B1 Migration `2026_11_16_000001_add_hrm_contract_id_to_assembly_requests_table.php`: `hrm_contract_id` nullable + `firm_contract_id` nullable — đã migrate local. `need_site_survey` có sẵn trên DB local (không tạo lại)
- [x] B2 Entity `AssemblyRequest` mở rộng (fillable, STATUSES màu SRS thứ tự theo luồng, `CONTRACT_TYPES`, `contractSource()/contractId()`, `files()`)
- [x] B3 Quyền: thêm `hrm` vào platforms `phieu_yeu_cau_lap_dat_ban_giao.view` + `..._truong_phong.approve` (`phieu_cho_giao_viec.view` đã có hrm); `permission:catalog-sync` local đã chạy (sync cả các mã người khác thêm: +6, ngừng 1 `sale.bao_cao_giu_hang.view`)
- [x] B4 `Services/InstallableContractQtyService.php` (firm + hrm, HRM chỉ `need_install = 1`). Sửa hàm dùng chung `AssignOtherContractSourceService::contracts()` thêm `$options` (`exclude_used`, `hrm_need_install`) — so cũ/mới 48/48 giống
- [x] B5 `AssemblyRequestService` danh sách (all / wait-approve / index qua `HrmScopeContext` + OR mình tạo), lọc ngày theo `date_expected`, sort, meta, export-rows (`ExportColumnRegistry`)
- [x] B6 `AssemblyRequestRequest` + `AssemblyRequestStoreService` (details lấy thông tin hàng ở máy chủ, kiểm SL ≤ còn yêu cầu được, progress `contract_type` theo nguồn, files, mã `YCLDBG`, thông báo `AssemblyRequestNotifier`), xoá cứng. Lệch ERP: Người liên hệ bắt buộc khi `customer_type` ≠ 1 (ERP chỉ = 2); SL tích phải > 0; chặn xoá khi đã có PGV (422)
- [x] B7 Approve / Reject (`approve_comment`) / Change department (403/409), show + edit-data (+`available_qty`), không xem được → 404. Bổ sung canView: nhân viên phòng tiếp nhận xem được phiếu Chờ giao việc (để bấm Tạo PGV / Từ chối / Chuyển phòng)
- [x] B8 Lịch sử (whitelist `assembly_requests` + 2 khoá ảo bảng), in 1 phiếu (dùng lại `Modules\Assign\Services\AssemblyRequestPrintService` mẫu 368 — letterhead theo công ty phiếu), in danh sách mẫu 367 (trần 2.000, "Tất cả"), Excel 1 phiếu `AssemblyRequestExport` + blade `customercare::exports.assembly_request`
- [x] B9 Downstream: `WrAssignTaskSourceService`, `WrAssignTaskService`, `WrAssignTaskStoreService::writeAssemblyProgress` (contract_type), `Modules/Assign WaitingAssignTaskService`, `InstallDeliveryRepairReportService` (snapshot trước/sau trùng khít). CHƯA: `InstallDeliveryRepairDetailReportService` tab Lắp đặt (chỉ HĐ hãng)
- [x] B10 Smoke HTTP qua kernel (4 kịch bản, rollback): danh sách / meta / popup / contract-data / validate / tạo nháp / gửi duyệt / duyệt / từ chối / chuyển phòng / xoá / in / Excel / lịch sử / nguồn HĐ HRM / PGV source-data / phiếu chờ giao việc. API contract ghi ở spec mục 9

### Checkpoint — 2026-11-16
Vừa hoàn thành: Phase 1 BE (B1–B10)
Đang làm dở: —
Bước tiếp theo: Phase 2 FE theo spec mục 9; FE thêm case `hrm` ở `report/install-delivery-repair/format.js docLink`, icon prefix `YCLDBG`
Blocked: DB local chưa ai có mã quyền mới (smoke dùng vai trò tạm trong transaction) — cần cấp ở `/admin/roles` khi test trình duyệt

- [x] B11 ERP (`D:\laragon\www\erp`, nhánh gop_db, CHƯA commit): null-safe mã HĐ khi phiếu gắn HĐ HRM (`firm_contract_id` NULL) — `AssemblyRequest::getPrintDataAttribute` / `printListData`, `AssemblyRequestController@searchData` cột Số HĐ. Còn: ERP `WrAssignTasksController` ~646 lấy `firm_contract.code` → rỗng với phiếu nguồn HRM (không lỗi)

## Phase 2 — FE (hrm-client `pages/customer-care/assembly-requests`)
- [x] F1 index.vue (khuôn assign-other-requests; 4 mixin + exportFields + reportPrintPreview, SmartFilterPanel floating, cấu hình cột, In danh sách `GET /print` (khuôn wr-assign-tasks), Xuất Excel `/export-rows`, lịch sử popup, `?type=all|wait-approve` — bộ lọc lưu riêng từng lối `assembly_requests_<type>`, watcher `$route.query.type`; lối chờ duyệt bỏ ô Trạng thái)
- [x] F2 Form dùng chung `components/AssemblyRequestForm.vue` (popup KH ChooseErpCustomerModal / người liên hệ + thêm nhanh / HĐ 2 nguồn / địa chỉ lắp đặt + thêm nhanh, bảng thiết bị tích chọn + chọn tất cả, SL lỗi theo dòng `details.N.qty`, Cần khảo sát V2BaseSegmented + V2BaseAttachmentSection `upload-attachment`, validate inline FE = BE)
- [x] F3 create / `_id/edit` / `_id` + footer Duyệt (confirm) / Tạo PGV / Sửa / Chuyển phòng (`AssemblyChangeDepartmentModal`, V2BaseSelectInModal) / In / Xuất Excel / Từ chối / Xóa + Ghi chú duyệt + Lịch sử SystemInfoSection; 403/404 → `/pages/extras/404`
- [x] F4 Menu `sale-hub.js` (link `?type=all`) + `menu-sidebar.js` chờ duyệt (link + codes TP duyệt); link ERP → HRM: `wrAssignTaskLinks.js` (`assemblyRequestShowUrl`, `assemblyContractLink` HĐ HRM), `wr-assign-tasks/index.vue`, `wr-import-results/index.vue` + `WrImportResultForm.vue`, `waiting-assign-tasks` (tab Lắp đặt link HRM, Xuất Excel endpoint HRM, cột HĐ có link HĐ HRM khi `hrm_contract_id`), `report/install-delivery-repair/format.js` (case `hrm` + YC lắp đặt HRM), `utils/notificationIcon.js` (`YCLDBG`)
- [x] F5 Compile (vue-template-compiler + @babel/parser, 20 file OK) + grep checklist skill erp-to-hrm-screen (sạch, còn dương tính giả: V2BaseSelectRemote khai `height` dòng dưới; câu fallback "… không thành công" của apiErrorMessage; `text-muted` chỉ trong comment)

Ghi chú lệch / quyết định FE (16/11/2026):
- Sửa component dùng chung của màn Giao việc khác (giữ mặc định cũ): `AssignOtherContractPickerModal` thêm prop `apiPrefix`/`subtitle`/`emptyText`/`filterTable`; `AssignOtherRejectModal` thêm `modalId`/`apiPrefix`/`commentField`. `AssignOtherContactQuickAddModal` dùng nguyên. → test lại popup chọn HĐ + Từ chối ở màn Giao việc khác.
- "Thêm nhanh" Địa chỉ lắp đặt: HRM chưa có API thêm địa điểm giao lẻ cho KH → chỉ ghi trên phiếu (`delivery_place`, `delivery_place_id` null), KHÔNG lưu vào KH như ERP. Cần BE nếu muốn y ERP.
- Chọn HĐ không còn hàng lắp được → toast "Không có sản phẩm để lắp đặt", giữ nguyên HĐ/bảng cũ. Bỏ HĐ / đổi KH → xoá bảng thiết bị.
- Tạo phiếu giao việc mở tab mới (khuôn Giao việc khác). Duyệt ở danh sách chỉ điều hướng chi tiết.
- `menu-sidebar.js` nhóm "Tiếp nhận công việc" còn mục chữ trần `YC Lắp đặt bàn giao` (cùng kiểu mục YCGVK chưa gắn link) — chưa gắn, chờ user chốt (nhiều khả năng ứng với tab chờ giao việc).

- [x] F6 Dòng danh sách BE trả thêm `department_reception_id` → popup chuyển phòng (mở từ danh sách) bỏ phòng hiện tại theo id

## Phase 3 — Verify
- [ ] V1 Smoke API + compile; user bấm trình duyệt
  - 16/11/2026: chạy E2E Playwright (53 test, `e2e/tests/customer-care/assembly-requests.spec.ts`) — user cho DỪNG giữa chừng. Đã qua nhóm Menu; bắt + sửa 1 lỗi phạm vi Tập đoàn chỉ thấy phiếu mình tạo (`AssemblyRequestService::applyScope`). Các nhóm còn lại CHƯA chạy. Đã thu hồi role tạm 100246, không còn phiếu test.

### Checkpoint — 2026-11-16
Vừa hoàn thành: BE B1–B11 (smoke HTTP rollback đạt), FE F1–F6 (compile + grep sạch).
Đang làm dở: không.
Bước tiếp theo: user cấp 2 mã quyền ở /admin/roles rồi bấm trình duyệt; chốt 3 điểm chờ (thêm nhanh địa chỉ lưu vào KH? · mục 'YC Lắp đặt bàn giao' nhóm Tiếp nhận công việc trỏ đâu · 4 điểm BE lệch ERP); thử lại popup HĐ + Từ chối màn Giao việc khác.
Blocked:

## Fix Redmine #12234 — CSS popup Chọn hợp đồng (19/11/2026)
- [x] Popup "Chọn hợp đồng" ở form tạo phiếu: câu rỗng dài (~870px) > khung popup lg, ô bảng `nowrap` → chữ tràn 2 bên, bảng cuộn ngang lệch, cắt tiêu đề cột. Sửa cục bộ `AssignOtherContractPickerModal.vue` (`::v-deep .dt-state-inner { white-space: normal }`), không đụng `V2BaseDataTable` dùng chung. Áp cho cả màn YC giao việc khác (cùng popup). Compile template + scss OK; chưa mở trình duyệt.
- [x] 21/11/2026 — user giao lại #12234: kiểm tra thấy fix đã có ở commit `2abab7b51` (hrm-client, đã lên `origin/develop`), issue chưa được chuyển trạng thái sau khi fix. Không sửa thêm code; chờ dev build lại để tester kiểm.

## Fix Redmine #12242 — 5 điểm QA màn Phiếu YC lắp đặt, bàn giao (21/11/2026)
- [x] 1. Popup "Chọn khách hàng" nhỏ lại + bỏ khoảng trắng dưới bảng — `ChooseErpCustomerModal` dùng chung 25 màn, user chốt SỬA CHUNG: cao theo nội dung (max 94vh, bảng cuộn), rộng 95vw trần 1640px (vừa tổng cột ~1580px); bỏ media query 1350px chết (bị `95vw !important` đè). Fullscreen giữ 100vh. node-sass không nhận `min()` → dùng width + max-width.
- [x] 2. Popup Thêm nhanh người liên hệ: nút × xoá nhanh trong 3 ô (khuôn `picker-text-field__clear` của PlanPickerModal)
- [x] 3. File đính kèm mất dung lượng khi Sửa/Xem: BE thêm `GET assembly-requests/{id}/attachment-sizes` (khuôn HandoverRecord), FE truyền `sizes-url`
- [x] 4. Bộ lọc thiếu so với ERP: thêm ô Số phiếu yêu cầu · Số hợp đồng · Tên/Mã hàng hóa (BE đã nhận `code`/`contract_code`/`product_keyword`)
- [x] 5. Cột "Người tạo" → "Người yêu cầu" y ERP (bảng + xuất Excel)

### Checkpoint — 21/11/2026
Vừa hoàn thành: 5 mục #12242 (FE: ChooseErpCustomerModal, AssignOtherContactQuickAddModal, AssemblyRequestForm sizes-url, index.vue 3 ô lọc + cột "Người yêu cầu"; BE: route/controller/service `attachment-sizes`, ExportColumnRegistry). Compile template + babel + node-sass OK; smoke HTTP: attachment-sizes 200 / id lạ 404, lọc `code` 200.
Đang làm dở: không.
Bước tiếp theo: user mở trình duyệt kiểm popup Chọn KH (ít/nhiều dòng, fullscreen ở Meeting) + nút × + dung lượng file (local không có phiếu nào có file).
Blocked:

## Fix Redmine #12335 — Lưu nháp chỉ bắt 1 trường (30/11/2026)
QA: bấm "Lưu nháp" báo đỏ mọi ô * như Gửi duyệt. Theo tiền lệ #12049 (màn YC giao việc khác, user chốt 06/11) + skill form-validate §1: nháp chỉ bắt **Khách hàng**; Gửi duyệt giữ đủ luật ERP.
- [x] 1. BE migration: `assembly_requests.date_expected` + `department_reception_id` → NULL (khuôn 2026_11_06 assign_other_requests; ERP đã soát null-safe)
- [x] 2. BE `AssemblyRequestRequest`: rẽ required theo status (nháp: chỉ customer_id; HĐ/ngày/địa chỉ/phòng/khảo sát/thiết bị nullable; liên hệ + file + "ít nhất 1 thiết bị" chỉ khi gửi). Định dạng + SL > 0 / SL vượt vẫn chặn
- [x] 3. BE `AssemblyRequestStoreService`: chịu HĐ trống (không dòng thiết bị / tiến độ), ngày / phòng / khảo sát null
- [x] 4. FE `AssemblyRequestForm.vue` `validate(status)`: nháp chỉ bắt Khách hàng
- [x] 5. Verify: compile FE + smoke HTTP (nháp chỉ KH → 200, gửi duyệt thiếu → 422)
  - Smoke HTTP (rollback): nháp không KH → 422 chỉ `customer_id`; nháp chỉ KH → 200 (date_expected / phòng / khảo sát / HĐ = NULL); xem chi tiết, edit-data, danh sách, sửa nháp → 200; gửi duyệt thiếu → 422 đủ lỗi. Compile FE OK. Migration đã chạy local `gop_db`.

### Checkpoint — 30/11/2026
Vừa hoàn thành: #12335 — BE migration `2026_11_30_000001_make_date_expected_department_reception_nullable_on_assembly_requests_table.php`, `AssemblyRequestRequest` (isSending), `AssemblyRequestStoreService` (HĐ nullable); FE `AssemblyRequestForm.vue` validate(status).
Đang làm dở: không.
Bước tiếp theo: user mở trình duyệt bấm Lưu nháp chỉ chọn KH; deploy dev nhớ chạy migrate.
Blocked:

## Check 08/12/2026 (@khoipv) — màn YCLĐBG đã dùng hợp đồng mới HRM chưa? (chỉ kiểm, không sửa code)
- [x] Soi `origin/gop_db` 2 repo + DB local. Kết luận: **ĐÃ nối HĐ HRM (16/11) nhưng chưa dùng được thực tế**
  - Có: cột `assembly_requests.hrm_contract_id`; popup chọn HĐ gộp 2 nguồn (`firm_contracts` + `hrm_contracts` `need_install = 1`, Có hiệu lực); lưu `hrm_contract_id` / `firm_contract_id` theo nguồn, mã HĐ chung `firm_contract_code` (danh sách / In / Excel ăn cả 2)
  - Vướng: hàng lắp đặt theo HĐ HRM lấy `hrm_contract_product_prices.exported_qty` — trên gop_db **không luồng nào ghi cột này** (xuất kho chỉ cộng `product_export_request_details`, quà KM, combo, HĐ SC-BH) ⇒ chọn HĐ HRM luôn ra "Không có sản phẩm để lắp đặt", không lập được phiếu
  - Chưa bỏ HĐ hãng cũ (`firm_contracts`) — vẫn là nguồn song song
  - DB local: 1423 phiếu đều theo HĐ hãng, 0 theo HĐ HRM; 0 HĐ HRM `need_install = 1`; 0/7 dòng hàng HĐ HRM có `exported_qty > 0`
- [x] 08/12 — Check dev-hrm: chọn KH nào thì popup có HĐ HRM? → **không KH nào**. Dev có 10 HĐ HRM: Có hiệu lực 2 (id 6, 8 — KH CÔNG TY TNHH XÂY DỰNG VÀ THƯƠNG MẠI TK, DNS Admin tạo) nhưng `need_install = 0`; HĐ duy nhất `need_install = 1` là id 11 (KH HOA TỜ) đang Chờ pháp chế duyệt. Gọi thẳng `customer-care/assembly-requests/contracts` với 2 KH trên → 0 HĐ. Dù có HĐ thoả, danh sách hàng vẫn rỗng vì `exported_qty` HĐ HRM không ai ghi (mục trên)
- [x] 08/12 — Dữ liệu test HĐ HRM cho YCLĐBG (user chọn: seeder, test local). Pull `gop_db` 2 repo (ff). Seeder mới
      `Modules/CustomerCare/Database/Seeders/AssemblyRequestHrmContractTestDataSeeder.php` (khuôn ProductExportRequestContractTestDataSeeder,
      tag `TEST-YCLDBG`, dry-run mặc định, `ASSEMBLY_CONTRACT_TEST_CLEAN=1` dọn). Đã ghi thật local: id 59/60/61, KH 32188 (38THAXKY-26), DNS Admin lập.
      Kiểm qua service: popup ra E13-01 + E13-02 (E13-03 need_install=0 không ra); hàng lắp đặt E13-01 3 dòng còn 10, E13-02 2 dòng (còn 10 / 4), E13-03 0.
      Seeder ghi thẳng `exported_qty` vì luồng xuất kho chưa ghi cột này. Chưa commit.

## Rà luồng LẮP ĐẶT so ERP (YCLĐBG + YC giao việc khác) — 10/12/2026 — @cuong61n
Đối chiếu từng ô / nút / quyền / thông báo với ERP `Customercare\AssemblyRequestController`, `AssemblyRequest` model, `AssemblyRequestStoreRequest`, blade `assembly_requests/*`, `SearchContractService` (+ màn Giao việc khác). Worktree `lapdat-gopdb-api/client`, chưa commit.
- [x] 10/12 Popup chọn HĐ YCLĐBG bỏ HĐ nguyên tắc (type 7) y ERP (`SearchContractService.php:339-341`, #11469): `AssignOtherContractSourceService::contracts()` thêm option `firm_types` (mặc định giữ 4 loại cho Giao việc khác), `AssemblyRequest::FIRM_TYPES = [1,4,8]`, `InstallableContractQtyService::contractAllowed` theo cùng hằng. Test API u777 KH 37750: YCLĐBG 60 HĐ (0 HĐNT), Giao việc khác 61 (có 1 HĐNT); contract-data HĐNT 1120 → 422
- [x] 10/12 Phòng tiếp nhận ở màn Sửa chọn được phòng MỌI công ty y ERP (commit ERP c62ac47e77): bỏ closure chặn cùng công ty người tạo ở `AssemblyRequestRequest`, FE `departmentOptions` không lọc. Test: sửa nháp 1497 (người tạo cty 3) sang phòng 50 cty 1 → 200
- [x] 10/12 Màn Sửa khoá ô Khách hàng y ERP (`edit.blade.php:41` mode=true) — cả YCLĐBG lẫn YC giao việc khác
- [x] 10/12 Cột SL bảng thiết bị chỉ hiển thị (ERP `form.blade.php:288` không cho nhập) — bỏ ô nhập SL ở form Tạo/Sửa
- [x] 10/12 Duyệt / Từ chối: người có quyền TP duyệt nhưng không quản lý phòng phiếu nhận 403 "không có quyền" thay vì 409 "Trạng thái đã bị thay đổi" (câu sai gây hiểu nhầm)
- [x] 10/12 Test API nhiều TK (777 người lập, 1056 TP quản lý phòng 77, 1084 có mã duyệt khác phòng, 235 phòng tiếp nhận 50, 461 phòng 67, 31/105/224 không thấy): gửi duyệt → báo người ngồi phòng 77 có mã duyệt; duyệt → báo 7 người phòng 50 có mã tạo PGV; chuyển phòng; từ chối (thiếu lý do 422) → báo người lập, tiến độ → KHONG_DUYET; người lập thấy Sửa/Xoá. Compile template FE OK; Playwright không lên được màn (API local 1 worker quá tải) — CHỜ TEST TRÌNH DUYỆT
- [x] 10/12 Dọn dữ liệu test local: xoá phiếu 1496, 1497 (qua API) + tiến độ, lịch sử, thông báo, mục Trung tâm phê duyệt của 2 phiếu (đã mysqldump trước); số đếm về đúng mốc ban đầu
- [ ] Test trình duyệt màn Sửa (ô KH khoá, SL chỉ hiển thị, phòng tiếp nhận đủ công ty) — chưa làm được vì API local quá tải
- [ ] Chờ user quyết các điểm lệch còn lại (xem báo cáo phiên 10/12)
