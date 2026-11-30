# Plan — #12319 Thêm mã công ty trước mã phiếu (màn của @khoipv)

Redmine http://quanly.dnsmedia.vn/issues/12319 (bản sao #12316 — Trần Cư đã làm 12 màn của mình, commit api `a92d4a153`).
Yêu cầu: mã phiếu tự sinh của các màn thuộc phân công @khoipv đổi sang `{mã cty}.{TIỀN TỐ}.{YYYY}{id 6 số}` (vd `TPE.YCLDBG.2026001441`),
CHỈ khi tạo mới — bản ghi cũ giữ mã. Dùng helper sẵn có `companyDocumentCode($prefix, $id, $companyId)` (`app/Helper/FormatHelper.php`).

## Task (2026-11-30, @khoipv)
- [x] 1. Kiểm kê (agent Explore) các feature @khoipv: 35 nơi sinh mã — 7 đã đúng khuôn (Hạch toán mua DV + YC, PGV, PNKQ, PDKQ, YC lắp đặt, YC giao việc khác), 28 cần sửa. User chốt 30/11: sửa CẢ 28 (kể cả chứng từ kế toán đánh số theo tháng)
- [x] 2. 18 nơi đã sinh SAU khi có id → đổi công thức sang `companyDocumentCode()`:
  PYCHTBS (YC hạch toán bổ sung) · PYCCH (YC chuyển hàng) · PYCXHM / PXHM (YC xuất / phiếu xuất hàng mượn — PXHM lấy cty phiếu cha) ·
  BBXLKKHH · PXHĐCKK · PNHĐCKK · PXKĐCKK · PNKĐCKK · PĐCVT · KHKKVT · KKVT · KHKKHH · KHTKK · KKK · BHNK (bỏ tham số companyCode) ·
  PXL (`WarehouseReExportService`, cty PNK) · BBGN (`HandoverProductRecordStoreService`, giữ fallback TPE như ERP)
- [x] 3. 8 nơi đếm `MAX+1` theo tháng (`{cty}.{PREFIX}{mmyy}.{5 số}`) → entity bỏ `static generateCode()`, thêm `temporaryCode()` (INSERT) +
  `assignCode()` (ghi mã thật ngay sau lần lưu đầu, trong transaction): PT · DNTT (Đề nghị thu tiền) · PC · DNTT (Đề nghị thanh toán) · UNC ·
  PKT · DNDCCN · YCVC
- [x] 4. 2 biên bản bàn giao (CustomerCare): BBBG (`autoGenerateCode` đếm tiếp) + BBBGSB (đếm theo năm, bảng không có company_id → cty người tạo) → mã tạm + ghi mã theo id
- [x] 5. 2 API xem trước mã (`bill-adjust-depts/generate-code`, `bill-adjust-dept-requests/generate-code`): FE không gọi → trả `code: ''`, bỏ `BillAdjustDeptRequestService::previewCode()`
- [x] 6. Test: sửa assert dạng mã ExcShortageApiTest / WarehouseInventoryExportApiTest / WarehouseInventoryImportApiTest (regex khuôn #12316)
- [x] Verify: `php -l` mọi file sửa; cột `code` 28 bảng đều varchar(255); không chỗ nào tách mã theo tiền tố cũ; smoke 28 hàm sinh mã (id giả, rollback) ra đúng `TPE.{PREFIX}.2026{id6}`; chạy thật bill_adjust_dept_requests (rollback): mã tạm → `TPE.DNDCCN.2026010321`, phiếu kế `…010322`; PHPUnit ExcShortageApiTest 12/12 OK. 2 test WarehouseInventory* vẫn lỗi 403/409/405 CÓ SẴN (quyền local chưa sync — memory test_permission_via_company_role), không tới bước sinh mã. CHƯA tạo phiếu thật qua trình duyệt

### Checkpoint — 2026-11-30
Vừa hoàn thành: #12319 — 28 nơi sinh mã + 2 API xem trước (BE, không đổi FE)
Đang làm dở: —
Bước tiếp theo: user tạo thử vài phiếu trên dev (Phiếu thu/chi, KH kiểm kê, BB bàn giao) → commit → chuyển #12319 "Code xong chờ test"
Blocked:
