# Đợt Redmine 03/12/2026 — vé Mới + Phản hồi (trừ #12389)

Nguồn vé: scratchpad `rm/v/<id>.txt` + ảnh `rm/v/img<id>/`. Vòng trước của các vé Phản hồi: `.plans/redmine-0212/plan.md`.

## Nhóm & vé

| Nhóm | Màn | Vé |
|---|---|---|
| A | ĐNXK `pages/finance/warehouse-export-requests` | #12399 (Mới) |
| B | YCXH `pages/finance/product-export-requests` | #12396 (Mới), #12382, #12369, #12386 (Phản hồi) |
| C | PXH `pages/finance/product-exports` tạo mới | #12395 (Mới), #12377, #12374 (Phản hồi) |
| D | Bán hàng mượn `borrow-sells`, `borrow-sell-requests` | #12393 (Mới), #12362, #12361, #12359 (Phản hồi) |
| E | Báo cáo: `sale/by-sales-staff-report`, `sale/bonus-contract-report` | #12394 (Mới), #12208, #12207, #12206 (Phản hồi) |

## STATUS
- [x] A · [x] B · [x] C · [x] D (đang sửa nhóm hàng HĐ hãng YCXBHM) · [x] E
- [x] Rà chéo + chạy test tuần tự (03/12 ~11:40: lint FE sạch; BE BorrowSell* + Draft 6 + Definition 5 + ContractMissingBase 5 ✓)
- [x] Commit/push develop 03/12: hrm-api 412a22c1f · hrm-client a6ac3b7e9 (CHƯA gop_db) → 16 vé Redmine "Code xong chờ test" + ghi chú (#12396 Excel, #12369 10px đã trả lời QA)

## D — kết quả (03/12, chưa commit)
- #12393: thêm lọc Trạng thái DS PXBHM (1 Đã duyệt/2 Chờ duyệt/3 Đang tạo/4 Không duyệt theo ERP); mọi '—' trong DS/chi tiết/form/popup/in PXBHM+YCXBHM → để trống; BE status_name đủ 4 giá trị. CSS cụm nút: local đã khớp human/nations, bundle dev đã có bản sửa (btn-compact) → QA tải lại.
- #12362 bug 3: như trên. Bug 2 "Lưu nháp": VƯỚNG — YCXBHM chưa có màn edit + API update (nút Sửa trỏ /edit không tồn tại); PXBHM không có trạng thái nháp; ERP không có → chờ quyết định.
- #12361: tổng trong tfoot + link chuẩn đã có trên dev; thêm text-nowrap cho link phiếu mượn.
- #12359: đúng logic ERP — thành tiền = giá × SL "Bán" theo phiếu xuất mượn nguồn; HĐ ảnh QA chưa chọn phiếu nguồn → 0. Thêm gợi ý + cảnh báo phiếu nguồn không có hàng thuộc HĐ. Local tạo thử OK: YCXBHM id 4441 (user 777, HĐ firm 24912, PYCXH-35438, SL 2 → 462,000). Local thiếu migration hrm_contracts.type → API contracts 500 (môi trường).

## B — kết quả (03/12, chưa commit, chỉ FE)
- #12396: Quay lại từ edit → danh sách; placeholder SL/ĐVT/km. Mục 3 Excel CHỜ CHỐT (file hiện tại = mẫu import Bkav, đã 2 lần chốt giữ) — đề xuất thêm nút "Xuất Excel phiếu" riêng (BillIncomeExport + EmbedsCompanyLetterhead).
- #12382: bỏ toast kép 403 (isToastedByInterceptor); link HĐ ở chi tiết qua utils/contract-link.js (HĐ hãng/SC-BH → ERP).
- #12386: bỏ hộp thanh toán, dòng tổng cuối bảng như PXH.
- #12369: CHỜ CHỐT — bảng in 10px = reportPrintStyle.js dùng chung (giống phiếu thu). (a) sửa dùng chung lên 12px, (b) inline 12px riêng YCXH trong ProductExportRequestPrintService::detailTableHtml().

## E — kết quả (03/12, chưa commit)
- #12394: BySalesStaffReportService::sortTree() sort phân cấp Phòng▸NV▸HĐ trước khi cắt trang.
- #12206: tiêu đề cột: từ cuối + icon thành khối nowrap (không bật nowrap cả tiêu đề vì quay lại thanh cuộn ngang ≤1440).
- #12207: đang tải giữ dòng cũ làm mờ, dòng TỔNG không ẩn, 3 cột chữ độ rộng % cố định.
- #12208: sort SQL toàn tập + export-rows kèm sort đã đúng; ảnh lỗi cache 16611 = quyền ghi storage/framework/cache trên server dev.
- Test: BySalesStaffSortTest 2, BySalesStaffReportApiTest 8, BonusContractReportServiceTest 14, BonusContractApiTest 12 ✓ (sửa assert '>-<' cũ: ô 0 để trống từ 21d3ab52c8).
- Phase39 RequestDeny 21 ✓ (test đã sửa), WarehouseExportHttpTest 4 ✓; PickWrite/StockerEdit skip vì DB local thiếu HĐ HRM 734.

## C — kết quả (03/12, chưa commit)
- #12374: nguyên nhân thật = YCXH 20/21 không ghi base_unit_id/base_unit_name/unit_coefficient (NULL) → product_export_details NOT NULL vỡ 1048. ProductExportService: thiếu thì suy từ product_units (is_base=1 / (product_id,unit_id)), nạp 1 lần. Tinker YCXH thử 40648 (còn trong DB local): Lưu nháp qua; Lưu vướng migration local is_contract_assembly.
- #12377: .fld-check flex:1 1 auto → checkbox Xuất thẳng căn giữa (168 vs 168); thêm placeholder.
- #12395: PXH chi tiết bỏ b-tabs, chia khối như màn tạo. Ảnh 16742 là form YCXH (Hình thức xuất/Cần lắp đặt: tạo = V2BaseSegmented, chi tiết = checkbox/radio) → CHỜ CHỐT.
- Test: ProductExportContractMissingBaseTest 5 ✓; OverLimitApi/PostingRegression lỗi CẢ KHI cất bản sửa (local thiếu migration root_contract_id, is_contract_assembly — ~20 migration pending); Phase39ProductExportDraft skip 33.

## Ngoài đợt — KHÔNG gộp commit
- warehouse-exports (PXK) pages + components/warehouse-export/ + utils/warehouse-export/ + WarehouseExportController + 3 test Phase39/WarehouseExportHttp (receiver_id): sửa 10:30–10:52 03/12 bởi phiên khác.

## Quyết định đã chốt (03/12)
- #12362: DỰNG Lưu nháp + màn Sửa YCXBHM (trạng thái nháp, API update, /edit; Sửa/Xoá chỉ với phiếu nháp của người lập).
- #12396 mục 3 Excel: GIỮ mẫu import Bkav, trả lời QA trên vé.
- #12369 cỡ chữ in: GIỮ 10px (khuôn chung reportPrintStyle.js), trả lời QA.
- #12395: màn TẠO/SỬA YCXH đổi "Hình thức xuất" → checkbox Xuất thẳng, "Cần lắp đặt" → radio Có/Không, giống màn chi tiết.

## #12362 + #12395 — kết quả (03/12, chưa commit)
- #12362: nháp = BorrowSellRequest::DANG_TAO (3, như ERP, #64748B). Store `is_draft` (chỉ HĐ bắt buộc); update() + PUT /{id} middleware `recordNotLocked:id,<Entity>` (423 khi không nháp/khác người lập); FE _id/edit.vue + nút Lưu nháp; ApprovalCenter definition: ngày gửi duyệt = lúc rời Đang tạo. Test BorrowSellRequestDraftTest 4 ✓. Chưa: checkPermission (store cũng không gate, catalog chưa có mã), approval-inbox:verify (local thiếu bảng approval_inbox_*), xoá phiếu (is_can_delete=false).
- #12395: ProductExportRequestForm.vue nhánh HĐ 20/21 → checkbox + radio như chi tiết; CSS scoped căn tâm 0px. Chưa kiểm màn sửa loại HĐ (không có phiếu nháp).
- Chốt thêm (03/12): PUT YCXBHM giữ không mã quyền (như store) · cho XOÁ phiếu nháp của mình (đang làm) · migrate DB local.
- Migrate local erp_hrm_check xong (~60 migration). Seed `2026_11_09_000003_seed_default_personal_todo_lists` vỡ vì 6 user có 2 dòng "Mac dinh" → chạy tay (chỉ đổi MIN(id)/user) + ghi migrations. Sau migrate: BorrowSellRequestDefinitionTest 5 ✓, approval-inbox:verify borrow_sell_request chênh 0, ProductExportPostingRegressionTest ✓; ProductExportOverLimitApiTest 3 lỗi CÓ SẴN (vẫn lỗi khi cất bản sửa C: 200 thay vì 403/404).
- #12362 Xoá nháp: canDelete()=canEdit(); DELETE /{id} + recordNotLocked; service destroy() lockForUpdate + chặn nếu có chứng từ con + xoá bảng con + logCatalogDelete; FE nút Xóa DS + footer chi tiết ($confirm, xong về DS). Draft test 6 ✓, Playwright ✓ (phiếu thử 4593/4594 đã xoá sạch).
- Phiên khác commit 3814dfb34 / 5da5b2bcad (11:07) = PXK; trong đó có đổi chữ nút ĐNXK "Gửi thủ kho"→"Lưu và gửi" ở create.vue/_id/edit.vue. Phần #12399 của nhóm A vẫn CHƯA commit.
- Ngoài đợt thêm (phiên khác, 11:34): MasterData Product* (4 file BE + test), components/product/ProductListPage.vue, utils/product-list-screens.js — KHÔNG gộp.
- ProductExportOverLimitApiTest 3 lỗi = LỖI FIXTURE TEST, code đúng: (1) vai trò test tạo không ghi roles.company_id — PermissionChecker chỉ tính vai trò có roles.company_id = cty đang thao tác; (2) lấy permission theo tên ra dòng cũ 1572/1573 (code NULL) thay vì 1209271/1209272. Sửa fixture → 6 ✓. Kiểm bằng tinker: nhân viên thật có vai trò gắn 1209272 → isCurrentEmployeeHasPermission theo tên/mã đều true.
- Kiểm trình duyệt (03/12 chiều):
  - #12399 ĐNXK Kế toán kho ✓: Sửa/Hủy đúng quyền, cờ DS khớp chi tiết 12 phiếu. Chưa kiểm được Tạo PXK/điều chuyển/Từ chối (cần thủ kho). 2 cảnh báo Vue ngoài vé (sortDirection '' ở DS; prop `errors` WerProductsTable trùng vee-validate) — chờ user.
  - #12395 sửa YCXH loại HĐ ✓ (phiếu 35674, đã trả dữ liệu): checkbox/radio thẳng hàng, Lưu nháp 0/0→1/1 vào DB. Lần lưu ngược về 0/0 bị 423 "Có hàng mượn quá hạn" (lớp chặn hàng mượn, không phải form). Chi tiết loại 14 không tải xong ở local.
  - "Vượt số lượng còn" khi sửa 35674 KHÔNG phải lỗi: màn Sửa truyền excludeRequestId (Controller:2146); dòng HĐ 321 qty_needed 3 đã bị phiếu 35675 (status 9, chưa hủy) yêu cầu đủ 3.
  - #12362 Lưu và gửi duyệt từ /edit ✓ (status 2, có trong approval_inbox, Sửa/Xóa ẩn cả DS + chi tiết; phiếu thử 4690 đã xoá). Lỗi tìm thêm: "Chọn nhóm hàng hóa" HĐ hãng không lưu (FE gửi firm_tab_ids, BE chỉ ghi borrow_sell_request_tabs khi có `tabs`) → ĐÃ SỬA theo ERP (FE gửi `tabs` như ERP BorrowSellRequest.blade.php:296-297; BE syncTabs xoá-ghi lại; TabProduct tự tra product_export_request_detail_id như ERP; SourceService tab_options = toàn bộ tab HĐ, lọc Nhóm VAT). Draft test 7 ✓ (thêm ca đổi nhóm), Playwright HĐ 3 nhóm ✓, phiếu thử 4742 đã dọn. Nhóm không có hàng nào thì không lưu được (rule tabs.*.products min:1 giống ERP) — giữ như ERP.
- 2 cảnh báo Vue ĐNXK (user chốt sửa, 03/12): (1) index.vue `:sortDirection="filters.sort_dir || 'desc'"` — V2BaseDataTable validator chỉ nhận asc/desc, '' lúc chưa sort; payload API không đổi. (2) WerProductsTable prop `errors` → `fieldErrors` (vee-validate tự gắn `errors`), create.vue + _id/edit.vue truyền `:field-errors`. Playwright ✓ (script node, MCP treo do RAM): DS ĐNXK 0 cảnh báo sortDirection; Sửa 31109 0 cảnh báo prop, fieldErrors cùng tham chiếu errorFields cha, lỗi stock.* đẩy từ cha hiện dưới tên hàng. Cảnh báo sortDirection thật ra ở DS YCXH (product-export-requests/index.vue:56) → sửa cùng kiểu, kiểm trang 1+2: 0 cảnh báo. ~10 màn khác (transport, sale/inland-order-requests, approval-center/inbox…) cùng pattern — KHÔNG đụng (ngoài đợt).

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: 16 vé (#12399 #12396 #12382 #12369 #12386 #12395 #12374 #12377 #12393 #12362 #12361 #12359 #12394 #12206 #12207 #12208) — ✓push develop hrm-api `412a22c1f` (gồm sửa test Phase39WarehouseExportRequestDenyTest), hrm-client `a6ac3b7e9`; Redmine → "Code xong chờ test". DB local đã migrate (~60 migration).
Đang làm dở: không (phản hồi mới các vé #12377/#12386/#12389 chuyển sang đợt `redmine-0312-chieu`).
Bước tiếp theo: cherry-pick lên gop_db; #12389 làm ở đợt chiều.
Blocked: không.
