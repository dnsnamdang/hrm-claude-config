# Khảo sát luồng xuất hàng HĐ bán HRM (loại 20 / 21 / 22) — 26/11/2026 (CHỈ ĐỌC)

Câu hỏi user: "luồng xuất hàng đã chạy toàn bộ các phiếu trên HRM được chưa?"

Code đọc bằng `git archive origin/gop_db` (không đọc working tree):
- hrm-api `origin/gop_db` = `c83b2f0ef` (26/11 12:00) · hrm-client `origin/gop_db` = `fb15260f1` · ERP TanPhatDev `origin/gop_db` = `0a425ab7a9`
  (đã gồm 2 commit Phase 29 chặn server `5454d3c177`, `0a425ab7a9`).
- Chỉ đọc code. KHÔNG chạy thử, KHÔNG truy vấn DB prod/local. Ô nào ghi "chưa kiểm" là chưa lần hết / chưa chạy.

Viết tắt: YCXH = Yêu cầu xuất hàng (`product_export_requests`), ĐNXK = Đề nghị xuất kho (`warehouse_export_requests`),
PXK = Phiếu xuất kho (`warehouse_exports`), PXH = Phiếu xuất hàng (`product_exports`), PNL = phiếu nhập lại (PXK bị không duyệt).
Đường dẫn HRM: `api/` = `hrm-api/Modules/Assign/...` trừ khi ghi khác; `fe/` = `hrm-client/pages/...`. ERP: `TanPhatDev/app/...`.

---

## 1. Bảng theo bước

Ký hiệu: ✅ làm được trên HRM · ⛔ HRM KHÔNG có · 🔓 ERP vẫn làm được (không chặn ở server) · 🔒 ERP đã chặn · ⚠️ chỗ hở / lệch

### 1.1 YCXH

| Thao tác | 20 (hàng con) | 21 (hàng cha) | 22 (quà KM) | ERP |
|---|---|---|---|---|
| Lập | ✅ từ HĐ: `POST contracts/{id}/export-requests` (Routes/api.php:953 → ContractController:634 `storeExportRequest`, chỉ người lập HĐ + `can_export`) và từ màn YCXH `POST product-export-requests` (api.php:783 → ProductExportRequestController:1586, `CREATABLE_TYPE_IDS` có 20/21 — Entities/Warehouse/ProductExportRequest.php:126-127) → Service `createFromContract` (ProductExportRequestService:903). FE `fe/finance/product-export-requests/create.vue`, `fe/assign/contracts/components/ContractExportRequestModal.vue:181` | như 20 | ✅ CHỈ từ HĐ: `POST contracts/{id}/promotion-export-requests` (api.php:955 → `createFromContractPromotion` ProductExportRequestService:993). 22 không nằm trong `CREATABLE_TYPE_IDS` ⇒ màn YCXH độc lập không lập được (đúng thiết kế). FE `ContractPromotionExportModal.vue:276` | 🔒 ERP `store` rule `type in:1..19,99` (ProductExportRequestsController:408) không nhận 20/21/22 |
| Sửa nháp | ✅ `PUT product-export-requests/{id}` (api.php:795 → controller:2293, `canEdit` = nháp + người tạo) · FE `_id/edit.vue` | ✅ | ✅ (rulesForType nhánh 22 — controller:1822) | 🔓⚠️ ERP `canEdit()` (Model/Warehouse/ProductExportRequest.php:2564) KHÔNG loại 20/21/22 ⇒ người tạo mở `productExportRequest.edit` + `update` (controller:945) trên ERP được. Chưa kiểm hậu quả (ERP update dựng lại dòng, không biết `hrm_contract_product_id` / `hrm_contract_promotion_gift_id`) |
| Gửi duyệt | ✅ status 2 qua store/update (+409 vượt hạn mức / thiếu mốc Phase 32: controller:1646-1680) | ✅ | ✅ (kiểm `can_export`, kho KM, SL quà còn lại) | — |
| TP / BGĐ duyệt (Phase 32, HĐ thiếu mốc, status 10/11) | ✅ có route `switch-board-of-manager` / `manager-approve` (api.php:801-804) + nút ở `ProductExportRequestForm.vue:4732/4742`. ⚠️ **Nghi lệch, chưa chạy thử**: route gắn `checkPermission:finance.xuat_hang_vuot_han_muc_cong_no_truong_phong.approve` / `..._ban_giam_doc.approve`, trong khi thiết kế Phase 32 + `canManagerApprove` (Entity:484-489, 513-518) dùng quyền duyệt HĐ ⇒ TP/BGĐ chỉ có quyền duyệt HĐ có thể bị 403 ở middleware. Test `ProductExportContractMissingBaseTest` chỉ gọi hàm model, không qua route | như 20 | Không áp (Phase 32 chỉ 20/21 — controller:1654) | 🔓⚠️ ERP `canManagerApprove/canBoardOfManagerApprove` (Model:2702/2714) xét quyền vượt hạn mức công nợ, không rẽ HĐ HRM ⇒ người có quyền ERP duyệt được phiếu 20/21 ở 10/11 theo luật ERP. ERP `managerApprove()` (controller:1379) không kiểm `can*` nào trước khi đặt status 2 |
| Không duyệt (kế toán kho) | ✅ `POST /{id}/reject` (api.php:798 → controller:2357) | ✅ | ✅ | 🔓 ERP `deny` (controller:1740) cũng làm được (`canDeny` không loại HĐ HRM) — cùng kết quả (về Đang tạo) nhưng không ghi lịch sử HRM |
| Huỷ / Xoá nháp | ✅ cancel (api.php:796) / destroy | ✅ | ✅ | 🔓 ERP `cancel`/`destroy` (controller:1807/1838) làm được cho nháp của chính mình |

### 1.2 ĐNXK

| Thao tác | 20 | 21 | 22 | ERP |
|---|---|---|---|---|
| Lập từ YCXH (= "duyệt" YCXH) | ✅ `POST product-export-requests/{id}/warehouse-export-requests` (api.php:788 → WarehouseExportRequestController:876, `assertCanApprove`: Kế toán kho + YCXH 2 + không xuất thẳng + cùng công ty). Chép `hrm_contract_product_id` (Service `createFromExportRequest` :144). FE `fe/finance/warehouse-export-requests/create.vue:468` | ✅ | ✅ (kho = kho KM của YCXH, chép `hrm_contract_promotion_gift_id`) | 🔓⚠️ **ERP vẫn lập được**: nút "Tạo đề nghị xuất kho" ở danh sách (ProductExportRequestsController:315-317) + màn xem (`product_export_requests/show.blade.php:1010-1012`) không rẽ HĐ HRM; `WarehouseExportRequestsController@store` (:206, kiểm `$parent->canApprove()` :310) không chặn 20/21/22. ERP `syncProducts` (Model/Warehouse/WarehouseExportRequest.php:797) không chép 2 cột khoá dòng HĐ/quà |
| Sửa nháp / gửi thủ kho | ✅ `PUT warehouse-export-requests/{id}` (api.php:849 → controller:546) · FE `_id/edit.vue` | ✅ | ✅ | 🔓⚠️ ERP `edit/update` (:156/:437, `canEdit` = nháp + người tạo) làm được; `update` gọi `syncProducts` (xoá–tạo lại dòng) ⇒ **mất `hrm_contract_product_id` / `hrm_contract_promotion_gift_id`** của ĐNXK lập trên HRM |
| Huỷ nháp | ✅ `POST /{id}/cancel` (api.php:850) · FE `_id/index.vue:411` | ✅ | ✅ | 🔓 ERP `cancel` (:726) làm được |
| Thủ kho **Không duyệt** ĐNXK | ⛔ HRM không có route/nút (nhóm route api.php:827-852 không có deny; `WarehouseExportRequestService` không có hàm deny) | ⛔ | ⛔ | **BẮT BUỘC ERP**: `warehouseExportRequest.deny` (:650, `canDeny` = thủ kho + status 2) |
| Gộp / tách ĐNXK | Không có chức năng gộp/tách ĐNXK ở ERP lẫn HRM. "Xuất ghép/tách" là loại 9/10 riêng (join/split_export_requests), không áp cho 20/21/22 | — | — | — |

### 1.3 PXK

| Thao tác | 20 | 21 | 22 | ERP |
|---|---|---|---|---|
| Lập từ ĐNXK (thủ kho), chọn vị trí/lô | ✅ `POST warehouse-export-requests/{id}/warehouse-exports` (api.php:846 → WarehouseExportController:149, `assertCanCreate` :430 = ĐNXK 2 + thủ kho kho đó) · FE `fe/finance/warehouse-exports/create.vue:256` | ✅ | ✅ | 20/21 🔒 (WarehouseExportsController `create` :296 redirect HRM, `store` :309-312 `rejectHrmContractPxk`). **22 🔓⚠️ ERP vẫn lập được** — `isHrmContractExportType()` chỉ {20,21} (Model/Warehouse/ExportModel.php:86-89); ERP có chép khoá quà (WarehouseExportsController:1107-1125) nên PXH HRM vẫn khớp quà, và PXH có dự phòng tra quà (api Services/ProductExportService.php:239-318) |
| Phiếu lấy hàng | ✅ xem + in (`GET /{id}/pick-data`, `print-data`; FE `_id/pick.vue`). Khác ERP: HRM không bắt phân công người lấy (`pick_finished`) trước khi xuất kho — chưa kiểm có cố ý không | ✅ | ✅ | ERP `pick`/`printPick` (:1425/:1452) làm được mọi loại |
| Xuất kho / gửi (trừ tồn) | ✅ `PUT warehouse-exports/{id}` (api.php:889 → controller:195 → `updateAndSend`) · FE `_id/edit.vue` | ✅ | ✅ | 20/21 🔒 (`edit` :242 redirect, `update` :743 chặn). 22 🔓 |
| Không duyệt PXK (kế toán kho) | ✅ `POST /{id}/deny` (api.php:891 → controller:257: status 2 **hoặc 7**) · FE `_id/index.vue:253` | ✅ ⚠️ | ✅ (22 đã chốt PXH ⇒ khoá: Service `deny` :516 `isPromotionPostedLocked`) | 🔓 ERP `deny` (:1471) làm được mọi loại; `canDeny` (Model/WarehouseExport.php:1127-1141) chỉ khoá 22 đã chốt. ⚠️ **20/21: sau khi PXH Hoàn tất, PXK ở 7 (ProductExportService:425) vẫn Không duyệt được ở CẢ HRM lẫn ERP** ⇒ nhập lại → xuất lại ⇒ xuất + hạch toán 2 lần (đã ghi ở design-phase38 §11, chưa sửa) |
| Huỷ PXK nháp | ✅ `POST /{id}/cancel` (api.php:890) | ✅ | ✅ | 🔓 ERP `cancel` (:1946) làm được (cùng điều kiện nháp + người tạo) |
| PNL (nhập lại sau Không duyệt) | ✅ `POST assign/warehouse-reimports` (api.php:898) · FE `fe/finance/warehouse-reimports/create.vue:200` | ✅ | ✅ | 🔓 ERP `warehouseReImport.store` (WarehouseReImportsController:116) làm được |
| Xuất lại | ✅ `POST /{id}/re-export` (api.php:892) · FE `_id/re-export.vue:224` | ✅ | ✅ | 20/21 🔒 (:1526/:1541). 22 🔓 |
| Chuyển kho từ ĐNXK | Không áp (chỉ loại 5 cùng thủ kho) | — | — | 🔒 20/21 (WarehouseTransfersController:42-64, :172); 22 bị chặn gián tiếp bởi `canCreateTransfer` (đòi loại 5) |

### 1.4 PXH + hạch toán

| Thao tác | 20 | 21 | 22 | ERP |
|---|---|---|---|---|
| Lập PXH từ PXK — Hoàn tất | ✅ `POST warehouse-exports/{id}/product-exports` (api.php:875 → ProductExportController:864 → `createFromWarehouseExport` Service:138). FE `fe/finance/product-exports/create.vue` (nút "Gửi duyệt" = status 1 Hoàn tất, :601) | ✅ | ✅ | 🔓⚠️ **ERP `ProductExportsController@store` (:283) KHÔNG chặn 20/21/22** (chỉ kiểm `$parent->canApprove()` :511). Chỉ có link danh sách/màn xem trỏ sang HRM (WarehouseExportsController:166-170, `warehouse_exports/show.blade.php:489`). ERP không có nhánh hạch toán 20/21/22 (grep `HRM_CONTRACT_TYPES` trong Model/Warehouse/ProductExport.php: không có) ⇒ lập trên ERP sẽ bỏ qua posting HRM, nhập cha tự động, cộng `exported_qty` quà — chưa chạy thử |
| PXH xuất thẳng từ YCXH | ✅ `POST product-export-requests/{id}/product-exports` (api.php:793 → controller:1299 → Service:559) | ✅ | Không áp (22 `is_export_direct = 0`) | 🔓⚠️ ERP nút "Tạo phiếu xuất hàng" ở YCXH (ProductExportRequestsController:318-320, show.blade:1015-1017) + `store` theo `canProductExport` (Model:2667) không chặn 20/21 |
| **PXH Lưu nháp → hoàn tất sau** | ⚠️ HRM cho Lưu nháp (status 3, `create.vue:597`) nhưng **HRM không có sửa / hoàn tất PXH nháp** (nhóm route api.php:854-870 chỉ index/show/print; FE `product-exports` chỉ `create.vue` + `_id/index.vue` xem) | ⚠️ | ⚠️ | **BẮT BUỘC ERP** để hoàn tất PXH nháp: `productExport.edit/update` (:198/:1075, không chặn HRM; `canApproveProductExportWhenEdit` đòi PXK 7 — HRM đã đặt 7 khi lưu nháp, Service:425) ⇒ hoàn tất trên ERP = hạch toán theo ERP, không chạy luồng HRM |
| Hạch toán | ✅ `ProductExportPostingService::postAccounting` (:65): 20 chỉ Nợ 1541/Có 1561 (`costAccountingProduction` :939) | ✅ 8 cụm, giá vốn Có 155 (kho lắp ráp) / Có 1561 (`costAccountingContractSale` :914) | ✅ chỉ giá vốn Nợ 632/Có 1561 (:361) | — |
| Giá vốn FIFO, trừ tồn kế toán | ✅ `WarehouseExportAccountingService::updateWarehouse` (gọi ở Service:452 / :802) | ✅ | ✅ (kho KM) | — |
| Bốc xếp | ✅ `postArrangeDeliveryAccounting` (Service:462) | ✅ | ✅ | — |
| YCXH sau PXH Hoàn tất | ⚠️ ở **9 Đang hạch toán** mãi — không có nhánh finalize cho 20/21 (Service:425-540 / :800-865; mọi chỗ đặt 5 Đã hạch toán: Service:1169/1234/1412/1586/1636/1672/1737 đều thuộc loại khác) | ⚠️ như 20 | ✅ → 5 (`finalizeContractPromotionExport` :1609 → `finalizeRequestPosted` :1626) + cộng `exported_qty` quà | ERP thì đuôi chung `updateWarehouse` đặt 5 |
| Huỷ PXH đã chốt | ⛔ không có ở HRM lẫn ERP (không route cancel PXH) | ⛔ | ⛔ (design-phase38 §10b "Huỷ PXH 22 ⇒ trừ `exported_qty`" — grep không thấy code trừ) | — |

### 1.5 Nhánh phụ

| Nhánh | Trạng thái | Ghi chú |
|---|---|---|
| Nhập cha tự động (loại 20) + PXH 21 tự động | ✅ HRM `ContractParentImportService::createParentImport` (:43) gọi trong cùng giao dịch Hoàn tất PXH 20 (ProductExportService:469 / :816): nhập Nợ 155/Có 1541 (`createImport` :194) + PXH 21 Hoàn tất 8 cụm (`createAutoSale` :278) | Điều kiện: mỗi công ty phải có "Kho lắp ráp hợp đồng" (lệnh `assign:ensure-contract-assembly-warehouses`, app/Console/Commands/Assign/EnsureContractAssemblyWarehousesCommand.php) — chưa kiểm prod đã chạy lệnh chưa. Thiếu kho ⇒ rollback cả lần hoàn tất PXH con. PXH con lập trên ERP / ĐNXK lập trên ERP thì thiếu `hrm_contract_product_id` ⇒ fallback gán dòng cha đầu tiên cùng mã (:96-106) — sai khi 2 dòng cha trùng mã |
| Xuất bán cha loại 21 lập tay | ✅ chuỗi 1.1–1.4 | — |
| Khách trả hàng (Nhập bán trả lại, loại nhập 4) — 21 | ⚠️ **Có màn HRM nhưng không chọn được nguồn**: nguồn HĐ HRM đòi YCXH 21 status 5 (hrm-api `Modules/Finance/Entities/ProductImportRequest/ProductExportRequest.php:130-132`), mà YCXH 21 không bao giờ lên 5 (xem 1.4). Chưa đối chiếu DB (plan nhap-ban-tra-lai-hd21 dòng 54 từng phải sửa tay status 8→5 để test) | ERP: luồng trả của ERP không nhận 21 (`SALE_RETURN_EXPORT_TYPES` không có 21) |
| Khách trả — 20 / 22 | Không áp (20 không bán cho khách; 22 và 15 đều không thuộc `SALE_RETURN_EXPORT_TYPES` — khớp ERP) | — |
| Vận chuyển (Phiếu YC vận chuyển, bốc xếp) | ✅ HRM `fe/finance/delivery-requests` + `DeliveryRequestService::CONTRACT_SOURCES` có HĐ HRM (hrm-api Finance/Services/DeliveryRequestService.php:43) | Chưa chạy thử với YCXH 20/21/22 |
| Chuyến xe gắn PXK | ✅ `GET warehouse-exports/trip-options` + `trips` khi lưu PXK | — |
| Đề nghị điều chuyển | Không áp cho 20/21/22 (chỉ loại 5/6/7) | — |
| Hoá đơn VAT / lắp đặt | Chưa khảo sát | — |

---

## 2. Kết luận

**Chưa chạy trọn trên HRM.** Đường chính "YCXH → ĐNXK → PXK → PXH Hoàn tất → hạch toán (+ nhập/xuất cha tự động cho 20)"
đi hết được trên HRM cho cả 20/21/22, NHƯNG:

Bước vẫn **bắt buộc qua ERP** (HRM không có màn/API):
1. Thủ kho **Không duyệt ĐNXK** (ERP `warehouseExportRequest.deny`).
2. **Hoàn tất PXH đã Lưu nháp** (HRM cho lưu nháp nhưng không có sửa/hoàn tất ⇒ chỉ còn ERP `productExport.update`, hạch toán theo ERP, bỏ qua luồng HRM).

Bước **HRM có nhưng không chạy được**:
3. **Khách trả hàng HĐ 21**: YCXH 20/21 kẹt ở 9 sau PXH Hoàn tất ⇒ popup nguồn (lọc status 5) không ra phiếu.
4. (Nghi, chưa chạy thử) TP/BGĐ duyệt YCXH 20/21 thiếu mốc (Phase 32) có thể 403 do route đòi quyền vượt hạn mức công nợ.

## 3. Chỗ hở (ERP vẫn cho làm mà lẽ ra chỉ HRM)

| # | Chỗ hở | File:dòng ERP | Hệ quả |
|---|---|---|---|
| H1 | Lập ĐNXK cho YCXH 20/21/22 | ProductExportRequestsController:315-317, show.blade:1010-1012, WarehouseExportRequestsController@store :206/:310 | ĐNXK không có khoá dòng HĐ / quà (`syncProducts` Model:797) |
| H2 | Sửa ĐNXK nháp do HRM lập | WarehouseExportRequestsController@update :437 → `syncProducts` | Xoá khoá `hrm_contract_product_id` / `hrm_contract_promotion_gift_id` |
| H3 | Lập PXH từ PXK 20/21/22 (gọi thẳng POST) | ProductExportsController@store :283 (chỉ link UI trỏ HRM) | Bỏ qua hạch toán HRM, nhập cha tự động, cộng quà |
| H4 | PXH xuất thẳng YCXH 20/21 | ProductExportRequestsController:318-320, show.blade:1015-1017, ProductExportsController@store | Như H3 |
| H5 | Sửa/hoàn tất PXH nháp 20/21/22 | ProductExportsController@edit :198 / @update :1075 | Như H3 — và đây là đường duy nhất hiện có (mục 2.2) |
| H6 | PXK loại 22 lập/sửa/xuất lại trên ERP | `isHrmContractExportType()` ExportModel.php:86-89 chỉ {20,21} | ERP có chép khoá quà nên ít rủi ro hơn 20/21, nhưng vẫn lệch "chỉ HRM" |
| H7 | Sửa YCXH nháp 20/21/22 trên ERP | Model ProductExportRequest:2564 `canEdit`, controller update :945 | Chưa kiểm hậu quả với dòng HĐ / quà |
| H8 | TP/BGĐ duyệt YCXH 20/21 theo quyền ERP | Model:2702/2714; `managerApprove` :1379 không kiểm quyền | Vượt luật Phase 32 (quyền duyệt HĐ) |
| H9 | Không duyệt PXK 20/21 sau khi PXH đã chốt (cả HRM lẫn ERP) | ERP Model WarehouseExport:1127-1141; HRM WarehouseExportController:257 | Nhập lại → xuất lại ⇒ xuất + hạch toán 2 lần |
| H10 | Không duyệt YCXH / huỷ / xoá nháp / PNL / huỷ PXK nháp trên ERP | các controller ERP tương ứng | Cùng kết quả với HRM, chỉ thiếu lịch sử HRM — rủi ro thấp |

## 4. Chưa kiểm xong
- Không chạy thử bất kỳ ca nào; không đếm phiếu 20/21/22 trên prod (số phiếu nháp PXH, YCXH 20/21 đang ở 9, kho lắp ráp đã tạo chưa).
- Hậu quả cụ thể khi ERP lưu PXH / sửa YCXH loại 20/21/22 (form JS ERP có mở được loại này không, hạch toán ERP ghi gì).
- Quyền thực tế TP/BGĐ trên prod cho mục 2.4.
- Hoá đơn VAT, yêu cầu lắp đặt, báo cáo tồn/công nợ theo HĐ HRM.
