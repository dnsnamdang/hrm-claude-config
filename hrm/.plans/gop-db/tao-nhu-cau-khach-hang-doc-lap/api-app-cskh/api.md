# API app CSKH trước bán — Đợt 3a (cho TPE_APP Đợt 4)

Tất cả dưới `/api/v1`, JWT như các API khác. Plan: `plan.md` cùng thư mục.

## 1. Danh sách nhu cầu — `GET assign/customer-demands` (API web, thêm tham số)

| Tham số mới | Ý nghĩa |
|---|---|
| `sort=care_schedule` | Lịch chăm sóc: `next_care_date` gần nhất lên trước, chưa có lịch xuống cuối |
| `group_by=owner` | Xếp theo họ tên Kinh doanh đang phụ trách A→Z trước (chế độ Kinh doanh) |
| `group_by=ward` | Xếp theo tên phường/xã của KH A→Z, KH chưa có phường/xã cuối (chế độ Thị trường) |
| `vehicle_brand_ids=1,2` | Loại xe (Toyota), chọn nhiều |
| `expired_recent=1` | Hết hạn 7 ngày qua (cron đóng do quá hạn). Có cờ này thì `status` bị bỏ qua |
| `no_quotation=1` | Chưa có báo giá nào lập từ nhu cầu |

Tham số có sẵn app dùng: `only_mine=1` (Nhu cầu tôi theo dõi), `status`, `customer_id`, `ward_id` (id phường/xã của KH; `none` = KH chưa có phường/xã — NULL/0; khớp khoá nhóm của `groups?group_by=ward`), `employee_id` (Kinh doanh chủ trì; khớp khoá nhóm `group_by=owner`), `care_priority_ids` (0 = Chưa đặt), `customer_source_ids`, `vehicle_colors`, `is_due_soon=1`, `keyword` (khớp tên KH, mã KH, mã/tên meeting, nhóm ngành), `current_page`, `per_page`. Trường mới mỗi dòng: `ward_id`, `ward_name`, `province_name` Trường thẻ app (Task 8, 06/12): `customer_type` (int; nhu cầu độc lập = bản chụp trên nhu cầu, từ meeting = loại của KH hiện tại), `customer_contact_name`, `customer_contact_phone` (độc lập: cột trên nhu cầu; từ meeting: cột trên cuộc họp; có thể null), `tracking_start_date` (Y-m-d; mốc Hoàn thành meeting hoặc ngày bắt đầu theo dõi — cùng `trackingStartDate()` của chi tiết), `quotation_count` (số báo giá có `customer_demand_id` = nhu cầu). (đã có `next_care_date`, `care_priority`, `host_name`, `due_date`, `due_days_left`…).

`care_priority` mỗi dòng (06/12, Câu 13): `{id, name, color, remind_days, sort_order}` | null (Chưa đặt). `remind_days` = tần suất nhắc chăm sóc (ngày, có thể null), `sort_order` = thứ tự mức. Chi tiết (`1b`) vẫn trả dạng phẳng `care_priority_id/_name/_color/_is_locked` + `care_priority_options`, không đổi.

**Phạm vi xem (06/12, Câu 12)** — quyền "Xem danh sách nhu cầu KH" (mã giữ nguyên `assign.danh_sach_nhu_cau_khach_hang.view`, nay thuộc nhóm Kinh doanh - Tài chính › CSKH trước bán; web + app dùng chung), áp cho cả danh sách, `groups`, chi tiết (`isVisibleToCurrentUser`):
- Tổng công ty: tất cả. Công ty / Phòng ban / Bộ phận: theo người ĐANG phụ trách thuộc công ty / phòng / bộ phận quản lý (+ chính mình phụ trách) **+ nhu cầu mình TẠO** (`created_by`, Câu 14, 06/12; kể cả đã bàn giao ra ngoài phạm vi) — chỉ để XEM.
- Không có quyền: nhu cầu mình ĐANG phụ trách **hoặc mình TẠO** (`created_by`, kể cả đã bàn giao cho người khác; nhu cầu từ meeting `created_by` = người nhập dòng nhu cầu).
- Luật XEM trên (gồm "mình tạo") dùng cho danh sách, `groups`, chi tiết, đọc nhật ký chăm sóc, Agent. Luật GHI KHÔNG cộng "mình tạo" (R11): ô chọn "Nhu cầu khách hàng" ở báo giá (`quotations/customer-demand-options` + kiểm lúc lưu báo giá) giữ theo người ĐANG phụ trách (không quyền ⇒ chỉ mình đang phụ trách); quyền Bàn giao chỉ cho sửa nhu cầu nằm trong phạm vi theo người đang phụ trách; ghi chăm sóc = người đang phụ trách; đóng = người đang phụ trách hoặc quyền Huỷ.
- `only_mine=1` vẫn chỉ "mình đang phụ trách" (không gồm nhu cầu mình tạo đã giao đi).

### 1b. Chi tiết nhu cầu — `GET assign/customer-demands/{id}` (API web, mở rộng 06/12)

Trả CẢ nhu cầu từ meeting (trước 06/12 chỉ nhu cầu độc lập, meeting ⇒ 404). Phạm vi = đúng phạm vi danh sách (`isVisibleToCurrentUser`); ngoài phạm vi / không tồn tại ⇒ 404.
- Nhu cầu từ meeting = **chỉ xem**: `can_edit`, `can_close`, `can_handover` = `false`. `PUT {id}` vẫn 422 (lỗi khoá `id`). Lưu ý: `POST {id}/close` và `POST handover` KHÔNG chặn nhu cầu meeting (web vẫn Đóng / Bàn giao nhu cầu meeting từ danh sách — giữ nguyên) ⇒ app muốn ẩn Đóng ở chi tiết thì dùng `can_close` của API chi tiết, không dùng `can_close` của dòng danh sách.
- Trường mới: `can_close`, `can_handover` (độc lập: theo trạng thái — cùng `canClose()`/`canHandover()` của danh sách), `meeting_id`, `meeting_code`, `meeting_name` (null với nhu cầu độc lập).
- Nhu cầu từ meeting: `customer_contact_id/name/phone` lấy từ cuộc họp; `customer_code`, `customer_type`, `customer_address` (= `customers.address_text`) theo KH hiện tại; `tracking_start_date` = ngày meeting Hoàn thành (`trackingStartDate()`; độc lập không đổi).

## 2. Đầu nhóm — `GET assign/customer-demands/groups?group_by=owner|ward&<mọi bộ lọc như trên>`

`data: [{key, name, sub_name, count, nearest_deadline, is_me?}]` — cùng thứ tự với danh sách cùng `group_by`. `owner`: `key` = id NV, `is_me`. `ward`: `key` = id phường/xã hoặc `null` ("Chưa có phường/xã"), `sub_name` = tỉnh/TP. `nearest_deadline` (Y-m-d) = hạn đăng ký chăm sóc gần nhất trong nhóm (chỉ nhu cầu còn theo dõi). `group_by` khác ⇒ 422.

## 3. Tổng quan — `GET assign/customer-care-app/overview`

```
data: {
  held: { customers, by_priority: [{id|null, name, color, count}] },   // id null = "Chưa đặt" (cuối)
  tiles: {
    care_today: {count, overdue},
    no_priority | due_soon | expired_recent | no_quotation: {count, filter},   // filter = tham số mở danh sách nhu cầu
    quotations_draft | quotations_pending: {count, filter},                     // filter.status cho danh sách báo giá của tôi
    contracts_signed_month: {count}
  }
}
```
Chạm ô ⇒ gọi `GET assign/customer-demands?` + `filter` (số dòng = `count`).

## 4. Chăm sóc hôm nay — `GET assign/customer-care-app/care-today`

`data: [{todo_id, demand_id, customer_id, customer_name, priority{id,name,color}|null, contact_method, contact_method_text, contact_name, contact_phone, start_date, days_overdue}]` — trễ hẹn trước, rồi Hot→Warm→Cold, tối đa 50. Hoàn thành: `POST assign/my-todo/todos/{todo_id}/complete-care` (Đợt 2).

## 5. KH tôi đã từng đăng ký — `GET assign/customer-care-app/customers`

Tham số: `province_id`, `customer_type` (1–5, chuỗi phẩy), `care_status` (`mine_active,other_active,tracking,contracted,expired,closed`), `only_active=1` (CS-30b), `current_page`, `per_page` (≤ 100). `meta.total` = tổng.

Dòng: `id, code, fullname, customer_type, tax_code, mobile, province_name, ward_name, active_demand_count, my_quotation_count, care_status`.

`care_status`: `{key, text, color, holds, …}` theo key:
- `mine_active` / `other_active` (luôn `holds=true`): `company_id, demand_id, from, to, days_left, owner_id, owner_name, is_due_soon, priority, contact_method (chỉ mine)`. (07/12) `priority{id,name,color}|null` trả cho CẢ `other_active` (KD thấy mức Hot/Warm/Cold của KD khác); `is_due_soon` (bool) = nhu cầu đang giữ đã vào vùng cảnh báo "Cảnh báo trước khi đóng nhu cầu" của công ty nhu cầu (cùng hàm `CustomerDemandService::isDueSoon` với cột `is_due_soon` danh sách nhu cầu; M=0 ⇒ false). `other_active` CHỈ khi KD khác giữ KH ở công ty đang chọn (khớp `care_lock`); KD khác giữ ở công ty khác thì bỏ qua.
- `tracking` ("Đang theo dõi – không thời hạn", N = 0, không giữ KH): `demand_id, owner_id, owner_name`, `from/to/days_left = null`.
- `contracted`: `contract_id, contract_code, sign_date, total_after_vat, owner_id, owner_name`.
- `expired` / `closed`: `demand_id, at, from, to, owner_id, owner_name, note (closed), reason ('project' = đã lập dự án TKT)`.

## 6. Chi tiết KH — `GET assign/customer-care-app/customers/{id}`

`data: {customer{id, code, fullname, customer_type, tax_code, mobile, address, province_name, ward_name, contact{id, fullname, role, phone, email}|null, contacts[{id, fullname, role, phone, email}]}, is_mine, care_status|null, care_lock{locked, message}, my_quotation_count, my_quotations[{id, code, type, type_text, status, status_text, status_color, total_after_vat, created_at}]}`. 404 khi KH ngoài tập "đã từng đăng ký" và ngoài phạm vi xem KH web. Nhu cầu của KH: `GET assign/customer-demands?customer_id={id}`. Nút Tạo nhu cầu khoá khi `care_lock.locked` (toast `care_lock.message`).

**Bổ sung 07/12 (B2):** `contacts[].email` (null khi trống); `customer.contact` thêm `id`, `role`, `email` (lấy từ người liên hệ KH mà nhu cầu gần nhất của tôi trỏ tới `customer_contact_id`; không trỏ được ⇒ 3 trường này `null`); `my_quotations[].type` (int|null: 1 Từ BOM · 2 Tự nhập) + `type_text`; `my_quotation_count` = tổng báo giá thật của tôi với KH (danh sách `my_quotations` vẫn tối đa 20 dòng mới nhất).

**Bổ sung Đợt 4b (Q3):** `customer.contacts[]` = mọi người liên hệ của KH (bảng `customer_contacts`, chức vụ ở cột `role`), sắp theo id (bảng không có cờ "chính"), rỗng thì `[]`. `phone` = số đầu trong `phones` (cột có thể chứa nhiều số, ngăn dấu phẩy); che (`null`) cùng luật với `customer.mobile`: KH cá nhân không phải của mình ⇒ `null`.

## 7. Tìm KH (CS-32) — `GET assign/customers` (API web, không đổi)

Ô tìm gõ chữ ⇒ `keyword=`; gõ toàn số (SĐT / MST) ⇒ `tax_code=`. `per_page`, `current_page`. KH cá nhân của người khác chỉ hiện khi gõ khớp đúng trọn SĐT (khi đó SĐT hiện rõ); các trường hợp còn lại SĐT KH cá nhân không phải của mình trả `null`. Lưu ý: KH cá nhân tôi giữ qua nhu cầu độc lập vẫn bị web coi là "không phải của mình" ⇒ CS-32 che SĐT dù CS-30 hiện rõ.

## 8. Tạo nhanh KH — `POST assign/customers/quick` (quyền "Thêm khách hàng")

Payload: `customer_type` (1 Cá nhân · 2–5 Tổ chức), `fullname`, Cá nhân `phone`; Tổ chức `tax_code`, `contact{fullname, phone, role}`; `province_id`, `ward_id`, `address`.
200: `data: {id, code, fullname, customer_type, contact{id, fullname, phone}|null}` (tên lưu VIẾT HOA như web).
422: `errors` theo ô app (`phone`, `tax_code`, `contact.fullname`, `contact.phone`, `contact.role`, `province_id`, `ward_id`, `address`…) + `duplicate_customer{id, fullname}|null` khi trùng SĐT (khớp trọn số) / MST (chỉ khi KH trong phạm vi xem). Tham số trên URL bị bỏ qua. Không có quyền ⇒ 403 (app ẩn nút).

## 9. Báo giá nhanh (Đợt 3b) — dùng NGUYÊN API báo giá web

| Việc | API | Ghi chú |
|---|---|---|
| Danh sách báo giá của tôi | `GET assign/quotations?employee_id=<tôi>&status=&keyword=&per_page=` | `status`: 1 Đang tạo · 2 Chờ TP duyệt · 3 Chờ BGĐ duyệt · 4 Đã duyệt · 5 Đóng · 6 Dừng · 7 Trúng thầu |
| Chi tiết | `GET assign/quotations/{id}` | trả thêm `vehicle_brand_id/name`, `vehicle_brand_is_locked`, `form_variant`; cờ `is_can_edit` / `is_can_delete` (người tạo + Đang tạo). Báo giá có nhóm / hàng cha–con / dịch vụ / CTKM / Từ BOM ⇒ app chỉ xem |
| Nhu cầu của KH để gắn | `GET assign/quotations/customer-demand-options?customer_id=` | trả `vehicle_brand_id/name` (Toyota tự điền Loại xe) |
| Bảng giá | `GET assign/quotations/price-types` | mặc định `price_type_id = 1` |
| Tìm hàng | `GET master-data/products/product-picker/search` (+ `/items?ids[]=` lấy đủ ĐVT / giá / VAT) | bắt buộc `company_id`, `price_type_id`; lọc: `keyword`, `brand_ids[]`, `manufacture_ids[]`, `origin_ids[]`, `vehicle_manufact_id`, `vehicle_brand_id`, `vehicle_model_id`, `vehicle_life_id`, `in_stock`…; `page`, `per_page ≤ 100` |
| Cài đặt bộ lọc chọn hàng | `GET/POST human/filter-customizations` (`table=quotation_product_picker`) | mặc định theo cổng do APP giữ (T11): TPE thương hiệu · hãng · xuất xứ; Toyota hãng xe · loại xe · model · đời xe |
| Đính kèm | `POST files/upload` (multipart `attachments[]`) ⇒ đường dẫn, gửi trong `attachments[]` khi lưu | |
| Lưu nháp | `POST assign/quotations` | `customer_id`, `customer_contact_id`, `customer_demand_id`, `price_type_id`, `currency_id`, `delivery_address`, `delivery_time`, `payment_terms`, `note`, `vehicle_brand_id` (Toyota) / `scope_id` (TPE), `attachments[]`, `products[]` PHẲNG (`groups` bỏ trống): `erp_product_id`, `unit_id`, `name`, `qty_needed`, `quoted_price`, `vat_percent`, `discount_*`. Hàng ERP: máy chủ ép đơn giá + VAT theo bảng giá. Tổng tiền máy chủ tính. Đổi giảm giá cần quyền "Giảm giá báo giá" |
| Sửa | `PUT assign/quotations/{id}` | gửi đủ `products[]` (dòng có `price_id` = giữ; dòng KHÔNG gửi bị XOÁ) |
| Xoá | `DELETE assign/quotations/{id}` | người tạo + Đang tạo |
| Gửi duyệt | `POST {id}/calculate-level` ⇒ cấp 1: `POST {id}/self-approve`; cấp 2/3: `POST {id}/submit` | điều kiện: điều khoản thanh toán, người liên hệ (KH tổ chức), địa chỉ giao hàng, **Toyota: Loại xe / TPE: Nhóm ngành** (câu "Vui lòng chọn loại xe trước khi gửi duyệt.") |
| Lập báo giá + gửi duyệt 1 lần | `POST assign/quotations/create-and-submit` | |

Lưu ý: người dùng còn hàng quá hạn ⇒ `POST/PUT` trả 423 (`dueConfig: Lập báo giá`), app báo câu máy chủ trả.

## 10. Bổ sung Đợt 4b (chỉ thêm trường, không đổi trường cũ)
- **`GET assign/my-todo`** (Q1): item `type=personal` có `customer_demand_id` thêm `care_priority{id, name, color}|null` (mức hiện tại của nhu cầu; `null` khi nhu cầu chưa có mức). Item nhắc thường KHÔNG có khoá `care_priority`. Nạp mức theo lô (1 truy vấn/yêu cầu). Chỉ áp ở danh sách gộp (`getPersonalTodosNormalized`); các API theo danh sách việc (`lists/{id}/todos`, `todos`) không đổi.
- **`GET assign/customer-demands/{id}/care-logs`** (Q2): mỗi dòng thêm `care_priority{id, name, color}|null` (mức SAU lần chăm sóc đó; tên lấy bản chụp `care_priority_name`, màu lấy theo mức, mức đã xoá ⇒ `color` null) và `prev_priority{name, color}|null` = mức của dòng liền trước theo thời gian cùng nhu cầu (dòng cũ nhất ⇒ `null`; dòng trước không ghi mức ⇒ `null`).
- **`GET assign/customer-care-app/customers/{id}`** (Q3): xem mục 6 (`customer.contacts[]`).
- **`GET assign/customer-care-app/customers`** (B3, 07/12): mỗi dòng thêm `contact{fullname, phone}|null` = người liên hệ chính (id nhỏ nhất trong `customer_contacts`, `phone` = số đầu) của KH TỔ CHỨC, tính 1 truy vấn gộp cho cả trang; KH cá nhân luôn `null` (nút gọi dùng `mobile`). `care_status.priority` / `is_due_soon`: xem mục 5.
- **`GET assign/my-todo`** (B4, 07/12): item nhắc chăm sóc thêm `care_contact_method` (int|null: 1 Gọi điện · 2 Nhắn tin · 3 Trực tiếp) + `care_contact_method_text` (null khi chưa chọn); nạp cùng lượt với `care_priority`. Nhắc thường không có 2 khoá này.
- **`GET assign/my-todo/contacts/{id}`** (B5, 07/12, Danh bạ): mỗi phần tử `todos.upcoming[]` / `todos.done[]` thêm `customer_demand_id` (int|null; có giá trị ⇒ nhắc chăm sóc KH).
