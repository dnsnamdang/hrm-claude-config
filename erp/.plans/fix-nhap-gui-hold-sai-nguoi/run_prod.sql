START TRANSACTION;
UPDATE hold_details SET qty = qty + 96  WHERE id = 9   AND employee_id = 185;
UPDATE hold_details SET qty = qty + 30  WHERE id = 289 AND employee_id = 160;
UPDATE hold_details SET qty = qty + 168 WHERE id = 545 AND employee_id = 160;
UPDATE hold_details SET qty = qty + 336 WHERE id = 125 AND employee_id = 185;
UPDATE hold_detail_logs SET hold_detail_id = 9   WHERE id = 14937 AND hold_detail_id = 555;
UPDATE hold_detail_logs SET hold_detail_id = 289 WHERE id = 14938 AND hold_detail_id = 556;
UPDATE hold_detail_logs SET hold_detail_id = 545 WHERE id = 14939 AND hold_detail_id = 557;
UPDATE hold_detail_logs SET hold_detail_id = 125 WHERE id = 14940 AND hold_detail_id = 558;
DELETE FROM hold_details WHERE id IN (555,556,557,558);
UPDATE warehouse_import_requests wir JOIN product_import_requests pir ON pir.id=wir.product_import_request_id
  SET wir.employee_created_request_id = pir.created_by WHERE wir.employee_created_request_id<>pir.created_by AND wir.created_at>='2026-12-08';
UPDATE warehouse_imports wi JOIN warehouse_import_requests wir ON wir.id=wi.warehouse_import_request_id JOIN product_import_requests pir ON pir.id=wir.product_import_request_id
  SET wi.employee_created_request_id = pir.created_by WHERE wi.employee_created_request_id<>pir.created_by AND wi.created_at>='2026-12-08';
UPDATE product_imports pi JOIN product_import_requests pir ON pir.id=pi.product_import_request_id
  SET pi.employee_created_request_id = pir.created_by WHERE pi.employee_created_request_id<>pir.created_by AND pi.created_at>='2026-12-08';
COMMIT;
