# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/gop-db/tao-nhu-cau-khach-hang-doc-lap/app-cskh/plan-4b.md

User cho phép code 06/12 (pa 1): hrm-api worktree wt-tao-nhu-cau-doc-lap/hrm-api nhánh gop_db-tao-nhu-cau-doc-lap (Task 8, không migration, không push) + TPE_APP worktree wt-tao-nhu-cau-doc-lap/tpe-app nhánh feature/cskh-truoc-ban (Task 1–6, 9; không push). Quyết định: app-cskh/quyet-dinh-thiet-ke-4b.md (Q1–Q8). Task 7 BỎ (Q6).
Spec: app-cskh-truoc-ban/design.md + muc-do-uu-tien-cham-soc/design.md + api-app-cskh/api.md + quyet-dinh-thiet-ke-4a.md/4b.md. Ảnh Pen: app-cskh/pen-4b/.
BASE: tpe-app 8a2ab81e · hrm-api 70e2f7d96. API :8091 chạy CUSTOMER_DEMAND_FORM=tpe (nền).

## Pre-flight scan
| Cặp / task | Sản xuất ↔ tiêu thụ | Kết quả |
|---|---|---|
| T8 ↔ T1/T2/T4/T6 | T8 thêm care_priority (my-todo), care_priority+prev_priority (care-logs), contacts[] (chi tiết KH) | T8 chạy trước — ok |
| T1 ↔ T2/T3/T4 | showCskhCareSheet dùng chung | ok |
| T3 ↔ T5 | T3 khối "KH tôi đang đăng ký" › mở tab Khách hàng lọc nhanh — tab do T5 dựng | thứ tự ngược ⇒ R1 |
| T5 ↔ T6 | T5 thẻ KH chạm ⇒ chi tiết KH (T6); ô tìm ⇒ CS-32 (T6); T6 dùng status block T5 | thứ tự ngược chạm/ô tìm ⇒ R1 |
| T5 menu trái | Q6 bổ sung mục Khách hàng — gắn ở T5 | ok |
| T4 | ui/my_todo chỉ nhánh customer_demand_id | ok (Q7) |
| T1 step 1 fixtures | namdangit KHÔNG có KH đã từng đăng ký / care-today = 0 trên db_gop_6_11 | ⇒ R2 |
| T6 CS-31b | nút khoá xám (Q8) trái rule "ẩn" | đã chốt Q8 — không phải lỗi |

Ruling R1: Lối vào từ màn làm trước sang màn làm sau do task SAU nối: T5 nối "khối KH tôi đang đăng ký ›" ở Tổng quan (thay T3); T6 nối chạm thẻ KH + ô tìm CS-30 ⇒ CS-32 — tránh nút chết giữa chừng — nếu sai: chỉ dời chỗ code.
Ruling R2: fixture JSON cho test widget dựng theo hợp đồng api-app-cskh/api.md + assertion PHPUnit tests/Feature/CustomerCareApp (tài khoản thử không có dữ liệu thật); dữ liệu thật tạo [TEST-4b] lúc controller kiểm simulator — nếu sai: lệch shape thật, simulator bắt.
Ruling R3 (giữ 4a R3/R6): implementer chỉ code + flutter test + dart analyze; KHÔNG make gen / build / simulator; app_router.gr.dart chỉ chèn khối route mới (make gen hỏng sẵn trên develop). Màn mới ưu tiên mở bằng cách 4a đã dùng (đọc code 4a trước).
Ruling R4: Task 8 (hrm-api) review package chạy trong repo hrm-api.

## Tiến độ
Task 8: dispatched (sonnet) BASE hrm-api 70e2f7d96
Task 8: complete (commits hrm-api 70e2f7d..9a37a35, review clean — Minor: test hard-code màu mức (park), PersonalTodoResource không thêm (app dùng /my-todo normalizeItem; thẻ chăm sóc mở chi tiết nhu cầu, không mở chi tiết nhắc) — controller kiểm cleanupApp xoá personal_todos + customer_care_logs ✓)
Task 1: dispatched (opus) BASE tpe-app 8a2ab81e
Ruling R5 (T1 concerns): nút chính sheet chăm sóc = xanh CSKH theo Pen dù mở từ Công việc; KHÔNG sửa PrimaryButton chung (cần user) — ép module CSKH / nút riêng trong ui/cskh — nếu sai: đổi màu 1 chỗ. Kết quả bắt buộc chặn ở app (rule HRM validate cả FE+BE). Nhu cầu đã đóng: nơi gọi chỉ mở khi nhu cầu còn hoạt động.
Ruling R6: sheet chăm sóc tính N = max(1, remind_days) như BE CustomerCareService::remindDays (BE luôn tạo nhắc ≥1 ngày) ⇒ câu nhắc phản ánh đúng nhắc thật; plan ghi "không remind_days ⇒ không câu" là sai so với BE — nếu sai: bỏ câu khi null, 1 dòng.
Task 1: complete (commits 8a2ab81..29aa3a4, review clean sau R6; Minor park: 2 setState liền, 422 rỗng không báo, nút CSKH bản sao thứ 3)
Task 2: dispatched (opus) BASE 29aa3a46
Ruling R7: "N lần" ở CS-12/CS-43 KHÔNG đếm dòng Hệ thống (source 3 — bàn giao không phải 1 lần chăm sóc, BE không cập nhật last_cared_at); Pen "5 lần" là số minh hoạ — nếu sai: sửa 1 dòng cskhCareEvents. Chip nguồn theo Pen "Từ nhắc"/"Ghi tay" (web ghi "Hoàn thành nhắc") — báo user khi tổng kết.
Task 2: complete (commits 29aa3a4..ad13b68, review clean; Minor park: số lần cũ khi tải lại lỗi, thiếu tên người fallback, tra mức theo tên)
Task 3: dispatched (sonnet) BASE ad13b689
Task 3: complete (commits ad13b68..e502300, review clean; Minor park: lặp khối nút 38px)
Task 4: dispatched (opus) BASE e5023009
Task 4: minor (deferred): careMethod suy từ chữ đầu tiêu đề (đề xuất BE trả care_contact_method sau); regex cắt đuôi SĐT; thẻ còn vạch trái + màu giờ hôm nay — so simulator ↔ Pen HPyR8 ở Task 9
Task 4: fix round 1 dispatched (Important: bước con ở chi tiết nhắc chăm sóc + lối Danh bạ; Minor 4 cờ lỗi form-options)
Task 4: fix round 1/5 (2 addressed, 1 new open — Danh bạ tải lỗi mất nút nhắc thường; commits 2e5cc54..e51c695). Round 2 dispatched.
Task 4: fix round 2/5 (1 addressed — catch đặt _known=true đúng fix reviewer đề xuất; controller đọc diff 6 dòng thay re-review riêng; commits e51c695..94e373b)
Task 4: complete (commits e502300..94e373b, review clean sau 2 vòng; deferred: lối Danh bạ chưa mở thẳng nhu cầu vì PersonalContactService::todoItem không trả customer_demand_id — cần BE nếu user muốn)
Task 5: dispatched (opus) BASE 94e373ba
Ruling R8 (T5): bảng lọc Tình trạng giữ 6 giá trị (thêm tracking "Đang theo dõi – không thời hạn" vì API trả key này; user đã đồng ý tracking 06/12) — nếu sai: bỏ 1 lựa chọn. "Còn N ngày" cam: đọc is_due_soon nếu BE có, chưa có ⇒ ≤3 ngày (mặc định BE) — báo user, đề xuất BE trả cờ.
Task 5: complete (commits 94e373b..7cddcf5, review clean; deferred minors: CskhActiveChip/CskhRetryRow nằm trong file màn khác, thứ tự listener initState, GestureDetector không gợn)
OPEN cho user: Pen CS-30/CS-31b có badge mức (COLD) ở khối KD khác đăng ký, BE §5 chỉ trả priority cho mine_active ⇒ app thiếu badge — cần user chốt thêm BE (ngoài phạm vi Task 8 đã duyệt) hay chấp nhận.
Task 6: dispatched (opus) BASE 7cddcf54
OPEN cho user (T6): API chi tiết KH thiếu email liên hệ (Pen 'SĐT · email'), my_quotations thiếu nguồn ('Tự nhập ·'), contact chính thiếu id/role (đang ghép theo tên) — đều cần BE thêm vào customer-care-app/customers/{id}
Task 6: complete (commits 7cddcf5..6db71ad, review clean; deferred minors: _callPhone chuỗi rỗng không fallback mobile; CS-32 mở lên chưa gõ đã có thể hiện "Không tìm thấy"; tải thêm khi trang 1 không đầy màn; BE my_quotations limit 20)
Task 9: controller bắt đầu (test toàn bộ + simulator)
DATA [TEST-4b]: customer_sources 2118; demands 8917 8918 8919 (todos 2352-2354); customer_contacts (TEST-4b Chị Hoa) — dọn sau
Task 9 simulator (TPE, namdangit, iPhone 18 Pro): CS-40 thẻ chăm sóc ✓; CS-41 lỗi trống + đổi mức đổi câu + Hoàn thành ⇒ DB log source1, todo mới 08/12, mức Hot ✓; Tổng quan + khối KH đang đăng ký › mở tab KH lọc nhanh ✓; CS-30b 3 KH ✓; CS-31 + sheet người liên hệ khác ✓; CS-12 nút Lịch sử + Ghi chăm sóc ⇒ DB log source2, nhắc dời 10/12 ✓; CS-43 ✓; CS-32 tìm "sài gòn" ✓.
Findings simulator: F1 sheet Chuyển phân hệ tràn 2.4px (module_switcher.dart:92 — thêm thẻ CSKH 4a làm dài thêm); F2 khối tình trạng dòng ngày bị cắt "Còn 30 …"/"Mỗi 1 …" khi khoảng ngày vắt năm; F3 "Tổng 0 khách hàng" lúc đang tải lần đầu; F4 thẻ KH tổ chức không có ☎ (API §5 không trả SĐT liên hệ — BE gap, báo user).
Final fix wave: F1, F2, F3 + T6 minors (_callPhone chuỗi rỗng; CS-32 chỉ hiện "Không tìm thấy" khi đã gõ; tải thêm khi trang 1 không đầy).
Final review (opus): Ready with fixes — I1 (sheet chăm sóc 403/422 id giữ mở + không tải lại), M1 cache CSKH qua đăng xuất, M2 nhánh dự phòng nút chết, M5 CS-32 lỗi luôn "kết nối", F1–F3, chuyển CskhActiveChip/RetryRow, T6 3 minor. Leave: M3 (2 tiêu chí khoá), M4 (_date lặp), nút CSKH bản sao 3 (cần user), careMethod suy từ tiêu đề (đề xuất BE), my_quotations limit 20.
Ruling R9: F1 sửa widget dùng chung module_switcher.dart (chỉ cho cuộn, không đổi hình) vì lỗi tràn do nhánh này thêm thẻ CSKH — nếu sai: user muốn cách khác thì đổi 1 file; báo user.
Final fix wave dispatched (opus) BASE 6db71ad2
Final fix wave: 9 commits 6db71ad..5af2e5a, 458 test pass; re-review: 11/12 ADDRESSED, I1 một phần.
Ruling R10 (residual, không có vòng sửa thứ 2): chi tiết nhu cầu _logCare chỉ _load() khi saved==true ⇒ sau 403 (vừa bàn giao) màn không tải lại, nút Ghi chăm sóc còn hiện tới khi người dùng kéo/mở lại (BE vẫn chặn) — đưa user quyết, sửa 1 dòng (_load khi cskhDemandChanged đổi) — nếu sai: hiển thị cũ, không sai dữ liệu. Minor park: 4xx lạ đóng sheet làm mất chữ đã gõ.
Task 9 simulator sau fix: F1 sheet Chuyển phân hệ đủ 6 phân hệ, 0 lỗi render; F2 dòng ngày xuống dòng đủ chữ ✓. Toyota chưa kiểm simulator (để lần sau).
=== Bổ sung 07/12: user cho code A + B1–B6 (Task 10 hrm-api BASE 9a37a3554, Task 11 app BASE 5af2e5ac) ===
Task 10: dispatched+done a0ee918cd (CustomerCareApp 96 OK controller chạy); B1 user xác nhận lại; review dispatched
Task 10: complete (9a37a35..a0ee918, review clean; minor: is_due_soon null→false khi không hạn — đã kiểm FE web + app không so === null)
DATA [TEST-4b] lượt 2: customer_sources 2347; demands 9365 9366 (9366 owner_employee_id đổi sang KD khác) — dọn sau
Task 11: complete (5af2e5a..2974581, review clean; minor: thẻ KH tổ chức lùi về mobile KH khi liên hệ không có SĐT)
Simulator bổ sung (TPE): thẻ KH tổ chức có ☎ ✓; khối KD khác có badge COLD + không có Tạo nhu cầu ✓; CS-31b nút khoá + toast ✓; F3 không còn "Tổng 0" ✓; A1: đổi owner ngầm ⇒ Ghi chăm sóc 403 ⇒ sheet đóng, màn tải lại, nút Ghi ẩn ✓. Dữ liệu [TEST-4b] lượt 2 đã dọn; app + API 8091 đã dừng.
