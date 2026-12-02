# Plan — Chỉnh UI bảng chi tiết màn Tạo báo giá

Màn: Quản lý Báo giá → Tạo báo giá (`pages/assign/quotations/_id/edit.vue`, dùng chung cho create.vue).

## Phase 1 — Điều chỉnh cột + thanh cuộn ngang + header

### FE
- [x] AC1: Đặt độ rộng 3 cột "Thành tiền nhập", "Thành tiền bán", "Thành tiền sau VAT" = 130px (bằng cột "Giá nhập"); bỏ `white-space:nowrap` để text tự xuống dòng
- [x] AC2: Thêm thanh cuộn ngang phía trên bảng (`products-scroll-top` + spacer), đồng bộ 2 chiều với vùng cuộn dưới (`products-scroll`); spacer width = table.scrollWidth, cập nhật qua ResizeObserver
- [x] Header căn giữa (`text-align:center !important` để đè `.text-right` Bootstrap) + phân cách cột (`border-right`) + cho phép wrap
- [x] Wiring: `setupTopScrollbar`/`teardownTopScrollbar`/`syncTopScrollbarWidth`/`onTopScrollbarScroll`/`onBodyScrollbarScroll` trong mounted/beforeDestroy

## Phase 2 — Nới rộng cột tiền cho dễ đọc (2026-07-08)

### FE
- [x] Bỏ `white-space:normal; word-break:break-word` trong `.sticky-head th` (rule này làm header bẻ dọc từng ký tự khi cột hẹp/bảng rỗng) → header bẻ theo ranh giới từ, đọc được
- [x] Đổi 5 cột tiền (Giá nhập, Thành tiền nhập, Giá bán, Thành tiền bán, Thành tiền sau VAT) từ `width:130px` → `min-width:150px; white-space:nowrap`; Tiền VAT `min-width:130px; nowrap` → header luôn 1 dòng, đủ rộng, các cột tiền chính bằng nhau (150px)
- [x] Verify Playwright: header các cột tiền 150px, nowrap, đọc rõ; cột ngắn (Thao tác...) bẻ theo từ không còn dọc từng ký tự

### Checkpoint — 2026-07-08
Vừa hoàn thành: toàn bộ Phase 1 (AC1 + AC2 + header căn giữa/phân cách) — CODE DONE + VERIFIED (Playwright)
Verify (màn /assign/quotations/create, login qua API token, viewport 760px ép tràn):
- AC1: 4 cột Giá nhập / TT nhập / TT bán / TT sau VAT offsetWidth bằng nhau (~30-32px khi bảng rỗng); trước đây 130/150/150/170
- AC2: bảng tràn (scrollWidth 1088 > client 675) → thanh cuộn trên hiện; kéo top→body và body→top đồng bộ 2 chiều; spacer tự cập nhật qua ResizeObserver
- Header: allHeaderCentered=true (text-align center đè .text-right), border-right 1px phân cách; ảnh xác nhận trực quan
Đang làm dở: không
Bước tiếp theo: user verify browser với dữ liệu thật (chọn dự án + thêm hàng để thấy cột 130px đầy đủ)
Blocked:

## Fix 2026-10-13 — bảng chi tiết báo giá cuộn ngang bị giật (nhánh gop_db)
- [x] Bỏ cặp `products-scroll-top`/`products-scroll` tự viết (cờ `_syncingScroll` bật/tắt đồng bộ → scroll event tới khung hình sau gán ngược lại → giật), thay bằng `V2BaseTableScroll` ở `quotations/_id/edit.vue` (create dùng chung) + `summary-quotations/components/SummaryQuotationForm.vue`
- [x] Tách logic đồng bộ đúng ra `utils/scrollSync.js` (`bindScrollSync` cho addEventListener ở mounted, `createScrollSyncHandlers` cho @scroll trên template/popup) — áp cho 7 bảng báo cáo `pages/assign/report/*/components/*Table.vue`, `QuotationProductSearchModal`, `ChooseErpCustomerModal`, `finance/.../CustomerSearchModal`; `AddCustomer.vue` chỉ đồng bộ 1 chiều nên không giật, giữ nguyên
- [x] Verify cuộn mượt 600px (Chromium headless đầy đủ): code cũ dừng ở 1–3px, code mới tới đích + thanh kia khớp — bảng báo giá, popup thêm hàng hoá, 5/7 bảng báo cáo (meeting-by-market, performance-by-solutions chưa có dữ liệu để test); 2 popup chọn KH chưa mở được để test

## Ngày 02/12/2026 (@junfoke)
- [x] 02/12/2026 — Tính năng mới #11518 (báo giá): checkbox "Chỉ hiện hàng cha" ở màn Tạo / Sửa / Xem, mặc định không tick, đặt cạnh nút Thêm nhóm trên thanh tab (dính khi cuộn; màn Xem đứng đầu cụm nút). Tick thì chỉ ẩn dòng con trên bảng, tổng tiền / VAT / bảng tổng hợp / dữ liệu lưu vẫn đủ cha–con. Kiểm Playwright báo giá 497 (16 dòng con ẩn/hiện, số tổng không đổi). Commit + push `develop`: client `2190c115f` (`edit.vue`, `index.vue`). Issue đang giao Manh Cuong ⇒ user báo lại.
