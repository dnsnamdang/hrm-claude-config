# Task 8 Step 1 — Mockup HĐNT: báo cáo

Trạng thái: **XONG mockup, chờ user chốt** (Step 2 chưa làm).
- Không sửa source, không commit, không ghi DB, không đụng server có sẵn. Server tĩnh tạm cổng 8771 đã tắt.
- File token tạm của Playwright đã xoá.

File mockup: `HRM/.plans/gop-db/hop-dong-nguyen-tac/mockup-hdnt.html` (6,5 MB, 1 file).
Thanh chuyển khung nằm ở góc dưới trái, hoặc mở thẳng bằng `#A` `#B1` `#B2` `#C` `#D` `#E` `#F` `#F2` `#G`.

## Cách dựng
- **Nguồn DOM + CSS**: màn thật `http://127.0.0.1:3000` (namdangit), làm theo memory hrm-demo-html-dung-style-v2.
  - Mọi POST/PUT/DELETE tới API bị abort ngay trong trình duyệt.
  - Màn khuôn:
    - `/assign/contracts` (A)
    - `/assign/contracts/10503/edit` (B1, B2, C)
    - `/assign/contracts/10503` (D, E, F, F2, G)
- **Dữ liệu**: API :8000 dùng DB `db_gop_6_11`, chưa có cột `hrm_contracts.type` nên báo lỗi 400. Tôi lấy dữ liệu theo cách sau:
  - Chạy `GET` thật bằng code nhánh `gop_db-hop-dong-nguyen-tac` (đã có Task 5–7) trên DB rehearsal.
  - Gọi trong tiến trình qua HTTP kernel (`scratchpad/mockup-hdnt/dump.php`): không mở cổng, chỉ đọc. Token sinh trong tiến trình, không in ra, không lưu.
  - Dữ liệu được biến thành HĐNT trong bộ nhớ (`gen_api.py`): type 4, mã `HĐNT_…`, `allocated_price` (dòng 2 thấp hơn niêm yết 5%), `until_date`, điều khoản thanh toán, `principle_conflicts`, trạng thái 6/21, các cờ `is_can_extend` / `is_can_approve_extend`, lịch sử "Thay thế HĐNT cũ".
  - Màn thật nhận dữ liệu này qua `page.route`.
  - (Tôi có thử dựng kịch bản bằng transaction rồi rollback trên DB rehearsal nhưng bị chặn quyền nên bỏ, chuyển sang đổi dữ liệu trong bộ nhớ.)
- **Đổi trạng thái màn**: đổi bằng chính Vue của trang:
  - Ghi đè các computed `tabs`, `filterFields`, `tableColumns`.
  - Đặt `discountMethod = null`.
  - Đặt `extra_price = allocated − quoted` để Vue tự tính lại Thành tiền và VAT theo giá điều chỉnh.
  - Đặt `formError` / `touched`.
- **Component mới đều là component thật**, mount bằng Vue:
  - Ô nhập: V2BaseFloatingField, V2BaseDatePicker, V2BaseInput, V2BaseSelect, V2BaseCurrencyInput, V2BaseLabel, V2BaseTextarea.
  - Gợi ý / cảnh báo: V2BaseFieldHint, V2BaseWarningList, V2BaseHighlightNote.
  - Nút: V2BaseButton.
- **Popup**: dùng popup thật của màn chi tiết.
  - Gia hạn: dựng trên `ContractCustomerSignedModal`.
  - Từ chối: popup lý do `contract-reason-modal`.
  - Lịch sử: `CatalogHistoryModal`.
- **Đóng gói**: CSS gom toàn bộ thẻ `<style>` + remixicon CDN + CSS CKEditor; font và ảnh nhúng base64.
  - Script: `scratchpad/mockup-hdnt/` (`hdnt.js`, `gen_api.py`, `build.py`, `measure.js`, `head-comment.txt`).

## Số đo (Playwright, 1600×900, mockup file:// so với màn thật ở đúng trạng thái đó)
- **Kết quả**: 516/516 thuộc tính khớp trên 7 khung A · B1 · C · D · E · F · F2. Đo: màu, cỡ chữ, toạ độ của nút / ô / bảng / badge / cảnh báo / popup, và số phần tử.
  - 7 chỗ lệch duy nhất là chính thanh chuyển khung của mockup (bị đếm thêm vào danh sách nút đáy).
- **Số đo chính** (giống nhau ở mockup và màn thật):

  | Khung | Số đo |
  |---|---|
  | Mọi khung | rail 58px · topbar 60px |
  | A | 8 dòng tbody (gồm 4 HĐNT) · 10 ô lọc · 14 cột |
  | B1 | lưới Thông tin 8 ô (2 hàng × 4) · bảng hàng 11 cột (trước 15) · ô Giá điều chỉnh khác niêm yết chữ cam đậm · cảnh báo vàng nền `#fffbeb` viền `#fde68a` chữ `#92400e` 12.5px |
  | C | 2 lỗi đỏ: "Bắt buộc phải nhập" ở Hạn đến ngày, "Vui lòng chọn mẫu hợp đồng" ở Mẫu in; tab Mẫu in đỏ |
  | D | nút đáy: Gia hạn (primary `#1abc9c`, cao 31px, bo 8px, 12px/600) · In · Quay lại |
  | F | nút đáy: Duyệt gia hạn · In · Từ chối (danger) · Quay lại |
  | E / F2 | popup V2BaseModal md, footer đúng thứ tự: chính → Hủy |
  | G | popup "Lịch sử hợp đồng: HĐNT_…" có dòng "Thay thế HĐNT cũ" |
- **Ở 1366×768**: thanh chuyển khung nằm ở x 70–852, nút đáy đầu tiên bắt đầu ở x 956 nên không đè nhau; không có cuộn ngang.

## Điểm UI tự chốt (chi tiết trong comment đầu file mockup)
1. **Danh sách**
   - Bộ lọc giữ: Công ty / Phòng ban / Bộ phận / Người tạo · Khách hàng · Trạng thái (chỉ các trạng thái HĐNT) · Bảng giá · Ngày ký · Ngày hiệu lực · **Hạn đến ngày** (khoảng ngày) · Ngày tạo · Người duyệt · Hàng hoá.
   - Cột: thêm "Bảng giá" và "Hạn đến ngày"; bỏ Ngày hết hiệu lực và 3 cột giá trị (HĐNT không phải doanh số).
   - "Loại giá" giữ chữ "Bảng giá" cho cùng tên với form.
   - **BE còn thiếu**: lọc `until_date_from` / `until_date_to`.
2. **Form — khối Thông tin**: 8 ô = Báo giá nguồn · Số HĐ · Bảng giá · Ngày ký · Ngày hiệu lực "(theo ngày ký)" · **Hạn đến ngày \*** · Nhóm ngành · Bảo hành.
   - Ẩn: điều kiện hiệu lực, ngày hết hạn, thời hạn thực hiện, mốc tính thời hạn.
3. **Form — các tab**: bỏ Khuyến mại, Giao hàng, Xuất hàng. Giữ Chi tiết · Thực hiện · Điều khoản thanh toán · Mẫu in · Đính kèm (· Phụ lục ở màn chi tiết).
   - Ẩn ô "Giảm giá" trên thanh tab.
4. **Bảng hàng**: Giá niêm yết (chỉ đọc) → **Giá điều chỉnh** (ô nhập) → Thành tiền = SL × giá điều chỉnh → VAT.
   - Dòng khác niêm yết hiện chữ cam đậm, kèm tooltip.
   - Icon ⓘ ở tiêu đề cột: "khác niêm yết ⇒ phải chuyển BGĐ duyệt".
   - Tổng hợp bỏ dòng "Doanh số vượt trội".
5. **Cảnh báo xung đột**: hộp V2BaseWarningList ở đầu form, hiện khi `principle_conflicts` có mã HĐNT.
   - BE chỉ trả mảng này khi HĐNT **chưa hiệu lực**, nên khung D (Có hiệu lực) không có cảnh báo. Brief đặt cảnh báo ở D, tôi đặt ở B1/C cho khớp BE.
6. **Tab Điều khoản thanh toán**: lưới 4 ô theo ERP thay cho bảng tiến độ thanh toán: Hạn mức tín dụng · Thời gian thanh toán \* (4 lựa chọn ERP) · Hạn thanh toán (ngày) \* · Được thanh toán chậm \* (0–5 lần), cộng ô "Nội dung điều khoản".
7. **Gửi duyệt thiếu**: BE trả lỗi 422 một lượt, các ô đỏ cùng lúc (theo skill form-validate). Khung C mở sẵn tab Mẫu in.
8. **Nút "Gia hạn"** (primary, ri-calendar-schedule-line) hiện theo cờ `is_can_extend`.
   - Popup Gia hạn: Hạn đến ngày mới \* · Lý do (không bắt buộc, vì BE để nullable) · Tệp đính kèm \* (bắt buộc khi HĐ chưa có tệp).
9. **Người duyệt gia hạn**: ghi chú V2BaseHighlightNote "Đề nghị gia hạn đến …" ở đầu màn.
   - Nút: [Duyệt gia hạn] primary · [Từ chối] danger, có tooltip "Từ chối gia hạn" (chữ đầy đủ là 4 từ, vượt luật tối đa 3 từ của button-convention).
   - Popup từ chối: lý do bắt buộc, câu lỗi đúng chữ BE "Vui lòng nhập lý do từ chối".
10. **Lịch sử**: dùng chung popup Lịch sử HĐ; dòng "Thay thế HĐNT cũ" màu #6B7280 kèm mã HĐNT bị đẩy.

## Câu hỏi nghiệp vụ còn mở
- **Q1.** Ô "Thưởng NVKD" ở Tổng hợp thanh toán có áp cho HĐNT không? Mockup đang giữ ô này.
- **Q2.** "Được thanh toán chậm" là SỐ LẦN (ERP cho chọn 0–5 lần), nhưng BE Task 5 lại che giá trị này như tiền (`maskPrices` gồm `payment_slow_limit`). Có nên bỏ che ở BE?
- **Ghi nhận cho Task 8**:
  - BE cần thêm tham số lọc theo Hạn đến ngày cho danh sách.
  - Nút "Tạo hợp đồng" ở màn danh sách HĐNT đang giữ nguyên chữ của màn HĐ bán.

## Lưu ý
- `wt-hop-dong-nguyen-tac/hrm-client` đang có 3 file sửa chưa commit: `QuotationTypeSelect.vue`, `quotations/_id/edit.vue`, `quotations/index.vue`. Đây không phải việc của tôi; có thể là phần cài Task 4 đang chạy song song.
- Mục "Hàng đầu gọn" của mockup báo giá NT đã báo riêng qua SendMessage và ghi vào `task-4-mockup-report.md`.
