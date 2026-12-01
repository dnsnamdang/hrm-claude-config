# Lọc nhanh quá hạn khi bấm bộ đếm — Danh sách nhiệm vụ (HRM issue #56) — @cuong61n

Nguồn: vấn đề ISS-202611-0056 trên prod (chị Bùi Huyền Diệu báo 25/11/2026 qua nút báo lỗi, tin nhắn chat #9036,
ảnh `man-hinh.webp` chụp màn `/assign/tasks` "Danh sách nhiệm vụ", khối `Tổng: 11 · Quá hạn: 2`):
"Click chọn Quá hạn ở danh sách nhiệm vụ >> lọc danh sách nhiệm vụ quá hạn".

Màn: Công việc → Nhiệm vụ (`pages/assign/tasks/index.vue`, API `GET assign/tasks`).

## Hiện trạng (đã kiểm 30/11/2026)
- Bộ đếm "Quá hạn: n" chỉ là `<span>` hiển thị, bấm không làm gì.
- BE đã có sẵn tham số `overdue=1` ở `TaskService::index` (commit 9b57baace — Nhiệm vụ v2 app), dùng chung scope
  `Task::scopeOverdue` với số `overdue_total` ⇒ số đếm và số dòng sau lọc khớp nhau. Prod (`/var/www/tpe/hrm-api`)
  đã có đoạn này ⇒ **chỉ sửa FE, không sửa BE**.

## Quyết định
- Bộ đếm Quá hạn thành nút bật/tắt (`filters.overdue = 1 | undefined`), kết hợp được với 4 nút lọc vai trò + mọi ô lọc.
- Trạng thái đang lọc: pill tô đặc đỏ + chip `Đang lọc: Quá hạn ×` — copy pattern chip `scope-active` / `scope-clear`
  có sẵn ngay trên màn (pages/assign/tasks/index.vue — chip lọc nhanh vai trò + chip Tag).
- "Làm mới" xoá luôn lọc quá hạn (nằm trong `initialStateForm`); lọc được lưu cùng filterStateMixin như ô khác.
- Áp cùng hành vi cho `components/assign/task/TaskListTab.vue` (tab Nhiệm vụ của dự án TKT / Meeting — khối đếm copy
  từ màn này, cùng API) để 2 nơi không lệch.

## Task
### FE (hrm-client, worktree `HRM/worktrees/i56-client`, nhánh `feat/i56-task-overdue-click` từ origin/gop_db)
- [x] 30/11/2026 `pages/assign/tasks/index.vue`: pill Quá hạn → `<button>` `toggleOverdue()`, class active, chip
  "Đang lọc: Quá hạn ×", thêm `overdue` vào `initialStateForm`, style `.due-pill--clickable`.
- [x] 30/11/2026 `components/assign/task/TaskListTab.vue`: cùng thay đổi.
- [x] 30/11/2026 Kiểm Playwright (client :3005 → API :8003, DB local_hrm_erp, TK namdangit), ảnh ở
  `HRM/.playwright-mcp/i56-*.png`:
  - `/assign/tasks`: ban đầu `Tổng 118 · Quá hạn 82` → bấm Quá hạn: gọi `?overdue=1`, `Tổng 82 · Quá hạn 82`, pill đỏ đặc
    + chip "Đang lọc: Quá hạn ×" → bấm lại pill / bấm × / Làm mới đều về `Tổng 118`.
  - Kết hợp "Nhiệm vụ tôi làm": `assignee_id=13&overdue=1` ra 13 = số Quá hạn khi chỉ lọc tôi làm (tổng 24).
  - Đối chiếu SQL độc lập (due_date+due_time < now, status ∉ Nháp/Hoàn thành/Huỷ): 82 toàn bộ, 13 của id 13 — khớp.
  - Tab Nhiệm vụ dự án TKT 130: `Tổng 10 · Quá hạn 7` → bấm: 7 dòng, hạn đều trước 30/11; × và bấm lại pill về 10.
- [x] 30/11/2026 prettier: 2 file vốn đã lệch format từ trước, không format lại cả file để diff gọn.

### Trạng thái
Code xong + đã test local — chưa commit/push (chờ user duyệt). Prod BE đã có `overdue=1` ⇒ deploy chỉ cần FE.

### 30/11 — chuyển về worktree gop_db-client (user: làm thẳng trên gop_db, cổng 3002) + mở rộng
- [x] Đã apply patch 2 file vào `worktrees/gop_db-client`, xoá worktree i56-client / i56-app (nhánh rỗng). Playwright :3002: /assign/tasks 118 → 82 → bấm lại / × về 118.
- [x] **Cho cả Vấn đề** (user): BE `Issue::scopeOverdue` dùng chung cho số `overdue_total` (IssueController) + lọc `overdue=1` (IssueService::index, xuất Excel đi cùng); test `IssueV2ApiTest::test_loc_qua_han_khop_so_dem` đạt (41 lỗi còn lại của thư mục Issue có sẵn — kiểm bằng cách trả 3 file về HEAD vẫn lỗi y hệt). FE `pages/assign/issues/index.vue` nút Quá hạn bấm được + chip ×. Playwright: 41 → 9 (9 dòng) → × về 41.
- [x] **Bấm "n quá hạn" ở ĐẦU NHÓM ⇒ chỉ lọc trong nhóm đó** (user chốt 30/11, không đổi Lọc nhanh chung): BE `group_overdue=1` (kèm `group`) ở WorkspaceTaskListService / WorkspaceIssueListService + request; test `test_group_overdue_only_that_group`, `test_loc_qua_han_trong_nhom`. Web TaskGroupBlock/IssueGroupBlock (nhãn nền đỏ + ✕ khi bật, "Xem thêm" theo overdue_count) + ListView `overdueGroups`. Playwright nhóm 71: "Chờ bắt đầu" 4 → 1 dòng, nhóm khác giữ nguyên, Lọc nhanh vẫn Tất cả 9, bấm lại về 4; tab Vấn đề "Đã phân công" 4 → 1 → 4.
- [x] App: `WorkTaskGroupSection.onOverdue/overdueActive`; tab Nhiệm vụ nhóm (bloc `GroupTasksGroupOverdueToggled`, API `groupOverdue`), tab Vấn đề nhóm, Công việc → Nhiệm vụ (lọc tại máy bằng `workTaskLate` — cùng hàm đếm). Công việc → Vấn đề: dòng "Quá hạn m" bấm được (`WorkTotalLine.onOverdue`, gửi `overdue=1`). iPhone 15: nhóm "Hoàn thành - Chờ duyệt" 3 → 1 → 3; Vấn đề Tổng 41 → "Quá hạn 9 ✕" 9 dòng → ✕ về 41. Test app 1075 đạt / 4 lỗi có sẵn.
- Lưu ý: API :8000 bị tắt giữa chừng (không do phiên này) — đã bật lại.

## App (TPE_APP — worktree `HRM/worktrees/i56-app`, nhánh `feat/i56-task-overdue-click` từ origin/develop) — @cuong61n
Kết luận: **app đã có sẵn, không sửa code** (có từ commit 242dfcd 18/11/2026).
- [x] 30/11/2026 Rà màn danh sách nhiệm vụ có bộ đếm Quá hạn trên app:
  - Công việc → Nhiệm vụ (`lib/ui/work/task/work_task_list_page.dart`): "⏰ n quá hạn" cạnh menu phạm vi; bấm →
    `_setScope(_Scope.overdue)` (dòng 784) → gửi `overdue: 1` (dòng 200) cho `GET v1/assign/tasks` — cùng tham số BE
    web dùng (`TaskService.php:143`, scope `overdue()` giống số `overdue_total`). Đang lọc: chip phạm vi đổi
    "Quá hạn" tô màu, chữ "n quá hạn" ẩn; bỏ lọc = bấm chip phạm vi → chọn "Tất cả".
  - Việc của nhóm (chat) tab Nhiệm vụ (`lib/ui/chat/work/group_tasks_view.dart:300-304`): bấm "n quá hạn" →
    Lọc nhanh `quick=overdue`; bỏ lọc bằng menu Lọc nhanh.
  - Màn cũ `lib/ui/task/task_list_page.dart` ("Quá hạn: n" không bấm được, đếm trên trang đã tải): trên develop
    KHÔNG có lối vào (chỉ mở từ drawer DashboardNhanVien khi không nằm trong khung phân hệ — bản Thành An / ĐLS,
    nhánh độc lập) ⇒ không sửa.
- [x] 30/11/2026 Kiểm: widget test tạm `WorkTaskScopeChip` (bấm "3 quá hạn" gọi onOverdue, overdue=0 ẩn chữ) +
  `group_tasks_bloc_test` + `group_work_page_test` — 38/38 pass; `dart analyze lib/ui/work/task` sạch. Test tạm đã xoá,
  worktree sạch.
- [ ] Phiên chính thử trên simulator: Công việc → Nhiệm vụ, bấm "n quá hạn" → số Tổng = n, chỉ thẻ quá hạn; chọn
  lại "Tất cả" trở về đủ danh sách.

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n

- [x] (01/12/2026) Phát hành app HRM TPE 2.4.0 (122): merge develop (bfaa9b6) → tpe, bump build 122 (tpe 173bdb21); TestFlight build 122 APPROVED nhóm external Tân Phát; CH Play versionCode 122 gửi xét duyệt production 100%; gỡ worktree worktrees/tpe_app — @cuong61n
