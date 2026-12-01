# Seeder HĐ test cho YCXH loại "Xuất bán hợp đồng" (21) — @khoipv

Màn: `/finance/product-export-requests/create` · popup chọn HĐ = `ProductExportRequestPickerService::hrmContracts`.

## Tasks
- [x] Đọc điều kiện lọc HĐ của loại 21 (HĐ/PLBS do chính người đăng nhập lập, cùng công ty, Có hiệu lực/Đang thực hiện,
      có effective_date + execution_deadline_days > 0 + execution_end_date, còn dòng CHA chưa xuất)
- [x] Viết `hrm-api/Modules/Assign/Database/Seeders/ProductExportRequestContractTestDataSeeder.php` (khuôn
      `HandoverProductRecordTestDataSeeder`): 5 HĐ type 1 Có hiệu lực + báo giá Trúng thầu riêng, mỗi HĐ 3 dòng hàng cha
      SL 10, hàng còn tồn ≥ 20 ở kho công ty; tag mã `TEST-YCXHHD`, mặc định dry-run, có chế độ CLEAN
- [x] Dry-run local OK (id 51–55, rollback)
- [x] Commit + push develop (api `3f661c374`, 01/12/2026)
- [ ] User chạy thật trên dev: `EXPORT_CONTRACT_TEST_DATA=1 php artisan db:seed --class="Modules\Assign\Database\Seeders\ProductExportRequestContractTestDataSeeder"`

Ghi chú: user ban đầu muốn 1 PLBS + 1 báo giá chưa trúng thầu + 3 HĐ, sau chốt "cứ tạo 5 HĐ" (01/12/2026).
Local DB chưa chạy migration Phase 40 (`hrm_contracts.type`, `root_contract_id`, `decreased_qty`) → popup chọn HĐ
không chạy được ở local, chưa kiểm chứng popup bằng dữ liệu seed.
