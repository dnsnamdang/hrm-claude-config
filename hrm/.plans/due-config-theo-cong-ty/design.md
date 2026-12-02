# Cấu hình chặn luồng hàng quá hạn — tách theo công ty đang thao tác (02/12/2026)

## Yêu cầu
User: "Cấu hình chặn luồng quá hạn chưa tách ra theo từng công ty. sửa giúp tôi" (màn Bán hàng › Quy chế - Thiết lập › Cấu hình chặn luồng hàng quá hạn, `/admin/due-configs`).

## Hiện trạng (đã kiểm code)
- Dữ liệu đã lưu theo công ty (`company_due_configs`), nhưng màn bày tab MỌI công ty đang hoạt động; ai có quyền cũng sửa cấu hình mọi công ty, 1 lần Lưu gửi trọn `config_companies`.
- Chỗ CHẶN THẬT (`CheckDueConfig`, `CheckProductExportRequestDueConfig`, `CheckProductImportRequestDueConfig`, `DueConfigController::createCheck`) lấy `auth()->user()->info->company_id` = công ty GỐC (HRM `EmployeeInfo` không có accessor company_id — đã grep). Trái quy ước CLAUDE.md "Công ty hiện tại = `CurrentCompany::id()`".

## Cách làm (đã chọn)
Theo khuôn các màn Quy chế khác (công ty = công ty đang thao tác, đổi công ty thì trang tải lại nhờ company-guard):
- BE `GET finance/due-configs` trả `company {id,name}` + `due_config_ids` của `CurrentCompany::id()`; bỏ `companies`/`config_companies`.
- BE `PUT finance/due-configs` nhận `due_config_ids` (mảng id), chỉ ghi công ty đang thao tác. Không xác định được công ty → 422.
- 3 middleware chặn + `createCheck` đổi sang `CurrentCompany::id()` để đọc đúng cấu hình của công ty đang thao tác.
- FE bỏ tab công ty; tiêu đề lịch sử "Lịch sử chỉnh sửa - <tên công ty>", entity-id = công ty hiện tại.

## Phương án đã loại
- Giữ tab nhiều công ty nhưng lọc theo quyền từng công ty: phức tạp, khác mọi màn quy chế khác.

## Ngoài phạm vi
- `BorrowExtendRequestDefinition` dùng `company_id` của phiếu — đúng, không đổi.
