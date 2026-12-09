# Plan — Mã khách hàng luồng xuất

- [x] BE: helper `CustomerCode`
- [x] BE: danh sách + Excel 5 màn (YCXH, ĐNXK, PXK, PXH, YCXBHM)
- [x] BE: API lập / sửa / chi tiết / xuất lại (YCXH 14, 15, 19; PXK xuất lại; PXH lập, chi tiết; PXBHM chi tiết)
- [x] BE: popup chọn HĐ / phiếu (8 popup)
- [x] FE: danh sách, form, chi tiết, popup
- [x] Kiểm: số query, phpunit, Playwright từng màn

### Checkpoint — 2026-12-09
Vừa hoàn thành: sửa BE + FE, kiểm API (danh sách/Excel/popup), Playwright 5 danh sách, chi tiết YCXH 12/14/15/17/19/21, sửa YCXH 14/21, PXH lập/chi tiết, PXBHM chi tiết, PXK lấy hàng (30290 tạm đổi người lập, đã trả 336), PXK xuất lại (30412 tạm status 5, đã trả 8), 7 popup + chọn HĐ loại 14/19. Tra mã gom 1 query/trang.
Đang làm dở: —
Bước tiếp theo: đã push gop_db (api 27fccaab0, client 5b1c77d87); chờ deploy.
Blocked: popup HĐ SC-BH (17) và HĐ chi phí (99) local không có dữ liệu để xem; bản in giữ mẫu cũ (ngoài phạm vi). `ProductExportFormApiTest::test_chi_tiet_du_o_nhu_erp` đỏ do DB local thiếu works id 29, không liên quan.
