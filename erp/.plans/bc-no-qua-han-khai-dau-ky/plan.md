# BC công nợ quá hạn — dòng khai đầu kỳ vẫn hiện dù đã thu hết (11/12/2026)

Báo lỗi: HĐ HDDV_TPE_KD3_25_0013_2402.25.KD3/TP-VTS8 (KH 29TPHPHO-22). Bản khai TPE.CNĐKHĐ.00549 là OpeningContract 1006, Nợ 1311 1,612,017, có tích quá hạn, BGNT 16/04/2025.
Màn /admin/reports/handle-debt-overdue vẫn hiện 1,612,017 và 604 ngày.

## Gốc lỗi
- `HandleDebtOverDueService::getDeclareOverDueRows()` (ERP) lấy nguyên `dept_value` làm số dư đầu kỳ, với debt = has = 0. Hàm không đọc sổ `account_details`.
- Nguồn chính chỉ quét FirmContract và WrServiceContract, nên khoản thu ghi trên OpeningContract không bao giờ trừ vào dòng khai báo.
- Prod: OpeningContract 1006 có Nợ 1,612,017 (bút toán khai báo ngày 01/08/2025), sau đó Có 1,612,017 (ngày 25/06 và 06/10/2026). Số dư thực bằng 0.
- Bản port HRM `CustomerDebtOverdueReportService::declaredRows()` dính cùng lỗi.

## Tasks
- [x] ERP: tính begin/debt/has của dòng khai báo theo sổ, đúng tài khoản ghi trên bản khai. Nếu chưa có bút toán thì giữ cách cũ (lấy dept_value). Lọc theo điều kiện begin + debt - has > 0.
- [x] HRM: sửa tương tự, dùng leftJoinSub.
- [x] HRM: thêm test `test_dong_khai_dau_ky_lay_so_du_theo_so_thu_het_thi_rot`.
- [x] Test HRM CustomerDebtOverdueReportTest 13/13 OK; ERP tinker đọc prod: 10 bản khai → 8 dòng (VTS8 + CSKH-DONGDOHC đã thu hết bị loại).
- [x] ✓push gop_db 11/12: ERP fc38f52617, HRM hrm-api 80790a2a7. CHƯA deploy.
- [ ] Deploy ERP + HRM gop_db; kiểm màn /admin/reports/handle-debt-overdue (ERP) và BC công nợ quá hạn HRM trên trình duyệt.

### Checkpoint — 2026-12-11 17:20 (wrap up tự động)
Vừa hoàn thành: dòng khai đầu kỳ lấy số dư theo sổ `account_details` (đúng TK bản khai) ở ERP `HandleDebtOverDueService::getDeclareOverDueRows` và HRM `CustomerDebtOverdueReportService::declaredRows`. ERP `fc38f52617` + hrm-api `80790a2a7`, nhánh `gop_db`, ĐÃ push. Không cần sửa data.
Đang làm dở: không.
Bước tiếp theo: deploy; kiểm HĐ HDDV_TPE_KD3_25_0013_2402.25.KD3/TP-VTS8 không còn hiện; chưa kiểm trình duyệt.
Blocked: chờ deploy.
