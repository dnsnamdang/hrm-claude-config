# Task 3 — Báo giá NT BE: báo cáo

Status: DONE. Commit: xem `git log -1` (feat(quotation): báo giá nguyên tắc ...), chưa push.

## Đã làm
- `Services/QuotationPrincipleRules.php` (mới): nguồn duy nhất của luật. `payloadErrors()` (FormRequest) + `stateErrors()` (bản ghi đã lưu), trả mọi key sai cùng lúc.
- `Quotation::assertPrincipleRules()`: ném ValidationException (đủ key); gọi ở create (cuối transaction), update (cuối transaction), `assertSubmittable` (đầu tiên; phủ cả submit / create-and-submit / preview).
- `Concerns/ValidatesPrinciple` trait dùng trong Store/Update request (withValidator->after, một 422). `is_principle` chỉ khai ở Store rules (`nullable|boolean`); Update không khai => validated() bỏ => cờ không đổi; luật update theo cờ ĐANG LƯU.
- Service: create ghi `is_principle`; update bỏ qua `keep_saved_erp_prices` với báo giá NT; list filter `is_principle` (0/1) ở `applyListFilters`; controller update rethrow ValidationException của báo giá NT (không gộp còn dòng đầu).
- Resource: `is_principle`, `quotation_kind_name` ("Báo giá nguyên tắc"/"Báo giá thường") ở QuotationResource + DetailQuotationResource.

## Luật và key payload
- customer_id: bắt buộc, `customers.employee_agent_id == auth()->id()` (key `customer_id`). project_id / pricing_request_id / bom_list_id bị cấm.
- KM: `promotions` · giảm giá tổng: `quotation_discounts` · giảm giá dòng: `products.*.discount_percent|discount_amount|allocated_discount_amount` (báo lỗi key `products`), tương tự `service_items` · vận chuyển: `shipping_discount`, `shipping_allocated_discount`.
- VNĐ: `currency_id` (code 'VND' hoặc 'VNĐ'; DB local id 1 = 'VNĐ').
- Giá niêm yết: hàng ERP bị `enforceErpProductPrice` ép sẵn như báo giá thường (bỏ giá FE); state check đối chiếu bằng `repriceErpItems` (theo bảng giá + công ty báo giá) và báo `products` nếu lệch / thiếu giá niêm yết / có hàng tạm (hàng tạm không có giá niêm yết nên bị cấm).
- KHÔNG có key payload cho "doanh số vượt trội" và "chi phí khác" ở báo giá HRM => không chặn gì (không bịa). `service_items` (Dịch vụ đi kèm) vẫn cho phép theo spec 3.1.

## TDD
- RED (t3-red.txt): 1 error + 8 fail / 10 (sale_unchanged pass sẵn).
- GREEN: `QuotationPrincipleTest` OK (10 tests, 48 assertions).
- Regression `--filter Quotation Modules/Assign/Tests`: baseline 104 tests, 4 errors, 3 failures; sau: 114 tests, 4 errors, 3 failures. Danh sách 7 ca lỗi giống hệt (ProductProjectReuseYchgTest x2, QuotationDirectExportShowChildrenTest x2, BomQuotationGoldenTest x3) = đã lỗi từ trước, không do task này.

## Lưu ý
- `copy()` / sao chép báo giá NT không mang cờ is_principle (sinh báo giá thường) — chưa xử lý, ngoài phạm vi brief.
- Test dùng KH 8 + hàng ERP 3967 (giá 270,000 bảng 1, công ty 1) trên DB rehearsal; mỗi ca rollback.
- File: Modules/Assign/{Services/QuotationPrincipleRules.php, Http/Requests/Quotation/Concerns/ValidatesPrinciple.php, Http/Requests/Quotation/Quotation{Store,Update}Request.php, Services/QuotationService.php, Entities/Quotation.php, Transformers/{Quotation,DetailQuotation}Resource.php, Http/Controllers/Api/V1/QuotationController.php, Tests/Feature/QuotationPrincipleTest.php}

## Follow-up (sao chép + màu badge)
- `copy()` mang `is_principle` từ nguồn; cuối copy() gọi `assertPrincipleRules()` (NV đại lý = người ĐANG sao chép) ⇒ không phải NV đại lý thì ValidationException 422 key `customer_id` và rollback. `copy-draft` đi qua copy() nên cùng hành vi (chọn "từ chối ngay ở copy-draft", vì copy-draft hiện đã chặn 403/422 từ gate copy()). Giá do copy() vốn đã định lại theo giá ERP hiện hành; state check xác nhận = niêm yết.
- Lưu bản sao (`POST` store với `copied_from_quotation_id` của báo giá NT): create() ép `is_principle=1` và StoreRequest áp luật NT dù FE không gửi cờ.
- Resource (list + detail): `quotation_kind_name` ("Báo giá tổng" / "Báo giá nguyên tắc" / "Báo giá thường"), `quotation_kind_color` (tổng `#0EA5E9`, NT `#2563EB`, còn lại null). `is_principle` đã có.
- Tests: QuotationPrincipleTest 12 ca OK (68 assertions; 2 ca mới không chụp RED trước). Regression: 120 tests, 4 errors, 3 failures, đúng 7 ca baseline.
