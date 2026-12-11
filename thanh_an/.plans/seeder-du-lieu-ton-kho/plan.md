# Seeder dữ liệu tồn kho giả (test trên dev-thanhan) — @khoipv

Bắt đầu 11/12/2026. Yêu cầu: seeder tạo NHIỀU dữ liệu tồn kho để test trên https://dev-thanhan.dnsmedia.vn/,
gồm cả trường hợp hàng nhập về giữ cho HĐ bán, đầy đủ dữ liệu.

## Quyết định
- Đi đúng luồng nhập kho như `ExportRequestFakeDataSeeder`: đơn mua (Hoàn thành) → phiếu giao hàng (đã giao về kho) → PNK Đã nhập kho
  → ghi tồn bằng `WarehouseReceiptService::writeStock` (sổ tồn + thẻ kho PNK + seri).
- Kho giả riêng, tiền tố `TESTTK-` (không trùng `FAKE-` của seeder ĐNXK → 2 seeder dọn độc lập).
- Không sửa HĐ / hàng hóa / KH thật — chỉ đọc để làm mục đích giữ hàng.
- Không tạo PXK đã duyệt (duyệt cộng SL đã xuất vào HĐ thật, dọn không hoàn lại được).

## Phase 1 — BE
- [x] `Modules/Warehouse/Database/Seeders/StockFakeDataSeeder.php` — 4 kho, ~40 PNK rải 6 tháng, lô HSD đủ loại (hết hạn / cận date / còn xa / không HSD), giữ cho HĐ bán, seri, ĐVT quy đổi
- [x] `StockFakeDataCleanSeeder.php` — chỉ dọn
- [x] Chạy thử local + kiểm số liệu sổ tồn = tổng thẻ kho
- [x] Fix lỗi dev 11/12: `line(): Argument #2 ($unitId) null` — pool dòng tồn chung lẫn mã hàng nạp từ HĐ bán không có ĐVT chính → tách `$pool` riêng (chỉ mã có ĐVT chính) cho dòng tồn chung + khách lẻ

## Kết quả chạy local 11/12/2026 (DB thanhan_stag_07052026, ~35 giây)
4 kho · 48 PNK (15/06 → 04/12/2026) · 522 dòng · 1061 lô · 54 seri · 86 dòng giữ hàng cho 25 HĐ bán.
Sổ tồn 952 dòng (tồn chung 798, giữ KH + HĐ 140, giữ KH không HĐ 14; hết hạn 81, cận date 144, không HSD 144, không số lô 46),
thẻ kho 1061 dòng, 102 lô nhập lại nhiều đợt, 38 dòng nhập thiếu, 4 dòng giữ 2 HĐ. Đối soát: sổ tồn = tổng thẻ kho (0 lệch), KH giữ = KH của HĐ (0 sai).
Chạy lại lần 2: dọn sạch rồi tạo lại đúng số cũ.

### Checkpoint — 11/12/2026
Vừa hoàn thành: seeder + seeder dọn, chạy thử local đạt
Đang làm dở: —
Đã push `thanhan-dev` (API `f9ab6f56`).
Bước tiếp theo: deploy API lên dev-thanhan rồi chạy `php artisan db:seed --class="Modules\Warehouse\Database\Seeders\StockFakeDataSeeder"` (nếu APP_ENV=production sẽ hỏi xác nhận, gõ yes; chạy --no-interaction thì tự hủy). Chạy trên dev lần 1 lỗi unitId null → đã sửa local (chạy lại đạt), Đã push bản sửa `thanhan-dev` (API `fe576a39`).
Blocked:
