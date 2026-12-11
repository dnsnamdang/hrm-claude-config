-- Bù ngày bàn giao + hạn thanh toán cho HĐ có PXH lập trên HRM (09-11/12/2026) đã xuất + hạch toán hết.
-- handover_date = thời điểm PXH cuối (lúc ERP lẽ ra đã ghi), payment_overdue_date = đó + over_date ngày.
-- HĐ cần lắp đặt (32836, 31579): chưa có biên bản nghiệm thu → handover_date giữ NULL (y ERP), chỉ đặt hạn TT.
-- Guard: chỉ chạm dòng còn trống payment_overdue_date.
START TRANSACTION;
UPDATE firm_contracts f JOIN (
  SELECT IF(c.type IN (2,5), c.parent_contract_id, c.id) root, MAX(p.created_at) last_pxh
  FROM product_exports p JOIN firm_contracts c ON c.id = p.firm_contract_id
  WHERE p.type IN (14,15) GROUP BY root
) x ON x.root = f.id
SET f.handover_date = IF(f.need_install = 1, NULL, x.last_pxh),
    f.payment_overdue_date = DATE_ADD(x.last_pxh, INTERVAL f.over_date DAY)
WHERE f.id IN (32908,32911,31043,32912,32380,32836,32013,32529,32249,32651,32092,32748,32864,32493,32744,32809,32595,31579)
  AND f.payment_overdue_date IS NULL;
UPDATE wr_service_contracts w JOIN (
  SELECT IF(c.type = 3, c.parent_id, c.id) root, MAX(p.created_at) last_pxh
  FROM product_exports p JOIN wr_service_contracts c ON c.id = p.wr_service_contract_id
  WHERE p.type IN (16,17) GROUP BY root
) x ON x.root = w.id
SET w.handover_date = x.last_pxh,
    w.payment_overdue_date = DATE_ADD(x.last_pxh, INTERVAL w.over_date DAY)
WHERE w.id IN (9487,8959,8935) AND w.payment_overdue_date IS NULL;
-- Kỳ vọng: 18 + 3 dòng. Lệch thì ROLLBACK.
COMMIT;
