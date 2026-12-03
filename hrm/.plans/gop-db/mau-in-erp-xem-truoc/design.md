# Mẫu in ERP → HRM + Xem trước mẫu in

**Người phụ trách:** @junfoke — 2026-12-03
**Spec đầy đủ:** `docs/superpowers/specs/gop-db/2026-12-03-mau-in-erp-xem-truoc-design.md`

## Mục tiêu
- Port 2 màn ERP menu "Mẫu in" sang HRM (giao diện V2): **Quản lý mẫu in** (`report_templates`, 476 mẫu) và **Quản lý mẫu in (mới)** (`print_templates`, 242 mẫu). Gắn vào 2 mục xám đã chừa ở `components/subsystem-menu/admin.js` › Danh mục mẫu in.
- Thêm **Xem trước**: thay `{{BIEN}}` bằng giá trị mẫu cấu hình sẵn, mở trong đúng popup in HRM → người soạn thấy bản in trước khi lưu, khỏi đoán rồi vào nơi dùng mới biết sai.

## Quyết định đã chốt
- Nguồn dữ liệu giả: **A + C** — giá trị mẫu theo từng biến dùng chung mọi mẫu; biến dạng bảng lấy HTML **chụp một lần** từ chứng từ thật (Hướng 1 "bảng mẫu chụp sẵn").
- Bảng mới `print_preview_variables` (name unique, description, sample_value, is_html, sample_source). Nạp ban đầu: quét `{{}}` của 718 mẫu + mô tả từ `print_template_variables` + giá trị từ cột `report_templates.example` (29 bộ).
- Chụp bảng mẫu ở **local** rồi gửi **SQL** chạy prod; thay tên/SĐT/MST KH bằng dữ liệu giả.
- Tách hàm `variableValues()` khỏi `WarehouseExportPrintService::render()` (bản in không đổi).
- Biến thiếu giá trị → tô vàng `{{TEN}}` + danh sách biến thiếu trên popup.
- Xem trước A4 dọc, nút gạt "Khổ ngang" (không lưu).
- Quyền: 1 mã ERP `decision.mau_in.manage`, không chia cấp.
- Xoá mẫu (màn mới): có quyền là xoá được; mẫu người khác tạo thì câu xác nhận nói rõ người tạo (khác ERP: ERP chỉ cho người tạo xoá).
- Thêm màn thứ 3 **Giá trị mẫu biến in** để bổ sung/sửa giá trị mẫu.

## Ngoài phạm vi
Không port service in ERP, không sửa luồng in thật, không đổi nội dung mẫu, không tắt màn ERP.
