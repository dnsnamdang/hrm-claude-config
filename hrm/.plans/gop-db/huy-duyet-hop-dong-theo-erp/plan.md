# Plan — Hủy duyệt HĐ theo ERP

1. BE `ContractService`
   - `cancelApproveStatuses(Contract)`: ĐHNT [6]; PLG/PLG ĐHNT [16]; còn lại [16,17,6].
   - `canCancelApprove`: trạng thái ∈ bảng + người duyệt cuối + `cancelApproveBlockers() === []`.
   - `cancelApprove`: 422 "Trạng thái không hợp lệ" · 403 người · 422 blockers ("Không thể hủy duyệt hợp đồng đã có …") · transition [status hiện tại] → 13, xoá trường sau ký.
   - `cancelApproveBlockers` thay `dhntCancelBlockers` (gộp `assertNoEffectiveAnnex` cho hủy duyệt vào check HĐ con).
2. Controller: docblock. Không đổi route.
3. FE: `principleRowActions` + danh sách phụ lục thêm `cancel_approve` (to chi tiết). Kiểm detail HĐNT/PLBS dùng chung ContractDetail.
4. Test: `ContractCancelApproveErpTest` (6/17 cho HĐ bán, PLG 6 chặn, HĐNT 6 không khôi phục, từng blocker, cờ). Chạy lại test cũ hủy duyệt.
5. `approval-inbox:verify`; Playwright list + detail; STATUS.

### Checkpoint — 2026-12-09 (wrap up, @nguyentrancu97)
Vừa hoàn thành: design + plan. User chốt: (1) KHÔNG cho hủy duyệt PLG đã có hiệu lực; (2) phương án b như ERP — cho hủy duyệt HĐ nguyên tắc, HĐ cũ vẫn để hết hạn. Hủy được khi ở Chờ KH ký / KH đã ký / Có hiệu lực; chặn khi đã có chứng từ liên quan (danh sách theo ERP).
Đang làm dở: bước 1 BE, CHƯA commit. Đang sửa ở hrm-api (gop_db): `Modules/Assign/Services/ContractService.php`, `Modules/Assign/Http/Controllers/Api/V1/ContractController.php`, `Modules/Assign/Services/PrincipleContractActivationService.php`. Lúc 17:02 test cũ `test_cancel_or_close_root_blocked_when_effective_annex` đang đỏ, đang tìm nguyên nhân.
Bước tiếp theo: sửa test đỏ → bước 3 FE (`principleRowActions` + danh sách phụ lục) → bước 4 test `ContractCancelApproveErpTest` → bước 5 approval-inbox:verify + Playwright → hỏi user commit/push gop_db.
Blocked: —

### Kết quả — 2026-12-09 (xong code, CHƯA commit)
- BE `ContractService`: `cancelApproveStatuses` (ĐHNT [6] · PLG/PLG ĐHNT [16] · còn lại [16,17,6]); `cancelApproveBlockers` thay `dhntCancelBlockers`/`assertDhntCancellable` — YCXH ≠ Đang tạo, YC xuất bán mượn ≠ Đang tạo, phụ lục bổ sung/giảm chưa Đóng, bút toán (`chứng từ thu tiền` / `chứng từ hạch toán`), ĐN thu tiền, ĐN thanh toán, YC + phiếu điều chỉnh công nợ, YC hạch toán, YC lắp đặt. `cancelApprove` xoá ngày ký/file ký/ngày hiệu lực/ngày kết thúc/bảo lãnh (+ giá trị trước/sau với PLBS). 403 chỉ khi sai người; đúng người có chứng từ ⇒ 422 kèm mã.
- `ContractAnnexResource` thêm cờ `is_can_cancel_approve`; FE thêm ⋮ "Hủy duyệt" ở dòng HĐNT (`principleRowActions`) và danh sách phụ lục (sang màn xem).
- Test: `ContractCancelApproveErpTest` 11 ca OK; PrincipleOrderApproveTest 29 OK; ContractAnnexParentEffectsTest 12 OK; PrincipleOrderViewTest 12 OK; PrincipleAnnexApproveTest 14 OK (1 ca `test_plbs_hdnt_htht_inherits_hdnt_tndn` lúc chạy cả file lỗi do thứ tự dữ liệu, chạy riêng OK); ContractApproveGuardsTest còn 1 đỏ `test_p31_ix_cong_no_khach_va_nhan_vien` — đỏ sẵn trước khi sửa.
- DB local phải chạy migration `2026_12_09_100001/100002 delivery_place_id` (của người khác, sau pull) thì test mới chạy được.
- `approval-inbox:verify contract`: chênh lệch 0 (Definition đã map `cancel_approve` → Không duyệt mọi trạng thái).
- Playwright (127.0.0.1:3000, user 13): HĐNT Có hiệu lực ⇒ chi tiết + ⋮ danh sách có "Hủy duyệt"; PLBS Có hiệu lực ⇒ danh sách phụ lục có "Hủy duyệt" → chi tiết → popup lý do → status 13, ngày ký/hiệu lực xoá. HĐ 15 có YCXH ⇒ không hiện (đúng). Dữ liệu thử đã xoá.
- Để nguyên: sau Hủy duyệt màn chi tiết ở lại + tải lại (hành vi cũ, chỉ Không duyệt mới về danh sách).
