# Yêu cầu lắp đặt, bàn giao cho HĐ bán HRM

Trạng thái: thiết kế ĐÃ DUYỆT 08/12/2026, plan duyệt + cho phép code 08/12/2026, đang làm (xem Checkpoint trong plan.md), chưa commit.
Spec đầy đủ: `docs/superpowers/specs/gop-db/2026-12-08-yeu-cau-lap-dat-hop-dong-hrm-design.md`
Màn gốc: `.plans/gop-db/yeu-cau-lap-dat-ban-giao/`

**Mục tiêu:** nối thông YCLĐBG → giao việc → kết quả → BB nghiệm thu cho HĐ bán HRM + ĐHNT. Màn đã có, đang tắc vì số "đã xuất" không được ghi.

**User chốt 08/12:** theo logic FirmContract ERP (hàng lắp đặt xét theo "Cần lắp đặt" của từng yêu cầu xuất) · tính thẳng từ phiếu ·
làm tới BB nghiệm thu · không xử lý phiếu cũ · thêm nút trên màn hợp đồng · lập được từ khi gửi đề nghị xuất kho như ERP.

**Không:** migration · quyền mới · sửa ERP · quyết toán HĐ HRM.
