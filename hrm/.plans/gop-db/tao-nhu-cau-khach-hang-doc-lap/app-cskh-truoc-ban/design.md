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
| A1b | Màn chọn phân hệ vẽ ĐÚNG hiện trạng app (`UserRoleModuleCard`, 04/12): bản TPE có dòng đầu **'TRAO ĐỔI CÔNG VIỆC' (Chat + TPE SMART AGENT)** — chỉ flavor chatEnabled (tpeLocal/tpeDev/tpeProd); Toyota (toyotasonglam) hiện chưa bật chat, NHƯNG **app Toyota sẽ cập nhật lên code giống TPE** (user 04/12) ⇒ mockup Toyota cũng có dòng Trao đổi công việc (Chat + TPE SMART AGENT); khi làm phải bật chatEnabled cho flavor Toyota. Thứ tự: [Trao đổi công việc] · Công việc · **CSKH TRƯỚC BÁN** · Chấm công · Meeting · Đào tạo - Đánh giá · Quản lý cơm. Thẻ CSKH chèn vào `moduleOptions()` sau Công việc (dùng chung bảng Chuyển phân hệ ở drawer). |
| A2 | Báo giá trên app = **báo giá nhanh loại "Tự nhập"**: chọn KH + nhu cầu, danh sách hàng PHẲNG (SL, đơn giá, giảm giá mặt hàng, VAT), ghi chú, tệp. Báo giá có nhóm / hàng cha–con / dịch vụ–chi phí / CTKM / Từ BOM → **app chỉ xem** + "Sửa đầy đủ trên web". |
| A3 | Tổng quan = **việc cần làm**: Sắp hết hạn theo dõi · Chưa có báo giá · Báo giá đang tạo · Báo giá chờ duyệt + 5 nhu cầu mới cập nhật. |
| A4 | Nhu cầu **không có Xoá**, chỉ **Đóng nhu cầu** (ghi chú bắt buộc) như web. |
| A5 | Màu phân hệ = **màu Chấm công** (`#2E71C3` / `#4C90D9`, header `#2763B5 → #17457F → #0B254F`) — bỏ màu tím (user 04/12). |
| A6 | **Mỗi màn 2 phương án: Data TPE / Data Toyota** (user 04/12) — hàng Toyota đặt ngay dưới hàng TPE, nhãn đỏ "DATA TOYOTA" bên trái. |
| A7 | Báo giá cổng Toyota: ô **Nhóm ngành đổi thành Loại xe** (tự lấy theo nhu cầu, chọn tay khi không gắn nhu cầu); điều kiện gửi duyệt theo cổng — Toyota bắt buộc Loại xe thay Nhóm ngành (user chọn phương án 3, 04/12). |
| A8 | ~~(thay bởi A21 ngày 05/12)~~ **Giữ tab 4 "Khách hàng"** (user 04/12): KH của tôi = KH có nhu cầu tôi chủ trì HOẶC báo giá tôi tạo (KH không có trường NV phụ trách; web cũng lọc KH theo người tạo báo giá). Màn CS-30 danh sách · CS-31 chi tiết (nhu cầu + báo giá của tôi, Tạo nhu cầu / Lập báo giá điền sẵn KH). |
| A9 | Đồng ý đề xuất: bảng lọc nhu cầu cổng Toyota có ô **Loại xe** (cần thêm tham số lọc ở BE). |
| A10 | Danh sách nhu cầu = **TOÀN BỘ nhu cầu trong phạm vi quyền xem** (như web), **mặc định Trạng thái = Đang theo dõi**; lọc nhanh **"Nhu cầu tôi theo dõi"** (Kinh doanh chủ trì = tôi) = nút icon cạnh dòng Tổng, khuôn WorkTotalLine (CS-10b). Thẻ hiện thêm dòng 'Chủ trì'. |
| A11 | Bảng lọc nhu cầu ĐẦY ĐỦ = 5 trường web (Công ty–Phòng ban–Bộ phận · Kinh doanh chủ trì · Lĩnh vực · Nhóm ngành · Trạng thái) + Sắp hết hạn (+ Loại xe ở Toyota); ⚙ Cài đặt bộ lọc dùng chung cấu hình web `assign_customer_demands`. |
| A12 | Màn chọn hàng hoá báo giá có **bộ lọc cấu hình được** (CS-25b/25c): tiêu chí lấy từ popup chọn hàng web (21 tiêu chí), mỗi người chọn trường hiện + thứ tự, lưu filter-customizations table mới `quotation_product_picker`; mặc định khác nhau theo cổng (TPE: thương hiệu/hãng/xuất xứ; Toyota: hãng xe/loại xe/model/đời xe). |
| A13 | Form tạo/sửa nhu cầu: **bỏ ô Kinh doanh chủ trì** (tạo trên app = người tạo; đổi người = Bàn giao trên web) — Kinh doanh chủ trì chỉ hiện ở màn xem CS-12. Form Toyota: **Loại xe đứng ngay sau Địa chỉ** (user 04/12). |
| A14 | Giữ dòng 'Chủ trì' trên thẻ danh sách nhu cầu (user 04/12). |
| A16 | Thêm **Mức độ ưu tiên chăm sóc (Hot/Warm/Cold) + phương thức liên hệ + nhắc lặp + Lịch sử chăm sóc** — hồ sơ riêng `../muc-do-uu-tien-cham-soc/design.md` (user 04/12). |
| A17 | **Màn danh sách nhu cầu — user OK thẻ v4** (04/12). Bảng lọc thêm ô **Khách hàng** (select tìm kiếm — mở `CustomerPickerPage` có sẵn của app, tìm phía máy chủ) + **Mức ưu tiên chăm sóc** (chọn nhiều). **Cổng Toyota KHÔNG có trạng thái 'Đã lập dự án TKT'**: lọc Trạng thái chỉ Đang theo dõi / Đóng; bỏ khối Dự án TKT ở chi tiết, badge ở Tổng quan, câu nhắc TKT ở Đóng nhu cầu (user 04/12). |
| A18 | **Form tạo nhu cầu — Khách hàng: chọn có sẵn HOẶC tạo nhanh** (user 04/12). CS-17 chọn KH (CustomerPickerPage: tìm tên/mã/SĐT/MST, nút đáy 'Tạo khách hàng mới'); link '+ Khách hàng mới' trên ô Khách hàng ở CS-13. Tạo nhanh (CS-18 Tổ chức / CS-18b Cá nhân) theo **phương án 1**: Loại KH * (Cá nhân / Tổ chức; Tổ chức chọn tiếp Loại hình * trong 4 loại web) · Tên * · Cá nhân: SĐT * (không trùng) / Tổ chức: MST * (không trùng) + Người liên hệ (Họ tên * · SĐT * · Chức vụ *) · **Tỉnh/TP * ⇒ Phường/Xã * ⇒ Địa chỉ (không bắt buộc)**. BE (API tạo nhanh riêng cho app) tự điền Người đại diện = người liên hệ, Địa chỉ xuất hoá đơn = địa chỉ, Quốc gia = VN — vẫn đủ luật SaveCustomerRequest. SĐT trùng ⇒ lỗi dưới ô + gợi ý 'Chọn KH này'. |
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
| ② Nhu cầu KH | CS-17 chọn KH · CS-18 tạo nhanh KH Tổ chức · CS-18b tạo nhanh KH Cá nhân (lỗi khi Lưu) · CS-10 danh sách · CS-10b lọc nhanh 'Nhu cầu tôi theo dõi' · CS-11 bảng lọc · CS-12 chi tiết · CS-12b menu ⋮ · CS-15 Đóng nhu cầu · CS-13 tạo/sửa · CS-14 lỗi validate · CS-16 lịch sử |
| ④ Khách hàng (05/12, y 7052) | CS-30 tất cả KH · CS-30b lọc nhanh 'KH tôi đăng ký' · CS-31 chi tiết (tôi đăng ký) · CS-31b chi tiết (KD khác đăng ký) — nhóm ⑤ dời xuống y 10600 |
| ⑤ Chăm sóc nhu cầu | CS-40 nhắc chăm sóc trong Việc của tôi · CS-41 Hoàn thành chăm sóc · CS-42 Ghi chăm sóc · CS-43 popup Lịch sử chăm sóc (A16; mở từ nút đầu màn CS-12) |
| ③ Báo giá cá nhân | CS-20 danh sách · CS-21 bảng lọc · CS-22 chi tiết (sửa được) · CS-22b menu ⋮ · CS-23 chỉ xem · CS-24/24b form báo giá nhanh · CS-25 chọn hàng · CS-25b bộ lọc hàng hoá · CS-25c cài đặt bộ lọc · CS-26 sửa dòng hàng · CS-27 xác nhận gửi duyệt · CS-28 xác nhận xóa |

## Biến thể Toyota — khác TPE ở đâu
- Nhu cầu: Loại xe thay Lĩnh vực › Nhóm ngành; SĐT * + Địa chỉ * ; KH cá nhân ẩn Người liên hệ; không có Khánh thành; Thời gian đăng ký chăm sóc = N chung công ty; khối Hàng hoá quan tâm (SL dự kiến).
- Báo giá: dòng hàng điền sẵn từ Hàng hoá quan tâm của nhu cầu; KH cá nhân ẩn Người liên hệ; hàng là xe / phụ kiện / bảo hiểm.
- Báo giá Toyota: ô Loại xe thay Nhóm ngành (A7) — BE thêm cột loại xe cho báo giá + `assertSubmittable` theo cổng.

## Việc BE dự kiến (chưa kiểm hết — kiểm khi viết plan)
- API tạo nhanh KH cho app (A18): nhận tối thiểu, tự điền deputies / invoice_export_address / nation_id rồi đi qua cùng luật SaveCustomerRequest; trả KH + contact để điền form nhu cầu.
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

- 05/12: **A19 Ràng buộc đăng ký chăm sóc** — xem `../rang-buoc-dang-ky-cham-soc/design.md` (R1–R5 đã chốt); Pen CS-13c (TPE nOkRY · Toyota DjymN).
- 05/12: **A20 Chế độ xem màn danh sách nhu cầu** — thanh chọn dưới ô tìm: [Theo thời hạn | Theo nhân viên KD] (mặc định Theo thời hạn, app nhớ lựa chọn).
  - *Theo thời hạn* (CS-10/10b): danh sách phẳng, xếp hạn đăng ký chăm sóc (`deadlineDate()`) tăng dần — còn ít ngày lên trước; nhu cầu không thời hạn (N = 0) xuống cuối. Dòng tổng ghi "· hết hạn sớm lên trước".
  - *Theo nhân viên KD* (CS-10c mới — TPE uFSGn · Toyota OLIBu, x 42149): gom theo Kinh doanh đang đăng ký chăm sóc (chủ trì hiện tại); nhóm xếp theo HỌ TÊN A→Z (cả chuỗi, collation tiếng Việt); trong nhóm xếp như chế độ thời hạn. Đầu nhóm: chữ cái đầu · họ tên (mình ghi "· Bạn") · số nhu cầu + hạn gần nhất; chạm thu/mở, mặc định mở. Dòng tổng ghi "· N nhân viên".
  - Bộ lọc, ô tìm, lọc nhanh "Nhu cầu tôi theo dõi" áp chung 2 chế độ; nhóm chỉ gồm NV trong phạm vi quyền xem. BE: tham số `sort=deadline` + `group_by=owner` (hoặc FE gom trên trang đã tải — chốt ở plan; phân trang theo nhóm cần API riêng).
- 05/12: **A21 Menu Khách hàng (thay A8)** — tab 4 hiện **TẤT CẢ KH trong phạm vi quyền Xem khách hàng** (không còn 'KH của tôi'), mỗi thẻ kèm thông tin nhu cầu:
  - Khối **tình trạng đăng ký chăm sóc**: xanh 'Bạn đang đăng ký' · cam '<KD> đang đăng ký' · xanh lá 'Chưa có Kinh doanh đăng ký' (chưa có nhu cầu / hết hạn / đã đóng, kèm lần gần nhất). Có từ – đến, còn N ngày, mức ưu tiên, tần suất (khi là của tôi).
  - Chân thẻ: số nhu cầu đang theo dõi · số báo giá; 'Tạo nhu cầu' (điền sẵn KH) ẩn khi KD khác giữ.
  - Lọc nhanh icon người ✓ = **'KH tôi đăng ký'** (KH có nhu cầu Đang theo dõi, tôi là chủ trì hiện tại, còn hạn) — CS-30b, dòng 'Đang lọc'. Xếp: KH tôi đăng ký sắp hết hạn lên trước, còn lại theo tên.
  - Bảng lọc (đề xuất): Tỉnh/TP · Loại KH · Tình trạng đăng ký (Tôi / KD khác / Chưa ai) · Kinh doanh đăng ký.
  - Chi tiết CS-31: đầu màn + khối tình trạng; THÔNG TIN; NHU CẦU (mọi nhu cầu trong phạm vi quyền xem nhu cầu, dòng = nhóm ngành/loại xe · giá trị, KD · từ–đến, trạng thái); BÁO GIÁ CỦA TÔI; đáy [📞][Tạo nhu cầu][Lập báo giá]. CS-31b (KD khác giữ): Tạo nhu cầu xám có khoá, chạm ⇒ toast đúng câu ràng buộc; Lập báo giá vẫn được.
  - Pen TPE: CS-30 LA2N2 · CS-30b CsYOX · CS-31 tLjrU · CS-31b V58Zp; Toyota: yM0wR · c8wz6 · apxlD · G60OFy.
- 05/12 (user: "hiện cả KH đã hết hạn CS hoặc đã chốt hợp đồng, demo đủ trường hợp"): khối tình trạng ở CS-30 có **6 trạng thái** — 🔵 Bạn đang đăng ký · 🟠 KD khác đang đăng ký · ⚪ **Hết hạn đăng ký chăm sóc** (từ–đến + KD cũ, KH được nhả) · 🟣 **Đã chốt hợp đồng** (số HĐ · ngày ký · giá trị · KD) · ⚪ **Đã đóng nhu cầu** (ngày · KD · lý do) · 🟢 Chưa có nhu cầu. Chỉ trạng thái 🟠 chặn tạo nhu cầu. Ưu tiên khi KH có nhiều nhu cầu: đang đăng ký (tôi/KD khác) > đã chốt HĐ (gần nhất) > hết hạn / đã đóng (gần nhất) > chưa có. Bảng lọc 'Tình trạng' gồm đủ 6 giá trị. CS-30 TPE/Toyota vẽ dài (~1550) để thấy đủ 6 thẻ; nhóm ⑤ dời xuống y 11200.
- Cần kiểm khi viết plan: nguồn "đã chốt hợp đồng" của KH (HĐ bán HRM theo customer_id; Toyota hợp đồng xe?) — chưa kiểm code.
- 05/12: **A22 Tổng quan (CS-01) cập nhật theo logic mới** — khối đầu 'KH tôi đang đăng ký chăm sóc' (số KH đang giữ + chip HOT/WARM/COLD/Chưa đặt; chạm ⇒ CS-30b / CS-10 lọc mức). Ô CẦN LÀM 8 ô: Cần chăm sóc hôm nay (· N trễ hẹn) · Chưa đặt mức ưu tiên · **Sắp hết hạn chăm sóc** (đổi tên từ 'Sắp hết hạn theo dõi', KH của tôi trong 7 ngày) · **KH vừa hết hạn** (KH được nhả 7 ngày qua, trong phạm vi xem ⇒ CS-30 lọc Hết hạn) · Báo giá đang tạo · Báo giá chờ duyệt · Chưa có báo giá · **Đã chốt hợp đồng** (KH của tôi, tháng này). Danh sách 'Nhu cầu mới cập nhật' thay bằng **CHĂM SÓC HÔM NAY** (trễ hẹn trước, rồi HOT→WARM→COLD; nút theo phương thức; 'Việc của tôi' ⇒ CS-40). Pen: hàng Toyota nhóm ① dời y 166, nhóm ② trở xuống +725.
- 05/12: **A23 Danh sách nhu cầu chỉnh lần 2**
  - Thanh chế độ xem có 3 lựa chọn: **Lịch chăm sóc** (mặc định) · **Kinh doanh** (CS-10c) · **Thị trường** (CS-10d, mới).
  - "Lịch chăm sóc" thay cho "Theo thời hạn": xếp theo ngày nhắc chăm sóc kế tiếp, gần nhất lên trước; nhu cầu chưa có lịch nằm cuối. Trong từng nhóm của 2 chế độ còn lại cũng xếp như vậy.
  - CS-10d nhóm theo phường/xã của KH. Nhóm xếp A→Z, nhóm "Chưa có phường/xã" ở cuối. Đầu nhóm ghi: phường/xã · tỉnh/TP · số nhu cầu · sắp hết hạn dd/mm. Pen: TPE oiRJm (màn jiUTp), Toyota x4v1VD (màn raizG); các cột từ CS-11 trở đi dời +473.
  - Đổi nhãn: "hết hạn gần nhất" → "sắp hết hạn"; "Kinh doanh chủ trì" / "Chủ trì:" → "Kinh doanh"; "Liên hệ bằng" → "Phương thức liên hệ với KH" (CS-13/14/13c, CS-41, CS-42).
  - **Màu xe — chỉ Toyota** (TPE không bán xe).
    - **Chọn nhiều màu** (user chốt 05/12).
    - Form CS-13/14/13c: ô Màu xe không bắt buộc, nằm 1 dòng riêng dưới hàng Loại xe – Giá trị. Màu đã chọn hiện thành chip (chấm màu + tên + ×); bấm vào ô mở sheet tick nhiều màu. Các hàng khác giữ như cũ.
    - Thẻ danh sách: 1 màu thì ghi tên màu; từ 2 màu thì ghi chấm từng màu + "N màu". Màn chi tiết CS-12 có dòng "Màu xe" ghi đủ tên các màu; dòng đầu ghi "tên màu đầu +N".
    - Bảng lọc CS-11: thêm "Màu xe" (chọn nhiều) sau Loại xe; lấy nhu cầu có ít nhất 1 màu trùng.
    - Danh sách màu cố định trong code: Trắng · Trắng ngọc trai · Đen · Bạc · Xám · Đỏ · Xanh · Nâu · Be.
    - BE cần lưu danh sách màu của nhu cầu (nhiều giá trị): cột JSON hoặc bảng phụ — chọn khi viết plan.
  - Chân thẻ: khoảng cách 12 → 6 cho vừa nhãn "Kinh doanh: …". Khi code, tên KD dài phải cắt "…".
- 05/12: **T1 chốt (pa 2)** — "Thời gian đăng ký chăm sóc" giữ chỗ cấu hình cũ (TPE: Lĩnh vực Công ty kinh doanh, cột `demand_due_days` · Toyota: Cấu hình hạn); nhóm Thiết lập CSKH trước bán có mục mở đúng chỗ theo cổng; TPE đổi nhãn "Thời gian hiệu lực nhu cầu" / "Thời hạn theo dõi" ⇒ "Thời gian đăng ký chăm sóc" (web + Pen app). N đang dùng cho: chụp hạn lúc tạo nhu cầu, cron 01:20 cảnh báo + tự đóng, danh sách nhu cầu, thông báo bàn giao, Báo cáo tổng hợp CSKH tiềm năng. Pen: các nhãn TPE đã đổi.

- 06/12: **A24 chốt tồn Đợt 3 (T5b, T6, T7, T8)** — Pen đã vẽ lại:
  - **T6:** CS-30 Khách hàng CHỈ hiện KH tôi đang đăng ký chăm sóc (nhu cầu Đang theo dõi, tôi chủ trì hiện tại, còn hạn). Bỏ 6 tình trạng, bỏ lọc nhanh 'KH tôi đăng ký', bảng lọc chỉ Tỉnh/TP · Loại KH. Pen: CS-30b cũ (CsYOX · Toyota c8wz6) đổi thành CS-30 mới; CS-30 cũ (LA2N2 · yM0wR) và CS-31b (V58Zp · G60OFy) làm mờ, gắn "[BỎ 06/12]".
  - **T5b (thay T5):** ô Tổng quan 'KH vừa hết hạn' chỉ đếm KH do CHÍNH TÔI vừa nhả (nhu cầu tôi chủ trì bị cron đóng do hết hạn trong 7 ngày qua). Chạm vào mở CS-10 với giá trị lọc mới 'Hết hạn 7 ngày qua' ở ô 'Hạn đăng ký chăm sóc' của CS-11.
  - **T7:** không còn áp dụng, vì CS-31b đã bỏ và ràng buộc chỉ chặn tạo nhu cầu.
  - **T8:** ô 'Đã chốt hợp đồng' đếm HĐ bán HRM ký trong tháng của KH mà tôi TỪNG là Kinh doanh chủ trì một nhu cầu (kể cả nhu cầu đã đóng hoặc đã bàn giao đi), tính từ 'KH đã ký' trở đi.
  - **06/12 (sửa lại theo user, THAY T6 + T8 ở trên):**
    - CS-30 = **KH tôi ĐÃ TỪNG đăng ký** (từng chủ trì ≥1 nhu cầu của KH, mọi trạng thái, kể cả đã bàn giao đi). Giữ khối tình trạng, bỏ 'Chưa có nhu cầu' ⇒ còn 5 (tôi đang ĐK · KD khác đang ĐK · Hết hạn · Đã chốt HĐ · Đã đóng). Giữ CS-30b lọc nhanh 'KH tôi đang đăng ký' và CS-31b. Bảng lọc: Tỉnh/TP · Loại KH · Tình trạng (5).
    - **CS-32 Tìm khách hàng (mới):** mở từ ô tìm ở CS-30, tìm toàn bộ KH theo đúng logic bảo mật web `CustomerService::index` (phạm vi quyền Xem KH + KH của mình; KH cá nhân của người khác chỉ hiện khi gõ khớp đúng trọn SĐT; SĐT KH cá nhân không phải của mình che '-').
    - Ô 'Đã chốt hợp đồng': HĐ bán trạng thái 'KH đã ký', lập từ báo giá gắn với nhu cầu DO TÔI TẠO (`quotations.customer_demand_id` → nhu cầu `created_by` = tôi), ký trong tháng.
    - Pen: CS-30 cũ (LA2N2 · yM0wR) + CS-31b khôi phục; CS-30b về lại lọc nhanh; CS-32 mới (zpXL6 · NJS3K tại x 37892).
