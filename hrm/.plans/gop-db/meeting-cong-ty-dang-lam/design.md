# Meeting + ô Người chủ trì theo CÔNG TY ĐANG LÀM — design (tóm tắt)

Phụ trách: @namdangit (Claude) · 23/11/2026 · nhánh `gop_db-meeting-cong-ty-dang-lam` (đã push gop_db + deploy TPE)
Spec chi tiết: `docs/superpowers/specs/gop-db/2026-11-23-meeting-cong-ty-dang-lam-design.md`

## Bối cảnh
Phát hiện khi sửa popup Cài hạn mức Agent (NV công ty TPE cài cho ETEKPOWER chỉ thấy NV TPE): store FE
`activeCompanyEmployeeOptions` lọc theo công ty GỐC. Meeting dùng cùng nguồn cho ô Người chủ trì, còn BE gán
`company_id` meeting theo công ty gốc trong khi danh sách meeting lọc theo công ty đang làm.

## Phạm vi
- Meeting mới: `company_id` = `CurrentCompany::id()`; phòng/bộ phận = phòng gốc người tạo.
- Ô Người chủ trì (web + app, API `getListEmployee?scope=host`): NV đang làm việc của công ty đang làm (gốc hoặc `company_employees`).
- Nhãn người tạo / mã phòng-mã NV thành viên: danh sách NV toàn hệ thống.
- Kèm: sửa dữ liệu mẫu test Agent `UuTien1ToolsTest` (nhắc việc ghi `start_*`).

## Quyết định đã chốt
1. Meeting thuộc công ty đang làm (user chọn phương án 1).
2. Phòng/bộ phận GIỮ phòng gốc — "để trống" bị hook `BaseModel` (creating + saving) điền lại; user không muốn sửa BaseModel.
3. Không sửa dữ liệu meeting cũ; không sửa app (dùng chung API).

## Ngoài luồng (chưa làm)
- Test có sẵn lỗi fixture vai trò kiểu cũ (MeetingTarget, ReportMeetingView, Rbac/MeetingCodes, ServiceDemand…).
- Các chỗ Assign khác còn dùng `info->company_id` (phiếu xuất kho, phiếu công tác…).
