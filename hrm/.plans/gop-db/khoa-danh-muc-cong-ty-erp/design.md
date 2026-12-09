# Khoá danh mục Công ty ERP → điều hướng HRM

## Vì sao
User 09/12/2026: "khóa danh mục Công ty bên ERP điều hướng sang hrm". Gộp DB: HRM `/human/company` ghi chung bảng `companies`; giữ 2 nơi sửa dễ đè nhau.

## Rà soát ô form ERP vs HRM
| Ô ERP | HRM | Xử lý |
|---|---|---|
| Tên tiếng Anh (english_name) | thiếu | THÊM — ERP OrderSummary in ĐĐH nước ngoài đọc |
| Địa chỉ tiếng Anh (english_address) | thiếu | THÊM |
| Website | thiếu ô (có fillable) | THÊM |
| Quốc gia (nation_id) | — | BỎ: không phải cột companies, chỉ để lọc tỉnh |
| Nhóm cảng đến (group_end_port) | — | ẨN: không nơi nào đọc |
| Mã chương, Mã ngành, Mô tả công việc | — | ẨN: không nơi nào đọc |
| Kỳ quyết toán | có `/human/company/{id}/config_settlement_period` | — |
| Cấu hình thưởng cuối năm | có ở Quy chế - Cấu hình (company_bonus_end_year_configs) | — |
| Ô quy chế/cấu hình | đã chuyển (việc chuyen-not-cau-hinh-cong-ty-erp) | — |

## Quyết định
- HRM tạo công ty sinh dòng `configs` (clone công ty 1 + contract_rows) như ERP `seedDefaultConfig` — thiếu thì Quy chế - Cấu hình 500.
- Xoá: giữ HRM như cũ (đổi trạng thái về 0).
- ERP chặn bằng `productMovedToHrm`: danh sách/thêm/sửa/xoá/kỳ quyết toán/thưởng cuối năm (GET + POST). Giữ mở `searchData`, lịch sử quy chế, `checkProductApprove`, `getCustomerCareInterval` (màn khác gọi).

## Approaches
1. Chặn hết ERP ngay, chấp nhận mất 3 ô — loại: in ĐĐH nước ngoài cần tên tiếng Anh.
2. Bù ô thiếu vào HRM rồi chặn ERP — CHỌN.
