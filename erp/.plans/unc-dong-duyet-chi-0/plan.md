# UNC: cho phép dòng duyệt chi = 0 (04/12/2026)

Báo lỗi: UNC từ ĐNTT 5945 (EG.DNTT1126.00107) không lưu/duyệt được — dòng K1.10 KT công nợ điều chỉnh về 0
(payment_money_accountant_debt = payment_money_chief_accountant = 0), store rule `details.*.payment_money_approve min:1` chặn.
Prod: chỉ 1 phiếu dính (đã SELECT hrm_erp_gop). Hạch toán `saveAccountsDetail` vốn bỏ qua dòng ≤ 0.

## Tasks
- [x] Store rule: `min:1` → `min:0`, thêm kiểm tổng duyệt chi > 0 (BillPaymentAuthorizationStoreRequest)
- [x] Update rule: không có min — không cần sửa
- [x] Commit+push develop_02 834515673b (04/12)
- [x] Cherry-pick lên gop_db 1303099de6 (04/12)
- [ ] Deploy prod (user)

### Checkpoint — 2026-12-04 17:15 (wrap up tự động)
Vừa hoàn thành: rule min:0 + tổng > 0 + push develop_02 `834515673b` / gop_db `1303099de6`.
Đang làm dở: —
Bước tiếp theo: user deploy prod → kế toán lập UNC từ ĐNTT 5945.
Blocked: —
