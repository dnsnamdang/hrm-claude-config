# Design — Lập ĐNXK từ YCXH loại 22 (quà KM HĐ HRM) không chọn được kho

## Triệu chứng (user báo 08/12)
Phiếu **PYCXH-49687** (HĐ HRM `HĐ_TPE_HN_DAU_26_0002_Hùng Long`, KH Hùng Long, 2 mặt hàng ENEOS):
1. **ERP**: KT vào duyệt/lập ĐNXK trên ERP → **báo lỗi**.
2. **HRM**: màn "Lập đề nghị xuất kho" → ô **"Kho xuất \*"** rỗng + khoá, hiện lỗi đỏ "Vui lòng chọn kho xuất." → **không lập được ĐNXK**.

## Dữ liệu đã kiểm (READ-ONLY, DB production `hrm_erp_gop`)
`product_export_requests` id=49687:
- `type = 22` = **XUAT_KM_HOP_DONG** ("quà KM theo HĐ HRM, giá 0, kho xuất = `promo_warehouse_id`")
- `warehouse_id = NULL` (ĐÚNG thiết kế loại 22) · `import_warehouse_id = NULL`
- `promo_warehouse_id = 1` (kho **PTT - Phan Trọng Tuệ**, type 1, status 1) — **HỢP LỆ**, xem dưới
- `emplement_contract_type = Modules\Assign\Entities\Contract\Contract` (HĐ **HRM**), id=7
- 2 dòng `product_export_request_details` đều `hrm_contract_promotion_gift_id` (2, 3), `need_export=1`, `detail_type=1`
- `warehouse_export_requests` (ĐNXK) cho phiếu này = **0 dòng** (chưa lập được)

### Đã làm rõ: KHÔNG lệch kho khuyến mại
`companies.promo_warehouse_ids = ["2","4"]` là id **kho KẾ TOÁN** (`accounting_warehouses.id`), KHÔNG phải `warehouses.id`.
`promoWarehouseOptions()` (service:2422) map `accounting_warehouses.id → warehouse_id`:
- acc_wh **4** → warehouse **1** = "Phan Trọng Tuệ - Hàng khuyến mại"
- acc_wh **2** → warehouse **2** = "Liên Ninh - Hàng khuyến mại"

⇒ Kho KM hợp lệ cty1 = warehouse `{1, 2}`. Phiếu để `promo_warehouse_id = 1` (PTT) **nằm đúng danh sách**, qua guard `assertPromoWarehouseAllowed` (service:2452) hợp lệ. Lúc đầu so nhầm 2 hệ id (warehouse.id vs accounting_warehouse.id). **Dữ liệu phiếu đúng, không cần sửa.**

(DB `hrm_erp_test` cùng host bị `Access denied` cho user remote — chỉ query được `hrm_erp_gop`.)

## Nguyên nhân gốc (đã lần tới code tính giá trị)

### A. HRM — "không chọn được kho" = **lỗi thuần FE** `pages/finance/warehouse-export-requests/create.vue`
BE **đã sẵn sàng** cho loại 22, không phải sửa:
- `warehouseExportData($id)` (WarehouseExportRequestController:910) trả `warehouses` = đủ kho type 1,3 hoạt động; `request.warehouse_id` = `$req->warehouse_id` (**null** với loại 22). **KHÔNG trả `promo_warehouse_id`.**
- `storeWarehouseExportRequest` (:1017-1019): `warehouse_id` = `isPromotionType ? 'nullable' : 'required'` → loại 22 **không bắt** gửi kho.
- `createFromExportRequest` (WarehouseExportRequestService:189-190): `$warehouseId = $isPromo ? (int)$req->promo_warehouse_id : $data['warehouse_id']` → BE tự lấy kho KM.

FE lại KHÔNG biết loại 22:
- Template (dòng 70-78): `<V2BaseLabel required>Kho xuất</V2BaseLabel>` + `V2BaseSelect` `:disabled="!canChangeWarehouse"`.
- `canChangeWarehouse` (259-262): chỉ `type === 7 || isSplitJoin` → loại 22 **khoá**.
- `fetchData` (342): `this.form.warehouse_id = data.request?.warehouse_id || null` → **null**.
- ⇒ Ô "Kho xuất" vừa **required** (rule V2Base) vừa **khoá** vừa **rỗng** → kẹt. `fetchStock` (384) `if (!this.form.warehouse_id …) return` nên cũng không đọc được tồn.

### B. ERP — "KT duyệt ĐNXK báo lỗi" = **phiếu HĐ HRM lọt sang ERP** (chờ deploy)
- Loại 22 là **luồng HRM-only** (quà KM theo HĐ HRM). ERP **không có** khái niệm export-request loại 22 (grep `app/` không có hằng `= 22` cho export, `promo_warehouse_id` ở ERP là cấu hình kho KM cấp cty — việc khác). ERP không biết xử lý → báo lỗi.
- Fix **"Ẩn phiếu luồng HĐ HRM khỏi ERP"** (commit `7e3bb75211`, marker `type ∈ {20,21,22}` HOẶC `emplement_contract_type = HRM Contract`) **đã có trên gop_db** nhưng **CHƯA deploy prod** → prod ERP vẫn hiện + cho KT thao tác phiếu này. Xem [[erp-an-phieu-luong-hrm-khoi-erp-done]].
- ⇒ Phía ERP **không cần code mới**: deploy fix ẩn-phiếu lên prod là phiếu biến khỏi ERP, toàn luồng chạy trên HRM.

## Hướng đề xuất (CHỜ USER CHỐT)
**Phía HRM (sửa cho lập được ĐNXK loại 22):**
- BE `warehouseExportData`: trả thêm `promo_warehouse_id` + tên kho KM (dựng "mã - tên" như `import_warehouse_name`).
- FE `create.vue`: với loại khuyến mãi (15/22) — hiện ô **"Kho xuất" = kho KM (khoá, read-only, KHÔNG required)**, prefill từ `promo_warehouse_id`; `fetchStock` dùng kho KM; submit không bắt `warehouse_id` (BE tự lấy). Kiểm Playwright trước khi báo xong.

**Phía ERP:** deploy fix ẩn-phiếu `7e3bb75211` lên prod (user tự `~/build_tpe.sh`) — không code thêm.

## Gốc của lỗi (chốt)
Màn "Lập ĐNXK" `create.vue` được **port từ ĐNXK ERP**, mà **ERP không có loại 22** (loại HRM-native) → khi port chỉ phủ các loại ERP + ô "Kho xuất" required/khoá theo `can_change_warehouse`, **bỏ sót nhánh khuyến mại (15/22)**. BE thì đã làm đủ (store nhận promo). ⇒ Sửa FE phủ loại 15/22 chính là **sửa gốc**, không phải vá ngọn. Dữ liệu phiếu (type 22, promo_warehouse_id=1) hoàn toàn đúng.

### C. Phát sinh khi kiểm: FE hiện SAI tồn cho loại KM (đã gộp vào fix)
`StockService` phân biệt 2 khái niệm tồn: `available_export_qty` (= in_stock − in_promotion_stock, xuất thường) và `in_promotion_stock` (phần kho KM). BE `assertEnoughStock` (service:1038) validate loại 15/22 theo `in_promotion_stock`, nhưng FE `fetchStock` (create.vue:404 cũ) luôn đọc `available_export_qty` → cột "SL được xuất" hiện tồn thường (vd 80/600/720) trong khi BE chỉ cho xuất theo tồn KM → submit 422 "Kho khuyến mại không đủ" rất khó hiểu. Đây cũng là **lỗi port** (ĐNXK ERP không có nhánh KM). Fix: thêm computed `isPromotion`, `fetchStock` đọc `in_promotion_stock` cho loại KM. Endpoint `stock-of-products` đã trả sẵn field này ⇒ thuần FE, không đụng BE/hàm chung.

## Non-goals / Rủi ro
- Dữ liệu `promo_warehouse_id=1` ĐÚNG (đã kiểm map acc_wh→warehouse) — không đụng.
- Không đụng tồn kho / hạch toán.
- Không sửa hàm dùng chung BE khi chưa được xác nhận (chỉ THÊM field vào response `warehouseExportData` — endpoint riêng của màn này).
