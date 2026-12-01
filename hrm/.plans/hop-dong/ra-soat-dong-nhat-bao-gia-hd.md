# Rà soát đồng nhất Báo giá dự án TKT ↔ Hợp đồng bán hàng (22/11/2026)

Nguồn: nhánh `gop_db-xuat-hang-cha-con` (api `112d00c82` · client `06379fe9b`, trùng origin = bản đang chạy cổng tester).
**22/11 sau merge `origin/gop_db`** (api `334c278da` · client `0a9da156c`, đã push): Báo giá chỉ nhận thêm 3 thay đổi —
`price_type_id` cho trống khi lưu nháp (#11509), ô lọc Loại báo giá có tooltip (#11835), placeholder tìm KH — không đổi điểm lệch nào dưới đây.

Cách kiểm: đọc code (3 agent đọc song song + phiên chính tự kiểm lại các mục ✅). Chưa chạy UI so sánh.

Ký hiệu: ✅ đã tự kiểm lại trong code · [CĐ] có comment/plan ghi cố ý · [LỆCH] chưa thấy lý do · [?] chưa chắc

Viết tắt: QE/QV = `hrm-client/pages/assign/quotations/_id/edit.vue` / `index.vue`;
CE/CV = `hrm-client/pages/assign/contracts/_id/edit.vue` / `index.vue`; CS = `hrm-api/Modules/Assign/Services/ContractService.php`;
QS = `hrm-api/Modules/Assign/Services/QuotationService.php`.

---

## A. Sai dữ liệu / sai nghiệp vụ (nên xử lý trước)

| # | Vấn đề | Báo giá | Hợp đồng | Ghi chú |
|---|---|---|---|---|
| A1 ✅ | **Lập HĐ từ báo giá BOM** | Hàng thật nằm ở `bom_list_products`; `qpp` chỉ là lớp giá (QS:3094 `resolveProductsAndPrices`) | `createFromQuotation` chép thẳng `qpp` (CS:306) ⇒ SL = 0, mất cha–con, mất nhóm. `selectableQuotations` không lọc BOM (ContractController:736) | DB local chưa có báo giá BOM trạng thái Trúng thầu ⇒ chưa xảy ra. **ĐÃ SỬA TỪ GỐC 22/11** bằng "Báo giá lưu tự chứa" Đợt 1 (`.plans/gop-db/bao-gia-luu-tu-chua/`): tester đã chuyển 11 BG; thử trên rehearsal BG #57 ⇒ HĐ 7 dòng SL 7, 6 con đúng cha (trước: SL 0). Lưu ý: cả 11 BG BOM bị guard DSTC chặn lập HĐ do hàng chưa gắn tính chất Đợt 2 (23/11): test `ContractFromBomQuotationTest` (HĐ từ báo giá BOM đúng SL, cha–con, nhóm). |
| A2 ✅ | **Địa chỉ giao hàng** | Ô riêng `delivery_address`, bắt buộc khi gửi duyệt (QE:305) | Tab Giao hàng hiện `customer_address` với nhãn "Địa chỉ giao hàng" (CE:679-686, CV:544); HĐ không có cột delivery_address | Quyết định D5 (design-phase11:33) dựa trên "báo giá không có cột giao hàng" — cột đã thêm 26/10 ⇒ D5 lỗi thời. **24/11 user chốt hướng 1**: thêm cột chữ trên HĐ, kế thừa BG, sửa được; chia doanh số theo địa bàn VẪN theo tỉnh KH (ERP dùng nơi giao hàng — `ContractSupportAccountingService:254`). **ĐÃ SỬA 24/11** (migration `2026_11_24_000001_add_delivery_address_to_hrm_contracts` đã chạy rehearsal; HĐ cũ đọc lùi về BG). Biến in DIA_CHI_GIAO_HANG cũng đã đổi sang địa chỉ giao hàng; BG không có ⇒ để trống (user chốt) |
| A3 ✅ | **Tiền tệ / ngoại tệ** — **24/11 user chốt: HĐ bán CHỈ lập từ báo giá VNĐ; báo giá ngoại tệ sẽ làm loại HĐ riêng** ⇒ không làm ngoại tệ trên HĐ, thay bằng chặn lập HĐ từ báo giá ngoại tệ (**ĐÃ SỬA 24/11**: BE chặn + lọc popup, FE ẩn nút ở danh sách + chi tiết báo giá). Lưu ý mã tiền DB là "VNĐ" (id 1), code báo giá so `!== 'VND'` | Cột + tổng theo `currencyCode` | CV gán cứng `currencyCode() { return 'VND' }` (CV:999); CE không có mã tiền; BE vẫn chép `currency_id`, `exchange_rate` (CS:197-198) | Báo giá ngoại tệ ⇒ HĐ hiện như VND |
| A4 ✅ | **Làm tròn** — 24/11: HĐ chỉ VNĐ ⇒ làm tròn 0 số lẻ đang đúng, không sửa | Theo `rounding_mode` (2 số lẻ / VND 0) | `formatMoney` luôn `Math.round` (CE:2046, CV:1402), ô nhập `precision=0`; BE `round(…,2)`; `rounding_mode` chép nhưng không dùng (CS:202) | VND thì trùng; khác khi ngoại tệ / 2 số lẻ |
| A5 ✅ | **Khuyến mại / quà tặng** | Có `QuotationPromotionSection`, bảng `quotation_promotions` | Không chép, HĐ không có khái niệm KM (grep 0) | Cần chốt nghiệp vụ: HĐ có kế thừa KM/quà không. **24/11 user chốt: HĐ kế thừa ĐẦY ĐỦ từ báo giá (gồm KM/quà)**; hỏi tiếp ⇒ **KM/quà ĐỂ SAU** (ERP: HĐ có bảng KM riêng `FirmContractCombo*` + luồng xuất hàng khuyến mại `canProductExportPromotion` — take/exported/exporting_qty) |
| A6 ✅ | **Giá vốn lộ ở API chi tiết HĐ** | `estimated_price` ẩn theo quyền "Xem giá vốn hàng hoá" | DetailContractResource:293 trả `estimated_price` không xét quyền giá vốn, chỉ che khi HĐ ẩn giá | Lỗ quyền; FE HĐ không hiện cột này nhưng API vẫn trả. **ĐÃ SỬA 24/11** (nhánh gop_db-hd-dong-nhat-bg, chưa commit) |
| A7 ✅ | **% GG dòng hàng HĐ thiếu `max:100`** | `max:100` | `line_adjustments.*.discount_percent` chỉ `min:0` (ContractStoreRequest:150, UpdateRequest:158); dịch vụ thì có max:100 | FE đã chặn 0–100, BE hở. **ĐÃ SỬA 24/11** |
| A8 ✅ | `unit_price_after_discount` không tính lại khi đổi GG trên HĐ — **ĐÃ KIỂM 24/11: LỖI THẬT — ĐÃ SỬA 24/11** (recomputeTotals() tính lại giá sau giảm dòng cha HH + DV theo công thức Báo giá; Lập HĐ re-freeze sau bước tính tổng; test ContractUnitPriceAfterDiscountTest 5/5; user chọn KHÔNG làm A10) | Tính lại mỗi lần lưu (QS:3518 recomputeUnitPriceAfterDiscount) | `setLineAdjustment` (CS:1888) + GG DV/vận chuyển/GG tổng chỉ ghi discount/allocated, KHÔNG ghi `unit_price_after_discount` | Tái hiện (tinker, transaction rollback, HĐ từ BG 551, GG mặt hàng): GG dòng 3.125.000 → 18.750.000 ⇒ `unit_price_after_discount` vẫn 59.375.000, `standard_price` vẫn 59.375.000 (đúng phải min(43.750.000; net 60.625.000)×G×H). Ảnh hưởng: DS tiêu chuẩn / nền hoa hồng (ContractSupportAccountingService:394), Theo dõi thực hiện HĐ (HrmContractSource DSTC + trước thuế), đơn giá sau giảm trên đề nghị xuất hàng (ProductExportRequestService:1233), trọng số tiến độ xuất (ContractExportProgressService:119). Dữ liệu: rehearsal 4 HĐ/28 dòng cha chưa dòng nào lệch (chưa ai sửa GG trên HĐ); prod chưa có HĐ ⇒ không cần vá dữ liệu |
| A9 ✅ | **Màn Sửa HĐ không khoá khi HĐ không còn sửa được** | Có cảnh báo + ẩn nút (QE:7, 1513-1517) | Nút Lưu nháp / Gửi duyệt luôn hiện (CE:891-907); BE chặn "Chỉ sửa được hợp đồng đang tạo" (CS:522) | Người dùng sửa xong mới bị báo lỗi. **ĐÃ SỬA 24/11** — mở màn Sửa HĐ không sửa được ⇒ toast lý do + chuyển về màn Chi tiết (theo HRM CLAUDE.md) |
| A10 | Báo giá BE thiếu kiểm mà HĐ đã có — **ĐÃ KIỂM 24/11 — user chọn GIỮ NGUYÊN (HĐ đã chặn ở Gửi duyệt)** | BE báo giá: KHÔNG kiểm gì (Request chỉ `min:0`). FE báo giá khi Trình duyệt: CÓ chặn GG mặt hàng > đơn giá, GG vận chuyển > chi phí (GG mặt hàng); KHÔNG chặn phân bổ GG tổng lệch tổng khai báo (chỉ hiện chữ đỏ "Chênh lệch" + nút Phân bổ lại, edit.vue:1278-1290) | HĐ chặn cả 3 ở BE (discountAllocationErrors CS:2645, applyDiscountEdits CS:2465, lineDiscountOverError) | Hệ quả: BG GG tổng phân bổ lệch vẫn duyệt được → lập HĐ thì HĐ bị chặn Gửi duyệt "Tổng phân bổ… chưa khớp" ⇒ Sale phải phân bổ lại trên HĐ. Dữ liệu rehearsal: 3 BG GG tổng, 0 lệch. BE thiếu kiểm chỉ lộ khi gọi API thẳng |
| A11 | Báo giá tổng (`is_summary`) cũng chọn được để lập HĐ | — | `selectableQuotations` không loại | **24/11 user: báo giá tổng TẠM GÁC — note lại làm sau** |
| A12 | Thông tin báo giá chép sang nhưng HĐ không hiện — **24/11 user chốt: KHÔNG cần hiện (chỉ thêm Bảo hành, xem A13)** | `validity_date`, `description`, `payment_terms` (chữ điều khoản), dự án TKT/giải pháp/hạng mục | Có trong DB HĐ (CS:192-212), không hiện trên form; chỉ có link "Báo giá nguồn" | [?] |
| A13 | Báo giá có, HĐ không có cột — **24/11 user chốt: chỉ cần hiện BẢO HÀNH (`warranty_time`) trên HĐ; thời gian giao đã có tab Giao hàng thay thế; các trường khác không cần**; bảo hành CHỈ ĐỌC theo báo giá nguồn, không migration — **ĐÃ SỬA 24/11** (ô cạnh Nhóm ngành ở Lập/Sửa/Xem) | `delivery_time`, `warranty_time`, `customer_demand_id`, `note`, `sales_note`, `shipping_import_price`, `galleries` dòng hàng | — | [?] cần chốt cái nào cần trên HĐ |

## B. Bảng hàng hoá / dịch vụ (hiển thị)

| # | Vấn đề | Báo giá | Hợp đồng |
|---|---|---|---|
| B1 | Thứ tự cột | SL → ĐVT (QE:594) | ĐVT → SL (CE:349) |
| B2 | Tên cột giá | "Giá bán (VND)" | "Đơn giá bán" |
| B3 | Thành tiền | 1 cột "Thành tiền bán" (= sau GG); QE đặt sau cột GG, QV đặt trước — **báo giá tự lệch** | "Thành tiền" (trước GG) + "TT sau GG" |
| B4 | Cột GG khi chỉ xem | GG (%) + GG (₫/đv) | Cùng cột đổi thành "Giảm giá" = tổng tiền GG ×SL (CE:357-362, CV:347) — 1 cột 2 nghĩa |
| B5 | Không có phương thức GG | Ẩn hết cột GG | Vẫn hiện 2 cột GG (`discountMethod = next \|\| 1`, CE:1690) |
| B6 | Cột GG khi GG tổng | Tooltip "Tham khảo — tự tính theo tỷ lệ" | Không tooltip; CV luôn ghi "GG (%)" |
| B7 | Cột "Đơn giá sau GG" | Có | Không |
| B8 | Nhóm hàng | Số La Mã I, I.1; tổng nhóm; thu gọn nhóm | Chỉ tên nhóm, không số, không tổng |
| B9 | Hàng không thuộc nhóm | Lên đầu (QE:2333) | Xuống cuối |
| B10 | STT | Đếm lại trong từng nhóm | Đếm liên tục; con 2.1.1 (comment ghi "như Báo giá" nhưng khác) |
| B11 | Dòng con | Tiền hiện "—" | Hiện đủ số (Thành tiền, Sau GG, VAT…) dù tổng chỉ cộng dòng cha |
| B12 | Ẩn con `show_children` (cha ERP) | Có | Không xét; HĐ có nút ▸/▾ riêng |
| B13 | Mã hàng | Link ERP + ⚠ cảnh báo đổi giá | Chữ thường |
| B14 | Tên hàng | Badge DV, ghi chú nội bộ, ảnh | Không |
| B15 | Phần B DV/CP | Dòng "Có/Không tính doanh thu", tỷ lệ giá vốn | Không |
| B16 — **24/11 user: NOTE LẠI, LÀM SAU** (đã giải thích: bảng tab Chi tiết HĐ màn Lập/Sửa, dòng "Tổng" = A+B không cộng khu C; tổng giá trị HĐ ở "Tổng hợp thanh toán" vẫn có IV Vận chuyển ⇒ không sai số, chỉ dễ hiểu nhầm. 4 hướng chờ chốt: 1 cộng C · 2 đổi nhãn/chuyển C xuống dưới · 3 bỏ khu C như BG · 4 giữ) | Vận chuyển | Dòng IV trong bảng tổng hợp | CE có khu "C — Chi phí vận chuyển" trong bảng; **CV không có khu C**; dòng "Tổng" không cộng khu C dù nằm ngay dưới |
| B17 | Tổng hợp theo VAT | `QuotationVatSummary` | Không |
| B18 | Định dạng % | QV "8.00%" | Không có dấu "%" (formatPercent) |
| B19 | GG % khi xem | Hiện số đã lưu | Hàng hoá tính lại từ số tiền, DV lấy số đã lưu — 2 cách |
| B20 | Câu lỗi GG vận chuyển | Báo < 0 hoặc > chi phí | Chỉ bắt > chi phí; ô % VC không validate |
| B21 | Khối GG tổng đơn hàng | Nút "Phân bổ tự động"/"Phân bổ lại"; ô phân bổ khoá khi tổng GG ≤ 0 | Thêm nút "Xóa phân bổ"; ô không khoá |
| B22 | Nhãn tổng hợp | "Hàng hoá", "Dịch vụ", "Chi phí vận chuyển", "Giảm giá" | "Hàng hóa", "Dịch vụ đi kèm", "Vận chuyển", "Giảm giá đơn hàng" (cả khi GG mặt hàng) |
| B23 | Nhỏ | "TỔNG" luôn hiện; "(n dòng)" phần B; khung cuộn 500px | "Tổng" chỉ khi có dòng; không đếm; không giới hạn cao |

[CĐ] không cần đồng nhất: bảng MISA 15 cột cố định, vượt trội, bảng chỉ đọc từ báo giá, bỏ cột giá nhập/TSLN (có màn lợi nhuận riêng), badge DV/CP, bảng "Tổng hợp thanh toán" kiểu HĐ, ẩn giá.

## C. Khung màn, danh sách, duyệt, in, lịch sử

| # | Vấn đề | Báo giá | Hợp đồng |
|---|---|---|---|
| C1 | Tiêu đề màn Sửa | "Làm giá: <mã> (trạng thái)" | "Sửa hợp đồng", không mã/trạng thái |
| C2 | Người lập | QV ghi tay 2 chỗ | `CreatorInfoLine` |
| C3 | Liên hệ khách | "Email khách hàng"; tách Người liên hệ / SĐT | "Email liên hệ"; gộp tên • SĐT |
| C4 | Địa chỉ khách (Bên B) | Có ô "Địa chỉ" | Khối Bên B không có địa chỉ (chỉ ở tab Giao hàng — xem A2) |
| C5 | Nhóm ngành | Ghi "(theo Dự án TKT)" | Không ghi nguồn |
| C6 | Thanh nút cố định | `.pricing-footer` / `.footer-bar` | `.contract-actionbar`; màn Duyệt HĐ dùng `V2Footer` ⇒ 3–4 kiểu |
| C7 | Quay lại | Báo giá Sửa luôn về danh sách | Lùi trang trước |
| C8 | Cỡ nút / icon | QV trộn cỡ thường + sm; Sửa `ri-pencil-line` (menu ⋮ `ri-edit-line`) | Toàn `sm`; `ri-edit-line`; Thanh lý 2 icon khác nhau |
| C9 | Chính tả | "Xoá"/"Xóa", "Huỷ"/"Hủy" lẫn lộn cả 2 bên |  |
| C10 | Sao chép / Xuất Excel trên màn xem | Có | Không |
| C11 | Hộp cảnh báo / đang tải | bootstrap alert; chữ "Đang tải..." | `note-callout`; spinner |
| C12 | Danh sách: số dòng | 20 | 10 |
| C13 | Danh sách: lọc | Có lọc Ngày tạo; nhãn "– Người lập"; không có Nhóm ngành | Không lọc ngày nào; "– Người tạo"; có Nhóm ngành |
| C14 | Danh sách: quyền menu | FE tự tính | Cờ BE `is_can_edit/delete` |
| C15 | Danh sách: nhãn In / xác nhận xoá | "In báo giá"; `msgBoxConfirm` | "In"; `BaseConfirmModal` (màn xem HĐ lại `msgBoxConfirm`) |
| C16 | Màn chờ duyệt | Có "Báo giá chờ duyệt" | Không có "HĐ chờ duyệt" [?] |
| C17 | Từ chối | Không trạng thái riêng, nút gửi lại vẫn "Gửi duyệt"; popup dùng `<button>` thô | "Không duyệt" + "Gửi duyệt lại"; V2BaseButton |
| C18 | Popup gửi duyệt | `b-modal`, có tổng + cấp duyệt, không ô ghi chú | `V2BaseModal`, có ghi chú, không số |
| C19 | Lịch sử | QV: khối SystemInfoSection cuối trang, không nút; QE không có | Tab "Lịch sử" + nút ở hàng tab, cả màn Sửa |
| C20 | Popup chung | Chủ yếu `b-modal` | Chủ yếu `V2BaseModal` |

[CĐ]: bố cục tab của HĐ, Bảng giá chỉ đọc, bộ 16 trạng thái + màn Duyệt riêng, Pháp chế/bảo lãnh/KH ký, Mẫu in A4, đính kèm API riêng.

## D. Lệch kỹ thuật (không thấy trên màn)

- Tên khoá API khác: `service_items`/`serviceItems`, `quotation_discounts`/`discounts`, `price_id`/`id`.
- Log lịch sử: nhãn khác ("GG (%)" vs "Giảm giá (%)", "Phân bổ GG" vs "Giảm giá phân bổ"…); `actor_id` HĐ suy từ `employee_info_id` [?].
- `price_type_name`: báo giá dùng hằng gán cứng (mặc định "Bán lẻ"), HĐ đọc bảng `price_types`.
- Validate khoản GG tổng: HĐ `required|exists`, báo giá `nullable`; HĐ không nhận `discount_input_mode`.
- `code` varchar(30) vs varchar(255).

---

## Rà lại 25/11/2026 (code `gop_db-xuat-hang-cha-con` api e68e8882a · client 9acfa0381, đọc code — chưa chạy UI)
Chi tiết từng mục + file:dòng: `ra-soat-B-2511.md`, `ra-soat-CD-2511.md` (cùng thư mục).
- Nhóm B: 21/22 còn đúng; B21 khác một phần (BG cũng đã có "Xóa phân bổ"); thêm N1–N5 (nhãn cột rút gọn, ô GG = 0 để trống, giá dòng con, kiểu badge DV/CP, khu C = B16).
- Nhóm C/D: 24/25 còn đúng; C13 khác (danh sách HĐ đã có lọc Ngày tạo).
- Theo CLAUDE.md: HĐ vi phạm C9 (Xoá/Huỷ), C15 (CV:1645, 1738 msgBoxConfirm), C20 (3 b-modal), cả 2 bên C6 (không V2Footer); BG vi phạm C6–C9, C13–C15, C17, C18, C20.
- Controller tự kiểm lại: B5 (CE:1780 `discountMethod = next || 1`), B9 (QE:2406 unshift vs CE pushGroups trước), C15 (grep msgBoxConfirm), C13.
- **25/11 user chốt câu 1: lệch không có quy tắc phân xử ⇒ HĐ THEO BÁO GIÁ** (chỉ sửa màn HĐ). Lệch có quy tắc CLAUDE.md ⇒ bên trái quy tắc sửa; phần sửa phía báo giá hỏi riêng.
- **25/11 câu 2 — chọn 1:** đưa sang HĐ: B7 cột Đơn giá sau GG · B8 số La Mã + tổng nhóm + thu gọn nhóm · B12 ẩn/hiện con hàng cha ERP · B13 CHỈ link ERP (không cảnh báo đổi giá) · B14 CHỈ badge DV · B17 tổng hợp VAT · B23 khung 500px + "(n dòng)". KHÔNG đưa: B15 (tính DT/tỷ lệ giá vốn), C10 (Sao chép/Xuất Excel màn xem), ghi chú nội bộ, ảnh.
- **25/11 câu 3 — chọn 2:** sửa TOÀN BỘ chỗ báo giá trái quy tắc trong đợt này: nhóm nhỏ C7 (Quay lại QE:1554), C8 (icon Sửa → `ri-edit-line`, khai size), C9 (Xóa/Hủy), C15 (QL:1298, QV:1693 → `$confirm`), C17 (`<button>` thô ở QuotationRejectModal) + nhóm lớn C6 (`V2Footer` cả BG lẫn HĐ), C13 (nhãn Người lập), C14 (cờ quyền BE cho menu danh sách BG), C18/C20 (~15 `b-modal` BG → `V2BaseModal`). Phải kiểm lại các luồng gửi duyệt / in / import / sao chép của BG. HĐ: sửa C9, C15 (CV:1645, 1738), C20 (3 `b-modal`).
- **25/11 câu 4 — chọn 1:** HĐ theo BG cả 8 mục: C1 tiêu đề "Sửa hợp đồng: <mã> (trạng thái)" · C3 tách "Người liên hệ"/"SĐT liên hệ", nhãn "Email khách hàng" · C4 thêm ô "Địa chỉ" Bên B (`customer_address`) · C5 "(theo Dự án TKT)" · C11 "Đang tải..." + `alert` · C12 danh sách 20 dòng · C15 nhãn "In hợp đồng" · C8 icon Thanh lý thống nhất `ri-file-shred-line`.
- **25/11 câu 5 — chọn 1:** làm màn "HĐ chờ duyệt" theo khuôn `/assign/quotations/pending-approval`: BE API `assign/contracts/pending-approval` (+ export) — đổi `ContractService::canActOnApprovalStep` (3 bước TP theo phòng quản lý / Pháp chế công ty đang chọn / BGĐ đúng `bgd_approver_id`) thành scope truy vấn; FE trang mới + gắn link mục menu "Danh sách HĐ chờ duyệt" (`sale-hub.js:357`). Không migration. Test 3 bước + ca không quyền.
- **25/11 câu 6 — chọn 1 (ngoại lệ câu 1: BG theo HĐ):** BG thêm nút "Lịch sử" ở góc phải hàng tab màn Xem + Sửa (popup `CatalogHistoryModal` như HĐ) và màn Xem chuyển khối `SystemInfoSection` cuối trang thành tab "Lịch sử" (khuôn HĐ user chốt 21/11).
- **25/11 câu 7 — chọn 1:** D1 giữ tên khoá · D2 nhãn lịch sử HĐ theo BG ("GG (%)", "Phân bổ GG"…), `actor_id` HĐ kiểm bằng dữ liệu, chỉ sửa nếu ra khác · D3 BG đọc bảng `price_types` (rehearsal 6 dòng khớp hằng) · D4 khi làm kiểm tới gốc việc HĐ mất `discount_input_mode` rồi báo user trước khi sửa · D5 giữ HĐ 255 (rehearsal có mã HĐ 38 ký tự).

### Phạm vi code đề xuất (25/11, chờ "làm")
- Đợt 1 — HĐ theo BG (chỉ hrm-client, màn HĐ): B7, B8, B12, B13 (link ERP), B14 (badge DV), B17, B23; C1, C3, C4, C5, C8 icon Thanh lý, C11, C12, C15 nhãn "In hợp đồng"; HĐ trái quy tắc C9, C15 (`$confirm`), C20 (3 `b-modal` → `V2BaseModal`).
- Đợt 2 — HĐ chờ duyệt + nhóm D (hrm-api + hrm-client): API/màn `assign/contracts/pending-approval` + export + link menu; D2, D3, D4 (khảo sát rồi hỏi).
- Đợt 3 — BG theo quy tắc + lịch sử (hrm-client, ít BE cho C14): C6 `V2Footer` cả BG + HĐ, C7, C8, C9, C13, C14, C15, C17, C18/C20 (~15 `b-modal`), C19 nút/tab Lịch sử trên BG.
- **25/11 câu 8 — chọn 1:** B12 được sửa thêm hrm-api (nhánh gop_db-dong-nhat-bg-hd, không migration): lập HĐ chép `show_children` từ BG, Sửa HĐ lưu, `DetailContractResource` trả ra, test. (Nút chỉ áp dòng cha có mã danh mục `erp_product_id` + có con ghép bộ — "Ẩn hàng con khi in/xuất".)
- **25/11 câu 9 — chọn 1:** B23 HĐ: dòng TỔNG ghim đáy khung 500px như BG (`tfoot th { position: sticky; bottom: 0 }` QE:7054); khối "Tổng hợp thanh toán" (+ ô Thưởng NVKD) đưa ra NGAY DƯỚI khung cuộn, canh phải.
- **Ngoài luồng (25/11, phát hiện khi làm HĐ chờ duyệt):** BG chờ duyệt bước BGĐ lọc theo `auth()->user()->info->company_id` = công ty GỐC (EmployeeInfo HRM không có accessor) ⇒ NV làm chéo công ty thấy sai tập BG chờ duyệt — `QuotationService:4515`. HĐ dùng đúng `CurrentCompany::id()`.
- **D4 (25/11 khảo sát):** HĐ lập từ BG KHÔNG mất `discount_input_mode` (chép qua getAttributes; rehearsal 4 percent→percent, 13 NULL→NULL). Sửa GG trên HĐ không cập nhật mode (giữ theo BG) — FE dùng mode thế nào chưa kiểm xong.
- **Ngoài luồng (25/11, ĐÃ ĐO Playwright):** bỏ 2 mã duyệt giá BOM (TP/BGĐ) thì mục "Báo giá chờ duyệt" VẪN hiện ở hub Bán hàng + hub Công việc và gõ URL `/assign/quotations/pending-approval` VẪN vào được trang (hở cả menu lẫn route; HĐ chờ duyệt mới làm thì ẩn + 404). Ghi chú cũ: ở hub `sale-hub.js:341` không khai `codes` inline (sidebar `sale.js:60` có map SALE_LINK_CODES) — implementer Task 4 báo hub hiện mục cho mọi người (route vẫn chặn). Cần đo bằng tài khoản không quyền trước khi kết luận.
- **Deploy TPE:** mục menu mới "HĐ chờ duyệt" (menu-sidebar.js) KHÔNG tự ẩn ở Cài đặt phân hệ — kiểm khi deploy.
- **25/11 câu 11 — user chốt: "cả báo giá và hợp đồng dùng lịch sử theo mẫu popup"** (thay câu 6): lịch sử CHỈ mở bằng nút "Lịch sử" ở hàng tab → popup, ở màn Xem + Sửa của cả BG và HĐ. BỎ tab "Lịch sử" ở màn Xem HĐ (CV ~:679) và BỎ khối `SystemInfoSection` cuối trang màn Xem BG (QV ~:1028). Cập nhật e2e HIS-1, D1/P19 đếm tab.
- **25/11 câu 12 — chọn 1:** BG thêm cờ `is_can_copy` do BE tính ĐÚNG theo gate `QuotationService::copy()` (YCBG: quyền xây dựng giá + cùng phòng YCBG theo implementation_type; tự lập: Sale phụ trách dự án hiện tại; không dự án: người lập). FE danh sách + chi tiết + tab BG của dự án đọc cờ, bỏ phần đoán trong `QuotationCopyMixin.canCopyQuotation`.
- **25/11 câu 13 — chọn 1:** menu ⋮ danh sách BG thêm Duyệt / BGĐ duyệt / Từ chối (mở màn chi tiết như màn chờ duyệt) + Xuất Excel (cùng chức năng màn chi tiết), theo cờ BE.
- **25/11 câu 14 — chọn 1:** cờ Duyệt TP / BGĐ duyệt / Từ chối của BG siết đúng điều kiện BE kiểm khi bấm (`ensureTpCanApprove` phòng quản lý, `ensureBgdCanApprove` công ty — giữ nguyên công ty gốc như BE hiện tại; lỗi công ty gốc là ngoài luồng riêng).
- **26/11 câu 15 — chọn 1:** KHÔNG có "Từ chối" ở menu ⋮ danh sách BG (theo skill list-page:244 / button-convention:216 — phủ quyết chỉ ở màn chi tiết). Danh sách có Duyệt / BGĐ duyệt (mở chi tiết) + Xuất Excel. Ngoại lệ hợp lệ với quy tắc list↔detail 7.2.
- **26/11 câu 16 — chọn 1:** màn "Báo giá chờ duyệt" menu ⋮ thêm In, Xuất Excel, Sao chép (cùng cờ + cùng chức năng danh sách BG).
- **26/11 câu 17 — chọn 1:** `is_can_copy` thêm vế "BG nằm trong phạm vi xem danh sách BG" (`scopedQuotationQuery`, cùng điều kiện API copy-preview/copy-draft), tính 1 lượt/trang, không N+1. Không nới quyền sao chép.
- **Ngoài luồng (26/11):** dòng BG TỔNG ở danh sách BG không có In/Xuất Excel/Sao chép trong menu ⋮ trong khi màn chi tiết BG tổng có (từ "Đã duyệt") — lệch có sẵn, thuộc feature BG tổng (A11).
- **26/11 câu 18 — chọn 1:** chữ nút BG theo skill button-convention, đồng loạt danh sách / chờ duyệt / màn Xem / popup: Sao chép → **Nhân bản** (popup "Xác nhận nhân bản"); "Sửa / Làm giá" → **Sửa** (tooltip); "Chốt báo giá (Trúng thầu)" → **Chốt báo giá** (tooltip "Trúng thầu"); "Duyệt & chuyển BGĐ" → **Chuyển duyệt BGĐ**.
- **26/11 câu 19 — chọn 1:** nút "Không duyệt" của HĐ (màn Xem CV + màn Duyệt support-accounting.vue) → "**Từ chối**" (skill button-convention:162). Tên trạng thái 13 "Không duyệt" (BE) giữ nguyên; V2Footer menu.reject_approve không sửa.
- **26/11 câu 20 — chọn 1:** rút gọn chữ nút HĐ (màn Xem CV + menu ⋮ danh sách HĐ + màn HĐ chờ duyệt nếu có), tooltip giữ câu đầy đủ: "KH đã ký" · "Bảo lãnh đã duyệt" · "Cập nhật mốc" · "Ý kiến cần sửa" · "YC hạch toán DV" / "YC hạch toán CP" / "YC hạch toán VC".
