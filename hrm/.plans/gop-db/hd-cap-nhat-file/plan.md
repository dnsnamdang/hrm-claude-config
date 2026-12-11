# HĐ bán HRM — "Cập nhật file" khi HĐ đã qua Đang tạo (theo ERP)

## Bối cảnh (10/12/2026)
User: HRM thiếu chức năng cập nhật file khi HĐ có hiệu lực. ERP `FirmContractController::updateFile` + nút
`sale/firm/contracts/form.blade.php:1607` (HĐ nguyên tắc: `principle/form_show.blade.php:840`): người lập NỐI THÊM
tệp ở màn xem, mọi trạng thái, không xoá tệp cũ; validate 8 đuôi (pdf,png,jpg,docx,doc,xls,xlsx,jpeg) ≤ 13MB.
HRM trước đây: tab Đính kèm chỉ thêm/xoá khi `is_can_edit` (người lập + Đang tạo), route gắn `contractEditable`.

## Quyết định
- Cờ `is_can_update_file` = người lập && KHÔNG còn sửa được (còn sửa được thì đi đường đính kèm thường).
- Route mới `POST assign/contracts/{id}/update-file` (gate trong controller, 403), validate như ERP, rồi dùng lại
  `uploadAttachments` (bảng files + lịch sử HĐ). Xoá tệp vẫn chỉ lúc Đang tạo.
- ERP HĐNT cho cả `approver_id`; HRM chưa có approver đơn → chỉ người lập (khớp HĐ hãng ERP).

## Tasks
- [x] BE: accessor `Contract::getIsCanUpdateFileAttribute`, `DetailContractResource.is_can_update_file`, route + `ContractController::updateFile`
- [x] FE `pages/assign/contracts/_id/index.vue`: `canAddAttachments` hiện "Thêm file", gọi update-file khi không sửa được; toast lỗi lấy errors['files.N']
- [x] Kiểm local: API HĐ 15 (người lập, status 6) cờ true, tệp .txt → 422 đúng câu; HĐ 74 (người khác) cờ false, 403; Playwright: HĐ 15 có "Thêm file", không cột Xóa; HĐ 74 không có nút; chọn tệp sai → toast lỗi. CHƯA thử tải tệp thật (local đi S3 thật)
- [x] Push gop_db: api `35cb16a59`, client `cc38bb2d0` (10/12) — CHƯA deploy
