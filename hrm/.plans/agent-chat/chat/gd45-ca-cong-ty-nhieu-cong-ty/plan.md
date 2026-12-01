# Chat — GĐ45 Nút "Cả công ty" chọn được NHIỀU công ty khi tạo nhóm / thêm thành viên (chưa có số Redmine) — @cuong61n

> Yêu cầu 01/12/2026: popup Tạo nhóm trao đổi / Thêm thành viên chưa hợp lý khi muốn thêm cả công ty, nhất là nhóm gồm nhiều công ty.

## Phase 0 — Điều tra + thiết kế

- [x] 01/12 Điều tra hiện trạng (đọc code `RoleMemberPicker.vue`, `DepartmentPickModal.vue`, `workspaceOptions.js`, BE
  `WorkspaceRoleGroupResolver::resolve()`, `WorkspaceMemberController::preview()`). Kết quả:
  - "Cả công ty" luôn lấy công ty CỦA NHÓM (`workspace.company_id`, hoặc công ty đang chọn lúc tạo); FE chỉ gửi `whole_company: true`.
  - Mỗi dòng vai trò chỉ lấy được 1 lần (nút xám sau lần bấm đầu); thẻ ghi chung "Cả công ty", không nói công ty nào.
  - Gõ tên NV và nút Phòng ban đã cho chọn mọi công ty (GĐ12) ⇒ riêng "Cả công ty" lệch.
- [x] 01/12 Vẽ đề xuất trên Pencil `~/Downloads/meeting-mobile_v2.pen`, khung "CHAT · Cả công ty — chọn NHIỀU công ty" (x 20400):
  - Popup A: Tạo nhóm, mỗi công ty là 1 thẻ "Cả <tên> · N" trên dòng vai trò.
  - Popup B: "Lấy cả công ty", chọn nhiều công ty kèm số NV đang làm việc. Công ty đã lấy ở dòng cao hơn thì mờ.
  - Ghi chú: quy tắc, việc BE/FE và câu hỏi cần chốt.
- [x] 01/12 User duyệt ("sửa đi"). Giữ đúng thiết kế: có "Chọn tất cả", không giới hạn số công ty, công ty đã lấy ở dòng cao hơn thì mờ.
- [x] 01/12 App TPE_APP KHÔNG phải sửa: màn tạo nhóm / thêm thành viên của app chỉ chọn từng người (`member_ids` / `role_groups.member_ids`), không có nút Phòng ban / Cả công ty; payload cũ BE vẫn nhận.

## Phase 1 — BE (gop_db — đã push, commit 86087ebcc)

- [x] 01/12 `WorkspaceRoleGroupResolver`: nhận `role_groups.*.whole_company_ids[]`, lấy NV đang làm việc theo từng công ty bằng 1 query (`companyEmployeeIdsByCompany`), nguồn ghi "Cả <tên công ty>" (`wholeCompanyLabel`); `whole_company: true` cũ = công ty của nhóm
- [x] 01/12 `StoreWorkspaceRequest` / `AddWorkspaceMembersRequest`: `whole_company_ids` array max 50, `exists:companies,id`; `PreviewDepartmentMembersRequest`: `company_ids[]`
- [x] 01/12 `WorkspaceMemberController::preview` + `WorkspaceMemberService::previewWholeCompany(array $companyIds)`: 1 request cho nhiều công ty, `department_names` = "Cả <tên>" từng công ty
- [x] 01/12 Test `WorkspaceRoleGroupTest` thêm 4 case (nhiều công ty + giữ vai trò cao hơn, thêm vào nhóm có sẵn, id công ty sai → 422, xem trước nhiều công ty) + sửa case cũ theo nhãn mới ⇒ 13/13 đạt

## Phase 2 — FE (gop_db — đã push, commit e7ef988c0)

- [x] 01/12 Component mới `components/chat/workspace/CompanyPickModal.vue` (V2BaseModal, copy khuôn `DepartmentPickModal`): tìm theo tên/mã, Chọn tất cả, số NV sẽ thêm từng công ty, nhãn "Công ty của nhóm", công ty dòng cao hơn mờ, footer "Đã chọn N công ty · M người" + Chọn / Đóng
- [x] 01/12 `RoleMemberPicker.vue`: nút "Cả công ty" mở popup (không còn xám sau lần đầu), mỗi công ty 1 thẻ "Cả <mã>" (rê chuột ra tên đầy đủ), payload `whole_company_ids`; `department_names` không gửi kèm nhãn công ty nữa (BE tự ghi)
- [x] 01/12 Kiểm biên dịch template + script 2 file bằng vue-template-compiler: OK (worktree không có eslint)
- [x] 01/12 Bỏ khối ghi chú "Lấy danh sách 1 lần… / Người lấy vào sẽ là… giữ vai trò cao hơn" trong popup Lấy cả công ty (user: không cần note); biên dịch template lại OK
- [x] 01/12 Bỏ nhãn "Công ty của nhóm" trong popup (user: không cần), vẫn tick sẵn công ty của nhóm ở lần mở đầu; sửa luôn khung Pencil
- [x] 01/12 Test Playwright `e2e/tests/chat/ws-company-pick.spec.ts` (client :3002 + API :8003, worktree gop_db) — 3/3 đạt. Phát hiện + sửa trong lúc test:
  - Ô "Chọn tất cả" KHÔNG hiện: `V2BaseCheckbox` có nội dung slot là chuyển sang chế độ nhiều ô, không có options nên không vẽ gì ⇒ đổi sang prop `label`
  - Nút Chọn hiện xám khi chưa tick (trái quy ước "không hiện nút xám") ⇒ luôn bấm được, chưa tick thì báo "Bắt buộc phải nhập" dưới danh sách (như popup Phòng ban)
  - Thêm: bấm tên công ty là tick / bỏ tick (ô vuông nhỏ khó bấm)
  - Đã kiểm: tick sẵn TPE (398 người), tìm theo mã/tên không dấu, chọn 3 công ty ra 3 thẻ, mở lại thì công ty đã lấy bị ẩn, dòng Xem thấy công ty của dòng Thành viên mờ + nhãn "giữ Thành viên", Chọn tất cả chỉ tick công ty tick được, bỏ thẻ TPSG, dòng tổng đúng, payload `whole_company_ids` đúng + không gửi nhãn "Cả …"; Thêm thành viên trừ người đã trong nhóm, lấy xong mở lại TPE / ETEK POWER hiện "Đã ở trong nhóm hết" 0 người không tick được; không lỗi JS / Vue warn
  - Đối chiếu DB: nhóm tạo có 1 Quản lý + 397 TPE + 41 ETEK POWER (Thành viên) + 15 TPV (Xem), TPSG đã bỏ thẻ không vào; tin hệ thống "đã thêm 453 người: 438 Thành viên · 15 Xem". Đã xoá 6 nhóm test "GĐ45 e2e" ở DB local
- [x] 01/12 Chạy lại cả thư mục test Workspace: lỗi chỉ ở ChatCall* / WorkspaceDigest* (DB local thiếu bảng `chat_calls`, cột `digest_enabled` của tính năng khác) + WorkspaceOutsideAssigneeTest / TaskAccessTest / 1 case WorkspaceTaskListTest — đã gỡ thay đổi GĐ45 ra chạy lại vẫn lỗi y vậy ⇒ có sẵn từ trước, không do việc này
- [x] 01/12 Commit + push `gop_db` (chỉ file của việc này, không đụng file làm thêm giờ của phiên khác đang sửa dở): api 86087ebcc, client e7ef988c0
- [x] 01/12 Đổi chữ nút cuối dòng "Cả công ty" → "Công ty" (user: giờ nút mở popup chọn công ty nên chữ cũ không hợp); sửa cả khung Pencil; Playwright 3/3 đạt (thêm kiểm chữ nút); push client 1c0b281bf
- [x] 01/12 Đã deploy PROD bằng `~/build_tpe.sh` (user bảo "đẩy lên prod luôn"), chạy 2 lượt:
  - Lượt 1 (log `~/build_tpe_20261202_gd45.log`) đưa lên api 86087ebcc + client e7ef988c0. Xong trước khi user bảo dừng; bộ theo dõi của mình báo nhầm "đang chạy" vì `pgrep -f build_tpe.sh` khớp 2 vòng lặp chờ cũ của phiên khác
  - Lượt 2 (log `~/build_tpe_20261201_gd45b.log`) theo commit đổi chữ: prod chạy api 86087ebcc + client 1c0b281bf, `last_deployed_client_commit` khớp
  - Đã kiểm: trang /login trả 200; pm2 hrm-client-tpe + hrm-tpe-socket online; bundle có popup mới (ws-company-pick); `POST /api/v1/assign/workspaces/preview-departments` chưa đăng nhập trả 401 (route có)
  - Log có 2 cảnh báo cũ, cả 2 lượt đều có, không do việc này: favicon.ico "Module parse failed" (webpack warning) và pm2 "Unknown command argument: hrm-client-tpe" (dịch vụ vẫn khởi động lại, online)
  - CHƯA thao tác thử trên prod (tạo nhóm thật = ghi dữ liệu prod)
