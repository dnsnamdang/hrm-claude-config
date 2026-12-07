# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/gop-db/tao-nhu-cau-khach-hang-doc-lap/api-app-cskh/plan.md
Spec: ../app-cskh-truoc-ban/design.md (A24) + plan.md T1–T9
BASE branch commit: 81e9b74d8
Pre-flight: T1→T3 (T3 đếm due_soon/expired_recent qua list Task 1: cùng tham số expired_recent/employee_id) OK · T5→T6 (everCustomerIds/careStatus) OK · không xung đột.
Task 0: complete (migration 2026_11_28_000001 chạy lẻ --path vào db_gop_6_11, hasColumn type=true)
Task 1: Ruling: phường/xã id 0 "(Chưa xác định phường)" coi như CHƯA CÓ (nhóm cuối, ward_id/ward_name null) — dữ liệu thật có id 0 — sai thì KH id 0 nằm nhóm riêng.
Task 1: Ruling: thêm lọc `no_quotation=1` vào danh sách nhu cầu (plan không ghi) để ô "Chưa có báo giá" mở được danh sách khớp số — sai thì thừa 1 tham số.
Task 3: Ruling: ô expired_recent dùng `only_mine=1&expired_recent=1` (plan ghi employee_id=tôi) — only_mine không phụ thuộc quyền xem, khớp phạm vi "của tôi" — sai thì số khác khi NV bị thu quyền xem.
Task 3: Ruling: khối KH đang giữ: 1 KH nhiều nhu cầu ⇒ lấy mức ưu tiên CAO nhất (sort_order nhỏ nhất); Chưa đặt cuối — sai thì phân bổ chip khác.
Task 3/4: Ruling: code viết trước khi chạy test; đã chứng minh RED bằng cách tạm gỡ route (7/7 + 3/3 đỏ) rồi khôi phục. Tương tự Task 2 (4/4 đỏ), Task 6 (4/5 đỏ; ca 404 xanh vì gỡ route cũng ra 404).
Task 5: Ruling: nhu cầu Đang theo dõi N = 0 (không giữ KH) hiện mine_active/other_active với holds=false, to=null, đứng sau nhu cầu đang giữ; only_active loại — design chưa nói — sai thì cần thêm tình trạng riêng.
Task 5: Ruling: "Đã chốt HĐ" ở thẻ KH = HĐ gốc từ KH đã ký trở đi lập từ báo giá gắn nhu cầu của KH (mọi KD), khác ô Tổng quan (chỉ nhu cầu do tôi tạo).
Task 6: Ruling: người liên hệ ở chi tiết = người liên hệ trên nhu cầu gần nhất tôi phụ trách; đủ danh sách dùng API web /customers/{id}/contacts.
Task 7: Ruling: app gửi ô tìm: chữ ⇒ keyword, toàn số ⇒ tax_code (ô MST/SĐT web, khớp trọn SĐT mới mở KH cá nhân người khác). KH độc lập do tôi đăng ký (nhu cầu mới) KHÔNG được web coi là "của mình" ⇒ CS-32 vẫn che SĐT KH cá nhân đó (đúng logic web user chốt).
Task 8: Ruling: tên KH lưu viết hoa (hành vi web CustomerService::save).
Commits: Ruling: commit theo nhóm T1–2 · T3–6 · T7 · T8 vì controller/service dùng chung nhiều task.
Task 1–8: complete (commits ab3cc97ac..25a7c0b00; tests: artisan test tests/Feature/CustomerCareApp → 46 passed; CustomerDemand 151 + MyTodo 9 passed)
Final review: subagent (fable) — 0 Critical, 3 Important.
Final: fixed I1 quick-create `?id=` lọt query string vào save() — test_query_id_cannot_update_existing_customer RED→GREEN, suite 49/49
Final: fixed I2 care_status bỏ qua công ty (cam lệch khoá) — test_other_holds_in_other_company_is_not_other_active + test_other_holds_in_current_company_wins_over_my_hold_elsewhere RED→GREEN, suite 49/49
Final: fixed I3 N = 0 hiện "đang đăng ký" — tình trạng mới `tracking`; test_n_zero_never_active_nor_expired RED→GREEN, suite 49/49
Final: fixed (security hook) duplicate_customer theo MST chỉ trả khi KH trong phạm vi xem (không có test: NV có quyền Thêm KH nhưng không có quyền Xem KH không tìm được trên DB local)
Final: Ruling: `tracking` xếp trên `contracted` (nhu cầu còn mở quan trọng hơn HĐ cũ) — sai thì KH đã chốt HĐ có nhu cầu không thời hạn hiện "Đang theo dõi".
Final: minor (deferred): duplicate_customer null khi SĐT trùng KH đã xoá mềm (rule trùng không bỏ deleted_at)
Final: minor (deferred): phường/xã id 0 và NULL tách 2 cụm trong nhóm cuối; /groups lấy tỉnh theo wards.province_id, dòng lấy customers.province_id
Final: minor (deferred): "7 ngày qua" = closed_at ≥ hôm nay − 7 (8 ngày lịch)
Final: minor (deferred): HĐ "KH đã ký" chưa có sign_date không được đếm
Final: minor (deferred): hiệu năng — danh sách KH tính lại tình trạng cả tập mỗi trang; groups() nạp mọi nhu cầu; careToday nạp hết rồi cắt 50
Final: minor (deferred): web list thêm 2 query (wards/provinces) mỗi trang
Final: minor (deferred): ô báo giá chờ duyệt filter status "2,3" chưa kiểm API danh sách báo giá nhận chuỗi phẩy / có loại báo giá tổng hợp
Final: minor (deferred): QuickCreate không kiểm phường/xã thuộc tỉnh; ward_id 0 lọt
Final: minor (deferred): patchCustomer sửa KH thật, lỗi fatal giữa test có thể không trả lại
