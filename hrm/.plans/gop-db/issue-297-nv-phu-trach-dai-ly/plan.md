# Danh mục khách hàng: chọn NV phụ trách đại lý không thấy NV HP, SG (Issue #297 · ISS-202612-0195) — @cuong61n

Nguồn: issue 297 trên PROD (`/assign/issues?open_issue=297`), chị Nguyễn Thị Thu Huyền báo 10:30 10/12, ưu tiên critical, hạn 17:30 10/12. Ảnh: màn Sửa KH 13578, ô "Nhân viên phụ trách đại lý".

## Phase 1 — Điều tra

- [x] 10/12 Đọc issue + ảnh trên DB PROD `hrm_erp_gop` (bảng `issues`, `files`).
- [x] 10/12 Lần code: FE `CustomerForm.vue:326` dùng `V2BaseSelectInModal` options tĩnh nạp 1 lần từ `GET assign/customers/agent-employees` (không gửi từ khoá, ô tìm chỉ lọc trong options đã có); BE `CustomerService::agentEmployees()` (`CustomerService.php:1635`) `orderBy fullname` + `limit(100)`.
- [x] 10/12 Đối chiếu dữ liệu PROD: 1.123 NV đang hoạt động, API chỉ trả 100 người đầu bảng chữ cái (tới "Đặng Đỗ Minh Hằng"). ⇒ Không riêng HP/SG: MỌI NV có tên sau mốc đó (≈ 1.000 người, mọi công ty) đều không chọn được; HP/SG chỉ là trường hợp người dùng gặp.

## Phase 2 — Sửa (user chốt sửa 10/12)

- [x] 10/12 FE `CustomerForm.vue`: ô "Nhân viên phụ trách đại lý" đổi sang `V2BaseSelectRemote` tìm server-side theo tên/mã NV (copy pattern ô "Công ty mẹ" `CustomerForm.vue:738`), gửi `keyword` — BE đã hỗ trợ sẵn; NV đang chọn gieo qua `initialOption`; bỏ `loadAgentEmployees` / `ensureSelectedAgentOption` / `listAgentEmployees` (cách nạp 1 lần 100 NV).
- [x] 10/12 BE `CustomerService` (chi tiết KH): `employee_agent_name` trả nhãn chuẩn "Tên - Mã phòng - Mã NV" qua `employeeOptionLabel()` (join `departments`) để ô hiển thị NV đang chọn đúng khuôn.
- [x] 10/12 Kiểm: `php -l` sạch; tinker DB local — không từ khoá 100 NV, `keyword=Thạch` ra "Đồng Xuân Thạch / HP_HCNS" (NV HP trước đây không chọn được), nhãn NV đang chọn ra "Nguyễn Cảnh Lính - MT_KD - 41810791".
- [x] 10/12 Test giao diện (Playwright, local :3002 → API :8003, KH 308): mở ô ra 100 NV + ô tìm "Nhập tên hoặc mã nhân viên"; NV đang chọn hiện "Nguyễn Văn Lưu - HN_KHO_PTT - 11410103"; gõ "Thạch" gọi `agent-employees?keyword=Thạch` ra "Đồng Xuân Thạch - HP_HCNS - 32210779" (NV HP trước không có) → chọn → Lưu 200, DB `employee_agent_id`=895; mở lại hiện đúng NV HP; tìm theo mã "11410103" ra đúng người → chọn lại + Lưu, DB về 1030 như cũ. Console chỉ có warn sẵn có `visibleExportFields` ở màn danh sách KH (không liên quan).
- [x] 10/12 Push gop_db: client `c97e0f261`, api `83bbb3899`; deploy PROD bằng `~/build_tpe.sh` (hrm-prod) — 2 commit đã có trên `/var/www/tpe`, FE build xong, pm2 hrm-client-tpe online, trang 200.
