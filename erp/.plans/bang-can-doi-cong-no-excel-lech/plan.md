# Bảng cân đối phát sinh công nợ — Xuất Excel/In lệch màn hình

Lỗi prod 30/11/2026. Etek Green (cty 7), TK 331, kỳ 01/10–30/11: file Excel có CÔNG TY CP VIROTECH
(khách 13500). Dữ liệu TK 331 của khách này nằm hết ở cty 1, cty 7 không có dòng nào.

Nguyên nhân: `PrintBalanceDebtService::getDataForPrint()` gọi `AccountDetail::searchByFilter($request)` KHÔNG truyền
`$permissions` → không lọc công ty. Màn hình (`searchDataBalance`) có truyền. Export/In còn thiếu
`mapDataBalanceDebt` + `filterMoneyBalance`, và view gửi money_from/money_to chưa parse.

## Tasks
- [x] Controller: tách `balanceDebtPermissions(Request)` dùng chung cho searchDataBalance / printBalanceDebt / exportBalanceDebt
- [x] Service: nhận `$permissions`, đi chung pipeline searchByFilter → mapDataBalanceDebt → filterMoneyBalance
- [x] View: export/print gửi money_from/money_to đã parseNumberString
- [x] Kiểm: so số dòng màn hình vs export cùng điều kiện (tinker trên DB prod, chỉ đọc, giả lập phạm vi Công ty)
  - Cty 7 TK331 01/10–30/11: màn 0 = export mới 0; export cũ 480 (có VIROTECH). Cty 7 không có bút toán 331 nào.
  - Cty 2 TK331 01/01–30/11: màn 14 = export mới 14 (cùng danh sách KH); export cũ 768.
  - Cty 2 + lọc Dư nợ cuối kỳ ≥ 1,000,000: màn 8 = export mới 8; export cũ 165.

## Còn tồn (chưa sửa — có từ trước)
- `balanceDebtPermissions` vẫn nhận `?is_all_company=1` / `?is_company=1` từ request → ai thêm tham số vào URL là nâng được phạm vi. Giữ nguyên để không đổi hành vi màn hình; cần hỏi trước khi gỡ.

### Checkpoint — 2026-11-30
Vừa hoàn thành: sửa + kiểm bằng dữ liệu prod
Đang làm dở: —
Bước tiếp theo: đã push develop_02 (5c7f5cdd73) — chờ deploy prod
Blocked:

### Checkpoint — 2026-11-30 (wrap up cuối ngày)
Vừa hoàn thành: push develop_02 `5c7f5cdd73` (14:31) + cherry-pick sang gop_db `0f0dfc00cb` (14:49, worktree tạm, không xung đột, đã so 4 file giống hệt develop_02; chỉ kiểm `php -l` trên gop_db). Không có số vé Redmine.
Đang làm dở: —
Bước tiếp theo: chờ deploy prod (lỗi chỉ hết sau deploy); hỏi user có gỡ lỗ hổng `?is_all_company=1` / `?is_company=1` không.
Blocked:
