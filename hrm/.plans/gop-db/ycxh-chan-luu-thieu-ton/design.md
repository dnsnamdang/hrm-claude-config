# YCXH chặn lưu khi kho không đủ tồn — theo ERP (mọi loại)

**Nhánh:** `gop_db` · **Người làm:** @nguyentrancu97 · **Ngày:** 10/12/2026

## Bối cảnh
User báo: làm YCXH hàng không có tồn thì HRM không báo, đến ĐNXK mới báo hết hàng. ERP báo ngay ở YCXH.
HRM trước đây chỉ hiện cảnh báo vàng "tồn < SL" và KHÔNG chặn lưu (quyết định cũ ở
`ycxh-port-erp-day-du/plan.md` dòng "Cảnh báo tồn < SL … KHÔNG chặn lưu") → **quyết định đó bị đảo** theo yêu cầu user 10/12.

## Quy tắc (bám ERP `ProductExportRequestDetail.is_valid` + `can_submit`)
Theo đơn vị của dòng; dòng `need_export = 0` bỏ qua.

| Loại | Trần được xuất |
| --- | --- |
| 7 (ĐC chi nhánh) không xuất thẳng | không kiểm |
| 15, **22** (KM HĐ HRM — HRM tự quyết bám 15) | ≤ tồn kho KM (`in_promotion_stock`) |
| 11, 14, 17, **20, 21** (không xuất thẳng) | ≤ min(tồn + đang giữ của mình, tồn kho) − tồn KM |
| 12 (hàng gửi) | ≤ SL đang giữ (`hold_qty`) |
| 18 | ≤ tồn − tồn KM |
| Xuất thẳng (mọi loại có ô Xuất thẳng, kể cả 7) | TỔNG các dòng cùng SP (quy đơn vị gốc) ≤ tồn xuất thẳng (min(tồn kho, nhập thẳng của NV − YCXH xuất thẳng chờ duyệt)) − tồn KM |
| Còn lại | ≤ tồn − tồn KM |

- **FE chặn MỌI nút, kể cả Lưu nháp** (ERP `can_submit` chặn cả nháp). Báo đỏ dưới ô SL:
  `Kho không đủ số lượng xuất (cần X, được xuất Y).` — giữ nguyên số user gõ.
- **BE**: chỉ chặn xuất thẳng (đúng ERP `validateProductExportDirect`, chạy cả store + update) —
  `products: Số lượng xuất không được vượt quá số lượng tồn!`. Các loại khác ERP cũng chỉ chặn FE.
- Không xử lý `is_zt` của HĐ hãng (ERP nhánh nha khoa, HRM không có).

## Thay đổi
- BE `StockService::importDirectQty()` (tách từ `exportCapacity`), `getCompanyLineStocks` hỗ trợ `is_export_direct`;
  `stock-of-products` trả thêm `in_warehouse / prepick_qty / in_promotion_stock / unit_coefficient`, nhận `is_export_direct`
  không cần kho; `ProductExportRequestService::assertExportDirectStock()` gọi ở mọi đường tạo/sửa.
- FE util mới `utils/finance/ycxhStockRule.js` (`exportLimit`, `stockLineError`, `baseQtyByProduct`) dùng chung cho
  `ProductExportRequestForm.vue` + `ManualLinesTable.vue`.
