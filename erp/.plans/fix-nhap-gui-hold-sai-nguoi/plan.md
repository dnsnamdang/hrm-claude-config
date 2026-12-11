# Plan — fix nhập gửi giữ hàng sai người
- [x] Điều tra gốc lỗi (data prod + code ERP/HRM)
- [x] Sửa hrm-api: ĐNNK từ YCNH + PNK kế thừa người yêu cầu
- [x] Kiểm tinker local
- [x] Chạy run_prod.sql trên prod 11/12 (4 hold chuyển đúng người; backup_before_fix.tsv)
- [x] Sửa ecr mọi loại từ 08/12: 44 ĐNNK, 54 PNK, 35 PNH → 0 lệch
- [x] Push hrm-api gop_db f984a4916 (CHƯA deploy)
- [x] So sánh từng loại PNH HRM vs ERP (11/12, xem design.md): hạch toán, tồn KT, gửi, giữ, nhập thẳng

## Đợt 2 — sửa lệch PNH theo ERP (user duyệt 11/12: 1 làm, 2 ok, 3 ok, 5 giữ HRM)
- [x] 1. Bút toán bốc xếp hình thức Công ty (Nợ TK tab / Có 33481 theo người làm) — ProductImportService::postCompanyArrangeAccounting, gọi cuối handleCompleted. Kiểm: PNH-12161 local khớp 24/24 dòng ERP (khác work_id: data cũ NULL, nay mặc định 29 như ERP hiện tại)
- [x] 2. Loại 4/9 không gắn HĐ: bỏ giá vốn + nội địa (SaleReturn…/BorrowSellReturn…ProductImportAccountingService)
- [x] 3. value_before/value_after log nhập theo FIFO (StockValueFifoService) — Entity ProductImport::updateWarehouse. Kiểm: fifoValue khớp 300/300 log ERP; updateWarehouse chạy thử PNH-12238 (rollback) OK
- [x] 4. company_id hold/prepick/asl — user chốt 11/12 GIỮ NHƯ HRM (cty của phiếu); prod 0 dòng lệch từ 07/2026
- [x] Commit/push hrm-api gop_db d9a6f5d6c 11/12 — CHƯA deploy

### Checkpoint — 2026-12-11 17:20 (wrap up tự động)
Vừa hoàn thành: đợt 1 sửa người yêu cầu ĐNNK/PNK (hrm-api `f984a4916`) + fix data prod (4 hold PNH-18425/18426/18427, 44 ĐNNK, 54 PNK, 35 PNH; backup `backup_before_fix.tsv`); đợt 2 PNH bám ERP (bốc xếp cty 33481, bỏ giá vốn loại 4/9 không HĐ, value_after FIFO; giữ company_id như HRM) — hrm-api `d9a6f5d6c`. Cả 2 commit nhánh `gop_db`, ĐÃ push origin.
Đang làm dở: không.
Bước tiếp theo: deploy hrm-api gop_db; sau deploy chạy lại truy vấn "lệch người yêu cầu" ĐNNK/PNK/PNH để bắt phiếu phát sinh giữa lúc fix data và lúc deploy.
Blocked: chờ deploy.
