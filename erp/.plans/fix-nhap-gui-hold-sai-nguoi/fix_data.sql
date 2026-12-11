-- Fix data PNH nhập gửi (type 14) giữ hàng nhầm người — 11/12/2026. CHƯA CHẠY, chờ user duyệt.
-- Hold đúng: 555→9 (185/KH12797/SP28744 +96), 556→289 (160/KH7443/SP38466 +30),
--            557→545 (160/KH7443/SP40405 +168), 558→125 (185/KH12797/SP40405 +336). 4 hold sai chưa bị xuất.
START TRANSACTION;
UPDATE hold_details SET qty = qty + 96  WHERE id = 9   AND employee_id = 185;
UPDATE hold_details SET qty = qty + 30  WHERE id = 289 AND employee_id = 160;
UPDATE hold_details SET qty = qty + 168 WHERE id = 545 AND employee_id = 160;
UPDATE hold_details SET qty = qty + 336 WHERE id = 125 AND employee_id = 185;
UPDATE hold_detail_logs SET hold_detail_id = 9   WHERE id = 14937 AND hold_detail_id = 555;
UPDATE hold_detail_logs SET hold_detail_id = 289 WHERE id = 14938 AND hold_detail_id = 556;
UPDATE hold_detail_logs SET hold_detail_id = 545 WHERE id = 14939 AND hold_detail_id = 557;
UPDATE hold_detail_logs SET hold_detail_id = 125 WHERE id = 14940 AND hold_detail_id = 558;
DELETE FROM hold_details WHERE id IN (555,556,557,558)
  AND NOT EXISTS (SELECT 1 FROM (SELECT hold_detail_id FROM hold_detail_logs WHERE hold_detail_id IN (555,556,557,558)) x);
-- Người yêu cầu về đúng người lập YCNH
UPDATE warehouse_import_requests SET employee_created_request_id = 185 WHERE id IN (13077,13078);
UPDATE warehouse_import_requests SET employee_created_request_id = 160 WHERE id = 13101;
UPDATE warehouse_imports SET employee_created_request_id = 185 WHERE id IN (13837,13838);
UPDATE warehouse_imports SET employee_created_request_id = 160 WHERE id = 13834;
UPDATE product_imports SET employee_created_request_id = 185 WHERE id IN (18425,18427);
UPDATE product_imports SET employee_created_request_id = 160 WHERE id = 18426;
-- Kiểm: SELECT id,employee_id,qty FROM hold_details WHERE id IN (9,125,289,545,555,556,557,558);
COMMIT;
