# Plan — Báo cáo Thẻ kho (Sổ kho, mẫu S12-DN)

> Người phụ trách: @khoipv · Bắt đầu: 30/11/2026
> Nguồn: demo `c:\Users\Admin\Desktop\demo nhập kho\bc_the_kho.html`
> Design: [design.md](design.md) · Spec: [docs/superpowers/specs/2026-11-30-bao-cao-the-kho-design.md](../../docs/superpowers/specs/2026-11-30-bao-cao-the-kho-design.md)

## Giả định tự chốt (user dặn không hỏi thêm — cần user xác nhận khi test)

- **G1 Phân quyền**: giống Báo cáo tồn kho — `StockReportService::ensureCanView()` (quyền "Xem báo cáo tồn kho", công tắc `warehouse.stock_report_open_permission` đang mở). KHÔNG phân cấp, không thêm quyền mới.
- **G2 Loại chứng từ**: đợt này chỉ PNK loại Nhập mua (`warehouse_receipts.type = 1`) + PXK loại Xuất bán (`warehouse_exports.type = 1`). Tồn đầu kỳ cũng chỉ cộng 2 loại này (sổ hiện chỉ có 2 loại).
- **G3 Bộ lọc**: Hàng hóa + Kho + Kỳ (date-range), đều bắt buộc; Kho chỉ liệt kê kho có thẻ của mã, tự chọn kho đầu tiên. Không áp luật "bộ lọc đủ mọi cột" (lọc bớt dòng làm sai số dư chạy).
- **G4 Chế độ xem** (Theo thời gian / Theo lô-date) đặt ở toolbar bảng, có ⓘ.
- **G5** Không phân trang (thẻ kho phải liền mạch); giới hạn 5.000 dòng/kỳ, vượt → 422 "thu hẹp kỳ".
- **G6** Nhãn "Người tạo" ở popup; khối ký tên bản in S12-DN giữ chữ "Người lập" theo mẫu kế toán.
- **G7** Lưu cấu hình cột: thêm cột `warehouse_stock_card` vào `column_customizations` (migration `2026_11_30_000001_…`, đã chạy local) + cast ở `ColumnCustomization`. Giữ bộ lọc khi mở chứng từ gốc rồi quay lại (`pathsToKeep` gồm `/warehouse/receipts`, `/warehouse/exports`).
- **G8** Tồn đầu kỳ = cộng dồn nhập − xuất (2 loại chứng từ trên) trước "Từ ngày" — sổ chưa có dòng tồn ban đầu riêng; khi thêm loại chứng từ khác (tồn đầu, điều chuyển, kiểm kê…) phải bổ sung vào `StockCardService::ledger()`.

## Phase 1 — BE (`Modules/Warehouse`)

- [x] 1.1 `StockCardService`: products (tìm mã có thẻ), warehouses (kho có thẻ của mã), card (tồn đầu kỳ + tồn đầu theo lô + dòng trong kỳ gom theo chứng từ × lô × HSD × giữ KH, diễn giải, tên KH giữ, seri), doc (popup xem nhanh)
- [x] 1.2 `StockCardController` + routes `warehouse/stock-card`, `/products`, `/warehouses`, `/doc`
- [x] 1.3 Test script rollback (dựng PNK/PXK giả trong transaction, kiểm tồn đầu / dòng / seri / 422)

## Phase 2 — FE (`pages/warehouse/reports/stock-card/`)

- [x] 2.1 `stockCard.js`: dựng model bảng (3 dòng tổng + theo thời gian / theo lô), nhãn, text seri/mục đích — test node
- [x] 2.2 `index.vue`: V2 — header + ⓘ, SmartFilterPanel (Hàng hóa remote, Kho, Kỳ), V2BaseDataTable (dòng đặc biệt qua row-expand), chế độ xem, seri thu gọn, cấu hình cột, giữ bộ lọc
- [x] 2.3 `StockCardDocModal.vue`: popup xem nhanh chứng từ + nút Mở chứng từ gốc
- [x] 2.4 `printStockCard.js`: popup chọn mẫu in → bản in A4 ngang S12-DN (thời gian / lô)
- [x] 2.5 `exportStockCard.js`: Excel 12 cột
- [x] 2.6 Menu Kho → Báo cáo → Thẻ kho
- [x] 2.7 Tự kiểm: compile, grep checklist skill (text-muted, '—', font-weight-bold, hex màu bảng, Người lập)

## Phase 3 — E2E Playwright (`e2e/`)

Dữ liệu thật (chỉ đọc): A = mã 20 × kho 24 (có lô, không HSD, đủ PNK + PXK, giữ KH, seri) · B = mã 2668 × kho 1 (không lô) · C = mã 45 (2 kho 24 / 25, lô có HSD, Tồn chung). Ca biên dùng `page.route` giả lập API. Cấu hình cột giả lập POST để không ghi DB.

- [x] 3.1 `e2e/pages/StockCardPage.js` (POM: chọn hàng / kho / kỳ, đọc dòng bảng, mock API)
- [x] 3.2 `e2e/tests/warehouse/the-kho.spec.js` — dữ liệu thật: menu, trạng thái đầu, panel 1 hàng 32px, 3 dòng tổng + số dư chạy khớp API, đổi kỳ (tồn đầu kỳ ≠ 0), đổi kho, chế độ Theo lô, mã không lô, popup chứng từ PNK / PXK → Mở chứng từ gốc → quay lại giữ bộ lọc, F5 giữ kho đã chọn, Xuất Excel (đọc file), In 2 mẫu (đọc cửa sổ in), cấu hình cột (dòng tổng thẳng cột), Làm mới, xoá ô Hàng hóa, ⓘ
- [x] 3.3 Ca biên (mock): seri > 3 (+n seri / thu gọn), tồn đầu theo lô + lô không số + số lẻ, kỳ sai (không gọi API), 422 toast, 403 không toast, mã không có kho, chống race khi đổi kho nhanh, popup chứng từ 403, bản in escape HTML
- [ ] 3.4 Chạy `e2e\pw.cmd test tests/warehouse/the-kho.spec.js`, sửa lỗi test / bug màn, ghi kết quả
  - Lượt 1–3 chỉ ra lỗi CODE TEST, chưa thấy bug màn: hằng `URL` trong POM che class `URL` (→ `PAGE_URL`); `<tr>` chính của dòng tổng/lô có `d-none` vẫn chứa nút rỗng → `transRows` lọc `:not(.d-none)`; nút In có ký tự icon → regex; serial → `mode: 'default'`
  - Lượt 3: 19/23 — sửa test 5 (nhiều lô chung HSD 25/05/2028), 10 (bỏ bảng ký tên `.p-sign` khi đọc bản in), 15 (dòng nhập thứ 2 cần `doc_id` riêng), 8 (xem dưới)
  - Test 8: `filterStateMixin` dùng chung chỉ lưu bộ lọc lúc RỜI route (hạn 10 phút) → F5 khôi phục bản đã lưu lúc rời màn, chưa rời lần nào thì F5 về trạng thái đầu. Tách test 8 (đổi kho 2 → Mở chứng từ gốc → Quay lại vẫn kho 2 → F5 vẫn kho 2) + 8b (F5 khi chưa rời màn → trạng thái đầu)
  - Lượt 4–5 (chạy riêng 5, 8, 8b, 10, 15): đạt hết. Lượt 6 (cả file 24 test): 23 test đầu không lỗi, hệ thống dừng lượt chạy vì thiếu RAM khi đang ở test 22 (test này đã đạt ở lượt 3, không sửa)
- [ ] 3.5 ❓ Chờ user: ô Kho trống khi chưa chọn hàng (đúng thiết kế G3). Đề xuất (1) khoá ô Kho + gợi ý "Chọn hàng hóa trước" qua slot `#field-warehouse_id` ở màn; (2) liệt kê mọi kho (sửa BE `warehouses()`). Chưa sửa

## Phase 4 — Chỉnh UI theo phản hồi user (30/11/2026)

- [x] 4.1 Bỏ đoạn chú thích `.sc-note` dưới bảng ("Mỗi dòng là 1 chứng từ nhập / xuất…") + CSS + test E2E liên quan
- [x] 4.2 Tiêu đề "Bộ lọc danh sách" sát nhãn floating "Hàng hóa" (panel gọn: head margin 8px, nhãn nhô ~6px) → nới riêng ở màn (class `sc-filter`), KHÔNG sửa `V2BaseSmartFilterPanel` dùng chung khi chưa hỏi
- [x] 4.3 Toolbar bảng (Screenshot_15): ô "Chế độ xem" cao 30px lệch nút 32px, radio lệch xuống 9px so với nhãn → đổi thành nút gạt 2 lựa chọn (segmented) cao 32px, giữ input radio ẩn `name="stock-card-view"` để E2E/a11y không đổi
- [x] 4.4 (Screenshot_16) Đưa 3 nút Xuất Excel / In / Cấu hình cột lên góc phải dòng tiêu đề "Bộ lọc danh sách" (slot `#header-actions` của panel); "Chế độ xem" ở lại toolbar bảng
- [x] 4.5 Ô Hàng hóa đổi sang POPUP chọn hàng (danh mục hàng sẽ rất lớn)
  - [x] BE `StockCardService::products()`: có `page` → phân trang (`per_page` mặc định 20, trần 100), trả `{ items, total, page, per_page }`; không có `page` → mảng như cũ (lọc `id`). Vẫn chỉ liệt kê mã có thẻ kho. Đã gọi thử: trang 1/2, keyword, trang vượt → `items: []`
  - [x] FE `components/StockCardProductPickerModal.vue`: V2BaseModal xl (1200px / 98vw × 98vh), ô tìm (gõ dừng 400ms hoặc Enter), V2BaseFormTable dense (STT nối trang · Mã nội bộ · Mã hàng · Tên hàng · Tên thương mại · ĐVT), dòng đang chọn tô xanh + ✓, bấm dòng = chọn + đóng, V2BasePagination 20/50/100
  - [x] `index.vue`: slot `#field-product_id` thành ô bấm `.sc-pbox` (hiện `mã - tên`, × bỏ chọn, icon kính lúp, Enter/Space mở popup; vẽ theo biến `--ff-*` nên cao / viền / focus khớp ô Kho). Bỏ `V2BaseSelectRemote` + `fetchProducts` + `productOption`; giữ `onProductSelect` → nạp kho → tải thẻ
  - [x] Tự kiểm: compile 2 file đạt; chụp 1920×1080 + 1366×768: ô 32px bằng ô Kho, phân trang nằm trong khung, 0 vùng cuộn thừa, 1366 thấy đủ 20 dòng (1920 thấy 32), chọn → đóng popup + tải thẻ, × → về trạng thái đầu
  - [x] POM `pickProduct` / `productText` qua popup (`productBox`, `pickerModal`, `pickerSearch`, `pickerRows`, `openPicker`); test 1 (đo cao ô) + 12 (nút ×) sửa selector; thêm test 23 (phân trang, STT nối trang, tìm không khớp, Đóng không đổi gì, dòng đang chọn ✓, chọn lại mã trùng không tải lại). CHƯA chạy — chờ user bảo
- [x] 4.6 Bỏ chữ "(Sổ kho)" khỏi tiêu đề màn → "Thẻ kho" (tiêu đề trang + tab trình duyệt); bản in / Excel vốn không có chữ này. E2E: kỳ vọng tiêu đề đúng "Thẻ kho"
- [x] 4.7 Popup chọn hàng thêm cột **Hãng sản xuất** (`products.producer_country_id` → `producer_countries.name`, nhãn form hàng hóa "Hãng, nước sản xuất") — BE `StockCardService::products()` leftJoin `producer_countries` + `producer_name` trong `productRow`, ô tìm cũng tìm theo hãng; FE thêm cột sau Tên thương mại (clamp-2 + title), placeholder ô tìm thêm "hãng sản xuất". E2E test 23 kiểm thứ tự cột + ô hãng khớp API + tìm theo hãng (chưa chạy — chờ user bảo)
- [x] 4.8 Ô **Kho** khoá khi chưa chọn hàng hóa (user chốt phương án 1, 30/11/2026): slot `#field-warehouse_id` ở màn — chưa có hàng → ô xám + 🔒 + gợi ý "Chọn hàng hóa trước", không bấm được; có hàng → dùng lại `V2BaseFilterFieldControl` như panel. KHÔNG sửa `V2BaseSmartFilterPanel` (câu hỏi sửa panel dùng chung vẫn treo). E2E: test kiểm ô khoá lúc đầu + sau khi bấm × bỏ hàng. Kèm: bỏ nền nhãn lúc nằm yên trong panel màn này (khỏi mảng trắng trên ô xám). POM thêm `warehouseLock`; test 1 + 12 sửa theo (chưa chạy — chờ user bảo)
- [x] 4.9 Khối tổng hợp (card) giữa bộ lọc và bảng — khuôn `.rsum` như `stock-by-warehouse/components/StockSummary.vue` (Screenshot_17, user yêu cầu 30/11/2026)
  - Dòng đầu: "Thẻ kho từ {từ ngày} đến {đến ngày}" · mã hàng · kho · nút Thu gọn / Mở rộng
  - Khối 1 NHẬP – XUẤT – TỒN (meta "SL theo ĐVT cơ bản (ĐVT)"): Tồn đầu kỳ · Nhập trong kỳ (n chứng từ) · Xuất trong kỳ (n chứng từ) · Tồn cuối kỳ — số lấy từ `summarize()` (khớp 3 dòng tổng của bảng)
  - Khối 2 CẢNH BÁO HẠN DÙNG (meta "Cận date ≤ 90 ngày"): Lô cận date · Lô hết hạn — đếm lô (số lô + HSD) CÒN TỒN cuối kỳ, so HSD với hôm nay theo đúng quy tắc `StockReportService::dateStatus`; chỉ hiện khi thẻ có lô / HSD
  - BE: response thẻ kho thêm `today`, `near_days` (lấy từ StockReportService, không hằng số riêng)
  - FE: hàm thuần `lotClosings()` / `expiryCounts()` trong `stockCard.js` (dùng lại cách nhóm lô của `lotRows`); component mới `components/StockCardSummary.vue`; chỉ hiện khi đã có thẻ
  - E2E: kiểm số trên card khớp dòng tổng (dữ liệu thật) + ca giả lập lô cận date / hết hạn
  - Kết quả: BE trả `today`/`near_days`; FE `groupLots`/`lotClosings`/`hasExpiry`/`expiryCounts` (chạy thử node: biên 0 / 90 / 91 ngày, lô xuất hết, lô không HSD đúng); `StockCardSummary.vue` (khối Nhập – xuất – tồn rộng gấp đôi, tồn âm tô đỏ); chụp 1920 / 1366 đạt, cách bộ lọc 12px; E2E thêm test 24 (thật), 25–26 (giả lập) — mới `--list` (28 test), CHƯA chạy
- [x] 4.10 Popup xem nhanh chứng từ (Screenshot_18, user yêu cầu 30/11/2026)
  - [x] BE `docInfo()` trả thêm `refs` = [{label, code, url}] — PNK: Đơn mua `/supply/purchase_orders/{id}` · Phiếu giao hàng `/delivery/delivery_notes/{id}` · Hợp đồng mua (qua `purchase_orders.purchase_contract_id`) `/supply/purchase_contracts/{id}` · Hóa đơn (chữ, không link); PXK: Đề nghị xuất kho `/warehouse/export_requests/{id}` · Hợp đồng `/contract/contract/{id}`. Giữ chuỗi `reference` cũ để tương thích; `doc()` trả `refs`
  - [x] FE `StockCardDocModal`: ô Tham chiếu → các phiếu xếp ngang "nhãn xám + mã link" (navy gạch chân đứt, popup ngoài `.v2-styles` nên tự khai kiểu link); phiếu không url (Hóa đơn) hiện chữ
  - [x] Sắp lưới gọn: Mục đích vào lưới 3 cột (hàng 2 cạnh Đơn vị giao/nhận + Người tạo); Tham chiếu span 2 + Ghi chú 1 cột cùng hàng; bỏ ô Diễn giải (trùng Đơn vị giao hàng + Tham chiếu, vẫn có ở cột Diễn giải của thẻ). Lưới 3 hàng thay 6 hàng
  - [x] Bảng dòng hàng tràn ngang 71px (cột Số lượng khuất) → giảm minWidth các cột, hết tràn ở 1920 / 1366
  - [x] **Bug user báo (30/11/2026): bấm Đơn mua / Phiếu giao hàng / Mở chứng từ gốc không mở được** — router chuyển trang trước, trang thẻ kho + popup bị huỷ, rồi `@click.native="close"` gọi `this.$refs.modal.close()` khi `$refs.modal` undefined → TypeError → trang đích trắng (URL đổi nhưng không render, không gọi API). Lỗi có từ trước với nút Mở chứng từ gốc. Sửa: `close()` bỏ qua khi popup đã huỷ. Kiểm thật: Đơn mua 448, PGH 473, PNK 35, ĐNXK 36 đều render đúng tiêu đề
  - [x] Kiểm `php -l`, `sfc-check`, API thật (PNK-2026-0004: Đơn mua + PGH; PXK-2026-0001: ĐNXK + HĐ), chụp 1920 / 1366. E2E: test 7 kiểm `refs` (nhãn, mã, href), bỏ Diễn giải, Mở chứng từ gốc → trang đích có tiêu đề + không TypeError; thêm test 27 bấm từng phiếu tham chiếu. `--list` 29 test, CHƯA chạy
  - [x] Popup to ra (user yêu cầu 30/11/2026): `size="xl"` + `dialog-class="scd-dialog"` rộng 1140px (theme đặt breakpoint xl = 1367px → màn 1366 `xl` vẫn 800px, nên tự khai CSS không scoped); nới minWidth cột bảng; kiểm 1366/1920 không tràn ngang
  - [x] Link phiếu tham chiếu + "Mở chứng từ gốc" mở TAB MỚI (`target="_blank" rel="noopener"`), bỏ `@click.native="close"` → tab thẻ kho + popup giữ nguyên; kiểm thật: tab mới render ĐNXK 36, PXK 8, không lỗi
  - [x] Push code (user yêu cầu 30/11/2026), nhánh `thanhan-dev`: API `fb41bb64`, Client `88ec3a04`. Repo config (plan) + e2e chưa push. Server cần chạy migration `2026_11_30_000001_add_warehouse_stock_card_to_column_customizations_table`
  - [x] E2E: test 7 (rộng 1140, target _blank, tab mới render, thẻ kho giữ nguyên), test 27 (từng phiếu tham chiếu mở tab mới, popup vẫn mở), test 8 (rời trang bằng `$router.push` cùng tab để kiểm giữ bộ lọc) — mới `--list`, CHƯA chạy
  - Ghi nhận ngoài phạm vi: trang HĐ bán `/contract/contract/{id}` có sẵn lỗi `Cannot read properties of undefined (reading 'setReadOnly')` (mở thẳng URL cũng bị), trang vẫn hiện

## Checkpoint

### Checkpoint — 30/11/2026
Vừa hoàn thành: Phase 1 BE + Phase 2 FE đủ 2.1–2.7. Test node stockCard 26/26, bản in 8/8, test BE rollback 17/17; compile template/script các file FE đạt (client không có eslint local).
Đang làm dở: không
Bước tiếp theo: chạy `php artisan migrate` trên server (cột `warehouse_stock_card`), build client, test tay trên trình duyệt: chọn mã có lô + seri, đổi kỳ, chế độ Theo lô / date, popup chứng từ → Mở chứng từ gốc → Quay lại giữ bộ lọc, In 2 mẫu, Xuất Excel, ẩn cột rồi xem dòng tổng còn thẳng cột. User xác nhận giả định G1–G7.
Blocked:

### Checkpoint — 30/11/2026 (E2E)
Vừa hoàn thành: E2E thẻ kho 24 test (`e2e/tests/warehouse/the-kho.spec.js` + POM `e2e/pages/StockCardPage.js`); 23/24 xác nhận đạt ở lượt cả file, test 22 đạt ở lượt trước. Không phát hiện bug màn — các lỗi đều do code test
Đang làm dở: lượt chạy cả file cuối bị hệ thống dừng vì thiếu RAM ở test 22
Bước tiếp theo: khi máy đủ RAM chạy lại `e2e\pw.cmd test tests/warehouse/the-kho.spec.js` để có 1 lượt 24/24 liền mạch; chờ user chọn cách xử lý ô Kho (3.5)
Blocked: 3.5 chờ user quyết định
