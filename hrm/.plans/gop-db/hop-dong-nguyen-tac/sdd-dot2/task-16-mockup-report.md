# Task 16 Step 1 — Mockup PLBS HĐNT: báo cáo

Trạng thái: **XONG mockup, chờ user chốt**. Step 2 cài FE chưa làm.
- Không sửa source, không commit, không ghi DB.
- Không tạo bản ghi tạm: dựng dữ liệu trong bộ nhớ, nên không có gì phải xoá.
- Đã kiểm DB rehearsal sau khi làm: `hrm_contracts` vẫn chỉ có type 1 (3 dòng status 3, 1 dòng status 19), không có type 4/5.
- Máy chủ nhánh :3061 / :8061 không bị đụng (vẫn chạy).
- Server tĩnh tạm cổng 8771 đã tắt. File token (`token.txt`, `init-auth-3061.js`) đã xoá.

File: `HRM/.plans/gop-db/hop-dong-nguyen-tac/mockup-plbs-hdnt.html` (6,1 MB, 1 file). Thanh chuyển khung ở góc dưới trái, có 7 khung:

| Khung | Nội dung |
|---|---|
| A | Tab Phụ lục của HĐNT |
| B1 | Popup chọn BG NT |
| B2 | Form sau khi chọn BG |
| B3 | Điều khoản thanh toán chỉ đọc |
| C | Lỗi đồng thời |
| D | Chi tiết PLBS Chờ KH ký |
| E | Màn Duyệt có dải lý do BGĐ |

## Cách dựng
- **Màn khuôn**: chụp DOM + CSS thật của máy chủ nhánh.
  - Client `http://127.0.0.1:3061` (đã có FE HĐNT Đợt 1), API `:8061` (DB rehearsal, BE Đợt 2).
  - JWT namdangit mint bằng script PHP trong worktree, ghi thẳng ra file quyền 0600 để nạp vào localStorage. Không in token ra log.
  - Mọi POST/PUT/DELETE bị abort ngay trong trình duyệt.
- **Dữ liệu**: rehearsal không có HĐNT / PLBS và không được tạo bản ghi tạm. Vì vậy:
  - Lấy GET thật trên :8061 của HĐ 10503: chi tiết, support-accounting, legal-notes, system-logs, print-templates, quotations/553, quotation-prefill/553…
  - Đổi trong bộ nhớ (`gen_api.py`) thành 2 bản:
    - **HĐNT**: type 4, Có hiệu lực, `annexes[]` gồm PLBS1 Có hiệu lực + PLBS2 Đang tạo, `is_can_create_plbs = true`.
    - **PLBS2**: type 5, id giả 10599, root = parent = HĐNT, `until_date = null`, điều khoản chép từ HĐNT, mẫu "Phụ lục hợp đồng nguyên tắc".
  - Các GET này được trả qua `page.route` (thư mục `api/<kịch bản>`, đổi kịch bản bằng symlink).
  - Riêng B1/B2 là **luồng thật** của màn Lập: bấm "Chọn" → popup → chọn dòng → màn tự gọi prefill + báo giá.
- **Phần đổi bằng Vue của trang** (ghi đè computed `tabs`, đặt dữ liệu `form` / `lineRows` / `formError`):
  - Bỏ ô Hạn đến ngày và Ngày hiệu lực ở form; đổi chữ tiêu đề.
  - Khoá tab Điều khoản.
  - Thêm chip "Hợp đồng gốc" ở màn chi tiết.
  - Dải BGĐ ở màn Duyệt là render thật của màn, từ `is_bgd_required` + `bgd_reasons` trong response support-accounting.
- **Script**: `scratchpad/mockup-plbs/` (`gen_api.py`, `dump.py`, `plbs.js`, `hdnt.js`, `measure.js`, `build.py`, `head-comment.txt`).

## Số đo (Playwright 1600×900, mockup file:// so với màn thật ở đúng trạng thái đó)
- **Kết quả: 387/399 thuộc tính khớp** trên 6 khung A · B1 · B2 · C · D · E. 12 chỗ lệch gồm:
  - 6 chỗ là chính thanh chuyển khung (bị đếm thêm vào danh sách nút đáy).
  - 6 chỗ ở khung C lệch 1–5px chiều ngang: màn thật lúc đo không có thanh cuộn dọc (trang ngắn), mockup có.
- **Số đo chính** (mockup = màn thật):

  | Khung | Số đo |
  |---|---|
  | A | 2 dòng PLBS · badge màu BE (Có hiệu lực `#2563EB`, Đang tạo `#64748B`) · nút "Lập phụ lục bổ sung" primary · nút đáy Gia hạn · Thanh lý · In · Quay lại |
  | B1 | popup 2 dòng BG NT |
  | B2 | lưới 7 ô (6 ô + Diễn giải 2 cột) · bảng hàng 11 cột · Giá điều chỉnh khác niêm yết chữ cam |
  | C | 2 lỗi đỏ đồng thời (Báo giá nguồn + Mẫu phụ lục), tab Mẫu in đỏ |
  | D | nút đáy KH đã ký · In · Đóng phụ lục · Quay lại |
  | E | dải vàng "Phụ lục cần Ban giám đốc duyệt (1 lý do)… Có hàng điều chỉnh giá"; nút đáy Chuyển duyệt BGĐ · Từ chối · Quay lại (Duyệt bị ẩn đúng theo BE) |

## Điểm UI tự chốt (chi tiết trong comment đầu file)
1. **Tab Phụ lục của HĐNT** dùng nguyên `ContractAnnexTab`.
   - Chỉ có nút "Lập phụ lục bổ sung", không có "Lập phụ lục giảm".
   - Không có cột "Chứng từ cha".
   - Giữ cột "Giá trị phụ lục" (giá trị riêng của phụ lục, tham khảo).
2. **Popup chọn báo giá**: gợi ý ghi "cùng khách hàng và cùng bảng giá với hợp đồng nguyên tắc gốc".
3. **Form PLBS**: Báo giá nguồn · Hợp đồng gốc · Bảng giá (chỉ đọc) · Ngày ký / Nhóm ngành · Bảo hành · Diễn giải.
   - Bỏ "Hạn đến ngày" và "Ngày hiệu lực".
   - Bỏ tab "Thực hiện" (PLBS kế thừa HTHT của HĐNT), Khuyến mại, Giao hàng.
4. **Tab Điều khoản thanh toán**: hiện đủ các ô của HĐNT nhưng khoá (trạng thái disabled chuẩn V2Base), bỏ dấu \*.
   - Thêm dòng ghi chú "Theo hợp đồng nguyên tắc … — phụ lục bổ sung không đổi điều khoản thanh toán".
5. **Chi tiết PLBS**:
   - Tiêu đề "Phụ lục bổ sung HĐNT: … (trạng thái)".
   - Chip "Hợp đồng gốc" cùng khuôn ô Báo giá nguồn, liên kết về tab Phụ lục của HĐNT.
   - "Số phụ lục"; Diễn giải chiếm cả hàng.
   - Không có Hạn đến ngày / Gia hạn / Thanh lý / YCXH.
   - Nút "Đóng phụ lục" (đổi chữ từ "Đóng hợp đồng").
6. **Màn Duyệt**: dùng nguyên màn support-accounting, đổi chữ thành "phụ lục".

## Ghi chú cho Step 2 (FE Đợt 1 hiện đang xử lý sai type 5)
1. Tab Phụ lục đang bị ẩn với HĐNT — phải bật lại.
2. Màn Lập vẫn hiện "Hạn đến ngày \*", tab "Thực hiện \*", và Bảng giá trống trước khi chọn báo giá.
3. Màn chi tiết type 5 đang hiện như HĐNT: tiêu đề "Hợp đồng nguyên tắc:", ô "Số hợp đồng", ô "Hạn đến ngày", nút "Đóng hợp đồng", không có chip Hợp đồng gốc.
4. Popup chọn báo giá vẫn ghi "cùng dự án".
5. Tiêu đề màn Duyệt ghi "Duyệt hợp đồng:".
6. Dấu \* trên tab "Điều khoản thanh toán" vẫn còn: đây là dấu bắt buộc của tab, phải tắt theo loại (mockup chưa bỏ được).

## Câu hỏi nghiệp vụ còn mở
Không có. Các câu Đợt 2 user đã chốt ngày 04/12. Có 2 điểm hiển thị nhờ user xem khi duyệt mockup:
- Có giữ cột "Giá trị phụ lục" ở tab Phụ lục không?
- Bảng HTHT ở màn Duyệt đang là số mẫu của HĐ nguồn, chỉ minh hoạ bố cục.
