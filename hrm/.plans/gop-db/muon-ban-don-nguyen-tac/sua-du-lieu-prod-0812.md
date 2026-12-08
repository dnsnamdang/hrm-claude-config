# Sửa số liệu 2 phiếu trên PROD TPE — 08/12/2026 (user cho phép)

| Bảng | id | Cột | Giá trị cũ | Giá trị mới |
|---|---|---|---|---|
| product_export_request_details (PYCXH-49708) | 345955 | allocated_price | 15979000 | 16500000 |
| borrow_sell_request_products (PYCXBHM-05763) | 13317 | allocated_price | 1290000 | 1231481.48 |
| borrow_sell_requests (PYCXBHM-05763) | 5763 | sum_amount_allocated | 1290000 | 1231481.48 |
| borrow_sell_requests | 5763 | vat_cost_allocated | 103200 | 98518.52 |
| borrow_sell_requests | 5763 | sum_amount_allocated_after_vat | 1393200 | 1330000 |

Lúc sửa cả 2 phiếu chưa có chứng từ xuất. `updated_at` giữ nguyên.

| borrow_sell_requests (PYCXBHM-05758, 05763; sau deploy ~13:56) | 5758, 5763 | type | 3 | 1 |

Đã ghi 13:33:47 08/12/2026, đọc lại khớp. ⚠️ Lưu lại phiếu trước khi code lên prod sẽ ghi lại giá sai.

## Lần 2: 17:57:41 08/12/2026 (user cho phép), gỡ PYCXBHM-05761 và 05762

Hai HĐ chọn hiệu lực "đặt cọc lần đầu" nhưng không có đợt cọc, khách đã ký nên không sửa được trên màn hình.

| Bảng | id | Cột | Giá trị cũ | Giá trị mới |
|---|---|---|---|---|
| hrm_contracts | 17, 24 | effective_condition | 2 | 1 |
| hrm_contracts | 17, 24 | status | 17 | 6 (qua `activateIfEffective`, có lịch sử, báo người lập) |
| hrm_contracts | 17, 24 | effective_date | NULL | 2026-12-08 |
| hrm_contracts | 17 / 24 | execution_end_date | NULL | 2026-12-28 / 2026-12-11 |
| hrm_contracts | 17 / 24 | updated_by | 1139 / 101 | NULL (chạy không đăng nhập, như lệnh lịch) |
| borrow_sell_requests | 5761, 5762 | type | 3 | 1 |

HĐ 19 cùng cảnh (KH đã ký, đặt cọc, không có đợt cọc), chưa xử lý.
