# Menu Vấn đề: lọc "Tôi phát hiện" luôn ra 0 (HRM issue #63, ISS-202611-0063) — @cuong61n

Báo lỗi (Nguyễn Thị Lệ, 26/11): vào menu Vấn đề bấm bộ lọc "Tôi phát hiện" ⇒ "không có vấn đề nào được tìm thấy".

## Nguyên nhân (đã kiểm 30/11)
- Web `pages/assign/issues/index.vue` nút "Tôi phát hiện" ⇒ `detected_by=<tôi>`; app Công việc → Vấn đề (`_roles`) cũng gửi `detected_by`.
- BE `IssueService::index` lọc `where('detected_by', …)`, mà cột `issues.detected_by` trên prod rỗng 101/101 (form không bắt buộc, không tự điền) ⇒ luôn 0.

## Quyết định
- Người phát hiện = `detected_by` nếu có ghi, chưa ghi thì người tạo: `COALESCE(issues.detected_by, issues.creator_id)`. Áp cho cả bộ lọc màn Vấn đề lẫn Lọc nhanh "Tôi phát hiện" ở tab Vấn đề của nhóm (issue #29, trước là `creator_id OR detected_by`).

## Task
- [x] (30/11) `IssueService::index` lọc `detected_by` theo COALESCE; `WorkspaceIssueListService::quickConditions['detected_by_me']` cùng định nghĩa — worktree gop_db-api
- [x] (30/11) Test `IssueV2ApiTest::test_loc_toi_phat_hien_lay_nguoi_tao_khi_chua_ghi` (tạo chưa ghi ⇒ của người tạo; tạo hộ ghi người khác ⇒ của người được ghi) đạt; `WorkspaceIssueListTest` 26/26
- [x] (30/11) Playwright :3002 (TK namdangit): Tổng 42 ⇒ bấm "Tôi phát hiện" ⇒ 16 + chip "Đang lọc: Tôi phát hiện" = SQL COALESCE 16 (cột cũ chỉ 9)
- App không phải sửa (gửi cùng tham số, BE sửa là ăn) — chưa bấm thử trên simulator

Trạng thái: code + test xong, chưa commit (gop_db-api). Lên prod chỉ cần deploy BE.

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n
