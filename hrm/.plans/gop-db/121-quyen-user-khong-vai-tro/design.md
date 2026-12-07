# #121 (ISS-202612-0019) — User không vai trò được thao tác những màn nào

- Người yêu cầu: Nguyễn Thị Lệ (HN_QTTT) — task https://hrm.eteksofts.com/assign/issues?open_issue=121
- Phụ trách: @khoipv
- Loại: điều tra (chỉ đọc code, không sửa)

## Câu hỏi
User mới tạo tài khoản, đăng nhập được nhưng KHÔNG được gán vai trò nào → thấy những màn nào, làm được chức năng gì.

## Cách làm (2 lớp)
1. **Menu FE**: chạy đúng logic lọc menu của hrm-client (`hub.js::hubGroupsFor` / `isScreenVisible` / `passesCodes`)
   với `permissions = []`, `permissionCodes = {}` → danh sách màn hiện / ẩn. Script: scratchpad `menu/run.mjs` (loader ESM giải alias `@/`).
2. **BE**: với từng màn còn hiện, đọc API FE gọi → route hrm-api (middleware `checkPermission`) + controller/service
   (`isCurrentEmployeeHasPermission`, `checkPermissionList`, `HrmScopeContext`, lọc created_by/employee) → kết luận Xem / Thêm / Sửa / Xoá / Duyệt.

Giả định user: nhân viên thường, không vai trò, không quản lý phòng ban/bộ phận, không phải giảng viên/người chấm.

## Đầu ra
`.plans/gop-db/121-quyen-user-khong-vai-tro/quyen-user-khong-vai-tro.xlsx` — tóm tắt + chi tiết từng màn + sheet lỗ hổng.
