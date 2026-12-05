# #12477 Đồng bộ thứ tự nút trên toàn bộ màn

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12477 · Nhánh: develop (con của gop_db), repo hrm-client

## Yêu cầu
Thứ tự nút (trái → phải) trên MỌI màn, mọi phân hệ:
1. Lưu (nháp) → 2. Lưu / Xác nhận / Duyệt (chính) → 3. Nút phụ (Lưu & Tiếp tục, Xuất file, In, Lịch sử) → 4. Nguy hiểm (Xoá, Từ chối, Không duyệt, Hủy phiếu) → 5. Làm mới / Nhập lại → 6. Đóng / Hủy / Quay lại.

## Tasks
- [x] Script kiểm kê `scratchpad/i12477/btn_order.py` (xếp hạng nút 0-5, kiểm từng nhóm nút anh em trong thanh hành động; slot `#custom-actions` của V2Footer không được chứa nút hạng 3/4/5)
- [x] Gốc `components/V2Footer.vue` (221 file dùng): slot `custom-actions` dời lên ngay sau nhóm nút chính có sẵn; Lịch sử / Lịch sử duyệt (phụ) dời lên trước nhóm nguy hiểm; thêm slot `danger-actions` (trước Không duyệt/Xóa/Hủy có sẵn) và `reset-actions` (trước Quay lại) — slot mới, màn cũ không truyền thì không đổi gì
- [x] Sửa ~170 file lệch (lượt kiểm 05/12: 170 file / 211 nhóm, trong đó 81 slot custom-actions chứa nút nguy hiểm → chuyển sang `#danger-actions`) — 5 agent Opus 5.5, ~159 file sửa, chỉ đổi chỗ khối nút. Nút nguy hiểm trước nằm trong nhánh `v-else` → bọc `<template v-if>` cùng điều kiện ở slot mới. Popup "Hủy | Lưu" → "Lưu | Hủy". `components/Footer.vue` (footer cũ dùng chung) cũng xếp lại
- [x] Verify: 438 file .vue đang sửa (gồm cả #12462/#12465) → 0 lỗi template, 0 lỗi parse script (chk.js chỉ còn lỗi SCSS alias `@/` của công cụ). btn_order.py: 170 → 24 file, toàn báo động giả / ngoại lệ (bên dưới)
- [x] Sửa tay: summary-quotations "Làm mới dữ liệu" (đồng bộ dữ liệu, không phải reset) để ở nhóm phụ sau Xuất Excel; PriceCalculateRequestForm "Sửa" lên trước "Xem phiếu tính giá"

## Ngoại lệ / báo động giả còn lại (24 file)
- Nút "Lưu" secondary đứng trước "Lưu và gửi/duyệt" = lưu nháp (đúng): 10 form kho/tài chính, ProductForm, WrImportResultForm, arrange.vue
- `V2BaseImportToolbar`: Load lên bảng → Validate → Import là chuỗi bước tuần tự — giữ
- `V2BaseReportPrintModal` (Xuất Excel/In là v-if/v-else), MeetingAiMinutes (v-for), moving_norms (Bộ lọc), settings/index.vue 985 (mỗi nút 1 chế độ dòng), SourceProductPickerModal (cụm trái mr-auto)
- "Nhập lại" (warehouse-exports) = nhập lại hàng, "Đóng hợp đồng" (WrServiceContractForm) = nghiệp vụ, không phải reset/thoát
- [x] User chốt 05/12: áp chuẩn #12477 cho cả 4 màn → bill-incomes / bill-payments: Hủy phiếu + Xóa chuyển sang `#danger-actions` (Duyệt → In → Xuất Excel → Hủy phiếu → Xóa), thay comment "CỐ Ý LỆCH 20/08"; HandoverRecordForm (#12028) + SelfInventoryForm (#12039) giữ cách đã chuyển, comment ghi rõ thay quy ước cũ. Verify: 0 lỗi template/script, btn_order còn 22 file (toàn báo động giả)
- [x] Skill `button-convention` mục 5: gộp 1 bảng thứ tự chuẩn cho mọi ngữ cảnh + slot của V2Footer + lệnh tự kiểm (script lưu ở thư mục plan này); checklist mục 7
- [ ] Mở trình duyệt kiểm (user)

### Checkpoint — 2026-12-05 (wrap up)
Vừa hoàn thành: V2Footer (slot danger-actions / reset-actions) + ~160 file xếp lại thứ tự nút; áp chuẩn cho cả 4 màn từng chốt ngoại lệ (phiếu thu/chi, #12028, #12039); skill button-convention mục 5 + checklist
Đang làm dở: —
Bước tiếp theo: user Ctrl+Shift+R kiểm màn chi tiết Phiếu thu/chi chờ duyệt, 1 form V2Footer có Xóa/Từ chối, 1 popup cũ "Lưu | Hủy"; xong thì commit khi user yêu cầu
Blocked:
