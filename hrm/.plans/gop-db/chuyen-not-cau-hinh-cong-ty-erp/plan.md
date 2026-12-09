# Plan — chuyển nốt cấu hình công ty ERP sang HRM

Design: design.md cùng thư mục.

- [x] T1 BE registry: thêm 7 field + bảng con CSKH; gỡ per_discount_*, quotation_footer, maximum_market_cost_percent (2 tab), profit_percent
- [x] T2 BE validate: chống trùng tháng bảng CSKH (input `subtable_customer_care_intervals`)
- [x] T3 Test: sửa RegulationTabRegistryTest / RegulationScalarTabsTest; thêm test lưu bảng CSKH + trùng tháng; chạy phpunit MasterData (không song song)
- [x] T4 FE data.js: thêm ô theo nhãn khớp 1-1, gỡ ô ẩn; kiểm Playwright 3 tab (Chiết khấu, Báo giá, XNK) + tab Quy chế khác
- [x] T5 ERP: target `company-regulations` trong ProductMovedToHrm + gắn 2 route; form.blade gỡ ô cấu hình + link HRM; CompaniesController store/update bỏ rule + gán; php -l, mở thử màn
- [x] T6 Cập nhật STATUS.md

Ghi chú 09/12:
- T4 Playwright: Chiết khấu 5 ô, Báo giá 19 ô + bảng CSKH (nạp 2/6/9/12/24, thêm dòng trùng → báo đỏ đúng dòng, không lưu), XNK có "Giá trị giữ hàng khác", Giá bán 4 ô, Quy chế khác (phòng ban) chỉ còn Quỹ rủi ro. Ô hệ số type=number Chromium hiện `1,2` theo locale máy — giá trị thật 1.2, giống ô hệ số cũ.
- T5: không đăng nhập được ERP local bằng tài khoản test → kiểm bằng biên dịch blade + php -l + gọi middleware qua tinker (GET 403 trang báo đúng câu/link, AJAX POST 403 JSON redirect_url).
- ERP form Sửa công ty: thay toàn bộ ô cấu hình bằng 1 dòng link HRM; store/update thôi ghi 21 cột (cột NOT NULL đều có default 0 nên tạo công ty mới không lỗi); bỏ vòng kiểm kho KM thuộc công ty (ô đã chuyển HRM).

### Checkpoint — 2026-12-09 (wrap up, @nguyentrancu97)
Vừa hoàn thành: T1–T6. ✓Push gop_db: api `3edf9731d`, client `1e872cc3b`, ERP `17e11458e6`. 34 test Regulation xanh. User chốt: KHÔNG chuyển "% quỹ trích trước lợi nhuận"; các ô mới không bắt buộc.
Đang làm dở: —
Bước tiếp theo: kiểm trình duyệt màn Sửa công ty / Quy chế công ty trên ERP (local không đăng nhập được); deploy. Chưa đưa lên develop.
Blocked: —
