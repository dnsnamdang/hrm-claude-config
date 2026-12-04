# Task 14 — Sổ giá HĐNT (PrincipleContractPriceBook)

- Tạo `Modules/Assign/Services/PrincipleContractPriceBook.php` (`linesFor(Contract $hdnt): array`, khoá `"{erp_product_id}|{unit_id}"`) và test `PrincipleContractPriceBookTest.php` (13 ca).
- Quyết định user 04/12: PLBS sau cùng thắng theo `customer_signed_at`, tie-break `id` (không dùng `approved_at`). HĐNT / PLBS không Có hiệu lực (status 6) không đóng góp.
- 1 truy vấn: JOIN `hrm_contracts` + LEFT JOIN `units` (lấy unit_name); dòng cha (`parent_id` NULL, có `erp_product_id`). Thứ tự: HĐNT trước, PLBS theo `customer_signed_at, id`, trong chứng từ `sort_order, id`.
- Giá `price` = `allocated_price` nếu có, không thì `quoted_price` (cùng quy tắc `Contract::lineUnitPrice` cho type 4/5; tính tại SQL row để giữ 1 truy vấn).
- RED: chạy test khi chưa có class ⇒ Errors 12 / Failures 1. GREEN: 13 tests OK.
- `--filter Principle Modules/Assign/Tests/Feature`: 152 OK (gồm 13 ca mới; 139 ở base).
- Không đụng code dùng chung ⇒ không chạy full suite Contract.
- Lưu ý: unit_id NULL được khoá thành `...|0`; PLBS Hết hiệu lực/Đóng bị loại (Hết hiệu lực không đóng góp theo quyết định).

## Fix round 1
- I1: HĐNT đóng góp khi status 6 hoặc (21 và `extend_from_status` = 6), khớp `activeScope`; PLBS vẫn chỉ status 6. Vẫn 1 truy vấn. Thêm 2 test (21 từ 6 đóng góp; 21 từ 20 không).
- Minor: comment ở dòng tính giá nói rõ khớp `Contract::lineUnitPrice`.
