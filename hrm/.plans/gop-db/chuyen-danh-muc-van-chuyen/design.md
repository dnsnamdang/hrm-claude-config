# Chuyển 5 danh mục Vận chuyển – Bốc xếp từ ERP sang HRM

**Người phụ trách:** @junfoke — 2026-12-09 · Không có Redmine task
**Spec đầy đủ:** `docs/superpowers/specs/gop-db/2026-12-09-chuyen-danh-muc-van-chuyen-design.md`
**Khuôn:** đợt 2c `.plans/gop-db/quan-ly-hang-hoa/chuyen-danh-muc-xe/`

## Mục tiêu

Chuyển 5 màn ERP còn lại của menu "Vận chuyển – Bốc xếp" sang HRM: Điểm đầu, Tuyến đường, Công thức vận chuyển, Công thức vận chuyển khác, Giá bốc xếp. **ERP giữ nguyên, chưa chặn** — hai bên dùng song song, chặn ERP là đợt sau khi user yêu cầu.

Nghiệp vụ giữ như ERP, giao diện theo chuẩn HRM.

## Phạm vi

- HRM ghi thẳng các bảng ERP trong DB gộp. **Không di trú, không tạo bảng mới.**
- Menu: Danh mục dùng chung → Xe – Logistics → Danh mục xe, đứng sau Nhiên liệu. Đường dẫn `/master-data/...`.
- Quyền: **5 cặp mã mới** `master_data.<feature>.view` / `.manage` theo khuôn 2c (Nhiên liệu), đăng ký vào `$vehicleCatalogs`. 3 mã ERP giữ nguyên cho ERP. Mã mới phải cấp cho vai trò sau khi lên prod.
- **Ngoài phạm vi:** sửa code ERP (kể cả chặn ghi, đổi menu), báo cáo bốc xếp (đã có ở HRM), bổ sung tuyến xã mới (feature `tuyen-duong-xa-moi-sau-sap-nhap`), đồng bộ CRM (đang tắt).

## Các đợt (phương án A, user duyệt 09/12/2026)

1. Điểm đầu + Tuyến đường
2. Công thức vận chuyển + Công thức vận chuyển khác
3. Giá bốc xếp
4. Kiểm chứng tổng, lập danh sách vai trò cần cấp quyền → **dừng, chờ user bảo đẩy**

Lên prod **cả gói một lần**. Không commit/push khi user chưa bảo.

## Quyết định đã chốt (user trả lời Q1–Q6 ngày 09/12/2026)

| # | Câu hỏi | Chốt |
|---|---|---|
| Q1 | Công thức VC khác (không ai đọc) | **Vẫn chuyển** — "không dùng thì vẫn phải có" |
| Q2 | Popup tạo nhanh tuyến ở ERP | **Giữ** |
| Q3 | Chặn ERP | **Chưa chặn** truy cập ERP |
| Q4 | Điều kiện Xoá | **Theo quy tắc đang có**: chưa nơi nào dùng thì Xoá cứng, đã dùng thì chỉ Khoá |
| Q5 | Phân quyền theo cấp | **Không chia cấp**, nhưng đủ cặp Xem / Quản lý theo quy tắc chung |
| Q6 | Thêm tuyến / sửa chi phí theo tuyến ở Công thức VC | **Giữ như ERP** (không làm) |
| — | Lên prod | **Cả gói**, làm + kiểm xong, user bảo mới đẩy |

## Quyết định chính theo màn

- **Điểm đầu:** không có trạng thái → không Khoá. Xoá cứng khi không tuyến nào và không công ty nào trỏ tới.
- **Tuyến đường:** tên tự ghép từ điểm đầu, ghi chú, xã, tỉnh, không trùng. Khoá / Mở khoá; Xoá cứng chỉ khi không bảng nào trong 19 bảng tham chiếu trỏ tới.
- **Công thức vận chuyển:** khi lưu **không được đụng** các dòng chi phí theo tuyến.
  - Local có 2.639 dòng, trong đó 2.632 dòng mồ côi nhưng hợp đồng VC của ERP vẫn đọc.
  - Dòng còn gắn tải trọng thì giữ nguyên cả id.
  - Cặp dòng xe–tải trọng mới thì sinh bộ tuyến chuẩn với chi phí 0, giống ERP.
  - Bỏ Sao chép (luôn lỗi) và nút lưu từng dòng xe (nổ 500).
  - Thêm Khoá / Mở khoá; Xoá chỉ khi công thức chưa có dòng xe nào.
- **Công thức VC khác:** mỗi công ty 1 dòng, không có trạng thái, Xoá cứng (không ai trỏ tới).
- **Giá bốc xếp:** theo công ty đang thao tác. Loại đã phát sinh ở phiếu thì ẩn Xoá, chỉ Khoá.
- Lỗi rõ ràng của ERP được sửa khi chuyển, từng chỗ ghi ở spec §5.
- ⚠️ Chạy song song với ERP: ERP lưu Công thức VC là xoá-ghi lại chi tiết; ERP lưu Giá bốc xếp tự mở khoá dòng. Ghi để biết, không sửa ERP.
