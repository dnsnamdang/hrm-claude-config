# Lọc nhanh theo vai trò ở tab Vấn đề của Nhóm (HRM issue #29, ISS-202611-0029) — @cuong61n

Yêu cầu (Nguyễn Thị Lệ, 20/11): "Không gian trao đổi công việc - Vấn đề: Tôi phụ trách xử lý; tôi phát hiện; Tôi theo dõi; Tôi duyệt đóng". Làm tương tự issue #28 (tab Nhiệm vụ).

## Quyết định
- 7 lựa chọn Lọc nhanh: Tất cả · Tôi phụ trách xử lý (`mine` = assignee) · Tôi phát hiện (`detected_by_me` = creator_id HOẶC detected_by) · Tôi theo dõi (`watching` = issue_watchers) · Tôi duyệt đóng (`approver` = approver_id, mọi trạng thái) · Quá hạn · Chờ tôi duyệt đóng.
- "Tôi phát hiện" lấy người tạo vì cột `detected_by` trên prod rỗng 99/99 vấn đề (form không ghi) — vẫn OR thêm detected_by để khi có dữ liệu thì đúng.
- App: tab Vấn đề đổi thanh công cụ về đúng khuôn tab Nhiệm vụ (user: "bộ lọc vấn đề xử lý tương tự nhiệm vụ") — chip Lọc nhanh + ô "n quá hạn" + 🔍 + Cách xem (Gom theo / Sắp xếp / Thu gọn tất cả); dùng chung sheet `showGroupQuickSheet` / `showGroupViewSheet` (thêm tham số options / groupBys / sorts).

## BE (worktrees/gop_db-api, nhánh gop_db, chưa commit)
- [x] (30/11) `WorkspaceIssueListService`: QUICK thêm 3 khoá + điều kiện; `aggregate()` đếm theo vòng lặp QUICK (vẫn 1 câu GROUP BY)
- [x] (30/11) Test `WorkspaceIssueListTest`: sửa assert quick_counts 7 khoá + thêm `test_loc_nhanh_theo_vai_tro` (ME / MEMBER, quick=abc ⇒ 422) — 25/25 đạt

## Web (worktrees/gop_db-client, chưa commit)
- [x] (30/11) `IssueGroupToolbar.vue` `ISSUE_QUICK` 7 lựa chọn + CSS dropdown hiện đủ 7 dòng, nhãn dài không dính số (như #28)
- [x] (30/11) Playwright web (:3002 → API :8003, TK namdangit, nhóm 71): dropdown đủ 7 dòng không cuộn (cao 256/256), số 9/3/5/1/2/1/1 khớp app; Tôi phát hiện / Tôi theo dõi / Tôi phụ trách xử lý ra đúng vấn đề (vấn đề Đã đóng nằm nhóm thu gọn). Ảnh `.playwright-mcp/i29-web-dropdown.png`

## App (TPE_APP (develop), nhánh develop, chưa commit)
- [x] (30/11) `group_issue_models.dart` 7 lựa chọn kèm mô tả; `group_issues_view.dart` thanh công cụ khuôn tab Nhiệm vụ; khối rỗng cuộn được khi bàn phím mở
- [x] (30/11) `sheets/quick_sheet.dart` + `sheets/view_sheet.dart` nhận danh sách lựa chọn (mặc định = Nhiệm vụ)
- [x] (30/11) Widget test `group_issues_view_test.dart` 29/29; cả `test/ui/chat/` 1041 đạt, 4 hỏng có sẵn (giống trước)
- [x] (30/11) iPhone 15 (tpeLocal, TK DNS Admin, nhóm 71 + 6 vấn đề `[TEST-I29]` I29T-01..06): sheet 7 lựa chọn số 9/3/5/1/2/1/1 khớp API; Tôi phát hiện 5 + ô "1 quá hạn"; bấm ô quá hạn ra 1 dòng; Cách xem gom Trạng thái áp dụng đúng (gửi group_by=status); Tôi duyệt đóng 2 (gồm Hoàn thành); tìm ra 0 dòng lúc bàn phím mở không tràn, Xoá điều kiện về Tất cả 9. step.sh 12 bước sạch lỗi
- Chưa thử: Android, TK Mởn trên app

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n

- [x] (01/12/2026) Phát hành app HRM TPE 2.4.0 (122): merge develop (bfaa9b6) → tpe, bump build 122 (tpe 173bdb21); TestFlight build 122 APPROVED nhóm external Tân Phát; CH Play versionCode 122 gửi xét duyệt production 100%; gỡ worktree worktrees/tpe_app — @cuong61n
