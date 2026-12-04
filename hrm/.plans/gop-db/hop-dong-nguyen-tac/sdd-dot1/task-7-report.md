# Task 7 — HĐNT gia hạn (BE)

## Đã làm
- `PrincipleContractExtendService` (request / approve / reject / canExtend / canApproveExtend / assertCanRequest), `PrincipleExtendRequest` (rules() only, báo đủ lỗi: ngày khác ngày cũ + sau hôm nay + bắt file nếu HĐ chưa có tệp), 3 hàm controller, 3 thông báo `[HDNT]` (type `principle_contract_extend_*`, url `/assign/principle-contracts/{id}`), 3 action lịch sử (`extend_request/approve/reject`) + nhãn + màu.
- `ExtendEndSoonRequest` có sẵn là của phiếu giao công tác (không liên quan) ⇒ không dùng.
- Tệp đính kèm dùng bảng `files` (table=hrm_contracts) + CmcS3Helper/TableFileHelper như `uploadAttachments`.

## Routes (nhóm /assign/contracts, hậu tố nên không đụng wildcard)
- POST `/{id}/extend` (người lập, kiểm ở service)
- POST `/{id}/extend-approve`, `/{id}/extend-reject` — `checkPermission:sale.hop_dong_nguyen_tac.approve` + service kiểm lại (403, không bypass super admin)

## Rulings áp dụng
- Status 21 + extend_from_status=6 tính là đang hiệu lực: `activeConflicts` + `onActivated` (HĐNT mới kích hoạt ⇒ cũ sang 20, xoá extend_*, history `expire`).
- Approve từ extend_from_status=20 kiểm lại activeConflicts ⇒ 422; từ 6 không kiểm.
- Approve: until_date mới, recomputeEffectiveDates, status 6, xoá extend_*. PLBS/ĐHNT đã hết hiệu lực không đổi.
- Lệnh đêm không hết hạn HĐNT 21 (EXPIRABLE giữ nguyên); reject về 6 mà until_date < hôm nay ⇒ hết hiệu lực ngay (kèm expireChildren + history + thông báo).
- Cờ `is_can_extend`, `is_can_approve_extend` ở ContractResource + DetailContractResource (thêm extend_until_date/from_status/reason/rejected_reason ở detail).

## TDD
RED: 17 test, 16 error (thiếu class) + 1 failure. GREEN: 17 OK / 97 assertions.

## Hồi quy
- `--filter Principle Modules/Assign/Tests/Feature`: 78 OK (61 cũ + 17 mới).
- `--filter Contract Modules/Assign/Tests`: 652 tests, 6 errors + 2 failures (ContractHthtStepFlowTest + ContractProfitAnalysisTest) = baseline, không tệ hơn.

## Concerns
- Test không gọi HTTP thật (upload S3): kiểm service + FormRequest rules() + middleware route qua Route::match. Upload tệp qua controller chưa chạy e2e.
- Thông báo dùng nhóm chuẩn "Chờ duyệt / Đã duyệt / Không duyệt" kèm ghi chú "Gia hạn…" (convention không có nhóm "Gia hạn").

## Fix round 1 — I1 (phạm vi phòng khi duyệt / từ chối gia hạn)
Thay đổi:
- `ContractService::managesContractDepartment(Contract)` (public) tách từ nhánh 'tp' của `canActOnApprovalStep` (cùng khoá RequestCache, hành vi HĐ bán không đổi); nhánh 'tp' gọi lại hàm này.
- `PrincipleContractExtendService::hasApproveScope` = quyền "Duyệt hợp đồng nguyên tắc" VÀ phòng HĐ thuộc phòng người duyệt quản lý; dùng ở `canApproveExtend` (cờ is_can_approve_extend) và `assertCanAct` (approve/reject, trước transaction và lại trên bản ghi khoá) ⇒ 403.
- `ContractNotificationService::extendRequested`: người nhận = có quyền + quản lý phòng của HĐNT (khuôn `submitted()`).
Test: `test_approver_not_managing_department_is_forbidden` (có quyền nhưng quản lý phòng khác / HĐNT phòng khác ⇒ 403 approve + reject, cờ false, dữ liệu không đổi; đúng phòng ⇒ duyệt OK). RED trước sửa: test fail (cờ vẫn true). Các ca cũ: fixture gán HĐNT vào phòng thật + giao USER quản lý phòng đó, tắt company_employees.all_department trong transaction.
Lệnh/kết quả: `--filter PrincipleContractExtendTest Modules/Assign/Tests/Feature` OK (18 tests, 125 assertions); `--filter Principle Modules/Assign/Tests/Feature` OK (79 tests, 454 assertions).
