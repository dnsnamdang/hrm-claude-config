# Bán hàng mượn cho ĐHNT + HĐ bán HRM — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans. CHỈ bắt đầu khi user nói "làm". Không commit khi user chưa báo.

**Goal:** ĐHNT, HĐ bán và PLBS trên HRM lập được yêu cầu + phiếu xuất bán hàng mượn đúng giá, không vượt số lượng, trả lại hàng ghi sổ đúng hợp đồng.

**Architecture:** Một service mới giữ toàn bộ quy tắc chọn HĐ, giá và số còn lại của nhánh HRM; popup, tải hàng và lưu cùng gọi nó. Số còn lại dùng chung `contractRemainingByLine` của YCXH, cộng thêm phần mượn bán.

**Tech Stack:** Laravel (PHP 7.4), Nuxt 2, PHPUnit, Playwright (Node 20).

**Spec:** `HRM/.plans/gop-db/muon-ban-don-nguyen-tac/design.md`

## Global Constraints
- Không migration, không quyền mới. Không đổi hành vi HĐ hãng và HĐ dịch vụ.
- Lỗi `type` (H8): dùng đúng cách của `develop` (commit 4748f2b8d, 412a22c1f: luôn lưu `BorrowSellRequest::HANG_THUONG`), không viết bản khác. Không mang phần nháp / sửa / xoá của develop sang.
- Không sửa `Contract::whereSelectableContractOrPlbs` (dùng chung với hạch toán dịch vụ).
- Lỗi chọn HĐ: 422 key `contractable_id`, "Không thể chọn hợp đồng này!". Lỗi số lượng: 422 key `products`, `Sản phẩm "{tên}" vượt số lượng còn được xuất ({số}).`
- Không chặn khi giá niêm yết đổi sau duyệt (chốt 05/12).
- Worktree mới `wt-muon-ban-dhnt/{hrm-api,hrm-client}`, nhánh `gop_db-muon-ban-don-nguyen-tac` từ `origin/gop_db`; `cp -Rc vendor`, không symlink. `PrincipleNoLeakTest` cũng đang sửa ở nhánh thu/chi ⇒ gộp tay khi merge.
- DB thử `hrm_erp_rbac_rehearsal`; test dùng `DatabaseTransactions`.

## Review Focus
0. Khách trả hàng ⇒ số còn lại tăng đúng một lần, đúng dòng, chỉ khi phiếu nhập hoàn tất (Task 2, 5).
1. Hai người lưu cùng lúc (YCXH + mượn bán) ⇒ người sau bị chặn số lượng (Task 2, 3: khoá dòng HĐ).
2. HĐ có 2 dòng cùng mã hàng, khác giá ⇒ mỗi dòng đúng giá, tổng không vượt số đang mượn (Task 3).
3. Gọi API sửa giá hoặc gửi id HĐ của người khác ⇒ giá bị bỏ qua / 422 (Task 1, 3).
4. Kế toán kho nhập nhiều hơn số đã yêu cầu ⇒ 422 (Task 4).
5. Yêu cầu bị Không duyệt ⇒ số lượng được trả về cho YCXH (Task 2).

---

### Task 1: Quy tắc chọn hợp đồng HRM

**Files:**
- Create: `Modules/Finance/Services/BorrowSellRequest/BorrowSellHrmContractService.php`
- Modify: `BorrowSellRequestService.php` (`searchContracts`, `loadContract`/`store`), `BorrowSellRequestController.php:126` (`contractBorrowSellData`)
- Test: Create `Modules/Finance/Tests/Feature/BorrowSellHrmContractTest.php`; sửa `PrincipleNoLeakTest` mục 6, `ContractAnnexDownstreamTest::test_service_accounting_and_borrow_sell_pickers_list_plbs_not_plg`

**Interfaces — Produces:**
- `selectableIds(): array` — id chọn được của người đăng nhập
- `assertSelectable(int $contractId): Contract` — sai ⇒ ValidationException

Điều kiện: `type` 1 / 2 / 6 · `can_export` · `created_by = auth()->id()` · `company_id = CurrentCompany::id()` (null ⇒ không có gì) · còn ≥ 1 dòng cha `erp_product_id` khác null có `remaining_qty > 0`. HTHT vẫn để `store()` báo riêng như hiện nay.

- [x] **Step 1: Viết test đỏ** (fixture theo `PrincipleOrderLifecycleTest::dhnt`)
  - `test_picker_lists_only_selectable`: có ĐHNT Có hiệu lực, ĐHNT Đang thực hiện, HĐ bán, PLBS; không có HĐNT, PLBS HĐNT, PLG, PLG ĐHNT, HĐ Đang tạo, HĐ người khác lập, HĐ công ty khác, HĐ hết hàng.
  - `test_load_and_store_reject_unselectable`: cùng các trường hợp bị loại, gọi `borrow-sell-data` và `store` đều 422 `contractable_id` = "Không thể chọn hợp đồng này!".
  - `test_picker_type_name`: ĐHNT trả `type = 3`, `hrm_contract_type = 6`, `type_name = 'Đơn hàng nguyên tắc'`; HĐ bán `'HĐ HRM'`.
- [x] **Step 2: Chạy, phải đỏ:** `php artisan test --filter BorrowSellHrmContractTest` (PHP 7.4) → không thấy ĐHNT, store không chặn.
- [x] **Step 3: Cài service.** Popup: nhánh HRM của UNION thay scope cũ bằng `whereIn('id', selectableIds())`, mọi nhánh UNION thêm cột `hrm_contract_type` (HĐ hãng / dịch vụ NULL).
- [x] **Step 4: Sửa 2 test cũ:** NoLeak mục 6 vẫn loại type 4, 5, 7; ĐHNT không còn bị cấm. DownstreamTest giữ nguyên kỳ vọng PLBS / PLG.
- [x] **Step 5: Chạy xanh** 3 file test trên.

### Task 2: Một số còn lại chung

**Files:**
- Modify: `Modules/Assign/Services/ProductExportRequestService.php` (`contractRemainingByLine`, `createFromContract`, nhánh 20/21 của `updateFromRequest`), `ContractExportProgressService.php` (`buildLines`, `returnedByLine`), `ProductExportRequestPickerService.php` (`hrmContracts`)
- Test: `BorrowSellHrmContractTest.php`; chạy lại `ContractParentAssemblyTest`, test tiến độ xuất, test phụ lục giảm

**Interfaces — Produces:**
- `ProductExportRequestService::borrowSellQtyByLine(int $contractId): array` → `[line_id => ['requested' => float, 'approved' => float]]`. Nguồn `borrow_sell_request_products` (`objectable_type` = ContractProductPrice) của yêu cầu `contractable_type` = Contract; bỏ trạng thái 3 Đang tạo, 4 Không duyệt. `requested`: trạng thái 1 / 13 lấy `approved_qty`, còn lại lấy `qty`. `approved`: chỉ trạng thái 1 / 13.
- `ProductExportRequestService::returnedQtyByLine(int $contractId): array` → `[line_id => float]`, chỉ phiếu nhập đã hoàn tất: `product_export_request_details.returned_qty` (YCXH loại 21, chưa huỷ, theo `hrm_contract_product_id`) + `borrow_sell_request_products.returned_qty`. KHÔNG đọc `returned_qty` của `product_export_request_tab_products` (design mục 10).
- `contractRemainingByLine`: `$exported` = YCXH + mượn bán `requested`; truyền `max(0, $exported − returned)` vào `sharedParentRemaining` và công thức dòng không có con. Trả `exported_qty` (gộp, như cũ) + `returned_qty` (mới) + `remaining_qty`.

- [x] **Step 1: Viết test đỏ**, HĐ dòng SL 10:
  - `test_remaining_shared_both_ways`: YCXH 3 + mượn bán chờ 2 ⇒ `remaining_qty = 5`; YCXH 6 ⇒ 422.
  - `test_denied_borrow_returns_qty`: Không duyệt ⇒ còn 7.
  - `test_partial_approved`: yêu cầu 4, duyệt 3 ⇒ trừ 3.
  - `test_progress_counts_borrow_sell`: duyệt đủ 10 bằng mượn bán ⇒ `requested = warehouse_out = done = 10`, trạng thái Hoàn tất; trả lại 2 ⇒ `returned = 2`, `remaining = 2`, không còn Hoàn tất; xuất bù 2 ⇒ Hoàn tất lại.
  - `test_return_reopens_both_flows`: xuất đủ 10 bằng YCXH, phiếu nhập trả 2 hoàn tất ⇒ còn 2, lập được YCXH 2 hoặc mượn bán 2, lập 3 ⇒ 422. Trả từ mượn bán: như trên. Phiếu nhập trả chưa hoàn tất ⇒ còn 0.
  - `test_return_two_lines_same_product`: 2 dòng cùng mã, trả ở dòng thứ hai ⇒ chỉ dòng thứ hai mở lại.
  - `test_picker_shows_contract_after_return`: HĐ xuất hết không có trong popup YCXH; trả 2 ⇒ hiện lại.
  - `test_decrease_annex_limit`: giới hạn phụ lục giảm = 5 ở trường hợp đầu.
- [x] **Step 2: Chạy, phải đỏ** (còn lại 7 thay vì 5).
- [x] **Step 3: Cài.** Popup `hrmContracts`: bỏ điều kiện SQL so `qty_needed` với SL đã yêu cầu (chỉ còn kiểm có dòng đúng loại), để vòng lọc `contractRemainingByLine` phía dưới quyết định. `lineStatus` nhận số đã trừ hàng trả. Trong `createFromContract` đưa kiểm số lượng vào trong `DB::transaction`, trước đó `Contract::whereKey($id)->lockForUpdate()->first()`; nhánh sửa phiếu khoá cùng kiểu.
- [x] **Step 4: Chạy xanh**, rồi `--filter 'ProductExportRequest|Contract|Principle|Annex'`. Đỏ sẵn có: 10 ca HthtStepFlow / LiquidateCreator / ProfitAnalysis và `QuotationPrincipleTest::test_copy_keeps…`; ngoài danh sách này là lỗi mới.

### Task 3: Giá và lưu yêu cầu theo từng dòng hợp đồng

**Files:**
- Modify: `BorrowSellHrmContractService.php`, `BorrowSellRequestSourceService.php` (`loadHrm`), `BorrowSellRequestService.php` (`store`, `computeAmounts`, `syncProducts`), `StoreBorrowSellRequestRequest.php`
- Test: `BorrowSellHrmContractTest.php`

**Interfaces:**
- Consumes: `assertSelectable`, `contractRemainingByLine`
- Produces: `linePrices(Contract $c, ContractProductPrice $line): array` → `price, extra_price, allocated_price, rebate_price (0), vat_percent`
  - ĐHNT: `price = allocated = $c->lineUnitPrice($line)`, `extra = 0`
  - HĐ bán / PLBS: `price = quoted_price`, `extra = extra_price`, `allocated = unit_price_after_discount + extra_price`
- Payload HĐ HRM: `products.*.hrm_contract_product_id` bắt buộc khi `contractable_type` là HĐ HRM.

- [x] **Step 1: Viết test đỏ**
  - `test_prices`: ĐHNT niêm yết 100, giá đơn 80 ⇒ 80 / 0 / 80. HĐ bán niêm yết 1,000,000, phí ngoài 100,000, giảm 50,000 (`unit_price_after_discount` 950,000) ⇒ 1,000,000 / 100,000 / 1,050,000.
  - `test_store_ignores_payload_price`: gửi giá 1 ⇒ dòng và tổng tiền phiếu vẫn theo HĐ.
  - `test_two_lines_same_product`: 2 dòng cùng mã, giá 80 và 70, đang mượn 5 ⇒ lưu 3 + 2 ra 2 dòng đúng giá; lưu 3 + 3 ⇒ 422.
  - `test_child_or_foreign_line_rejected`: dòng con, dòng của HĐ khác ⇒ 422 `products`.
  - `test_over_remaining_rejected`: câu lỗi đúng Global Constraints.
  - `test_store_type_is_normal`: gửi `type = 3` ⇒ DB lưu `type = 1`.
- [x] **Step 2: Chạy, phải đỏ.**
- [x] **Step 3: Cài.** `loadHrm` chỉ lấy dòng cha, trả `hrm_contract_product_id`, giá từ `linePrices`, `qty` + `exported_qty` từ `contractRemainingByLine`. Đầu `store()` nhánh HRM: ghi đè giá trong `products` bằng `linePrices` trước `computeAmounts` (để hạn mức công nợ tính đúng). Trong transaction: khoá HĐ, gọi lại `assertSelectable`, kiểm số còn lại theo dòng, kiểm tổng các dòng cùng (phiếu xuất mượn, mã hàng) ≤ số đang mượn.
- [x] **Step 4: Chạy xanh**, kèm `StoreBorrowSellRequestTest`, `BorrowSellRequestCalculatorTest`.

### Task 4: Phiếu xuất bán, ghi sổ, nhãn và link ở API

**Files:**
- Modify: `BorrowSellService.php` (`store`), `BorrowSellRequestListResource`, `BorrowSellListResource` (`contractUrl`), `BorrowSellRequestDetailResource:82`, `BorrowSellRequestPrintResource:25`, `BorrowSellDetailResource:295`
- Test: `BorrowSellHrmContractTest.php`

- [x] **Step 1: Viết test đỏ**
  - `test_dhnt_full_flow_posts`: ĐHNT 2 cái × 80, VAT 10%, HTHT đủ ⇒ phiếu tạo được; Nợ 1311 = 176, Có 5111 = 160, Có 33311 = 16, không phát sinh giảm giá; có dòng 35241; mọi dòng gắn chính ĐHNT.
  - `test_sale_contract_discount_posts`: HĐ bán ở `test_prices`, 1 cái, VAT 0 ⇒ doanh thu 1,100,000, giảm giá 50,000.
  - `test_pxh_dhnt_posts_35241`: PXH loại 21 – Xuất bán hợp đồng của ĐHNT có dòng 35241 (chốt kết luận design mục 2; không sửa code, đỏ thì dừng báo user).
  - `test_cannot_exceed_requested_qty`: yêu cầu 2, lập phiếu 3 ⇒ 422 `products`.
  - `test_labels_and_urls`: ĐHNT ⇒ `/assign/principle-orders/{id}`, "Đơn hàng nguyên tắc"; HĐ bán ⇒ `/assign/contracts/{id}`, "HĐ HRM".
- [x] **Step 2: Chạy, phải đỏ** (riêng ca PXH có thể xanh ngay).
- [x] **Step 3: Cài.** Nhánh HRM: SL chi tiết ≤ `requestDetail.qty`. Nhãn loại HĐ lấy từ `contractable_type` + `hrm_contracts.type`, không lấy từ `type` của phiếu; link danh sách dùng `Contract::detailUrl()`, nạp `type` cùng lượt tra mã (không N+1). Phiếu cũ `type = 3` vẫn bị chặn. Prod 08/12 có 4 phiếu (design mục 8): cách xử lý từng phiếu hỏi user khi deploy.
- [x] **Step 4: Chạy xanh**, kèm `--filter BorrowSell`.

### Task 5: Nhập lại hàng bán mượn

**Files:**
- Modify: `ProductImportRequestService.php` ~1170 (nguồn loại 9), `BorrowSellRequest::dataForImport`, `ProductImportService.php` ~1880 (`is_settlement`)
- Test: `BorrowSellHrmContractTest.php`

- [x] **Step 1: Viết test đỏ**
  - `test_return_request_links_hrm_contract`: phiếu YC nhập có `emplement_contract_id / type / code` của ĐHNT, `customer_id` lấy từ ĐHNT, cột HĐ hãng / dịch vụ null.
  - `test_return_reverses_accounting`: trả 1 trong 2 cái ở Task 4 ⇒ Nợ 5212 = 80, Nợ 33311 = 8, Có 1311 = 88, có dòng đảo 35241, gắn chính ĐHNT.
  - `test_returned_qty_reopened`: phiếu nhập trả hoàn tất qua luồng thật ⇒ số còn lại tăng đúng SL trả.
- [x] **Step 2: Chạy, phải đỏ.**
- [x] **Step 3: Cài.** `is_settlement` của HĐ HRM: `settlement_contracts` của `rootId()`, trạng thái 5, có `approved_time`, cùng quy tắc `ProductImportAccountingService::isSettled`.
- [x] **Step 4: Chạy xanh**, kèm `--filter 'ProductImport|SaleReturn'`.

### Task 6: Giao diện + e2e

**Files:**
- Modify: `hrm-client/pages/finance/borrow-sell-requests/components/{BorrowSellRequestForm,ContractPickerModal}.vue`
- Test: Create `HRM/e2e/tests/finance/borrow-sell-dhnt.spec.*` (đuôi theo spec cạnh đó)

- [x] **Step 1: Viết e2e đỏ** (namdangit, chèn dữ liệu theo cách `principle-orders`): popup có ĐHNT, cột loại "Đơn hàng nguyên tắc", link `/assign/principle-orders/{id}`; chọn đơn ⇒ cột Giá niêm yết và Đơn giá sau giảm = giá đơn; nhập quá số còn lại ⇒ thông báo của BE; lưu ⇒ kế toán kho lập phiếu thành công; link đơn ở 2 danh sách đúng; HĐ có 2 dòng cùng mã hiện 2 nhóm. Ca quyền: tài khoản không lập đơn không thấy đơn.
- [x] **Step 2: Chạy, phải đỏ.**
- [x] **Step 3: Cài.** `linkOf`: `contractLink(row.contractable_type, row.id, row.hrm_contract_type || 1)`. Form: HĐ HRM khoá nhóm `hcp_{hrm_contract_product_id}`, phiếu nguồn đổ vào mọi nhóm khớp mã + ĐVT, key dòng con thêm khoá nhóm; payload gửi `hrm_contract_product_id`, `type: 1` cho HĐ HRM. HĐ hãng và dịch vụ giữ nguyên.
- [x] **Step 4: Chạy xanh** spec mới + `principle-orders`; đo DOM các cột giá trên trình duyệt thật.
- [x] **Step 5:** Cập nhật `STATUS.md`, `design.md`. Không commit.

## Không làm trong plan này
Lỗi phí ngoài ở YCXH loại 21 – Xuất bán hợp đồng (design mục 8), HĐ dịch vụ `type = 2` (develop đã sửa), 11 link dẫn sai, quyết toán, hàng khuyến mại theo mượn bán.

## Checkpoint 08/12/2026: CODE XONG cả 6 task, đã lên prod
- Worktree `wt-muon-ban-dhnt/{hrm-api,hrm-client}`, nhánh `gop_db-muon-ban-don-nguyen-tac`. Không migration, không quyền mới. Ghép thử với `gop_db` 88b31d6f4 (vá phí ngoài): không xung đột.
- Test: `BorrowSellHrmContractTest` (27 ca), e2e `tests/finance/borrow-sell-dhnt.spec.ts` 6/6, `principle-orders` 15/15 (bỏ nhóm "thu chi" vì code nhóm đó ở nhánh thu/chi chưa gộp).
- Sửa thêm sau review: YCXH gửi thẳng Đợi TP duyệt (10) cũng khoá HĐ + kiểm số còn lại; nhập bán mượn trả lại giảm `exported_qty`, tăng `returned_qty` của dòng HĐ HRM (như ERP); lịch sử phiếu xuất bán ghi đúng loại HĐ.
- Để lại: popup chọn HĐ tính số còn lại từng HĐ (26 HĐ = 156 truy vấn, 24 ms) ⇒ chậm khi một người có rất nhiều HĐ còn hiệu lực. E2e chỉ kiểm khoá nút Lưu khi quá số; câu báo của BE kiểm bằng PHPUnit.
- Khi gộp `develop`: ô "Loại yêu cầu" ở chi tiết / bản in yêu cầu sẽ xung đột (develop ghi loại hàng, nhánh này ghi loại hợp đồng).
- **ĐÃ DEPLOY PROD TPE 08/12/2026 13:50 (api `d9c8591e1` · client `34a423629`).** Đã đổi `type` 3 → 1 cho 05758, 05763. 05761, 05762 (HĐ 17, 24 chưa hiệu lực) vẫn `type = 3`: đổi khi HĐ có hiệu lực, hỏi user.
- **2 lỗ kiểm SL ở API: ĐÃ VÁ 08/12, đã push `gop_db` e6887e8f7, CHỜ deploy prod ngoài giờ (user chưa cho giờ)** (`wt-muon-ban-dhnt/hrm-api`, chỉ HĐ HRM): yêu cầu nhập bán mượn trả lại kiểm dòng + SL lúc gửi duyệt, có khoá phiếu nguồn (`guardBorrowSellReturnHrmContract`), kiểm lại lúc nhập xong; lập phiếu xuất bán chặn gửi trùng dòng. `BorrowSellHrmContractTest` 32/32.
- Ghi nhận, chưa sửa (đọc code, áp cả HĐ hãng / dịch vụ): `BorrowSellService::store` không khoá yêu cầu nên 2 kế toán kho lập cùng lúc có thể ra 2 phiếu.

## Wrap up 08/12/2026 14:05: việc còn lại
1. XONG: bản vá `e6887e8f7` đã ở prod, kéo theo các lần deploy chiều 08/12 (prod 17:53 = `ba5fc3c95`).
2. XONG 17:57 08/12: PYCXBHM-05761, 05762 đã `type = 1`, HĐ 17, 24 Có hiệu lực (xem `sua-du-lieu-prod-0812.md` lần 2). Chờ kế toán kho lập phiếu. HĐ 19 cùng cảnh, chưa xử lý.
3. Lỗi 2 kế toán kho lập trùng phiếu cùng lúc (`BorrowSellService::store` không khoá yêu cầu, cả HĐ hãng / dịch vụ): mới đọc code, user chưa cho sửa.
4. Deploy dev `hrm_crm`: chưa làm đợt này.
5. Tiếp theo của Đợt 5: quyết toán HĐ HRM.

Worktree `wt-muon-ban-dhnt` giữ lại tới khi xong mục 1 và 3.
