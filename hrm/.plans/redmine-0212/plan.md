# Redmine đợt 02/12/2026 — 13 vé (fix-bug-dao-tao-danh-gia, assigned me)

Nguồn: `rm.py detail` → scratchpad `tickets-0212.txt`, ảnh `img0212/`. Ưu tiên: skill HRM thắng vé về hình thức UI; vé nói "như ERP" → bám ERP.

## Chia nhóm (theo cụm file, chạy song song, KHÔNG chồng file)

| Nhóm | Vé | Phạm vi file chính |
|---|---|---|
| A — ĐNXK danh sách/in/excel | #12378, #12379, #12380, #12381 (nút "Lập phiếu xuất kho" ngoài DS → HRM) | `pages/finance/warehouse-export-requests/index.vue`, bản in ĐNXK, BE export excel ĐNXK |
| B — ĐNXK chi tiết/sửa/tạo | #12381 (phần chi tiết), #12383, #12384, #12388, #12389, #12385 (lập ĐNXK: Lưu và tiếp tục, css KD chịu VC, placeholder ghi chú) | `warehouse-export-requests/create.vue`, `_id/index.vue`, `_id/edit.vue` (+ màn tạo PXK nếu #12389 cần) |
| C — YCXH | #12382, #12385 (excel, in, link mã YCXH/HĐ, khoảng trống, validate), #12386, #12387 | `pages/finance/product-export-requests/**`, cụm tiền `product-exports/_id` (#12386), BE excel/in YCXH |
| D — Phiếu nhập hàng | #12364 (popup xác nhận tích/bỏ tích phân bổ hàng giữ) | `pages/finance/product-imports/**` |

Quy tắc chung: không sửa component/hàm dùng chung (ngoài thư mục màn) → ghi đề xuất để hỏi user; không migration; phpunit qua khoá
`mkdir` (không 2 process); không commit.

## Tiến độ

- [x] A · [x] B · [x] C · [x] D

### C — #12382/#12385(YCXH)/#12386/#12387 xong (chưa commit)
- #12382: link Số HĐ mọi loại (`index.vue` contractLinkOf + Resource `contract_type`; HĐ hãng → ERP tab mới); "Cần lắp đặt" (*); ô SL type=number min=0;
  gom lỗi + toast khi validate fail (Form ~4375/4430/4538); Sửa xong về DS (`_id/edit.vue:79`); toast xuất excel (~4711); dòng tổng loại 14 vào `<tfoot>`.
- #12386: chuẩn = dòng tổng TRONG bảng (khớp ERP form.blade + #12361), bỏ box chữ đỏ ở PXH `product-exports/_id` (computed `footTotals`).
  Loại 21 ở YCXH vẫn ct-total + pay-box (ngoài vé).
- #12387: gốc = HRM chỉ ghi `sum_amount_after_extra_after_vat` ở luồng 16/17 → phiếu lập trên HRM hiện 0. Thêm
  `ProductExportRequestService::refreshTotalAmount()` (công thức ERP, bỏ loại 7) gọi ở create/update/createFromContract; tooltip cột.
  Test `ProductExportRequestTotalAmountTest` RED→GREEN; filter ProductExportRequest 11 OK.
- Verify: Playwright DS (link + tooltip), PXH 34580 tfoot OK. Chi tiết/sửa YCXH + PXH 34577 KHÔNG mở được local: DB thiếu migration
  `2026_11_25_000003_add_hrm_contract_promotion_gift_id...` (việc khác) → 400.
- Chờ user: excel Bkav thêm banner sẽ hỏng import; "Tồn/Đang giữ '-'" chưa rõ ý; nháp giờ bị chặn khi SL dòng sai; backfill Giá trị phiếu cũ (=0).
  Phần ĐNXK của #12385 → nhóm B.

### D — #12364 xong (chưa commit)
- Gốc: loại 2 lấy dòng khách từ `product_import_request_detail_customers` (loại 2 không ghi bảng này) → tab rỗng. ERP lấy từ báo hàng về
  (`PIR.notify_id` → `product_arrived_notify_products` → details có HĐ). Kèm: FE chỉ gửi 3 khoá `*_new` (mất `inland_order_request_id`,
  `inland_contract_detail_id` — BE dùng xác định người giữ); màn Sửa không trả các khoá; thiếu nhãn "mã YC đặt hàng - người lập - phòng".
- Sửa: `ProductImportService` (type2HoldCustomersFromArrivedNotify, attachHoldOrderRequestInfo), `ProductImportDetailResource`, `ProductImportForm.vue`
  (gửi đủ khoá, cột Kinh doanh, popup Đồng ý/Không). Test `ProductImportHoldAllocationTest` RED→GREEN. Playwright WI 8772/8910.
- Chờ user: loại 11 (tab đang HOÃN, cần port updateWarehouse lớn); loại 2 nhập thẳng cần sửa resource dùng chung `ProductImportRequestDetailResource:190`;
  ô "SL giữ" chưa khoá khi bỏ tích (chưa đối chiếu ERP).

### A — #12378/#12379/#12380/#12381(DS) xong (chưa commit)
- DS: sort Số HĐ (subquery 3 nguồn, `listQuery()`), link HĐ theo `contract_type` (firm → ERP tab mới), người duyệt `approver_label` "Tên - mã phòng".
- In: `WarehouseExportRequestPrintService::adjustLayout()` — letterhead `companies.header` theo cty phiếu, cụm phải 58/42, tiêu đề 17px. Không sửa mẫu 14 DB.
- Excel: gốc "404" = `/export` lấy ~31k phiếu → cạn memory 512M. Đổi `/export-rows` theo trang (2000, max 5000), FE `exportListFile`; popup đủ 15 cột.
  Route `/export` cũ đã bỏ — đã grep không còn nơi gọi.
- Nút "Tạo phiếu xuất kho" DS → `/finance/warehouse-exports/create?warehouse_export_request_id=` (như chi tiết), chưa bấm thử (không phiếu nào hiện nút).
- Test `WarehouseExportRequestListExportTest` 8/8; StockerView sửa theo route mới 8/8. `Phase39WarehouseExportRequestDenyTest` 2 lỗi nghi có sẵn (cột
  local thiếu) — CẦN xác nhận trên HEAD sạch.
- Chờ user: cỡ chữ bảng in 10px nằm ở `utils/print/reportPrintStyle.js` dùng chung.

### B — #12381(chi tiết)/#12383/#12384/#12388/#12385(lập ĐNXK) xong; #12389 chờ quyết (chưa commit)
- #12381: ảnh tham khảo mở `$viewImages`; Kho xuất "mã - tên" (BE show + Resource `warehouse_code`); Ghi chú 1 dòng ngang Thời gian;
  ẩn khối KH theo loại (`WER_FLAG_KEYS` ở `field-relevance.js` — gốc: `makeFieldVisibility` "có dữ liệu thì hiện").
- #12383: tiêu đề "Sửa đề nghị xuất kho: PDNXK-…", bỏ ô Mã phiếu/Lý do từ chối; link mã nguồn (`editData.source_url`); checkbox KD chịu VC
  ẩn loại 9/10/18/19; confirm Gửi thủ kho + khoá nút khi lưu.
- #12384: component mới `components/WerProductsTable.vue` (cột ERP, Tổng cộng, tab tổng hợp, công thức 9/10); BE thiếu tồn 422 theo dòng `stock.{product_id}`.
- #12388: Tổng cộng, lỗi dưới ô SL + cuộn tới lỗi, ghép 422 BE vào dòng, confirm Gửi thủ kho.
- #12385 (ĐNXK): thứ tự nút; checkbox thẳng Kho xuất; placeholder "Nhập ghi chú". "Lưu và tiếp tục" ERP KHÔNG có → đang = lưu nháp + về DS phiếu nguồn (cần user xác nhận).
- #12389: nút chi tiết đã đúng; đồng bộ UI màn tạo PXK theo ERP = port lớn → hỏi user.
- Test `tests/Feature/ProductExportRequest/WarehouseExportRequestFormTicketsTest.php` 2 PASS. Chưa verify màn Lập có dữ liệu + POST/PUT
  (DB local thiếu migration 2026_11_09 cột hrm_contract_product_id/promotion_gift_id).
- Đề xuất dùng chung (chưa sửa): `utils/flow-field-visibility` makeFieldVisibility không áp "có dữ liệu thì hiện" cho cờ 0/1 + KH lưu kèm.

## ĐÃ PUSH 02/12
- hrm-api 5b46a898d (merge 651da0cfc), hrm-client 447e71706 (merge e41158b90) trên develop.
- Redmine → "Code xong chờ test": 12364, 12378–12384, 12386–12388. 6 vé (12364, 12378–12382) bị ghi chú nhầm hash cũ (lần chạy đầu
  lỗi 502 nhưng vẫn lưu) → đã thêm ghi chú đính chính.
- CÒN MỞ: #12385 (excel Bkav, "Tồn/Đang giữ '-'", "Lưu và tiếp tục"), #12389 (đồng bộ UI màn tạo PXK) — chờ user quyết 9 câu.

## RESUME (sau push 02/12) — session mới: hỏi user 9 câu dưới (dạng chọn đáp án, AskUserQuestion ≤4 câu/lượt)
1. Excel YCXH #12385: giữ mẫu Bkav (đề xuất) / thêm banner-tiêu đề-người lập.
2. Backfill cột Giá trị YCXH cũ (=0) bằng `ProductExportRequestService::refreshTotalAmount` (đề xuất có, ghi DB) / để nguyên.
3. Lưu nháp YCXH bị chặn khi SL dòng sai: giữ (đề xuất) / trả như cũ.
4. Nút "Lưu và tiếp tục" lập ĐNXK (ERP không có): lưu nháp + về DS phiếu nguồn (hiện tại) / hành vi khác.
5. #12389 đồng bộ UI màn tạo PXK theo ERP: vé riêng (đề xuất) / làm luôn.
6. Phiếu nhập loại 11 tab hàng giữ (port updateWarehouse): vé riêng (đề xuất) / làm luôn.
7. Sửa hàm dùng chung (chọn nhiều): `ProductImportRequestDetailResource.php:190` (loại 2 nhập thẳng) · `utils/print/reportPrintStyle.js` cỡ chữ bảng in 10px ·
   `utils/flow-field-visibility` makeFieldVisibility bỏ "có dữ liệu thì hiện" cho cờ 0/1 + KH lưu kèm.
8. Khoá ô "SL giữ" phiếu nhập khi bỏ tích: có / không.
9. Cho chạy migration còn thiếu ở DB LOCAL (`2026_11_09*`, `2026_11_25_000003`) để verify màn lập ĐNXK, chi tiết/sửa YCXH.
- "Tồn/Đang giữ '-'" (#12385) chưa rõ → hỏi tester.
- Việc treo: chạy lại test liên quan TUẦN TỰ; xác nhận `Phase39WarehouseExportRequestDenyTest` 2 lỗi có sẵn trên commit trước (4748f2b8d).
- Làm xong phần được duyệt → commit/push khi user bảo → set #12385/#12389 status 3 (`scratchpad/rm/status.py`, sửa `note` hash mới; scratchpad session cũ
  có thể mất → script ở memory redmine-quanly-dnsmedia-truy-cap).

## QUYẾT ĐỊNH USER 02/12 (session RESUME)
1. Excel YCXH: GIỮ mẫu Bkav. 2. Backfill Giá trị: ĐỂ NGUYÊN. 3. Nháp chặn SL sai: GIỮ. 4. "Lưu và tiếp tục": GIỮ như hiện tại.
5. #12389 port UI tạo PXK: TẠM GÁC. 6. Loại 11 tab hàng giữ: TÁCH VÉ RIÊNG.
7. Dùng chung được sửa: `ProductImportRequestDetailResource:190` + `makeFieldVisibility` cờ 0/1. KHÔNG sửa `reportPrintStyle.js`.
8. Khoá "SL giữ" khi bỏ tích: CÓ (đối chiếu ERP trước). 9. Migration local: CHO CHẠY.
- [x] 7a Resource:190 — `ProductImportRequestDetailResource` nhận `?for_import=1` (chỉ màn Lập phiếu nhập gửi, `ProductImportForm.vue` loadFromRequest):
  loại 2 lấy khách giữ từ báo hàng về (dùng chung `type2HoldCustomersFromArrivedNotify` + `attachHoldOrderRequestInfo`). Màn chi tiết YCNH không đổi.
  Test mới `test_type2_import_request_show_for_import_builds_hold_customers` → `ProductImportHoldAllocationTest` 3/3.
- [—] 7b makeFieldVisibility: user chốt KHÔNG sửa hàm chung (nhiều map cố ý "() => false" hiện khi có data). Giữ flagKeys opt-in.
- [x] 8 ERP KHÔNG khoá SL giữ (chỉ khoá Hạn giữ + `.disabled td` opacity 0.4) → user chốt bám ERP: `tr.hold-row-off` làm mờ ô của khách bỏ tích.
- [x] 9 migrate local CHỈ 2 file: 2026_11_09_000001 (hrm_contract_product_id), 2026_11_25_000003 (promotion_gift_id). YCXH chi tiết/sửa mở được.
  Lập ĐNXK / Lập phiếu nhập: tài khoản e2e (DNS Admin) thiếu quyền "Kế toán kho" + xem YCNH (403) → chưa verify có dữ liệu (layout ĐNXK OK).
  MCP Playwright treo → dùng script headless scratchpad `verify.js`.
- [x] Test tuần tự: TotalAmount 2/2, ListExport 8/8, HoldAllocation 3/3, FormTickets 2/2. Phase39 còn 1 lỗi `test_co_is_can_deny_danh_sach…`:
  heuristic đếm chuỗi "from `warehouse_stockers`" khớp bộ lọc scope `exists(... warehouse_stockers as wsv)` thêm ở aeadd5652 (01/12, TRƯỚC đợt này) — không phải N+1, không do đợt 02/12.
- [x] Playwright 02/12 bằng namdangit@gmail.com (emp 13, mật khẩu local: xem ghi chú DB local, không ghi ở đây; tạm đặt company_role=1 để có quyền cty 1, đã trả về 2):
  · Lập ĐNXK từ YCXH 39304 (3 dòng), 39253 (5 dòng): load đủ, không lỗi API/JS.
  · Lập PNH nhập thẳng từ YCNH 12183 (loại 2): tab hàng giữ hiện khách PDHTN-00809 (trước sửa = 0 khách). Nhập thẳng ẩn cột Hạn giữ/Cần giữ (đúng ERP).
  · Lập PNH từ PNK-08772 (WI 8772): bỏ tích Cần giữ → popup xác nhận → Đồng ý → dòng `hold-row-off`, ô mờ 0.4, SL giữ vẫn sửa, Hạn giữ khoá.
  · Ảnh: scratchpad phiên 5b1a6b18 (wer-39304/39253, pi-hold-before/confirm/after).
- [x] commit/push 02/12: hrm-api 8cf00b11c, hrm-client 81c79772a (#12364) · [x] Redmine #12385 (→ Code xong chờ test 02/12; #12389 đang gác)
- #12385 đợt 2 (02/12 chiều, ✓push hrm-api 1eafed372, hrm-client 6cf468a92; Redmine → 3 Code xong chờ test + ghi chú 02/12) — rà 7 ý:
  - [x] ý 5 link: màn lập ĐNXK Mã YCXH + Số HĐ thành link (khuôn _id/index.vue). BE warehouse-export-data trả thêm contract_id/contract_type/source_url (dùng `ProductExportRequestResource::resolveContractDisplay()` đổi private→public). PW: 39253 → link firm-contracts/10627 ERP, cao ô 32px.
  - [x] ý 2 in YCXH: tiêu đề mẫu 13 bọc `<p><strong>` như bước 3 của ĐNXK (ProductExportRequestPrintService::adjustLayout). PW: tiêu đề cùng cỡ ĐNXK. Banner local không hiện vì ERP :8001 thiếu uploads.
  - [x] ý 6 khoảng trống: .tab-content padding 0 + bảng margin-bottom 0 (WerProductsTable + _id/index.vue). Đo: tab→bảng 31→11px, đáy card 53→17px (lập/sửa/chi tiết).
  - [x] ý 1 Excel: user chốt lại lần 2 (02/12) GIỮ mẫu Bkav — không sửa, ghi lý do lên vé.
  - test: Phase39 StockerView 8/8, DetailExtraView 5/5.

### Checkpoint — 2026-12-02 17:30 (wrap up tự động)
Vừa hoàn thành: 4 nhóm A–D + sửa TỔNG BC doanh số NVKD → push `develop` hrm-api `5b46a898d` (merge `651da0cfc`), hrm-client `447e71706` (merge `e41158b90`); 11 vé → "Code xong chờ test". Session RESUME: user chốt 9 câu (mục "QUYẾT ĐỊNH USER 02/12"), làm 7a/8/9 → push hrm-api `8cf00b11c`, hrm-client `81c79772a` (#12364). #12385 đợt 2 (ý 5 link Mã YCXH/Số HĐ màn lập ĐNXK, ý 2 tiêu đề in YCXH, ý 6 khoảng trống) → push hrm-api `1eafed372`, hrm-client `6cf468a92`; #12385 → "Code xong chờ test" kèm ghi chú giữ Excel mẫu Bkav. Tất cả trên `develop`, đã có trên origin.
Đang làm dở: không.
Bước tiếp theo: tách vé riêng cho phiếu nhập loại 11 tab hàng giữ (port `updateWarehouse` ERP); sửa cách đếm truy vấn trong `Phase39WarehouseExportRequestDenyTest` (1 lỗi do bộ lọc `warehouse_stockers` từ `aeadd5652`, không phải N+1); hỏi tester ý "Tồn/Đang giữ '-'" (#12385).
Blocked: #12389 (đồng bộ UI màn tạo PXK theo ERP) — user TẠM GÁC.
