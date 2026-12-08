# Design — Hạch toán cho nhân viên kiêm nhiệm khác công ty

Yêu cầu (07/12/2026): sau khi xong logic kiêm nhiệm (HRM issue #166, anh Nguyễn Mạnh Cường) →
1. Phiếu hạch toán cho NV kiêm nhiệm ở công ty khác: hiện thêm phòng ban trên màn tạo/sửa/xem (phòng ban kiêm nhiệm trong HSNS tương ứng công ty đang hạch toán).
2. Hạch toán cho NV đó vào phòng ban/công ty kiêm nhiệm tương ứng.

## Khảo sát (07/12, chỉ đọc)
- Issue #166 (ISS-202612-0064): thêm chọn CÔNG TY cho phòng ban/chức vụ kiêm nhiệm (HSNS + QĐ bổ nhiệm). Trạng thái `assigned`, hạn 07/12 17:30 → CHƯA xong.
- Dữ liệu kiêm nhiệm: `employee_concurrently_department_has_positions(employee_info_id, department_id, working_position_id, title_id)` — không có cột company, công ty suy từ `departments.company_id`. Prod: 75 dòng / 70 NV, chỉ 2 dòng khác công ty gốc (cty 4 → cty 1). `employee_concurrently_departments` rỗng.
- Sổ cái `account_details` có sẵn `employee_company_id / employee_department_id / employee_part_id`.
- Gán mặc định ở `AccountDetail::boot() created` (gop_db ~dòng 148): nếu caller không truyền → `employee_department_id` = phòng của ImplementEmployee (HĐ) ?? **`employee->info->department_id` (phòng GỐC)**; `employee_company_id` = company của phòng đó. Không xét công ty của chứng từ (`$model->company_id`) → NV kiêm nhiệm cty B bị hạch toán vào phòng/cty gốc A.
- Nhiều nơi truyền thẳng `employee_department_id` (quyết toán HĐ, thưởng quý, bảo hành, kết chuyển, PXK/PNK/BorrowSell…).
- Model chứng từ có NV: BillPayment, BillPaymentAuthorization, BillProfit, BillPaymentRequest, BillIncomeRequest, BillIncome(+Detail), AdditionAccountingRequest, BillAdjustDeptRequest, BillCommission/Productivity settlement…

## Câu hỏi chờ user
4 câu hỏi ghi ở plan.md, hỏi khi mở lại việc.
