# Phase 39 — Luồng xuất hàng HĐ bán HRM (loại 20 / 21 / 22) chạy TRỌN trên HRM (DESIGN 26/11/2026, CHƯA code)

Nguồn: khảo sát `khao-sat-luong-xuat-hang-hrm-2611.md` (cùng thư mục) + thiết kế Phase 29 / 30 / 32 / 38.
Code đọc bằng `git archive origin/gop_db` (KHÔNG đọc working tree): hrm-api `c83b2f0ef` · hrm-client `fb15260f1` · ERP TanPhatDev `0a425ab7a9`
(fetch lại 26/11, cả 3 repo trùng commit lúc khảo sát).
Chỉ đọc code: KHÔNG chạy thử, KHÔNG truy vấn DB. Chỗ nào chưa lần hết đều ghi **"chưa kiểm xong"**.

Viết tắt như khảo sát: YCXH (`product_export_requests`) · ĐNXK (`warehouse_export_requests`) · PXK (`warehouse_exports`) ·
PXH (`product_exports`) · PNL (phiếu nhập lại). HRM: `api/` = `hrm-api/Modules/Assign/...`, `fe/` = `hrm-client/pages/...`.
ERP: `erp/` = `TanPhatDev/...`.

Bối cảnh dữ liệu (user báo): prod có **0 HĐ HRM, 0 phiếu 20/21/22, chưa có kho lắp ráp** ⇒ không cần chuyển / sửa dữ liệu cũ
cho 20/21/22. (Các loại phiếu khác đã lập trên HRM thì CÓ thể có dữ liệu — xem §5.)

---

## §0 Mục tiêu

- Mọi thao tác GHI của chuỗi YCXH → ĐNXK → PXK → PXH (+ PNL, xuất lại, nhập/xuất cha tự động) cho loại **20 / 21 / 22**
  làm được **trên HRM**, đúng nghiệp vụ ERP gốc (trạng thái trước/sau, người được làm, câu lỗi, lịch sử, thông báo).
- **ERP chỉ xem** 3 loại này: mọi nút ghi trên ERP ẩn / đổi thành link sang màn HRM, và **server ERP chặn** (gọi thẳng POST vẫn bị từ chối).
- Trạng thái sau khi chốt PXH khớp ERP (YCXH "Đã hạch toán", ĐNXK "Đã hạch toán", PXK "Đã hạch toán") để các màn phụ thuộc
  (trả hàng, tồn đang xuất, không duyệt PXK) chạy đúng.

**Không làm:** huỷ PXH đã chốt (ERP không có — §2 H-G, câu hỏi Q4); hoá đơn VAT / yêu cầu lắp đặt; quyết toán / thanh lý HĐ.

**Anti-goal (hỏng dù chạy được):** chặn ERP trước khi HRM có đủ thao tác thay thế (thủ kho mất đường "Không duyệt" ĐNXK);
đổi trạng thái sau chốt làm lệch số "đang xuất" / tồn bán được của loại khác.

## §1 Hiện trạng tóm tắt (chi tiết: khảo sát §1–§4)

Đường chính YCXH → ĐNXK → PXK → PXH Hoàn tất → hạch toán (+ nhập/xuất cha tự động cho 20) đi hết được trên HRM. Còn thiếu / lệch:

| # | Việc | Hiện trạng | Hạng mục |
|---|---|---|---|
| 1 | Thủ kho Không duyệt ĐNXK | HRM không có — bắt buộc qua ERP | H-A |
| 2 | Hoàn tất PXH đã Lưu nháp | HRM cho Lưu nháp nhưng không có Sửa / Hoàn tất — chỉ còn ERP `productExport.update` (hạch toán kiểu ERP) | H-B |
| 3 | YCXH 20/21 sau PXH Hoàn tất | kẹt ở 9 "Đang hạch toán" ⇒ màn trả hàng HĐ 21 không thấy phiếu | H-C |
| 4 | TP / BGĐ duyệt YCXH 20/21 thiếu mốc | route đòi quyền vượt hạn mức công nợ — **403 thật** (kết luận H-D) | H-D |
| 5 | ERP vẫn ghi được (H1–H8, H10) | chỉ chặn PXK 20/21 | H-E |
| 6 | Không duyệt PXK 20/21 sau khi PXH chốt | được cả HRM lẫn ERP ⇒ xuất + hạch toán 2 lần | H-F |
| 7 | Huỷ PXH đã chốt | không có ở cả 2 bên | H-G |
| 8 | Kho lắp ráp HĐ trên prod | chưa tạo | H-H |

**Phát hiện mới khi lần gốc (26/11) — gốc chung của #3, #6 và một lỗ ERP:**
ERP chốt PXH (`erp/app/Model/Warehouse/ProductExport.php:1241-1255` `updateWarehouse`, chỉ khi `status == 1`) làm 3 việc:
ĐNXK → **4** + `is_complete = true`; PXK → **1** + `handled_time`; (đuôi :1876-1882) YCXH → **5** + `is_completed`.
HRM `ProductExportService::createFromWarehouseExport` (api/Services/ProductExportService.php:423-445) chỉ đặt PXK → 7, ĐNXK → 7,
YCXH → 9 ở bước LẬP phiếu (cả nháp lẫn Hoàn tất), rồi khi Hoàn tất (:449-536) **không đưa PXK về 1, không đưa ĐNXK về 4,
không bật `is_complete`** (trừ loại 15/22 bật `is_complete` ở :484). Đã grep toàn hrm-api (`is_complete = true`, `handled_time`,
`STATUS_DA_HACH_TOAN` của PXK/ĐNXK, observer/boot của 3 model): không chỗ nào khác làm việc này.
Hệ quả (đọc code, chưa chạy thử):
- PXK ở 7 ⇒ `canDeny` HRM (WarehouseExportController:262) và ERP (Model/WarehouseExport.php:1139: status 2 hoặc 7) đều cho
  Không duyệt ⇒ H9.
- ERP `ProductExportsController@update` (:1075) **không kiểm `$object->status`**, chỉ kiểm PXK nguồn ở 7
  (`canApproveProductExportWhenEdit`, Model/WarehouseExport.php:1108-1114) ⇒ PXH HRM **đã Hoàn tất** vẫn có thể bị POST
  `productExport.update` status 1 trên ERP ⇒ `updateWarehouse` chạy lần 2 (trừ tồn + ghi sổ lần 2). UI ERP ẩn nút Sửa
  (`canEdit` = status 3, Model/ProductExport.php:1207) nên chỉ lộ khi gọi thẳng. Chưa chạy thử.
- ĐNXK `is_complete = 0` ⇒ các truy vấn "đang xuất" (`StockService.php:276-345`, `SellableStockReportService.php:358-368`
  lọc `is_complete != 1` + status ≠ 3/5) **vẫn đếm** ĐNXK của PXH đã chốt ⇒ "SL được xuất" / báo cáo tồn bán được trừ đôi
  (tồn kế toán đã trừ ở `updateWarehouse` + vẫn tính đang xuất). Áp cho 20/21 và cho mọi loại không phải 15/22 đã chốt trên HRM (xem §5).

---

## §2 Hạng mục

### H-A — Thủ kho "Từ chối" ĐNXK trên HRM

**ERP gốc** — `erp/app/Http/Controllers/Warehouse/WarehouseExportRequestsController.php:650-724` (route `POST warehouse_export_requests/{id}/deny`, web.php:1215):
- Ai: `canDeny()` = **thủ kho của kho phiếu** (`isWarehouseStocker($warehouse_id)`) + ĐNXK **Chờ duyệt (2)** (Model/WarehouseExportRequest.php:1056-1059).
  Không đủ ⇒ `"Không đủ quyền!"`.
- Bắt buộc `comment` (`required|max:255`, câu `"Bắt buộc phải nhập"` / `"Không được vượt quá 255 ký tự"`).
- Sau: ĐNXK `status = 3` (Đang tạo) + `comment`; YCXH nguồn → **7 Đang lập đề nghị** (`DANG_LAP_DE_NGHI`) +
  `syncBranchTransferRequestStatus(4)` (loại 7); riêng loại 14 trừ `firm_contract_tab_products.warehouse_exported_qty`.
- Thông báo: chuông cho **người lập ĐNXK** — `"<tên> vừa từ chối đề nghị xuất kho: <b><mã></b>"`, link màn xem ĐNXK; Redis
  `user_notification_<người lập>` + `thu_kho_only_<kho>`.
- Không ghi lịch sử (ERP không có). UI: nút đỏ "Không duyệt" + modal "Ghi chú duyệt" (show.blade.php:691-735), xong về
  danh sách thủ kho.
- Sau từ chối: người lập (kế toán kho) sửa ĐNXK ở "Đang tạo" rồi gửi lại thủ kho (ERP `canEdit` = status 3 + người tạo).

**HRM hiện có để dựa vào:** `WarehouseExportRequest::isWarehouseStocker()` (api/Entities/Warehouse/WarehouseExportRequest.php:186-200);
luồng sửa nháp + gửi lại thủ kho đã có (`updateDraft` :496-616 — gửi 2 ⇒ YCXH → 1 Đã đề nghị); `logStatusChanged` (:132);
cột `comment` đã hiện ở màn xem (`fe/finance/warehouse-export-requests/_id/index.vue:122`, Resource `comment`). Không cần cột mới.

**Thiết kế HRM**
- BE route `POST assign/warehouse-export-requests/{id}/deny` (nhóm api.php:827-852, đặt trước `GET /{id}`), **không** gắn
  `checkPermission` (quyền là "thủ kho của kho", không phải mã quyền — như ERP).
- Entity `WarehouseExportRequest::canDeny()` = `isWarehouseStocker()` + status 2 + (phạm vi loại — **Q1**).
  Resource thêm cờ `is_can_deny` (list + chi tiết, cùng hàm).
- Controller `deny($id, Request)`: validate `comment` `required|string|max:255` (422 dưới ô; câu "Vui lòng nhập lý do từ chối",
  "Lý do từ chối không được vượt quá 255 ký tự"); `!canDeny()` ⇒ **403** "Bạn không có quyền từ chối đề nghị xuất kho này."
- Service `WarehouseExportRequestService::deny($dnxk, $comment)` trong 1 transaction:
  ĐNXK 2 → 3 + `comment`; YCXH nguồn → 7 + `syncBranchTransferRequestStatus(TRANSFER_STATUS_DANG_DE_NGHI)`;
  lịch sử: ĐNXK "Thay đổi trạng thái" Chờ duyệt → Đang tạo, note = lý do (entity-history §3a/§4.1);
  YCXH "Thay đổi trạng thái" note "Tự động chuyển do thủ kho từ chối Đề nghị xuất kho <mã>".
  Loại 14 (nếu Q1 chọn mọi loại): HRM **không** cộng `warehouse_exported_qty` khi gửi ĐNXK (grep `WarehouseExportRequestService` /
  `WarehouseExportService`: không có; ERP cộng ở Model/WarehouseExportRequest.php:1017) ⇒ **không được trừ** như ERP — chưa kiểm xong
  loại 14 HRM có cộng ở chỗ khác không.
- Thông báo (theo ERP, khuôn skill `notification-convention`): gửi người lập ĐNXK, nội dung "<Tên NV> đã từ chối đề nghị xuất kho <mã>. Lý do: …",
  type/id mở màn xem ĐNXK HRM. (HRM `reject` YCXH hiện không gửi thông báo — controller:2353 — đây là lệch cũ, ghi §5.)
- FE `fe/finance/warehouse-export-requests/_id/index.vue` (#custom-actions của `V2Footer`, :241): nút
  `V2BaseButton primary status="danger"` **"Từ chối"** (skill button-convention: nhãn "Từ chối", icon `ri-close-circle-line`,
  thứ tự chính → phụ (In) → danger → Quay lại). Bấm ⇒ `$confirm({ danger, showInput, requiredInput, inputType: 'textarea',
  inputLabel: 'Lý do từ chối', textAccept: 'Từ chối' })` — đúng khuôn nút Từ chối PXK đang có (`fe/finance/warehouse-exports/_id/index.vue:240-262`);
  popup nhập lý do đã tính là hỏi, không hỏi lần 2. Xong: toast + `$router.push` về danh sách ĐNXK (HRM CLAUDE.md "Thao tác xong thì quay về
  màn danh sách"; ERP cũng về danh sách thủ kho). Lưu ý: nút Từ chối PXK hiện có chỉ `fetchData()` — lệch quy tắc, ghi §5, không sửa đợt này. 422 hiện lỗi; 403 interceptor chung đã báo.
  **Không** thêm nút ở cột hành động danh sách (button-convention: phủ quyết chỉ ở màn chi tiết).
- Màn sửa ĐNXK (`_id/edit.vue`): hiện khối "Lý do từ chối" chỉ đọc khi `comment` có giá trị (giúp người lập sửa đúng).

**Ảnh hưởng tầng khác (đọc code)**
- SL đang xuất kho: ĐNXK về 3 ⇒ `StockService` / `SellableStockReportService` bỏ khỏi "đang xuất" (lọc status ≠ 3) — giống ERP.
- Quà 22: `ContractPromotionService::exportingQtyByGift` (:375-420) — YCXH 7 + ĐNXK 3 rơi vào nhánh 1 (đếm theo YCXH) ⇒ vẫn giữ
  "đang xuất" đúng 1 lần. Dòng HĐ 20/21: `contractRemainingByLine` đếm YCXH chưa huỷ ⇒ không đổi.
- Khoá dòng HĐ / quà (`hrm_contract_product_id`, `hrm_contract_promotion_gift_id`) trên dòng ĐNXK giữ nguyên (không xoá dòng).

**Test:** PHPUnit — thủ kho đúng kho / không phải thủ kho (403) / sai trạng thái (403) / thiếu lý do (422); sau từ chối: ĐNXK 3 + comment,
YCXH 7, 2 dòng lịch sử, 1 thông báo; sửa lại + gửi lại ⇒ YCXH 1; quà 22 đang xuất không đổi tổng. Playwright: nút chỉ hiện cho thủ kho
ở status 2 (đo số nút trong DOM bằng tài khoản có / không là thủ kho), popup bắt buộc lý do, sau từ chối nút biến mất, màn sửa hiện lý do.

---

### H-B — PXH đang "Lưu nháp"

**ERP gốc:** PXH nháp = status 3. Sửa: `canEdit()` = status 3 + người tạo (Model/ProductExport.php:1207-1210, chỉ dùng để hiện nút ở
danh sách ProductExportsController:184); `edit()` (:198) **bỏ comment** kiểm `canEdit`; `update()` (:1075) **không kiểm status PXH**,
chỉ kiểm nguồn: PXK ở **7** + kế toán kho cùng công ty (`canApproveProductExportWhenEdit`, Model/WarehouseExport.php:1108-1114) hoặc
YCXH xuất thẳng ở 9 (`canApproveProductExport`, Model/ProductExportRequest.php:~2677). Hoàn tất (`status = 1`) ⇒ `updateWarehouse()` (:1481).
Không có huỷ / xoá PXH nháp.

**HRM hiện tại:** tạo được nháp từ PXK (`createFromWarehouseExport`, status mặc định = **3** nếu không gửi — ProductExportService.php:142),
từ YCXH xuất thẳng (`createFromProductExportRequest`) và từ phiếu ghép; FE `fe/finance/product-exports/create.vue:597-604`
("Lưu nháp" = 3, "Gửi duyệt" = 1 Hoàn tất). Không có route sửa (api.php:854-870 chỉ index/show/print), không có `edit.vue`.
Lưu nháp đã đặt PXK → 7, ĐNXK → 7, YCXH → 9 (:423-445) ⇒ phiếu nháp chỉ còn đường ERP `update` (H5).

**Phương án**
1. **Port Sửa / Hoàn tất PXH nháp lên HRM.** Route `GET assign/product-exports/{id}/edit-data` + `PUT assign/product-exports/{id}`;
   gate = PXH 3 + người tạo (ERP `canEdit`, HRM chặn ở server — ERP chỉ ẩn nút) + nguồn đúng trạng thái (PXK 7 / YCXH 9) + kế toán kho
   cùng công ty. Service: tách khối "dòng hàng + tổng tiền + chốt sức chứa kho kế toán" và khối "finalize" (:449-536, :800-865) của 3
   hàm create thành hàm dùng chung; update = xoá–dựng lại dòng + chạy finalize nếu status 1 (khuôn y như tạo trực tiếp). FE
   `_id/edit.vue` dùng lại form `create.vue` (tách component), mixin `unsavedChangesMixin`, nút Sửa ở màn xem + danh sách theo cờ
   `is_can_edit`. Lịch sử "Thay đổi thông tin" (details_rows). **Phạm vi lớn**: create.vue dùng chung cho mọi loại PXH HRM; làm cho
   20/21/22 thì phải làm luôn cho mọi loại (cùng form) hoặc rẽ nhánh. Ước ~3–4 ngày + test.
2. **Bỏ "Lưu nháp" cho 20/21/22** (khuyến nghị). BE: 3 hàm create từ chối status ≠ 1 khi loại ∈ {20,21,22} — 422
   `"Phiếu xuất hàng của hợp đồng HRM không lưu nháp, vui lòng bấm Hoàn tất."` (gắn `status`), và **không lấy mặc định 3** cho các loại
   này (thiếu `status` ⇒ 422). FE: ẩn nút "Lưu nháp" khi loại nguồn ∈ {20,21,22} (loại đã có trong payload `product-export-data`).
   Loại khác giữ nguyên (nháp loại khác hoàn tất trên ERP theo hạch toán ERP — đúng nghiệp vụ của loại đó). Không có dữ liệu nháp cũ
   (prod 0 phiếu). ~0,5 ngày.

**Đề xuất: phương án 2** (Q2). Lý do: kế toán lập PXH 20/21/22 từ PXK đã xuất kho xong, số lượng / kho kế toán đã cố định — giá trị
của nháp thấp; phương án 1 đụng form dùng chung nhiều loại, rủi ro cao. Dù chọn phương án nào, ERP vẫn phải chặn `productExport.update`
cho 20/21/22 (H-E, H5) vì lỗ "update không kiểm status" (§1).

**Ảnh hưởng:** PA2 — không còn PXK 20/21/22 kẹt ở 7 vì PXH nháp. PA1 — finalize lúc sửa phải gọi đúng các nhánh 20 (nhập cha tự động),
22 (`exported_qty` quà) và cascade H-C/H-F.

**Test (PA2):** PHPUnit 3 nguồn × 3 loại gửi status 3 / thiếu status ⇒ 422, status 1 ⇒ chốt như cũ; loại 14 vẫn lưu nháp được.
Playwright: form lập PXH từ PXK 20/21/22 không có nút "Lưu nháp" (đếm nút trong thanh hành động), từ PXK loại khác vẫn có.

---

### H-C — YCXH 20/21 lên "Đã hạch toán" (5) sau khi PXH Hoàn tất

**ERP gốc:** `ProductExport::updateWarehouse` (Model/ProductExport.php:1241-1255 + :1858-1882) — **mọi** loại, ngay khi PXH chốt:
ĐNXK → 4 + `is_complete`; PXK → 1 + `handled_time`; dòng YCXH cộng `exported_qty`; YCXH → **5** + `is_completed` (loại 6 → 14 Chờ duyệt nhập).
ERP **không** chờ đủ SL HĐ: 1 YCXH chỉ có 1 ĐNXK (unique `product_export_request_id`, xem ghi chú `WarehouseExportRequestService::cancel` :612-617)
⇒ 1 chuỗi ⇒ PXH chốt là YCXH xong. Loại tương tự 14 (HRM port `finalizeFirmContractExport` :1507-1600) và 22 (`finalizeRequestPosted` :1626) đều đặt 5 khi chốt.
"Đủ SL HĐ" là việc ở cấp HĐ (Phase 30 trạng thái dòng / thanh lý), không phải YCXH.

**Thiết kế HRM** — theo ERP: YCXH 20/21 → 5 **khi PXH Hoàn tất**.
- Thêm nhánh finalize cho 20/21 trong cả `createFromWarehouseExport` (sau :469) và `createFromProductExportRequest` (sau :816):
  gọi `finalizeRequestPosted($pxh, $ycxhId)` (đã có, :1626-1643 — đặt 5 + `is_completed` + lịch sử "Tự động chuyển do Hoàn tất Phiếu xuất hàng <mã>").
- **Không** cộng `product_export_request_details.exported_qty` cho 20/21 (giữ chốt Phase 29/30: SL xuất tính động theo `hrm_contract_product_id`;
  `dataForSaleReturnHrmContract` đọc `qty`, ghi chú Finance/Entities/ProductImportRequest/ProductExportRequest.php:313-318).
- PXH 21 tự động (`ContractParentImportService::createAutoSale`) có `product_export_request_id = null` ⇒ không có YCXH để đổi — đúng.
- Cùng chỗ: cascade ĐNXK / PXK theo ERP — xem H-F.

**Hệ quả màn trả hàng (Nhập bán trả lại, loại nhập 4):** nguồn HĐ HRM lọc YCXH 21 status 5 của chính người lập
(Finance/Entities/ProductImportRequest/ProductExportRequest.php:121-133) ⇒ sau sửa, phiếu 21 đã chốt **xuất hiện** trong popup nguồn.
⚠️ Dòng trả lấy SL = `qty` của dòng YCXH (`dataForSaleReturnHrmContract` :326-338), không phải SL thực xuất; ĐNXK HRM cho chọn bớt SL
(`contractLineSelection` :682) ⇒ có thể đề xuất trả nhiều hơn đã xuất. **Chưa kiểm xong** chốt chặn server `guardSaleReturnHrmContract`
(ProductImportRequestService.php:~1323) có giới hạn theo SL đã xuất không — kiểm khi code, nếu không có thì ghi §5 / sửa cùng đợt (hỏi).
- Phase 30 tab Xuất hàng: `requestStep` (ContractExportProgressService.php:333-349) 9 → bước 2, 5 → bước 3 "Đã hạch toán" ⇒ dòng thời gian
  hiện đúng hơn. Thẻ trạng thái dòng tính theo PXH, không đổi.
- `contractRemainingByLine` đếm YCXH chưa huỷ ⇒ 5 vẫn tính "đã yêu cầu" — đúng.

**Test:** PHPUnit — PXH 20 / 21 Hoàn tất (từ PXK và xuất thẳng) ⇒ YCXH 5 + `is_completed` + 1 dòng lịch sử; PXH 21 tự động không đụng YCXH nào;
popup nguồn trả hàng thấy YCXH 21 đã chốt; số tab Xuất hàng không đổi trừ bước timeline.

---

### H-D — Quyền TP / BGĐ duyệt YCXH 20/21 thiếu mốc (Phase 32)

**Kết luận: CÓ 403 thật** với người chỉ có quyền duyệt HĐ (kiểm bằng đọc code tới tận nơi tính, chưa chạy route thật):
1. Route `POST assign/product-export-requests/{id}/switch-board-of-manager` gắn `checkPermission:finance.xuat_hang_vuot_han_muc_cong_no_truong_phong.approve`,
   `.../manager-approve` gắn `checkPermission:finance.xuat_hang_vuot_han_muc_cong_no_ban_giam_doc.approve` (api.php:801-804).
2. Middleware `App\Http\Middleware\CheckPermission` (Kernel.php:71) tách `|`, mỗi phần gọi `CurrentPermission::has()`; không đạt phần nào ⇒ 403
   "Bạn không có quyền thực hiện chức năng này".
3. `CurrentPermission::has()` (app/Support/Permissions/CurrentPermission.php:56-73): chuỗi dạng mã ⇒ `PermissionChecker::has($code)` =
   `array_key_exists($code, grants())` (PermissionChecker.php:82-85) — **khớp đúng mã**, không có quyền kéo theo / bypass / super admin.
   `grants()` = mã từ `employee_has_roles → roles (company = công ty đang làm việc, status 1) → role_has_permissions → permissions` (:246-283).
4. Hai mã route khai trong Catalog (Catalog/finance.php:722, :737) là mã **riêng**, không phải `sale.hop_dong_du_an_tkt.approve` /
   `sale.hop_dong_du_an_tkt_ban_giam_doc.approve` (`ContractService::PERM_APPROVE_TP/BGD`, ContractService.php:884/888).
5. Trong khi đó `canManagerApprove` / `canBoardOfManagerApprove` nhánh HĐ HRM (Entities/Warehouse/ProductExportRequest.php:477-521) chỉ xét
   quyền duyệt HĐ; test `ProductExportContractMissingBaseTest:120-152` còn khẳng định "chỉ có quyền vượt hạn mức ⇒ false".
   ⇒ Cửa vào đòi mã vượt hạn mức, cửa trong đòi mã duyệt HĐ: **chỉ người có CẢ 2 mã mới qua**; người chỉ có quyền duyệt HĐ: thấy nút
   (Resource `is_can_manager_approve`/`is_can_board_approve` :68-69 tính bằng hàm model) + được báo (`ProductExportOverLimitService::notifyManagers/notifyBoard`
   :155-195 lấy người nhận theo mã duyệt HĐ) nhưng bấm ⇒ 403.
   Còn phụ thuộc dữ liệu: nếu vai trò TP/BGĐ trên prod tình cờ có luôn mã vượt hạn mức thì qua — **chưa kiểm dữ liệu prod**.
   Route `reject` (api.php:798) không gắn middleware ⇒ TP/BGĐ **Không duyệt** ở 10/11 vẫn được (canReject :404-408).

**ERP gốc:** route ERP (web.php:1037-1038) chỉ gắn `checkDueConfigsManager`; `switchBoardOfManager` kiểm `canManagerApprove` (controller:1436),
`managerApprove` (:1379) không kiểm quyền nào trước khi đặt 2 (lỗ ERP gốc — H8, chặn ở H-E).

**Thiết kế HRM:** đổi middleware 2 route thành **OR** 2 mã: `checkPermission:finance.xuat_hang_vuot_han_muc_cong_no_truong_phong.approve|sale.hop_dong_du_an_tkt.approve`
và `...ban_giam_doc.approve|sale.hop_dong_du_an_tkt_ban_giam_doc.approve` (giữ lớp chặn ngoài; điều kiện chi tiết vẫn ở `canManagerApprove` /
`canBoardOfManagerApprove` ⇒ người chỉ có mã duyệt HĐ không duyệt được phiếu 14/17 vì model nhánh 14/17 đòi mã vượt hạn mức). Claude tự chốt (kỹ thuật,
không đổi nghiệp vụ Phase 32).

**Test:** thêm ca API qua route thật vào `ProductExportOverLimitApiTest` / `ProductExportContractMissingBaseTest`: chỉ mã duyệt HĐ + phòng quản lý ⇒ 200 (10 → 11, 11 → 2);
chỉ mã vượt hạn mức trên phiếu 20/21 ⇒ 403; phiếu 14 với chỉ mã duyệt HĐ ⇒ 403; không mã nào ⇒ 403. Playwright: TP tài khoản test chỉ có quyền duyệt HĐ
bấm "Chuyển BGĐ duyệt" thành công (đo trạng thái hiển thị sau bấm), skill always-test-permission-cases.

---

### H-E — ERP chặn H1–H8, H10 ("ERP chỉ xem")

**Helper:** đổi `ExportModel::isHrmContractExportType()` (erp/app/Model/Warehouse/ExportModel.php:86-89) từ {20,21} sang `HRM_CONTRACT_TYPES`
(= {20,21,22}, :36). Dùng được cho cả 4 model con (ProductExport, ProductExportRequest, WarehouseExport, WarehouseExportRequest — đều `extends ExportModel`).
Hệ quả với loại 22 tại các chỗ đang gọi helper (đều chuyển sang HRM, HRM đã có đủ màn PXK 22 — khảo sát 1.3):
- PXK 22: danh sách "Sửa phiếu / Xuất kho" + "Tạo phiếu xuất lại" thành link HRM (WarehouseExportsController:162-163, :180-181); `edit` redirect HRM (:244);
  `create` redirect HRM (:299); `store`/`update`/`reExport` từ chối (:310, :743, :1526, :1541). Câu `HRM_CONTRACT_PXK_MESSAGE` (:227) sửa thành
  "Phiếu xuất kho của hợp đồng HRM (xuất sản xuất / xuất bán / xuất khuyến mại hợp đồng) lập trên HRM."
- ĐNXK 22: "Tạo phiếu xuất kho" thành link HRM (WarehouseExportRequestsController:136-138, show.blade.php:698-699); chuyển kho đã bị chặn.
- Sau đổi, khoá chép quà ERP (WarehouseExportsController:1107-1125) không còn đường chạy cho 22 — để nguyên (không gỡ trong đợt này).

**Từng chỗ hở** — chặn 2 lớp: (a) **model** `canX()` trả false cho loại HRM (ẩn nút mọi nơi dùng hàm), (b) **controller** từ chối khi gọi thẳng,
khuôn JSON `success=false` + `message` (hoặc redirect `hrmUrl()` cho GET mở form). Câu chung đề xuất:
`"Phiếu của hợp đồng HRM chỉ thao tác trên HRM."` (hằng ở ExportModel). Ở chỗ có nút, thay bằng link "(HRM)" `target=_blank` như khuôn Phase 29.
Màn xem / danh sách / in giữ nguyên (chỉ xem).

| # | Thao tác ERP | Chặn ở đâu | Nút → | Ghi chú |
|---|---|---|---|---|
| H1 | Lập ĐNXK từ YCXH 20/21/22 | `WarehouseExportRequestsController@create` (:38, có `product_export_request_id` loại HRM ⇒ redirect HRM `/finance/warehouse-export-requests/create?request_id=<id>`); `@store` (:206, trước :310) từ chối | ProductExportRequestsController:315-317 + show.blade:1010-1012 ⇒ link HRM | ERP `syncProducts` không chép 2 khoá dòng |
| H2 | Sửa / gửi / huỷ ĐNXK | `@edit` (:156) redirect HRM `/finance/warehouse-export-requests/<id>/edit`; `@update` (:437), `@cancel` (:726) từ chối; Model `canEdit`/`canCancel` false | link HRM ở danh sách | — |
| H2b | Thủ kho Không duyệt ĐNXK | `@deny` (:650) từ chối; `canDeny` false; show.blade:691 ⇒ link HRM | — | **Chỉ bật SAU khi H-A lên prod** |
| H3 | Lập PXH từ PXK 20/21/22 | `ProductExportsController@create` (:71, có `warehouse_export_id` loại HRM ⇒ redirect HRM `/finance/product-exports/create?warehouse_export_id=`); `@store` (:283, sau :511) từ chối | danh sách PXK đã trỏ HRM (WarehouseExportsController:166-170) | bỏ qua hạch toán HRM / nhập cha / quà |
| H4 | PXH xuất thẳng từ YCXH 20/21 | `@create` (`product_export_request_id` loại HRM ⇒ redirect HRM `?product_export_request_id=`); `@store` từ chối; Model `canProductExport`/`canApproveProductExport` false | ProductExportRequestsController:318-320 + show.blade:1015-1017 ⇒ link HRM | — |
| H5 | Sửa / hoàn tất PXH | `@edit` (:198) redirect HRM `/finance/product-exports/<id>`; `@update` (:1075) từ chối **theo loại của PXH** (không theo status, vì lỗ §1); Model `canEdit` false | — | đóng cả lỗ "update PXH đã chốt" |
| H6 | PXK 22 lập / sửa / xuất lại | helper ở trên | — | — |
| H7 | Sửa / huỷ / xoá YCXH nháp 20/21/22 | `ProductExportRequestsController@edit` (:360) redirect HRM `/finance/product-export-requests/<id>/edit`; `@update` (:945), `@cancel` (:1807), `@destroy` (:1838) từ chối; Model `canEdit`/`canCancel`/`canDelete` false | danh sách :309-313 | ERP `store` đã không nhận 20/21/22 (rule :408) |
| H8 | TP / BGĐ duyệt YCXH 20/21 | `@managerApprove` (:1379), `@switchBoardOfManager` (:1431) từ chối; Model `canManagerApprove`/`canBoardOfManagerApprove` (:2702-2718) false cho loại HRM | show.blade:990-1008, danh sách :324-329 | lỗ ERP gốc `managerApprove` không kiểm quyền — chỉ vá cho loại HRM, loại ERP ghi §5 |
| H10 | Không duyệt YCXH (`@deny` :1740) · PNL (`WarehouseReImportsController@store` :116) · huỷ PXK nháp (`WarehouseExportsController@cancel` :1946) · Không duyệt PXK (`@deny` :1471) | từ chối ở controller + `canDeny`/`canReImport`/`canCancel` false cho loại HRM | link HRM | theo mục tiêu "ERP chỉ xem"; HRM đã có đủ (khảo sát 1.1–1.3) |

Cần **nhánh xem (chỉ xem)** không: KHÔNG cần màn mới — show/print/danh sách ERP hiện có giữ nguyên; chỉ bỏ nút ghi. Ngoại lệ: `ProductExportsController@edit`
hiện là đường duy nhất mở form PXH nháp ⇒ redirect sang màn xem HRM.

**Thứ tự bắt buộc:** ERP chặn sau cùng, chỉ sau khi HRM đã có H-A (Từ chối ĐNXK) và H-B trên prod — nếu không thủ kho mất thao tác.

**Test:** PHPUnit ERP (nếu bộ test ERP có khuôn) hoặc Playwright ERP (skill playwright-setup mục ERP/AngularJS): với 1 phiếu mỗi loại 20/21/22 ở đúng trạng thái —
đếm nút ghi trên danh sách + màn xem = 0, link HRM có; POST thẳng từng route trả `success=false`; GET form redirect đúng URL HRM; phiếu loại 14 không đổi hành vi.

---

### H-F — H9: Không duyệt PXK 20/21 sau khi PXH đã chốt

**ERP gốc:** PXH chốt ⇒ PXK → **1** (Model/ProductExport.php:1251-1253) ⇒ `canDeny` (Model/WarehouseExport.php:1127-1141, chỉ status 2/7) tự chặn.
ERP không cần khoá riêng — khoá loại 22 (`isPromotionPostedLocked`, ERP :1131-1135 + HRM Entities/Warehouse/WarehouseExport.php:193-205) là vá cho
việc **HRM không đưa PXK về 1** (§1).

**Thiết kế HRM (đề xuất — Q3):** port đúng đầu `updateWarehouse` của ERP vào nhánh Hoàn tất của HRM (`createFromWarehouseExport`, sau :452 `updateWarehouse`):
PXK → `STATUS_DA_HACH_TOAN` (1) + `handled_time = now()`; ĐNXK → `STATUS_DA_HACH_TOAN` (4) + `is_complete = true`; lịch sử "Thay đổi trạng thái" cho ĐNXK
(note "Tự động chuyển do Hoàn tất Phiếu xuất hàng <mã>" — `WarehouseExportRequestService::logStatusChanged`). Lưu nháp (status 3) giữ như hiện tại (7/7/9) — khớp ERP.
Hệ quả: `canDeny` HRM (WarehouseExportController:262-263 + Resource :47) và ERP đều tự chặn ⇒ hết H9 cho 20/21/22 ở cả 2 bên; hết lỗ ERP `update` PXH đã chốt
(PXK không còn 7); ĐNXK ra khỏi "đang xuất". `isPromotionPostedLocked` giữ lại làm lớp phòng thủ (vô hại), mở rộng điều kiện loại sang `HRM_CONTRACT_TYPES` ở cả HRM lẫn ERP
để chặn cả phiếu chốt trước khi có bản sửa (prod 0 phiếu nên chỉ là phòng thủ).
Câu báo (đã có cho 22, đổi chung): "Phiếu xuất kho của hợp đồng HRM đã chốt phiếu xuất hàng, không được từ chối."

**Ảnh hưởng (đã lần):** `ContractExportProgressService::PXK_OUT_STATUSES` gồm 1 và 7 (:56) ⇒ tab Xuất hàng không đổi số; `SelfInventoryRequestWriteService.php:234`
coi PXK 1 + PXH 1 là xong — đúng hơn; `canReExport`/`canReImport` HRM chỉ xét status 4/5 — không ảnh hưởng. Tồn đang xuất (`StockService`, `SellableStockReportService`,
`PrepickStockService:100`, `AccountingStockService:136`) bỏ ĐNXK đã chốt — đúng như ERP. **Chưa kiểm xong:** truy vấn số thô khác trên `warehouse_exports.status = 7` ở
Finance (báo cáo, màn chờ kế toán: `ProductExportController.php:1062` lọc PXK 2 — không ảnh hưởng); test đang giả định PXK ở 7 sau chốt cần sửa:
`Phase4Type15WritebackTest`, `ContractPromotionExportTest` (:689-715), `WarehouseExportUpdateSendTest` (đọc khi code).

**Test:** PHPUnit — chốt PXH 20/21/22 ⇒ PXK 1, ĐNXK 4 + is_complete; Không duyệt PXK đó ⇒ 422 (HRM) và `canDeny` ERP false; Lưu nháp loại khác vẫn 7/7/9;
"SL được xuất" (`stockOfProducts`) sau chốt không trừ đôi. Playwright: màn xem PXK sau chốt không có nút "Từ chối" (đếm DOM).

---

### H-G — Huỷ PXH đã chốt

**ERP gốc:** KHÔNG có (routes `product_exports` web.php:1296-1311 không có cancel/destroy; controller không có hàm huỷ). Sửa sai sau chốt ở ERP đi đường
nhập bán trả lại / chứng từ kế toán điều chỉnh. Phase 29 §4 đã chốt "không có luồng huỷ sau Hoàn tất — giữ nguyên". Phase 38 §10b ghi "Huỷ PXH 22 ⇒ trừ lại
`exported_qty`" nhưng không có luồng huỷ nào để gắn vào (khảo sát grep không thấy code).
**Đề xuất:** theo ERP — không làm; câu §10b Phase 38 hiểu là "nếu sau này có luồng huỷ" (Q4).

---

### H-H — Kho lắp ráp HĐ trên prod

Lệnh `php artisan assign:ensure-contract-assembly-warehouses` (hrm-api app/Console/Commands/Assign/EnsureContractAssemblyWarehousesCommand.php; tự đăng ký qua
`$this->load(__DIR__.'/Commands')` Kernel.php:223):
- Làm gì: với mỗi công ty `companies.status = 1`, nếu chưa có dòng `accounting_warehouses.is_contract_assembly = 1` ⇒ INSERT 1 kho kế toán
  "Kho lắp ráp hợp đồng", mã `<mã công ty>-LRHD`, `is_import_export_direct = 1`, `warehouse_id = NULL`, `status = 1`, `created_by/updated_by` =
  `--created-by` hoặc người tạo kho nhập/xuất thẳng đầu tiên của công ty.
- **Idempotent:** có — công ty đã có kho cờ thì bỏ qua (so theo `company_id`).
- **Dry-run:** có `--dry-run` (chỉ in "Sẽ tạo …", không ghi).
- Lưu ý: không bọc transaction — gặp công ty không xác định được người tạo thì dừng (`return 1`), các công ty trước đó đã INSERT (chạy lại an toàn nhờ idempotent);
  không kiểm trùng mã `<mã>-LRHD` với kho có sẵn (chưa kiểm `accounting_warehouses.code` có unique index không — xem bằng `SHOW INDEX` trước khi chạy);
  cần migration `2026_11_09_000002_add_is_contract_assembly_to_accounting_warehouses` đã chạy (chưa kiểm prod — `migrate:status`).
- Thiếu kho ⇒ chốt PXH 20 rollback cả lần, câu "Công ty chưa có Kho lắp ráp hợp đồng … liên hệ quản trị" (ContractParentImportService.php:176-191).

**Bước deploy (ghi DB prod ⇒ phải hỏi user riêng, nêu rõ — Q5):**
1. `php artisan migrate:status | grep 2026_11_09_000002` (đã chạy?).
2. `SELECT id, code, company_id FROM accounting_warehouses WHERE is_contract_assembly = 1 OR code LIKE '%-LRHD';` + `SHOW INDEX FROM accounting_warehouses`.
3. `php artisan assign:ensure-contract-assembly-warehouses --dry-run` ⇒ gửi user danh sách sẽ tạo + `created_by`.
4. User cho phép ⇒ chạy thật (thêm `--created-by=<id>` nếu dry-run báo thiếu) ⇒ chạy lại SELECT bước 2 đối chiếu số kho = số công ty đang hoạt động.
5. Kiểm ERP + HRM: kho ẩn ở danh sách chọn kho, hiện ở danh mục kho (Phase 29 Task 8).

---

## §3 Thứ tự làm + chia task

Nhánh: tách nhánh riêng từ `origin/gop_db` (hrm-api, hrm-client, TanPhatDev), ví dụ `gop_db-luong-xuat-tron-hrm`, worktree riêng; merge khi user báo.
**Migration: KHÔNG có** (cột `comment` ĐNXK đã có; không thêm cột; không UPDATE dữ liệu — prod 0 phiếu 20/21/22).

| Bước | Repo | Việc | Phụ thuộc |
|---|---|---|---|
| T1 | hrm-api | H-D: OR mã ở 2 route + test qua route | — |
| T2 | hrm-api | H-F + H-C: cascade chốt PXH (PXK 1, ĐNXK 4 + is_complete, YCXH 20/21 → 5) trong `createFromWarehouseExport` + `createFromProductExportRequest`; mở rộng `isPromotionPostedLocked` sang 20/21/22; sửa test cũ | Q3 |
| T3 | hrm-api | H-A: route + `canDeny` + service + Resource `is_can_deny` + thông báo + test | Q1 |
| T4 | hrm-api | H-B PA2: chặn status ≠ 1 cho 20/21/22 ở 3 hàm tạo PXH (hoặc PA1) | Q2 |
| T5 | hrm-client | H-A nút "Từ chối" ĐNXK + khối lý do ở màn sửa; H-B ẩn "Lưu nháp"; Playwright + e2e bộ màn ĐNXK / PXH / YCXH (chạy TOÀN BỘ, đọc dòng tổng kết serial) | T3, T4 |
| T6 | TanPhatDev | H-E: helper 22, hằng câu báo, guard model + controller H1–H8, H10, link HRM ở danh sách / show; mở rộng `canDeny` PXK (khoá 22 → 20/21/22) | T3–T5 lên prod trước |
| T7 | (prod) | H-H: chạy lệnh kho lắp ráp theo §2 H-H | Q5, hỏi riêng |

Deploy: HRM (T1–T5) trước, kiểm trên prod TPE; sau đó ERP (T6). Mỗi bước code / chạy lệnh vào DB: hỏi "làm" riêng kèm phạm vi (CLAUDE.md gốc).

## §4 Câu hỏi cần user chốt

Điều ERP đã quyết thì theo ERP, không hỏi: trạng thái sau "Từ chối" ĐNXK (về Đang tạo, YCXH về Đang lập đề nghị, báo người lập); YCXH lên 5 lúc chốt PXH (không chờ đủ SL HĐ);
PXK / ĐNXK về "Đã hạch toán" lúc chốt; ERP chỉ xem (theo mục tiêu §0). Điều kỹ thuật Claude tự chốt: cách sửa H-D (OR mã), câu báo, nhãn nút "Từ chối" theo skill.

**Q1. "Từ chối" ĐNXK trên HRM áp cho loại nào?**
1. **Chỉ 20 / 21 / 22 — ĐỀ XUẤT.** Hệ quả: đủ để ERP chặn 3 loại này; các loại khác thủ kho vẫn từ chối trên ERP như hiện nay (đúng nghiệp vụ ERP của loại đó). Ít rủi ro, ~1 ngày.
2. Mọi loại ĐNXK HRM đã port. Hệ quả: phải xử lý riêng loại 14 (HRM không cộng `warehouse_exported_qty` lúc gửi ⇒ không được trừ như ERP — chưa kiểm hết), loại 9/10
   (phiếu tách/ghép nguồn, ERP lấy `$object->parent` có thể null), loại 7 (phiếu YC chuyển hàng); test nhiều hơn ~2–3 ngày; lợi: thủ kho làm hết trên HRM.

**Q2. PXH "Lưu nháp" cho 20/21/22?**
1. Port Sửa / Hoàn tất PXH nháp lên HRM. Hệ quả: giữ được thao tác lưu dở; phải tách form `create.vue` dùng chung mọi loại PXH + gom khối finalize — ~3–4 ngày, rủi ro đụng loại khác.
2. **Bỏ "Lưu nháp" cho 20/21/22 (chỉ Hoàn tất) — ĐỀ XUẤT.** Hệ quả: kế toán phải nhập đủ rồi bấm Hoàn tất một lần; không còn phiếu nháp kẹt PXK ở 7; ~0,5 ngày; loại khác không đổi.

**Q3. Đưa PXK → "Đã hạch toán" (1) và ĐNXK → "Đã hạch toán" (4) + hoàn tất khi chốt PXH (như ERP) — làm cho loại nào?**
1. **Chỉ 20 / 21 / 22 trong đợt này — ĐỀ XUẤT.** Hệ quả: hết H9 + lỗ ERP sửa PXH đã chốt + trừ đôi "đang xuất" cho 3 loại; loại khác giữ lệch hiện có (ghi §5, làm đợt riêng sau khi đếm dữ liệu prod).
2. Mọi loại PXH chốt trên HRM. Hệ quả: sửa luôn lệch "đang xuất" / Không duyệt PXK cho loại 14/15/… ; nhưng phiếu loại khác đã chốt trên HRM ở prod (nếu có) vẫn ở 7 / `is_complete = 0`
   ⇒ cần thêm migration UPDATE dữ liệu (đếm + xem trước + backup) và test hồi quy rộng.
3. Chỉ mở rộng khoá `isPromotionPostedLocked` sang 20/21 (không đổi trạng thái). Hệ quả: hết H9 nhưng vẫn lệch ERP: ĐNXK còn tính "đang xuất" (trừ đôi tồn), ERP `productExport.update` vẫn
   chạy lại được nếu H-E chưa lên.

**Q4. Huỷ PXH đã chốt?**
1. **Không làm, theo ERP — ĐỀ XUẤT.** Sửa sai sau chốt qua Nhập bán trả lại (21) / chứng từ điều chỉnh; câu Phase 38 §10b "huỷ PXH 22 trừ `exported_qty`" để dành cho khi có luồng huỷ.
2. Làm chức năng huỷ PXH 20/21/22. Hệ quả: phải đảo bút toán (8 cụm / giá vốn), hoàn tồn kế toán theo lớp FIFO, đảo phiếu nhập cha + PXH 21 tự động, trừ `exported_qty` quà, mở lại YCXH — thiết kế riêng, lớn.

**Q5. Tạo "Kho lắp ráp hợp đồng" trên prod khi nào?**
1. **Chạy trong lần deploy HRM của đợt này, theo 5 bước §2 H-H (dry-run gửi user xem trước) — ĐỀ XUẤT.** Hệ quả: HĐ có hàng cha–con chốt được PXH 20 ngay khi có phiếu đầu.
2. Chạy ngay bây giờ (tách khỏi đợt code). Hệ quả: kho có sẵn sớm, độc lập với việc sửa; vẫn qua dry-run + cho phép riêng.
3. Để khi có HĐ cha–con đầu tiên. Hệ quả: phiếu 20 đầu tiên sẽ bị chặn rollback với câu "liên hệ quản trị" cho tới khi chạy.

## §5 Ngoài luồng phát hiện thêm (ghi, không vá trong đợt này trừ khi user bảo)

1. **HRM chốt PXH mọi loại (trừ 15/22) không bật `is_complete` ĐNXK và không đưa PXK/ĐNXK về "Đã hạch toán"** (§1) ⇒ "SL được xuất" (ĐNXK form) và báo cáo tồn bán được
   có thể trừ đôi; PXK đã chốt vẫn Không duyệt được (xuất + hạch toán 2 lần) cho mọi loại chốt trên HRM — không riêng 15/20/21 như design-phase38 §11 ghi. **Chưa đối chiếu dữ liệu**
   (cần đếm trên prod: PXH status 1 lập trên HRM theo loại, PXK nguồn còn 7, ĐNXK `is_complete = 0`). Liên quan Q3.
2. **ERP `ProductExportsController@update` (:1075) không kiểm status PXH** — với phiếu ERP thường, PXK đã về 1 nên tự chặn; với PXH lập trên HRM (PXK kẹt 7) thì mở (§1). H-E vá cho 20/21/22;
   loại khác lập trên HRM vẫn hở tới khi sửa mục 1.
3. ERP `managerApprove` (:1379) không kiểm `canBoardOfManagerApprove` trước khi đặt status 2 — lỗi ERP gốc cho mọi loại (14/17/3…); H-E chỉ vá loại HRM. **29/11 user chốt phương án 2:** ERP chỉ chặn loại 20 – Xuất sản xuất theo hợp đồng / 21 – Xuất bán hợp đồng / 22 – Xuất khuyến mại hợp đồng; bản commit 37ae951bd7 từng vá cho mọi loại ⇒ đã gỡ phần đó, loại ERP khác giữ hành vi cũ, lỗ gốc vẫn mở (ngoài luồng).
4. HRM tạo ĐNXK loại 14: không thấy cộng `firm_contract_tab_products.warehouse_exported_qty` như ERP (Model/WarehouseExportRequest.php:1017) — grep 2 service, **chưa kiểm xong** chỗ khác.
5. HRM `reject` YCXH (ProductExportRequestController:2353-2398) không gửi thông báo cho người lập (ERP `deny` có?) — **chưa kiểm** ERP `ProductExportRequestsController@deny` :1740 có báo không.
6. Trả hàng HĐ 21: dòng trả lấy SL theo `qty` YCXH, không theo SL đã xuất (H-C) — kiểm chốt chặn `guardSaleReturnHrmContract` khi code.
7. Nút "Gửi duyệt" ở form lập PXH HRM (`create.vue:601`) thực chất là Hoàn tất + ghi sổ ngay (status 1, không có bước duyệt) — nhãn gây hiểu nhầm; đề xuất đổi "Hoàn tất" (UI thuần, tự chốt khi làm T5 nếu user không phản đối).
8. Lệnh kho lắp ráp không kiểm trùng mã `-LRHD`, không bọc transaction (§2 H-H).
10. Từ chối PXK HRM (`fe/finance/warehouse-exports/_id/index.vue:253`) xong ở lại màn chi tiết (`fetchData`) — lệch quy tắc "thao tác xong về danh sách".
9. ERP vẫn giữ khối chép khoá quà ở `WarehouseExportsController:1107-1125` — sau H-E không còn đường chạy cho 22, dọn sau.

## §6 User chốt (26/11)
- **Q1 — chọn 2:** "Từ chối" ĐNXK trên HRM áp cho MỌI loại phiếu HRM đã port (phải xử lý riêng loại 14 — HRM không cộng `warehouse_exported_qty` lúc gửi; loại 9/10; loại 7). Test hồi quy rộng.
- **Q2 — chọn 1 (port đúng ERP):** ERP có "Lưu" (status 3 Đang tạo) + "Lưu & Duyệt" (1) — `product_exports/create.blade.php:20-28`, `ProductExportsController:1048, :1075`. HRM làm màn Sửa PXH "Đang tạo" + Duyệt hoàn tất đi đúng finalize HRM (hạch toán, nhập cha tự động, cộng exported_qty quà). ~3–4 ngày, form PXH dùng chung.
- **Q3 — chọn 2:** chốt PXH trên HRM đưa PXK → 1 (Đã hạch toán), ĐNXK → 4 + `is_complete`, YCXH → 5 như ERP (`ProductExport.php:1241-1255, :1876-1882`) cho MỌI loại. Trước khi code: đếm chỉ đọc phiếu cũ lệch trạng thái trên prod; có thì migration sửa dữ liệu (liệt kê cho user duyệt). Test hồi quy rộng.
- **Q4 — user: "Tạm khoá không cho huỷ / không duyệt ⇒ sẽ làm sau":** đợt này KHÔNG làm huỷ PXH đã chốt; phiếu đã chốt PXH bị KHOÁ mọi đường huỷ / Không duyệt (PXK, ĐNXK, YCXH liên quan) ở cả HRM và ERP (nút ẩn + chặn server). Chức năng huỷ PXH (đảo bút toán, hoàn tồn FIFO, đảo nhập cha + PXH 21 tự động, trừ exported_qty quà) ghi vào việc sau.
- **Q5 — chọn 1:** lệnh `assign:ensure-contract-assembly-warehouses` chạy trong lần deploy Phase 39: `--dry-run` trước, gửi user danh sách kho từng công ty duyệt, rồi chạy thật.
- **Đếm prod 26/11 (chỉ đọc) cho Q3:** 46.846 PXH đã chốt (08/2025 → nay). PXK chưa về 1: **0**. ĐNXK chưa về 4/is_complete: **0**. YCXH chưa về 5: 5 phiếu loại 6 ở trạng thái 14/16/17 (luồng chờ nhập — trạng thái hợp lệ, không phải lệch). ⇒ KHÔNG cần migration sửa dữ liệu.
- **Q6 — chọn 2 (26/11):** port phần GHI của phiếu lấy hàng PXK (ERP `printPick` ghi index / người lấy / chuyến xe vào `tmp_warehouse_export_lot_details`) sang HRM trong Phase 39, rồi chặn ERP. **Chủ trương user: phần nào đưa được sang HRM thì đưa sang luôn, ERP sẽ bỏ dần.**
- **Q7 — chọn 1 (26/11):** HRM chặn 422 lập PXH cho 6 loại cũ 1/2/5/8/11/13 ("Loại phiếu này không còn sử dụng.") — prod 0 YCXH / 0 PXH / 0 PXK chờ của 6 loại; dropdown ERP cũng không còn. Bỏ nhánh fallback đưa YCXH → 5 cho các loại đó; sửa ca test "1 loại ERP chưa port".
- **Ngoài luồng (26/11, chưa kiểm xong nguyên nhân):** ĐNXK đang chờ (status 1/2, chưa is_complete) có `warehouse_export_request_details.export_total_qty` NULL ⇒ tồn không được giữ: prod 5/678 dòng (loại 7: 3 dòng, loại 14: 2 dòng). ERP ghi cột này trong `WarehouseExportRequest::updateWarehouse` (:975); HRM chỉ ghi cho tách/ghép (`WarehouseExportRequestService:371`). Chưa xác định 5 dòng do đường nào lập.
- **Q8 — chọn 1 (26/11):** thủ kho của kho trên ĐNXK xem được ĐNXK gửi tới kho mình trên HRM (như ERP), cộng thêm vào phạm vi quyền "Xem đề nghị xuất kho" hiện có; không mã quyền mới. Áp cả danh sách + chi tiết + các API thao tác thủ kho (tạo PXK, Từ chối).
- **Q9 — chọn 1 (26/11):** thủ kho của kho (ĐNXK.warehouse_id) lập / gửi / sửa PXK trên HRM KHÔNG cần quyền "Kế toán kho" (`accounting.ke_toan_kho.manage`), như ERP; người có quyền Kế toán kho vẫn làm như cũ. Cờ is_can_* / nút "Tạo phiếu xuất kho" theo đúng điều kiện mới.
- **Q10 — chọn 1 (26/11):** port 2 nhánh ERP `WarehouseExportRequest::canView` :1033 (quyền `accounting.truong_phong_ke_toan.approve`, phiếu không nháp) và :1036 (người lập YCXH nguồn) vào phạm vi xem ĐNXK HRM.
- **Q11 — chọn 1 (26/11):** PXK trên HRM làm hẳn theo ERP: Hủy nháp, Xuất lại, Sửa / Gửi chỉ cần người lập phiếu (+ điều kiện trạng thái ERP), bỏ yêu cầu quyền Kế toán kho; edit-data theo cùng điều kiện.
- **Q12 — chọn 1 (26/11):** pick-data (màn Đi lấy hàng PXK) chỉ người lập phiếu mở được (khớp hành vi thực tế ERP: nháp chỉ người lập thấy); không phải người lập ⇒ 403 trước kiểm bước; Task 7 dùng cùng điều kiện.
- **Q13 — chọn 2 (26/11):** ĐNXK nháp chỉ người lập ĐNXK thấy; người lập YCXH nguồn / TP kế toán chỉ xem ĐNXK không nháp (lệch ERP có chủ ý, fail-closed).
- **Q14 — chọn 1 (26/11):** port chặn ERP `WarehouseExportsController::edit` :259 — PXK chưa hoàn thành lấy hàng (`pick_finished`) ⇒ không Sửa / Gửi, câu "Chưa hoàn thành lấy hàng!" (làm trong Task 7).
- Ngoài luồng (26/11): nút "In phiếu" chi tiết/danh sách PXK HRM in mẫu 42 (Phiếu lấy hàng) thay vì 43 (Phiếu xuất kho); mẫu 42 thiếu ô biển số xe.
- Ngoài luồng (26/11): `WarehouseExportController::printData` không gate quyền từ trước; màn Sửa PXK HRM thiếu chặn `pick_finished` như ERP edit :259-265.

## Ngoài luồng phát hiện ở Task 6 (Playwright 26/11) — chưa sửa
- Danh sách PXK: ô tìm nhanh gửi `keyword` nhưng BE chỉ lọc `code` (có sẵn trên origin/gop_db).
- Form Lập PXK từ PDNXK-39035 (rehearsal): SL không vượt "Tồn khả dụng" vẫn 422 "Không thể xuất quá số lượng tồn" — chưa lần tới gốc.
- Nút "Gửi xuất kho" không hỏi xác nhận (có sẵn).
- Bản in phiếu lấy hàng (mẫu 42) lệch ERP pickTable: cột "Code đặt hàng" in mã hàng thay all_barcodes, thiếu dòng "Phụ kiện tiêu chuẩn", cột ĐV lấy unit_name thay đơn vị xuất.
- Chưa kiểm được bằng trình duyệt: hệ số loại 7 bắt buộc (không có nguồn), đính kèm PXH 18/19, Sửa/Duyệt phiếu ghép loại 9, Hủy nháp / Xuất lại PXK của thủ kho.
