# Plan — Báo giá GAP 0308 (@cuong61n)

## Phase 1 — Các mục sửa được ngay
- [x] BE+FE: Nhu cầu khách hàng (chọn nhiều danh mục ERP customer_demands, bắt buộc khi gửi duyệt, lịch sử, đồng bộ ERP)
- [x] BE+FE: Địa chỉ giao hàng (bắt buộc khi gửi duyệt) + đồng bộ ERP dùng giá trị này
- [x] BE+FE: File đính kèm báo giá (files table=quotations, description 'Tài liệu đính kèm')
- [x] FE: Chuyển khối File đính kèm lên ngay dưới Thông tin chung (màn Sửa/Tạo + Chi tiết)
- [x] BE: Tính lại ngày hiệu lực báo giá lúc phê duyệt cuối (selfApprove/tpApprove cấp 2/bgdApprove) — GAP dòng 16
- [x] FE: cột Ảnh + Thời gian bảo hành trên lưới báo giá (form + chi tiết)
- [x] FE: nhãn "Có tính doanh thu / Không tính doanh thu" ở dịch vụ & chi phí
- [x] BE+FE: cột "Báo giá" ở danh mục Hàng hóa dự án (ẩn mặc định, có xuất Excel)
- [x] FE: ô "Chọn báo giá đã có" ở màn tạo mới (dùng luồng copy-draft)
- [x] Ghi chú kết quả vào file Excel tải về (nay gộp vào `GAP_baogia_qlda_erp_ghichu_2710_v11.xlsx`)
- [ ] User test UI + commit/push gop_db (migration 2026_10_26_000001 + route mới → prod phải route:cache)

## Phase 1b — Chương trình khuyến mại (port ERP)
- [x] BE: migration 2026_10_26_000002 + Entity `quotation_promotions`
- [x] BE: QuotationPromotionService (danh sách CT áp dụng, catalog, tính/validate, lưu, hàng tặng gộp, payload ERP)
- [x] BE: endpoint promotion-categories (list + detail), gắn create/update/submit/destroy/detail/history/sync
- [~] ~~BE: fix đồng bộ ERP (vat_percent null, 200 success=false)~~ + ~~ERP nhận combo_categories/promotions~~ — GỠ 27/10 (không đồng bộ ERP nữa)
- [x] FE: utils/quotationPromotion.js + QuotationPromotionSection / GiftTable / PickerModal, gắn edit.vue + index.vue
- [x] Test: PHPUnit 10 case tính, API 29 case, phạm vi 12 case, gửi duyệt hết hạn, đồng bộ ERP thật, JS 20 case, Playwright UI
- [x] Ghi chú lại dòng 34/46 file Excel

## Phase 2 — Chờ chốt nghiệp vụ (xem cột E file Excel)
- [x] 27/10: tải lại sheet khách sửa (gộp 4 loại BG ERP → 2), đọc code ERP, ghi đánh giá + câu hỏi vào `GAP_baogia_qlda_erp_ghichu_2710_v11.xlsx` (bản cuối, các bản cũ đã xoá 28/10); đọc lại ghi chú khách + câu user đã trả lời → bản `_v6.xlsx` hết câu hỏi (tạo hợp đồng + TSKT chính để sau) (sheet Cau_hoi_cho_khach), 22 mục đã chốt (nhu cầu KH: chọn 1; BOM mẫu làm giống báo giá mẫu ERP – màn riêng, quyền "Quản lý BOM mẫu", dùng chung) (sheet Da_chot)
- [ ] Loại báo giá (1)/(2) · Báo giá mẫu/Dữ liệu mẫu · BOM mẫu · GG theo phòng · Hàng tự khai thác · Hỏi giá · quyền lập HĐ · tồn "Có thể LR/Đang giữ" · tuỳ chọn In · cột Ảnh/Bảo hành lưới BOM

## Phase 3 — Làm hết mục đã chốt (file `_v6.xlsx`, 27/10)
Sao lưu sau mỗi task: `backup/backup.sh` (worktree gop_db dùng chung nhiều phiên).
- [x] 1. BE+FE dòng 13: Nhu cầu KH đổi từ danh mục ERP sang nhu cầu meeting, chọn 1; có dự án → lấy theo dự án, khoá; không dự án → bắt buộc khi gửi duyệt
- [x] 2. FE dòng 28/63: lưới BOM thêm cột Ảnh + Bảo hành; cột "Có/Không tính doanh thu" ở popup dịch vụ + lưới BOM
- [x] 3. FE dòng 57: nút "Hỏi giá" (hàng ERP giá ≤ 1,000đ) ở lưới báo giá + BOM → mở /sale/price-asking-requests/add?product_ids=
- [x] 4. BE+FE dòng 30: tồn "Có thể bán (theo công ty) / Có thể LR / Đang giữ" ở popup chọn hàng + lưới báo giá + lưới BOM (cách tính ERP)
- [x] 5. BE+FE dòng 22/26/60: ô "Báo giá mẫu" (project_quotations is_template) + "Dữ liệu mẫu" (quotation_templates) đọc từ ERP, chọn thì thay hết
- [x] 6. FE dòng 45–49: dòng cộng nhóm + tab Tổng hợp theo VAT (báo lỗi cùng mã khác VAT) + dòng tổng các tab như ERP
- [x] 7. BE(+ERP) dòng 58: loại hàng "Hàng tự khai thác"; hàng tạm vào danh mục mang loại này; popup chọn hàng lọc theo loại + hiện người tạo
- [x] 8. BE+FE dòng 56: tuỳ chọn in như ERP + cột Định mức đàm phán + ẩn/hiện cấp nhóm + ẩn/hiện phần báo giá nguồn
- [x] 9. BE+FE dòng 27/59: màn BOM mẫu + quyền "Quản lý BOM mẫu" + chọn mẫu ở tạo BOM / tạo báo giá
- [x] 10. Ghi kết quả từng mục vào file Excel (`_v7.xlsx`, sheet Ket_qua_27_10 + cột E)

### Checkpoint — 2026-10-28 (nhu cầu cho báo giá có dự án + thanh tải)
Vừa hoàn thành: báo giá CÓ dự án cũng chọn nhu cầu meeting (điền sẵn nhu cầu dự án, đổi được, bắt buộc khi gửi duyệt), nhãn nhu cầu kèm mã meeting + ngày; thanh tải Nuxt ($safeLoading) khi chọn Báo giá mẫu / BOM mẫu / Dữ liệu mẫu / Chọn báo giá đã có / Dự án / BOM tổng hợp / BOM mẫu (màn BOM). Test: API 63/63, UI 58/58, bổ sung 19/19, ERP 1,093/1,093. File `_v10.xlsx`.
Đang làm dở: —
Bước tiếp theo: user test tay → xin phép commit 3 repo.
Blocked: chờ user chốt có lọc nhu cầu theo loại/trạng thái meeting (chỉ "Giới thiệu sản phẩm" đã hoàn thành) không.

### Checkpoint — 2026-10-28 (dữ liệu + hướng dẫn test tay)
Vừa hoàn thành: user chốt (a) xoá BOM mẫu khi chưa khoá, (b) không gắn lại Hàng tự khai thác cho hàng tạm cũ. Bộ dữ liệu test [TEST] (`e2e-p3/seed_test_data.py`), test bổ sung `run_extra.py` 15/15; chạy lại API 58/58, UI 58/58, PHPUnit hàng tạm 17/17. DB local chạy 2 migration team còn thiếu (2026_10_24_000001/2). File `_v9.xlsx`: sheet Huong_dan_test + Du_lieu_test.
Đang làm dở: —
Bước tiếp theo: user test tay theo Huong_dan_test → xin phép commit 3 repo.
Blocked:

### Checkpoint — 2026-10-27 (Phase 3 – bổ sung + e2e)
Vừa hoàn thành: màn Chi tiết báo giá thêm 3 cột tồn + cộng tiền nhóm; BOM mẫu thêm Xuất Excel / Tuỳ chỉnh cột / Lịch sử thay đổi. E2E: API 58/58, Playwright UI 58/58, ERP parity "Có thể LR" 1,093/1,093 (script `e2e-p3/`). File kết quả `_v8.xlsx`.
Đang làm dở: —
Bước tiếp theo: user test tay :3002 → xin phép commit 3 repo.
Blocked: chờ chốt điều kiện xoá BOM mẫu; có gắn "Hàng tự khai thác" cho hàng tạm cũ không.

## Phase 5 — Sửa ô "Số lần nhận" CTKM (11/11/2026) — @cuong61n
Nguồn: chị Lệ báo BG-2026-00496 nhập 22 vào "Nhận" dòng 1 thì "SL được tặng" nhảy 22 → 44, dòng 2 về 0, không báo lỗi.
- [x] 11/11 Điều tra: tái hiện trên cổng hrm-crm (bỏ tick "Chỉ hiện mã có hàng trong báo giá" + SL mua 100) đúng 44/0; nguyên nhân: "Nhận" là số LẦN (mốc 9 → trần 11), hai dòng dùng chung quỹ 100 xô, FE không chặn vượt trần. ERP kẹp tự động về trần.
- [x] 11/11 FE `utils/quotationPromotion.js`: trần `max_select_qty` tính từ quỹ trừ phần dòng khác (đứng yên khi nhập vượt), thêm `selectQtyError`, `hasFormatError` chặn lưu khi vượt trần.
- [x] 11/11 FE `QuotationPromotionGiftTable.vue`: nhãn "Số lần nhận" + icon ⓘ (b-popover info-popover), placeholder "Tối đa N", báo đỏ "Tối đa N lần".
- [x] 11/11 Kiểm bằng hàm tính (node): nhập 5/11 hợp lệ; 12 và 22 báo "Tối đa 11 lần", SL được tặng giữ 22; hasFormatError 22 = true. CHƯA test UI (cổng dev chưa có code mới) — chờ user quyết có test không.
- [x] 11/11 FE `QuotationPromotionSection.vue`: màn Sửa bỏ ô tích "Chỉ hiện mã có hàng trong báo giá", luôn chỉ hiện mã có hàng trong báo giá (hàng đã nhập SL mua rồi bị xoá khỏi báo giá vẫn hiện để thấy lỗi); màn Xem giữ ô "Chỉ hiện mã đã áp dụng". BE vẫn chặn lúc lưu (`QuotationPromotionService.php:497`). Script `e2e-km/run_ui.py` dòng 88-97 còn click ô tích cũ → cần cập nhật trước khi chạy lại. CHƯA test UI.
- [x] 11/11 Đã push `develop` (333a6ecf6) + merge develop vào `gop_db-xuat-hang-cha-con` (ca3202c12, 90 commit develop kéo theo, API chưa merge) + build hrm_crm xong (script server khai nhánh rbac nên chạy bản sao đổi BRANCH_NAME).
- [x] 11/11 Kiểm Playwright trên hrm_crm (BG-496, bản nháp không lưu): nhãn "Số lần nhận" + ⓘ, placeholder "Tối đa 11", nhập 11 hợp lệ (SL nhận 22), nhập 22 báo đỏ "Tối đa 11 lần" và SL được tặng đứng yên 22, ô tích lọc mã đã biến mất ở màn Sửa.
- Ghi chú trả lời chị Lệ: lỗi đỏ ở ô SL mua xô 18L "Hàng ENEO-700-V5262 không có trong báo giá" là đúng — báo giá phải có dòng xô 18L trước.

## Phase 6 — Chỉnh UI CTKM: thành tab ngang cấp "Chi tiết sản phẩm" (24/11/2026)
Nguồn: user 24/11 "Đưa toàn bộ phần áp CTKM thành 1 tab ngang cấp tab thể hiện hàng hoá, dịch vụ". Chốt: 2 tab, làm cả màn Sửa + Xem,
code CHUNG nhánh HĐ `gop_db-hd-dong-nhat-bg` (worktree wt-hd-giam-gia, chưa commit). Dữ liệu test: rehearsal BG-2026-03530 (id 4048,
"[TEST KM]", KH 18002, 4 hàng + 2 DV, CT 506 + 503) — tạo qua API 24/11.
- [x] FE `QuotationPromotionSection.vue`: prop `embedded` (bỏ dòng tiêu đề thu gọn khi nằm trong tab)
- [x] FE `quotations/_id/edit.vue`: dòng tiêu đề "Chi tiết sản phẩm" → V2BaseTabNavigation (copy pattern tab HĐ `contracts/_id/edit.vue:289` + `contract-form.scss:275`) [Chi tiết sản phẩm | Chương trình khuyến mại (n)]; tab KM đỏ khi còn lỗi KM; nút Thêm nhóm/Xuất/Import chỉ ở tab 1; v-show giữ state; `scrollToFirstError` tự mở tab chứa ô lỗi (+ bắt `.qp-section .v2-error`); bỏ khối KM cũ dưới Tổng hợp giá trị
- [x] FE `quotations/_id/index.vue`: như trên (tab KM chỉ đọc)
- [x] Playwright MCP đo: thanh tiêu đề 45 → 43px, tab + nút cùng tâm; bẫy: `d-flex` (!important) đè `v-show` ⇒ cụm nút dùng `v-if`; tabs-nav có lề 5.6/8px ⇒ `.q-tabs { margin: 0 }`
- [x] e2e mới `e2e/tests/assign/quotations-promotion-tab.spec.ts` (T1–T4) 4/4; sửa `bao-gia-bom-tu-chua.spec.ts` (tiêu đề = nhãn tab đang chọn, bỏ nút tab khỏi danh sách nút để vẫn so mốc cũ)
- [x] Chạy bộ e2e màn báo giá trên :3060/:8060 rehearsal: promotion-tab 4/4 · bao-gia-bom-tu-chua 9/9 (bỏ ca so mốc) · create-contract-vnd 2/2 · temp-product-gallery 2/2 · quotation-unpriced-warning 3/3 · product-picker-filters 4/12
- [x] 24/11 FE `edit.vue`: Mã báo giá · Báo giá mẫu · BOM mẫu xếp 2 cột (hàng 1: Mã | Báo giá mẫu; hàng 2: BOM mẫu | Chọn báo giá đã có khi Tạo mới, Sửa thì trống) thay cho 2 ô mẫu trải 100% — đo DOM: ô mẫu theo đúng lưới cột MST/Email (trái 801px, phải 328px). Báo giá từ BOM / không quyền sửa: giữ như cũ
- [x] 24/11 FE `edit.vue`: BOM mẫu lên nửa phải dòng Dự án khi nửa đó trống (Sửa, không Giải pháp) ⇒ Sửa: [Mã | Báo giá mẫu] [Dự án | BOM mẫu]; Tạo mới: [Mã | Báo giá mẫu] [BOM mẫu | Chọn báo giá đã có] [Dự án | BOM tổng hợp]; có Giải pháp: BOM mẫu dòng riêng. Đo DOM cả Sửa + Tạo mới: mọi dòng đủ 2 cột
- Lỗi 500 `assign/bom-templates/options` (toast "Lỗi máy chủ") trên rehearsal: bảng `bom_templates` chưa có — migration `Modules/Assign/Database/Migrations/2026_10_27_000001_create_bom_templates_tables.php` chưa chạy trên hrm_erp_rbac_rehearsal (chỉ tạo 4 bảng mới, có guard hasTable). 24/11 user cho chạy ⇒ ĐÃ CHẠY riêng bằng --path (batch 475) + tạo BOM mẫu test BMM-2026-00001 "[TEST] BOM mẫu dầu nhớt CK4" (id 1, qua BomTemplateService::store, người tạo NV13 — NV13 không có quyền "Quản lý BOM mẫu" trên rehearsal, KHÔNG cấp thêm). Đo: hết toast lỗi, ô BOM mẫu có 1 lựa chọn
- [x] 24/11 FE: "Tổng hợp theo VAT" thành tab GIỮA [Chi tiết sản phẩm | Tổng hợp theo VAT (số mức) | Chương trình khuyến mại] ở Sửa + Xem; `QuotationVatSummary` prop `embedded`: mỗi mức VAT 1 tab con `V2BaseMiniTab` ("VAT 8%" + số mặt hàng), chỉ hiện bảng mức đang chọn (mức biến mất ⇒ về mức đầu); bỏ khối cũ dưới bảng. Panel dùng v-if (thanh tab con đo vị trí lúc hiện). Đo DOM: giả lập 2 mức VAT trong bộ nhớ trang ⇒ 2 tab con, đổi tab con ra đúng bảng + 3 dòng tổng, viên chọn nằm đúng tab, tab con thẳng mép bảng (left 98)
- [x] 24/11 Toast "Lỗi máy chủ" màn Sửa (user báo): KHÔNG do code báo giá — 2 API header 500 vì rehearsal thiếu bảng: `timesheet/notifications/mute` (notification_mutes), `assign/chat/unread-count` (chat_*/workspaces). User chọn chạy cả chuỗi 14 migration Chat/thông báo 13–24/11 vào hrm_erp_rbac_rehearsal, chạy lẻ --path: workspaces, workspace_members, chat_tables, add_description_to_workspaces, add_workspace_to_tasks, chat_message_hides, add_apply_period_to_self_notifications, chat_message_links, notification_mutes, add_workspace_id_to_meetings, chat_bug_report_settings, add_source_unique_to_workspaces, add_mention_all_to_chat_messages, add_workspace_id_to_issues. Đo lại: 0 request lỗi, 0 toast, console 0 lỗi (lượt đo trước báo "hết toast" là sai — đo quá sớm). Rehearsal còn 62 migration chờ, không đụng
- [x] 24/11 FE Thông tin chung chia 3 CỘT (user chốt thứ tự "theo nhóm"; Sửa + Tạo mới + Xem): đổi `<table class="info-table">` 4 cột → lưới CSS `.q-info-grid` (3 × [nhãn 138px | giá trị]); ô ẩn theo điều kiện tự dồn; nội dung từng ô giữ nguyên (script trích từ bảng cũ). Sửa: Mã·Báo giá mẫu·BOM mẫu / Dự án·Khách hàng·Nhóm ngành / MST·Địa chỉ·SĐT / Người liên hệ·Email·Nhu cầu / Địa chỉ giao·Giao hàng·Hiệu lực / Loại tiền·Bảng giá·Bảo hành. Xem: hàng 1 = Mã·Ngày lập·Người lập, Bảng giá tách khỏi ô Loại tiền tệ, Ghi chú yêu cầu trải hết hàng. Người liên hệ mở "Thêm nhanh liên hệ" ⇒ ô trải hết hàng. Đo: Sửa 420→255px (6 hàng), Tạo mới 7 hàng (ô cuối trống), Xem 215px, BG BOM #3 Xem 9 hàng / Sửa 7 hàng; 0 nhãn/ô tràn. Bản trước khi đổi: scratchpad edit.vue.before-grid / index.vue.before-grid
- [x] 24/11 FE (Sửa + Xem): File đính kèm thành tab CUỐI [Chi tiết sản phẩm | Tổng hợp theo VAT | CTKM | File đính kèm (n)] — bỏ khối dưới Thông tin chung; FileAttachmentTable (dùng chung) KHÔNG sửa: slot #title rỗng + CSS cục bộ `.q-file-panel ::v-deep .tp-card` bỏ khung; tab File đỏ khi lỗi `attachments.*`, scrollToFirstError bắt `[data-tab-panel="files"] .v2-error`. Nút trên thanh tab chỉ còn icon vuông 30px + `v-b-tooltip` delay show 1000ms (`tooltipTip()`), có aria-label. Đo: thanh tab 43px, nút cùng tâm tab; hover 0.5s chưa có tooltip, 1.3s hiện "Xuất Excel"; tab File không còn nút của tab 1
- [x] 24/11 (user cho sửa component dùng chung) `components/FileAttachmentTable.vue`: prop tuỳ chọn `compactHeader` (mặc định false ⇒ 15 màn khác không đổi): ẩn dòng tiêu đề thẻ (tên + "N file" + Thêm file), nút "+" chỉ-icon 24px (`data-test="fat-add"`, v-b-tooltip delay 1000ms "Thêm file") sau chữ "Tên tài liệu"; câu dòng trống theo chế độ. Báo giá Sửa + Xem bật `compact-header` (bỏ slot #title rỗng). Đo: header 0, nút trong ô tiêu đề cột cách chữ 6px, bấm thêm được dòng, tooltip 0.5s chưa / 1.3s có; Xem: không nút, câu "Chưa có tài liệu đính kèm."; màn Meeting tạo mới (không bật prop) vẫn đủ header "0 file · Thêm file"
- [x] 24/11 FE (Sửa + Xem, CSS cục bộ màn báo giá — không sửa thêm component chung): tab File: cột Tên tài liệu 45% / File đính kèm 30% (trước 180px / ~1000px) ⇒ đo 627px / 418px, ô nhập tên 607px; bảng Tổng hợp giá trị: cột Nhóm chi phí nowrap (`.summary-breakdown-table` Sửa, `.breakdown-summary-table` Xem) ⇒ 5 dòng đều 1 dòng chữ (Tổng giá trị báo giá 51→31px; dòng IV cao 46px do ô nhập, chữ 1 dòng)
- [x] 24/11 FE (Sửa + Xem): cột Mã (hàng cha, con, dịch vụ) `td.q-code-cell` nowrap ⇒ mã dài "DV-BG-2026-03530-001", "ENEO-408-V5073:01" 1 dòng (cột 142px); tên tab ngắn: Chi tiết (BOM: "Chi tiết — sửa giá") / Tổng hợp theo VAT / CTKM / Files ⇒ thanh tab 468px. e2e khi chốt: đổi nhãn tab trong spec (`Chi tiết sản phẩm` → `Chi tiết`, `bao-gia-bom-tu-chua` title "Chi tiết sản phẩm — sửa giá" → "Chi tiết — sửa giá")
- [x] 24/11 user "kết thúc phiên ⇒ commit + merge": client `fb78fa904` (nhánh gop_db-hd-dong-nhat-bg) ⇒ merge gop_db-xuat-hang-cha-con client `63b15ef04` (CHƯA push). Server 3060/8060 đã tắt
- [x] 24/11 e2e đã chạy (user "chạy bộ e2e") + push gop_db-xuat-hang-cha-con — kết quả ghi ở `.plans/hop-dong/plan.md` (mục "e2e 24/11 sau commit"); còn chụp lại mốc bao-gia-bom-tu-chua (MOC=1, chờ user)
- Ghi nhận ngoài luồng (CHƯA sửa, lỗi có từ trước):
  - `bao-gia-bom-tu-chua` ca "Số đo khớp mốc": mốc `fixtures/bao-gia-bom-moc.json` (22/11) thiếu dòng "Nhóm ngành" do commit 359492ca6 thêm ⇒ cần chụp lại mốc (MOC=1) trên code gốc
  - `product-picker-filters-ui` lỗi thời với popup chọn hàng hiện tại: ca "bố cục: 1 tag" (178 ≠ 136) và "mẫu MISA" (màu header) TRƯỢT Y HỆT trên edit.vue bản HEAD; ca "nút ẩn/hiện cây catalog" cũng trượt (chưa so với bản gốc); 6 ca sau chưa chạy

## Phase 4 — Đẩy code + lên dev (30/10/2026) — @cuong61n
- [x] 30/10 Gom file báo giá (Phase 1/1b/3) thành nhánh `feature/quotation-gap-0308` dựng từ `origin/gop_db`, không gồm file của phiên khác đang sửa trong worktree (Rank, phiếu công tác, meeting, quyết định nhân lực) — đã push 3 repo: hrm-api 196b0ccdd, hrm-client ca8b12874, TanPhatDev 51664d41c
- [x] 30/10 Merge vào nhánh dev: hrm-api `develop` 80337359a, hrm-client `develop` 4e2a3e1fc (gỡ conflict nối 2 bên: ProductPickerRequest `product_cate`+`stock_company_ids`, ProductExportService `updater_name`+`note`, product-list-screens cột `updater_name`+`LINKED_COLUMNS`), ERP `develop_02` 9330af057 (không conflict)
- [x] 30/10 ERP dev (dev-erp.dnsmedia.vn) đã git pull develop_02
- [x] 30/10 Dọn worktree gop_db-api/gop_db-client: gỡ file báo giá đã nằm trên nhánh feature (so hash từng file), file của phiên khác đã có trên origin/gop_db ⇒ kéo worktree về khớp origin/gop_db (api a3321d08e, client 56d488304), git status sạch cả 2; ERP TanPhatDev sạch
- [x] 30/10 HRM dev: chạy `~/build_tpe.sh` (migrate 2026_10_26_000001/000002, 2026_10_27_000001 + seeder quyền + route:cache + build FE) — xong
- [x] 30/10 Test lại trên cổng dev: bộ e2e chạy được 2 môi trường (`E2E_ENV=dev`; `seed_dev.py` dựng dữ liệu [TEST] trên hrm_erp_test: KH 232834, dự án [TEST] 491 nhân bản dự án 489 với Sale = namdangit, báo giá 422/423/424/425, nhu cầu 533–536, BOM mẫu 1/2, BOM nháp 31, hàng tự khai thác 52061/52062; cấp quyền "Quản lý BOM mẫu" cho vai trò Super admin công ty 1 trên dev). Kết quả: API 64/64, UI 58/58, bổ sung 22/22, KM dev (CT 506, KH 18002, BG 433) 13/13
- [x] 30/10 Bỏ bắt buộc "Nhu cầu khách hàng": FE bỏ * + bỏ chặn khi Gửi duyệt (edit.vue), BE bỏ chặn trong `QuotationService::assertSubmittable` — commit trên feature/quotation-gap-0308: api e400fa09a, client 89ba441c7 — đã push + merge develop (api 9481bb6a1, client bed7c13bd), build dev lại; e2e sửa ca kiểm tương ứng
- [x] 30/10 Khách chốt lại Nhu cầu KH: báo giá độc lập chọn nhu cầu thu thập từ meeting; báo giá từ dự án TKT KẾ THỪA nhu cầu chọn ở màn tạo dự án, KHÔNG cho đổi. BE: `resolveDemandId` có dự án ⇒ luôn lấy nhu cầu gắn với dự án (bỏ qua giá trị FE gửi), mỗi lần lưu báo giá dự án tự lấy lại; `customer-demand-options` có project_id chỉ trả nhu cầu của dự án; DetailQuotationResource trả nhu cầu dự án (cả bản ghi cũ lưu lệch) + cờ `customer_demand_locked`. FE: ô khoá khi có dự án, placeholder "Dự án chưa gắn nhu cầu khách hàng". Commit api 2b1f28006, client e869b2a25 (chưa push). e2e sửa: gửi nhu cầu khác/KH khác ⇒ vẫn lưu nhu cầu dự án, dự án chưa gắn nhu cầu ⇒ trống không lỗi, UI ô khoá

### Checkpoint — 2026-10-27 (Phase 3)
Vừa hoàn thành: 9 việc Phase 3 (nhu cầu meeting, cột Ảnh/Bảo hành/tồn BOM, Hỏi giá, tồn 3 cột, Báo giá mẫu + Dữ liệu mẫu, Tổng hợp VAT + cộng nhóm, Hàng tự khai thác (sửa cả ERP 7 file), tuỳ chọn in, màn BOM mẫu + chọn mẫu ở BOM/báo giá). Test API + Playwright :3002.
Đang làm dở: —
Bước tiếp theo: user test tay :3002 → xin phép commit 3 repo (hrm-api, hrm-client, TanPhatDev). Deploy: migrate (2026_10_26_000001 đổi cột customer_demand_id, 2026_10_27_000001 bom_templates), seeder quyền "Quản lý BOM mẫu", route:cache.
Blocked: chờ user chốt: điều kiện xoá BOM mẫu; có gắn "Hàng tự khai thác" cho hàng tạm cũ không.

### Checkpoint — 2026-10-26 (KM)
Vừa hoàn thành: Phase 1b Chương trình khuyến mại (BE+FE+ERP) + test.
Đang làm dở: không.
Bước tiếp theo: user test UI :3002 (CT 482 đang gia hạn tạm tới 31/12/2026 ở DB local, BG test BG-2026-00123 id 214) → commit/push 2 repo (hrm-api, hrm-client) khi được duyệt; deploy chạy migration 2026_10_26_000002 + route:cache.
Blocked:

### Checkpoint — 2026-10-26
Vừa hoàn thành: Phase 1 (BE+FE) + test API (validate, chặn gửi duyệt đúng thứ tự, lịch sử, files) + PHPUnit Quotation 11/11.
Đang làm dở: không.
Bước tiếp theo: user test UI tại :3002 → commit/push.
Blocked: các mục Phase 2 chờ user chốt.

### Checkpoint — 2026-10-26 (e2e KM + đối chiếu ERP)
Vừa hoàn thành: test e2e luồng KM, script lưu ở `e2e-km/` — FE vs JS ERP 750/750 bộ số ngẫu nhiên; BE vs ERP 750/750 (285 ca nhập vượt BE chặn đúng lúc ERP tự kéo về); phạm vi CT 510 tổ hợp (NV × KH × bộ lọc + chi tiết) khớp ERP; UI HRM 42/42; đồng bộ ERP (BG 50435) — DB + màn Xem/Sửa ERP khớp HRM 7/7. File giải thích luồng: `Luong_CTKM_ERP_va_HRM.xlsx`.
Đang làm dở: —
Bước tiếp theo: user test tay; xin phép commit 3 repo; trả hạn CT 482 về 2026-09-30 sau khi test tay.
Blocked: nút "Đồng bộ lại" (retry-sync) team đang tạm tắt (fa9e461dc) — đồng bộ chỉ chạy tự động sau duyệt cuối.

### Checkpoint — 2026-10-27 (đánh giá file GAP bản khách sửa)
Vừa hoàn thành: đánh giá lại toàn bộ sheet bao_gia_QLDA_0308 theo code ERP; file `GAP_baogia_qlda_erp_ghichu_2710_v11.xlsx` (bản cuối, các bản cũ đã xoá 28/10).
Đang làm dở: —
Bước tiếp theo: không còn câu hỏi khách (`_v6.xlsx`), bắt đầu làm; các mục tự làm được không cần hỏi: cột Ảnh/Bảo hành lưới BOM, cột có/không tính doanh thu ở popup dịch vụ + lưới BOM, nút Hỏi giá (≤ 1,000đ), cột tồn kho 3 cột, dòng tổng hợp + tuỳ chọn in như ERP, mẫu báo giá đọc từ ERP, loại "Hàng tự khai thác".
Blocked: Nhu cầu KH (dòng 13) khách muốn bỏ danh mục ERP đã làm 26/10 — chờ trả lời H7–H9.
Định hướng 27/10: báo giá dùng hẳn trên HRM, KHÔNG đồng bộ sang ERP (sau này bỏ ERP) → user chốt: đồng bộ cũ đang lỗi thì kệ (không sửa, không tắt); đã gỡ toàn bộ sửa đổi đồng bộ 26/10 (HRM QuotationErpSyncService về bản gốc, xoá erpPayload; TanPhatDev sạch). Đợt commit chỉ còn hrm-api + hrm-client.

### Checkpoint — 2026-11-24 (Phase 6 UI tab báo giá)
Vừa hoàn thành: Phase 6 giao diện tab màn Sửa/Xem báo giá; commit client fb78fa904 ⇒ merge + push gop_db-xuat-hang-cha-con client 63b15ef04; e2e cập nhật + chạy (quotations-promotion-tab 7/7, bao-gia-bom-tu-chua 9/9 trừ ca mốc).
Đang làm dở: —
Bước tiếp theo: user báo ⇒ chụp lại mốc bao-gia-bom-tu-chua (MOC=1); làm tiếp CTKM trong tab theo yêu cầu mới; deploy hrm_crm khi user báo.
Blocked:

## Ngày 07/12/2026 (@junfoke)
- [x] 07/12/2026 — Xử lý lỗi: ô Địa chỉ giao hàng màn Tạo/Sửa báo giá không lấy từ DS địa chỉ giao hàng của KH (lúc port chốt làm ô gõ tự do) ⇒ thêm nút 📍▾ mở danh sách địa chỉ giao hàng của khách (chữ ghép như ERP, API `delivery-places`), vẫn gõ tay được; tạo mới / đổi khách tự điền địa chỉ đầu tiên (thay địa chỉ của khách cũ, địa chỉ gõ tay giữ nguyên); mở báo giá cũ giữ địa chỉ đã lưu. Đồng bộ sang ERP: trước ghép chữ từ cột không tồn tại nên ERP luôn nhận rỗng + gắn địa chỉ đầu tiên ⇒ gửi đúng chữ địa chỉ, khớp DS thì gắn đúng địa chỉ, gõ lạ thì gắn địa chỉ đầu tiên (ERP bắt buộc).
- [x] 07/12/2026 — Xử lý lỗi: bảng hàng báo giá lệch cột ở dòng dịch vụ / chi phí (khối B) — khi thêm cột "Thông số cơ bản" (#11913) dòng dịch vụ thiếu 1 ô nên dồn trái ⇒ thêm ô ở màn Sửa (`_id/edit.vue`) và màn Xem (`_id/index.vue`); đếm lại mọi dòng đủ 11 ô.
  - Đã push `gop_db` (merge nhánh `fix/bao-gia-dia-chi-giao-hang`: api `e76d17aa8`, client `fcdd031d8`) và `develop` (cherry-pick: api `f9566c6c4`, client `f43325faf`). Chưa chạy thử trên trình duyệt. Deploy: không migration, build lại FE.

## Ngày 08/12/2026 (@junfoke)
- [x] 08/12/2026 — Xử lý yêu cầu: nút "+" thêm nhanh địa chỉ giao hàng trên màn Báo giá (giống ERP) — popup dùng chung `components/assign-components/customer/DeliveryPlaceQuickAddModal.vue`, API `POST assign/customers/{id}/delivery-places` (`CustomerDeliveryPlaceService::create`, `StoreDeliveryPlaceRequest`); khác ERP: chặn KH đang khoá, chỉ nhận tỉnh/xã đang hoạt động. Push `gop_db` (api `cb46ba2c8`, client `0f916c784`) + cherry-pick `develop` (api `4779066b7`, client `c56cb6b47`).

## Ngày 09/12/2026 (@junfoke)
- [x] 09/12/2026 — Bản in báo giá: dòng TỔNG CỘNG bảng hàng lấy tổng bảng "Nhóm chi phí" (gồm cả Chi phí vận chuyển) ⇒ lệch đúng phí VC + VAT phí VC (BG-2026-01411 thừa 200k). Thêm `tableRowTotals` trong `QuotationPrintPreview.vue` chỉ cộng dòng in trong bảng; bảng Nhóm chi phí + biến điều khoản vẫn tính cả VC. Kiểm Playwright BG-2026-00366. Push `gop_db` client `cc7eb165d`.
- [x] 09/12/2026 — Báo giá Trúng thầu không xem được "File xác nhận của khách hàng" lúc chốt (chỉ tab Báo giá trong Dự án TKT có) ⇒ `DetailQuotationResource` trả file chốt khi đang Trúng thầu, tab Files thêm bảng chỉ xem / tải, số đếm cộng cả file chốt, ẩn bảng file thường khi trống. Kiểm BG-2026-00317. Push `gop_db` api `fddbd6b05`, client `1848c7a2e`.
- [x] 09/12/2026 — Popup Chọn hàng hoá: mở "Tìm kiếm nâng cao" mất phân trang ⇒ sửa `ProductPickerPanel.vue`, push `gop_db` client `be7546fb3`.

## Ngày 10/12/2026 (@junfoke)
- [x] 10/12/2026 — Xử lý lỗi in Báo giá ra PDF trang 1 trống (dòng thông số kỹ thuật rất cao bị cấm cắt nên nhảy sang trang 2): dòng cao hơn ~1/4 trang được in tiếp sang trang sau, đầu bảng lặp lại; user báo chỗ cắt không có viền dưới ⇒ thêm `tfoot` rỗng chỉ có viền trên lặp ở chân mỗi trang. Kiểm BG-2026-00012 trên client `gop_db` cổng 3100: 92 → 77 trang, cả khổ ngang / dọc, user tự kiểm ok. Push `gop_db` client `4002ecc40` (`QuotationPrintPreview.vue`). Lỗi cũ chưa sửa: khổ dọc bật hết cột thì 2 cột cuối tràn giấy.
