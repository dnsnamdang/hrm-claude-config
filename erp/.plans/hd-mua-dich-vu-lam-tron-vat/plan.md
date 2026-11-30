# HĐ mua dịch vụ không làm tròn tiền VAT → lệch số (30/11/2026)

Báo lỗi: EG.HDMDV-153-261127SN, EG.HDMDV-154-261128VT, EG.HDMDV-155-261127247 — tổng lẻ
(1,499,999.55 / 460,600.56 / 1,875,549.60). Prod `hrm_erp_gop`: 23/154 HĐ có `payed_cost` lẻ.

## Nguyên nhân
`get summary()` ở FE tính `vat_cost = vat_percent * amount / 100` không làm tròn, ở 3 màn:
- HĐ mua dịch vụ `buy_service_contracts/partials/BuyServiceContract.blade.php`
- Đề nghị hạch toán `buy_service_accounting_requests/partials/BuyServiceAccountingRequest.blade.php`
- Phiếu hạch toán `buy_service_accountings/partials/BuyServiceAccounting.blade.php` (ghi Nợ 1331 = `summary.vat_cost`)
Phiếu yêu cầu mua dịch vụ (`BuyServiceRequest.blade.php:64`) đã làm tròn `roundNumber(..., 0)`.

## Tasks
- [x] Làm tròn VAT về đồng `roundNumber(..., 0)` ở 3 partial trên
- [x] Kiểm công thức với số 3 HĐ: 71,429 → 1,500,000 · 34,119 → 460,601 · 138,930 → 1,875,550
- [x] Sửa dữ liệu prod 3 HĐ (user chọn chỉ 153/154/155): payed_cost + payment 265/266/267 → 1,500,000 / 460,601 / 1,875,550. 20 HĐ lẻ khác giữ nguyên
- [x] Sửa prod summary đề nghị hạch toán 127/128/129 (vat_cost 71,429 / 34,119 / 138,930), giữ trạng thái Không duyệt
- [x] Commit + push develop_02 `13919a514f`

### Checkpoint — 2026-11-30
Vừa hoàn thành: sửa FE 3 partial, đã push develop_02 `13919a514f` + gop_db `0bd6835e78`.
Đang làm dở: —
Bước tiếp theo: —
Blocked:
