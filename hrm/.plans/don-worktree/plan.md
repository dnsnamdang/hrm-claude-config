# Dọn worktree đã gộp vào gop_db/develop — @cuong61n

Mục tiêu: `HRM/worktrees/` tích quá nhiều worktree cũ (hrm-api, hrm-client, TPE_APP), gỡ những cái đã xong để đỡ rối và nhẹ ổ đĩa.

## Phase 1 — Dọn 11/12
- [x] Fetch `origin/gop_db` + `origin/develop` cả 3 repo, rà từng worktree trong `HRM/worktrees/`: commit chưa có trên 2 nhánh đó (tính cả commit cherry-pick bằng `git cherry`), file sửa chưa commit, tiến trình đang chạy trong thư mục (`lsof -d cwd`) (11/12)
- [x] Gỡ 21 worktree đã gộp hết + sạch + không ai dùng bằng `git worktree remove` (không `--force`, giữ nguyên nhánh): approval-center-api/-api-dev/-client/-client-dev, etek-branch-order, fix-meeting-4045-api, fix-phan-ca-trung-ten-api, fix-salary-competency-api, iss0169-api/-client, issue127-api/-client/-app, toyota-gopdb-api/-client, toyota-old-api, annex-client, brand-icon-client, faces-company-client, chat-vi-tri-app, issue133-app (11/12)
- [x] Giữ lại: còn commit chưa gộp (annex-api, pay-api/-client, trans-api/-client, approval-center-app); còn file sửa dở (import-hsns-api — EmployeeImport + EmployeeRelationshipImport); đang có tiến trình chạy (call-toyota-*, cham-trua-*, hdfix1-*, lapdat-gopdb-*); worktree làm việc chính gop_db-api/-client (11/12)
