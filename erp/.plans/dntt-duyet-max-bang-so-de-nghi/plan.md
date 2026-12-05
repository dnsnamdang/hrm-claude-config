# Đề nghị thanh toán — các bước duyệt được duyệt tối đa bằng số đề nghị chi (05/12/2026)

Phản hồi: KD đề nghị 10tr → KT công nợ duyệt 5tr → KT trưởng/BGĐ chỉ duyệt max 5tr. Yêu cầu: mọi bước duyệt max = số đề nghị chi. VD dev: bill_payment_requests/5252.

## Nguyên nhân
FE `resources/views/partials/classes/IncomeExpenditure/BillPaymentRequestDetail.blade.php` — setter từng bước chặn theo bước liền trước:
- `payment_money_manage` ≤ `payment_money_request` (đúng)
- `payment_money_accountant_debt` ≤ `payment_money_manage` (sai)
- `payment_money_chief_accountant` (KT trưởng + BGĐ dùng chung cột) ≤ `payment_money_accountant_debt` (sai)
BE (`BillPaymentRequestController::update`, StoreRequest) không chặn theo bước trước.

## Sửa
- [x] Setter `payment_money_accountant_debt` + `payment_money_chief_accountant`: chặn theo `_payment_money_request`. Giữ nguyên tự điền mặc định = số bước trước (`after()`).
- [x] 05/12 push: develop_02 `95b58f8df5`, gop_db `bf6ca9c419` (cherry-pick không conflict). Chỉ FE, không migrate.
- [ ] Kiểm dev phiếu 5252 (sau deploy).

### Checkpoint — 2026-12-05 (wrap up tự động)
Vừa hoàn thành: FE `BillPaymentRequestDetail` — KT công nợ + KT trưởng/BGĐ duyệt tối đa bằng số đề nghị chi; ✓push develop_02 `95b58f8df5` + gop_db `bf6ca9c419`. Không migrate.
Đang dở: chưa thử trên màn.
Bước tiếp theo: sau deploy thử lại phiếu 5252 trên dev-erp.
