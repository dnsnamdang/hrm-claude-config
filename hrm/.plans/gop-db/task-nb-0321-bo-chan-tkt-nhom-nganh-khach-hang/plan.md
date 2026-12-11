# Bỏ chặn tạo dự án TKT theo nhóm ngành + khách hàng (task nội bộ TPE.TASK.NB.26.0321 — /assign/tasks?open_task=479) — @cuong61n

Nguồn: chị Nguyễn Thị Lệ giao 09/12 16:45 (sếp Phong chỉ đạo), hạn 11/12 17:30. Yêu cầu: bỏ luật #11142 "cùng 1 khách hàng, mỗi nhóm ngành chỉ 1 dự án TKT đang mở" + báo rủi ro khi bỏ.

## Phase 1 — Điều tra + đánh giá rủi ro

- [x] 11/12 Đọc task 479 trên DB prod `hrm_erp_gop` (không có bình luận/checklist).
- [x] 11/12 Lần code trên `origin/gop_db` (e930d4573): luật nằm ở 2 nơi — (1) BE chặn lưu `ProspectiveProjectRequest::scopeConflictRule()` gắn cho `scope_id` (dự án con/độc lập) và `scope_ids.*` (dự án cha), trạng thái "giữ" nhóm ngành = `ProspectiveProject::SCOPE_OCCUPYING_STATUSES` (1–7); (2) ô chọn Nhóm ngành ẩn nhóm đã bị chiếm `ScopeService::occupiedScopeIds()` (FE gửi `customer_id` / `current_project_id` / `parent_project_id`). Bỏ thì phải bỏ CẢ 2, bỏ mỗi BE thì dropdown vẫn ẩn.
- [x] 11/12 Rà phụ thuộc: không có code nào tra "dự án theo KH + nhóm ngành rồi ->first()"; gắn Nhu cầu KH có luật riêng (1 nhu cầu ↔ 1 dự án) không phụ thuộc luật này; luật nhóm ngành ∈ ứng dụng và ∈ dự án cha giữ nguyên.
- [x] 11/12 Đối chiếu dữ liệu prod: 433 dự án đang mở (status 1–7), đã có 4 cặp KH + nhóm ngành mang 2 dự án mở (dữ liệu trước khi có luật).
- [x] 11/12 Đính chính đánh giá rủi ro: "trùng giải pháp/báo giá, báo cáo đếm trùng" là suy diễn, không có trong code — mỗi dự án có giải pháp/báo giá riêng, báo cáo đếm 2 dự án thật là đúng. Nhóm ngành là phân loại rộng (vd KH Tương Lai: "VinFast Mexico GA" và dây chuyền sơn UD.0065 khác nhau nhưng cùng bị luật chặn — case 08/12, xem `du-an-tkt-ung-dung-nhom-nganh` Phase 6). Tài liệu #11142 không ghi lý do đặt luật. Kết luận: bỏ luật không có rủi ro kỹ thuật đã thấy.
- [ ] Nhắn chị Lệ kết luận rủi ro, chờ chốt bỏ hẳn hay chỉ cảnh báo.

## Phase 2 — Sửa code (chờ chốt)

- [ ] BE: gỡ `scopeConflictRule()` khỏi `scope_id` + `scope_ids.*`; gỡ đoạn lọc `occupiedScopeIds` trong `ScopeService`.
- [ ] FE: giữ nguyên tham số gửi lên (BE bỏ qua) hoặc dọn; kiểm form Thêm / Sửa dự án cha, con, độc lập.
- [ ] Test local + deploy.
