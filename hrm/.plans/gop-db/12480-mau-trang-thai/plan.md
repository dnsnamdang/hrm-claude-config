# #12480 [ERP => HRM] Đồng bộ quy định màu sắc trạng thái

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12480 · Nhánh: develop (con của gop_db), repo hrm-api + hrm-client

## Yêu cầu
Đồng bộ màu trạng thái theo quy chuẩn chung (Google Doc "SRS QUY CHUẨN CHUNG" mục IV.5) — 9 nhóm / 9 mã màu,
trùng bảng skill `list-page` 3c-2. VD lỗi: /finance/bill-payment-requests "Đang tạo" sai màu (BE để `type: danger`).
User chốt 05/12/2026: **toàn hệ thống** + **cho đổi màu gốc component dùng chung**.

| Nhóm | Mã |
|---|---|
| Hoàn thành – Đã duyệt | #16A34A |
| Đang thực hiện | #2563EB |
| Chờ xử lý – Chờ duyệt | #D97706 |
| Cảnh báo – Sắp đến hạn | #F59E0B |
| Từ chối – Quá hạn – Khoá | #DC2626 |
| Theo dõi – Mới tiếp nhận | #0EA5E9 |
| Chốt – Thương thảo | #7C3AED |
| Nháp – Mới tạo | #64748B |
| Đã đóng – Không áp dụng (Đã huỷ, Chưa duyệt…) | #6B7280 |

## Kiểm kê (05/12)
- Script: `scratchpad/i12480/classify.py` (tên trạng thái → nhóm), `be_audit.py` (chạy trong hrm-api), `fe_audit.py` (chạy trong hrm-client)
- BE: 616 dòng định nghĩa trạng thái / 115 file; 289 dòng / 70 file sai mã hoặc chỉ có `type` (không có `color`) + 40 file có mã màu ngoài chuẩn khác (Resource/Service/History…)
- FE: 216 file tự tô màu trạng thái (variant 105, :color tự tính 52, b-badge 31, style inline 25, hex trong script 22, status-pill 21, class bootstrap 17)

## Tasks
- [x] Gốc FE: `V2BaseBadge` variant muted/status-draft → #64748B, brand/status-ok → #16A34A, required → #DC2626 (nền 10%, viền 20%); `tpl-status-draft/active/lock` ở `v2-styles.scss/.css` + `V2BaseDataTable.vue` → cùng 3 mã
- [x] BE (3 agent Opus 5.5: Finance 57 file / Assign 16 / module khác ~25): STATUSES về 9 mã chuẩn, bộ chỉ có `type` được thêm `color` (giữ `type`); Resource List + Detail trả `status_color` (mới ở 12 entity Finance, ExtendEndSoonRequest, SelfNotifications, 4 entity Timesheet). Test ghim màu cũ đã sửa theo (TaskUnitAssignTest, TempProduct*Test). be_audit: 289 → 17 dòng lệch gợi ý, đều ngoại lệ có lý do:
  - "Đã tạo phiếu kế toán"/"Đã tạo phiếu thu" → #0EA5E9 (còn chờ duyệt, trạng thái cuối mới xanh lá); "Đã lập hợp đồng/kiểm kê" → #0EA5E9
  - "Đã thanh lý" HĐ, "Đã được tổng hợp" BOM, "Đã giảm hết" → #6B7280 (kết thúc / không dùng nữa)
  - "Hoàn thành - Chờ duyệt" Task → #D97706; "Chờ phê duyệt triển khai" → #0EA5E9 (bảng chuẩn ghi đích danh)
  - "Đã đề nghị", "Đang lập đề nghị" → #2563EB; "Đã nhập lại" (chờ xuất lại) → #D97706; "Đang áp" giá SX, "Đã lập tổng hợp giá" → #16A34A
  - Màu log hành động / bản in / biểu đồ / mức ưu tiên / vai trò MyTodo: ngoài phạm vi
  - Hệ quả bảng 9 mã: vài trạng thái liền nhau trùng màu (Đã duyệt / Đã hạch toán; Handover Đã duyệt / Hoàn tất) — trái #11689/#11745 cũ, theo chuẩn mới
- [ ] FE (5 agent Opus 5.5, brief `scratchpad/i12480/brief_fe.md`, lô `fe_batch_{A1,A2,F,M,O}.txt`): màn tự tô màu → `V2BaseBadge :color="item.status_color"`; bỏ map màu cục bộ
  - [x] Lô M (master-data/customer-care/sale/product, 41 file): sửa 1 — `pages/master-data/products/_id/index.vue` "Chưa sử dụng" #9aa7b8 → #6B7280; 40 file đúng sẵn (variant danh mục đúng nghĩa, :color BE đã chuẩn). Ghi chú: chữ ghi chú `.product-empty-note` #9aa7b8 ở ProductListPage không phải badge — để nguyên
  - [~] Lô A1, A2 (assign), F (finance/warehouse/purchase), O (human/timesheet/meeting/…): user bảo push → DỪNG agent giữa chừng (05/12). Phần đã sửa (gồm màn ví dụ bill-payment-requests danh sách + chi tiết → `:color` BE) đã push. Kiểm trước push: 496 file .vue 0 lỗi template / 0 JSERR, php -l 0 lỗi, 194 hằng mới tham chiếu đều tồn tại, hàm tĩnh mới gọi đều có
  - [x] (05/12, đợt 2) Chạy lại 4 agent Opus 5.5 trên `scratchpad/i12480/fe_rem_{A1,A2,F,O}.txt` → sửa 14 file FE + 6 file BE (chưa commit), còn lại đã đúng / báo động giả
    - A1: Việc của tôi — BE `MyTodoService::getStatusText` + `TimesheetWorkItems::statusInfo` đổi tên Bootstrap → mã hex (Task/Issue/Meeting lấy từ Entity); TodoItem, my-todo/index, calendar-status.js, WorkItemDetailDrawer, my-job DetailListModal → `:color` BE
    - A2: ProspectiveProjectQuotationsTab (+BE `erp_sync_status_color` ở QuotationController), ParentQuotationsTab (+BE `usage_status_color` ở ChildQuotationResource), QuotationProductSearchModal, solutions TasksTab (`status_color`), ModuleApprovalTab
    - F: DivisionMarketEmployeeForm (chip Đã khoá cam → đỏ, thay comment #12271)
    - O: RegulationConfigScreen, AgentResultBlock (+BE PhieuDatPhongCuaToiTool, TimesheetRequests), room-board (#94a3b8 → #6B7280)
    - Verify: chk/js2 0 lỗi, php -l 0 lỗi, 28 hằng mới tồn tại, Task/Meeting::resolveStatusColor có sẵn
  - [ ] Chờ user chốt: room-board "Đang họp" đỏ; MeetingRoomBooking "Đã duyệt" #2563EB; "Đã gộp BG Tổng"/"Sẵn sàng lập HĐ" #2563EB; Task "Chờ duyệt" #0EA5E9; "Đã phân bổ" xanh lá; Gantt/thanh tiến độ ngoài chuẩn
  - [x] Commit/push đợt 2: hrm-api `7c92520bc`, hrm-client `bb727e5a8` (develop, 05/12)
  - [x] Làm tiếp các lô còn dở: fe_audit sau push còn 177 file gắn dấu hiệu (gồm cả file đã kiểm là đúng/báo động giả của lô M) — chạy lại 4 lô với fe_batch_{A1,A2,F,O}.txt, agent tự bỏ qua file đã sửa
- [ ] Verify: chạy lại be_audit / fe_audit, php -l, biên dịch template
- [ ] Skill list-page 3c: ghi script kiểm + màu gốc variant

### Checkpoint — 2026-12-05 (wrap up)
Vừa hoàn thành: gốc V2BaseBadge + tpl-status về 9 mã; BE ~100 file (STATUSES + status_color); FE lô M; skill list-page 3c-2 bổ sung
Đang làm dở: 4 agent FE (A1, A2, F, O) đang chạy — chờ báo cáo
Bước tiếp theo: nhận báo cáo 4 lô → chạy lại fe_audit.py + be_audit.py, chk.js/js2.js trên file đã sửa, php -l file BE agent FE thêm → cập nhật plan → báo user kiểm /finance/bill-payment-requests
Blocked:

### Checkpoint — 2026-12-05 (push)
Vừa hoàn thành: push hrm-client `3af25f868` (#12462 + #12465 + #12477 + #12480 FE một phần), hrm-api `08a76ab21` (#12480 BE) lên develop
Đang làm dở: FE #12480 lô A1/A2/F/O dừng giữa chừng theo yêu cầu push
Bước tiếp theo: chạy lại 4 lô FE còn dở → commit/push đợt 2
Blocked:
