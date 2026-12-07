# Đợt 4b — Quyết định user chốt (06/12/2026)

> Nguyên tắc giữ từ 4a: "Tuân thủ 100% theo thiết kế, xung đột skill/rule thì hỏi." Plan: `plan-4b.md`. Ảnh: `pen-4b/`.
> Trả lời câu tồn ≠ cho code — code vẫn phải hỏi riêng (repo · nhánh · file).

## Q1 — Mức ưu tiên trên nhắc chăm sóc ở Việc của tôi (pa 1)
hrm-api nhánh `gop_db-tao-nhu-cau-doc-lap`: dòng nhắc có `customer_demand_id` trả thêm `care_priority{id,name,color}` (MyTodoService normalize + PersonalTodoResource), nhắc thường không đổi. Không migration, có PHPUnit, chưa push.

## Q2 — "Đổi mức: A → B" ở Lịch sử chăm sóc (pa 1)
hrm-api: mỗi dòng `care-logs` trả thêm `care_priority{id,name,color}` (mức sau lần đó) + `prev_priority{name,color}` (theo dòng liền trước cùng nhu cầu). Không migration, có PHPUnit, chưa push.

## Q3 — "Người liên hệ khác · N người ›" ở CS-31 (pa 1)
hrm-api: `customer-care-app/customers/{id}` trả thêm `contacts[]` (tên, chức vụ, SĐT — che theo luật web). Chạm dòng ⇒ sheet liệt kê (khuôn sheet có sẵn của app, Pen chưa vẽ), chạm người ⇒ gọi. Không migration, có PHPUnit, chưa push.

## Q4 — Báo giá ở CS-31 / 31b (pa 1)
Ẩn nút "Lập báo giá" tới 4c; khối "BÁO GIÁ CỦA TÔI" hiện dữ liệu (mã · số tiền · trạng thái BE), dòng chưa chạm được tới 4c.

## Q5 — Nút ⋮ ở CS-31 / 31b (pa 1): ẩn (không có mục).

## Q6 — Đầu menu trái CSKH (pa 1) — THAY Câu 7 của 4a
Pen CS-00b chép từ menu Công việc (khung trong tên "00e · Menu trái Công việc": icon ✎ + vân vòng tròn ✓ là của Công việc). Giữ app hiện tại (icon người–kính lúp A15 + vân support_agent riêng CSKH); SỬA PEN CS-00b TPE + Toyota cho khớp app. Bỏ Task 7 khỏi plan 4b. **User bổ sung 06/12: THÊM mục "Khách hàng" vào menu trái** (sau Báo giá, icon users, không badge; chạm = chuyển tab Khách hàng). Đã sửa Pen CS-00b TPE izsIc + Toyota p3FEx0: icon ô Phân hệ = user-search, vân = support_agent, thêm mi-Khách hàng, sửa chú thích.

## Q7 — Đụng `ui/my_todo/` cho CS-40/41 (pa 1)
Cho sửa, CHỈ nhánh `customer_demand_id != null`: "Chăm sóc nhu cầu" + nhãn mức; tick ⇒ sheet Hoàn thành chăm sóc (không toggleTodo); chạm thẻ ⇒ chi tiết nhu cầu CSKH; không mở màn sửa, không vuốt xoá. Nhắc việc thường giữ nguyên — tick thật trước/sau để kiểm. Sửa luôn lỗi tick nhắc chăm sóc bị 422 trên app develop.

## Q8 — Nút "Tạo nhu cầu" ở CS-31b (pa 1): THEO BẢN VẼ — ngoại lệ có chủ đích với rule "ẩn nút không dùng được"
Nút xám + 🔒, chạm ⇒ toast `care_lock.message`. Chỉ áp cho ràng buộc đăng ký chăm sóc ở CS-31b.

## Bổ sung 07/12 (pa 1) — user cho code A + B1–B6
- B1: khối "KD khác đang đăng ký" trả mức ưu tiên nhu cầu đó (KD thấy mức Hot/Warm/Cold của KD khác) — như Pen CS-30/31b.
- B2: chi tiết KH: contacts[].email, liên hệ chính có id + role; my_quotations có type ("Tự nhập"); đếm tổng báo giá thật (bỏ trần 20 ở số đếm).
- B3: danh sách KH trả SĐT liên hệ chính KH tổ chức (nút ☎). B4: nhắc chăm sóc ở my-todo trả care_contact_method. B5: todoItem Danh bạ trả customer_demand_id. B6: care_status có is_due_soon theo cấu hình cảnh báo công ty.
- A1: chi tiết nhu cầu tự tải lại sau 403/lỗi chung khi Ghi chăm sóc. A2: app dùng các trường mới.
Không migration, chưa push.
- 07/12: user xác nhận lại B1 (pa 1) sau khi nghe giải thích rủi ro: KD cũ thấy mức ưu tiên của KD đang giữ khách.
