# HĐ bán hàng — Điều khoản thanh toán không trừ giảm giá (báo lỗi chat 08/12) — @cuong61n

Nguồn: Đỗ Quốc Việt (HN_KD1) nhắn 08/12 09:17 — chi tiết HĐ có giảm giá nhưng tab Điều khoản thanh toán vẫn theo giá net ban đầu.

## Phase 1 — Điều tra
- [x] 08/12 Kiểm dữ liệu PROD (`hrm_erp_gop`, chỉ đọc): 2 HĐ đang tạo có giảm giá lập ở HĐ (báo giá GG = 0) lưu "Số tiền thanh toán" = giá trị báo giá TRƯỚC GG
  - HĐ id 10 `HĐ_TPSG_KV2_26_0001_VW_BINHDUONG`: tổng sau VAT 52,008,480 — đợt 100% lưu 54,734,400 (= tổng báo giá 640)
  - HĐ id 23 `HĐ_TPSG_KV3_26_0001_0812-FVL`: tổng sau VAT 169,195,500 — đợt 100% lưu 177,908,400 (= tổng báo giá 744)
  - Các HĐ có GG còn lại (1, 9, 11, 13, 14) khớp vì GG đã có từ báo giá hoặc = 0
- [x] 08/12 Lần gốc code (gop_db-client): `pages/assign/contracts/_id/edit.vue` computed `scheduleTotal` trả `contract.total_after_vat` = snapshot báo giá lúc lập (hoặc số BE trả lúc mở), KHÔNG tính lại khi sửa GG trên HĐ (chỉ ĐHNT dùng `paymentSummary.total.sau_thue` sống). `paymentsPayload()` gửi `amount = % × scheduleTotal` cố định ⇒ BE lưu số cũ; `ContractPaymentScheduleService::amountDue()` ưu tiên `amount` đã lưu ⇒ tab Điều khoản ở màn chi tiết hiện số trước GG. Gửi duyệt sẽ bị BE chặn "Tổng các lần thanh toán phải bằng giá trị hợp đồng".

## Phase 2 — Sửa (user chốt 08/12: sửa + test kỹ; UPDATE thẳng prod)
- [x] 08/12 Dữ liệu PROD: HĐ id 23 người lập đã tự xoá trước khi sửa. HĐ id 10 `UPDATE hrm_contract_process_payments SET amount=52008480.00 WHERE id=18` (cũ 54,734,400, có điều kiện giữ giá trị cũ, 1 dòng). Rà lại toàn bảng: không còn đợt nào lệch % × tổng > 1đ
- [x] 08/12 FE `edit.vue` computed `scheduleTotal`: HĐ bán hàng dùng tổng sống `paymentSummary.total.sau_thue` (làm tròn 2 số lẻ, không làm tròn đồng — tránh lệch > 1đ với tổng lẻ); đang nạp (`loading`) giữ `contract.total_after_vat` để không xoá số tiền đã lưu khi mở màn. Watcher `contractTotal` của `ContractPaymentTermsTable` tự nạp lại số tiền các đợt theo % khi đổi GG — chưa commit
- [x] 08/12 Test local (client :3002 + API :8003 gop_db, DB local_hrm_erp — chạy thêm 49 migration còn thiếu + catalog-sync; gắn tạm tính chất hàng cho BG-2026-00097 để qua luật DSTC, test xong đã hoàn trả). HĐ test id 2459 `TEST-GG-DKTT-0812`:
  - Lập từ báo giá không GG (159,624,000) → GG mặt hàng 5% ⇒ tổng 154,774,800, tab Điều khoản theo đúng số mới
  - 2 đợt 30/70, sửa tay số tiền rồi đổi GG 10% ⇒ số tiền các đợt tự nạp lại theo % (149,925,600)
  - Sửa tay rồi Lưu nháp ⇒ payload giữ số sửa tay; gõ lại % ⇒ payload 44,977,680 + 104,947,920 = 149,925,600; BE lưu `total_after_vat` 149,925,600 khớp
  - Màn chi tiết tab Điều khoản: Phải thu 44,977,680 / 104,947,920, tổng 149,925,600
  - Màn Sửa: mở lại giữ nguyên số đã lưu (kể cả số sửa tay 45,000,000 / 104,925,600), bấm Quay lại không hiện cảnh báo chưa lưu
  - Đổi sang GG tổng 3% + Phân bổ tự động ⇒ 154,835,280; lưu ⇒ đợt 46,450,584 + 108,384,696 khớp BE; `submitErrors` BE không báo lệch tổng
  - Trạng thái: đã push `9a5dabd3c` lên `gop_db` (hrm-client) 08/12
- [x] 08/12 Deploy PROD (user bảo đẩy): `~/build_tpe.sh` trên hrm-prod exit 0, không có migration mới, build FE xong + pm2 restart `hrm-client-tpe`; `last_deployed_client_commit` = 9a5dabd3c, file trên server có đoạn sửa, https://hrm.eteksofts.com/ trả 200
