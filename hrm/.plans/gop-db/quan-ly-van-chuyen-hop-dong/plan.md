# Quản lý vận chuyển trên Hợp đồng dịch vụ CSKH — port ERP (gấp) — @cuong61n

Nhánh: gop_db · worktree `worktrees/trans-api` + `worktrees/trans-client` (từ origin/gop_db, chưa commit)

## Căn cứ ERP
- Nút: `WarrantyRepairContractsController.php:181-185` (cùng `canUnApproveContract()` — WrServiceContract.php:586-606), link `firmContract.getTransport?type=wr_service_contract`.
- Màn: `FirmContractController.php:1762-2046` (getTransport / searchGetTransport / printTransport / exportTransport) + view `sale/firm/contracts/detail_transport_firm_contract.blade.php` + truy vấn `AccountDetail::transportByStaffDeliveryContract()` + Excel `TransportByContractExcel` + mẫu in report_templates 56.
- Màn CHỈ ĐỌC (báo cáo), ERP không có thao tác lưu.

## Phase 1 — BE (10/12)
- [x] 10/12 Service `Modules/Finance/Services/ContractTransport/ContractTransportReportService.php` (port truy vấn ERP, thiết kế theo `type`, hiện chỉ bật `wr_service_contract`; lọc trước bút toán theo phiếu có YCXH của HĐ ⇒ 20s → ~3s, kết quả không đổi)
- [x] 10/12 Controller `ContractTransportController` + 3 route `finance/contract-transports/{type}/{id}` (index / export-rows / print-data)
- [x] 10/12 Đối chiếu ERP: chạy hàm ERP vs service HRM trên 16 HĐ có dữ liệu × 4 bộ lọc = 64 ca → TRÙNG KHỚP 100% (số dòng, 3 tổng tiền, mã phiếu)
## Phase 2 — FE (10/12)
- [x] 10/12 Component dùng chung `components/contract-transport/ContractTransportReport.vue` + Excel `exportContractTransportExcel.js`
- [x] 10/12 Trang `pages/customer-care/wr-service-contracts/_id/transport.vue`; bỏ `manage_transport` khỏi "chưa phát triển" ở DS (thêm `to`) + nút footer chi tiết điều hướng
- [ ] Test trình duyệt nhiều tài khoản — đang làm
## Cần user quyết
- Nút chỉ hiện khi HĐ CHƯA có YCXH (điều kiện Hủy duyệt) ⇒ màn luôn rỗng khi vào từ nút (ERP y vậy). HĐ bán ERP hiện nút theo trạng thái ≠ Đang tạo/Chờ duyệt/Từ chối.
- ERP bản wr bị hỏng: link `javascript:void(0)` không mở được; controller nạp FirmContract + JS cứng type=firm. HRM làm theo ý đồ (HĐ dịch vụ).
