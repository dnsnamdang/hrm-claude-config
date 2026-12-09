# Trả lời: ô chọn Khách hàng màn Tạo meeting lấy dữ liệu từ đâu (không Redmine) — @cuong61n

Nguồn: chị Lê (HN_QTTT) hỏi qua chat 09/12 16:43 — ô chọn KH màn Tạo meeting lấy từ danh mục nào, vì trước đã thống nhất gộp KH + NCC làm 1.

## Phase 1 — Điều tra (nhánh gop_db-main)
- [x] 09/12 Lần nguồn FE → BE → bảng:
  - FE `pages/assign/meeting/components/GeneralInfo.vue` → popup `components/modals/ChooseErpCustomerModal.vue` → `GET assign/customers` (cùng API màn Danh mục khách hàng `/assign/customers`, gửi `status=1`, `all_business=1`)
  - BE `CustomerController@index` → `CustomerService::index()` → `TpCustomer` (bảng `customers` DB gộp), lọc cứng `is_customer = 1`
- [x] 09/12 Đối chiếu dữ liệu DB local `local_hrm_erp`: bảng `customers` đã là bảng chung KH + NCC (cờ `is_customer` / `is_supplier` / `is_manufacturer`); bảng `suppliers` 0 dòng (ERP đã gộp NCC vào `customers` — `Sale/SuppliersController` ghi `is_supplier`).
  - is_customer=1 & is_supplier=0: 33.679 · cả KH lẫn NCC: 7.396 (+706 có thêm cờ hãng SX) · KH + hãng SX: 321 · **chỉ NCC (is_customer=0): 1.445 → KHÔNG hiện ở ô chọn KH của meeting**
- [x] 09/12 Trả lời chị Lê (đã soạn câu trả lời). Chưa đổi code — chờ chị Lê chốt có cần cho chọn cả bản ghi chỉ là NCC không.
