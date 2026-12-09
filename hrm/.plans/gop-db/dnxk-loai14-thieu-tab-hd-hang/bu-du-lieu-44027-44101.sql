-- Bù tab HĐ hãng + SL đề nghị xuất cho ĐNXK 44027 (PYCXH-49685) và 44101 (PYCXH-49765).
-- Mặc định ROLLBACK. Chỉ đổi thành COMMIT khi user ra lệnh chạy thật.
-- Phiếu đã đổi trạng thái, đã có tab hoặc đã có PXK thì tự bỏ qua; chạy lại không cộng 2 lần.
START TRANSACTION;

SELECT id, status, firm_contract_id FROM warehouse_export_requests WHERE id IN (44027, 44101) FOR UPDATE;

CREATE TEMPORARY TABLE tmp_fix14 AS
SELECT w.id AS dnxk_id, tp.firm_contract_id, tp.firm_contract_tab_id, tp.firm_contract_tab_product_id AS line_id,
       d.product_id, d.unit_id, d.qty, r.need_repair, t.name AS tab_name
FROM warehouse_export_requests w
JOIN product_export_requests r ON r.id = w.product_export_request_id
JOIN warehouse_export_request_details d ON d.parent_id = w.id AND d.qty > 0
JOIN product_export_request_tab_products tp ON tp.product_export_request_id = r.id AND tp.product_id = d.product_id
     AND tp.unit_id = d.unit_id AND tp.need_export = 1 AND tp.qty > 0
JOIN product_export_request_tabs t ON t.parent_id = r.id AND t.firm_contract_tab_id = tp.firm_contract_tab_id
WHERE w.id IN (44027, 44101) AND w.type = 14 AND w.status = 2
  AND NOT EXISTS (SELECT 1 FROM warehouse_export_request_tabs x WHERE x.parent_id = w.id)
  AND NOT EXISTS (SELECT 1 FROM warehouse_exports e WHERE e.warehouse_export_request_id = w.id);

-- Phải ra: 44027 = 11 dòng / SL 20; 44101 = 1 dòng / SL 1
SELECT dnxk_id, COUNT(*) so_dong, COUNT(DISTINCT line_id) so_dong_hd, SUM(qty) tong_sl FROM tmp_fix14 GROUP BY dnxk_id;

INSERT INTO warehouse_export_request_tabs (parent_id, firm_contract_id, firm_contract_tab_id, name, created_at, updated_at)
SELECT DISTINCT dnxk_id, firm_contract_id, firm_contract_tab_id, tab_name, NOW(), NOW() FROM tmp_fix14;

INSERT INTO warehouse_export_request_tab_products
  (parent_id, warehouse_export_request_id, firm_contract_id, firm_contract_tab_id, product_id, unit_id, need_export, qty, created_at, updated_at)
SELECT t.id, f.dnxk_id, f.firm_contract_id, f.firm_contract_tab_id, f.product_id, f.unit_id, 1, f.qty, NOW(), NOW()
FROM tmp_fix14 f JOIN warehouse_export_request_tabs t ON t.parent_id = f.dnxk_id AND t.firm_contract_tab_id = f.firm_contract_tab_id;

UPDATE warehouse_export_requests w JOIN (SELECT DISTINCT dnxk_id, firm_contract_id FROM tmp_fix14) f ON f.dnxk_id = w.id
SET w.firm_contract_id = f.firm_contract_id;

UPDATE firm_contract_tab_products p JOIN tmp_fix14 f ON f.line_id = p.id
SET p.warehouse_exported_qty = COALESCE(p.warehouse_exported_qty, 0) + f.qty, p.need_repair = IF(f.need_repair = 1, 1, 0);

-- Kiểm: SL đã đề nghị không vượt SL hợp đồng
SELECT p.id, p.product_id, p.quantity, p.warehouse_exported_qty, p.need_repair
FROM firm_contract_tab_products p JOIN tmp_fix14 f ON f.line_id = p.id;

ROLLBACK;
DROP TEMPORARY TABLE IF EXISTS tmp_fix14;
