# Hủy duyệt hợp đồng khi chưa phát sinh chứng từ — theo ERP (mọi loại HĐ)

Yêu cầu (09/12/2026): "Hợp đồng: cho phép hủy duyệt khi chưa phát sinh chứng từ liên quan (Tất cả các loại hợp đồng) - Logic theo ERP cũ".

## Hiện trạng
- ERP `FirmContract::canCancelApprove()`: HĐ **Có hiệu lực** + người bấm = `approver_id` + chưa có chứng từ (account_details, YCXH, YC mượn bán,
  HĐ con `parent_contract_id`, đề nghị thanh toán, đề nghị thu tiền, YC/phiếu điều chỉnh công nợ, YC hạch toán DV, YC lắp đặt). Áp chung mọi loại.
  `cancelApprove` ⇒ Từ chối, xoá HTHT. Không hoàn tác gì khác (PLG không cộng trả cha, HĐNT cũ bị đẩy Hết hiệu lực không khôi phục).
  PLG trên ERP: nút hiện nhưng bấm lỗi (PLG không có firm_support_accounting — 841/841, 34/34, 58/58 trên erp_hrm_check) ⇒ thực tế không hủy được.
- HRM trước task: HĐ bán / phụ lục / HĐNT chỉ hủy ở **Chờ KH ký (16)**; ĐHNT hủy ở Có hiệu lực (6) có kiểm chứng từ.

## Quyết định đã chốt
- [x] Q1 (user 09/12): **PLG (PLG HĐ bán, PLG ĐHNT) Có hiệu lực KHÔNG cho hủy** — chỉ hủy ở Chờ KH ký như cũ.
- [x] Q2 (user 09/12): HĐNT Có hiệu lực đã đẩy HĐNT cũ sang Hết hiệu lực ⇒ **vẫn cho hủy, HĐNT cũ để nguyên** (giống ERP).
- [x] Trạng thái được hủy (đề xuất, user không phản đối): HĐ bán, PLBS, HĐNT, PLBS HĐNT ⇒ Chờ KH ký (16) · KH đã ký (17) · Có hiệu lực (6).
  ĐHNT ⇒ Có hiệu lực (6) (không có bước KH ký). PLG, PLG ĐHNT ⇒ 16. Đang thực hiện (19) không mở (đã có chứng từ nên luôn bị chặn).
- [x] Giữ HD-Q1/Q2/Q4/Q5 (Phase 24): về **Không duyệt (13)**, lý do bắt buộc, chỉ **người duyệt bước cuối**, thông báo như cũ, giữ HTHT.
- [x] Hủy duyệt xoá dữ liệu sau ký: `sign_date`, `signed_file_*`, `customer_signed_at`, `effective_date`, `execution_end_date`,
  `guarantee_approved_date`/`guarantee_file_*`/`guarantee_confirmed_at`; phụ lục bổ sung xoá thêm `value_before/after_adjustment`.
  Giữ `execution_base_date` (dữ kiện thực tế). Tiến độ Dự án TKT không lùi.
- [x] Chặn khi đã có (báo 422 kèm mã chứng từ; cờ `is_can_cancel_approve` = false ⇒ nút ẩn):
  YCXH khác Đang tạo (`product_export_requests.emplement_contract_type = Contract::class`) · YC xuất bán hàng mượn khác Đang tạo ·
  chứng từ đã hạch toán (`account_details` bất kỳ, contractable HĐ) · đề nghị thu tiền (`bill_income_request_details.objectable`) ·
  đề nghị thanh toán (`bill_payment_request_details.contractable`) · YC điều chỉnh công nợ / phiếu điều chỉnh công nợ ·
  YC hạch toán DV/CP/VC (`service_accounting_requests.contractable`) · YC lắp đặt (`assembly_requests.hrm_contract_id`) ·
  HĐ con / phụ lục (`parent_contract_id` hoặc `root_contract_id` = HĐ) chưa Đóng.
  (ĐHNT cũ chỉ tính account_details loại thu tiền — nay theo ERP: mọi dòng.) YCXH / mượn bán Đang tạo không tính (như ĐHNT đã chốt).
- [x] FE: nút "Hủy duyệt" ở danh sách (HĐ bán, HĐNT, ĐHNT, danh sách phụ lục) dẫn sang màn chi tiết (popup lý do ở đó); chi tiết đã có nút.
  Ngoài phạm vi: HĐ dịch vụ WR (bảng khác, không có hủy duyệt ở HRM).

## Approaches
1. (Chọn) Mở rộng `ContractService::canCancelApprove/cancelApprove` sẵn có: bảng trạng thái theo loại + 1 hàm `cancelApproveBlockers` chung thay `dhntCancelBlockers`. Một nguồn cho cờ và chặn.
2. Viết service hủy duyệt riêng theo từng loại — trùng lặp, lệch cờ list/chi tiết. Loại.
