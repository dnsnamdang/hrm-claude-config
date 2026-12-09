# Plan — khoá danh mục Công ty ERP

- [x] T1 HRM BE: fillable english_name/english_address; rule Create/Update (nullable|max:255, english_name unique); createCompany seed configs
- [x] T2 HRM FE CompanyForm: 3 ô Tên tiếng Anh, Địa chỉ tiếng Anh, Website; kiểm Playwright
- [x] T3 ERP: target companies/company-edit/company-settlement/company-bonus trong ProductMovedToHrm + gắn route
- [x] T4 Test + STATUS

Ghi chú 09/12:
- Test: Modules/Human/Tests/Feature/CompanyCreateFromHrmTest.php (2 test xanh; tắt hook rice/CRM trong transaction vì local không có kết nối rice).
- Playwright /human/company/1 và /3: 3 ô nạp đúng DB; lưu cty 3 ghi english_name OK (đã trả lại giá trị cũ). Cty 1 local lưu báo "Số nhà bắt buộc" do DB local trống apartment_number — có sẵn, không liên quan.
- ERP: 10 route gắn productMovedToHrm (tổng 12 kể cả 2 route quy chế); tinker dựng link /human/company, /human/company/{id}, /human/company/{id}/config_settlement_period, /sale/regulation-config. Chưa mở trình duyệt ERP (không đăng nhập được local).

### Checkpoint — 2026-12-09 (wrap up, @nguyentrancu97)
Vừa hoàn thành: T1–T4. ✓Push gop_db: api `5559e0a10`, client `1d0327bab`, ERP `d80e166307`. 5 ô ERP không dùng thì không chuyển.
Đang làm dở: —
Bước tiếp theo: kiểm trình duyệt ERP (10 route chuyển hướng sang HRM /human/company); deploy.
Blocked: —
