# Task 4 Step 1 — Mockup báo giá NT: báo cáo

Trạng thái: **XONG mockup, chờ user chốt** (Step 2 cài FE chưa làm). Không sửa file nào ở hrm-client / hrm-api, không commit.

File: `HRM/.plans/gop-db/hop-dong-nguyen-tac/mockup-bao-gia-nt.html` (6,0 MB, 1 file, font + ảnh nhúng base64).
Có 5 nút chuyển khung ở giữa topbar, hoặc mở thẳng bằng `#A` `#B` `#C` `#D1` `#D2`:
- A: danh sách, ô lọc "Loại báo giá" đang mở có 3 lựa chọn, 2 dòng có nhãn "Báo giá NT".
- B: tạo mới, nút gạt chọn loại NT, các khối không dùng đã ẩn, đơn giá chỉ đọc.
- C: tạo mới, 3 lỗi đỏ hiện cùng lúc. Ô Khách hàng báo "Bạn không phải NV phụ trách đại lý của khách hàng này.", thêm 2 lỗi ở Nhóm ngành và Địa chỉ giao hàng.
- D1: màn Sửa, nhãn "Báo giá NT" đặt cạnh mã.
- D2: màn Chi tiết, có ô "Loại báo giá: Báo giá nguyên tắc".

## Cách dựng (theo memory hrm-demo-html-dung-style-v2)
- App thật: `http://127.0.0.1:3000` (chạy từ `wt-tao-nhu-cau-doc-lap`), tài khoản namdangit, phiên lấy từ `e2e/.auth/user.json`.
  Token được nạp qua `addInitScript({path})` để không lộ ra log. File tạm chứa token đã xoá ngay sau khi dùng.
- **Chỉ đọc**: mọi request ghi (POST/PUT/DELETE) tới API đều bị chặn ngay trong trình duyệt. Dữ liệu được sửa ở bước nhận về (page.route),
  không có gì ghi xuống DB:
  - BG 541: bỏ dự án, `is_principle=1`, `discount_method=null`, cắt còn 6 hàng (ERP).
  - Thêm cờ `is_can_edit` để màn mở được ở chế độ sửa.
  - Danh sách: API danh sách trên DB local đang lỗi 400 (`Unknown column 'type'` ở `hrm_contracts`, DB local thiếu cột Phase 40). Vì vậy dữ liệu dòng
    được dựng từ API chi tiết của 8 báo giá thật (541, 540, 537, 512, 509, 507, 502, 501); 541 và 512 gắn cờ NT.
- Trạng thái màn được đổi bằng chính Vue, rồi mới chỉnh DOM:
  - Ghi đè `productTabs` (bỏ tab CTKM), `needsCustomerPicker`, `isCreateMode`.
  - Đặt `showQuotationExtraCols=false` và `formError` (lỗi BE giả lập).
  - Mount **component thật** `V2BaseSegmented` và `V2BaseBadge` qua webpack require của app.
  - Sau đó mới chỉnh DOM: bỏ các ô không dùng, đổi số thứ tự dòng tổng hợp.
- Chụp lại:
  - `outerHTML` của #__nuxt, đã setAttribute value/checked/selected trước khi chụp.
  - CKEditor (Điều khoản báo giá): nội dung iframe được chép vào `srcdoc`.
  - Dropdown select2 đang mở.
  - CSS: toàn bộ `<style>` (ownerNode.textContent) của 3 màn, giữ đúng thứ tự `document.styleSheets`, gộp bản trùng, bỏ sourcemap.
  - Font: remixicon CDN 4.3/4.2 và CSS CKEditor nhúng base64; ảnh icon CKEditor gom thành biến CSS cho đỡ nặng.
  - Font Roboto (Google, gồm latin, latin-ext, vietnamese), FA, mdi, feather, boxicons: nhúng woff2.
- Script ở scratchpad `mockup-bgnt/`: `helpers.js`, `transforms.js`, `measure.js`, `compare.js`, `build.py`, `head-comment.txt`.

## Kiểm bằng Playwright, đo DOM (http.server tạm cổng 8771, đã tắt)
So `getComputedStyle` + toạ độ của mockup với màn thật đã đưa về đúng trạng thái đó (dùng cùng transforms), viewport 1600×900, đủ 5 khung:
**399/399 thuộc tính khớp, 0 lệch.** Lượt đầu lệch 68 (chưa có Roboto, lệch 2–10px) rồi 9 (thiếu iframe CKEditor ⇒ trang cao hơn 29px).
Cả hai đã sửa trước khi chốt số trên.

Số đo chính (mockup = màn thật):
- Rail 58px (`data-sidebar-size=condensed`) · topbar 60px · chữ bảng 12px.
- Badge "Báo giá NT":
  - Màu: nền `rgba(37,99,235,.1)`, chữ `rgb(37,99,235)`, viền `rgba(37,99,235,.2)`.
  - Chữ 11px/600, bo 999px, kích thước 72×27 (danh sách) và 72×25 (màn Sửa).
  - Cùng công thức với badge "Tự nhập" `rgba(124,58,237,.1)`.
- Nút: Gửi duyệt `#1abc9c` cao 31px bo 8px 12px/600 · Lưu nháp nền trắng, viền `#cbd5e1` · Tạo báo giá `#1abc9c` cao 32px · Tìm kiếm `#1abc9c` cao 30px.
- Nút gạt V2BaseSegmented: cao 34px, nền `rgba(118,118,128,.12)`, bo 9px, rộng 301px. Viên chọn rộng 160px nằm ở "Báo giá nguyên tắc" (translateX 139px), chữ 13px/600.
- Ô giá bán khoá: nền `#f1f5f9`, chữ `#475569`, cao 32px · nhãn ô lưới 12.5px/600 `#374151` nền `#f9fafb` · lỗi dưới ô `rgb(255,0,0)` 11.5px.
- Số phần tử:

  | Khung | Số ô lưới | Dòng tbody | Badge | Lỗi | Nút gạt |
  |---|---|---|---|---|---|
  | A | — | 8 | 16 | — | — |
  | B | 15 | 13 | — | 0 | 1 |
  | C | 15 | — | — | 3 | — |
  | D1 | 15 | — | 1 | — | — |
  | D2 | 19 (18 + Ghi chú full) | 15 | — | — | — |

  - Tab B/C/D: Chi tiết · Tổng hợp theo VAT · Files (không còn CTKM).
  - Lựa chọn của ô lọc A: Báo giá thường · Báo giá tổng · Báo giá nguyên tắc.
- Ở 1366px: thanh chuyển khung nằm ở x 535–921, không đè tiêu đề (tiêu đề dài nhất kết thúc ở x 419), không có thanh cuộn ngang.

## Điểm UI tự chốt (đã ghi trong comment đầu file mockup)
1. **Ô lọc Loại**: không thêm ô lọc mới mà thêm lựa chọn "Báo giá nguyên tắc" vào ô "Loại báo giá" đang có
   (`QuotationTypeSelect`, `QUOTATION_TYPE_OPTIONS`).
   - Chọn NT thì gửi `is_principle=1`. Chọn "Báo giá thường" thì gửi kèm `is_principle=0`.
   - BE Task 3 đã nhận tham số này, nhưng cách lọc `quotation_type=normal` hiện chỉ loại báo giá tổng.
     FE phải gửi thêm `is_principle=0` thì "Báo giá thường" mới loại được NT.
2. **Nhãn trên dòng**: dùng lại cột "Loại báo giá" đang có.
   - Thứ tự ưu tiên: Báo giá tổng → **"Báo giá NT" #2563EB** → Từ BOM / Tự nhập.
   - BE cần trả `type_name` / `type_color` theo thứ tự đó, hoặc FE tự rẽ theo `is_principle`.
3. **Chọn loại lúc tạo**: nút gạt đặt ở ô đầu lưới, thay chỗ ô Mã (báo giá mới chưa có mã). Lưới còn 15 ô, đủ 5 hàng.
4. **Các phần ẩn khi là NT**:
   - Ô Báo giá mẫu, BOM mẫu, Dự án, Chọn báo giá đã có, BOM tổng hợp, Giai đoạn.
   - Nhóm GG và nhóm Làm tròn trên thanh công cụ. Giữ VAT đồng loạt.
   - Tab CTKM và dòng "III Chi phí" ở Tổng hợp (đánh số lại).
   - Đổi tên nhóm B thành "Dịch vụ đi kèm", câu trống thành "Chưa có dịch vụ".
   - Cột GG, khối GG tổng và GG vận chuyển tự ẩn khi `discount_method=null`.
5. **Đơn giá**: giữ ô khoá sẵn có của hàng ERP, thêm icon Info ở đầu cột "Giá bán (VNĐ)" giải thích đây là giá niêm yết.
6. Popup Thêm mới hàng ẩn tab "Thêm mới thủ công" khi là NT. Mockup không vẽ phần này, chỉ ghi chú.
7. Loại tiền tệ khoá ở VNĐ. Dòng gợi ý dưới ô Khách hàng đổi theo NT.
8. **Lỗi**: BE trả 422 đủ key trong một lượt, các ô cùng đỏ một lúc, dùng `.text-small-error` có sẵn.
9. **Loại chỉ đọc ở Sửa và Chi tiết** hiện 2 kiểu khác nhau. Lý do là giữ lưới không có ô lẻ (memory form-modal-bo-cuc-hang-day-du):
   - Sửa: badge cạnh mã. Lưới 15 ô, thêm 1 ô sẽ lẻ.
   - Chi tiết: ô "Loại báo giá" thay chỗ ô Dự án (lưới 18 ô).
10. Nút footer giữ đúng button-convention. Cấp duyệt C1/C2/C3 giữ nguyên.

## Câu hỏi nghiệp vụ còn mở
Không có (các điểm trên đều thuần UI). Có 1 điểm nhỏ để user xem khi duyệt mockup: ở mục 9, Sửa và Chi tiết hiện loại theo 2 kiểu khác nhau.

## Lưu ý
- Ở lượt đầu (trước khi gỡ chặn), lúc nạp `user.json` cũ, công cụ Playwright có in nguyên token cũ ra log phiên. Token đó lúc ấy đã bị API từ chối (401).
- `wt-tao-nhu-cau-doc-lap/hrm-client` đang có file sửa dở của session khác. Mockup chỉ đọc màn từ đó, không đụng vào.

## Sửa 03/12 — hàng đầu lưới Thông tin chung gọn hơn (góp ý user)
- Nguyên nhân hàng cao: ô Khách hàng (khuôn màn thật `edit.vue:170-190`) gồm tên KH 2 dòng + nút "Đổi khách hàng" (cụm 75px @1366 / 58px @1920)
  + dòng gợi ý 2 dòng (34px / 17px) ⇒ cả hàng (Loại · Khách hàng · Nhóm ngành) cao 128px @1366 / 93px @1920; khung C thêm lỗi đỏ ⇒ 159 / 110px.
  Màn thật `/assign/quotations/create` cũng cao như vậy ở ô này (nút 32px + gợi ý 17–34px); hàng ô nhập chuẩn = 45px.
- Sửa: ô KH = `V2BasePickerInput` 1 dòng (skill select-and-input-state; bấm ô mở popup chọn KH, × bỏ chọn, tên dài cắt "…" + tooltip);
  câu "chỉ chọn khách hàng mà bạn là NV phụ trách đại lý" chuyển vào icon ⓘ `V2BaseFieldHint` cạnh nhãn. Không đổi style dùng chung.
- Đo lại (Playwright, mockup file://):

  | Khung | Hàng đầu @1366 trước → sau | @1920 trước → sau |
  |---|---|---|
  | B Tạo mới | 128 → **47** | 93 → **47** |
  | C Lỗi | 159 → 76 (lỗi xuống 2 dòng) | 110 → 62 |
  | D1 Sửa | 48 → 48 (tên KH dài 2 dòng) | 45 → 45 |
  | D2 Chi tiết | 31 → 31 | 31 → 31 |

  47 = 45 + 2px do nút gạt `V2BaseSegmented` md cao 34px (chuẩn component, ô nhập 32px) — giữ nguyên component.
- Cần user chốt khi cài: áp ô `V2BasePickerInput` cho ô KH của mọi báo giá không dự án (cả báo giá thường) hay chỉ báo giá NT.
