# #12422 [ERP => HRM] Đồng bộ UI loading xuất excel — CSKH sau bán (đợt 1) + toàn hệ thống (đợt 2)

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12422 · Nhánh: develop (con của gop_db), cả 2 repo

## Yêu cầu
"Màn loading xuất excel chưa đồng bộ, nếu cần thời gian loading thì hiển thị dạng x/y dòng, nút xuất excel khi
loading k cho click vào, k cần màn loading toàn bộ màn"

## Hiện trạng (rà 03/12/2026)
- MỌI màn danh sách CSKH sau bán đều bật overlay toàn màn (`$nuxt.$loading` / `$safeLoadingStart` = `components/LoadingBar.vue`, phủ trắng `position: fixed`) khi xuất
- Màn dựng file ở FE (`exportListFile`) đã có dòng tiến độ "Đã tải x/y dòng…" nhưng vẫn phủ overlay đè lên nên không ai thấy
- Danh mục dựng file ở BE (costs, levels, note-maintenances, services) + Phiếu chờ giao việc: không khoá nút (costs/services/note-maintenances), không có dòng tiến độ
- Serials: tiến độ dạng `Đang xuất... 45%` trong chữ nút, không phải x/y dòng
- 3 màn dùng `:disabled` thay `:interactable` như các màn còn lại

## Chuẩn chốt (khuôn `wr-warranties`)
- KHÔNG overlay toàn màn
- Nút Xuất Excel `:interactable="!exporting"`, chữ nút giữ nguyên
- `<span class="export-progress">` cạnh nút: FE dựng file → "Đã tải x/y dòng…" / "Đang dựng file x/y dòng…"; BE dựng file (danh mục nhỏ, 1 request) → "Đang xuất file…"

## Tasks
- [x] Bỏ overlay ở 14 màn dùng `exportListFile` (assembly-requests, assign-other-requests, device-errors, handover-records, warranty-repair-handle-requests, warranty-repair-requests, wr-assign-tasks, wr-import-results, wr-information-requests, wr-quotations, wr-service-contracts, wr-warranties, assign/handover-acceptance-records) + đổi `:disabled` → `:interactable` (3 màn)
- [x] Danh mục BE (costs, levels, note-maintenances, services) + WaitingAssignTaskList: bỏ overlay, khoá nút, thêm dòng "Đang xuất file…"
- [x] Serials: tiến độ đổi sang "Đã tải x/y dòng…" ở span, chữ nút giữ nguyên, bỏ overlay
- [x] Verify compile template + script các file sửa

### Kết quả verify
- vue-template-compiler + babel parse 19 file sửa: 0 lỗi. CHƯA mở trình duyệt.
- Overlay còn lại trong các file là của Xoá / thao tác phiếu / xuất 1 phiếu theo dòng — ngoài phạm vi xuất danh sách.

### Ngoài phạm vi, chờ user quyết
- Popup drill của 2 báo cáo (KH theo thời gian chăm sóc / theo NVKD): nút "Xuất Excel danh sách" vẫn phủ overlay vì hàm CHUNG `utils/mixins/reportDrillListPrintMixin.js::downloadReportFile` (13 màn dùng) → phải hỏi trước khi sửa
- 3 báo cáo (Chăm sóc KH, Theo dõi lắp đặt… và bản chi tiết) tải bằng link trực tiếp: không overlay, trình duyệt tự tải, không có trạng thái "đang xuất" để khoá nút

### Checkpoint — 2026-12-03
Vừa hoàn thành: bỏ overlay toàn màn + khoá nút + dòng tiến độ ở 19 file CSKH sau bán
Đang làm dở: —
Bước tiếp theo: user kiểm trình duyệt; quyết có sửa mixin chung drill không
Blocked:

---

## Đợt 2 — mở rộng TOÀN HỆ THỐNG (user yêu cầu 03/12: "làm cả các phân hệ khác nữa đi")

User chốt (03/12): phạm vi gồm cả xuất 1 phiếu / tải file mẫu (bỏ overlay + khoá nút, không cần dòng x/y);
CHO sửa 4 hàm dùng chung; subagent chạy Opus 5.5.

### Phạm vi (lệnh)
```
python .claude/skills/new-screens-sweep/inventory.py --has "Xuất Excel|Xuất excel|exportListFile|runExport|downloadExcel" --format paths   # 390 màn mới
scan.py <ds> ov       # hàm xuất (tên export|download|excel hoặc thân có downloadExcel/exportListFile/blob/.xlsx) còn overlay → 169 hàm / 160 file
scan.py <ds> noflag   # hàm xuất KHÔNG overlay nhưng không có cờ khoá → 52, chỉ lấy 7 hàm xuất danh sách/báo cáo; còn lại là mục menu dòng / tải file mẫu, bỏ qua
```
Quy tắc chi tiết giao agent: scratchpad `RULES.md` (tóm tắt: bỏ overlay trong hàm xuất · khoá nút `:interactable="!cờ"` + guard ·
span `.export-progress` "Đã tải x/y dòng…" / "Đang xuất file…" cạnh nút xuất danh sách · nút toolbar giữ chữ cố định,
footer popup drill giữ "Đang xuất…").

### Tasks
- [x] `.export-progress` khai TOÀN CỤC ở `assets/scss/default.scss`
- [x] Hàm chung: `reportDrillListPrintMixin.downloadReportFile` bỏ overlay · `vehicleCatalogScreenMixin.runExport` bỏ overlay + `exportProgress` + span ở 20 màn dùng · `divisionMarketActionsMixin` / `divisionMarketEmployeeActionsMixin` bỏ overlay + cờ `exportingPhieu` khoá nút ở 2 form
- [x] Lô 1 — assign (1/3): 20 file
- [x] Lô 2 — assign (2/3): 20 file
- [x] Lô 3 — assign (3/3): 20 file
- [x] Lô 4 — finance (1/2): 19 file
- [x] Lô 5 — finance (2/2): 18 file
- [x] Lô 6 — master-data + admin: 21 file
- [x] Lô 7 — sale + components sale: 20 file
- [x] Lô 8 — warehouse, meeting, transport, lookup, CSKH, timesheet, rice, human, components khác: 30 file
- [x] Verify toàn bộ: `scan.py ov` trên 390 màn = 0 · parse template/script = 0 lỗi
- [x] Vòng kiểm cuối: 6 báo cáo assign có nút Xuất trong component bảng con (customer-development, performance-by-employee/solutions, prospective-projects, solution-requests-by-department, solution-versions) → thêm prop `exporting` + `exportProgress`
- [x] 11 màn khoá nút đúng nhưng đổi chữ nút "Đang xuất…" → chữ cố định + span (9 màn; giữ 2 màn xuất 1 phiếu quotations/_id, summary-quotations/_id)
- [x] Chuẩn chữ tiến độ "Đã tải x/y dòng…" ở customer-debt-due-warning / overdue / monitor-contract-implement / product-export-requests
- [x] Bỏ style `.export-progress` trùng ở 6 màn CSKH (đã có toàn cục)

### Kết quả verify đợt 2
- `scan.py ov` trên 390 màn mới + toàn bộ utils/mixins: **0 hits**
- vue-template-compiler + babel parse: **222 file .vue, 0 lỗi**; 4 mixin parse OK. Tổng diff hrm-client: 227 file.
- CHƯA mở trình duyệt.

### Còn lại / ghi nhận
- Mục menu dòng (xuất 1 phiếu: EmployeePlanList, WaitingAssignTaskList, ArrivedNotifyList, delivery-quotations, BusinessTargetList, product-export-requests export-products) chỉ chặn bấm lặp, không khoá được nút; 3 màn đầu dùng chung cờ với nút danh sách nên nút danh sách khoá theo
- Nút trong component dùng chung không khoá được, chỉ chặn bấm lặp: BomBuilderEditor (bom-list/_id), V2BaseImportModal tải file mẫu (customers), TransportItemModal footer
- Nhóm prepick/borrow (finance): popup chọn trường mở trong lúc xuất nên che dòng "Đang xuất file…" (nút trong popup tự khoá) — giữ hành vi cũ
- Các màn lấy dữ liệu 1 lượt rồi dựng file ở FE (prepick/borrow, stock-companies, warehouse/activities, warehouse-tracking, TransportReportPage, division-market) hiện "Đang xuất file…", không có x/y
- 3 báo cáo CSKH tải bằng link trực tiếp (customer-care, install-delivery-repair, -detail) + market-commodity (link + khoá 1 lúc): giữ nguyên
- Class CSS quay icon (`*-spin`) không còn dùng, để nguyên

### Checkpoint — 2026-12-03
Vừa hoàn thành: đợt 2 toàn hệ thống (227 file hrm-client), verify script sạch
Đang làm dở: —
Bước tiếp theo: user kiểm trình duyệt vài màn đại diện (danh sách exportListFile, danh mục BE, báo cáo, form xuất phiếu)
Blocked:
