# PXH HRM đồng bộ ERP (sau đợt rà lệch 11/12/2026)

## Quyết định đã chốt (user 11/12/2026)
1. **Port `updateHandoverDate`** — PXH loại 14/15 (HĐ hãng) và 16/17 (HĐ SC-BH) cập nhật `handover_date` + `payment_overdue_date`; phụ lục bổ sung cập nhật HĐ gốc. Bù dữ liệu prod: chờ user duyệt riêng.
2. Mọi thứ liên quan `is_zt`: không dùng nữa, không sửa.
3. **Xuất thẳng YCXH loại 7**: lập PXH thì PYCCH → 4 (ERP `ProductExportRequest::approve()` :2874-2879).
4, 5. Giữ cách HRM, không đổi.
6. Loại 1/2/5/8/11/13 (và 16): 0 phiếu từ trước tới nay ở cả YCXH/ĐNXK/PXK/PXH trên prod → không port.

## Đã làm (hrm-api, ✓push gop_db d198a5c9e 11/12, CHƯA deploy)
- `Modules/Finance/Services/ContractHandoverDateService.php` (mới): port `FirmContract::updateHandoverDate` + `FirmContractService::isExportedAndAccounted` (kể cả nhánh need_install → ngày biên bản nghiệm thu) và `WrServiceContract::updateHandoverDate/isExportedAndAccounted` (canAssignTask = `WrAssignTaskSourceService::contractAccessError + contractHasRemaining`).
- `ProductExportService`: bước 13 `refreshContractHandoverDate()` ở CẢ 2 đường hoàn tất (từ PXK + xuất thẳng); xuất thẳng loại 7 gọi `syncBranchTransferRequestStatus(4)`.
- `FirmContract::updateHandoverDate()` hết là stub no-op → gọi service (nên duyệt phiếu hạch toán dịch vụ cũng cập nhật như ERP `ServiceAccountingController:198`).
- Test: `Modules/Finance/Tests/Feature/ContractHandoverDateServiceTest.php` 8/8; `ServiceAccountingWriteApiTest` sửa ca cũ; `ProductExportErpParityTest` 27/27, `ProductExportPostingRegressionTest` 1/1.

## Khác ERP có chủ ý
- ERP `ProductExportsController@update` (lưu nháp → hoàn tất) chỉ gọi updateHandoverDate cho HĐ SC-BH, quên HĐ hãng; HRM gọi cho cả hai.

## Chưa làm
- Các nơi khác ERP gọi updateHandoverDate: `BorrowSellsController:320`, `WrAccountingServicesController:210/212` — chưa rà phía HRM.
- ĐNXK lập từ YCXH loại 7 ở trạng thái nháp: ERP approve() cũng đẩy PYCCH → 4, HRM chưa (chỉ đẩy 14 khi gửi).
- Bù prod: dry-run 11/12 → 21 HĐ (18 HĐ hãng + 3 HĐ SC-BH) đủ điều kiện, đang trống ngày. SQL soạn sẵn (handover = thời điểm PXH cuối, hạn TT = + over_date; 2 HĐ cần lắp đặt chưa có biên bản → handover giữ NULL). **✓ ĐÃ CHẠY 11/12 (user duyệt): firm 18 dòng + wr 3 dòng; giá trị trước khi chạy ở backup_before_backfill.tsv.**

## Liên quan cùng ngày
- PXH xuất thẳng chỉ lấy dòng `need_export=1` (YCXH 50103 hiện thừa hàng) — hrm-api `9b11f3c98` gop_db ĐÃ push, kiểm local YCXH 35662 (chưa thử lưu), CHƯA deploy.

### Checkpoint — 2026-12-11 17:20 (wrap up tự động)
Vừa hoàn thành: port updateHandoverDate + PYCCH→4 xuất thẳng loại 7 (hrm-api `d198a5c9e`, nhánh `gop_db`, ĐÃ push); bù prod 21 HĐ (18 hãng + 3 SC-BH) đã chạy 11:15, backup `backup_before_backfill.tsv`; 2 HĐ lắp đặt 31579/32836 chưa có BBNT → handover để trống.
Đang làm dở: không.
Bước tiếp theo: (1) deploy; sau deploy chạy lại dry-run để bù HĐ phát sinh giữa lúc backfill và lúc deploy; (2) rà phía HRM chỗ ERP gọi updateHandoverDate ở xuất bán mượn (`BorrowSellsController:320`) và hạch toán DV SC-BH (`WrAccountingServicesController:210/212`); (3) ĐNXK nháp từ YCXH loại 7 đẩy PYCCH → 4 như ERP approve().
Blocked:
