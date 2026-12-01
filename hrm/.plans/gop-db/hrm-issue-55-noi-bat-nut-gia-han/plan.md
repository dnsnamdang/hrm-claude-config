# Làm nổi bật nút Đề nghị gia hạn (HRM issue #55, ISS-202611-0055) — @cuong61n

Yêu cầu (Bùi Huyền Diệu, 25/11, ảnh màn `/assign/tasks` ngăn chi tiết nhiệm vụ): làm nổi bật nút gia hạn thời gian hoàn thành ở chi tiết nhiệm vụ, nhất là khi quá hạn / sắp đến hạn. User bổ sung 30/11: "làm cho cả vấn đề".

## Hiện trạng
- Web: không có nút — người làm phải bấm vào ô "Hạn hoàn thành", dưới ô chỉ có chữ nhỏ "Bấm để đề nghị gia hạn" (TaskDetailTab.vue; IssueDetailTab.vue giống hệt).
- App chi tiết nhiệm vụ: đã có khối viền cam "Đề nghị gia hạn" dưới dòng Hạn. App chi tiết vấn đề: KHÔNG có chức năng đề nghị gia hạn (cả gửi lẫn duyệt) — chưa làm, chờ user quyết.

## Quyết định (theo skill button-convention)
- Nút `V2BaseButton` "Đề nghị gia hạn" icon `ri-calendar-schedule-line` ngay dưới hạn; còn hạn = `secondary status="warning"` (viền cam); quá hạn / hôm nay / còn ≤ 2 ngày (`dueRemain` cls od|soon) = `primary status="warning"` (cam đặc — nhóm "Cảnh báo").
- Chỉ hiện khi BE cho đề nghị (`can_request_extension`) và chưa có đề nghị chờ duyệt.

## Task
- [x] (30/11) Web nhiệm vụ `components/assign/task/panel/TaskDetailTab.vue` + `task-panel.scss` (.tkp-ext-btn) — worktree gop_db-client
- [x] (30/11) Web vấn đề `components/assign/issue/panel/IssueDetailTab.vue` (+ export `dueRemain` ở issuePanelHelpers.js)
- [x] (30/11) App nhiệm vụ `lib/ui/work/task/work_task_detail_page.dart`: khối cam đặc khi quá hạn / ≤ 2 ngày (`_dueUrgent`) — worktree TPE_APP develop
- [x] (30/11) Playwright :3002 (TK namdangit): nhiệm vụ I28T.01 còn 6 ngày ⇒ viền cam, đặt hạn hôm qua ⇒ cam đặc `#d97706` chữ trắng, bấm mở đúng popover "Đề nghị gia hạn"; vấn đề I29T-01 còn 3 ngày ⇒ viền cam, hạn ngày mai ⇒ cam đặc, bấm mở popover. Dữ liệu đã trả về như cũ.
- [ ] App: chưa bấm thử trên simulator (đang thử thì simulator tự chuyển màn — có thể user đang dùng)
- [ ] App chi tiết vấn đề: thêm luồng đề nghị gia hạn — chờ user quyết

Trạng thái: code + test web xong, chưa commit (gop_db-client + TPE_APP develop).

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n

- [x] (01/12/2026) Phát hành app HRM TPE 2.4.0 (122): merge develop (bfaa9b6) → tpe, bump build 122 (tpe 173bdb21); TestFlight build 122 APPROVED nhóm external Tân Phát; CH Play versionCode 122 gửi xét duyệt production 100%; gỡ worktree worktrees/tpe_app — @cuong61n
