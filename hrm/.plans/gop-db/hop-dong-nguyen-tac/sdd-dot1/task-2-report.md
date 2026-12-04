# Task 2 report

Status: DONE (3 migration viết xong, CHƯA chạy; chờ user duyệt).
Files: Contract.php (TYPE_HDNT/PLBS_HDNT/DHNT/PLG_DHNT, PRINCIPLE_TYPES theo hằng, TYPE_LABELS, isPrinciple/isHdnt/isDhnt, getNextCode HĐNT_/DHNT_ đếm theo đúng type, casts until_date/extend_until_date/credit_limit/payment_slow_limit), ContractProductPrice.php (cast allocated_price), Quotation.php (cast is_principle + isPrinciple()), 3 migration, PrincipleContractModelTest.php.
Tests: PrincipleContractModelTest 3/3 OK (không cần cột mới), PrincipleNoLeakTest 10 OK, ContractAnnexModelTest 5 OK. RED trước khi code: không chụp bằng chứng riêng (test dùng hằng/nhãn mới nên sẽ fail trước thay đổi).
Pretend (--pretend --force; thiếu --force thì hỏi xác nhận vì APP_ENV=production):
1) hrm_contracts: add until_date date, extend_until_date date, extend_from_status tinyint, extend_reason text, extend_rejected_reason text, credit_limit decimal(20,2), payment_method tinyint, duration_payment_day int, payment_slow_limit decimal(20,2), payment_method_content text (tất cả null); add index hrm_contracts_principle_lookup_index (type, customer_id, price_type_id, status).
2) hrm_contract_product_prices: add allocated_price decimal(20,2) null.
3) quotations: add is_principle tinyint not null default 0; add index quotations_is_principle_index.
Concern: test fixture đổi code companies/departments trong transaction (rollback). Migration 1 kiểm index bằng SHOW INDEX.
