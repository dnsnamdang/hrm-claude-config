# #272 (ISS-202612-0170) Tất cả màn danh sách: hiện hết dữ liệu, không "…" — @khoipv

Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=272 (chị Thu Huyền, 09/12).
Làm rõ qua chat 11/12 (chị Huyền): **cột mã, tên phiếu, khách hàng, nhà cung cấp… hiện hết**;
**ghi chú, diễn giải, công thức ghép bộ… vẫn để "…" nhưng có nút "Xem thêm"** để hiện hết ngay trên danh sách.

User chốt 11/12: **sửa gốc `V2BaseDataTable` + tự nhận cột chữ dài theo tiêu đề**, có prop cột
`expandable: true/false` để màn tự ép; sau đó rà các màn có CSS cắt chữ riêng.

## Phase 1 — Gốc (hrm-client, nhánh gop_db)
- [x] `V2BaseDataTable`: bỏ cắt `…` của `fixed-layout` (126 màn) → ô tự xuống dòng
- [x] `V2BaseDataTable`: `clamp-2` (111 màn, chủ yếu cột tên KH/Công ty/Dự án) không kẹp nữa, chỉ còn "cho xuống dòng"
- [x] `components/V2BaseClampCell.vue` (mới): kẹp 2 dòng + "Xem thêm / Thu gọn", link chỉ hiện khi tràn thật (ResizeObserver đo lại)
- [x] `isExpandableColumn()`: tự nhận theo tiêu đề (ghi chú|mô tả|diễn giải|nội dung|lý do|ý kiến|công thức|hướng dẫn|thành phần|cảnh báo|đặc tính|nhận xét|nguyên nhân|giải trình|phản hồi); loại trừ cột sticky/locked, key `name|code`, tiêu đề bắt đầu "Mã "; prop cột `expandable` thắng

## Phase 2 — Màn / component có CSS cắt chữ riêng
Lệnh kiểm kê: `inventory.py --kind list --has "text-truncate|text-overflow:\s*ellipsis|line-clamp|-webkit-box"` + `--has "maxWidth|max-width"` (30 file, lọc tay còn số dưới) + grep toàn repo `text-overflow: ellipsis|line-clamp` cho component ô.
- [x] `ProductLinkedItemsCell` (Công thức ghép bộ / Phụ kiện / Vật tư LĐ / Vật tư SC-BD): "+N hàng khác" (hover) → link "Xem thêm (+N hàng)" mở hết trên bảng, "Thu gọn"; 4 cột khai `expandable: false` ở `utils/product-list-screens.js` để gốc không kẹp chồng
- [x] `ProductListPage` chip danh mục / mã công ty: bỏ max-width + "…"
- [x] Danh sách Việc / Vấn đề dạng nhóm (`TaskGroupRow`, `IssueGroupRow`): tiêu đề + tên người bỏ "…"
- [x] `MpmTabTable` (Chế độ giá theo hãng): tên hãng + người cập nhật
- [x] `group-scope-companies` (tên), `division-market-departments/employees` (đơn vị, nhân viên), `warehouse-exports` (khách hàng), `product-price-logs` (hàng hoá), `business-areas` (ghi chú → gốc lo), `import-export-types` (HDSD/Ghi chú → gốc lo), 2 × `IssueTab` (người theo dõi)
- Bỏ qua (không phải ô dữ liệu danh sách): tiêu đề modal GrantedPermissions, tên file MeetingReport, thẻ thống kê agent/stats, `department-manpower` (đã có nút mở rộng riêng), báo cáo (`*Table.vue` của report), chat, form

## Phase 3 — Verify
- [x] Compile 18 file (vue-template-compiler + babel): OK
- [ ] User mở trình duyệt kiểm: màn Hàng hoá (cột Công thức ghép bộ, Ghi chú), Phiếu thu/chi (Diễn giải), 1 màn fixed-layout (Giải pháp), danh sách Việc dạng nhóm

### Checkpoint — 2026-12-11
Vừa hoàn thành: Phase 1 + 2, compile OK (hrm-client gop_db, chưa commit)
Đang làm dở: —
Bước tiếp theo: user kiểm trình duyệt; cân nhắc cập nhật skill `list-page` mục 15b (clamp-2 / fixed-layout không còn cắt "…") qua PR
Blocked:

### Checkpoint — 2026-12-11 (push)
Vừa hoàn thành: chụp thử local (Đề nghị thu/chi, Hàng đang kinh doanh: cột KH/NCC/tên hàng xuống dòng hiện đủ); CHƯA chụp được "Xem thêm" vì dữ liệu local ngắn. ĐÃ PUSH gop_db client `c2c22d37d` (merge `991c569a6`). Cùng lượt user bảo "push tất cả": client `docs #341` (chú thích QR) + api `d7cacbaaa` (#341 QR_STATUSES), `4d5a8680f` (#340 SL bản in PNK) — 2 task này không phải của #272, code có sẵn trong working tree.
Đang làm dở: —
Bước tiếp theo: user/QA kiểm trên trình duyệt (dev/prod sau deploy) nút "Xem thêm"; cập nhật skill list-page 15b qua PR
Blocked:
