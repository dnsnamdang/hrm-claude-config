# Việc ngoài luồng phát hiện khi vẽ sơ đồ luồng

Ghi lại, KHÔNG sửa trong đợt vẽ sơ đồ. Xử lý ở chức năng tương ứng khi user yêu cầu.

## 1. Báo giá — người nhận thông báo "chờ TP duyệt" ≠ người duyệt được (24/11/2026)

Đọc code `origin/gop_db` hrm-api 9faa8b289 · hrm-client fcec73e8e. **Chưa đối chiếu dữ liệu.**

- Nhận thông báo: `QuotationService::tpApproverInfoIds()` → `EmployeeInfoService::listEmployeeInfoByPermissionAndDepartment()`
  = có quyền "Trưởng phòng duyệt giá Bom giải pháp" VÀ (**thuộc** phòng của báo giá HOẶC **quản lý** phòng đó).
- Duyệt được: `ensureTpCanApprove()` → `managedDepartmentIdsOf()` = phải **quản lý** phòng (bảng `employee_manage_departments`
  hoặc cờ quản lý tất cả phòng ban) ở công ty đang chọn.
- Màn "Báo giá chờ duyệt" (`applyPendingApprovalScope`) cũng chỉ lấy phòng **quản lý**.
- FE chi tiết (`pages/assign/quotations/_id/index.vue` `canTpApprove`) chỉ xét quyền, không xét phòng.

⇒ NV **thuộc** phòng, có quyền TP nhưng **không được cài quản lý** phòng: nhận thông báo, mở link thấy nút "Duyệt"/"Từ chối",
bấm thì BE báo "Bạn không quản lý phòng ban của báo giá này"; màn chờ duyệt không có phiếu.

Cần hỏi: chủ ý hay lỗi? Nếu lỗi — thống nhất 1 định nghĩa "TP của phòng" cho cả 3 chỗ (thông báo, hàng chờ, duyệt) + FE.
Đếm số người rơi vào ca này trên DB trước khi quyết.
