# App mobile — phân hệ CSKH trước bán (Nhu cầu KH + Báo giá cá nhân)

Thuộc hồ sơ lớn `tao-nhu-cau-khach-hang-doc-lap/` (làm tiếp sau luồng tạo nhu cầu độc lập, nhánh
`gop_db-tao-nhu-cau-doc-lap`). Trạng thái: **MOCKUP (04/12/2026), chưa code** — code phải xin phép riêng.

## Mục đích
Kinh doanh **ghi nhận nhu cầu khách hàng ngay khi gặp khách để chăm sóc tiếp** (user 04/12).
Báo giá nhanh là bước sau của nhu cầu.

## Quyết định user chốt (04/12/2026)
| # | Nội dung |
|---|---|
| A1 | Phân hệ riêng trên **màn chọn phân hệ sau đăng nhập, đứng ngay dưới Công việc**. |
| A2 | Báo giá trên app = **báo giá nhanh loại "Tự nhập"**: chọn KH + nhu cầu, danh sách hàng PHẲNG (SL, đơn giá, giảm giá mặt hàng, VAT), ghi chú, tệp. Báo giá có nhóm / hàng cha–con / dịch vụ–chi phí / CTKM / Từ BOM → **app chỉ xem** + "Sửa đầy đủ trên web". |
| A3 | Tổng quan = **việc cần làm**: Sắp hết hạn theo dõi · Chưa có báo giá · Báo giá đang tạo · Báo giá chờ duyệt + 5 nhu cầu mới cập nhật. |
| A4 | Nhu cầu **không có Xoá**, chỉ **Đóng nhu cầu** (ghi chú bắt buộc) như web. |
| A5 | Màu phân hệ = **màu Chấm công** (`#2E71C3` / `#4C90D9`, header `#2763B5 → #17457F → #0B254F`) — bỏ màu tím (user 04/12). |
| A6 | **Mỗi màn 2 phương án: Data TPE / Data Toyota** (user 04/12) — hàng Toyota đặt ngay dưới hàng TPE, nhãn đỏ "DATA TOYOTA" bên trái. |
| A7 | Báo giá cổng Toyota: ô **Nhóm ngành đổi thành Loại xe** (tự lấy theo nhu cầu, chọn tay khi không gắn nhu cầu); điều kiện gửi duyệt theo cổng — Toyota bắt buộc Loại xe thay Nhóm ngành (user chọn phương án 3, 04/12). |
| A8 | **Giữ tab 4 "Khách hàng"** (user 04/12): KH của tôi = KH có nhu cầu tôi chủ trì HOẶC báo giá tôi tạo (KH không có trường NV phụ trách; web cũng lọc KH theo người tạo báo giá). Màn CS-30 danh sách · CS-31 chi tiết (nhu cầu + báo giá của tôi, Tạo nhu cầu / Lập báo giá điền sẵn KH). |
| A9 | Đồng ý đề xuất: bảng lọc nhu cầu cổng Toyota có ô **Loại xe** (cần thêm tham số lọc ở BE). |
| A10 | Danh sách nhu cầu = **TOÀN BỘ nhu cầu trong phạm vi quyền xem** (như web), **mặc định Trạng thái = Đang theo dõi**; lọc nhanh **"Nhu cầu tôi theo dõi"** (Kinh doanh chủ trì = tôi) = nút icon cạnh dòng Tổng, khuôn WorkTotalLine (CS-10b). Thẻ hiện thêm dòng 'Chủ trì'. |
| A11 | Bảng lọc nhu cầu ĐẦY ĐỦ = 5 trường web (Công ty–Phòng ban–Bộ phận · Kinh doanh chủ trì · Lĩnh vực · Nhóm ngành · Trạng thái) + Sắp hết hạn (+ Loại xe ở Toyota); ⚙ Cài đặt bộ lọc dùng chung cấu hình web `assign_customer_demands`. |
| A12 | Màn chọn hàng hoá báo giá có **bộ lọc cấu hình được** (CS-25b/25c): tiêu chí lấy từ popup chọn hàng web (21 tiêu chí), mỗi người chọn trường hiện + thứ tự, lưu filter-customizations table mới `quotation_product_picker`; mặc định khác nhau theo cổng (TPE: thương hiệu/hãng/xuất xứ; Toyota: hãng xe/loại xe/model/đời xe). |
| A13 | Form tạo/sửa nhu cầu: **bỏ ô Kinh doanh chủ trì** (tạo trên app = người tạo; đổi người = Bàn giao trên web) — Kinh doanh chủ trì chỉ hiện ở màn xem CS-12. Form Toyota: **Loại xe đứng ngay sau Địa chỉ** (user 04/12). |
| A14 | Giữ dòng 'Chủ trì' trên thẻ danh sách nhu cầu (user 04/12). |
| A15 | Thêm trường **Nguồn khách hàng** vào nhu cầu (biết KH tới từ kênh nào): **BẮT BUỘC** (user 04/12), chọn từ **danh mục khai báo MỚI 'Nguồn khách hàng'** (chưa có — sẽ xây ngay sau, user 04/12). Form TPE + Toyota: cùng hàng, đứng TRƯỚC ô số ngày (Thời hạn theo dõi / Thời gian đăng ký chăm sóc). Chi tiết CS-12: dòng 'Nguồn khách hàng'; dòng nguồn tạo cũ đổi nhãn 'Tạo từ'. |

## Quyết định của Claude (user chưa xác nhận — xem khi duyệt mockup)
- Bảng lọc CS-30 (Tỉnh/TP · Có nhu cầu đang theo dõi · Có báo giá chờ duyệt) và sắp xếp KH có nhu cầu sắp hết hạn lên đầu.
- Danh sách báo giá = do tôi tạo (bảng lọc bỏ ô phạm vi tổ chức + người tạo). Tổng quan + tab Khách hàng giữ phạm vi 'của tôi'.
- Bàn giao nhu cầu, Lập dự án TKT: vẫn làm trên web; app chỉ hiện trạng thái.
- Nhãn 'Thời gian đăng ký chăm sóc' rút còn 'Đăng ký chăm sóc' ở dòng chi tiết cho vừa màn.
- Footer form báo giá: [Lưu nháp | Lưu và gửi duyệt]; chi tiết Đang tạo: [Sửa | Gửi duyệt]; Xóa ở menu ⋮.

## Bản vẽ
`~/Documents/demo giao dien/pencil_design/meeting-mobile.pen`, khu **x 35540–41200, y −1700…8300** (mỗi nhóm: hàng TPE rồi hàng Toyota)
(khung tiêu đề xanh "CSKH TRƯỚC BÁN (APP)"). Sao lưu trước khi vẽ: `meeting-mobile.backup-20261204-truoc-cskh-truoc-ban.pen`.

| Nhóm | Màn |
|---|---|
| ① Vào phân hệ + Tổng quan | CS-00a chọn phân hệ · CS-00b menu trái · CS-00c sheet Tạo mới · CS-01 Tổng quan · CS-01b Tổng quan rỗng |
| ② Nhu cầu KH | CS-10 danh sách · CS-10b lọc nhanh 'Nhu cầu tôi theo dõi' · CS-11 bảng lọc · CS-12 chi tiết · CS-12b menu ⋮ · CS-15 Đóng nhu cầu · CS-13 tạo/sửa · CS-14 lỗi validate · CS-16 lịch sử |
| ④ Khách hàng của tôi | CS-30 danh sách · CS-31 chi tiết |
| ③ Báo giá cá nhân | CS-20 danh sách · CS-21 bảng lọc · CS-22 chi tiết (sửa được) · CS-22b menu ⋮ · CS-23 chỉ xem · CS-24/24b form báo giá nhanh · CS-25 chọn hàng · CS-25b bộ lọc hàng hoá · CS-25c cài đặt bộ lọc · CS-26 sửa dòng hàng · CS-27 xác nhận gửi duyệt · CS-28 xác nhận xóa |

## Biến thể Toyota — khác TPE ở đâu
- Nhu cầu: Loại xe thay Lĩnh vực › Nhóm ngành; SĐT * + Địa chỉ * ; KH cá nhân ẩn Người liên hệ; không có Khánh thành; Thời gian đăng ký chăm sóc = N chung công ty; khối Hàng hoá quan tâm (SL dự kiến).
- Báo giá: dòng hàng điền sẵn từ Hàng hoá quan tâm của nhu cầu; KH cá nhân ẩn Người liên hệ; hàng là xe / phụ kiện / bảo hiểm.
- Báo giá Toyota: ô Loại xe thay Nhóm ngành (A7) — BE thêm cột loại xe cho báo giá + `assertSubmittable` theo cổng.

## Việc BE dự kiến (chưa kiểm hết — kiểm khi viết plan)
- API đếm cho Tổng quan (4 số, phạm vi của tôi).
- Danh mục mới 'Nguồn khách hàng' (bảng + màn danh mục web + quyền) + cột nguồn trên nhu cầu (meeting_investment_demands) + API form-options.
- API danh sách KH của tôi (gom từ nhu cầu + báo giá) + chi tiết KH kèm nhu cầu / báo giá của tôi.
- Lọc nhu cầu theo Loại xe (Toyota) + 'Sắp hết hạn' (thêm vào filterFields web để cấu hình đồng bộ); báo giá lưu Loại xe + điều kiện gửi duyệt theo cổng.
- Filter-customizations table mới `quotation_product_picker` + mặc định theo cổng; API tìm hàng của app nhận đủ tham số lọc như ProductPickerPanel.
- Tham số lọc "Sắp hết hạn" (is_due_soon) cho danh sách nhu cầu — web chưa có lọc này.
- Kiểm: API tìm hàng theo bảng giá (QuotationProductSearchModal), luật trùng dòng hàng, đơn giá sửa được không,
  ánh xạ cấp duyệt → người duyệt (calculate-level), API lưu báo giá chấp nhận payload phẳng không nhóm.

## Bước tiếp
User duyệt mockup (đã chốt A1–A15) → viết plan (TPE_APP + hrm-api) → xin phép code.
