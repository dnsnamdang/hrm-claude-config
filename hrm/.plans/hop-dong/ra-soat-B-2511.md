# Rà soát lại mục B (bảng hàng hoá / dịch vụ) — 25/11/2026

Nguồn: `HRM/.plans/hop-dong/ra-soat-dong-nhat-bao-gia-hd.md` mục B. Code đọc: nhánh gop_db-xuat-hang-cha-con, worktree `wt-hop-dong-ban/hrm-client`. Kiểm bằng đọc template + computed, chưa chạy trình duyệt.
QE = quotations/_id/edit.vue, QV = quotations/_id/index.vue, CE = contracts/_id/edit.vue, CV = contracts/_id/index.vue (số dòng tính trong file).

Tổng: Còn đúng 21 · Đã khác (một phần) 1 (B21, B14 và B15 ghi chú kèm) · Đã hết lệch 0 · B16 bỏ qua (đã park).

| B# | Trạng thái | Báo giá hiện tại | HĐ hiện tại | Ghi chú |
|---|---|---|---|---|
| B1 | Còn đúng | QE:621-622 `SL` rồi `ĐVT`; QV:302-303 cùng thứ tự | CE:353-354 `ĐVT` rồi `SL`; CV:345-346 cùng | Cả 4 màn không đổi |
| B2 | Còn đúng | QE:625 `Giá bán ({{currencyCode}})`; QV:306 | CE:355, CV:347 `Đơn giá bán` | Giữ nguyên |
| B3 | Còn đúng | QE:640 `Thành tiền bán` đứng SAU cột GG (626-639); QV:307 đứng TRƯỚC GG (309-317) và ô hiển thị `lineSaleAfterDiscount` (QV:~357) | CE:356 `Thành tiền` (trước GG, `lineSaleTotal`) + CE:368 `TT sau GG`; CV:348 + CV:353 | Báo giá tự lệch giữa QE và QV vẫn còn. HĐ có thêm `Vượt trội/đv`, `TT sau điều chỉnh` (CE:357-358) là [CĐ] |
| B4 | Còn đúng | QV:309-310 `GG(%)` + `GG(₫)` (₫ trên đơn vị, `discount_amount`); QE:626-627 | CV:351-352 `GG (%)` + `Giảm giá` = `lineDiscountTotal` = discount_amount x SL (CV:1461-1464); CE:361-367 khi chỉ xem cũng `Giảm giá` (tổng), khi sửa `GG (₫/đv)` | Cột 2 nghĩa tuỳ chế độ sửa/xem vẫn còn |
| B5 | Còn đúng | QE:626-639 chỉ vẽ cột GG khi `discountMethod` là 1 hoặc 2; `discountMethod` mặc định null (QE:1892); QV:308-317 cũng vậy | CE:1780 `this.discountMethod = next \|\| 1`, CE:2605 `Number(...) \|\| 1`; template CE:360-367 và CV:351-352 vẽ cột GG vô điều kiện | Không phương thức ⇒ HĐ vẫn hiện 2 cột GG |
| B6 | Còn đúng | QE:631 / QV:315 `GG phân bổ tự động` có icon tooltip `Tham khảo — tự tính theo tỷ lệ giá trị` | CE:360 `GG phân bổ tự động` không tooltip; CV:351 luôn `GG (%)` dù GG tổng | Giữ nguyên |
| B7 | Còn đúng | QE:628, QV:311 `Đơn giá sau GG` (GG mặt hàng) | Không có cột này ở CE/CV (15 cột, CE:350-371) | Giữ nguyên |
| B8 | Còn đúng | QE:718-730 nút thu gọn nhóm, `romanLabel` (I, I.1; QE:2396,2402), tổng nhóm `Thành tiền / Sau VAT` (QE:728-730, computed groupTotals QE:2235); QV:1443-1447 tương tự | CE:391 / CV:~383 dòng nhóm chỉ `{{ row.name }}` thụt lề `_level*14px` (`buildLineRows` CE:2287); không số, không tổng, không thu gọn nhóm | Giữ nguyên |
| B9 | Còn đúng | QE:2406 và QV:1451 `result.unshift({name:'Không nhóm'...})` ⇒ hàng không nhóm lên ĐẦU | CE:2290-2292 `pushGroups(null,0)` rồi `pushProductRows(productsByGroup[null],0)` ⇒ hàng không nhóm xuống CUỐI | Số dòng QE cũ (2333) nay là 2406 |
| B10 | Còn đúng | QE:766 / QV:365 STT `pi + 1` trong từng nhóm; con `pi+1 . ci+1` (QE:958, QV:452), 1 cấp | CE:2229-2247 (và CV tương ứng) `stt` đếm liên tục toàn bảng, con `<STT cha>.<seq>` đệ quy (2.1.1) | Comment CE:2227 ghi "như màn Báo giá" nhưng hành vi khác (đếm xuyên nhóm + đệ quy) |
| B11 | Còn đúng | QE:~1018-1032 và QV:~488-495 dòng con: tiền (Thành tiền, GG, VAT, Sau VAT) hiện `—` | CE:~427-478 và CV:~410-420 dòng con dùng chung template dòng cha: hiện đủ Thành tiền, Vượt trội, TT sau GG, VAT. Tổng `paymentSummary` chỉ cộng dòng cha (CE:1320 `!r.parent_id`) | Giữ nguyên |
| B12 | Còn đúng | QE:812-816 nút `Ẩn con/Hiện con` ghi `show_children`; QE:4054-4055, QV:1850-1852 `visibleChildren` ẩn con của cha ERP | CE/CV không có `show_children` (grep rỗng); chỉ có caret ▸/▾ `goodsCollapsed` (CE:~397, CV:~388) | Giữ nguyên |
| B13 | Còn đúng | QE:768-785 link ERP `erpProductUrl` + icon cảnh báo `getPriceChangeDate`; QV:339-350 | CE:~408 / CV:~399 `{{ row.code }}` chữ thường, không link, không cảnh báo | Giữ nguyên |
| B14 | Còn đúng (HĐ phần B có đổi nhỏ) | QE:787-790 / QV:352-356 badge `DV` theo `product_type===2`, `InternalNoteLine`, ảnh (cột Ảnh khi `showQuotationExtraCols`) | CE:~412 tên hàng chỉ có tên + `hd-kids` + icon ghi chú `row.note` (tooltip). Không `product_type`/`internal_note`/ảnh (grep rỗng). MỚI: dòng DV/CP ở phần B có badge `DV`/`CP` (CE:501, CV:443) | Hàng hoá vẫn lệch; icon ghi chú là điểm mới nhưng là ghi chú công khai, không phải ghi chú nội bộ |
| B15 | Còn đúng (một phần) | QE:~1105-1132 / QV:529-540 badge `DV`/`CP` kèm dòng `Có tính doanh thu`/`Không tính doanh thu` và badge `Tỷ lệ giá vốn` | CE:501 / CV:443 chỉ badge `DV`/`CP` (`isCostItem`, theo `revenue_calculation`); không dòng "tính doanh thu", không tỷ lệ giá vốn (grep `rate_value` rỗng) | Badge DV/CP đã thêm sau 22/11, hai ý còn lại vẫn lệch (tỷ lệ giá vốn thuộc [CĐ]) |
| B17 | Còn đúng | `QuotationVatSummary` import ở QE và QV (components/quotation) | Không dùng ở CE/CV (grep) | Giữ nguyên |
| B18 | Còn đúng | QV: `{{ Number(x.vat_percent\|\|0).toFixed(2) }}%` (QV:~393, QV:~546); GG `{{ discount_percent }}%` (QV:~384) | `formatPercent` (CV:1452-1456, CE:2141) trả số nguyên hoặc `toFixed(2)`, không có dấu `%` | Giữ nguyên |
| B19 | Còn đúng | QV:~384 `parent.discount_percent` đã lưu; DV `svc.discount_percent` (QV:~567) | CV:1465-1474 hàng hoá GG mặt hàng tính lại = `discount_amount / quoted_price`, GG tổng = tổng GG / thành tiền; DV (CV:1499-1500) lấy `discount_percent` đã lưu khi GG mặt hàng. Cùng ở CE:2155-2192 | Hàng hoá tính lại, DV lấy số lưu — còn 2 cách |
| B20 | Còn đúng (câu chữ đã giống) | QE:1427 và `is-invalid` QE:1421: báo khi `<0` hoặc `>` chi phí; có ô % + ô tiền | CE:1242-1244 `shippingInvalid` = chỉ `> shipping.cost` (không bắt `<0`); ô % `shippingPct` (CE:1233-1240, input CE:563) không validate; thông báo CE:577 cùng chữ "GG vận chuyển không được lớn hơn chi phí" | Điều kiện lệch, câu chữ đã trùng |
| B21 | Đã khác (một phần) | QE khối GG tổng: `Phân bổ tự động` chỉ khi chưa phân bổ (QE:~1329), `Phân bổ lại` khi lệch (QE:~1336-1341). `Xóa phân bổ`/`Xóa giảm giá` nằm ở thanh công cụ (QE:~503-515, nhãn `clearDiscountLabel` QE:2606). Ô phân bổ `:disabled="totalQuotationDiscount <= 0"` (QE:918, 1183, 1429) | ContractOrderDiscountBlock.vue:87-95 `Phân bổ tự động` hiện mỗi khi `declared>0`, `Xóa phân bổ` khi `allocated>0` nằm TRONG khối; không có `Phân bổ lại`; ô phân bổ ở CE:455-460, 520, 569 không `disabled` | Ý "HĐ thêm nút Xóa phân bổ" hết đúng vì BG cũng có (khác chỗ đặt). Phần "Phân bổ lại" và "khoá ô khi GG ≤ 0" còn lệch |
| B22 | Còn đúng | QE:~1376 `Hàng hoá`, `Dịch vụ`, `Chi phí`, `Chi phí vận chuyển`, cột `Giảm giá` (QE:1367) | CE:1361-1364 / CV: `Hàng hóa`, `Dịch vụ đi kèm`, `Chi phí`, `Vận chuyển`; dòng `Giảm giá đơn hàng` hiện khi `paymentSummary.total.giam_gia` ≠ 0 kể cả GG mặt hàng (CE:~616, CV:~498) | Có thêm lệch chính tả "hoá/hóa" |
| B23 | Còn đúng | QE:1213-1214 `TỔNG` luôn hiện (tfoot không điều kiện); QE:1083 `({{serviceItems.length}} dòng)`; QE:589 `V2BaseTableScroll :max-height="'500px'"`; QV:2191 `max-height: 500px` | CE:~598 và CV: `<tfoot v-if="lineRows.length \|\| serviceItems.length">` + chữ `Tổng`; không `(n dòng)`; `V2BaseTableScroll` không `max-height` | Giữ nguyên |

[CĐ] không đổi, không đưa vào so sánh.

## Điểm lệch MỚI chưa có trong danh sách (N1-N5)

- N1. Nhãn cột rút gọn khác nhau: BG `GG(%)`, `VAT(%)` (không cách) và `Thành tiền sau VAT` (QE:626,642,651) so với HĐ `GG (%)`, `VAT (%)`, `TT sau VAT`, `TT sau GG`, `TT sau điều chỉnh` (CE:360,369,371,368,358). BG có icon tooltip ở `VAT(%)` (QE:642-649), HĐ không.
- N2. Ô GG bằng 0: BG hiện số `0`/`0%` (QV:~384-386, svc `{{ discount_percent }}%`), HĐ để trống `''` khi tổng GG bằng 0 (CE:473, CV:416, CE:~518).
- N3. Giá bán của dòng con: BG (QV:~482-484) hiện `—` khi cha là hàng ERP (`isErpProduct(parent)`) và chỉ hiện giá khi cha tự tạo; HĐ luôn hiện `quoted_price` của con.
- N4. Badge DV/CP khác kiểu: BG badge bootstrap có icon (`badge-warning`/`badge-info`, QV:529-530), HĐ `V2BaseBadge` màu `#D97706`/`#0EA5E9` không icon (CE:501).
- N5. Khu `C — Chi phí vận chuyển` nằm trong bảng ở CE (CE:~540-590) nhưng không có ở CV (grep không thấy `ri-truck-line` ở bảng CV) và không có ở BG; đây chính là nội dung B16 đã park, ghi lại để khỏi sót khi mở lại B16. Chưa kiểm xong phía CV (chỉ đối chiếu grep template, chưa chạy màn).

Ghi chú phương pháp: số dòng có dấu `~` là ước lượng từ đoạn đọc (không phải grep trực tiếp). Mọi kết luận đều đọc từ template và computed tương ứng, chưa mở trình duyệt.
