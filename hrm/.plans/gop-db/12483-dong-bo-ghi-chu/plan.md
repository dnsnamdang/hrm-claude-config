# #12483 [ERP => HRM] Đồng bộ ghi chú

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12483 · Nhánh: gop_db, repo hrm-client

## Yêu cầu
"Toàn bộ ghi chú, diễn giải phải ở dạng text area. Lưu ý chiều rộng chỉ bằng 1 textbox."

## Chốt (user 08/12/2026)
- Ô textarea cao **1 dòng** (bằng ô input), áp **mọi phân hệ**, không riêng Tài chính.
- Chỉ sửa CHIỀU CAO; chiều rộng giữ nguyên bố cục hiện tại.
- Ô ghi chú/diễn giải đang là V2BaseInput: **chỉ đổi ở form**; ô trong bảng chi tiết giữ V2BaseInput.

## Tasks
- [x] Gốc: `components/V2BaseTextarea.vue` cao 1 dòng (xs/sm 32px, md 38px, lg 43px, selector 2 class để thắng `textarea.form-control{height:auto}` của Bootstrap); kéo góc vẫn giãn được, ô `max-rows` tự giãn không bị ảnh hưởng (height inline)
- [x] Gỡ `style="min-height: …"` inline ép cao trên V2BaseTextarea (8 file: AddProjectItemModal, BookingFormModal, MeetingRoomModal, ModulesTab, meeting-type/project-role/solution-version/solution-module-version modal)
- [x] Textarea thô của ô Ghi chú → 1 dòng: QuotationProductEditModal (b-form-textarea → V2BaseTextarea), AssignManagerModal, training ExamierForm + TeacherForm (`rows="1"`)
- [x] Form: V2BaseInput ghi chú/diễn giải → V2BaseTextarea: 42 chỗ / 39 file (thêm import + đăng ký component ở 29 file khai components cục bộ). Bỏ 41 ô trong bảng chi tiết + AttendanceNoteCell (ô trong bảng)
- [x] Ngoại lệ: `AiPartViewer` (ô soạn cả văn bản biên bản họp AI, rows=20) giữ chiều cao cũ bằng `.v2-textarea.aip-plain { height:auto }`
- [x] Verify: vue-template-compiler + babel 53 file 0 lỗi; node-sass style V2BaseTextarea + AiPartViewer OK
- [ ] User Ctrl+Shift+R kiểm trên trình duyệt (chưa mở trình duyệt)

## Ghi chú
- Các màn còn khai `:rows="2/3/4/5/6"` (217 file) KHÔNG gỡ prop — CSS gốc đã ép 1 dòng, prop vô hại.
- Ô trong bảng (V2BaseImportTable, ProductImportModal ô sửa nhiều dòng) vốn đã/được 1 dòng.
- Popover mô tả Issue/Task (rows 6/4), ChatNoteModal "Nội dung" (rows 6), popup lý do từ chối (rows 5) cũng về 1 dòng theo chốt "tất cả".
- Ô trong V2BaseFloatingField (Diễn giải hợp đồng/phụ lục): viền/nền vẫn theo `.ff`, chỉ nhận height/padding/line-height của textarea (cùng 32px).

### Checkpoint — 2026-12-08
Vừa hoàn thành: sửa gốc V2BaseTextarea + 53 file màn; compile sạch
Đang làm dở: —
Bước tiếp theo: user Ctrl+Shift+R kiểm vài màn: /finance/bill-income-reports (Diễn giải), /master-data/vehicle-brands (popup Ghi chú), /assign/contracts/{id}/edit (Diễn giải floating), /meeting/bookings (popup)
Blocked:

### Push — 2026-12-08
- [x] hrm-client commit `030d1202f` → push `gop_db`
- [x] Cherry-pick sang `develop` → `6cc69d60b`; xung đột 5 file do develop chưa có khối Đơn hàng HĐNT (contracts edit/index — giữ bản develop, ô Diễn giải đó không có ở develop) + danh sách components lệch (PriceCalculateForm, PriceCalculateRequestForm, warehouse-reimports/_id) — compile lại 53 file 0 lỗi
- [x] Skill: select-and-input-state mục 4c (quy tắc ô Ghi chú/Diễn giải) + checklist; erp-to-hrm-screen bỏ :rows="2"; form-validate textarea 32px
