# #12465 [ERP => HRM] UI tìm kiếm popup

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12465 · Nhánh: develop (con của gop_db), repo hrm-client

## Yêu cầu
1. Đồng bộ UI tìm kiếm của popup giống popup "Chọn khách hàng" ở màn `/finance/bill-income-requests/create`.
2. ~~Đồng bộ nút phân trang sang dạng tròn như popup chi tiết báo cáo~~ — **user bỏ ý 2 (05/12/2026)**; ngược chuẩn #12462 (phân trang vuông của màn Phiếu thu).

## Hiện trạng
Màn có 3 popup tìm: Chọn khách hàng (`components/modals/ChooseErpCustomerModal.vue` — MẪU: ô lọc nhãn nổi `V2BaseFloatingField`
+ `V2BaseFilterFieldControl` cao 32px có ×, nút Tìm kiếm/Làm mới cùng hàng) · Chọn hợp đồng (`ContractSearchModal`) · Chọn nhà
cung cấp (`SupplierSearchModal`) — 2 popup sau còn kiểu cũ: `V2BaseLabel` nằm trên + `V2BaseInput`, nút lệch trục.
2 popup này dùng lại ở ~20 màn (tài chính, kho, vận chuyển, sản phẩm) → sửa component là các màn đó đổi theo.

## Tasks
- [x] `ContractSearchModal.vue`: ô lọc → khuôn `.picker-filter` (Số đơn hàng/Hợp đồng; chế độ thưởng thêm ô Khách hàng), `filterFields` + `filterValue/setFilterValue`, style chép từ ChooseErpCustomerModal
- [x] `SupplierSearchModal.vue`: tương tự (ô Mã / Tên nhà cung cấp)
- [x] Verify: vue-template-compiler + scss 2 file OK
- [x] User (05/12): áp cho TẤT CẢ popup tìm kiếm toàn hệ thống, không riêng tài chính
- [x] Tạo component dùng chung `components/V2BasePickerFilter.vue` (khuôn ChooseErpCustomerModal: FloatingField + FilterFieldControl 32px, nút Tìm kiếm/Làm mới cùng hàng; `:model` ghi thẳng, `change(key,value)`, ô chọn/ngày đổi là tìm, slot `field-<key>` + `actions`)
- [x] ContractSearchModal + SupplierSearchModal chuyển sang V2BasePickerFilter (mẫu cho agent)
- [x] 48 popup kiểu cũ (kiểm kê: modal có nút "Tìm kiếm", chưa có FloatingField/SmartFilterPanel) — 6 agent Opus 5.5 song song, 8 file/nhóm. Lệnh kiểm kê: `python scratchpad/i12462/inv.py`
- [x] Verify: kiểm kê lại → 0 popup kiểu cũ; 51 file dùng V2BasePickerFilter biên dịch template 0 lỗi (3 lỗi SCSS alias `@/` của trình kiểm, bỏ qua)
- [x] Skill modal-popup mục 4c + checklist: popup TÌM/CHỌN dùng V2BasePickerFilter
- [x] V2BasePickerFilter thêm prop `loading` (khoá nút khi tải) — nối ở DeclareDebtContractPicker, FastContractModal
- [ ] Mở trình duyệt kiểm (chưa làm): /finance/bill-income-requests/create → mở 3 popup so cạnh nhau; popup hợp đồng ở chế độ thưởng (Đề nghị thanh toán loại chi 6)

## Khác bản cũ (agent báo, chấp nhận)
- Ô chọn / ô ngày đổi là tìm luôn ở vài popup trước chỉ tìm khi bấm nút (BankBranchesModel, prepick-cancels RequestSearchModal, bill-income-reports ExportRequestSearchModal). 3 popup lọc tại chỗ tắt `search-on-change` (ExportRequestPickerModal borrow-sell, VoucherPickerModal, TransferRequestSearchModal); ContractCostModal tắt vì đã có watcher.
- Ô mã có "xoá trắng là tìm lại" (thay nút × tự chế) → xoá bằng Backspace cũng tìm lại.
- Popup cũ không có Làm mới được thêm `resetSearch()` (ParentPickerModal, bill-adjust-depts ExportRequestSearchModal, bonus-month detail-modal).
- ProspectiveListModal lọc tại chỗ → nút Tìm kiếm không làm gì thêm.
- Ô select mất `hide-search` (ContractCostModal, EmplementContractSearchModal → có ô gõ tìm trong danh sách xổ). Muốn giữ phải cho `V2BaseFilterFieldControl` (component chung) nhận `field.hideSearch` — CHỜ user quyết. FirmContractPickerModal giữ được nhờ slot.
- warehouse-imports RecordPickerModal: slot `filters` (#11811) cũ vẽ trong ô giả `#field-__filters`; 3 màn gọi hiện không dùng slot.

## Rà lại 05/12 (user hỏi "đã sửa ở tất cả phân hệ chưa") — CHƯA đủ
- [x] Check: kiểm kê lần đầu chỉ bắt popup có nút chữ "Tìm kiếm". Quét theo ô có placeholder "Tìm…" trong popup còn ~97 popup chưa theo khuôn: 38 popup giao diện cũ (components/modals, payroll, timesheet, training — ô kính lúp), ~59 popup V2: popup chọn chỉ có 1 ô gõ-là-tìm (ProductItemPickerModal, ManufacturerPickerModal, ContactPickerModal, chat, admin roles…), ~30 popup drill báo cáo (V2BaseReportModal — khuôn riêng của skill report-styles), vài form dùng V2BaseSelectRemote (báo nhầm)
- [x] User "làm cả đi": nhóm 1 (popup cũ) + 2 (popup 1 ô gõ-là-tìm) + 3 (popup drill báo cáo) → 99 file, 8 agent Opus 5.5 (đề bài `scratchpad/i12462/brief2.md`). Bỏ nhóm 4 (form nhập liệu / bản đồ): RoadPickerModal, AddVehicleModal, GoogleMap, OpenStreetMap
- [x] Lượt 2 xong: 92/99 file chuyển; 7 agent tự để nguyên vì không phải ô lọc popup (AddTimeWorking — ô tìm đã comment; my-todo/contacts, payroll/bonus-component — ô tìm ngoài popup; quotations/_id/edit, BugReportSettingModal, AddEmployee-b, AddByDayModal — ô nhập liệu)
- [x] Verify: kiểm kê lại còn 11 file = đúng danh sách cố ý bỏ qua; 142 file dùng V2BasePickerFilter; 283 file sửa (cả #12462) 0 lỗi template, 283/283 script parse OK; lỗi SCSS còn lại chỉ là alias `@/ ~/` hoặc thẻ style rỗng có sẵn
- [x] Check `department_id` rỗng ở distribution-rule-employee-modal: BE `EmployeeInfoService` lọc `if ($department_id && $department_id != 'null')` → '' = tất cả, OK

## Khác bản cũ — lượt 2 (agent báo, chấp nhận)
- Popup drill báo cáo: nút "Xoá lọc" (chỉ hiện khi đang lọc) → "Làm mới" luôn hiện; dòng đếm nằm sau 2 nút. Có cả ô tìm + ô chọn thì dùng computed `pickerModel` (getter/setter) hoặc slot `#field-keyword` vì component chỉ nhận 1 `model` — có thể nâng component cho mỗi field ghi object riêng để bớt lặp
- Popup giao diện cũ: ô kính lúp → ô nhãn nổi + nút Tìm kiếm/Làm mới; Enter giờ cũng tìm
- Ô chọn/ô ngày ở vài popup trước phải bấm nút giờ lọc luôn (PrepickHistoryPanel, 2 HistoryPanel, AddQuestionModal)
- Mất tự focus ô tìm khi mở popup ở BorrowPickerModal (component chưa có ref); ContactPickerModal/ForwardModal tự focus lại được
- Ô Khu vực ở popup chọn khu vực (DivisionMarketEmployee/DepartmentForm) ẩn khi chưa chọn tỉnh thay vì khoá
- Ô select mất `hide-search`: HoldListModal (Trạng thái) — cùng vấn đề ContractCostModal/EmplementContractSearchModal, chờ user
- [x] Skill report-styles: popup drill dùng V2BasePickerFilter trong slot `#filters`

### Checkpoint — 2026-12-05
Vừa hoàn thành: toàn bộ 50 popup tìm/chọn đổi ô lọc theo khuôn popup Chọn khách hàng (V2BasePickerFilter)
Đang làm dở: —
Bước tiếp theo: user mở trình duyệt kiểm
Blocked: chờ user quyết có thêm `field.hideSearch` vào V2BaseFilterFieldControl (hàm chung) cho ContractCostModal / EmplementContractSearchModal / HoldListModal
