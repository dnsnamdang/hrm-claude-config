# Mở lại lập Quyết toán hợp đồng trên ERP

**Sự cố (07/12/2026):** user không tạo được quyết toán hợp đồng. Commit `b31e15df50` chặn lập mới báo giá / hợp đồng / phụ lục trên ERP đã đóng luôn `settlementContract.create` + `store` và gỡ nút, dẫn sang `/assign/settlement_contract/create` của HRM.

**Nguyên nhân gốc:** hai chứng từ trùng tên nhưng khác nghiệp vụ.

| | ERP | HRM |
|---|---|---|
| Nghiệp vụ | Quyết toán hợp đồng (doanh thu, lãi quá hạn, hoa hồng) | Quyết toán công khoán theo hợp đồng |
| Bảng | `settlement_contracts` | `hrm_settlement_contracts` |

HRM chưa có màn lập ghi vào `settlement_contracts` (chỉ đọc ở báo cáo thưởng quý, thu nhập kinh doanh, nhập hàng).

**Cách xử lý:** bỏ `productMovedToHrm` khỏi 2 route, trả lại nút ở 7 chỗ + nút Tạo mới, bỏ đích `settlement-create`. Báo giá / hợp đồng / phụ lục vẫn chặn lập mới.

**Điều kiện đóng lại sau này:** HRM có màn lập quyết toán hợp đồng ghi vào `settlement_contracts`, và sửa `WaitingAssignTaskList.vue` (hrm-client) đang mở thẳng trang tạo của ERP.
