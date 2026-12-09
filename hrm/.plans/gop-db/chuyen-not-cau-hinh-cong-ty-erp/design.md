# Chuyển nốt cấu hình màn Công ty ERP sang Khai quy chế HRM + ẩn ô không còn dùng

Ngày: 09/12/2026 · Nhánh: `gop_db` (hrm-api, hrm-client, ERP TanPhatDev)

## Yêu cầu (lời user)
1. "chuyển tất cả cấu hình đang lấy ở màn sửa công ty ERP sang khai cấu hình quy chế (Ví dụ: tỷ lệ CK dịch vụ tân phat, % tỷ khấu vật tư Tân Phát,... rà soát các mục khác)"
2. "ô nào hiện không dùng ở đâu hoặc dùng ở những màn đã không sử dụng thì ẩn đi tránh nhầm, đồng thời chuyển đủ các cột còn thiếu sang hrm."

## Cách rà
- Đếm nơi ĐỌC của từng cột (ERP app+views, hrm-api, hrm-client), loại chính màn khai báo.
- Màn "còn dùng hay không" đối chiếu DB production `hrm_erp_gop` (chỉ SELECT, 09/12):
  `project_analysis` 0 dòng, `project_contracts` 0, `service_quotations` 0 → màn Phân tích dự án ERP không dùng;
  `service_accounting` 1.923 dòng (475 từ 09/2026) → còn dùng; `firm_quotations.delivery_cost>0` 2.095 dòng cập nhật từ 09/2026 → popup phí vận chuyển còn dùng.

## Quyết định
### A. Chuyển sang HRM (ghi thẳng cột/bảng ERP cũ, không tạo bảng mới)
| Cột | Nơi đọc còn dùng | Tab HRM | Nhãn |
|---|---|---|---|
| old_customer_discount_percent | HRM WrQuotationController, ERP BH sửa chữa | Chiết khấu | % Giảm giá dịch vụ sản phẩm Tân Phát |
| old_customer_discount_supplies_percent | như trên | Chiết khấu | % Giảm giá vật tư sản phẩm Tân Phát |
| coefficient_price_delivery | popup phí vận chuyển báo giá ERP | Chiết khấu | Hệ số tính giá vận chuyển |
| department_main_commissions_percent | ERP SupportAccountingService | Báo giá & HĐ | % Hoa hồng phòng thực hiện |
| departments_support_commissions_percent | HRM WrServiceContractSupportAccounting, ERP SupportAccounting | Báo giá & HĐ | % Hoa hồng các phòng hỗ trợ |
| contract_performance_bonus_percent | HRM WrServiceContractSupportAccounting | Báo giá & HĐ | % Thuế thực hiện hợp đồng |
| deposit_percent | ERP ServiceAccountingService + cron update:contract-waiting-monthly-accounting | Báo giá & HĐ | % Đặt cọc xuất hàng (điều kiện hạch toán hoa hồng) |
| prepick_other_value | HRM PrepickApprovalRouteService | XNK | Giá trị giữ hàng khác |
| bảng company_interval_customer_cares (month) | HRM CustomerCareIntervalReportService, ERP ReportController | Báo giá & HĐ | Thời gian theo dõi CSKH (tháng) — bảng con, chống trùng tháng như ERP |

Không bắt buộc (khớp prod: cty 5–11 nhiều cột 0/NULL). % → rule tự sinh 0–100.

### B. Ẩn (gỡ khỏi màn HRM, GIỮ cột DB, không xoá dữ liệu)
| Cột | Lý do |
|---|---|
| per_discount_service, per_discount_prod_service | Không nơi nào đọc |
| quotation_footer (configs) | Không nơi nào đọc (FE đã không hiện, gỡ nốt khỏi registry) |
| maximum_market_cost_percent | Chỉ màn Phân tích dự án ERP đọc (prod 0 dòng) |
| profit_percent (phòng ban, tab Quy chế khác) | Không nơi nào đọc ngoài màn khai báo |
| pre_deposit_fund_before_export | Chỉ màn Phân tích dự án đọc → KHÔNG chuyển, gỡ khỏi form ERP |

### C. ERP thôi ghi (HRM là nơi duy nhất)
- Màn **Quy chế công ty** ERP (`company.getRegulations` + `company.postRegulations`): sau đợt này mọi ô trên màn đều đã có ở HRM → chặn cả màn bằng `productMovedToHrm:company-regulations` (trang báo + link `/sale/regulation-config`). Lịch sử thay đổi cũ vẫn xem được.
- Form **Thêm/Sửa công ty** ERP: gỡ các ô cấu hình (13 ô đã có ở HRM + 7 ô chuyển đợt này + 2 ô ẩn), thay bằng 1 dòng link sang HRM; controller bỏ rule + bỏ gán các cột này (ERP không ghi đè giá trị HRM). Thông tin pháp nhân (tên, mã, MST, địa chỉ, nhóm cảng đến…) giữ nguyên.

## Cách làm đã cân nhắc
1. **(chọn)** Thêm field vào `RegulationTabRegistry` + `data.js`, ERP chặn màn quy chế và gỡ ô form → 1 nơi ghi, có lịch sử/hẹn ngày.
2. Giữ ERP ghi song song → 2 nơi ghi đè nhau, HRM mất lịch sử. Loại.
3. Chỉ gỡ từng thẻ ở màn quy chế ERP như tiền lệ 51918163e3 → màn còn lại toàn ô trùng HRM. Loại.

## Ngoài phạm vi
- Không drop cột. Không sửa luồng đọc ở ERP/HRM.
- Màn Phân tích dự án ERP giữ nguyên (đọc giá trị cũ trong DB).
