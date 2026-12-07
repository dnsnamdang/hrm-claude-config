# Đợt 4a — Quyết định khi làm theo bản vẽ Pen (user chốt 06/12/2026)

> Nguyên tắc user 06/12: "Tuân thủ 100% theo thiết kế, nếu có xung đột với skill hay rule thì hỏi lại tôi."
> Ảnh chuẩn: `wt-tao-nhu-cau-doc-lap/tpe-app/.superpowers/sdd/plan-4a/pen/<id>.png` (INDEX.md). Bảng so chi tiết: `.../plan-4a/design-gap.md`.
> Phần bản vẽ ghi ⇒ làm đúng bản vẽ. Phần nào trong bảng dưới khác bản vẽ thì làm theo bảng.

## Câu 1 — Dữ liệu BE (pa 1)
Cho phép sửa hrm-api nhánh `gop_db-tao-nhu-cau-doc-lap`: thêm vào `CustomerDemandListResource` + query: loại KH, người liên hệ + SĐT, ngày bắt đầu chăm sóc, số báo giá; `keyword` lọc thêm mã KH. Không migration. Có PHPUnit. Chưa push.

## Câu 2 — Bản vẽ ↔ skill (pa 1: theo bản vẽ, 16 điểm)
A1 nút chọn Mức ưu tiên / Phương thức / Loại KH = 3 nút rời tô màu + "· N ngày" (widget riêng CSKH) · A2 màn chọn KH thẻ khung + avatar + chip loại + › + "N kết quả" · A3 bảng lọc theo thứ tự/kiểu bản vẽ (bản riêng CSKH, không đổi widget chung) · A5 thẻ số tiền rút gọn "1.2 tỷ / 955 triệu" (chi tiết + form số đủ) · A6 "Kinh doanh: Bạn" · A7 thẻ không badge trạng thái · A8 badge HOT/WARM/COLD viết hoa + icon 🔥☀❄ · A9 đầu chi tiết không mã KH · A10 Đóng nhu cầu nút đỏ "Đóng nhu cầu", không hỏi lại lần 2 · A11 chữ "Khách hàng mới" / "Tạo khách hàng mới" / "Tạo nhanh khách hàng", nút "Lưu" · A12 icon (!) trước câu lỗi (bản riêng CSKH) · A13 nhóm của mình / nhóm đầu mở, nhóm khác gập · A14 hộp ràng buộc chữ đỏ + câu "Không lưu được nhu cầu. Liên hệ quản lý nếu cần bàn giao khách." · A15 thẻ phân hệ "Khách hàng tiềm năng" + icon người–kính lúp · A16 form TPE tách Lĩnh vực / Nhóm ngành · A17 Toyota: Người liên hệ chỉ hiện KH tổ chức.
**NGOẠI LỆ A4 (user):** MỌI màn CSKH giữ icon Chat + chuông trên header (kể cả chi tiết / form / lịch sử) — khác bản vẽ.

## Câu 3 — Phạm vi / bản vẽ tự lệch (pa 1)
C1 chi tiết: thanh đáy 4a chỉ nút vuông ✎ (Sửa); "Ghi chăm sóc" 4b, "Lập báo giá" 4c · C2 Tổng quan rỗng: 8 ô (0) + thẻ rỗng có "+ Tạo nhu cầu" · C3 Lịch sử: timeline + icon như bản vẽ, nhãn + nội dung theo BE · C4 Khánh thành: chọn tháng/năm, lưu ngày 01, app hiện MM/yyyy · C5 giữ 2 tab Báo giá / Khách hàng "đang xây dựng", drawer ẩn "Báo giá" tới 4c · C6 drawer có CTA "+ Tạo mới" (cùng sheet), badge "Nhu cầu khách hàng" = số Cần chăm sóc hôm nay · C7 "Hết hạn 7 ngày qua" giữ cả 2 cổng · C8 nút liên hệ: Gọi ☎ gọi máy, Nhắn 💬 SMS, Trực tiếp ở Tổng quan chưa có nút (✓ ở 4b), thẻ danh sách Trực tiếp hiện ☎ · C9 Nhắn tin: "Nhắn lại dd/mm".

## Controller tự quyết (kỹ thuật)
- Chấm màu xe: bảng 9 màu cố định code → hex trong app (A23 danh sách cố định).
- Chip mức ưu tiên ở khối "KH tôi đang đăng ký" chỉ hiển thị (R10) — chờ BE filter `held=1` nếu user muốn.

## Câu 4 — KH trùng ở CS-18b (pa 2)
Không sửa BE: chỉ hiện tên KH trùng (bỏ phần "· KCN Đình Vũ" của bản vẽ).
- Controller: "Mỗi N ngày" lấy `remind_days` của mức ưu tiên từ `form-options.care_priorities`; MST/tỉnh KH ở form Sửa lấy từ API thông tin KH có sẵn — không đổi BE.

## Câu 5 — Khối "BÁO GIÁ · N" ở chi tiết (pa 1): ẩn tới 4c.
## Câu 6 — "+ Thêm hàng hoá" form Toyota (pa 1): theo bản vẽ, link ở dòng nhãn "Hàng hoá quan tâm", vùng chạm nới ≥ 44pt (nhìn như bản vẽ).

## Câu 7 — Đầu menu trái (tạm pa 1): giữ icon người–kính lúp + hình nền widget chung.
## Câu 8 — Chạm thẻ nhu cầu từ meeting (pa 2): hrm-api show() trả nhu cầu meeting chỉ xem; app mở chi tiết CSKH.

## Câu 9 — Nhóm Kinh doanh/Thị trường (pa 1): hiện đủ đầu nhóm từ /groups, mở nhóm mới tải dòng (employee_id / ward_id); nhóm của mình mở + tải sẵn.
## Câu 10 — BE thêm ward_id (+none) (pa 1).
## Câu 11 — SĐT trên thẻ (tạm): ai xem được nhu cầu thì thấy SĐT.
## Câu 12 — Quyền danh sách nhu cầu (pa 1): giữ mã assign.danh_sach_nhu_cau_khach_hang.view 4 phạm vi; Catalog sang nhóm CSKH trước bán, tên 'Xem danh sách nhu cầu KH'; không quyền ⇒ do mình tạo HOẶC mình đang phụ trách.

## Câu 13 — Mức ưu tiên ngoài form-options (pa 1): BE trả remind_days + sort_order trong care_priority của dòng danh sách; app ưu tiên giá trị dòng.

## Câu 14 (pa 1): mọi phạm vi xem cộng thêm nhu cầu do mình tạo. R11: ô chọn nhu cầu khi lập báo giá KHÔNG cộng created_by.
