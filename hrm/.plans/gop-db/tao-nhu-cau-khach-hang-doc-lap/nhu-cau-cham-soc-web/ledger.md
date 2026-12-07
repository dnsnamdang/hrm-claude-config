# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/gop-db/tao-nhu-cau-khach-hang-doc-lap/nhu-cau-cham-soc-web/plan.md
User cho làm Đợt 2 ngày 05/12 (trả lời "1"): hrm-api + hrm-client, nhánh gop_db-tao-nhu-cau-doc-lap, migration 2026_12_07_000001 trên db_gop_6_11.
Pre-flight: T1 produces columns/models consumed by T2–T9; T4 CustomerCareService consumed by T5, T8, T9; no conflicts found.
Task 1: complete (commits 063891062..1bb1ffb85, tests: php artisan test tests/Feature/CustomerDemand → 109 passed; migration 2026_12_07_000001 chạy lẻ --path trên db_gop_6_11)
Task 2: complete (commits 1bb1ffb85..c51a164cf, tests: php artisan test tests/Feature/CustomerDemand → 119 passed)
Task 3: complete (commits c51a164cf..239fdb825, tests: php artisan test tests/Feature/CustomerDemand → 127 passed)
Task 4: Ruling: plan ghi PersonalContactService ở Modules/Assign/Services — thực tế ở Services/MyTodo/PersonalContactService::resolveOrCreate (ném InvalidArgumentException khi SĐT không hợp lệ ⇒ nhắc không gắn danh bạ) — sai thì chỉ là đường dẫn
Task 4: Ruling: Ghi chăm sóc bởi người KHÔNG xem được nhu cầu trả 404 (như show/histories), người xem được mà không phụ trách trả 403 — plan chỉ nói 403 — sai thì chỉ đổi mã lỗi
Task 4: complete (commits 239fdb825..a1d939869, tests: CustomerDemand → 137 passed · Modules/Assign/Tests/Feature/MyTodo → 9 passed · PersonalContact → 31 passed + 4 failed CÓ SẴN (NV 13 có sẵn 2 danh bạ id 1,2 từ 09/11 làm lệch số đếm; lịch lãnh đạo không có "Lịch LĐ" — không đụng code này))
Task 4: Ruling: test tạo nhu cầu qua API nay sinh nhắc + danh bạ ⇒ CareDemandPayload dọn nhắc/danh bạ/lịch sử sinh ra; đã xoá 36 nhắc mồ côi + 3 danh bạ test rò từ các lượt chạy trước
Task 5: complete (commits a1d939869..ccafb6f82, tests: CustomerDemand → 141 passed, 0 nhắc/danh bạ rò)
Task 6: complete (commits ccafb6f82..e48101479, tests: CustomerDemand → 145 passed)
Task 7: complete (hrm-client 1a51368da..2d83d1f31, tests: e2e customer-demand-care F1–F4 → 4 passed (RED kiểm bằng bản component HEAD: F1 fail); customer-demand-create → 8 passed; customer-demand-toyota → bỏ qua cả spec (cổng local TPE))
Task 7: Ruling: customer-demand-create.spec đã cũ từ Đợt 1 (nhãn "Thời hạn theo dõi") + ca Tạo dùng KH đang bị A giữ ⇒ đổi nhãn, thêm KH tổ chức thứ 2 chưa bị giữ + 3 ô bắt buộc mới — sai thì chỉ là spec
Task 7: Ruling: Mức ưu tiên + Phương thức dùng V2BaseSegmented (skill segmented-control, 2–4 lựa chọn ngắn); Màu xe dùng V2BaseSelectInModal multiple (chip chuẩn của select, không chấm màu như Pen app) — skill thắng về hình thức UI
Task 8: complete (api e48101479..7dfce6a50 · client 2d83d1f31..a65f3b57a, tests: ListTest 16 passed; e2e customer-demand-care F1–F4+L1–L3 → 7 passed (RED: L1 fail trước khi sửa danh sách); customer-demand-create 8 passed)
Task 8: Ruling: lọc chọn nhiều gửi dạng chuỗi "a,b" (buildQueryString bỏ số 0 + PHP chỉ giữ khoá lặp cuối), BE nhận cả mảng lẫn chuỗi; thêm cờ BE can_log_care (plan không ghi) để FE ẩn Ghi chăm sóc đúng người — sai thì chỉ là hình thức tham số
Task 9: complete (api 7dfce6a50..c15b180b3 · client a65f3b57a..a5063a0c4, tests: CareReminderTest 11 passed · MyTodo 9 passed · e2e customer-demand-care 9/9 (RED: M1 fail trước khi sửa); 10 spec my-todo*.spec trên :3091 → 10 passed / 8 failed / 39 did not run — Y HỆT khi chạy lại với bản index.vue + TodoItem.vue của HEAD trước Task 9 ⇒ lỗi có sẵn / môi trường (spec dựa fixture api-setup), không do Task 9)
Task 9: Ruling: nhãn "Chăm sóc nhu cầu" trên thẻ nhắc không bấm mở nhu cầu (màn nhu cầu không có trang chi tiết riêng); bỏ tick nhắc chăm sóc đã xong ⇒ báo, không gọi API — sai thì thêm link sau
Final: review bởi reviewer mới (opus). C1 + I1 + I2 + I3 + I4 + M1 sửa 1 lượt (api c15b180b3..81e9b74d8 · client f365e51b7):
Final: fixed C1/I1 nhắc chăm sóc sửa/xoá/thêm bước/làm cha — test_care_todo_locked_against_edit_delete_and_sub_items RED→GREEN
Final: fixed I2 mức theo công ty nhu cầu + GET care-options — test_priority_validated_against_demand_company_not_current_company RED→GREEN
Final: fixed I3 đổi SĐT cập nhật danh bạ nhắc — test_phone_change_updates_reminder_contact RED→GREEN
Final: fixed I4 bàn giao tạo nhắc khi không còn nhắc chờ — test_handover_creates_reminder_when_none_pending RED→GREEN
Final: fixed M1 (khoá dòng nhắc khi Hoàn thành) kèm; M2 hết nhờ care-options. Suite: CustomerDemand 151 · MyTodo 9 · e2e care 10/10 · create 8/8
Final: Ruling: chặn sửa/xoá nhắc chăm sóc trả 400 (đúng khuôn lỗi Exception có sẵn của my-todo), không 422 — sai thì chỉ mã lỗi
Final: minor (deferred): M3 completeCare validate trước kiểm người phụ trách (422 thay vì 403)
Final: minor (deferred): M4 Ghi chăm sóc không chặn nhu cầu từ meeting (không sinh nhắc vì không có mức)
Final: minor (deferred): M5 applyDueSoon lấy M bằng LIMIT 1 không ORDER BY (lệch nếu 1 công ty có nhiều dòng general_regulations)
