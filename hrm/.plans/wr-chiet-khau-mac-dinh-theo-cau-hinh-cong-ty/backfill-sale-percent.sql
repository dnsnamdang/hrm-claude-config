-- =============================================================================
-- Backfill sale_percent cho PHIẾU CUNG CẤP THÔNG TIN (wr_service_quotations.type = 0)
-- Feature: wr-chiet-khau-mac-dinh-theo-cau-hinh-cong-ty  (08/12/2026)
--
-- Vì sao cần: HRM trước đây không port cơ chế ERP tự điền sale_percent khối Sửa chữa từ cấu
-- hình công ty (companies.old_customer_discount_percent / _supplies_percent). Phiếu tạo native
-- trên HRM trước khi vá có khối Sửa chữa sale_percent = 0 → cột Chiết khấu luôn 0. Code đã vá
-- (chỉ áp cho phiếu TẠO MỚI từ nay); script này sửa DỮ LIỆU phiếu CŨ.
--
-- SCOPE (user chốt 08/12/2026):
--   • Chỉ phiếu CHƯA có báo giá/HĐ: type = 0 AND status IN (2 = Chờ làm báo giá, 9 = Không duyệt).
--     KHÔNG đụng status 4/5/8 (đã sinh báo giá/HĐ).
--   • Chỉ dòng đang sale_percent = 0 / NULL (GIỮ nguyên dòng người lập đã tự nhập %).
--   • Lấy % theo CÔNG TY CỦA PHIẾU (wr_service_quotations.company_id).
--   • Chỉ khối SỬA CHỮA: device handle_type = 1. KHÔNG đụng Bảo hành (handle_type = 0, dùng
--     discount_cost nhập tay) và KHÔNG đụng Bảo dưỡng (bảng wr_service_quotation_extend_*).
--   • Dịch vụ (Công + choose_services): áp old_customer_discount_percent, TRỪ thiết bị
--     type IN ('ncck','new') → giữ 0 (đúng ERP).
--   • Vật tư (choose_product_items): áp old_customer_discount_supplies_percent (mọi loại thiết bị).
--
-- "Tính lại tiền & tổng": KHÔNG cần cập nhật cột nào khác. Với phiếu type = 0, 4 cột tổng bảng
--   chính luôn = 0, và chiết khấu khối Sửa chữa được TÍNH LIVE từ sale_percent lúc hiển thị/in
--   (utils/wrServiceQuotationMoney.js::repairTotals + WrServiceQuotationPrintService). Không có
--   cột "số tiền chiết khấu" lưu sẵn cho khối Sửa chữa (cột discount_cost chỉ phục vụ Bảo hành).
--
-- AN TOÀN: idempotent (chỉ chạm dòng = 0), chạy lại nhiều lần không đổi thêm. CHẠY DRY-RUN
--   (phần A) trước, đối chiếu số dòng, rồi mới chạy UPDATE (phần B) trong transaction.
-- =============================================================================

-- ------------------------------------------------------------------ A. DRY-RUN
-- Đếm số dòng SẼ đổi theo từng bảng. Chạy trước, ghi lại số liệu.

SELECT 'A1_device_cong' AS buoc, COUNT(*) AS so_dong_se_doi
FROM wr_service_quotation_products p
JOIN wr_service_quotations q ON q.id = p.wr_service_quotation_id
JOIN companies c ON c.id = q.company_id
WHERE q.type = 0 AND q.status IN (2, 9)
  AND p.handle_type = 1
  AND (p.type IS NULL OR p.type NOT IN ('ncck', 'new'))
  AND (p.sale_percent IS NULL OR p.sale_percent = 0)
  AND c.old_customer_discount_percent > 0;

SELECT 'A2_dich_vu' AS buoc, COUNT(*) AS so_dong_se_doi
FROM wr_service_quotation_product_services s
JOIN wr_service_quotation_products p ON p.id = s.wr_service_quotation_product_id
JOIN wr_service_quotations q ON q.id = p.wr_service_quotation_id
JOIN companies c ON c.id = q.company_id
WHERE q.type = 0 AND q.status IN (2, 9)
  AND p.handle_type = 1
  AND (p.type IS NULL OR p.type NOT IN ('ncck', 'new'))
  AND (s.sale_percent IS NULL OR s.sale_percent = 0)
  AND c.old_customer_discount_percent > 0;

SELECT 'A3_vat_tu' AS buoc, COUNT(*) AS so_dong_se_doi
FROM wr_service_quotation_product_items i
JOIN wr_service_quotation_products p ON p.id = i.wr_service_quotation_product_id
JOIN wr_service_quotations q ON q.id = p.wr_service_quotation_id
JOIN companies c ON c.id = q.company_id
WHERE q.type = 0 AND q.status IN (2, 9)
  AND p.handle_type = 1
  AND (i.sale_percent IS NULL OR i.sale_percent = 0)
  AND c.old_customer_discount_supplies_percent > 0;

-- --------------------------------------------------------------------- B. APPLY
-- Mở transaction, chạy 3 UPDATE, KIỂM số dòng rowCount khớp dry-run rồi mới COMMIT.

START TRANSACTION;

-- B1. Công của thiết bị khối Sửa chữa (trừ ncck/new)
UPDATE wr_service_quotation_products p
JOIN wr_service_quotations q ON q.id = p.wr_service_quotation_id
JOIN companies c ON c.id = q.company_id
SET p.sale_percent = c.old_customer_discount_percent
WHERE q.type = 0 AND q.status IN (2, 9)
  AND p.handle_type = 1
  AND (p.type IS NULL OR p.type NOT IN ('ncck', 'new'))
  AND (p.sale_percent IS NULL OR p.sale_percent = 0)
  AND c.old_customer_discount_percent > 0;

-- B2. Dịch vụ kèm theo (choose_services) dưới thiết bị Sửa chữa (trừ parent ncck/new)
UPDATE wr_service_quotation_product_services s
JOIN wr_service_quotation_products p ON p.id = s.wr_service_quotation_product_id
JOIN wr_service_quotations q ON q.id = p.wr_service_quotation_id
JOIN companies c ON c.id = q.company_id
SET s.sale_percent = c.old_customer_discount_percent
WHERE q.type = 0 AND q.status IN (2, 9)
  AND p.handle_type = 1
  AND (p.type IS NULL OR p.type NOT IN ('ncck', 'new'))
  AND (s.sale_percent IS NULL OR s.sale_percent = 0)
  AND c.old_customer_discount_percent > 0;

-- B3. Vật tư thay thế (choose_product_items) dưới thiết bị Sửa chữa (mọi loại thiết bị)
UPDATE wr_service_quotation_product_items i
JOIN wr_service_quotation_products p ON p.id = i.wr_service_quotation_product_id
JOIN wr_service_quotations q ON q.id = p.wr_service_quotation_id
JOIN companies c ON c.id = q.company_id
SET i.sale_percent = c.old_customer_discount_supplies_percent
WHERE q.type = 0 AND q.status IN (2, 9)
  AND p.handle_type = 1
  AND (i.sale_percent IS NULL OR i.sale_percent = 0)
  AND c.old_customer_discount_supplies_percent > 0;

-- Số dòng mỗi UPDATE phải khớp A1/A2/A3. Khớp → COMMIT; lệch → ROLLBACK.
-- COMMIT;
-- ROLLBACK;
