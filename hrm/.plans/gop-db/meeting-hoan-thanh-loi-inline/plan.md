# Meeting — Hoàn thành: báo đỏ inline từng trường thiếu (nhánh gop_db)

## Phase 1 — FE
- [x] Bấm Hoàn thành còn thiếu: đổ lỗi theo key BE vào formError → ô thiếu viền/chữ đỏ ngay dưới trường (Điểm danh từng dòng, Câu 1–4 khảo sát, Các nội dung khác, Tài liệu, Kết luận); sửa tới đâu tắt đỏ tới đó
- [x] Toast chỉ báo chung "Vui lòng kiểm tra lại dữ liệu nhập" (bỏ toast liệt kê chi tiết)
- [x] Bấm Hoàn thành lần 2+ (lỗi không đổi) không nhảy tab/cuộn → handleComplete tự gọi jumpToFirstError mỗi lần bấm
- [x] Test Playwright meeting #44 (local): Điểm danh, Biên bản, Kết luận, Câu 1/4 OK — Câu 2/3 chưa test được vì DB local chưa có danh mục nhóm ngành

## Phase 2 — FE: KH cá nhân tự vào "Thành phần — Phía Khách hàng" (GeneralInfo.vue)
- [x] Chọn KH cá nhân → tự thêm dòng (tên + SĐT KH), thay dòng liên hệ tự thêm cũ; đổi sang KH doanh nghiệp / bấm ⓧ bỏ KH → gỡ dòng đó
- [x] Dòng KH cá nhân cố định như Người chủ trì: ẩn nút xoá, khoá ô Họ tên
- [x] Fix kèm: đổi KH cá nhân → doanh nghiệp không tự điền Người liên hệ (customer_type cũ còn sót) + updateOrReplaceCustomerMember gán theo index không vẽ lại (đổi sang splice)

## Phase 3 — Sự cố prod: meeting 4045 không bấm Hoàn thành được (báo 01/12/2026, chưa có số Redmine) — @cuong61n
- [x] 01/12/2026 — Điều tra (chỉ đọc prod): meeting TPE.MET.NB.26.3959 "Review giải pháp", người tạo Nguyễn Văn Thưởng, anh Khang bấm Hoàn thành thì báo lỗi tab "Nhân sự tham gia"
  - Nghiệp vụ: loại "Họp nội bộ phòng ban" (has_customer=0) nhưng phiếu vẫn còn sót 1 dòng Phía Khách hàng (Nguyễn Đình Quyền, attendance_status=0) + customer_id 36250 → màn ẩn khối khách hàng nên user không có chỗ điểm danh, BE vẫn đếm dòng đó → "Còn 1 người chưa điểm danh" → kẹt vĩnh viễn
  - Kỹ thuật: FE `MeetingForm.isAllAttended()` chỉ tính customer_members khi hasCustomer, nhưng payload spread cả `form` nên vẫn gửi customer_members; BE `MeetingUpdateApiRequest::withValidator` gộp company+customer_members không xét has_customer → lệch luật FE/BE
  - Đã kiểm: DB hrm_erp_gop (meetings, meeting_employees, meeting_types); nginx access log 30/11 15:08–15:10 có 4 lần POST /assign/meeting/4045 trả 400 (201 byte) rồi 15:10:39 lưu 200 nhưng vẫn ở Chốt lịch
- [x] 01/12/2026 — Gỡ kẹt dữ liệu 4045 trên prod (user duyệt): xoá dòng khách hàng sót `meeting_employees.id=24869` (Nguyễn Đình Quyền, type=2); đã sao lưu dòng trước khi xoá, kiểm meeting_reports không tham chiếu người này; sau xoá còn 8/8 nhân sự công ty đã điểm danh → anh Khang bấm Hoàn thành được
- [x] 01/12/2026 — Sửa BE `MeetingUpdateApiRequest::withValidator`: khi Hoàn thành chỉ đếm customer_members chưa điểm danh nếu loại meeting has_customer (khớp FE `isAllAttended()`, áp cả web lẫn app). Nhánh `fix/meeting-hoan-thanh-hop-noi-bo` (worktree `HRM/worktrees/fix-meeting-4045-api`, từ origin/gop_db) — php -l OK. Đã push lên gop_db (commit f4a26d87b) và đã deploy prod 01/12/2026 bằng ~/build_tpe.sh (prod HEAD 889d293f4 chứa commit, build BE không lỗi, FE không đổi nên bỏ qua) — chờ tester kiểm
- [ ] (chưa làm, chờ chốt) Dọn customer_members/customer_id khi đổi phiếu sang loại không có khách hàng
