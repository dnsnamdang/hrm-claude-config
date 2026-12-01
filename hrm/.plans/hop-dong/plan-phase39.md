# Phase 39 — Luồng xuất HĐ HRM chạy trọn trên HRM — Implementation Plan (user "làm" 26/11)

Spec: `HRM/.plans/hop-dong/design-phase39-luong-xuat-tron-hrm.md` (§2 hạng mục H-A…H-H, §6 user chốt Q1–Q5 — ĐỌC §6 TRƯỚC, nó thắng §4).
Khảo sát hiện trạng file:dòng: `HRM/.plans/hop-dong/khao-sat-luong-xuat-hang-hrm-2611.md`.
Worktree: `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-p39-luong-xuat/{hrm-api,hrm-client,TanPhatDev}`, nhánh `gop_db-p39-luong-xuat-tron-hrm` (từ origin/gop_db: api 04eccfcbe · client f2695a6b7 · ERP 1aff446848).

## Global Constraints
- KHÔNG migration, KHÔNG ghi DB ngoài PHPUnit trên rehearsal (`export DB_DATABASE=hrm_erp_rbac_rehearsal DB_DATABASE_SECOND=hrm_erp_rbac_rehearsal DB_DATABASE_TPE=hrm_erp_rbac_rehearsal`), KHÔNG mã quyền mới (dùng mã sẵn có; cần mã mới ⇒ dừng báo).
- KHÔNG push / merge / deploy. Commit được trên nhánh riêng khi task xong + review sạch (controller commit). Không stash/checkout nhánh khác.
- Port ĐÚNG nghiệp vụ ERP (trạng thái trước/sau, ai được làm, câu lỗi, lịch sử, thông báo) — dẫn file:dòng ERP. Lần tới gốc trước khi kết luận.
- Quy ước HRM/CLAUDE.md + skill button-convention, modal-popup, entity-history, erp-to-hrm-screen: V2Base*, popup V2BaseModal, `$confirm`, "Xóa/Hủy", nút ẩn không disable, cờ `is_can_*` BE trả + fail-closed, BE rethrow ValidationException, cấm N+1, `CurrentCompany::id()`.
- Không đổi hành vi loại phiếu ngoài phạm vi; mỗi thay đổi dùng chung nhiều loại phải có test hồi quy các loại bị ảnh hưởng.

## Task 1: Chốt PXH đồng bộ trạng thái như ERP + khoá huỷ / Không duyệt sau chốt (HRM) — Q3, Q4, H-F
hrm-api `Modules/Assign/Services/ProductExportService.php` (createFromWarehouseExport / createFromProductExportRequest / các finalize*) + WarehouseExportService / WarehouseExportRequestService / ProductExportRequestService (deny/cancel):
- Khi PXH Hoàn tất (mọi loại HRM tạo PXH): PXK → 1 Đã hạch toán, ĐNXK → 4 + is_complete, YCXH → 5 — đúng như ERP `ProductExport.php:1241-1255, :1876-1882` (đọc ERP để biết điều kiện: SL đủ? xuất thẳng? loại nào giữ trạng thái khác như luồng nhập 14/16/17) — gồm YCXH 20/21 (H-C). Lịch sử trạng thái ghi như khuôn logStatusChanged hiện có.
- "Đang xuất" (exportingQtyByGift, comboInFlightQtyByRow, SL còn được xuất HĐ…) không đếm phiếu đã chốt.
- Khoá: PXK/ĐNXK/YCXH đã có PXH chốt ⇒ không Không duyệt / không huỷ (BE 422 câu rõ + cờ `is_can_*` false); gom điều kiện thành method entity (mở rộng `WarehouseExport::isPromotionPostedLocked` thành điều kiện chung).
- Test PHPUnit: từng loại HRM đang tạo PXH (liệt kê loại trong report) — chốt ⇒ đúng trạng thái 3 tầng; Không duyệt/huỷ sau chốt ⇒ 422; trước chốt vẫn làm được; 20/21/22 + hồi quy Phase4*/ContractPromotion*/ContractExportProgress*.

## Task 2: Thủ kho "Từ chối" ĐNXK trên HRM — mọi loại đã port (Q1, H-A)
BE route + service + quyền (mã ERP tương ứng `warehouseExportRequest.deny` — tra Catalog), port ERP `WarehouseExportRequestsController@deny :650` + model: trạng thái sau (ĐNXK → Đang tạo? YCXH → Đang lập đề nghị?), hoàn SL (loại 14: HRM không cộng `warehouse_exported_qty` lúc gửi ⇒ không trừ; 9/10; 7 — xử lý riêng theo ERP), lịch sử, thông báo người lập. FE: nút "Từ chối" màn chi tiết ĐNXK (+ danh sách? theo skill list-page:244 phủ quyết chỉ ở chi tiết) + popup lý do (V2BaseModal). Test từng nhóm loại.

## Task 3: Sửa + Duyệt hoàn tất PXH "Đang tạo" trên HRM (Q2, H-B)
Port ERP `ProductExportsController@edit/update :1075` (Lưu = 3, Lưu & Duyệt = 1): BE update PXH nháp + approve đi ĐÚNG finalize HRM (hạch toán, nhập cha tự động loại 20, cộng exported_qty quà 22, đồng bộ trạng thái Task 1). FE màn Sửa PXH (khuôn form tạo PXH hiện có — tái dùng) + nút Duyệt ở chi tiết/danh sách theo cờ. Áp mọi loại HRM cho lưu nháp hiện nay (kiểm loại nào). Test.

## Task 4: Route duyệt YCXH Phase 32 chấp nhận 1 trong 2 mã (H-D)
`Modules/Assign/Routes/api.php:801-804`: `checkPermission:<mã vượt hạn mức>|<mã duyệt HĐ tương ứng>`; điều kiện thật vẫn ở canManagerApprove/canBoardOfManagerApprove. Test qua ROUTE (không gọi model): chỉ có quyền duyệt HĐ ⇒ 200; không mã nào ⇒ 403; HĐ hãng/ YCXH thường vẫn như cũ.

## Task 5: ERP chỉ xem với loại 20/21/22 + khoá sau chốt (H-E, H6, Q4 phía ERP)
TanPhatDev: `isHrmContractExportType()` thêm 22 (kiểm hệ quả nút PXK 22); chặn server + ẩn nút H1 (lập ĐNXK), H2 (sửa ĐNXK nháp), H3/H4 (lập PXH từ PXK/YCXH), H5 (sửa/hoàn tất PXH nháp), H7 (sửa YCXH nháp), H8 (duyệt YCXH 20/21 trên ERP; managerApprove không kiểm quyền); khoá Không duyệt PXK/ĐNXK/YCXH đã có PXH chốt (mọi loại — như HRM Task 1). Câu báo "Phiếu thuộc hợp đồng HRM — thao tác trên HRM." php -l; ca thử tay.

## Task 6: Playwright + review tổng
FE Task 2/3: e2e mới + chạy lại bộ liên quan (warehouse-export-requests, product-exports, contracts-*). Review tổng cả nhánh 3 repo.

## Task 7: Port phần ghi phiếu lấy hàng PXK sang HRM (Q6)
Port ERP `WarehouseExportsController@pick/printPick` (ghi index / người lấy / chuyến xe vào `tmp_warehouse_export_lot_details`, mọi điều kiện + quyền + lịch sử như ERP) vào HRM (`pick.vue` + `pick-data` hiện chỉ xem/in): BE route ghi + FE thao tác chọn người lấy / chuyến xe / in. Áp mọi loại PXK HRM đã port (chủ trương: đưa sang HRM được thì đưa). Test + Playwright.

## Ràng buộc deploy (review Task 5 I2)
ERP Task 5 CHỈ deploy SAU khi HRM có Task 2 (Từ chối ĐNXK) + Task 3 (Sửa/Hoàn tất PXH nháp) + Task 7 (ghi phiếu lấy hàng) — nếu không, thủ kho mất thao tác ở cả 2 bên.
**Bổ sung (final review 26/11):** ERP Task 5 chỉ deploy SAU khi TOÀN BỘ Phase 39 hrm-api + hrm-client đã lên TPE — còn phụ thuộc Task 4 (H8 chặn duyệt TP/BGĐ trên ERP; thiếu Task 4 thì YCXH kẹt 10/11), Task 8 + 9 (thủ kho không có Kế toán kho), và link ERP → HRM (hrm-client).

## Task 8: Thủ kho xem ĐNXK của kho mình (Q8)
ĐNXK: phạm vi xem (scopedQuery / show / danh sách / chi tiết / edit-data / print) = quyền Xem hiện có OR là thủ kho của `warehouse_id` phiếu (cùng điều kiện ERP isWarehouseStocker; HRM đã có scopeWithIsStocker). Không mở quyền sửa/xoá cho thủ kho ngoài những thao tác ERP cho thủ kho. Test: thủ kho không có quyền Xem ⇒ thấy phiếu kho mình, không thấy kho khác (403/404); người có quyền Xem như cũ.

## Task 9: Thủ kho lập / gửi / sửa PXK không cần quyền Kế toán kho (Q9)
Route + service lập PXK từ ĐNXK, gửi PXK, sửa PXK nháp: điều kiện = quyền Kế toán kho (như cũ) OR thủ kho của kho phiếu (như ERP — dẫn ERP WarehouseExportsController create/store/update/send file:dòng). Không mở thao tác khác. Cờ `is_can_*` + nút FE "Tạo phiếu xuất kho" theo điều kiện mới (ẩn khi không được). Test: thủ kho không có Kế toán kho ⇒ lập/gửi/sửa được phiếu kho mình, kho khác 403; người có Kế toán kho như cũ; không ai ⇒ 403.

## Task 10: Phạm vi xem ĐNXK thêm 2 nhánh ERP canView (Q10)
`WarehouseExportRequestController::scopedQuery` thêm OR: (a) có quyền `accounting.truong_phong_ke_toan.approve` và phiếu không nháp (ERP :1033); (b) người lập YCXH nguồn (ERP :1036). Cập nhật golden finance_scope (chạy FinanceScopeConversionTest trên hrm_erp_rbac_test — hỏi user trước). Test từng nhánh.

### Checkpoint — 2026-11-29
ERP Task 5 xong: H8 user chốt phương án 2 (chỉ chặn 20/21/22, eb6b4c820f); merge vào ERP gop_db `a00edd60df`, tự deploy prod qua GitHub Actions (success). Phase 39 chạy cả HRM (prod 27/11) + ERP. Còn: kiểm tay phiếu 20/21 thật trên ERP prod.
