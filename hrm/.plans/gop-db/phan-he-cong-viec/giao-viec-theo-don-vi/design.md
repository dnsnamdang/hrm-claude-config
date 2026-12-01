# Design (tóm tắt) — Giao việc theo đơn vị (Vấn đề trước, Nhiệm vụ sau)

> Folder con của `.plans/gop-db/phan-he-cong-viec/`, cạnh `van-de-v2/`, `nhiem-vu-v2/`. Tạo 21/11/2026, @namdangit.
> **Spec đầy đủ:** `docs/superpowers/specs/gop-db/2026-11-21-giao-viec-theo-don-vi-design.md`
> **Trạng thái:** đang thiết kế — CHƯA có lệnh code.

## Mục tiêu
Thay luật "trưởng đơn vị (`*_lead_id`) tự động phân công vấn đề" bằng **quyền mới có phạm vi**
"Giao việc (Nhiệm vụ/Vấn đề) cho nhân sự" (Bộ phận / Phòng ban, đọc từ `employee_manage_departments`), dùng chung
cho Vấn đề (đợt này) và Nhiệm vụ (đợt sau).

## Quyết định lớn (21/11/2026)
- Form Vấn đề: "Đối tượng xử lý" = Phòng ban/Bộ phận (phòng bắt buộc, bộ phận tuỳ chọn) **hoặc** Đích danh (toàn công ty).
- Giao về bộ phận ⇒ chỉ người có quyền quản lý bộ phận đó nhận + phân công; **không lùi lên phòng**; người phạm vi Phòng ban chỉ xem.
- Đơn vị chưa có người tiếp nhận ⇒ **chặn cứng** lúc tạo / đổi đơn vị.
- Phân công chỉ cho nhân sự thuộc đơn vị được giao.
- Khuôn Nhiệm vụ: chưa nhận ⇒ Thu hồi / đổi người; đã nhận ⇒ khoá đổi người, Đóng bắt buộc lý do; Mở lại ⇒ phân công lại.
- Người nhận tự chuyển cho người cùng phạm vi ⇒ báo người giao việc (áp cả Nhiệm vụ đợt sau).
- BE + web + app cùng đợt; admin tự cấp quyền (Claude soạn danh sách trưởng đơn vị hiện tại).
- Cách làm: 1 bộ luật dùng chung `WorkAssignScope`.

## Ảnh hưởng
`Issue.php` (isHandlingLead, nextStatusTransitions, canHandle, canManageAttachments), `IssueService` (applyPermissionScope,
notifyHandlingDepartmentLead, store/update/updateField/changeStatus), các Request Issue, `DetailIssueResource`, Catalog quyền,
migration `issues.assigned_by`; web IssueForm/IssuePanel/IssueDetailTab; app work_issue_form/detail.
