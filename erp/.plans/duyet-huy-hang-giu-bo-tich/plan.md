# Plan
- [x] Tái hiện lỗi bỏ tích trên DB local (rollback)
- [x] Sửa backend (còn 2 file: `PrepickCancel.php`, `PrepickCancelRequest.php`)
- [x] Gỡ chỗ chặn vượt SL yêu cầu theo #11202, chạy lại 8 ca đạt (ca vượt yêu cầu nay duyệt được)
- [x] Chạy 8 ca qua `PrepickCancelsController::store` (rollback): bỏ tích, duyệt đủ, một phần, vượt yêu cầu, bỏ tích hết, khác công ty, không quyền, SL 0
- [ ] Bấm thử trên trình duyệt
- [x] Commit + push + deploy prod (`f2b97fd622`)
- [ ] Đồng bộ checkout ERP ở máy (`gop_db` rẽ khỏi origin, chậm 133 commit; commit `08ba215ea7` ở máy trùng nội dung `f2b97fd622`)

### Checkpoint — 08/12/2026
Vừa hoàn thành: sửa code + kiểm 8 ca ở local.
Đang làm dở: không. Code chưa commit, nằm ở `TanPhatDev` nhánh `gop_db`.
Bước tiếp theo: bấm thử trình duyệt, user cho phép thì commit + push.
Blocked:

### Checkpoint — 08/12/2026 19:45
Vừa hoàn thành: ĐÃ DEPLOY PROD TPE 08/12 19:42 (hrm-api `d4d972e84`, ERP `f2b97fd622`), không migration. Phiếu IT: `HRM/docs/deploy-prod/2026-12-08-huy-hang-giu-theo-cong-ty.md`
Đang làm dở: không
Đã gỡ quyền "Quản lý giữ hàng" khỏi TPE_Nhân viên kinh doanh trên prod lúc 19:40 (có lịch sử phân quyền)
Bước tiếp theo: bấm thử giao diện; chờ user quyết các vai trò khác (EG kinh doanh, Marketing, Trưởng phòng)
Blocked:
