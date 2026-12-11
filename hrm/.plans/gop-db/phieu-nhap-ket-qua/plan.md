# Plan — Phiếu nhập kết quả CSKH (ERP → HRM) — @khoipv

Spec: `docs/superpowers/specs/gop-db/2026-11-02-phieu-nhap-ket-qua-design.md` · Khảo sát: `khao-sat-A-*.md`, `khao-sat-B-*.md`

## Phase 0 — Khảo sát + chốt
- [x] T0 Khảo sát ERP (2 agent song song) → khao-sat-A / khao-sat-B; user chốt 5 điểm (02/11)

## Phase 1 — BE nền + danh sách / chi tiết / xóa / không duyệt
- [x] T1 Entities `WrImportResult/*` (16 bảng) + `AssignTaskSerialProgress` + `WrAssignTaskTimesheet`; hằng status + `status_color`; `canView/canEdit/canApproveResult`
  - `Entities/WrImportResult/` 16 file (bảng `wr_import_result_services` đặt tên `WrImportResultPaidService` để không trùng service); `WrAssignTask/AssignTaskSerialProgress` + `WrAssignTaskTimesheet` (không dùng lại `TpWrAssignTaskTimesheet` vì thiếu `time_actual`); thêm `AssignTaskProgress::serialProgress()`, `WrAssignTask::timesheets()`.
  - canView/canEdit/canApproveResult đặt ở `WrImportResultService` (viewer cache 1 lần/request, cờ danh sách không N+1). Màu: 1 xám #6B7280 · 2/4/5 vàng · 3 xanh · 6 đỏ.
- [x] T2 Seeder 4 quyền type 24 + `permission:sync --dry-run`
  - 4 dòng `perm` group "Phiếu nhập kết quả" ngay sau quyền PGV. Dry-run: thêm 15 (4 quyền PNKQ + 11 quyền của màn khác chưa sync local: 3 PGV, 7 hạch toán DV, 1 chuyến xe) · sửa/đổi tên/gỡ 0. CHƯA chạy sync thật.
- [x] T3 `WrImportResultService` list (searchByFilter y ERP, sort, keyword) + meta + resource danh sách
  - Route `/v1/customer-care/wr-import-results` (auth:api, không checkPermission). Phạm vi port nguyên 4 nhánh (kể cả `wait_approve_result` không quyền / type lạ = không bó). Mặc định `type=index`. Sort `code|wr_assign_task_code|created_at|status`.
  - Smoke NV13 (SA) `type=all` total 6 916 = SELECT tay; NV1010 (không quyền) 28 = SELECT tay; 13 bộ lọc/sort chạy 200.
- [x] T4 Show (port getForEdit + hậu xử lý show) + 403
  - Port y ERP (delivery_qty=qty, rate_effort SC kiểu boolean, BH type_status không guard → ném lỗi; DB hiện 0 ca). Thông tin KH ghi đè từ PGV như JS ERP. Ảnh → mảng URL `publicUrl()` (path tương đối ghép ERP_URL). Trả thêm `timesheets`, `wr_assign_task`, cờ quyền.
  - LỆCH: chưa ghép `serials`/`product_stock_qty` từ `getListProductOfCustomer` (màn Xem không hiển thị) → làm ở T7/T8. Smoke 7041/7047/7045/7046/7034(BH)/226(SC không lỗi) 200; 404; NV1010 xem 7041 → 403.
- [x] T5 Delete (port y ERP + 409 + lịch sử) · Reject (port y ERP + thông báo + lịch sử)
  - Delete: Eloquent y ERP (bỏ sót bảng con, GVK không guard → lỗi 400 + rollback); 403 không phải người tạo, 409 trạng thái; log `delete` + log PGV change_status. Reject: 422/409/403, ATP 6 nhánh, `is_assign` tính lại cho MỌI PGV có HĐ (y ERP — chỉ tab BH đọc cột này), thông báo `[PNKQ] Không duyệt` sau commit (`WrImportResultNotifier`).
  - Test trong transaction + rollBack: delete 6573/2761 (GVK), 5389/3999 (BH), 4644 (HĐ) + 403 + 409; reject 7047/7034/7031/7025/7020 + 409 + 422 — số dòng đổi khớp ERP, rollback sạch. Thông báo dùng bản giả (không gửi thật).
- [x] T6 Print + Export (`ExportColumnRegistry`) + `CatalogHistoryService::TABLES`
  - `WrImportResultPrintService` tự dựng HTML (ERP không có mẫu in) theo khung mẫu PGV 440; `/print` trần 2 000 dòng. `/export` (DynamicExport, 56 dòng ~12s) + `/export-rows` (khuyên dùng). Registry `wr_import_results` 10 cột; TABLES `wr_import_results`; lịch sử qua route chung `catalog-histories/wr_import_results/{id}`.

### Checkpoint — 02/11/2026
Vừa hoàn thành: Phase 1 BE T1–T6 (chưa commit)
Đang làm dở: —
Bước tiếp theo: T7 `CustomerDeviceListService` (port `Customer::getListProductOfCustomer`) rồi T8 source-data / edit-data
Blocked: 

## Phase 2 — BE form tạo / sửa
- [x] T7 `CustomerDeviceListService` (port `Customer::getListProductOfCustomer`)
  - `Services/CustomerDeviceListService::forCustomer()` chỉ đọc: Tân Phát (UNION phiếu xuất HT + mượn/bán, gộp `product_id-code-name` cùng thiết bị cũ) + NCC khác; `serials` đang dùng (tp khớp product_id; ncck khớp id+tên+tên không bán). KHÁC ERP: không dựng `device_errors` / `services` (PNKQ không đọc). Không đụng `CustomerManagerService`.
  - Show / edit-data: BH / SC phiếu có HĐ dịch vụ gắn `serials` + `product_stock_qty` (key `product_id|product_type`, tpc→tp) như getForEdit. `WrImportResultService::show()` → `detail($id, show|edit)`.
- [x] T8 `source-data` (port getForDataImportResult + create) · `edit-data` (port getForEdit + edit)
  - `Services/WrImportResultSourceService`: `GET /source-data?wr_assign_task_id=` (không kiểm quyền, 404) trả `{wr_assign_task, timesheets, creator_name, created_time}`; `GET /{id}/edit-data` (404/403 canEdit) — edit: SC `type_status` không guard, lắp đặt lấy lại `rate_effort/exportable_*`, P3 tự thêm `new=true`, rate_effort `|| 0` boolean.
  - `workerQtyConfig` chép lại (bản PGV protected — không sửa service màn khác).
- [x] T9 `WrImportResultRequest` + `checkValidateSerial` + `hasProductExport`
  - FormRequest port nguyên (rule ghi đè giữ hành vi; SC closure chết → `nullable`); câu required = "Bắt buộc phải nhập" (lang vi). `prepareForValidation` decode 5 mảng chuỗi JSON.
  - `Services/WrImportResultValidationService`: trả 422 `{success:false, type:'check_serial', message}` / `{type:'check_product_export', message:'Cảnh báo !', data:{exportable_id: HTML}}`.
- [x] T10 Store / Update (sync 14 bảng + PGV status + ATP 6 nhánh + serial progress + is_assign) + thông báo Gửi duyệt + upload-galleries S3
  - `Services/WrImportResultStoreService` (precheck → transaction → notify sau commit), giữ lỗi ERP 7.3-7.8/7.13/7.17-7.21; code tạm `TMP-uuid` rồi `{cty}.PNKQ.{YYYY}{id6}`; ảnh URL `ERP_URL…` cắt về path tương đối; lịch sử create/update/change_status + PGV change_status.
  - `WrImportResultNotifier::notifyWaitingApproval()` — `[PNKQ] Chờ duyệt`, người có quyền "Duyệt phiếu nhập kết quả" cùng công ty người thao tác, `url` = ERP_URL + `/admin/customer-care/wr_approve_results/create?wr_import_result_id=`.
  - `POST /upload-galleries` (`files[]`, `kind`) → S3 `wr_import_result_construction|handover`, so đuôi bằng closure, ≤5MB.
  - Smoke (NV13, transaction + rollBack, max id giữ 7047): source-data 5 loại (14574/14580/14307/14581/14559) 200, 404; edit-data 7041/7047/7045/7034/6573/3999 (đăng nhập người tạo, status tạm 1) 200, NV13 → 403; store→edit-data→update×2 cho SC/BH/PL/BD/bán thêm/lắp đặt/GVK/P3 200 — BH sửa nhân bản dịch vụ (1→2→3), device_errors mồ côi tăng mỗi lần sửa, PGV 1→7/2, ATP + serial progress cập nhật; lỗi: required, trùng phiếu, PCT, ảnh bắt buộc, P3 > ĐM, trùng khi sửa, 404, check_serial, serial SP khác / trùng danh sách, check_product_export; upload sai đuôi / >5MB / kind 422. CHƯA: upload S3 thật, gửi thông báo thật (dùng bản giả).

### Checkpoint — 02/11/2026 (Phase 2 BE)
Vừa hoàn thành: T7–T10 BE (chưa commit)
Đang làm dở: —
Bước tiếp theo: T11 FE danh sách / T12 form (contract API trong docblock `WrImportResultController::save()` + `WrImportResultRequest`)
Blocked: deep-link thông báo là URL ERP tuyệt đối — chuông FE `$router.push(url)` không mở được URL ngoài (cần FE xử lý http → window.open)

- [x] T10b Thông báo "Chờ duyệt" đổi deep-link từ URL ERP tuyệt đối sang chi tiết HRM `/customer-care/wr-import-results/{id}` (chuông FE mở bằng `$router.push`, URL ngoài không mở được; chi tiết có nút "Duyệt kết quả" mở ERP) — tránh sửa hàm dùng chung `CustomNotifyHeader` (02/11). `WrImportResultNotifier.php`, `php -l` OK

## Phase 3 — FE
- [x] T11 Danh sách `index.vue` (+ In/Xuất/Cấu hình cột/Lịch sử, Không duyệt popup)
  - `pages/customer-care/wr-import-results/index.vue`: 3 lối vào `?type=all|wait_approve_result|(index)`, khoá `wr_import_results_{type}` riêng cho bộ lọc / cấu hình cột / cài đặt bộ lọc. 12 cột (Số PNKQ → chi tiết HRM; Số PGV → HRM tab mới; Số HĐ: HĐ/PL → `wr-service-contracts`, BH (type 2) → `wr-warranties`, lắp đặt → HĐ bán ERP qua `utils/contract-link.js`; Số Y/C → ERP qua `ERP_ASSIGN_PATHS` của `wrAssignTaskLinks.js`). Sort `code|wr_assign_task_code|created_at|status`. Lọc: keyword (tìm nhanh) + 8 ô nâng cao, tên khoá trùng `WrImportResultService::filteredQuery`.
  - Hành động: Sửa (`to` edit) · Xóa ($confirm QLDA_006 → toast câu BE) · Duyệt kết quả (ERP tab mới) · Không duyệt kết quả · Lịch sử (`CatalogHistoryModal`, bảng `wr_import_results`). Toolbar: In danh sách (`reportPrintPreviewMixin` → `/print`) · Xuất Excel (`ExportFieldsModal` + `exportListFile` → `/export-rows`, 10 trường trùng `ExportColumnRegistry`) · Cấu hình cột.
  - Popup Không duyệt: KHÔNG tạo component mới — dùng `$confirm` (base-confirm-modal) có sẵn `showInput` + `requiredInput` (lỗi inline `is-invalid` + `invalid-feedback`, tự `trim()`). Gói options + PUT reject + toast vào `components/wrImportResultActions.js` (`REJECT_CONFIRM_OPTIONS`, `rejectImportResult(vm, id)`, `openApproveResult(vm, id)`, `API_PREFIX`, `LIST_URL`) để màn chi tiết (T12) gọi y hệt. (`components/modal/V2BaseRejectApproveModal.vue` cũng có nhưng lỗi inline không viền đỏ, thiếu câu hỏi → không dùng.)
  - Đã bám màn **Phiếu giao việc** `pages/customer-care/wr-assign-tasks/index.vue` ở khối vỏ trang / lối vào theo `?type=` / filterStateMixin + lưu nhãn KH / lọc KH remote / phân trang / In / Xuất export-rows / Lịch sử / link chứng từ nguồn; popup lý do bám `base-confirm-modal` (skill modal-popup §3a).
  - Verify: vue-template-compiler + babel parse OK; grep tự kiểm skill erp-to-hrm-screen sạch (2 dòng "không thành công" là câu dự phòng lỗi, 1 dòng V2BaseSelectRemote có `height` ở dòng dưới); smoke API NV13: list/13 bộ lọc + 4 sort/wait_approve_result/meta/print/export-rows đều 200, khoá dòng đủ field FE dùng. CHƯA mở trình duyệt.
  - ⚠️ Lệch skill `list-page` (chốt 24/08: "Không duyệt" chỉ ở màn chi tiết, Duyệt ở danh sách chỉ điều hướng chi tiết) — làm theo spec mục 2 (ERP có ở danh sách; Duyệt → ERP). Chờ user xác nhận.
- [x] T12 `WrImportResultForm.vue` + bảng con + `create.vue` / `_id/edit.vue` / `_id/index.vue`
  - Logic thuần `components/wrImportResultBuild.js` (port class JS ERP, chạy được bằng node): `buildForm(data, create|edit|show)` = `set wr_assign_task` + `calculate*()` + `after()`/setter KẸP lúc nạp; `productApprove` / `extendServiceApprove` / `computeTotals` (`rate_effort_main` bỏ BH khi có SC/BD — lỗi ERP giữ); `buildPayload` y `submit_data` (3 mảng lắp đặt/SC/BH chuỗi JSON); `validateForm` FE = BE; `clearNewSerials` (check_serial); `hourDifference`.
  - UI: `WrImportResultForm.vue` (3 tab `V2BaseTabNavigation` — tab Ảnh đỏ khi lỗi ảnh; card A theo nguồn · B P3 + II Tổng công định mức · C bán thêm · Ghi chú duyệt chỉ đọc · `SystemInfoSection` · `V2Footer`; popup `check_product_export` = `V2BaseModal` v-html câu BE + nút Đóng mặc định) + bảng con `WrImportResult{Device,Maintain,Assembly,RevenueCost,P3Work,Merchandise,Timesheet}Table.vue`, ô `WrImportResultPercentCell` (kẹp % y ERP: < 100 / tick = 100; BD > 100 → 100), `WrImportResultSerialCell`, `WrImportResultGallery` (chặn đuôi / 5MB FE → `POST upload-galleries` ngay → `AttachmentGallery` có sẵn: thumbnail / icon file / xem trước `FilePreviewModal` / × gỡ khỏi mảng).
  - Trang: `create.vue` (`?wr_assign_task_id=` sai → 404; source-data 404 → 404, lỗi khác → toast câu BE + về chi tiết PGV), `_id/edit.vue` (403/404 → 404, `markFormPristine` sau nạp), `_id/index.vue` (tiêu đề "Chi tiết phiếu nhập kết quả: {code}" + badge `buildStatusTitle`, X-Silent-Errors). Quay lại = nơi đi vào (`from.fullPath`), mặc định `?type=all`.
  - Nút: Lưu (secondary `ri-save-3-line`, status 1) · Lưu và gửi duyệt (primary `ri-send-plane-line`, status 2, LUÔN `$confirm` — không có mục hoàn thành thì câu ERP "Phiếu không hoàn thành công việc, bạn có đồng ý không?"). Chữ "Lưu và gửi duyệt" thay "Lưu & Gửi duyệt" (button-convention §4.1 cấm `&`, khớp #11978 PGV "Lưu và duyệt"). Chi tiết: Sửa · Duyệt kết quả (ERP tab mới) · Không duyệt (`rejectImportResult` dùng chung danh sách) · Xóa.
  - Đã bám màn **Phiếu giao việc** (`WrAssignTaskForm.vue`) ở vỏ form / khối Thông tin KH (`v2-linked-field`, `CreatorInfoLine`) / bảng con (`V2BaseTableScroll` + `v2-form-table`, dòng tổng, "Không có dữ liệu" trong bảng) / ô số (tái dùng `WrAssignTaskNumberCell`, `wrAssignTaskCalc.fmt`) / P3 thêm-xoá đúng index (`removeRowErrors`) / validate (mọi ô đỏ cùng lúc + `scrollToFirstError`, 422 map khoá dòng, khoá lạ toast) / trang vỏ + unsaved; màn **Danh sách PNKQ** (`wrImportResultActions.js`) ở Không duyệt / Duyệt kết quả / Xóa; **Hồ sơ nhân sự** (`AttachmentGallery`) ở khối ảnh.
  - Verify: vue-template-compiler + babel parse 19 file OK; grep tự kiểm skill erp-to-hrm-screen sạch (hit "thành công'" chỉ là câu dự phòng lỗi). Node chạy logic FE trên API thật: source-data 8 PGV (14574 HĐ, 14580 BH, 14307 PL, 14581 lắp đặt, 14559 GVK, 14538 SC+BD, 14496 bán thêm, 14569 vật tư) + show 7041/7047/7045/7034 + edit-data 5389/4644 (người tạo; NV13 → 403). Tổng công FE = số ERP trong DB: 7041 SC 1.9 · 7047 lắp đặt 0.07 + P3 1.8 · 7034 BH 0 + P3 0.5 · 7045 GVK 0.7 (DB 1.00 do bước duyệt, setter ERP kẹp về ĐM 0.7).
  - POST/PUT payload FE dựng qua HTTP kernel trong transaction + rollBack (thông báo giả, max id giữ 7047): 13 ca 200 (tạo SC/BH/PL/lắp đặt/GVK/SC+BD/vật tư; sửa 7047/7034/7045/7041) — số dòng bảng con khớp; 9 ca lỗi FE = BE đúng khoá + câu (ảnh bắt buộc, BH serial bắt buộc / "Không ghi nhận số 0", P3 tên + ĐM bắt buộc, CK > ĐM, serial lắp đặt trùng / bắt buộc); PCT chưa duyệt → 422 `{success:false,message}` (FE toast).
  - Phát hiện khi đo BE: serial SC KHÔNG bắt buộc (rule khoá cụ thể `nullable` ghi đè rule wildcard — Laravel) → FE bỏ bắt buộc serial SC cho khớp (docblock `WrImportResultRequest` ghi "wildcard vẫn áp" là sai, hành vi = ERP nên không sửa BE).
  - CHƯA kiểm chứng: mở trình duyệt (bố cục, tab, rowspan serial, popup Cảnh báo, cảnh báo chưa lưu); upload S3 thật (`upload-galleries`); nhánh `check_serial` / `check_product_export` chỉ đọc code (chưa có dữ liệu dựng ra).
- [x] T13 Menu + nối PGV (Nhập kết quả / Xem phiếu nhập KQ → HRM)
  - [x] Menu: `components/subsystem-menu/customer-care.js` nhóm Giao việc thêm "Phiếu nhập kết quả" → `/customer-care/wr-import-results?type=all` ngay sau "Phiếu giao việc được giao", không `isShow` (như các mục PGV bên cạnh, ERP không gate). Grep các file menu khác (`components/*.js`, `default-menu`, `layouts`, `utils`…) không còn chỗ nào khai màn PGV/PNKQ → không thêm nơi khác.
  - [x] Nối PGV (`wrAssignTaskLinks.js`, `wr-assign-tasks/index.vue`, `WrAssignTaskForm.vue`) → HRM
    - `importResultCreateUrl(taskId)` → `/customer-care/wr-import-results/create?wr_assign_task_id=`; `importResultShowUrl(id)` → `/customer-care/wr-import-results/{id}`, id 0/null → '' (bỏ 2 path ERP khỏi `ERP_ASSIGN_PATHS`).
    - Danh sách PGV: 2 hành động dùng `to:` (nuxt-link, chuột phải mở tab mới); chi tiết PGV: `$router.push` cùng tab.
    - "Xem phiếu nhập kết quả" khi chưa có phiếu (BE `is_can_view_import_result` theo trạng thái PGV, `import_result_id = 0`): ERP mở `0/show` ra "không tìm thấy" → HRM **ẩn nút** (skill: nút không dùng được thì ẩn; giữ y ERP thì user bấm ra trang 404).
    - `WrAssignTaskForm.vue` đang có thay đổi chưa commit của người khác (#11978 "Lưu và duyệt") — chỉ sửa đúng 2 chỗ nút, không đụng phần kia.

## Phase 4 — Verify
- [x] T14 Kiểm tổng (02/11): `php -l` sạch mọi file BE mới/sửa; 13 route gọi thật qua HTTP kernel (NV 13): meta, list all (6.916) / index, show 7041·7047·7045·7034, id lạ 404, source-data 14574·14581, print, lịch sử, list PGV — đều đúng mã; compile 17 file FE + 4 file PGV/menu OK; bộ grep skill sạch
  - ⚠️ CHƯA mở trình duyệt; CHƯA upload S3 thật; CHƯA gửi thông báo thật; `check_serial` / `check_product_export` FE chỉ đọc code; 4 quyền chưa `permission:sync` thật
  - Lỗi ERP giữ nguyên có chủ ý (user chốt): serial lắp đặt `is_serial` reset khi đổi SL, "Công khoán chính" bỏ công BH khi có SC/BD, nhãn "Không duyệt" như ERP
  - ⚠️ `WrAssignTaskForm.vue` đang lẫn sửa đổi chưa commit của #11978 (cuộc trò chuyện khác) — commit thì tách đúng phần

- [x] T15 Test trình duyệt (03/11, user yêu cầu): Playwright local 127.0.0.1:3000, NV 13 (DNS Admin) + token NV 1010 cho Sửa/Xóa; request GHI phát lại qua HTTP kernel trong transaction rồi ROLLBACK (script `scratchpad/br/`), không để lại dữ liệu (max id 7047 trước/sau)
  - Danh sách: 6.916 dòng; vào màn / tìm / làm mới / 20 dòng / sort mã asc→desc / trang 2 — mỗi thao tác đúng 1 request; Xuất Excel tải được (6.923 dòng); In: >2.000 dòng báo chặn, lọc 8 dòng in đủ letterhead + bảng
  - Tạo 5 loại PGV (14574 BH/SC, 14580, 14307, 14581 lắp đặt, 14559): form lên đủ; tích "Đã hoàn thành" cập nhật tổng công (BH 0→0.3; lắp đặt 60.41); thiếu ảnh khi có SP 100% → nhảy tab ảnh + lỗi inline; dòng P3 trống → "Bắt buộc phải nhập"
  - Upload S3 thật OK (2 ảnh, 200, thumbnail hiện); Lưu và gửi duyệt → popup đúng câu → 200 "Tạo phiếu nhập kết quả thành công." status 2; Lưu nháp → status 1; về danh sách
  - Sửa 6573 (NV 1010, Không duyệt) → 200 "Chỉnh sửa phiếu nhập kết quả thành công." về status 1; Xóa → popup + 200 "Xóa thành công."; Sửa phiếu không phải mình / đã duyệt → 403 → trang 404 (đúng canEdit ERP)
  - Không duyệt 7047 từ danh sách: lý do trống báo inline, nhập lý do → 200 "Không duyệt thành công."; chi tiết 7047 đủ nút Duyệt kết quả (mở tab ERP `wr_approve_results/create?wr_import_result_id=7047`) / Không duyệt / Quay lại
  - Không lỗi console / API ngoài 403 có chủ đích
  - ⚠️ Ảnh CŨ của ERP (path `/uploads/wrImportResult/...`) ở local hiện ô biểu tượng: URL ghép đúng `ERP_URL` nhưng máy local không có file (erp.test 404) — cần xem trên dev/prod
  - ⚠️ Rollback không trả lại AUTO_INCREMENT → id 7048–7071 bị nhảy cóc (mã PNKQ local nhảy số), không ảnh hưởng dữ liệu; S3 còn 4 ảnh test `test-pnkqpng-*`
  - Câu hỏi mở: chỗ ký bản in danh sách ghi "Người lập" (chép ERP) — đổi "Người tạo" không?

## Phase 5 — Duyệt kết quả (gộp vào màn PNKQ, KHÔNG màn riêng — user chốt 03/11)
- [x] T16 Khảo sát luồng Duyệt kết quả ERP (`WrApproveResultsController`, `wr_approve_results/*`, downstream) → `khao-sat-C-duyet-ket-qua.md`
  - (03/11) PDKQ = dòng `wr_assign_tasks` có `parent_id` (không có bảng `wr_approve_results`), bảng con = bảng con PGV; 1 cấp duyệt (BKS/refuseToAccount/delete chết); 3 nút Lưu(3)/Duyệt HĐ(1 chờ hạch toán)/Duyệt lắp đặt-GVK(2); 14 quirk + 11 câu hỏi chốt; ước lượng ~11-12 ngày công.
- [x] T17 Chốt với user (03/11): chế độ duyệt trong PNKQ (trang con approve) · sửa 5 lỗi sai dữ liệu · Lưu nháp + Duyệt + Không duyệt · bỏ 3 ô ghi chú không lưu; các câu còn lại theo khuyến nghị khảo sát
- [x] T18 Cập nhật design.md + spec mục 11
- [x] T19 BE: `WrApproveResultSourceService` — `GET /{id}/approve-data` (PNKQ 2 → dữ liệu nguồn; PNKQ 5 → PDKQ nháp) + khối "Kết quả duyệt" trong show
  - (03/11) Port create + getForShowImportResult + mapImportResult (mặc định CK đề xuất / CK duyệt y JS ERP) và edit + getForShow; 403/404/409. Show thêm `approve_result` + cờ `is_can_continue_approve`, `is_can_reject` (cả danh sách). Contract: spec 11.1.
- [x] T20 BE: `WrApproveResultRequest` + validate (serial, `hasProductExport` bản duyệt, ngày bàn giao, trần CK duyệt)
  - Port nguyên ERP (rule ghi đè giữ), câu ngày bàn giao nguyên văn, `status` ∈ 1/2/3, 5 khoá nguồn lấy từ PNKQ/PGV; `checkValidateSerial` dùng lại; `hasProductExport` bản duyệt ở `WrApproveResultStoreService` (trả `data: string[]`).
- [x] T21 BE: `WrApproveResultStoreService` — store/update PDKQ (mã PDKQ, bảng con, 3 nhánh status, ATP + serial progress, HĐ / YC lắp đặt / serial, summary, is_assign, lịch sử) + sửa 5 lỗi
  - + `WrApproveResultSerialService` (insertSerial, syncSerial, updateContract, updateAssemblyRequest, getReportDetailData2/3 rút gọn). Khoá PNKQ + 409 chặn 2 PDKQ. Sửa (a)(b)(c)(d) ở đây, (e) ở reject.
- [x] T22 BE: Không duyệt mở rộng cho PNKQ 5 (xoá PDKQ nháp) + notifier (KT kho chờ hạch toán, người tạo đã duyệt) + route/middleware
  - `reject()` nhận PNKQ 2/5 (`canRejectResult`), nhánh nháp: ATP → Không duyệt, xoá PDKQ + 14 bảng con (kể cả revenue_costs), PGV 8 → 2. Notifier `notifyApproved` (`[PNKQ] Đã duyệt`), `notifyWaitingAccounting` (`[PNKQ] Chờ xử lý` → "Kế toán kho" cùng công ty). Route `GET /{id}/approve-data`, `POST|PUT /{id}/approve` + `dueConfig:Duyệt kết quả công việc,manager` (đã có trong HRM — bản `checkDueConfigsManager`); KHÔNG checkPermission (quyền kiểm ở service, quyền chưa sync).
- [x] T22b Sửa 5 lỗi tương ứng bên ERP (user bổ sung 03/11) — ERP `develop_02` ⊂ gop_db, file sạch trước khi sửa, chưa commit, `php -l` OK
  - `app/Http/Controllers/Customercare/WrApproveResultsController.php`: :963-966 (a) update `canEdit()`; :985-988 (b) `only` thêm summary/work_price/performent_work; :1412-1413 (c) `$product_warranty->services`; (d) bỏ 3 `dd($e)` ở catch store (~878, trả "Có lỗi xảy ra!") / update (~1600) / unApprove (~2051); :1678-1684 (e) unApprove kiểm quyền (PNKQ 2/5 + quyền duyệt + cùng công ty); :2038-2043 PGV 8 → 2 trước xoá PDKQ
  - `app/Model/Customers/WrAssignTask.php:2274-2275` `deleteAll()` xoá thêm `WrAssignTaskRevenueCost`
  - CHƯA chạy thử ERP trên trình duyệt (chỉ `php -l`).
- [x] T22c (03/11, user chốt "như ERP") Không duyệt PNKQ 5 chỉ người tạo phiếu duyệt nháp (+ quyền duyệt, cùng công ty); cờ `is_can_reject` show + danh sách khớp; serial rỗng giữ y ERP
  - `WrImportResultService::canRejectResult($result, $approve)`; smoke mỗi tài khoản 1 tiến trình, rollback: NV13 tự Lưu nháp 7047 → `is_can_reject`/`is_can_continue_approve` true → Không duyệt 200 (PNKQ 6, PGV 2, PDKQ xoá); NV13 (có quyền, không phải người tạo) trên nháp ERP 3426 (của NV237) → cờ false, 403 "Không có quyền!". NV237 local chưa có quyền (quyền chưa sync) → 403 — chưa kiểm được ca "người tạo nháp thật của ERP" có quyền.
- [x] T23 BE smoke: 5 loại (HĐ SC, BH, PL, lắp đặt, GVK) × Lưu / Duyệt / Không duyệt trong transaction rollback, so số dòng bảng con với PDKQ ERP mẫu
  - Script `scratchpad/approve/smoke.php` (HTTP kernel, NV13, notifier giả, rollBack — max id `wr_assign_tasks` 14582 / `serials` 24983 trước = sau). 7031 HĐ SC / 7034 BH / 7025 PL → PDKQ 1 Chờ hạch toán, 7047 lắp đặt / 7020 GVK → 2 Đã hạch toán; Lưu → PNKQ 5 + PGV 8, Duyệt → 3 + 3; POST lần 2 → 409; Lưu → Không duyệt → PNKQ 6, PGV 2, PDKQ + con xoá hết; nháp ERP thật 7246 (PNKQ 3426) Không duyệt xoá sạch. Bảng con cùng bộ bảng với PDKQ ERP mẫu (HĐ 14578: products/services/costs/executors; BH 14491: products/costs/executors; lắp đặt 14542: assembles/p3/executors; GVK 14582: revenue_costs/executors). Lỗi: thiếu / sai định dạng ngày bàn giao, CK > trần (lắp đặt, P3), status 4, NV1010 403, PUT sai trạng thái 409, sửa nháp người khác 403.
  - CHƯA kiểm: gửi thông báo thật; nhánh sinh serial mới (PNKQ test đều có serial_id) + `updateContract` cộng SL thực tế (chạy không lỗi, chưa đối chiếu số); `check_product_export` bản duyệt; BD / hàng bán thêm (không có PNKQ chờ duyệt loại này); smoke summary dựng tay (FE T24 port getter 45 khoá); PUT nháp 3426 bị `check_serial` chặn (dữ liệu thật, y ERP). 1 ca "Không duyệt NV1010" ra 200 khi chạy chung tiến trình nhiều user (cache quyền) — chạy riêng 403 đúng.
- [x] T24 FE: `_id/approve.vue` + chế độ `approve` của form/bảng (CK đề xuất đọc, CK duyệt sửa, Ngày bàn giao) + `wrApproveResultBuild.js` (summary 45 khoá, payload)
  - (03/11) Gộp vào `WrImportResultForm.vue` bằng `mode="approve"` (không nhân bản): khoá mảng approve-data đổi sang tên form PNKQ (`assembly`→`product_assembly`, `work_p3`→`works`, `merchandises`→`item_extends`; lỗi 422 BE map ngược). 5 bảng (`Device/Assembly/Maintain/P3Work/RevenueCost`) thêm prop `mode` mở cột "CK duyệt" (sửa, trần, phát `quota-input`) + CK đề xuất đọc. Đầu phiếu: link PNKQ / HĐ-phiếu BH (HRM) / YC lắp đặt (ERP) + Ngày bàn giao bắt buộc (rỗng ⇒ hôm nay như getter ERP); bỏ Ghi chú; tab Chấm công / Ảnh / hàng bán thêm chỉ đọc; khối "II - Tổng công định mức" 2 cột đề xuất / được duyệt theo loại.
  - `wrApproveResultBuild.js` port `WrApproveResult*`: summary = getter ERP (42 khoá thật — ERP khai trùng `total_warranty_approve`, "45" là ước), `sum_amount_rate_effort` / `performent_work` / chỉ số nhân sự, `decideApproveStatus` (Lưu 3 · HĐ 1 · lắp đặt-GVK 2 · ép 2), payload contract 11.1, `validateApproveForm` = BE.
  - Test payload FE qua HTTP kernel trong transaction rollBack (`scratchpad/apr/run.php`, NV13, max id `wr_assign_tasks` 14582 / `serials` 24983 trước = sau): 7031 HĐ SC / 7034 BH / 7025 PL / 7047 lắp đặt / 7020 GVK × (Lưu → nạp lại approve-data mode edit → dựng lại payload → PUT Duyệt) và (Duyệt thẳng) đều 200; summary 42 khoá; 4 cột công: 7031 1.72/1.72/0/0 · 7034 0/0/0.5/0.5 · 7025 1.5/1.5/0/0 · 7047 0.07/0.07/1.8/1.8 · 7020 0/0/0.4/0.4; performent 86/80/25/180/40 (công thức khớp PDKQ ERP 14578=138, 14541=110 — lắp đặt cộng 0 y ERP). 7034 BH (dòng chưa tick) + 7020 GVK tự ép status 2 "Đã hạch toán" (y ERP). Lưu → Không duyệt 7047: PNKQ 6, PGV 2, PDKQ xoá.
- [x] T25 FE: nút Lưu / Duyệt / Không duyệt + popup; nối danh sách + chi tiết (bỏ link ERP, "Tiếp tục duyệt" khi PNKQ 5); khối "Kết quả duyệt" ở chi tiết
  - Footer duyệt: Lưu (secondary `ri-save-3-line`, không hỏi) · Duyệt (primary `ri-check-line`, LUÔN `$confirm` — ép thì câu ERP "Phiếu không hoàn thành công việc…", còn lại nêu mã + hệ quả Chờ hạch toán / Đã hạch toán) · Không duyệt (`rejectImportResult` dùng chung). Lỗi: 422 inline (map khoá) + khoá lạ toast; `check_serial` toast (ERP duyệt không xoá serial); `check_product_export` popup Cảnh báo có sẵn; 423 `show_overdue_modal` → toast + popup NV quá hạn dùng chung; 409/404 toast câu BE; 403/500 interceptor. Xong → toast câu BE → chi tiết PNKQ (`markFormSaved` trước). `approve.vue` dùng `unsavedChangesMixin` như `edit.vue`.
  - Danh sách: "Duyệt kết quả"/"Tiếp tục duyệt" = `to: {id}/approve` (cờ `is_can_approve` / `is_can_continue_approve`), "Không duyệt" theo `is_can_reject`; chi tiết cùng cờ. Bỏ `openApproveResult` + `ERP_IMPORT_RESULT_PATHS`. Chi tiết: khối "Kết quả duyệt" chỉ đọc (`WrImportResultApproveResultSection.vue`, từ `approve_result`).
  - Verify: compile 20 file (vue-template-compiler + babel) OK; render SSR (vue-server-renderer, dữ liệu thật) form duyệt 5 loại + nháp 7047 + chi tiết 7045 (đã duyệt) / 3426 (nháp ERP) không warning, đủ cột CK duyệt / Ngày bàn giao / khối Kết quả duyệt.
  - CHƯA kiểm: mở trình duyệt (bố cục, colspan, datepicker, popup, cảnh báo chưa lưu); bảo dưỡng + hàng bán thêm (không có PNKQ chờ duyệt loại này — chỉ test hàm); `check_product_export` / `check_serial` / 423 chỉ đọc code. Lệch có chủ ý: ô CK trống báo "Bắt buộc phải nhập" + vượt trần báo đỏ (ERP lấy lại CK đề xuất / tự kẹp); trần CK duyệt BH/SC = min(ĐM × SL tính công, ĐM) cho khớp BE; `performent_work` chia 0 ⇒ 0. PGV "Xem phiếu duyệt kết quả" (`wrAssignTaskLinks.approveResultShow`) vẫn trỏ ERP — ngoài phạm vi.
- [x] T26 Verify trình duyệt (03/11, Playwright local NV 13, ghi phát lại trong transaction rồi rollback — dữ liệu nguyên: max `wr_assign_tasks` 14582, 5 PNKQ vẫn status 2)
  - Danh sách 7047 → "Duyệt kết quả" → `/7047/approve` → Duyệt (popup xác nhận) → 200 "Duyệt kết quả thành công." PDKQ 2 → về chi tiết
  - 7031 HĐ SC Lưu → 200 "Lưu phiếu duyệt kết quả thành công." PDKQ 3 / PNKQ 5; CK trống → toast + "Bắt buộc phải nhập"; CK 999 → lỗi vượt định mức; cảnh báo chưa lưu khi Quay lại (gõ phím thật) OK
  - Form duyệt 7034 / 7025 / 7020 tổng công khớp BE smoke (0.5 / 1.5 / 0.4); chi tiết 7045 khối "Kết quả duyệt" đủ; 3426 (nháp của NV khác) chỉ còn Quay lại
- [x] T27 (user báo 03/11) Dòng lỗi ô số trong bảng bị căn phải, chữ cách xa icon → `WrImportResultForm.vue` style chung: `td .v2-error, td .v2-error__text { text-align: left }` (không sửa V2BaseError dùng chung); đã chụp lại OK
- [x] T28 (user yêu cầu 03/11) Tab "File ảnh đính kèm" dùng khối dùng chung `V2BaseAttachmentSection` (khuôn HĐ dịch vụ / Báo giá CSKH) thay `WrImportResultGallery` tự dựng (đã xoá file): `upload-url = upload-galleries?kind=construction|handover`, `upload-field="files[]"`, đuôi + 5MB y ERP; `setGallery()` nhận cả mảng; dấu * bắt buộc ẩn ở màn chỉ xem. Không sửa BE / component chung. Trình duyệt (rollback): lỗi bắt buộc hiện trong khối, upload S3 200 cả 2 loại, payload đúng URL, chi tiết 7047 hiện 3+3 ảnh cũ ERP dạng lưới
  - Chưa kiểm: thông báo thật, popup check_product_export / check_serial bản duyệt, BD + hàng bán thêm (không có phiếu chờ duyệt), ERP sau khi sửa 5 lỗi chưa chạy trình duyệt ERP
- [x] T29 (user hỏi 03/11 "ảnh cũ không xem được dung lượng à?" → chốt làm) Cột Dung lượng cho ảnh ĐÃ LƯU: BE `GET /wr-import-results/{id}/attachment-sizes` (route + `WrImportResultController::attachmentSizes` khuôn `HandoverAcceptanceRecordController` + `WrImportResultService::galleryUrls()` — 404 / 403 `canView`, URL qua `publicUrl()` khớp `detail()`) gọi hàm chung `BillPaymentAttachmentService::sizes()` (HEAD song song, 5s, lỗi bỏ qua); FE `WrImportResultForm.vue` computed `gallerySizesUrl` (có `id` mới gọi) → `:sizes-url` 2 khối. Không sửa hàm / component chung, không ghi dữ liệu, ERP không cần sửa.
  - Verify: `php -l` 3 file; API NV13: 7047/7046/7045 → 200, 999999 → 404; `sizes()` với 2 ảnh S3 thật → 97 B mỗi ảnh (0.2s). Trình duyệt: chi tiết 7047 + duyệt 7031 gọi `attachment-sizes` 200, tạo mới không gọi; giả ảnh S3 cho 7047 → cột Dung lượng hiện "97 B" cả 2 khối (`shots/S2_detail_s3.png`).
  - Lưu ý: 19.5k ảnh cũ đều là path `/uploads/...` ghép `ERP_URL`; local `erp.test:8080` không có file → 404 → ô trống (dev/prod phụ thuộc `ERP_URL` trỏ ERP thật). Mỗi khối tự gọi API 1 lần (2 request/trang) — hành vi của component chung.
- [x] T30 (user yêu cầu 03/11 "push tất cả code") Commit + pull --rebase (không conflict) + push: hrm-api `develop` a255904cf, hrm-client `develop` 44f138085 (gộp cả Biên bản bàn giao nghiệm thu vì dính file chung), ERP `gop_db` 5f5e2f3365 (5 lỗi Duyệt KQ). `php -l` / parse menu OK, `permission:sync --dry-run` thêm đúng 8 quyền PNKQ + BBBGNT.
- [x] T31 (user hỏi 03/11: dev-hrm `/9115/approve` không xem được ảnh) CHỈ KIỂM, không sửa code. API dev trả URL `https://dev-erp.dnsmedia.vn/uploads/wrImportResult/{construction|handove}/…` (ghép `ERP_URL` đúng) → server ERP dev 404 (cả dev-erp.eteksofts.com); file chỉ có trên ERP thật `erp.eteksofts.com` (200). ERP cũ lưu ảnh ổ đĩa server ERP (`public/uploads`, `UploadController:82/139`), DB dev chép từ thật nhưng không chép `uploads` → ERP dev cũng hỏng ảnh, dung lượng trống. Đề xuất: chép `public/uploads` sang dev-erp, hoặc tạm đặt `ERP_URL` dev = erp.eteksofts.com. Ảnh mới upload từ HRM lên S3 không bị.
- [x] T32 (#11997, 03/11 — QA: nút "Nhập kết quả" ở danh sách PGV phải sang màn HRM, không về ERP) CHỈ KIỂM, không sửa code — đã sửa sẵn ở T13/T30 (hrm-client `44f138085`, push `origin/develop` 14:14 03/11): `wr-assign-tasks/index.vue` `getRowActions` "Nhập kết quả" `to: importResultCreateUrl(id)` → `/customer-care/wr-import-results/create?wr_assign_task_id=…`, "Xem phiếu nhập kết quả" → `/customer-care/wr-import-results/{id}` (ẩn khi chưa có phiếu); bỏ 2 nhánh `openErpOrWarn` ERP. Màn chi tiết PGV (`WrAssignTaskForm.vue`) cũng đã trỏ HRM.
  - Kiểm bản build dev-hrm.eteksofts.com: chunk màn PGV (chunk 989 → `9136ab0afd32c4da9be2.js`) có `wr-import-results/create`, không còn `wr_import_results/create` của ERP → dev ĐÃ có bản sửa. Ảnh QA chụp 15:57 nhiều khả năng trước lúc dev build xong / trình duyệt giữ bản cũ → nhờ QA Ctrl+Shift+R rồi test lại.
  - Kiểm lại 04/11 (user giao lại #11997): dev đã build bản mới hơn (chunk 989 → `44c84cbfee254d72e1fc.js`) vẫn có `wr-import-results/create?wr_assign_task_id=`, code local khớp → vẫn KHÔNG cần sửa code HRM. Phía ERP (`D:\laragon\www\erp`, gop_db) màn PGV vẫn cho nhập kết quả trên ERP — chưa chặn/chuyển hướng, chờ user quyết.
- [x] T33 (04/11, user hỏi: dev-hrm PGV `?type=all` bấm "Nhập kết quả" → 500 "Lấy dữ liệu không thành công", `GET source-data?wr_assign_task_id=18697`) CHỈ KIỂM, chưa sửa code.
  - Tái hiện trên dev bằng API (token DNS Admin): 18697 / 18696 / 18699 → 500, 18695 → 200. Log dev (`/api/v1/logs`, tải đuôi laravel.log bằng Range): `Attempt to read property "code" on null` tại `WrImportResultSourceService.php:102` (`$task->customer->code` — cố ý không guard "y ERP").
  - Nguyên nhân: `wr_assign_tasks.customer_id` (42247 / 277 / 232655) không có trong bảng `customers` của DB dev (model `Modules\Human\Entities\Customer` có SoftDeletes → xoá mềm cũng ra null). API chi tiết PGV dev cũng trả `customer_code = ''`; tìm mã `89THULA-1` (KH 277 ở local) trên dev ra rỗng. Local có đủ 277 / 42247 → local không lỗi. ⇒ bảng KH trên DB dev lệch so với phiếu giao việc (dữ liệu), cộng code không chặn null nên 500 thay vì mở form.
  - Đề xuất (chờ user chốt): (a) code: `optional($task->customer)->code ?? ''` ở dòng 102 (và rà `$row->product->product_type` dòng ~124 cùng kiểu) để form vẫn mở, tên KH lấy từ `customer_name` của PGV; (b) dữ liệu: nhờ người quản lý DB dev kiểm `customers` (thiếu bản ghi / bị xoá mềm). Không tự sửa dữ liệu.
- [x] T34 (04/11, user "ok sửa đi" — đề xuất (a) của T33) `WrImportResultSourceService::forDataImportResult` / `deviceRows`: chặn null `$task->customer` (mã KH = '') và `$row->product` / `$p->product` (product_type / group_id = null → is_serial false, worker_qty mặc định 1) — PGV mất KH / mất hàng hoá vẫn mở form Nhập kết quả thay vì 500. Không đụng dữ liệu, không sửa ERP.
  - Push (user yêu cầu 04/11): hrm-api `develop` `802d2694f` — chỉ commit file service này; WIP Biên bản bàn giao (13 file) stash → pull --rebase → pop, còn nguyên, chưa commit. Dev cần deploy lại BE mới hết lỗi.

- [x] T35 (#12005, 04/11 — QA: danh sách PNKQ) 5 lỗi: (1) thiếu bộ lọc Công ty – Phòng ban; (2) thêm cột Người cập nhật / Ngày cập nhật; (3) Người tạo / Người duyệt theo khuôn "Tên NV - Mã phòng" (list-page, #11566); (4) sort cột Số hợp đồng + Số phiếu Y/C; (5) nút Cấu hình cột sai khuôn (V2BaseIconButton lg → V2BaseButton secondary sm btn-icon)
  - BE `WrImportResultService`: lọc thêm `company_id` / `department_id` (cột của phiếu; `applyScope` vẫn bó phạm vi) · `meta()` trả `can_view_all_company` / `can_view_company` / `can_view_department` (từ `viewer()`) · `peopleNames()` join `departments` → `employeeAuditLabel()` "Tên - Mã phòng" (áp cả danh sách / in / xuất / khối Kết quả duyệt) · dòng thêm `updater_name` / `updated_at` (d/m/Y H:i) · sort `wr_contract_code` / `request_code` bằng `sortExpression()` (subquery khớp đúng logic `presentBase`) + `updated_at`. `ExportColumnRegistry` thêm 2 cột, controller độ rộng `updater_name`.
  - FE `wr-import-results/index.vue`: ô `org` `V2BaseCompanyDepartmentFilter` (khoá Bộ phận / NV, `inputCount: 2`, cờ quyền fail-closed từ meta) · 4 khoá org trong `initialStateForm` (bỏ part/employee khi gửi) · cột Người cập nhật / Ngày cập nhật (sau Ngày tạo, Ngày cập nhật sort được) + vào popup Xuất · Số HĐ / Số Y/C `sortable` · nút Cấu hình cột → `V2BaseButton secondary sm btn-icon` (khuôn Phiếu kế toán / list-page).
  - Verify: `php -l` 3 file · compile Vue (template + babel) · API NV13 qua HTTP kernel: meta 3 cờ true; sort Số HĐ / Số Y/C / Ngày cập nhật asc/desc đúng thứ tự; dòng ra "Nguyễn Văn Thản - HN_KTCN"; lọc công ty 1 → 6533 (6537 trong bảng, chênh 4 phiếu "Đang tạo" của người khác bị phạm vi ẩn — đúng), công ty 1 + phòng 50 → 4584 khớp. CHƯA mở trình duyệt (bố cục ô lọc, cấu hình cột cũ đã lưu có hiện 2 cột mới không).

### Checkpoint — 02/11/2026 (code xong, chờ test trình duyệt)
Vừa hoàn thành: T0–T14 (BE + FE trọn bộ, nối PGV, menu)
Đang làm dở: —
Bước tiếp theo: `php artisan permission:sync` local + gán 4 quyền cho role test → user mở trình duyệt test: PGV → Nhập kết quả → Lưu / Lưu và gửi duyệt (5 loại) → danh sách → chi tiết → Sửa → Xóa / Không duyệt; thử upload ảnh S3
Blocked:

- [x] Chốt sau Phase 1 (02/11, user: "cứ làm như erp cho tôi"): giữ y ERP (1) Không duyệt tính lại `wr_service_contracts.is_assign` cho MỌI PGV có HĐ (kể cả HĐ/PL — cột chỉ tab BH đọc); (2) `type=wait_approve_result` không có quyền duyệt = không bó phạm vi. Code đã đúng như vậy, không sửa gì.

- [x] T36 (#12006, 05/11 — QA: In danh sách PNKQ) (1) cột giãn không hợp lý; (2) "Người lập" dính sát tên người lập
  - Nguyên nhân (1): `WrImportResultPrintService::listTable()` đặt `width` px trên từng ô tiêu đề (tổng 1410px > khổ ngang ~1047px) + auto-layout → trình duyệt tự co theo nội dung: mã phiếu không có khoảng trắng chiếm chỗ, cột Khách hàng bị bóp. Sửa: `table-layout: fixed` + `<colgroup>` % (khuôn `PositionInventoryPrintService`), ô dài tự xuống dòng (`overflow-wrap: anywhere`)
  - Nguyên nhân (2): dòng trống `&nbsp;` nằm SAU tên nên không có khoảng ký. Sửa: chèn `<div class="signature-space">` 15px giữa "Người lập" và tên (khuôn #11918 `widenSignatureSpace`)
  - Verify: `php -l` OK; dựng HTML bằng dữ liệu thật (NV13) — `<colgroup>` 11 cột tổng 100%, bảng `table-layout: fixed`, khối ký: Người lập → signature-space 15px → tên. Chỉ sửa BE, không đụng CSS/component chung. CHƯA mở trình duyệt xem popup in.

- [x] T37 (#12007, 05/11 — QA: chi tiết PNKQ) 4 ý — sửa (1)(2)(4), ý (3) giữ nguyên theo user
  - (1) Bỏ thanh 3 tab → 3 khối `V2BaseFormSection` "Thông tin khách hàng" (giữ dòng Người tạo - Ngày tạo góc phải) · "Chấm công" · "File ảnh đính kèm" (khuôn PGV). Bỏ `V2BaseTabNavigation`, `activeTab`, `tabs`, `TAB_KEYS`; `revealErrors()` chỉ còn cuộn tới lỗi đầu tiên.
  - (2) Đầu cột "Đã hoàn thành" (Device / Maintain / Assembly / P3Work): chữ + ô tích chọn tất cả cùng 1 dòng (`.wr-ir-th-check` inline-flex nowrap trong style chung của form), cột 110 → 150px.
  - (4) 2 khối ảnh xếp chồng `col-12` thay vì `col-md-6` cạnh nhau → cột STT / Dung lượng của `V2BaseAttachmentSection` không bị bẻ dòng (như các màn khác dùng khối này). Không sửa component chung.
  - (3) "Thiếu nút + Công phụ tính P3" ở màn CHI TIẾT: ERP `form_show.blade.php:1073` có nút + nhưng dòng thêm bị khoá (`ng-disabled="show"`) và màn Xem không có nút lưu → nút vô tác dụng. HRM: nút "Thêm dòng" chỉ có ở Tạo / Sửa. User chốt 05/11: KHÔNG thêm ở chi tiết, trả lời QA.
  - Verify: compile 5 file (vue-template-compiler + babel) OK. CHƯA mở trình duyệt.

- [x] T38 (#12009, 05/11 — QA: màn Sửa PNKQ) 3 ý
  - (1) Khối ảnh không hiện STT + nút xoá sát viền: cùng gốc với #12007 ý 4 (2 khối ảnh `col-md-6` quá hẹp) → đã xử lý ở T37 (xếp chồng `col-12`), không sửa thêm.
  - (2) Sửa dữ liệu trong bảng không ghi lịch sử: trước chỉ theo dõi 5 cột đầu phiếu. Thêm `WrImportResultHistoryRows` (Services) dựng 12 khoá ẢO dạng BẢNG (entity-history §3b): thiết bị BH / SC · dịch vụ-vật tư của thiết bị · dịch vụ BD · vật tư BD · hàng lắp đặt · dịch vụ đính kèm · công phụ P3 · hàng hoá (SL bàn giao) · chấm công thực tế · ảnh công trình · ảnh biên bản bàn giao. `__key` khoá tự nhiên (bảng con xoá-ghi lại mỗi lần lưu), trùng thì `#n`; chấm công khoá id. Builder nạp BẢN GHI RIÊNG (không `load()` lên model đang lưu — hàm tính tiến độ đọc quan hệ của nó). `WrImportResultStoreService::update` chụp trước / sau, `catalogColumns` + `catalogDisplay` thêm khoá ảo (giữ ở property service, không gán model). Nhãn 12 khoá thêm vào `CatalogHistoryService::TABLES['wr_import_results']` (chỉ cấu hình, không sửa hàm chung).
  - (3) Khối "Ghi chú duyệt": user chốt 05/11 bỏ khỏi MỌI màn (cả chi tiết) — lý do Không duyệt chỉ xem ở Lịch sử (cả 2 nhánh `reject` / `rejectApproveDraft` đã ghi "Lý do: …" vào `catalog_histories`). Xoá khối ở `WrImportResultForm.vue`.
  - Verify: `php -l` 3 file; tinker trong transaction rollBack (max `catalog_histories` 1814 trước = sau) PNKQ 7047 (lắp đặt + P3 + ảnh) và 7010 (bảo dưỡng): sửa ghi chú P3 / tick lắp đặt / % BD / xoá 1 ảnh / thêm 1 công P3 → 1 dòng "Thay đổi thông tin" mỗi phiếu, nhóm đúng "… sửa thông tin / thêm mới / đã xóa", chỉ liệt kê ô đổi; snapshot không đổi → không ghi. Compile FE OK. CHƯA kiểm: chấm công (local không có dòng `wr_assign_task_timesheets` nào), thiết bị BH/SC + hàng hoá (không có PNKQ mẫu), luồng PUT thật qua form trên trình duyệt, hiển thị trong popup lịch sử.

- [x] T39 (05/11, chỉ check, không sửa code): ô tích "Đã hoàn thành" đầu cột bị disabled ở bảng "II. Danh mục thiết bị cần bảo dưỡng" + "B - I. Công việc phụ tính P3"
  - Kết luận: đúng thiết kế. Ô "chọn tất cả" khoá khi bảng rỗng: `WrImportResultMaintainTable.vue:29` `:disabled="readonly || !serviceCount"`, `WrImportResultP3WorkTable.vue:18` `:disabled="readonly || !rows.length"` (Device cũng vậy). Ảnh QA cả 2 bảng đều "Không có dữ liệu" → khoá. P3 bấm "Thêm dòng" là ô tự mở; bảng bảo dưỡng rỗng vì PGV 18705 không có dịch vụ bảo dưỡng.

- [x] (06/11, Redmine #12045) Duyệt xong → về danh sách; bỏ sort cột Trạng thái. Chi tiết ở `.plans/gop-db/phieu-yeu-cau-giao-viec-khac/plan.md` mục Fix bug #12045.

- [x] T40 (06/11, chỉ check, không sửa code): dev PNKQ 9114 (TPE.PNKQ.2026009114, PGV TPE.PGV.2026018152, PBH TPE.PBH.2026.008258) màn Duyệt bấm Lưu / Duyệt → toast "Không tìm thấy dữ liệu"
  - Tái hiện trên dev (Playwright, DNS Admin): `POST /9114/approve` → 404 `Không tìm thấy dữ liệu`; `PUT` cùng payload cũng 404 (lẽ ra 409) ⇒ nổ TRƯỚC store/update, ở `precheck()`. Log dev không có gì (404 không ghi log).
  - Nguyên nhân: `precheck` → `WrImportResultValidationService::checkValidateSerial` → `CustomerDeviceListService::forCustomer(978)` ném `ModelNotFoundException('customers')` (y ERP `firstOrFail`) vì **KH id 978 không tồn tại trong bảng `customers` trên dev**: approve-data / chi tiết PGV trả `customer_code` rỗng, `GET /assign/customers/978` 403 (KH mẫu id 34 → 200). Tên KH trên phiếu chỉ là chuỗi lưu sẵn ("CÔNG TY CỔ PHẦN VẬN TẢI THƯƠNG MẠI VÀ ĐẦU TƯ AN VIỆT").
  - Local: chạy store với PNKQ 7034 (BH) trong transaction rollBack → lưu OK ⇒ code đúng, lỗi do dữ liệu.
  - Đề xuất (chờ user): (a) dữ liệu — user chọn lại KH đúng cho PGV/PBH hoặc khôi phục KH 978 trên dev; (b) code — đổi câu 404 thành "Không tìm thấy khách hàng của phiếu (id 978) — vui lòng kiểm tra lại khách hàng" để lần sau đọc là hiểu.

## Fix #12139 — Tạo phiếu nhập kết quả từ "Phiếu giao việc được giao" (2026-11-12, @khoipv)
- [x] Bug 1: (*) y ERP `warranty_repair_import_results/form.blade.php` + `wr_approve_results/form.blade.php` — `WrImportResultForm.vue`:
      Phiếu giao việc, chứng từ nguồn (Phiếu YCGV khác / Hợp đồng / các số phiếu ở chế độ duyệt), Khách hàng, Người liên hệ;
      tiêu đề khối "File ảnh đính kèm *" (y tab ERP — bắt buộc thật của 2 khối ảnh vẫn theo `galleriesRequired`)
- [x] Bug 2: Quay lại không về được danh sách — vòng lặp: chi tiết PGV → Nhập kết quả → Quay lại về chi tiết PGV, chi tiết PGV
      lấy màn tạo PNKQ làm "nơi đi vào" → Quay lại về màn tạo… Sửa `wr-assign-tasks/_id/index.vue`: nhớ nơi đi vào thật theo id phiếu
      (biến cấp module), về từ màn `/customer-care/wr-import-results*` thì dùng lại nơi đã nhớ (không có → danh sách `?type=all`)
- [x] Bug 2 (đổi cách, user chốt "Quay lại cứ cho về màn trước đó"): bỏ cách nhớ theo id; chi tiết PGV (`_id/index.vue`) + Tạo PNKQ
      (`create.vue`) đi vào từ trong app → `backUrl = ''` → V2Footer `$router.go(-1)` (lùi 1 bước lịch sử); `WrAssignTaskForm.backTarget`
      bỏ `|| LIST_URL` để '' lọt xuống V2Footer. Mở thẳng link / tab mới / về từ màn Tạo PGV, 404 → vẫn về danh sách `?type=all`
- [x] Verify: compile OK (vue-template-compiler + babel). Chưa mở trình duyệt

## Fix #12146 — Màn Duyệt kết quả PNKQ (2026-11-12, @khoipv)
- [x] Ý 1: (*) bắt buộc y ERP `wr_approve_results/form.blade.php` — đã có sẵn từ #12139 (commit a899bc08b, 11:29 sau khi QA chụp 11:23, form dùng chung chế độ duyệt). Ô "SĐT người yêu cầu" QA khoanh nhưng ERP `form.blade.php:172` KHÔNG có `required-label` → giữ không *
- [x] Ý 2: bỏ in đậm tên dịch vụ ở bảng "I - Dịch vụ đính kèm" — `WrImportResultRevenueCostTable.vue` (áp cả Tạo / Sửa / Chi tiết, dùng chung bảng)
- [x] Ý 3: Lưu nháp phiếu duyệt → về danh sách (trước về chi tiết) — `WrImportResultForm.vue` submit duyệt luôn `$router.push(LIST_URL)`; sửa comment `_id/approve.vue`
- [x] Verify: compile 3 file (vue-template-compiler + babel). Chưa mở trình duyệt

### 2026-11-17 — #12189 QA: Quay lại ở chi tiết PGV / Phiếu nhập KQ không về được danh sách
Nguyên nhân: chi tiết PGV "Quay lại" = lùi 1 bước lịch sử (#12139), chi tiết Phiếu nhập KQ lại PUSH `from.fullPath` →
DS → PGV → (link) Phiếu nhập KQ → Quay lại push PGV → Quay lại lùi về Phiếu nhập KQ → push PGV … vòng lặp mãi.
- [x] `wr-import-results/_id/index.vue`: vào từ trong app → `backUrl = ''` (V2Footer go(-1)) như PGV; vừa lưu ở Sửa/Duyệt hoặc mở thẳng link → vẫn về danh sách
- [x] Kiểm compile template + babel; chưa mở trình duyệt. CHƯA commit.

## Tài liệu SRS / HDSD / Testcase (04/12/2026) @khoipv
Khuôn chép: `../phieu-giao-viec/` (chỉ đọc). Output phẳng trong thư mục này, ảnh `pnkq_shots/` (icons/, uml/, _capture/).
- [x] Đọc code FE `pages/customer-care/wr-import-results/**` + BE `WrImportResultService` / Controller / Notifier, quyền Catalog
      (`customer_care.phieu_nhap_ket_qua.view` 3 mức Phòng ban / Công ty / Tổng công ty; `.approve` cùng công ty; `.create` chỉ khai ERP)
- [x] Chụp ảnh dev-hrm (DNS Admin) chỉ đọc: chặn mọi request ghi, 3 lượt chạy — bị chặn 0 / lọt 0; không bấm nút ghi nào.
      Ảnh giả lập trên trình duyệt: 42_validate, 42b_validate_p3, 47_approve_validate, 14b_reject_error (câu lỗi gán theo code);
      43_confirm_send, 48_confirm_approve (gọi hộp xác nhận đúng câu code rồi bấm Hủy). Không dùng ảnh local. Đã xóa file đăng nhập
- [x] `gen_srs.py` → `SRS - Phiếu nhập kết quả.docx`: 121 trang, 14 chức năng (8 có UC), Phần 4 BR-01..BR-12, Phần 5 10 màn (bảng 4 cột);
      đo mỗi chức năng ui ≥ 11, ev ≥ 4, evch ≥ 868, intro ≥ 1374 — đạt
- [x] `gen_hdsd.py` → `HDSD_Phieu nhap ket qua.docx`: 21 trang, 13 phần, khuôn gọn PhieuHdsd
- [x] `gen_testcase.py` → `testcase.xlsx`: 209 TC, 15 nhóm, P0 86 (41%), check_tc phieu 0 lỗi
- [x] `gen_checklist.py` → `Đối chiếu checklist.xlsx`: Testcase 250 có / 74 N/A; SRS 128 có / 35 N/A (dòng 161 N/A theo khuôn Drive)
- Lệch design / nghi lỗi (chưa sửa): lối vào `type=wait_approve_result` thiếu quyền Duyệt hoặc `type` lạ không giới hạn phạm vi; Tạo PNKQ
  BE không kiểm quyền / người thực hiện; chi tiết vài phiếu Không duyệt (9116, 9113, 9105) trên dev trả 500, FE trắng trang không báo;
  Không duyệt từ Chờ duyệt giữ PGV ở Đã nhập kết quả (giữ như ERP); letterhead In danh sách theo công ty người in; comment Service
  nhắc đặc cách Super admin nhưng code không có; design cũ ghi 4 quyền seeder type 24 + duyệt link ERP — code nay Catalog + duyệt ngay trong HRM

### Checkpoint — 04/12/2026 11:27
Vừa hoàn thành: bộ tài liệu SRS + HDSD + Testcase + Đối chiếu checklist màn Phiếu nhập kết quả
Đang làm dở:
Bước tiếp theo: user/QA review tài liệu; quyết định có sửa các nghi lỗi ở trên không
Blocked:

## Rà soát HRM vs ERP sau khi user dùng thật (2026-12-11, @khoipv) — chỉ check, chưa sửa code
Pull mới nhất hrm-api / hrm-client / erp (gop_db). Loại trừ phần Duyệt kết quả (PDKQ). So từ luồng nhỏ → lớn.
- [x] Xóa — KHỚP ERP (7 bảng con, 5 nhánh ATP, PGV → Đang giao); HRM thêm khoá dòng / 409 / 403 / lịch sử
- [x] Không duyệt (PNKQ 2) — KHỚP (6 nhánh ATP, is_assign, thông báo người tạo); "cùng công ty" theo CurrentCompany (quy chuẩn HRM) ≠ ERP công ty hồ sơ
- [x] Danh sách + Chi tiết — khớp phạm vi / lọc / cột / cờ; LỆCH: (1) công ty đang thao tác vs công ty hồ sơ (chờ user chốt); (2) ô lọc Người tạo / Người duyệt thiếu NV đã nghỉ (ERP `all_status=1`, HRM `$store.state.employees`) → lỗi
- [x] Nạp form Tạo/Sửa — LỖI: `wrImportResultBuild.js:226` xoá trắng serial dòng BH/SC/lắp đặt không có serial_id; ERP `WrImportResultProduct.blade.php:12-14` gán `_serial` (không setter) ⇒ thực tế GIỮ serial PGV (DB ERP 630 dòng giữ / 6 trống). Lệch có chủ ý chưa ghi spec: vượt trần báo đỏ thay vì kẹp; ĐM/hệ số dịch vụ BD = 1 khi PGV 0
- [x] Lưu tạo mới — khớp; lệch nhẹ: `finishPercent()` (wrImportResultBuild.js:71-74) ép % trống → 0, ERP lưu NULL (dịch vụ BD + vật tư); người nhận thông báo chờ duyệt theo vai trò tại công ty phiếu (spec ghi "y ERP")
- [x] Lưu sửa — khớp dữ liệu ghi; khác: HRM chặn 403 người không phải người tạo (09/12, spec mục 9 còn ghi giữ lỗ quyền); lỗ giữ y ERP: `status` chỉ `required` (PUT status=3 thành Đã duyệt), update không khoá dòng
- [x] ERP đổi sau port: 85f3350188 isOfHrmContract (HRM không cần); serial 5c97d860f2 / b858ce7c10 thuộc Duyệt; 9323072f2b đếm SL SC có PGV đời cũ — HRM `WrAssignTaskRemainingService::repairProcessQty` CHƯA theo (ảnh hưởng tạo PGV, ngoài PNKQ)
- [x] User chốt 11/12: "sửa lại cho giống ERP hiện tại, trừ mục 5 (công ty)" →
  - [x] Serial form Tạo giữ serial PGV (`wrImportResultBuild.js` finishProduct)
  - [x] Ô lọc Người tạo / Người duyệt có NV đã nghỉ (meta `resigned_employees` + `keepLockedOptions`) — tinker: 530 NV, 27 phiếu lọc được
  - [x] % dịch vụ BD / vật tư chưa tick ô trống → `''` (NULL) — `finishPercentPayload()`
  - [x] Port ERP 9323072f2b vào `WrAssignTaskRemainingService` (repairProcessQty + dịch vụ SC + legacyTaskIdsOfContract)
  - [x] `status` giữ `required` như ERP (không thêm `in:1,2` — "giống ERP hiện tại")
  - [x] Spec mục 12 (đính chính lệch có chủ ý + các sửa đợt này)
  - Verify: `php -l` 2 file; compile FE 2 file (vue-template-compiler + babel); so ERP ↔ HRM SL "đã làm" dòng SC + dịch vụ SC trên toàn bộ HĐ local: 7.674 giá trị, 0 khác (131 HĐ có PGV đời cũ; 6 dòng SC đổi số nhờ bản port). CHƯA mở trình duyệt.

### Rà lần 2 (11/12/2026) — sửa 2 lệch logic theo ERP (user chốt "chỉ quan trọng logic")
- [x] Ô "Đã hoàn thành" đầu cột (BH / SC `WrImportResultDeviceTable`, BD `WrImportResultMaintainTable`, P3 `WrImportResultP3WorkTable`): trạng thái RIÊNG `headerCompleted` (mặc định chưa tick, không suy từ dòng) như ERP `ng-model form.product_*_completed / work_completed` → bấm luôn đảo ô rồi áp cho mọi dòng. Trước: suy từ dòng ⇒ đã tick hết thiết bị mà bấm để tick nốt dịch vụ/vật tư thì BỎ tick toàn bộ. Lắp đặt giữ đồng bộ dòng (ERP `setAllAssemblyCompleted`). Áp cả chế độ duyệt (ERP wr_approve_results cũng ng-model riêng)
- [x] CK đề xuất P3 vượt ĐM công → KÉO VỀ ĐM (ĐM trống = 0) như setter ERP `WrImportResultWork` (cả khi đổi ĐM), bỏ báo đỏ — `WrImportResultForm.vue` onWorkApproveInput / onWorkEffortInput
- Verify: compile 4 file. CHƯA mở trình duyệt
- Lệch giao diện ghi nhận, không sửa (user: chỉ quan trọng logic): bấm đúp quanh $confirm, upload 1 tệp/lần, luôn hỏi xác nhận gửi duyệt, P3 2 số lẻ, CK dịch vụ đính kèm xoá trắng hiện trống, link thông báo chờ duyệt mở chi tiết
