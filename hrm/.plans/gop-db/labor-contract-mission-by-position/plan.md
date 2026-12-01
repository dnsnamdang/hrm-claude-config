# HĐLĐ — nhiệm vụ không tải lại khi đổi Chức vụ (@manhcuong)

- [x] FE: `pages/decision/labor-contract/components/FormComponent.vue` — chọn Chức vụ gọi lại API nhiệm vụ theo định biên (phòng ban + chức vụ), bỏ nhiệm vụ đã chọn không còn hợp lệ (23/10/2026, báo lỗi từ HR EG — NV Bùi Quỳnh Anh)

## Fix 26/10/2026 — P1 không đổi theo chức vụ (NV Phạm Đức Long)
- [x] FE: setRank() gán p1_salary theo rank của chức vụ mới + sửa rank_code đọc rank.code

## Điều tra 01/12/2026 — HĐLĐ không chọn được Phân công nhiệm vụ sau khi thay đổi định biên (HR c Lý / chị Duyên báo, prod) — @cuong61n
- [x] 01/12 Điều tra (chưa sửa code). Nghiệp vụ — QĐ thay đổi định biên 746 (manpower-planning/8, đã duyệt + đã đồng bộ) phòng Marketing & Truyền thông, dòng bậc "Nhân viên 2" là chức vụ **NV hỗ trợ nghiệp vụ** (id 35) + chức danh "Nhân viên hỗ trợ truyền thông" (có 2 nhiệm vụ). Ở HĐLĐ (prod `/decision/labor-contract/add`) chọn chức vụ **NV hỗ trợ truyền thông** (id 650 — đọc từ ảnh mờ, gần với tên chức danh) → chức vụ này KHÔNG có trong định biên phòng → API `missions-by-department-manpower` trả rỗng → "No results found". Kỹ thuật — ô Chức vụ của HĐLĐ lấy `decision/all-working-positions-have-rank` = mọi chức vụ có cấp bậc của công ty, không lọc theo định biên phòng (department_id chỉ dùng map bậc năng lực; action `fetchWorkingPositionsHaveRank` FE còn bỏ qua tham số phòng ban + cache). Kiểm bằng DB prod `hrm_erp_gop` (chỉ đọc): department_manpower_positions phòng 49, titles của dòng 1216.
- [x] 01/12 Rút lại kết luận sai trước đó ("phiếu gia hạn thiếu recipient_department_id") — `DetailDecisionRelationResource` đã map `renew_*` → `recipient_*`.
- [ ] Đề xuất (chờ user chốt): khi công ty dùng định biên, ô Chức vụ HĐLĐ chỉ liệt kê chức vụ có trong định biên của phòng ban đã chọn
