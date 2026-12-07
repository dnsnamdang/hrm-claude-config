# Bàn giao phiên — Báo giá / HĐ nguyên tắc HRM (cập nhật 04/12/2026)

> Đọc file này TRƯỚC, sau đó `design.md` (mục "Chốt thêm…" ở cuối) và checkpoint cuối `plan.md`.
> Spec: `HRM/docs/superpowers/specs/gop-db/2026-12-03-hop-dong-nguyen-tac-design.md` (§8 thắng §3).

## 1. Trạng thái
- **Đợt 1 (Task 1–9) + Đợt 2 (Task 10–16) CODE XONG**, đã rà từng task + rà cuối toàn nhánh + fix. **Đang dừng chờ user xem.**
- Nhánh `gop_db-hop-dong-nguyen-tac`, worktree `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-hop-dong-nguyen-tac/{hrm-api,hrm-client}`.
  - hrm-api HEAD `1c2f2a37d` (25 commit chưa có trên origin/gop_db; base Đợt 1 = f88920f5d).
  - hrm-client HEAD `4290e1939` (11 commit chưa có trên origin/gop_db; base a3d0f0a84).
- **CHƯA push, CHƯA merge** — user chọn "chưa push" (04/12). Merge/push CHỈ khi user yêu cầu; hỏi lại phạm vi (repo · nhánh đích · số commit).
- Không còn agent / server tạm nào chạy.
- 05/12: ĐÃ viết chi tiết Đợt 3 ĐHNT (Task 17–24) trong plan.md — đã chốt đủ 9 câu hỏi mở (câu 5 thêm tiến độ TT + kế hoạch giao hàng, khác ERP); 05/12 ĐÃ CODE XONG Task 17–23 BE (api ..8c44bba36, client ..5ecdcc6d8, chưa push), review cuối đã sửa. Mockup mockup-dhnt.html chờ user duyệt; Task 24 FE chưa cho phép. Câu chờ user: xem Checkpoint Đợt 3 trong plan.md. 06/12: user chốt hết câu checkpoint + DUYỆT mockup (thêm khung E2–E4 bước BGĐ); đợt sửa BE follow-up A/B/C ĐÃ CODE (api ..b94085c5e, chưa push), backfill rehearsal chênh 0. Tiếp: xin phép code Task 24 FE. 06/12 tối: Task 24 FE XONG + đợt sửa sau review (thưởng NVKD, nhãn 'Chờ duyệt' phòng tự duyệt, loại HĐ ở YCXH, parent_until_date; ContractDefinition v9) — api ..eababb848 · client ..dfdeb951f, chưa push; review sạch; e2e 9 file 88 passed. Còn: M4 dấu * ô Lắp đặt chờ user; Minor Mi1–Mi4 ghi ở ledger. M4 XONG: ĐHNT bắt buộc chọn Lắp đặt khi Gửi duyệt (api 7bd15532b · client c652a85cc, e2e 13 passed). ĐỢT 3 XONG, chưa push. Review cuối lần 2 (8c44bba36..) Ready with fixes ⇒ đã sửa I1 giá đơn lệch sổ HĐNT (chặn, báo 'mở Sửa đơn để cập nhật giá') + test HĐ bán quyền BGĐ + docblock: api 88b70a58b..da7e4827b, re-review sạch, e2e 14 passed. Chưa push. Khi deploy: chạy lại approval-inbox:backfill contract (ContractDefinition v9). Câu lỗi giá theo bước + toast màn Chi tiết XONG (api a9742e2ce · client 535bdf838, e2e 14 passed); ĐÃ PUSH 06/12 nhánh gop_db-hop-dong-nguyen-tac (api 49 commit, client 21 commit), chưa merge gop_db, chưa deploy. 07/12: ĐÃ MERGE origin/gop_db vào nhánh + PUSH (api a7f8eb366 · client 6774c1edc), chưa merge ngược gop_db / chưa deploy. Deploy prod trước go-live: menu đổi khoá ⇒ TẮT 'sale::Hợp đồng nguyên tắc bán hàng' + 'sale::HĐNT chờ duyệt' ở Cài đặt phân hệ. 07/12 sửa T1 menu + T2 xem trước thanh toán ĐHNT: api 33d66069e · client c6b416cd1, đã push. **07/12 ĐÃ MERGE VÀO gop_db + PUSH (api ef62c2de7 · client 8c40250aa), CHƯA DEPLOY.** Lần deploy gop_db kế tiếp BẮT BUỘC: (1) 3 migration database/migrations/2026_12_03_20000{1,2,3}_*; (2) permission:catalog-sync (xem --dry-run trước); (3) approval-inbox:backfill contract; (4) TẮT 'sale::Hợp đồng nguyên tắc bán hàng' và 'sale::HĐNT chờ duyệt' ở Cài đặt phân hệ tới khi xong Đợt 5. **07/12 ĐÃ DEPLOY PROD TPE (api ef62c2de7 · client 8c40250aa): 3 migration, catalog-sync, backfill contract xong. User chọn MỞ CHO MỌI NGƯỜI (không tắt menu, đã cảnh báo Đợt 5 tài chính chưa làm).** Dev hrm_crm chưa deploy. 07/12: đã viết chi tiết Đợt 4 PLG ĐHNT (plan.md, Task 25–29), user chốt 07/12: TP luôn duyệt · hiệu lực ngay không KH ký · không hủy duyệt khi đã hiệu lực. Được phép code BE Task 25–28 (hrm-api nhánh gop_db-plg-don-hang-nguyen-tac, chưa push); mockup-plg-dhnt.html USER DUYỆT 07/12; FE Task 29 chưa xin phép. 07/12: BE Đợt 4 (Task 25–28) CODE XONG + review sạch: hrm-api nhánh gop_db-plg-don-hang-nguyen-tac 94ca40995..c5d51dc1f, chưa push, phải deploy CÙNG FE Task 29 (chưa xin phép). Kèm che giá cho người bị ẩn giá ở response thao tác, bgd_reasons, lịch sử PLG. WRAP UP 07/12: xem 'Checkpoint — 2026-12-07 (wrap up)' trong plan.md — agent nền còn code chặn duyệt / dò giá khi ẩn giá (hide-price-report.md); FE Task 29 chưa được phép.

## 2. DB local đã đụng (`hrm_erp_rbac_rehearsal` — DB của worktree, `.env` worktree trỏ DB này)
- Migration đã chạy (lẻ `--path`, user cho phép): `2026_12_03_200001_add_principle_fields_to_hrm_contracts`, `…200002_add_allocated_price_to_hrm_contract_product_prices`, `…200003_add_is_principle_to_quotations`; ApprovalCenter `2026_11_16_100001/100002/100003/200001` (approval_inbox_*).
- `php artisan permission:catalog-sync` TOÀN BỘ (+68 ~924 −5) — `sale.hop_dong_nguyen_tac.approve` on_hrm=1.
- `approval-inbox:backfill contract` (0 phiếu lúc chạy); bảng approval_inbox_* có ~7,130 dòng phản chiếu phiếu thật — user bảo GIỮ.
- Rehearsal còn ~90 migration pending khác — KHÔNG chạy.
- Đợt 2 không có migration mới.

## 3. Quyết định user đã chốt (đầy đủ ở cuối design.md)
Chạy song song ERP · BG NT theo luồng BG HRM · HĐNT theo luồng HĐ bán + giá điều chỉnh ⇒ BGĐ · chung `hrm_contracts` type 4–7 ·
1 HĐNT hiệu lực / khách + loại giá **chỉ trong cùng công ty** · ô KH 1 dòng cho mọi BG không dự án · BG NT + HĐNT có dịch vụ ·
HĐNT không thưởng NVKD · quyền xem HĐNT dùng chung "Xem HĐ dự án TKT" · HĐNT được Thanh lý · HĐNT ERP status 11 giữ nguyên ·
BG NT nháp khi giá niêm yết đổi ⇒ chặn, bắt sửa · HĐNT + PLBS vào Trung tâm phê duyệt, nhãn chung "Hợp đồng bán hàng" + `[HDNT]` ·
Đợt 2: BG của PLBS cùng loại giá; HĐNT 21 chặn lập/ký PLBS; gia hạn HĐNT Hết hiệu lực ⇒ PLBS bị kéo theo sống lại;
mẫu in PLBS = "Phụ lục hợp đồng nguyên tắc…" tra theo tên; điều khoản TT chép từ HĐNT chỉ đọc; thanh lý HĐNT giữ PLBS;
sổ giá "PLBS sau cùng thắng" theo `customer_signed_at`; "dưới giá net" theo **ĐMGG hiện hành** lúc duyệt (như ERP);
giữ cột "Giá trị phụ lục"; mockup BG NT / HĐNT / PLBS HĐNT đã chốt (`mockup-*.html`).

## 4. Rulings Claude tự quyết (user có thể lật lại) — chi tiết `sdd-dot1/progress.md`, `sdd-dot2/progress.md`
Cấm hàng tạm ở BG NT · copy BG NT giữ cờ NT · BG NT KHÔNG đồng bộ ERP · mẫu in HĐNT = tên bắt đầu "Hợp đồng nguyên tắc" ·
HĐNT bỏ kiểm kế hoạch giao hàng / tiến độ TT khi gửi duyệt · payment_slow_limit = số lần 0–5 (không che giá) ·
status 21-từ-6 coi là đang hiệu lực (xung đột, sổ giá) · từ chối gia hạn mà hạn cũ đã qua ⇒ Hết hiệu lực ngay ·
duyệt/từ chối gia hạn trong phạm vi phòng quản lý (như bước TP) · thông báo chờ duyệt HĐNT/PLBS mở màn Duyệt ·
sổ giá rỗng khi HĐNT không hiệu lực · ⋮ "Lập phụ lục bổ sung" ở danh sách HĐNT · màu badge loại BG do BE trả.

## 5. Lưu ý khi DEPLOY / MERGE
- Merge cùng nhánh `gop_db-tao-nhu-cau-doc-lap` (chưa vào origin/gop_db, commit 4b004e4c2): cả hai sửa khối Khách hàng ở form báo giá ⇒ chạy lại `e2e/tests/assign/customer-demand-quotation.spec.ts` trên DB có cột `meeting_investment_demands.customer_id`.
- Prod: 3 migration 2026_12_03_* (bảng `quotations` thêm index ⇒ chạy ngoài giờ) + 4 migration ApprovalCenter nếu prod chưa có.
- Prod: catalog-sync — xem `--dry-run` trên prod trước.
- Trung tâm phê duyệt: `ContractDefinition::version()` = 4 ⇒ lần đầu mở tự backfill contract; chạy tay `approval-inbox:backfill contract` thì hỏi user.
- Cài đặt phân hệ: giữ TẮT mục menu "Hợp đồng nguyên tắc" / "HĐNT chờ duyệt" tới go-live. Lớp ẩn TT phê duyệt theo Cài đặt phân hệ CHUNG (dòng HĐNT theo menu HĐ bán — user chọn giữ).
- Thông báo `principle_contract_*` chưa khai icon/điều hướng ở TPE_APP.
- Endpoint đồng bộ ERP thủ công (QuotationController ~2008) đang TẠM TẮT — bật lại phải chặn BG NT.

## 6. Còn hở / minor hoãn (CAN-WAIT, xem 2 file progress.md)
ĐMGG map theo (hàng, ĐVT) vs ERP theo product_id · nhãn tab "Bản in hợp đồng" cho PLBS HĐ bán · submit/selfApprove BG nuốt ValidationException ·
until_date_from/to không validate định dạng · race 2 lượt duyệt gia hạn · tệp S3 mồ côi khi gia hạn lỗi · test helper `status()` (PHPUnit 10) ·
e2e "TP không quyền" giả lập cờ · PDF ký test còn trong storage · annexTypesOfRoot type 6 (Đợt 3/4) · ApprovalCenter nhãn chung.
Ngoài luồng: rehearsal thiếu cột `meeting_investment_demands.customer_id`; spec unit-select cần id báo giá 578/579 (chỉ DB :8000).

## 7. Cách chạy (bẫy đã gặp)
- Server tạm của nhánh (chỉ mở khi cần, tắt ngay sau; KHÔNG dùng :3000/:8000 — của session khác):
  - API: `cd wt-hop-dong-nguyen-tac/hrm-api/public && /opt/homebrew/Cellar/php@7.4/7.4.33_9/bin/php -S 127.0.0.1:8061 ../server.php` (bind `0.0.0.0` bị auto-mode chặn).
  - Client: `cd wt-hop-dong-nguyen-tac/hrm-client && NODE_OPTIONS=--max-old-space-size=8192 npx nuxt dev --port 3061` (thiếu heap ⇒ OOM; `.env` client đã trỏ 8061; lần đầu biên dịch vài phút).
  - Tắt: kill đúng PID theo cổng (`lsof -ti tcp:3061 -sTCP:LISTEN`), không pkill.
- PHPUnit: `php vendor/bin/phpunit --filter 'Principle|Annex' Modules/Assign/Tests` (lần cuối 264 OK trước fix ĐMGG; sau fix Principle 168, Annex 144). Baseline đỏ sẵn `--filter Contract`: 6E+2F (ContractHthtStepFlowTest ×7, ContractProfitAnalysisTest::test_hd_734_doi_chieu_tay); ContractGuaranteeExecutionBaseTest đôi khi flake.
- e2e: `cd HRM/e2e && BASE_URL=http://127.0.0.1:3061 API_BASE=http://127.0.0.1:8061 API_REPO=<wt>/hrm-api PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test <spec> --project=chromium --no-deps --retries=0` (`--no-deps` vì project api-setup hỏng do cảnh báo imagick). Spec của feature: `quotation-principle`, `principle-contracts`, `principle-contract-annexes` + `contract-annexes-*`. JWT mint bằng tinker trong worktree hrm-api (helper có sẵn trong spec). Mật khẩu namdangit trong `e2e/.env` đã cập nhật 03/12.
- `.env` worktree hrm-api `APP_ENV=production` ⇒ `migrate` cần `--force`.
- intelephense báo "Undefined constant TYPE_HDNT…" là index checkout chính cũ — bỏ qua.
- Hook chặn `git stash`; không dùng.
- Máy hay tải nặng (load 20–80): bộ test lớn chạy chậm.
- Workspace SDD (git-ignored) ở `wt-…/hrm-api/.superpowers/sdd/plan/` (+ `hrm-client/...`); bản sao sổ + báo cáo: `sdd-dot1/`, `sdd-dot2/` trong thư mục này.

## 8. Đợt 3 (khi user cho viết) — khung trong plan.md mục "ĐỢT 2–5 — khung"
ĐHNT type 6 lập từ HĐNT Có hiệu lực, hàng + giá từ `PrincipleContractPriceBook::linesFor(Contract $hdnt)` (đã có, 1 truy vấn, khoá `"{erp_product_id}|{unit_id}"`);
duyệt theo cờ phòng `departments.department_lead_approve_principle_order` (0 = tự duyệt, 1 = TP) → Pháp chế nếu sửa mẫu in → Có hiệu lực, KHÔNG BGĐ, không KH ký;
xuất hàng 21/22, KM, HTHT kế thừa TNDN; `can_export` không phụ thuộc trạng thái HĐNT; chặn lập đơn khi HĐNT ≠ 6 (kể cả 21);
HĐNT hết hiệu lực ⇒ đơn chưa xuất hết hiệu lực (điền TODO trong `PrincipleContractActivationService::onActivated` + `expireChildren`);
xét lại `annexTypesOfRoot`/`isAnnex` cho type 6, ~20 nơi nhóm C bảng kiểm (`bang-kiem-noi-doc-hrm-contracts.md`), TT phê duyệt cho ĐHNT.
Quy trình: viết plan → user duyệt → HỎI RIÊNG phạm vi code → subagent-driven như Đợt 1–2.
