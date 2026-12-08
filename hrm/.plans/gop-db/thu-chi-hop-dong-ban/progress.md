# SDD ledger — plan: HRM/.plans/gop-db/thu-chi-hop-dong-ban/plan.md
Ruling: không commit nên không dùng script task-start/task-done/review-package (cắt theo commit); ledger ghi tay ở đây, review cuối đọc diff chưa commit — sai thì chỉ mất mốc commit từng task.
Pre-flight: Task 3 dùng kết quả Task 1 + 2 qua server; Task 1 và 2 không chung interface.
Mốc gốc c166bb536: --filter 'ContractPaymentSchedule|Principle|Annex' = 371 ca, 1 lỗi sẵn (QuotationPrincipleTest: rehearsal thiếu cột vehicle_brand_id).
Task 1: code xong, RED "thu:mac_dinh: thiếu" → PrincipleNoLeak + AnnexNoLeak 27/27 OK.
Task 2: Ruling: test trong plan dùng ngày 12/11 cho cả ĐHNT là sai (ĐHNT "Kể từ ngày ký" tính từ hiệu lực, chốt 05/12) ⇒ đổi ngày kiểm 16/11, không đổi code — sai thì chỉ ảnh hưởng test.
Task 2: code xong, RED (300tr≠200tr; 50tr≠0) → 377 ca, chỉ còn 1 lỗi sẵn có.
Task 3: e2e thêm 4 ca "thu chi" vào principle-orders.spec.ts + 1 kiểm câu chú thích ở contracts-payment-schedule.spec.ts (2/2 qua).
Task 3: sự cố: lượt e2e đầu dọn lỗi (sai tên cột) ⇒ sót bản ghi Quy chế phòng 124; đã kiểm giá trị phòng nguyên gốc, xoá đúng 8 version + 6 lịch sử + 40 job thông báo của e2e. .env worktree đổi QUEUE_CONNECTION sync→database để không bắn push thật.
Task 3: PHÁT HIỆN (chờ user): mã ĐHNT trong popup/bảng thu chi dẫn /assign/contracts/{id} ⇒ "Không tìm thấy hợp đồng" (đo Playwright). Sửa cần thêm file FE ngoài phạm vi đã xin phép ⇒ chưa sửa.
Task 1–3: xong (không commit). PHPUnit 378 ca / 1 lỗi sẵn; e2e 19/19 + 2/2.
Final: review độc lập: 0 Critical, 2 Important (Hủy duyệt khi phiếu chờ; Hết hiệu lực đơn đã cọc) đã tự kiểm trong code, đúng; cách sửa ngoài phạm vi ⇒ chờ user.
Final: fixed M1 thiếu ca nhắc thu: test_lenh_nhac_thu_khong_quet_dhnt (đỏ khi bỏ onlyContracts).
Final: minor (deferred): chưa có ca duyệt + hạch toán phiếu thật cho ĐHNT; YC điều chỉnh công nợ và YC hạch toán bổ sung chỉ có PHPUnit, chưa e2e; lệnh dọn e2e xoá cả phiếu đề nghị có dòng đơn e2e.
Task 4: fixed A/B/C (user cho phép 08/12). B: test_cancel_approve_blocked_by_pending_money_documents, test_pending_money_documents_queried_once_per_request; C: test_paid_order_kept_when_hdnt_expires, đều RED→GREEN. A: kiểm href ở cả 4 chỗ bằng e2e (chưa chạy ca đỏ riêng, lỗi đã đo trước khi sửa). Review độc lập chưa đọc phần Task 4.
Task 5: fixed link ĐHNT ở 5 báo cáo công nợ — e2e RED (5/5 sai) → GREEN, principle-orders 22/22.
