# Phase 38 — Khuyến mại (CTKM) trên Hợp đồng HRM — mục A5 (DESIGN, 25/11/2026, CHƯA code)

Nguồn rà soát: `ra-soat-ctkm-bao-gia.md` Phần II. Code đọc trên `origin/gop_db-xuat-hang-cha-con` (hrm-api / hrm-client)
và `origin/gop_db` (ERP TanPhatDev).

## 0. User đã chốt (25/11)

| # | Câu | Chốt |
|---|-----|------|
| 1 | KM trên HĐ chỉ đọc hay sửa | **Sửa đầy đủ như Báo giá** (thêm/bỏ chương trình, đổi lựa chọn quà) |
| 2 | Chỗ lưu | **Bảng mới HRM** theo khuôn báo giá + bảng dòng quà có SL tặng / đã xuất |
| 3 | Xuất KM | **Loại YCXH mới 22 "Xuất KM hợp đồng"**, xuất/hạch toán như loại 15 |
| 3b | Sửa KM khi quà đã xuất | Không xảy ra (xem §1) — không cần xử lý |
| 4 | Bản in | **In quà trong bảng `{CHI_TIET}`** như ERP |
| 5 | Thanh lý | **Chặn** khi còn quà chưa xuất, như ERP `checkPromotion` |
| 6 | HĐ hãng ERP lập từ BG HRM | **Chặn hẳn luồng** lập HĐ hãng ERP từ báo giá HRM |

Từ trước (24/11): khai báo CTKM vẫn ở ERP (`combo_*`); SL quà không trừ ở báo giá, chỉ chốt trên HĐ và trừ khi xuất KM;
phạm vi công ty theo công ty đang chọn (K3).

## 1. Sự thật trong code làm nền

- HĐ sửa được chỉ ở **Đang tạo (3) / Không duyệt (13)** — `Contract::isEditableStatus`. Xuất hàng chỉ ở **Có hiệu lực (6) /
  Đang thực hiện (19)** — `Contract::EXPORTABLE_STATUSES`. Về 13 chỉ từ bước chờ duyệt (`reject`) hoặc Chờ KH ký
  (`cancel_approve`). ⇒ lúc sửa KM chắc chắn chưa có phiếu xuất KM ⇒ được **xoá–dựng lại** dòng quà mỗi lần Lưu.
- Dòng hàng HĐ là snapshot từ báo giá, **SL không đổi trên HĐ** (chỉ chỉnh vượt trội/giảm giá — `line_adjustments`) ⇒
  điều kiện "Σ SL mua theo KM ≤ SL mã hàng" tính trên `hrm_contract_product_prices.qty_needed` cho ra cùng kết quả như báo giá.
- Báo giá lưu KM ở `quotation_promotions` (1 dòng / mã KM, lựa chọn JSON `products` + `groups`), tên & SL quà dựng lại từ
  danh mục ERP khi đọc (`QuotationPromotionService::forQuotation / calculateCategory / giftSummary`).
- FE khối KM báo giá `components/quotation/QuotationPromotionSection.vue` nhận `value / lines / unitCoefficients /
  formErrors / disabled` — dùng lại được; picker `QuotationPromotionPickerModal.vue` gọi
  `assign/quotations/promotion-categories?customer_id&quotation_id`.
- Loại 15 trong HRM được xử lý ở ~25 chỗ (ProductExportRequestController/Service, WarehouseExportRequest*,
  ProductExportService, ProductExportPostingService, StockService, Finance AccountingStockService,
  SellableStockReportService). Loại 22 phải đi cùng các chỗ này.
- `ContractService::liquidate` hiện chỉ đổi trạng thái 6 → 10, không kiểm gì.

## 2. Dữ liệu

### 2.1 `hrm_contract_promotions` (khuôn `quotation_promotions`)
`id, contract_id (index), combo_category_id, combo_category_name, combo_campaign_id, combo_campaign_code, type,
group_texts, products JSON, groups JSON, sort_order, created_by, updated_by, timestamps` — lựa chọn của user, dùng để
mở lại màn Sửa và tính lại.

### 2.2 `hrm_contract_promotion_gifts` (dòng quà chốt — snapshot)
`id, contract_id (index), contract_promotion_id, combo_category_id, combo_campaign_id, combo_group_id, combo_option_id,
combo_option_product_id, product_id, code, product_name, model_id, model_name, unit_id, unit_name, unit_coefficient,
take_qty decimal(12,2), exported_qty decimal(12,2) default 0, sort_order, timestamps`.
- Snapshot tên/ĐVT/SL lúc Lưu ⇒ HĐ đã ký không đổi khi danh mục ERP sửa.
- Dựng lại toàn bộ mỗi lần Lưu HĐ (an toàn theo §1); thêm chốt BE: nếu đã có `exported_qty > 0` hoặc có YCXH 22 chưa huỷ
  ⇒ từ chối sửa KM (phòng thủ, không kỳ vọng xảy ra).
- SL đang xuất tính động từ YCXH 22 đang chạy (giống `getExportingQty` loại 15), không lưu cột.

## 3. BE

1. Tách lõi tính KM: `QuotationPromotionService` → giữ API cũ cho báo giá, thêm hàm nhận ngữ cảnh chung
   (`ctx` + `lineQty` + `savedCampaignIds`) để `ContractPromotionService` gọi lại. Không đổi hành vi báo giá.
2. `ContractPromotionService`: `copyFromQuotation` (Lập HĐ: chép `quotation_promotions` → 2.1, tính → 2.2),
   `sync(contract, payload)` (Sửa: validate + xoá–dựng 2.1/2.2), `forContract` (màn Sửa/Xem, giống `forQuotation`),
   `assertValid` (Gửi duyệt), `remainingGifts(contract)` (cho thanh lý + YCXH 22).
   Ngữ cảnh phạm vi: KH của HĐ + công ty = `hrm_contracts.company_id` (theo K3).
3. `ContractService::createFromQuotation` gọi `copyFromQuotation`; `update` nhận khoá `promotions` (không gửi ⇒ không đụng);
   `submit` gọi `assertValid`; lịch sử HĐ thêm dòng "Khuyến mại" (tóm tắt chương trình + quà thay đổi).
4. `DetailContractResource`: `promotions` (forContract) + `promotion_gifts` (bảng 2.2 kèm đã xuất / đang xuất / còn lại).
5. API picker cho HĐ: `assign/contracts/promotion-categories[/{id}]?contract_id` (ngữ cảnh HĐ) — hoặc nới route báo giá
   nhận `contract_id`; chọn khi code.
6. `liquidate`: trước khi chuyển trạng thái, `remainingGifts` > 0 (take_qty − exported − exporting) ⇒ 422
   "Hợp đồng chưa xuất hết hàng khuyến mại" + danh sách quà.

## 4. YCXH loại 22 "Xuất KM hợp đồng"

- Hằng `ProductExportRequest::XUAT_KM_HOP_DONG = 22` (+ ProductExport / WarehouseExport / WarehouseExportRequest như 20/21),
  tên trong `TYPE_NAMES`; **khai tên loại 22 bên ERP `ExportModel`** như đã làm 20/21.
- Tạo phiếu từ HĐ HRM: nguồn `hrm_contract_promotion_gifts` (còn lại > 0), chỉ khi HĐ ở `EXPORTABLE_STATUSES` + đúng
  người lập (như loại 21); dòng phiếu khoá `hrm_contract_promotion_gift_id`; chặn vượt SL còn lại.
- Đi cùng mọi nhánh loại 15: kho KM, giá 0, hạch toán chỉ giá vốn (`ProductExportPostingService`), trừ tồn KM
  (`StockService`, `AccountingStockService`, `SellableStockReportService`), SL đang xuất, xuất xong cộng `exported_qty`
  (như `ProductExportService:1567` cho loại 15).
- Tab "Xuất hàng" màn xem HĐ (Phase 30) thêm khối quà: SL tặng / đã xuất / đang xuất / còn lại + nút tạo YCXH 22.

## 5. FE (hrm-client)

- Form Lập/Sửa HĐ (`pages/assign/contracts/_id/edit.vue`): khối "Khuyến mại" dùng lại `QuotationPromotionSection`
  (`lines` = dòng hàng HĐ), picker theo ngữ cảnh HĐ; khoá khi HĐ không sửa được. Lỗi `promotions.*` hiện tại ô.
- Màn Xem HĐ (`_id/index.vue`): khối KM chỉ đọc + bảng "Hàng tặng" (`QuotationPromotionGiftTable`) có cột đã xuất/còn lại.
- Màn danh sách / chi tiết: nút Thanh lý nhận 422 ⇒ hiện danh sách quà còn thiếu.

## 6. Bản in

`ContractPrintService`: thêm phần "Hàng khuyến mại" trong `{CHI_TIET}` (cả `flatTable` và `groupedTables`), sau các
phần hàng bán / dịch vụ, trước dòng tổng; mỗi quà 1 dòng: tên + mã, ĐVT, SL = `take_qty`, cột giá trống; ẩn giá vẫn đúng;
tổng tiền không đổi. Không có quà ⇒ không in phần này.

## 7. ERP — chặn lập HĐ hãng từ báo giá HRM

- `HrmQuotationContractController@searchData / getDataForContract` trả lỗi "Báo giá HRM lập hợp đồng trên HRM"; ẩn lối
  chọn báo giá HRM trên form HĐ hãng; `FirmContractStoreRequest` từ chối `hrm_quotation_id` khi **tạo mới**.
- Hệ quả đã báo user: báo giá ngoại tệ tạm không có đường lập HĐ (chờ loại HĐ ngoại tệ).

## 8. Migration (dự kiến — hỏi phạm vi trước khi chạy)

1. `create_hrm_contract_promotions_table`
2. `create_hrm_contract_promotion_gifts_table`
3. `add_hrm_contract_promotion_gift_id_to_export_detail_tables` — cột `hrm_contract_promotion_gift_id` BIGINT NULL + index
   trên 4 bảng `product_export_request_details`, `warehouse_export_request_details`, `warehouse_export_lots`,
   `product_export_details` (khuôn `2026_11_09_000001_add_hrm_contract_product_id_to_export_detail_tables`, ALGORITHM=INPLACE)

Không UPDATE dữ liệu cũ: HĐ đã lập trước đây không có KM (rehearsal mới 1 báo giá có KM).

## 9. Kiểm

- PHPUnit: Lập HĐ chép KM; Sửa KM (thêm/bỏ/đổi lựa chọn, vượt SL mua, chương trình hết hiệu lực); Gửi duyệt kiểm lại;
  YCXH 22 tạo / vượt / xuất xong cộng `exported_qty` / trừ tồn KM / hạch toán giá vốn; thanh lý chặn + qua; bản in có phần
  quà, ẩn giá; quyền giá vốn không lộ.
- Playwright + e2e: form Lập/Sửa/Xem HĐ khối KM; tab Xuất hàng khối quà; Thanh lý báo thiếu quà; ERP không chọn được BG HRM.

## 10. Câu hỏi bổ sung — ĐÃ CHỐT HẾT 25/11

1. ✅ **25/11 user chọn 3 — CHẶN NHƯ BÁO GIÁ**: còn chương trình hết hiệu lực / không còn áp dụng (theo KH + công ty HĐ)
   ⇒ Lưu / Gửi duyệt HĐ báo lỗi tại chương trình đó, phải bỏ đi. Lập HĐ từ báo giá: vẫn chép KM sang (không chặn tạo),
   lỗi hiện khi mở Sửa / Lưu / Gửi duyệt (giống `forQuotation` trả `is_active=false` để FE tô đỏ).
2. ✅ **25/11 user chọn 3 — KHÔNG làm nút đóng quà**; bỏ quà khách không nhận đi qua **phụ lục điều chỉnh (Đợt 4)**.
   Chấp nhận: tới khi có phụ lục, HĐ còn quà khách không nhận sẽ không thanh lý được. ⇒ Ghi yêu cầu vào Đợt 4: phụ lục
   phải giảm được SL tặng (không dưới SL đã xuất + đang xuất).
3. ✅ **25/11 user chọn 1 — KHÔNG ghi `used_qty`** (giữ như ERP): YCXH 22 chỉ cộng `exported_qty` trên HĐ.
   Đã kiểm: không code PHP nào (ERP lẫn HRM) ghi `used_qty` của `combo_campaign_products` /
   `combo_campaign_checkpoint_group_option_products`, chỉ JS đọc ⇒ giới hạn `max_qty − used_qty` hiện không giảm (ghi ngoài luồng).
4. ✅ **25/11 user: prod KHÔNG có HĐ hãng nào lập từ báo giá HRM** ⇒ chỉ chặn TẠO MỚI, không xử lý gì cho HĐ cũ
   (không cần nhánh riêng, không dọn code sửa có `hrm_quotation_id`).
5. ✅ **25/11 user chọn 1 — theo quyền Sửa HĐ**, không thêm mã quyền (đồng nhất báo giá: API `promotion-categories`
   không gắn mã riêng; `sale.khuyen_mai.manage` chỉ ERP, dùng khai báo danh mục).

## 10b. User chốt thêm 25/11 (sau review cuối)
- Thanh lý: GIỮ NGUYÊN luồng (chỉ nhận Có hiệu lực; xuất kho lần đầu ⇒ Đang thực hiện) — luồng quyết toán/thanh lý làm sau.
- Huỷ PXH loại 22 đã chốt ⇒ TRỪ LẠI `exported_qty` (khác loại 15).
- Bản in: phần "Hàng khuyến mại" đặt SAU Chi phí dịch vụ / Dịch vụ đi kèm, trước Vận chuyển.
- Được bật tạm :3060/:8060 (worktree wt-hd-khuyen-mai) để kiểm Playwright, xong tắt theo PID.

## 11. Ngoài luồng (ghi, chưa làm)

- Loại 15/20/21: PXH chốt xong PXK HRM vẫn ở 7 ⇒ Không duyệt được ⇒ xuất + hạch toán 2 lần (loại 22 đã chặn — user chọn 25/11).
- Thanh lý HĐ chỉ nhận Có hiệu lực; xuất kho lần đầu ⇒ Đang thực hiện ⇒ HĐ đã xuất không thanh lý được (user: giữ, làm cùng luồng quyết toán sau).

- `used_qty` danh mục CTKM không ai ghi (ERP + HRM) ⇒ giới hạn SL quà tổng của chương trình không có tác dụng.

- `ContractService::liquidate` không kiểm hàng BÁN chưa xuất hết — lệch với quà sau Phase 38.
