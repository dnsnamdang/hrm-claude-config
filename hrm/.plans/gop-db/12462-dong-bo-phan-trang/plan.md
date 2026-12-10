# #12462 [ERP => HRM] Chỉnh size số dòng trên trang + đồng bộ phân trang

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12462 · Nhánh: develop (con của gop_db), repo hrm-client

## Yêu cầu
QA: chỉnh size ô "Số dòng/trang" ở toàn bộ danh sách + popup; đồng bộ UI phân trang (nhiều chỗ nút số trang khác nhau).
User chốt 05/12/2026: **dùng hết phân trang như màn Phiếu thu `/finance/bill-incomes`** (= phân trang của `V2BaseDataTable`),
sửa tất cả những màn đang chưa dùng phân trang đó.

## Đo thật trên dev-hrm (05/12/2026, getComputedStyle)
| | Mẫu: Phiếu thu (V2BaseDataTable) | Màn Tồn kho (V2BasePagination) / màn cũ |
|---|---|---|
| Nút số trang | vuông liền khối 33×34, chữ 12.8px, viền `#dee2e6`, `b-pagination` cỡ mặc định | tròn 22×23 (`pagination-rounded` + `size="sm"`), chữ 10.24px |
| Ô Số dòng/trang | `form-control-sm` 12px, cao 30, bo 8px, viền `#d1d5db`, cách nút 1rem | `custom-select-sm` 10.24px, cao 26, `margin: 2px 30px` |
| Chữ "Hiển thị…" | 12px `#6b7280` | 14px, nền xám `#f5f5f5` (`.paging`) |

## Tasks
- [x] Gốc CSS: `assets/scss/default.scss` + `assets/scss/custom-timesheet.scss` (layout import lồng cả 2) `.paging` → nền trong suốt, chữ 12px `#6b7280`, ô chọn cao 30px chữ 12px bo 8px viền `#d1d5db` (≈330 màn cũ dùng `.row.paging`)
- [x] Gốc CSS: `default.scss` thêm class toàn cục `.tp-small-text` (12px xám) + `tp-page-size` (cho `select.form-control-sm` và `b-form-select`)
- [x] Gốc CSS: `assets/scss/custom/components/_pagination.scss` `.pagination-rounded` → bỏ bo tròn (nút vuông liền khối như mẫu)
- [x] Gốc: `components/V2BasePagination.vue` (71 file dùng) → markup y khối phân trang V2BaseDataTable: bỏ `size="sm"`, bỏ `.row.paging`, select `form-control-sm tp-page-size`
- [x] 23 file tự chép markup phân trang V2BaseDataTable (ReportPagination, ReportListPagination, SaleByProductPagination, màn công nợ, tồn kho công ty…) → gắn `tp-page-size` vào ô Số dòng/trang (style DataTable là scoped nên trước đây ô ra 10.24px)
- [x] 4 file `size="sm"`: BulkPermissionEmployeeList, PopupStaff (bỏ style đè `.page-link` 12px), DocumentTable, ProductImportModal → cỡ mặc định; 2 file đầu thêm nhãn "Số dòng/trang:"
- [x] Verify: vue-template-compiler 30 file 0 lỗi template; node-sass `app.scss` + `custom-timesheet.scss` OK (CSS ra không còn bo 30px, có `.tp-page-size`)
- [x] Lượt 2 (user: "cả báo cáo, trong popup cũng thế"): rà phân trang tự dựng không dùng b-pagination → `ExportRequestSearchModal` (nút Trang trước/sau) đổi sang `V2BasePagination` (BE đã trả `meta.total`); `ProductPickerPanel` bỏ ép 13px cho `.page-link`/`.paging`/`.tp-small-text`, ô Số dòng/trang về 12px. Báo cáo: các `ReportPagination`/`ReportListPagination`/`SaleByProductPagination` đã xử lý ở lượt 1
- [x] Skill: `list-page` 3b-6 viết lại (mẫu Phiếu thu, bảng thông số, thứ tự dùng, danh sách CẤM, 3 lệnh tự kiểm, chỗ CSS gốc); `modal-popup` thêm mục checklist + dẫn chiếu ở mục bảng popup; `report-styles` thêm dòng "Kiểu thanh phân trang" (5b) + mục đo ở 6
- [x] Verify: 3 lệnh tự kiểm của skill chạy trên hrm-client → rỗng; template 2 file mới sửa biên dịch OK
- [ ] Mở trình duyệt kiểm (chưa làm): 1 màn cũ `.paging`, 1 popup V2BasePagination, màn Tồn kho, popup chọn nhân viên họp

## Ghi chú
- `ProductPickerPanel` vẫn ép chữ 13px cho phần còn lại của popup (chốt 22/10), chỉ loại trừ phân trang.
- Màn cũ vẫn giữ chữ "Tổng số bản ghi: N" và KHÔNG có nhãn "Số dòng/trang:" (chỉ đổi style, không đổi markup 330 file).
- Rule `::v-deep .pagination-page-size-select` / `.row.paging .page-link` ở vài màn (CommodityTable, ArrangeTable, QuotationProductSearchModal…) nay không còn khớp — vô hại.
- `assets/scss/default.css` (bản biên dịch cũ, cạnh default.scss) không sửa.

## Rà lại 05/12 (user hỏi "đã sửa ở tất cả phân hệ chưa") — CHƯA đủ
- [x] Check: 136 màn cũ tự chép khối `.paging` (nền `#f5f5f5`, chữ 14px, ô chọn `margin: 2px 30px; width: 70px`) vào `<style scoped>` → đè CSS chung, vẫn hiện kiểu cũ. Phân bố: pages/assign 18, human 24, payroll 28, timesheet 30, components/modals 36. Lệnh: `grep -rlE "^\s*\.paging" pages components --include=*.vue | xargs grep -l "background: #f5f5f5"`
- [x] Check: còn 3 file đè `.page-link` riêng (bonus-business-employee, bonus-contract-report — trùng cỡ mặc định; QuotationProductSearchModal — rule chết)
- [x] Check: bản dev local đã nạp CSS chung mới (`/_nuxt/app.js` có `tp-page-size`)
- [x] User "làm cả đi": xoá khối `.paging` chép lại ở 136 màn (script, chỉ xoá khối y hệt khối chung cũ — 3 biến thể đều trùng) → còn 0; kiểm cặp ngoặc style 217 file sửa: 0 lệch

### Checkpoint — 2026-12-05
Vừa hoàn thành: đồng bộ phân trang toàn hệ thống theo khuôn V2BaseDataTable (CSS gốc + V2BasePagination + 27 file)
Đang làm dở: —
Bước tiếp theo: user mở trình duyệt kiểm các màn ở task cuối
Blocked:

## Ngày 10/12/2026 (@junfoke)
- [x] 10/12/2026 — Fix QA #12588: popup dùng bảng / phân trang chung (~30 popup màn mới) chọn 100 dòng/trang thì bảng cuộn trong, dòng phân trang luôn dính đáy popup (client `281312c1a`). User báo dải hở lộ dòng bảng dưới thanh phân trang ⇒ do thân `V2BaseModal` đệm dưới 8px, thêm rule trong `default.scss` cho thanh dính sát mép. Kiểm popup "Chọn hợp đồng" BBBGNT 1.614 HĐ. Push `gop_db` client `737f94dee`. ~60 popup kiểu cũ (lương, nhân sự, đào tạo…) chưa áp.
