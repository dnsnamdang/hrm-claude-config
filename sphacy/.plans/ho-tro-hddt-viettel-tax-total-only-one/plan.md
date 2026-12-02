# Hỗ trợ: HĐĐT Viettel báo TAX_TOTAL_ONLY_ONE_TAX_PERCENTAGE (không có số Redmine) — @cuong61n

Yêu cầu từ hỗ trợ (Tuấn Kiệt), 02/12/2026: GPP `phuckhue3388` (Công ty TNHH Y Dược Phúc Khuê, cơ sở 5467,
MST 0319333388, HĐĐT Viettel mẫu `1/001` ký hiệu `C26MVN`) bấm "Xuất hoá đơn điện tử" thì báo
`TAX_TOTAL_ONLY_ONE_TAX_PERCEN…` + "Có lỗi xảy ra khi xuất hóa đơn điện tử". Ảnh chụp màn hình khách lúc 17:35 20/11/2026.

## Task

- [x] (02/12/2026) Điều tra trên prod GPP
  - Nghiệp vụ: lỗi chỉ xảy ra từ khoảng 13h 19/11 đến 9h 21/11/2026, đã tự hết. Từ 21/11 đến nay cơ sở xuất
    bình thường (riêng 02/12 đã xuất 8 hoá đơn, đến số C26MVN529). Không còn hoá đơn nào kẹt: 11 hoá đơn
    tháng 11–12 chưa có HĐĐT đều đã huỷ. Các hoá đơn bán ngày 20/11 đã được xuất bù ngày 21/11.
  - Nguyên nhân: mã lỗi do Viettel trả về (không có trong code SPHACY): mỗi mức thuế chỉ được có MỘT dòng trong
    `taxBreakdowns`. Code `EInvoiceService` (create + preview) đang đẩy mỗi sản phẩm một dòng `taxBreakdowns`,
    nên hoá đơn nhiều sản phẩm cùng 5% có nhiều dòng 5%. Viettel thường chấp nhận (232 HĐĐT thành công của cơ
    sở này có lặp mức thuế), nhưng từ 19/11 chiều đến 21/11 sáng thì không HĐĐT nào có lặp mức thuế được xuất
    trên toàn bộ cơ sở Viettel. Phúc Khuê là cơ sở Viettel duy nhất (trong 120 ngày) có hoá đơn lặp mức thuế, vì
    vậy chỉ cơ sở này bị lỗi. Rất có thể phía Viettel bật kiểm tra rồi gỡ ra; nếu bật lại, cơ sở này sẽ lỗi lại.
  - Đã kiểm: DB prod (drugstores, e_invoice, invoice, invoice_detail), laravel.log 2 server API (chỉ còn từ
    26/11, 43 lần preview + 43 lần createInvoice đều thành công). Không gọi thử lên Viettel.
  - Trạng thái: đã báo hỗ trợ. Đề xuất sửa code gộp `taxBreakdowns` theo mức thuế (chờ quyết định).

- [x] (02/12/2026) Hoá đơn HD2352768 không xem trước (preview) được HĐĐT
  - Nghiệp vụ: hoá đơn này của **cơ sở khác** — 1832 Nhà thuốc Tây Quốc Nam (user `sphquocnam5723`,
    MST 030084001824, mẫu `2/001`), không phải Phúc Khuê, không liên quan lỗi TAX_TOTAL. Nguyên nhân: Viettel
    trả **401 UNAUTHORIZED** — tài khoản/mật khẩu SInvoice khai trong phần mềm không đăng nhập được Viettel.
    Cơ sở mới cấu hình HĐĐT lúc 20:22 26/11, từ đó bấm preview/xuất nhiều lần (26/11, 27/11, 01/12, 02/12)
    nhưng chưa xuất được hoá đơn nào. Ngoài ra ký hiệu đang khai `C25MQN` là ký hiệu năm 2025 → năm 2026
    phải là `C26M…` (đúng theo ký hiệu đã đăng ký trên Viettel), không thì đăng nhập được vẫn lỗi.
  - Kỹ thuật: gọi lại `EInvoiceService::previewEInvoice(invoice_id=3616695)` trên api-01 (chỉ preview nháp,
    không phát hành) → `{"status":401,"detail":"401 UNAUTHORIZED Unauthorized"}`. Mật khẩu có lưu (11 ký tự,
    không dính khoảng trắng). Log 2 server: các lần createInvoice từ 01/12 đều không tạo bản ghi `e_invoice`.
  - Trạng thái: báo hỗ trợ — nhà thuốc kiểm tra/lấy lại tài khoản + mật khẩu SInvoice (tài khoản gọi API) với
    Viettel, cập nhật lại trong phần mềm cùng ký hiệu năm 2026. Không sửa code/dữ liệu.
  - (02/12/2026) Nhà thuốc gửi lại tài khoản/mật khẩu SInvoice: tài khoản khớp, mật khẩu KHÁC bản đang lưu.
    Thử mật khẩu mới qua API `createInvoiceDraftPreview` với body rỗng (không tạo hoá đơn) → vẫn **401**.
    Đối chứng bằng tài khoản Phúc Khuê cùng cách gọi → qua đăng nhập (400 GENERAL_INVOICE_INFO_REQUIRED) → cách
    kiểm đúng, server không bị chặn. Kết luận: mật khẩu nhà thuốc gửi cũng không đăng nhập API Viettel được →
    nhà thuốc phải làm với Viettel (đăng nhập vinvoice.viettel.vn kiểm tra, đổi mật khẩu lần đầu nếu bị yêu cầu,
    nhờ Viettel bật quyền gọi API). Chưa cập nhật mật khẩu vào DB vì chưa đúng. Ký hiệu C25MQN vẫn cần xác nhận.
