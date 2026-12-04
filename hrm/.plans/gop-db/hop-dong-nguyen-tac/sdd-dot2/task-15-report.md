# Task 15 — PLBS HĐNT: hết hiệu lực, thay thế, gia hạn (sống lại), thanh lý

## Thay đổi
- `PrincipleContractActivationService::expireChildren` — lịch sử `expire` của PLBS giờ ghi mã HĐNT
  (`Hết hiệu lực theo HĐNT {mã}: {lý do}`) + meta `cause = root_expired` (kèm `root_contract_id` như cũ). Đây là dấu tin cậy,
  không cần cột mới (không migration).
- `PrincipleContractActivationService::reviveChildren` (mới) — PLBS type 5 của HĐNT, đang 20, mà dòng lịch sử MỚI NHẤT là
  `expire` có `cause = root_expired` + `root_contract_id = HĐNT` ⇒ về 6, ghi lịch sử `activate` "Theo gia hạn HĐNT {mã}",
  meta `cause = root_extended`. PLBS 20 vì lý do khác / đã đổi trạng thái sau khi bị kéo ⇒ giữ nguyên.
- `PrincipleContractExtendService::approve` — duyệt gia hạn từ Hết hiệu lực gọi `reviveChildren` trong cùng transaction;
  lịch sử `extend_approve` có meta `revived_codes`. Gia hạn từ Có hiệu lực không đụng PLBS. Từ chối không đụng PLBS.
- Thanh lý: không đổi code — đã chặn PLBS chưa kết thúc (Task 9) và không đụng PLBS Có hiệu lực (đúng quyết định 04/12).
- ContractService (`assertNoEffectiveAnnex`, `closeOpenAnnexes`, `liquidate`) đã dùng `annexTypesOfRoot` từ trước (Task 12)
  ⇒ ghi chú Task 10 về `onlyAnnexes()` đã được xử lý, không cần sửa thêm.
- `PrincipleContractExtendTest` chỉ sửa chú thích 1 dòng (ca PLBS chèn thẳng 20 không có dấu ⇒ không sống lại, vẫn đúng).

## Test — `Modules/Assign/Tests/Feature/PrincipleAnnexLifecycleTest.php` (8 ca, PLBS lập thật từ báo giá NT)
- RED (`t15-red.txt`): 4 fail — `test_expire_hdnt_expires_effective_plbs_only`, `test_replaced_hdnt_expires_its_plbs` (lịch sử
  không có mã HĐNT), `test_extend_approve_from_expired_revives_plbs`, `test_extend_revive_after_replaced_hdnt_comes_back` (PLBS
  giữ 20). Xanh ngay từ Đợt 1: `test_pending_plbs_cannot_submit_after_hdnt_expired`, `test_extend_reject_keeps_plbs_expired`,
  `test_liquidate_blocked_by_open_plbs_hdnt`, `test_liquidate_keeps_effective_plbs`.
- GREEN: 8/8 OK (`t15-green.txt`).
- `--filter Principle Modules/Assign/Tests/Feature`: 162 OK (154 base + 8) (`t15-principle.txt`).
- `--filter Annex Modules/Assign/Tests`: 141 OK (`t15-annex.txt`).
- Không sửa ContractService ⇒ không chạy `--filter Contract`.

## Lưu ý
- Dấu sống lại dựa vào lịch sử; `log()` nuốt lỗi ghi lịch sử ⇒ nếu dòng expire ghi hỏng thì PLBS đó không sống lại (lệch về an
  toàn). PLBS đã bị kéo hết hiệu lực trước task này (chưa có `cause`) không sống lại — nhánh chưa deploy nên không có dữ liệu thật.
- Sống lại không gửi thông báo riêng cho người lập PLBS (chưa có yêu cầu). ĐHNT (Đợt 3) chưa xét sống lại.
- PLBS sống lại giữ `customer_signed_at` cũ ⇒ vị trí trong sổ giá không đổi.
