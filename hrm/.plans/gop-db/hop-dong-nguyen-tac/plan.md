# Báo giá / Hợp đồng nguyên tắc HRM — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** HRM lập được trọn chuỗi Báo giá NT → HĐNT → PLBS HĐNT → Đơn hàng NT → PLG đơn, thay luồng nguyên tắc ERP.

**Architecture:** Dùng chung bảng `hrm_contracts` (thêm type 4–7) và toàn bộ luồng HĐ bán HRM (duyệt TP/Pháp chế/BGĐ, KH ký,
hiệu lực, mẫu in, HTHT, phụ lục Phase 40); phần riêng nguyên tắc rẽ nhánh theo `type` ở `Contract` / `ContractService`.
Báo giá NT là cờ `is_principle` trên `quotations`, đi nguyên luồng báo giá HRM.

**Tech Stack:** Laravel 8 / PHP 7.4 (`hrm-api`, module `Assign`), Nuxt 2 / Vue 2 (`hrm-client`), PHPUnit trên DB rehearsal, Playwright (`HRM/e2e`).

**Spec:** `HRM/docs/superpowers/specs/gop-db/2026-12-03-hop-dong-nguyen-tac-design.md` (mục 8 thắng mục 3 khi lệch) ·
tóm tắt `HRM/.plans/gop-db/hop-dong-nguyen-tac/design.md`.

## Đợt triển khai

Spec gồm 5 khối gần độc lập ⇒ chia đợt, mỗi đợt tự chạy được và kiểm được. **Plan này viết chi tiết Đợt 1**; các đợt sau
chỉ ghi khung, viết chi tiết (append vào file này) khi Đợt trước xong.

| Đợt | Nội dung | Trạng thái |
|---|---|---|
| **1** | Nền dữ liệu + bảng kiểm nơi đọc · Báo giá NT · HĐNT (lập, giá điều chỉnh, BGĐ, hiệu lực, hết hạn, 1 HĐ hiệu lực + kiểm chéo ERP, gia hạn) · FE | Chi tiết bên dưới |
| 2 | PLBS HĐNT (từ báo giá NT mới, đè giá, cùng luồng duyệt, hết hiệu lực theo HĐNT) | XONG, đã deploy prod TPE 07/12 |
| 3 | Đơn hàng NT (lập từ HĐNT, giá BE tự lấy, tự duyệt theo cờ phòng, Pháp chế khi sửa mẫu in, hiệu lực theo duyệt, xuất hàng 21/22, KM, HTHT kế thừa TNDN, chết theo HĐNT trừ đơn xuất dở) | XONG, đã deploy prod TPE 07/12 |
| 4 | PLG đơn hàng NT (khuôn PLG Phase 40) | Chi tiết 07/12 (Task 25–29) — đã chốt 3 câu 07/12; chưa có lệnh code |
| 5 | ERP chặn lập HĐNT/PLBS mới (push đúng ngày go-live) · tài chính HRM đọc ĐHNT HRM (thu tiền, xuất giữ, mượn bán, công nợ đầu kỳ) · Trung tâm phê duyệt | Khung |

## Global Constraints

- Code trên nhánh mới tách từ `origin/gop_db`, worktree riêng ([[feature-moi-nhanh-rieng-merge-khi-user-bao]]); vendor `cp -Rc`, không symlink.
- **Mọi bước code / migration / chạy DB / push phải hỏi user riêng** (nêu repo · nhánh · file · migration). Plan duyệt ≠ lệnh code.
- **Không commit** — để nguyên thay đổi, user tự báo khi commit.
- `type` HĐ: 1 HĐ · 2 PLBS · 3 PLG (có sẵn) · **4 HĐNT · 5 PLBS HĐNT · 6 ĐHNT · 7 PLG ĐHNT** (mới).
- Mã: HĐNT `HĐNT_{mã cty}_{mã phòng}_{yy}_{STT 4 số}_{code_input}`; ĐHNT `DHNT_…` cùng khuôn; phụ lục `<mã cha>_PLBS<n>` / `_PLG<n>`.
- Không đổi hành vi type 1–3: mọi rẽ nhánh mới chỉ bật khi `type ∈ {4,5,6,7}`; chạy lại toàn bộ test `Contract*` + e2e HĐ bán.
- Quyền gọi bằng tên: "Duyệt hợp đồng nguyên tắc" (`sale.hop_dong_nguyen_tac.approve`, mã ERP có sẵn — thêm `hrm` vào `platforms`);
  Pháp chế / BGĐ dùng lại mã HĐ bán. Kiểm ở BE. Super admin không bypass.
- Cờ tự duyệt đơn: `departments.department_lead_approve_principle_order` — **0 = tự duyệt, 1 = TP duyệt** (giữ dữ liệu ERP).
- FE: `V2Base*`, badge màu do BE trả, nút không dùng được thì ẩn, kiểm bằng Playwright + đo DOM trước khi báo xong.
- Thông báo `[HDNT]` theo `notification-convention`.
- PHPUnit chạy thẳng DB rehearsal: `DatabaseTransactions`, khởi tạo mọi thứ có thể fatal trước khi đổi dữ liệu.

## Review Focus

1. HĐNT/PLBS HĐNT lọt vào danh sách/báo cáo/nguồn xuất/thu tiền của HĐ bán (nơi đọc `hrm_contracts` không lọc `type`) ⇒ phải không hiện. Test ở Task 1.
2. Duyệt HĐNT có hiệu lực khi khách đã có HĐNT ERP hiệu lực cùng loại giá ⇒ HĐNT ERP + ĐHNT ERP chưa xuất thành Hết hiệu lực, ĐHNT ERP đã xuất giữ nguyên. Test ở Task 6.
3. Gia hạn bị từ chối khi hạn cũ còn ⇒ về đúng trạng thái trước (Có hiệu lực), `until_date` không đổi. Test ở Task 7.
4. Người không phải NV phụ trách đại lý lập báo giá NT qua API ⇒ 422. Test ở Task 3.
5. Lệnh lịch hằng đêm chạy trên HĐNT quá hạn và HĐ bán quá hạn cùng lúc ⇒ cả hai Hết hiệu lực đúng theo mốc riêng (HĐNT: `until_date`). Test ở Task 6.

---

## ĐỢT 1

### Task 1: Bảng kiểm nơi đọc `hrm_contracts` + chặn lọt mặc định

**Files:**
- Create: `HRM/.plans/gop-db/hop-dong-nguyen-tac/bang-kiem-noi-doc-hrm-contracts.md` (khuôn `HRM/.plans/hop-dong/phase40-bang-kiem-noi-doc-hrm-contracts.md`)
- Modify: các file bảng kiểm đánh dấu "phải lọc" (chỉ những chỗ không đi qua `onlyContracts()` / `onlyAnnexes()`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php`

**Interfaces:**
- Produces: `Contract::SALE_TYPES = [1, 2, 3]`, `Contract::PRINCIPLE_TYPES = [4, 5, 6, 7]`, `scopeOnlySaleTypes($q)` (= `whereIn(type, SALE_TYPES)`).

- [ ] **Step 1:** `git grep -n "hrm_contracts\|Contract::\(query\|where\)" origin/gop_db -- Modules app` (bỏ Tests) ⇒ liệt kê từng nơi, cột: file:dòng · đang lọc type gì · quyết định (chỉ HĐ bán / tính cả NT / chỉ ĐHNT về sau) · lý do. Nơi đã `onlyContracts()`/`onlyAnnexes()` ghi "tự an toàn".
- [ ] **Step 2: Viết test lọt** — `PrincipleNoLeakTest`: chèn 1 dòng `type=4` Có hiệu lực cùng khách với HĐ bán; gọi `GET /assign/contracts`, `GET /assign/contracts/pending-approval`, picker YCXH `GET .../hrm-contracts`, báo cáo theo dõi thực hiện HĐ; assert id HĐNT **không** có trong mọi kết quả.
- [ ] **Step 3:** Chạy `vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php` ⇒ FAIL ở chỗ chưa lọc.
- [ ] **Step 4:** Thêm `scopeOnlySaleTypes` + gắn vào đúng các nơi bảng kiểm đánh "phải lọc".
- [ ] **Step 5:** Chạy lại test ⇒ PASS; chạy `vendor/bin/phpunit --filter Contract` ⇒ không ca nào đổi kết quả so với trước.

### Task 2: Nền dữ liệu (migration + hằng số)

**Files:**
- Create: `hrm-api/database/migrations/2026_12_xx_000001_add_principle_fields_to_hrm_contracts.php`
- Create: `hrm-api/database/migrations/2026_12_xx_000002_add_allocated_price_to_hrm_contract_product_prices.php`
- Create: `hrm-api/database/migrations/2026_12_xx_000003_add_is_principle_to_quotations.php`
- Modify: `hrm-api/Modules/Assign/Entities/Contract/Contract.php` (hằng số, `TYPE_LABELS`, helper, `getNextCode`)
- Modify: `hrm-api/Modules/Assign/Entities/Quotation.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleContractModelTest.php`

**Interfaces:**
- Produces:
  - `hrm_contracts`: `until_date DATE NULL`, `extend_until_date DATE NULL`, `extend_from_status TINYINT NULL`, `extend_reason TEXT NULL`, `extend_rejected_reason TEXT NULL`, `credit_limit DECIMAL(20,2) NULL`, `payment_method TINYINT NULL` (1–4 như ERP), `duration_payment_day INT NULL`, `payment_slow_limit DECIMAL(20,2) NULL`, `payment_method_content TEXT NULL`; index `(type, customer_id, price_type_id, status)`.
  - `hrm_contract_product_prices.allocated_price DECIMAL(20,2) NULL` (giá điều chỉnh; NULL với type 1–3).
  - `quotations.is_principle TINYINT NOT NULL DEFAULT 0`, index.
  - `Contract::TYPE_HDNT = 4`, `TYPE_PLBS_HDNT = 5`, `TYPE_DHNT = 6`, `TYPE_PLG_DHNT = 7`; nhãn "Hợp đồng nguyên tắc" / "Phụ lục bổ sung HĐNT" / "Đơn hàng nguyên tắc" / "Phụ lục giảm ĐHNT".
  - `Contract::isPrinciple(): bool` (type ∈ PRINCIPLE_TYPES), `isHdnt(): bool`, `isDhnt(): bool`.
  - `Contract::getNextCode($codeInput)`: type 4 ⇒ tiền tố `HĐNT_`, type 6 ⇒ `DHNT_`; STT đếm theo đúng tiền tố đó (type 1 giữ nguyên `HĐ_` + `onlyContracts()`).
  - `Quotation::isPrinciple(): bool`.

- [ ] **Step 1: Test** — `test_hdnt_code_prefix`: Contract type 4, công ty mã `TPE`, phòng `KD1`, `code_input='01'` ⇒ `getNextCode` bắt đầu `HĐNT_TPE_KD1_26_` và kết thúc `_01`; `test_sale_code_unchanged`: type 1 vẫn `HĐ_…` và STT không đếm HĐNT; `test_type_labels`: `typeText()` type 4 = "Hợp đồng nguyên tắc".
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Viết 3 migration (có `down()`), hằng số, helper.
- [ ] **Step 4:** **Hỏi user** cho chạy 3 migration (liệt kê tên file · DB rehearsal · `--pretend` trước), chạy lẻ `--path`; chạy test ⇒ PASS.

### Task 3: Báo giá NT — BE

**Files:**
- Modify: `hrm-api/Modules/Assign/Http/Requests/Quotation/QuotationStoreRequest.php`, `QuotationUpdateRequest.php`
- Modify: `hrm-api/Modules/Assign/Services/QuotationService.php` (`create`, `update`)
- Modify: `hrm-api/Modules/Assign/Transformers/QuotationResource.php`, `DetailQuotationResource.php` (trả `is_principle`, nhãn loại)
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/QuotationController.php` (lọc `is_principle` ở danh sách)
- Test: `hrm-api/Modules/Assign/Tests/Feature/QuotationPrincipleTest.php`

**Interfaces:**
- Consumes: `Quotation::isPrinciple()` (Task 2).
- Produces: payload `is_principle: 0|1` (chỉ nhận lúc tạo, không đổi khi sửa); bộ lọc danh sách `is_principle`; `Quotation::assertPrincipleRules()` dùng ở create/update/submit.

Luật báo giá NT (spec 3.1): bắt buộc `customer_id`, không `project_id`; `customers.employee_agent_id = auth()->id()`;
không khuyến mại, không giảm giá (dòng + tổng), không doanh số vượt trội, không chi phí khác; **đơn giá = giá niêm yết** theo loại giá + công ty
chứng từ (BE tự định giá lại bằng `repriceErpItems`, bỏ giá FE gửi); chỉ VNĐ; luồng duyệt / trúng thầu giữ nguyên.

- [ ] **Step 1: Test** — `test_principle_requires_agent_employee` (người lập ≠ `employee_agent_id` ⇒ 422 key `customer_id`); `test_principle_rejects_discount_and_promotion` (gửi `discounts`/`promotions` ⇒ 422 báo đồng thời cả hai); `test_principle_price_forced_to_list_price` (gửi giá 1 ⇒ lưu = giá niêm yết); `test_principle_flag_immutable_on_update`; `test_list_filter_is_principle`; `test_sale_quotation_unchanged` (báo giá thường không bị luật trên).
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Cài luật ở FormRequest (rule) + service (định giá lại).
- [ ] **Step 4:** Chạy ⇒ PASS; `vendor/bin/phpunit --filter Quotation` không ca cũ nào đỏ.

### Task 4: Báo giá NT — FE

**Files:**
- Create: `HRM/.plans/gop-db/hop-dong-nguyen-tac/mockup-bao-gia-nt.html` (đo style V2 thật, [[hrm-demo-html-dung-style-v2]]) — **user chốt mockup trước Step 2**
- Modify: `hrm-client/pages/assign/quotations/create.vue`, `_id/edit.vue`, `_id/index.vue`, `index.vue`
- Test: `HRM/e2e/tests/assign/quotation-principle.spec.ts`

**Interfaces:** Consumes payload/bộ lọc Task 3.

- [ ] **Step 1:** Mockup: chọn loại "Báo giá nguyên tắc" lúc tạo; ẩn tab Khuyến mại / Giảm giá / Chi phí khác; cột đơn giá chỉ đọc; danh sách có ô lọc Loại + badge loại.
- [ ] **Step 2:** Cài FE theo mockup đã chốt.
- [ ] **Step 3: e2e** — `bao gia NT an tab KM/giam gia`, `don gia chi doc`, `NV khong phu trach dai ly bi bao loi o o Khach hang`, `loc Loai = nguyen tac`.
- [ ] **Step 4:** Chạy toàn bộ spec báo giá (`npx playwright test quotation`) — đọc dòng tổng kết (serial: "did not run" ≠ passed).

### Task 5: HĐNT — lập / sửa / gửi duyệt (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ContractService.php` (`createFromQuotation`, `update`, `submit`, `recomputeTotals`)
- Modify: `hrm-api/Modules/Assign/Http/Requests/Contract/ContractStoreRequest.php`, `ContractUpdateRequest.php`
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ContractController.php` (`selectableQuotations` nhận `is_principle`; `index` nhận `type`)
- Modify: `hrm-api/Modules/Assign/Transformers/ContractResource.php`, `DetailContractResource.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleContractCreateTest.php`

**Interfaces:**
- Consumes: Task 2, `Quotation::isPrinciple()`.
- Produces: báo giá NT trúng thầu ⇒ `createFromQuotation` tạo `type = 4`; `allocated_price` mặc định = `quoted_price`; thành tiền dòng = SL × `allocated_price` (type 4/5); `until_date` bắt buộc khi gửi duyệt và `> hôm nay`; các trường điều khoản (Task 2) lưu được; điều kiện hiệu lực cố định `EFFECTIVE_COND_SIGN`, bỏ kiểm thời hạn thực hiện ở `executionTermsErrors` cho type 4. Mẫu in mặc định: mẫu "HĐ nguyên tắc" trong bộ mẫu loại 7 đã seed (tra id theo tên, không gán cứng). Báo giá thường **không** lập được HĐNT và ngược lại (`selectable-quotations?is_principle=1`).

- [ ] **Step 1: Test** — `test_create_hdnt_from_principle_quotation` (type 4, mã `HĐNT_`, `allocated_price = quoted_price`); `test_sale_quotation_cannot_create_hdnt` và `test_principle_quotation_cannot_create_sale_contract` (422); `test_total_uses_allocated_price`; `test_submit_requires_until_date_after_today` (422 báo cùng lỗi mẫu in nếu thiếu cả hai); `test_hdnt_skips_execution_terms`.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Cài rẽ nhánh theo `isHdnt()`.
- [ ] **Step 4:** Chạy ⇒ PASS + `--filter Contract` xanh.

### Task 6: HĐNT — duyệt, BGĐ, hiệu lực, hết hạn, 1 HĐ hiệu lực (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ContractService.php` (`canActOnApprovalStep`, `composeBgdReasons`, `recomputeEffectiveDates`, `activateIfEffective`, `expireIfOverdue`)
- Create: `hrm-api/Modules/Assign/Services/PrincipleContractActivationService.php`
- Modify: `hrm-api/app/Support/Permissions/Catalog/sale.php` (`sale.hop_dong_nguyen_tac.approve` thêm `hrm`)
- Modify: `hrm-api/Modules/Assign/Services/ContractNotificationService.php` (tiền tố `[HDNT]` cho type 4)
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleContractApproveTest.php`, `PrincipleContractActivationTest.php`

**Interfaces:**
- Consumes: Task 5.
- Produces:
  - Bước TP của type 4/5: quyền "Duyệt hợp đồng nguyên tắc" (thay mã TP HĐ bán); Pháp chế / BGĐ như HĐ bán.
  - `composeBgdReasons`: type 4/5 thêm lý do `principle_adjusted_price` = "Có hàng điều chỉnh giá" khi ∃ dòng `allocated_price != quoted_price`; type 5 thêm `under_net_price` khi có hàng dưới giá net (cùng nguồn HTHT ERP `getProductsUnderNetPrice`).
  - `recomputeEffectiveDates` type 4: `effective_date = sign_date`, `execution_end_date = until_date` (để `expireIfOverdue` + lệnh `assign:activate-signed-contracts` dùng lại nguyên).
  - `PrincipleContractActivationService::onActivated(Contract $hdnt): void` — gọi trong cùng transaction khi type 4 chuyển Có hiệu lực: (a) HĐNT HRM khác cùng `customer_id + price_type_id` đang Có hiệu lực ⇒ Hết hiệu lực (+ PLBS type 5 của nó; ĐHNT type 6 chưa có YCXH/mượn bán ⇒ Hết hiệu lực — hàm rỗng tới Đợt 3, có TODO); (b) ERP `firm_contracts` type 7 status 3 cùng khách + `price_type` ⇒ status 12, PLBS type 9 ⇒ 12, ĐHNT type 8 không có `product_export_requests` (≠ Đang tạo) và không có `borrow_sell_requests` (≠ 3) ⇒ 12 (khớp ERP `PrincipleContractController.php:509-562`); ghi lịch sử HRM `expire` kèm mã chứng từ bị đẩy.
  - `PrincipleContractActivationService::activeConflicts(Contract $hdnt): array` — danh sách mã HĐNT (HRM + ERP) đang hiệu lực cùng khách + loại giá, cho cảnh báo lúc gửi duyệt (Resource trả `principle_conflicts`).

- [ ] **Step 1: Test duyệt** — `test_tp_step_requires_principle_permission` (có mã TP HĐ bán nhưng không có "Duyệt hợp đồng nguyên tắc" ⇒ 403); `test_adjusted_price_forces_bgd` (1 dòng lệch giá ⇒ Duyệt bước cuối trả 422 "Vui lòng Chuyển duyệt BGĐ", lý do có "Có hàng điều chỉnh giá"); `test_no_adjustment_goes_customer_sign`; `test_sale_contract_bgd_reasons_unchanged`.
- [ ] **Step 2: Test hiệu lực** — `test_signed_hdnt_active_from_sign_date`; `test_expire_on_until_date` (until_date hôm qua ⇒ lệnh lịch ⇒ Hết hiệu lực); `test_command_expires_sale_and_hdnt_by_own_dates` (Review Focus 5); `test_activation_expires_old_hrm_hdnt`; `test_activation_expires_erp_hdnt_and_unexported_orders` (ERP type 7 + type 9 + 2 ĐHNT type 8, 1 có YCXH đã gửi ⇒ chỉ đơn chưa xuất về 12) (Review Focus 2); `test_conflicts_listed_on_submit`.
- [ ] **Step 3:** Chạy ⇒ FAIL.
- [ ] **Step 4:** Cài. Catalog: thêm `hrm` vào `platforms` của mã có sẵn (không đổi `code`) — **hỏi user** trước khi chạy `permission:catalog-sync` trên rehearsal.
- [ ] **Step 5:** Chạy ⇒ PASS + `--filter Contract` xanh.

### Task 7: HĐNT — gia hạn (BE)

**Files:**
- Create: `hrm-api/Modules/Assign/Services/PrincipleContractExtendService.php`
- Create: `hrm-api/Modules/Assign/Http/Requests/Contract/PrincipleExtendRequest.php`
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ContractController.php`, `hrm-api/Modules/Assign/Routes/api.php`
- Modify: `hrm-api/Modules/Assign/Transformers/DetailContractResource.php`, `ContractResource.php` (cờ `is_can_extend`, `is_can_approve_extend`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleContractExtendTest.php`

**Interfaces:**
- Consumes: Task 6 (`activeConflicts`).
- Produces routes (trong nhóm `/assign/contracts`, trước wildcard không cần vì có hậu tố):
  - `POST /{id}/extend` body `{until_date, reason?, file?}` — người lập; type 4; status ∈ {Có hiệu lực, Hết hiệu lực}; status Hết hiệu lực thì `activeConflicts` phải rỗng; `until_date` mới khác ngày cũ và `> hôm nay`; bắt đính kèm nếu HĐ chưa có file ⇒ lưu `extend_until_date`, `extend_from_status = status hiện tại`, status = 21 (Gia hạn chờ duyệt). **Không** ghi `until_date`.
  - `POST /{id}/extend-approve` — `checkPermission:sale.hop_dong_nguyen_tac.approve`, status 21 ⇒ `until_date = extend_until_date`, `execution_end_date` tính lại, status = Có hiệu lực; xoá `extend_*`.
  - `POST /{id}/extend-reject` body `{reason}` bắt buộc — cùng quyền ⇒ status = `extend_from_status`, giữ `until_date`, lưu `extend_rejected_reason`.
  - Lúc status 21: `can_export` của ĐHNT con vẫn true (Đợt 3 tôn trọng), lập ĐHNT mới bị chặn (Đợt 3).
  - Gia hạn HĐNT Hết hiệu lực: ĐHNT đã bị kéo về Hết hiệu lực **không** đổi.
  - Thông báo `[HDNT] Gia hạn chờ duyệt / Đã duyệt gia hạn / Từ chối gia hạn`.

- [ ] **Step 1: Test** — `test_extend_moves_to_pending_without_changing_date`; `test_extend_reject_restores_previous_status_and_date` (Review Focus 3); `test_extend_approve_writes_new_date`; `test_extend_requires_permission_server_side` (không quyền ⇒ 403 dù gọi thẳng API); `test_extend_expired_blocked_when_other_active` (422); `test_only_creator_can_request`; `test_new_date_must_differ_and_future` (2 lỗi báo cùng lúc).
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Cài.
- [ ] **Step 4:** Chạy ⇒ PASS.

### Task 8: HĐNT — FE (danh sách, form, chi tiết, gia hạn)

**Files:**
- Create: `HRM/.plans/gop-db/hop-dong-nguyen-tac/mockup-hdnt.html` — **user chốt mockup trước Step 2**
- Create: `hrm-client/pages/assign/principle-contracts/index.vue`, `create.vue`, `_id/index.vue`, `_id/edit.vue` (mỏng: dùng lại component của `pages/assign/contracts/*` với prop `contractType=4`)
- Create: `hrm-client/pages/assign/contracts/components/PrincipleExtendModal.vue` (V2BaseModal), `PrincipleExtendReviewModal.vue`
- Modify: `hrm-client/pages/assign/contracts/components/*` chỗ cần rẽ nhánh (cột Giá điều chỉnh, khối "Hạn & điều khoản thanh toán", ẩn khối điều kiện hiệu lực / thời hạn thực hiện)
- Modify: menu Sale hub + **Cài đặt phân hệ** cho mục "Hợp đồng nguyên tắc"
- Test: `HRM/e2e/tests/assign/principle-contracts.spec.ts`

**Interfaces:** Consumes routes/flags Task 5–7 (`principle_conflicts`, `is_can_extend`, `is_can_approve_extend`).

- [ ] **Step 1:** Mockup: danh sách (lọc trạng thái, khách, loại giá, hạn đến ngày); form (chọn báo giá NT, cột Giá điều chỉnh tô khác khi ≠ giá niêm yết, Hạn đến ngày, điều khoản thanh toán); chi tiết (nút Gia hạn / Duyệt gia hạn / Từ chối gia hạn, cảnh báo xung đột).
- [ ] **Step 2:** Cài FE.
- [ ] **Step 3: e2e** (tài khoản namdangit, có + không quyền) — `lap HDNT tu bao gia NT`, `gia dieu chinh doi tong`, `gui duyet thieu han bao loi dong thoi`, `TP khong quyen DHNT khong thay nut Duyet`, `lech gia hien Chuyen duyet BGD`, `gia han -> cho duyet -> tu choi ve Co hieu luc`, `HDNT khong hien o danh sach HD ban`.
- [ ] **Step 4:** Chạy toàn bộ spec HĐNT **và** toàn bộ spec HĐ bán `contracts-*` — đọc dòng tổng kết.

### Checkpoint Đợt 1
(ghi theo khuôn checkpoint của HRM CLAUDE.md khi wrap up)

---

## ĐỢT 2 — PLBS HĐNT (chi tiết)

**Goal:** Người lập HĐNT lập được phụ lục bổ sung (type 5) từ một báo giá NT mới trúng thầu, đi đúng luồng duyệt HĐNT, và có
sổ giá `PrincipleContractPriceBook` gom HĐNT + PLBS Có hiệu lực cho Đợt 3 (ĐHNT) đọc.

**Nền đã có (đọc trước khi làm, HEAD api `a04999959` · client `801cbf451`):** khuôn PLBS Phase 40 (`ContractService::createFromQuotation`
nhánh `$parent`, `ContractAnnexService::assertCanCreateAnnex/assertParentState/inheritFromRoot/onActivated`, `Contract::nextAnnexCode`,
`confirmAnnexSigned`); `Contract::usesAllocatedPrice()/lineUnitPrice()` đã gồm type 5; `composeBgdReasons` đã có
`principle_adjusted_price` + `under_net_price` cho type 5 (mới test bằng dòng chèn tay); `tpPermissionFor` = mã "Duyệt hợp đồng nguyên
tắc" cho mọi `isPrinciple()`; `getCanExport` false cho type 5; `PrincipleContractActivationService::expireChildren` + lệnh đêm đã đẩy
type 5 Hết hiệu lực theo HĐNT; `liquidate` HĐNT đã chặn khi còn PLBS HĐNT chưa kết thúc (Task 9); `ContractNotificationService::prefixOf`
đã `[HDNT]` cho type 5; `ContractPrintService` đã in theo `allocated_price` cho type 5. **Không cần migration** (cột + index
`root_contract_id`, `type` đã có — đã kiểm `SHOW INDEX` rehearsal 04/12). Không thêm mã quyền.

**Chốt kỹ thuật của plan (sai thì sửa 1 chỗ, ghi ở đây để reviewer đối chiếu):**
- Loại phụ lục theo gốc: HĐ (1) ⇒ phụ lục {2, 3}; HĐNT (4) ⇒ {5}. PLG không lập trên HĐNT / PLBS HĐNT (PLG ĐHNT = Đợt 4) — giữ nguyên
  `assertParentState` nhánh PLG, chỉ thêm test.
- PLBS HĐNT **không** có "giá trị sau phụ lục": `value_after_annexes` = null cho mọi `isPrinciple()`, `snapshotOnActivate` bỏ qua type 5
  (SL trên HĐNT chỉ tham khảo — spec §3.2).
- Màn: type 5 xem / sửa / duyệt ở `/assign/principle-contracts/{id}` (cùng vỏ HĐNT); API nhận `?type=4` ⇒ tập loại `[4, 5]`.
- Không đưa type 5 vào màn danh sách phụ lục HĐ bán `/assign/contract-annexes` (spec §4.4: PLBS xem ở tab Phụ lục của cha).
- Sổ giá xếp "duyệt sau cùng" theo **thời điểm PLBS chuyển Có hiệu lực** = `customer_signed_at` (phụ lục kích hoạt ngay khi xác nhận
  ký — `confirmAnnexSigned`), rồi `id` — không dùng `approved_at` như khung cũ (đó là giờ TP duyệt, PLBS lên BGĐ sau sẽ xếp sai). Chờ
  user xác nhận ở câu hỏi 7.

### Global Constraints (Đợt 2 — mang từ Đợt 1)
- Nhánh: **user quyết** — tiếp `gop_db-hop-dong-nguyen-tac` (worktree `websites/wt-hop-dong-nguyen-tac`, Đợt 1 chưa merge) hoặc nhánh mới
  tách từ nhánh đó. Không tách từ `origin/gop_db` (thiếu code Đợt 1). **Hỏi user trước khi code.**
- Mọi bước code / chạy DB / push phải hỏi riêng (repo · nhánh · file). Đợt 2 không có migration, không catalog-sync.
- Commit: theo ruling Đợt 1 (agent commit từng task trên nhánh riêng) **chỉ khi user cho phép lại cho Đợt 2**; không push, không merge.
- Không đổi hành vi type 1–4: rẽ nhánh mới chỉ bật khi `type = 5` hoặc gốc là type 4; chạy lại `--filter Contract` (baseline 6E+2F có sẵn:
  ContractHthtStepFlowTest ×7, ContractProfitAnalysisTest ×1), `--filter Principle`, e2e `contract-annexes-*` + `principle-contracts`.
- Quyền gọi bằng tên: TP = "Duyệt hợp đồng nguyên tắc"; Pháp chế / BGĐ = mã HĐ bán; kiểm ở BE, super admin không bypass.
- FE: `V2Base*`, badge màu BE trả, nút không dùng được thì ẩn, mockup user chốt trước khi code, Playwright + đo DOM trước khi báo xong.
- PHPUnit chạy DB rehearsal `hrm_erp_rbac_rehearsal`, `DatabaseTransactions`; lệnh chạy trong
  `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-hop-dong-nguyen-tac/hrm-api`.

### Review Focus (Đợt 2)
1. PLBS HĐNT lọt vào luồng HĐ bán: danh sách phụ lục `/assign/contract-annexes`, giá trị sau phụ lục của HĐ bán, nguồn xuất / HTDV /
   báo cáo đang lọc `type IN (1,2)` hoặc `onlyAnnexes()` ⇒ phải không hiện. Test ở Task 10.
2. Lập PLBS HĐNT sai nguồn: báo giá thường, khác khách, khác người lập, khác loại giá, HĐNT không Có hiệu lực (kể cả 21) ⇒ 422/403;
   ngược lại báo giá NT không lập được PLBS HĐ bán. Test ở Task 11.
3. PLBS HĐNT có dòng giá điều chỉnh ≠ niêm yết hoặc dưới giá net mà bấm Duyệt bước cuối ⇒ 422 "Chuyển duyệt BGĐ"; người chỉ có mã TP
   HĐ bán ⇒ 403. Test ở Task 12.
4. Sổ giá: 2 PLBS cùng (hàng + đơn vị) ⇒ PLBS chuyển Có hiệu lực **sau** thắng dù `id` nhỏ hơn; PLBS chưa hiệu lực / Hết hiệu lực / Đóng
   không vào; cùng hàng khác đơn vị là 2 dòng. Test ở Task 14.
5. HĐNT hết hạn / bị HĐNT mới thay ⇒ PLBS Có hiệu lực của nó Hết hiệu lực cùng transaction; PLBS đang Chờ KH ký mà HĐNT đã rời Có hiệu
   lực ⇒ xác nhận ký bị chặn, phụ lục giữ Chờ KH ký. Test ở Task 15.

### Task 10: Nền loại phụ lục theo gốc + bảng kiểm type 5

**Files:**
- Modify: `hrm-api/Modules/Assign/Entities/Contract/Contract.php`
- Modify: `HRM/.plans/gop-db/hop-dong-nguyen-tac/bang-kiem-noi-doc-hrm-contracts.md` (thêm cột "type 5")
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php` (thêm ca), `PrincipleContractModelTest.php` (thêm ca)

**Interfaces:**
- Produces: `Contract::isPlbsHdnt(): bool`; `Contract::isSupplementAnnex(): bool` (type ∈ {2, 5}); `Contract::annexTypesOfRoot(): array`
  (HĐNT ⇒ `[5]`, còn lại ⇒ `[2, 3]`); `Contract::nextAnnexCode($parent, TYPE_PLBS_HDNT)` ⇒ `{mã HĐNT}_PLBS{n}` đếm riêng type 5 (cả số
  đã xoá); `getValueAfterAnnexesAttribute` ⇒ null khi `isPrinciple()`; `detailUrl()` type 5 ⇒ `/assign/principle-contracts/{id}`.

- [ ] **Step 1:** Rà lại bảng kiểm Đợt 1 cho type 5: mọi nơi `onlyAnnexes()`, `TYPE_PLBS`, `isPlbs()`, `type IN (1,2)` (danh sách grep
  04/12: ~24 file — `git grep -n "onlyAnnexes()\|TYPE_PLBS\b\|isPlbs()" -- Modules app ':!*Tests*'`) ⇒ mỗi nơi ghi: giữ (không nhận 5) /
  đổi sang `isSupplementAnnex()` / `annexTypesOfRoot()` + task sẽ đổi. Mặc định **giữ** (chặn lọt), chỉ đổi nơi thuộc luồng duyệt /
  hiệu lực / HTHT / xem.
- [ ] **Step 2: Test** — `PrincipleContractModelTest`: `test_plbs_hdnt_code_and_seq` (2 PLBS HĐNT ⇒ `_PLBS1`, `_PLBS2`; xoá PLBS2 rồi
  lập ⇒ `_PLBS3`), `test_annex_types_of_root`, `test_principle_value_after_annexes_null`, `test_detail_url_plbs_hdnt`.
  `PrincipleNoLeakTest`: thêm dòng type 5 status 6 cùng khách — `GET /assign/contract-annexes`, `/assign/contracts`, picker YCXH,
  `Contract::familyDocumentIds`, `whereSelectableContractOrPlbs`, `scopeWithValueAfterAnnexes` của HĐ bán cùng khách ⇒ không thấy id type 5.
- [ ] **Step 3:** Chạy `vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleContractModelTest.php Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php` ⇒ FAIL ở ca mới của Model.
- [ ] **Step 4:** Cài helper; `nextAnnexCode` nhận `TYPE_PLBS_HDNT` (nhãn `PLBS`).
- [ ] **Step 5:** Chạy lại ⇒ PASS; `--filter 'ContractAnnex|Principle' Modules/Assign/Tests` không ca cũ nào đổi.

### Task 11: PLBS HĐNT — lập / sửa (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ContractService.php` (`createFromQuotation`, `update`, `assertQuotationMatchesRoot`)
- Modify: `hrm-api/Modules/Assign/Services/ContractAnnexService.php` (`assertParentState`, `defaultTemplateId`, hằng `PLBS_HDNT_INHERITED_COLUMNS`)
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ContractController.php` (`selectableQuotations`, `store`, `viewTypes`)
- Modify: `hrm-api/Modules/Assign/Http/Requests/Contract/ContractStoreRequest.php`, `ContractUpdateRequest.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleAnnexCreateTest.php`

**Interfaces:**
- Consumes: Task 10.
- Produces:
  - `POST /assign/contracts` body `{quotation_id, parent_contract_id = id HĐNT, description?, print_template_id?, template?, line_adjustments[].allocated_price}`
    ⇒ type 5, `parent_contract_id = root_contract_id = HĐNT`, mã `nextAnnexCode`, `allocated_price` mặc định = `quoted_price`, thành tiền theo
    `allocated_price` (đã có ở `recomputeTotals`).
  - Điều kiện (`assertParentState` nhánh type 5): cha phải type 4 (`MSG_PLBS_PARENT`), status = Có hiệu lực (6) — **không** nhận 21 / Đang
    thực hiện (câu hỏi 2); người gọi = người lập HĐNT (403 sẵn có).
  - Báo giá (`assertQuotationMatchesRoot` khi gốc là HĐNT, báo đồng thời): báo giá NT (`is_principle = 1`), trúng thầu, chưa lập HĐ, cùng
    `customer_id`, cùng `created_by`, **cùng `price_type_id`** (câu hỏi 1) ⇒ 422 key `quotation_id`. Báo giá NT + cha HĐ bán ⇒ 422 như cũ.
  - Chép từ HĐNT (đè FE, cả lập lẫn sửa): `PLBS_INHERITED_COLUMNS` + `price_type_id` + điều khoản `credit_limit, payment_method,
    duration_payment_day, payment_slow_limit, payment_method_content` (ERP `FirmContractService::store` addition_keys; câu hỏi 5); PLBS không có
    `until_date`, ĐK hiệu lực, phòng thực hiện (`PLBS_BLANK_COLUMNS`).
  - Mẫu in mặc định: `defaultTemplateId(TYPE_PLBS_HDNT, …)` = mẫu `hrm_print_templates` type 7 đang bật có tên bắt đầu "Phụ lục hợp đồng
    nguyên tắc" (rehearsal id 68 `PLHDNT3`), tra theo tên như `principleTemplateId()`; không có ⇒ null (câu hỏi 4).
  - `GET /assign/contracts/selectable-quotations?is_principle=1&parent_contract_id={HĐNT}` ⇒ chỉ báo giá NT cùng khách + người lập + loại giá
    (cùng điều kiện `assertQuotationMatchesRoot`); gốc không phải HĐNT/HĐ ⇒ rỗng.
  - `viewTypes()`: `?type=4` (hoặc 5) ⇒ `[TYPE_HDNT, TYPE_PLBS_HDNT]` (show / in / lịch sử / HTHT / ý kiến Pháp chế dùng chung).
  - Bỏ guard Đợt 1 "Chưa hỗ trợ lập phụ lục bổ sung cho hợp đồng nguyên tắc".

- [ ] **Step 1: Test** — `test_create_plbs_hdnt_from_new_principle_quotation` (type 5, mã `{HĐNT}_PLBS1`, các bên + loại giá + điều khoản =
  HĐNT, `allocated_price = quoted_price`, lịch sử `create` có `parent_contract_code`); `test_plbs_hdnt_rejects_wrong_quotation` (BG thường /
  khác khách / khác loại giá ⇒ 422, 3 lỗi báo cùng lúc khi lệch cả ba); `test_plbs_hdnt_only_creator` (403);
  `test_plbs_hdnt_requires_active_hdnt` (HĐNT Đang tạo / 21 / Hết hiệu lực ⇒ 422 `MSG_PARENT_STATUS`); `test_principle_quotation_cannot_make_sale_plbs`;
  `test_plg_on_hdnt_or_plbs_hdnt_rejected` (`assertCanCreateAnnex(…, TYPE_PLG)` ⇒ 422); `test_update_keeps_inherited_terms` (sửa gửi
  `credit_limit` khác ⇒ vẫn = HĐNT; sửa `allocated_price` ⇒ tổng đổi); `test_selectable_quotations_for_hdnt_parent`;
  `test_show_plbs_hdnt_requires_type_param` (`GET /{id}` không `type` ⇒ 404, `?type=4` ⇒ 200).
- [ ] **Step 2:** Chạy `vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleAnnexCreateTest.php` ⇒ FAIL.
- [ ] **Step 3:** Cài. `createFromQuotation`: thay cờ `$isHdnt` dùng cho giá điều chỉnh bằng "chứng từ mới dùng giá điều chỉnh" (type 4 hoặc
  cha HĐNT); FormRequest nhận `parent_contract_id` trỏ HĐNT, bỏ `until_date`/điều khoản khỏi rule khi có `parent_contract_id`.
- [ ] **Step 4:** Chạy ⇒ PASS; `vendor/bin/phpunit Modules/Assign/Tests/Feature/ContractAnnexSupplementTest.php` + `--filter Principle` xanh.

### Task 12: PLBS HĐNT — gửi duyệt, duyệt TP / Pháp chế / BGĐ, KH ký, hiệu lực (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ContractService.php` (`submit`, `assertNoEffectiveAnnex`, `closeOpenAnnexes`)
- Modify: `hrm-api/Modules/Assign/Services/ContractAnnexService.php` (`onActivated`), `ContractAnnexValueService.php` (`snapshotOnActivate`)
- Modify: `hrm-api/Modules/Assign/Services/ContractSupportAccountingService.php` (`rootSupportAccounting`, `inheritedDepartments`)
- Modify: `hrm-api/Modules/Assign/Services/ContractNotificationService.php` (`urlOf`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleAnnexApproveTest.php`

**Interfaces:**
- Consumes: Task 11.
- Produces:
  - `submit` type 5: lỗi = `printTemplateErrors` + `discountAllocationErrors` + KM (như HĐNT) — **không** kế hoạch giao hàng / tiến độ thanh
    toán / thời hạn thực hiện / hạn đến ngày; `assertSubmittable` kiểm lại cha (khoá HĐNT).
  - Bước TP = "Duyệt hợp đồng nguyên tắc" + phòng quản lý (có sẵn qua `tpPermissionFor`); BGĐ bắt buộc khi `principle_adjusted_price` hoặc
    `under_net_price` (có sẵn — Task này test bằng PLBS lập thật).
  - HTHT PLBS HĐNT kế thừa TNDN + phòng chính / hỗ trợ từ HTHT HĐNT (ERP `FirmSupportAccountingService:88` gồm HDNT_PLBS):
    `rootSupportAccounting` / `inheritedDepartments` dùng `isSupplementAnnex()`.
  - Xác nhận KH ký ⇒ Có hiệu lực ngay (`confirmAnnexSigned` có sẵn); `onActivated` kiểm lại HĐNT còn Có hiệu lực, ghi `annex_activated`
    lên HĐNT, **không** chụp giá trị trước / sau.
  - `assertNoEffectiveAnnex` / `closeOpenAnnexes` dùng `annexTypesOfRoot()` (HĐNT có PLBS Có hiệu lực ⇒ chặn Hủy duyệt / Đóng; Đóng HĐNT ⇒
    PLBS mở chuyển Đóng).
  - Thông báo `[HDNT]`, url type 5 ⇒ `/assign/principle-contracts/{id}` (sự kiện chờ duyệt ⇒ `/assign/principle-contracts/{id}/support-accounting`
    như HĐ bán — kiểm màn Duyệt HĐNT có đường này từ Task 8).

- [ ] **Step 1: Test** — `test_submit_plbs_hdnt_skips_delivery_and_payment_schedule`; `test_tp_needs_principle_permission_for_plbs_hdnt` (chỉ mã
  TP HĐ bán ⇒ 403); `test_plbs_hdnt_adjusted_price_forces_bgd` (Duyệt bước cuối ⇒ 422 key `bgd`, lý do "Có hàng điều chỉnh giá");
  `test_plbs_hdnt_under_net_forces_bgd` (dòng `allocated_price` < niêm yết × (100 − `sale_max_percent`)/100 ⇒ lý do "Có hàng bán dưới giá net: <mã>");
  `test_plbs_hdnt_listed_price_goes_customer_sign`; `test_signed_plbs_hdnt_active_and_logged_on_hdnt` (status 6, `effective_date` = ngày ký,
  `value_before_adjustment` null, lịch sử `annex_activated` trên HĐNT); `test_sign_blocked_when_hdnt_no_longer_active` (HĐNT về 20 trong lúc
  PLBS Chờ KH ký ⇒ 422, PLBS giữ 16); `test_plbs_hdnt_htht_inherits_hdnt_tndn`; `test_cancel_approve_hdnt_blocked_by_effective_plbs`;
  `test_notification_url_plbs_hdnt`.
- [ ] **Step 2:** Chạy `vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleAnnexApproveTest.php` ⇒ FAIL.
- [ ] **Step 3:** Cài.
- [ ] **Step 4:** Chạy ⇒ PASS; `--filter Contract Modules/Assign/Tests` = baseline + ca mới.

### Task 13: PLBS HĐNT — xem, tab Phụ lục, chờ duyệt, Trung tâm phê duyệt (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Transformers/DetailContractResource.php` (`resolveAnnexes`, cờ `is_can_create_plbs`), `ContractResource.php`
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ContractController.php` (`pendingApprovalBaseQuery` khi `?type=4`)
- Modify: `hrm-api/Modules/ApprovalCenter/Definitions/Assign/ContractDefinition.php` (`INBOX_TYPES`, tập loại khi `isPrinciple()`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleAnnexViewTest.php`, `hrm-api/tests/Feature/ApprovalCenter/Assign/ContractDefinitionTest.php` (thêm ca)

**Interfaces:**
- Consumes: Task 10–12.
- Produces: chi tiết HĐNT trả `annexes[]` = type 5 cùng gốc (ẩn Đang tạo của người khác — như HĐ bán), `is_can_create_plbs` =
  `canCreateAnnex($hdnt, TYPE_PLBS_HDNT)`, `is_can_create_plg = false`; chi tiết type 5 trả `root_contract_code` + `principle_conflicts = null`;
  `GET /assign/contracts/pending-approval?type=4` gồm cả type 5 (câu hỏi 8); Trung tâm phê duyệt nhận type 5 (nhãn chung "Hợp đồng bán hàng",
  mã `_PLBS` + `[HDNT]`, link `/assign/principle-contracts/{id}`), người duyệt bước TP theo `tpPermissionFor`.

- [ ] **Step 1: Test** — `test_hdnt_detail_lists_plbs_hdnt_only` (HĐNT có 1 PLBS HĐNT Có hiệu lực + 1 Đang tạo của người khác ⇒ chỉ thấy 1);
  `test_create_plbs_flag` (người lập + HĐNT 6 ⇒ true; người khác / HĐNT 21 ⇒ false; `is_can_create_plg` false);
  `test_pending_approval_type4_includes_plbs_hdnt`; `test_sale_pending_approval_excludes_plbs_hdnt`; ContractDefinitionTest
  `test_inbox_includes_plbs_hdnt_with_principle_tp_permission`.
- [ ] **Step 2:** Chạy 2 file test ⇒ FAIL.
- [ ] **Step 3:** Cài; nếu Trung tâm phê duyệt đã backfill thì **hỏi user** trước khi chạy `approval-inbox:backfill contract` trên rehearsal.
- [ ] **Step 4:** Chạy ⇒ PASS + `ContractDefinitionTest` 8 ca cũ xanh.

### Task 14: Sổ giá HĐNT — `PrincipleContractPriceBook` (BE)

**Files:**
- Create: `hrm-api/Modules/Assign/Services/PrincipleContractPriceBook.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleContractPriceBookTest.php`

**Interfaces:**
- Consumes: Task 10 (type 5), `Contract::lineUnitPrice()`.
- Produces: `PrincipleContractPriceBook::linesFor(Contract $hdnt): array` — mảng **có khoá** `"{erp_product_id}|{unit_id}"`, mỗi phần tử
  `['erp_product_id', 'unit_id', 'code', 'name', 'unit_name', 'vat_percent', 'listed_price' (quoted_price), 'price' (= lineUnitPrice),
  'source_contract_id', 'source_contract_code', 'source_line_id']`. Nguồn: dòng **cha** (`parent_id IS NULL`, `erp_product_id` có) của HĐNT +
  PLBS type 5 `root_contract_id = HĐNT`, status 6. Thứ tự đè: HĐNT trước, rồi PLBS theo `customer_signed_at, id`; trong 1 chứng từ theo
  `sort_order, id` (dòng sau đè). **1 truy vấn** (JOIN `hrm_contracts`), không kiểm trạng thái HĐNT (Đợt 3 kiểm). Ném
  `InvalidArgumentException` khi `$hdnt` không phải type 4. Đợt 3 (ĐHNT) đọc giá từ đây, không tin giá FE.

- [ ] **Step 1: Test** — `test_hdnt_lines_only`; `test_plbs_adds_new_product`; `test_later_activated_plbs_wins_regardless_of_id` (PLBS A id nhỏ
  ký sau PLBS B ⇒ giá A); `test_same_product_other_unit_is_separate_line`; `test_non_effective_plbs_ignored` (Đang tạo, Chờ KH ký, Hết hiệu
  lực, Đóng); `test_plbs_of_other_hdnt_ignored`; `test_child_lines_ignored`; `test_rejects_non_hdnt`; `test_single_query` (`DB::getQueryLog`
  đếm = 1).
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Cài.
- [ ] **Step 4:** Chạy ⇒ PASS.

### Task 15: PLBS HĐNT — hết hiệu lực, thay thế, gia hạn, thanh lý (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/PrincipleContractExtendService.php` (duyệt gia hạn từ Hết hiệu lực — theo câu hỏi 3)
- Modify: `hrm-api/Modules/Assign/Services/ContractService.php` (`liquidate` — theo câu hỏi 6, mặc định không đổi)
- Test: `hrm-api/Modules/Assign/Tests/Feature/PrincipleAnnexLifecycleTest.php`

**Interfaces:**
- Consumes: Task 11–12; `PrincipleContractActivationService::expireChildren`, lệnh `assign:activate-signed-contracts` (có sẵn).
- Produces (khoá lại bằng test, phần lớn đã có code):
  - HĐNT quá `until_date` (lệnh đêm) / bị HĐNT mới thay ⇒ PLBS type 5 status 6 ⇒ 20, lịch sử `expire` ghi mã HĐNT; PLBS chưa kết thúc
    (Đang tạo → Chờ KH ký) **không** đổi nhưng không gửi duyệt / ký được nữa (cha ≠ 6).
  - Duyệt gia hạn HĐNT đang Hết hiệu lực ⇒ (nếu user chọn phương án khuyến nghị) PLBS có lịch sử `expire` **do HĐNT này hết hạn** quay về 6 +
    lịch sử `activate` ghi "Theo gia hạn HĐNT {mã}"; PLBS hết hiệu lực vì lý do khác giữ nguyên.
  - Thanh lý HĐNT: chặn khi còn PLBS chưa kết thúc (Task 9, có sẵn); PLBS Có hiệu lực giữ nguyên (như PLBS HĐ bán).

- [ ] **Step 1: Test** — `test_expire_hdnt_expires_effective_plbs_only`; `test_replaced_hdnt_expires_its_plbs` (bổ sung cho ca Đợt 1 với PLBS lập
  thật); `test_pending_plbs_cannot_submit_after_hdnt_expired`; `test_extend_approve_from_expired_revives_plbs` (hoặc `…_keeps_plbs_expired` theo
  câu hỏi 3); `test_liquidate_blocked_by_open_plbs_hdnt`; `test_liquidate_keeps_effective_plbs`.
- [ ] **Step 2:** Chạy ⇒ FAIL ở ca gia hạn (các ca khác có thể PASS ngay — ghi rõ ca nào đã xanh từ Đợt 1).
- [ ] **Step 3:** Cài phần còn thiếu.
- [ ] **Step 4:** Chạy ⇒ PASS; `--filter Principle Modules/Assign/Tests/Feature` + `PrincipleContractExtendTest` + `PrincipleContractActivationTest` xanh.

### Task 16: PLBS HĐNT — FE (tab Phụ lục HĐNT, form lập/sửa, chi tiết, duyệt) + e2e

**Files:**
- Create: `HRM/.plans/gop-db/hop-dong-nguyen-tac/mockup-plbs-hdnt.html` (đo style V2 thật) — **user chốt mockup trước Step 2**
- Modify: `hrm-client/utils/contract-link.js` (`HRM_CONTRACT_TYPE_PLBS_HDNT = 5`; `isPrincipleContract` nhận 4 và 5; `hrmContractPath(id, 5)` ⇒ `/assign/principle-contracts/{id}`)
- Modify: `hrm-client/pages/assign/contracts/_id/index.vue` (hiện tab Phụ lục cho HĐNT; chế độ phụ lục khi type 5: link HĐ gốc, ẩn Hạn đến ngày / Gia hạn / Thanh lý)
- Modify: `hrm-client/pages/assign/contracts/_id/edit.vue` (`isAnnexMode` nhận type 5; khối điều khoản chỉ đọc từ HĐNT; tiêu đề "Lập phụ lục bổ sung HĐNT")
- Modify: `hrm-client/pages/assign/contracts/components/ContractAnnexTab.vue` (`plbsPath` theo loại gốc ⇒ `/assign/principle-contracts/create?parent_contract_id=X`), `ContractQuotationSearchModal.vue` (`principle` + `parent-contract-id`)
- Modify: `hrm-client/pages/assign/principle-contracts/pending-approval/index.vue` (cột Loại, link theo `hrmContractPath`)
- Test: `HRM/e2e/tests/assign/principle-contract-annexes.spec.ts`

**Interfaces:** Consumes `annexes[]`, `is_can_create_plbs`, `selectable-quotations?is_principle=1&parent_contract_id`, `?type=4` (Task 11–13).

- [ ] **Step 1:** Mockup (copy khuôn `mockup-hdnt.html` + tab Phụ lục Phase 40): tab Phụ lục trong chi tiết HĐNT (nút "Lập phụ lục bổ sung",
  không có "Lập phụ lục giảm"); form lập PLBS HĐNT (các bên + loại giá + điều khoản chỉ đọc "Theo hợp đồng nguyên tắc", chọn báo giá NT, cột
  Giá điều chỉnh, Diễn giải); chi tiết PLBS HĐNT (link HĐNT gốc, không nút Gia hạn / Thanh lý / YCXH); màn Duyệt có dải lý do BGĐ.
- [ ] **Step 2:** Cài FE theo mockup đã chốt; `grep -rn '<input \|<textarea\|<select \|<button ' ` trên file sửa phải rỗng.
- [ ] **Step 3: e2e** (tài khoản namdangit, có + không quyền) — `tab Phu luc HDNT chi co nut Lap PLBS`, `lap PLBS HDNT tu bao gia NT moi`,
  `bao gia khac loai gia khong hien trong popup`, `cac ben + dieu khoan chi doc theo HDNT`, `PLBS lech gia hien Chuyen duyet BGD`,
  `TP khong quyen HDNT khong thay nut Duyet PLBS`, `ky xong PLBS Co hieu luc hien o tab Phu luc`, `PLBS HDNT khong hien o danh sach phu luc HD ban`,
  `nguoi khong lap HDNT khong thay nut Lap PLBS`.
- [ ] **Step 4:** Đo DOM (vị trí/khoảng cách nút 12px, số cột bảng, badge màu BE) bằng Playwright MCP `http://127.0.0.1:<cổng client>`.
- [ ] **Step 5:** Chạy toàn bộ `principle-contract-annexes`, `principle-contracts`, `contract-annexes-*` — đọc dòng tổng kết (serial: "did not run" ≠ passed).

### Checkpoint Đợt 2
(ghi theo khuôn checkpoint của HRM CLAUDE.md khi wrap up)

### Câu hỏi mở Đợt 2 (cần user trả lời trước khi code — số trong ngoặc là khuyến nghị)
1. Báo giá NT của PLBS phải **cùng loại giá** với HĐNT? ERP không kiểm mà chép loại giá HĐNT đè lên (giá niêm yết trên dòng có thể lệch
   loại giá). (Khuyến nghị: bắt cùng loại giá, lệch ⇒ 422.)
2. Lập / ký PLBS khi HĐNT đang **Gia hạn chờ duyệt (21)**? (Khuyến nghị: chặn — chỉ HĐNT Có hiệu lực; PLBS đang chờ KH ký đợi gia hạn xong.)
3. Gia hạn HĐNT **đã Hết hiệu lực** được duyệt: PLBS bị kéo Hết hiệu lực cùng HĐNT có **sống lại** không? ERP không (mất giá PLBS khi lập đơn).
   (Khuyến nghị: sống lại, chỉ PLBS hết hiệu lực do chính HĐNT đó hết hạn; ĐHNT vẫn không sống lại như §8.3.)
4. Mẫu in mặc định PLBS HĐNT: (1) mẫu tên "Phụ lục hợp đồng nguyên tắc…" (rehearsal id 68 `PLHDNT3`) — khuyến nghị; (2) chép mẫu của HĐNT
   như ERP; (3) mẫu PLBS HĐ bán `PLBSHDBTC` (id 106).
5. Điều khoản thanh toán (hạn mức, phương thức, hạn TT, số lần chậm, nội dung) trên PLBS: (Khuyến nghị: chép từ HĐNT, chỉ đọc — như ERP;
   PLBS không đổi điều khoản.)
6. Thanh lý HĐNT: PLBS Có hiệu lực của nó (Khuyến nghị: giữ nguyên như PLBS HĐ bán — sổ giá chỉ dùng khi HĐNT Có hiệu lực) hay chuyển Hết hiệu lực?
7. "PLBS duyệt sau cùng thắng" tính theo (Khuyến nghị: thời điểm PLBS chuyển Có hiệu lực — `customer_signed_at`) hay giờ TP duyệt (`approved_at`, như khung cũ)?
8. Danh sách "HĐNT chờ duyệt" + Trung tâm phê duyệt có gồm PLBS HĐNT? (Khuyến nghị: có, cột Loại phân biệt.)
9. Nhánh code Đợt 2: (Khuyến nghị: tiếp `gop_db-hop-dong-nguyen-tac` vì Đợt 1 chưa merge) hay nhánh mới tách từ nhánh đó? Cho agent commit từng task như Đợt 1 không?

---

## ĐỢT 3 — Đơn hàng nguyên tắc (ĐHNT, type 6) (chi tiết, viết 05/12)

**Goal:** Người lập HĐNT lập được ĐHNT từ HĐNT Có hiệu lực (hàng + giá lấy từ sổ giá, chỉ nhập SL), đơn được tự duyệt hoặc TP duyệt
theo cờ phòng (+ Pháp chế khi sửa mẫu in, không BGĐ, không KH ký), Có hiệu lực từ ngày duyệt xong, rồi lập được YCXH 21/22 (hàng + KM);
ĐHNT sống / chết đúng theo HĐNT.

**Nền đã có (HEAD api `1c2f2a37d` · client `4290e1939`, đã đọc 05/12):**
- `Contract::TYPE_DHNT = 6`, nhãn "Đơn hàng nguyên tắc", `isDhnt()` (chưa ai gọi), `PRINCIPLE_TYPES` gồm 6; `getNextCode` đã ra `DHNT_…` đếm riêng type 6.
- `PrincipleContractPriceBook::linesFor(Contract $hdnt): array` — khoá `"{erp_product_id}|{unit_id|0}"`, trả `[]` khi HĐNT không hiệu lực
  (6, hoặc 21 có `extend_from_status = 6`).
- `PrincipleContractActivationService::expireUnexportedOrders()` đang `return []` (TODO); `reviveChildren` chỉ PLBS; khuôn đếm phiếu xuất /
  mượn bán ở `expireErpHdnt` (232-262).
- `tpPermissionFor` trả "Duyệt hợp đồng nguyên tắc" cho mọi `isPrinciple()` (gồm 6); `applyPendingApprovalScope` đã tách nhánh `PRINCIPLE_TYPES`.
- `quotation_id` nullable (migration 2026_11_28_000005) ⇒ ĐHNT không cần báo giá.
- Cột `departments.department_lead_approve_principle_order` có sẵn trong DB gộp (rehearsal: 93 phòng = 0, 10 phòng = 1), HRM **chưa** đọc / chưa có ô cài.
- Mẫu in: KHÔNG có mẫu riêng cho ĐHNT ở cả ERP lẫn HRM (rehearsal chỉ id 68 PLHĐNT + id 78 HĐNT). ERP chép `template` + `template_print_product` của HĐNT sang đơn.
- Menu `components/subsystem-menu/sale-hub.js:75` ("Đơn hàng nguyên tắc" placeholder), `:385` ("ĐH Nguyên tắc" chờ duyệt placeholder);
  `HideErpMenusMenuSettingSeeder.php:123,128` đang ẩn 2 mục này.

**⚠️ Rủi ro lớn nhất — ĐHNT đang bị coi là "phụ lục":** `Contract::isAnnex()` = type ∉ {1, 4} ⇒ type 6 rơi nhánh phụ lục ở 35 chỗ gọi
(`destroy` → `destroyAnnex`, `submit` bỏ kiểm, `confirmCustomerSigned` → `confirmAnnexSigned`, `activateIfEffective` / `markInProgress` /
`expireIfOverdue` return sớm, `liquidate` throw, `ContractPaymentScheduleService::collected()` = 0, `ContractExportProgressService::effectivePlbs` rỗng…);
FE `isContractAnnex(6)` cũng true. Task 17 tách ĐHNT ra trước mọi việc khác.

**Chốt kỹ thuật của plan (sai thì sửa 1 chỗ, ghi để reviewer đối chiếu):**
- ĐHNT là **chứng từ gốc của họ riêng nó** (giống HĐ bán), không phải phụ lục: `parent_contract_id = HĐNT`, **`root_contract_id = NULL`**
  (khác định hướng spec §4.2). Lý do: `root_contract_id` đang dùng gom công nợ (`DebtLimitService` `COALESCE(root_contract_id, id)`), tiến độ xuất,
  doanh thu, `familyDocumentIds` theo gốc — để root = HĐNT thì nợ / xuất của mọi ĐHNT dồn về id HĐNT (sai: HĐNT không bán). Đợt 4 PLG ĐHNT
  sẽ có `root_contract_id = ĐHNT` đúng khuôn Phase 40. Liên kết ĐHNT → HĐNT luôn đọc qua `parent_contract_id`.
- Phòng / công ty của ĐHNT = **chép từ HĐNT** (cờ tự duyệt đọc theo phòng của đơn — spec §3.4, sửa lỗi ERP #4).
- Dòng hàng lưu `hrm_contract_product_prices`: `quoted_price = listed_price`, `allocated_price = price` (sổ giá), `qty_needed` = SL nhập,
  chỉ dòng SL > 0; `usesAllocatedPrice()` thêm type 6 ⇒ thành tiền / KM / in / HTHT dùng đúng giá HĐNT. **BE bỏ mọi giá FE gửi**, so khoá
  `(erp_product_id, unit_id)` với `linesFor` (sửa lỗi ERP #5, #6).
- Luồng duyệt dùng lại máy trạng thái HĐ bán, chỉ rẽ ở đích: `3/13 →(gửi) 2 [bước "duyệt đơn"] →(cờ sửa mẫu in) 14 → 6`. Không 15, không 16/17.
  Ở bước 2: phòng cờ **0** ⇒ người duyệt = **chính người lập** (không cần quyền, như ERP); cờ **1** ⇒ TP (quyền theo câu hỏi 3 + quản lý phòng).
  Người lập bấm "Lưu và gửi duyệt" ⇒ cờ 0 thì FE mở thẳng màn Duyệt (HTHT) để người lập bấm Duyệt — như ERP, giữ được bước HTHT.
- `effective_date` = ngày duyệt bước cuối; `execution_end_date` = `until_date` HĐNT (để `can_export` + `is_missing_execution_base` = false);
  duyệt gia hạn HĐNT ⇒ cập nhật `execution_end_date` cho ĐHNT con còn sống.
- Thông báo prefix mới `[DHNT]` (nhãn "Đơn hàng nguyên tắc"), khai theo `notification-convention` mục 3.
- Màn: `/assign/principle-orders` (danh sách, `create?parent_contract_id=`, `{id}`, `{id}/edit`, `{id}/support-accounting`, `pending-approval`) —
  vỏ mỏng `extends` màn `pages/assign/contracts/*` với `contractType = 6`, như HĐNT. API dùng chung `/assign/contracts` + `?type=6`.
- Thu tiền / mượn bán / xuất giữ / công nợ / quyết toán theo ĐHNT HRM: **Đợt 5** (như khung). Đợt 3 chỉ mở xuất hàng 21/22 + KM.
  ⇒ Không go-live ĐHNT trước khi xong Đợt 5 (mục menu giữ ẩn ở Cài đặt phân hệ).

### Global Constraints (Đợt 3 — mang từ Đợt 1–2)
- Nhánh: tiếp `gop_db-hop-dong-nguyen-tac` (worktree `websites/wt-hop-dong-nguyen-tac`) — **user xác nhận khi cho code**.
- Mọi bước code / migration / chạy DB / catalog-sync / push phải hỏi riêng (repo · nhánh · file). Đợt 3 dự kiến **không migration**
  (cột cờ phòng có sẵn; mọi cột ĐHNT dùng lại của `hrm_contracts`). Phát sinh migration ⇒ dừng hỏi.
- Không đổi hành vi type 1–5: rẽ nhánh mới chỉ bật khi `isDhnt()`. Chạy lại `--filter Contract` (baseline 6E+2F: ContractHthtStepFlowTest ×7,
  ContractProfitAnalysisTest ×1), `--filter 'Principle|Annex'`, `ContractDefinitionTest`, e2e `principle-*` + `contract-annexes-*` + `contracts-*`.
- Quyền gọi bằng tên, kiểm ở BE, super admin không bypass; quyền duyệt không có phạm vi.
- FE: `V2Base*`, badge màu BE trả, nút không dùng được thì ẩn, mockup user chốt trước khi code FE, Playwright + đo DOM trước khi báo xong.
- PHPUnit chạy DB rehearsal `hrm_erp_rbac_rehearsal`, `DatabaseTransactions`, trong `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-hop-dong-nguyen-tac/hrm-api`.

### Review Focus (Đợt 3)
1. ĐHNT gửi giá khác sổ giá / hàng ngoài phạm vi / cùng hàng khác đơn vị ⇒ lưu đúng giá sổ giá hoặc 422 theo dòng; không bao giờ lưu giá FE. Test Task 19.
2. Phòng cờ 0: người lập tự duyệt được; người khác (kể cả TP có quyền) **không** duyệt thay; phòng cờ 1: người lập không tự duyệt; đổi cờ phòng
   sau khi gửi ⇒ xét theo cờ **lúc bấm duyệt** của phòng đơn. Test Task 20.
3. ĐHNT không bao giờ vào 15 / 16: kể cả có lý do BGĐ của HĐ bán (vượt hạn mức, nợ…), `composeBgdReasons` bỏ qua type 6. Test Task 20.
4. HĐNT hết hạn / bị thay / về 21: ĐHNT Có hiệu lực **chưa có YCXH (≠ Đang tạo) và chưa có mượn bán** ⇒ 20; đơn đã xuất dở giữ 6/19 và vẫn
   lập YCXH tiếp được; ĐHNT chưa duyệt không gửi / duyệt được nữa; lập ĐHNT mới bị chặn khi HĐNT ≠ 6. Test Task 21.
5. ĐHNT lọt vào luồng HĐ bán / phụ lục: danh sách HĐ bán, `/assign/contract-annexes`, giá trị sau phụ lục, thu tiền / mượn bán (chưa mở tới Đợt 5)
   ⇒ không hiện; YCXH 21/22 thì hiện. Test Task 17 + 22.

### Task 17: Tách ĐHNT khỏi "phụ lục" + bảng kiểm type 6

**Files:**
- Modify: `hrm-api/Modules/Assign/Entities/Contract/Contract.php` (`isAnnex`, `usesAllocatedPrice`, `detailUrl`, `annexTypesOfRoot`, comment dòng 112/326)
- Modify: các chỗ gọi `isAnnex()` mà bảng kiểm đánh "đổi" (35 chỗ: `git grep -n "isAnnex()" -- Modules app ':!*Tests*'`)
- Modify: `hrm-client/utils/contract-link.js` (`HRM_CONTRACT_TYPE_DHNT = 6`; `isContractAnnex` loại 6; `isPrincipleContract` giữ [4,5] — tên này đang nghĩa "vỏ HĐNT"; thêm `isPrincipleOrder`; `hrmContractPath(id, 6)` ⇒ `/assign/principle-orders/{id}`)
- Modify: `HRM/.plans/gop-db/hop-dong-nguyen-tac/bang-kiem-noi-doc-hrm-contracts.md` (thêm mục F "type 6")
- Test: `Modules/Assign/Tests/Feature/PrincipleContractModelTest.php`, `PrincipleNoLeakTest.php` (thêm ca)

**Interfaces:**
- Produces: `isAnnex()` = type ∈ {2, 3, 5, 7} (PLG ĐHNT sẵn chỗ cho Đợt 4); `usesAllocatedPrice()` gồm 6; `detailUrl()` type 6 ⇒
  `/assign/principle-orders/{id}`; `annexTypesOfRoot(ĐHNT)` ⇒ `[]` (Đợt 4 đổi thành `[7]`); `Contract::principleRoot(): ?Contract` — HĐNT của
  chứng từ nguyên tắc (type 4 ⇒ chính nó, 5 ⇒ root, 6 ⇒ parent).

- [ ] **Step 1:** Bảng kiểm mục F: mỗi chỗ gọi `isAnnex()` + mọi nơi lọc `type IN (1,2)` / `onlyContracts()` / `TYPE_CONTRACT` trong luồng xuất,
  lệnh lịch, HTHT, in ⇒ ghi: ĐHNT **như HĐ gốc** / **giữ chặn** / **Task N đổi**. Mặc định giữ chặn (chặn lọt), chỉ mở nơi thuộc luồng duyệt /
  hiệu lực / xuất 21-22 / HTHT / in / KM.
- [ ] **Step 2: Test** — Model: `test_dhnt_is_not_annex`, `test_dhnt_uses_allocated_price`, `test_dhnt_detail_url`, `test_principle_root_of_each_type`,
  `test_annex_types_of_dhnt_empty`. NoLeak: dòng type 6 status 6 cùng khách ⇒ không có ở `GET /assign/contracts`, `/assign/contracts/pending-approval`,
  `/assign/contract-annexes`, `familyDocumentIds`/`withValueAfterAnnexes` của HĐ bán, picker thu tiền / ĐNTT / điều chỉnh công nợ / mượn bán.
- [ ] **Step 3:** Chạy `vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleContractModelTest.php Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php` ⇒ FAIL ca Model mới.
- [ ] **Step 4:** Cài helper + đổi các chỗ bảng kiểm đánh "đổi ở Task 17".
- [ ] **Step 5:** Chạy lại ⇒ PASS; `--filter 'Contract|Principle|Annex'` = baseline + ca mới.

### Task 18: Cờ phòng "Trưởng phòng duyệt đơn hàng nguyên tắc"

**Files:**
- Modify: `hrm-api/Modules/MasterData/Support/RegulationTabRegistry.php` (khối "Duyệt hợp đồng bán" ~340-351)
- Modify: `hrm-client/components/regulation-config/data.js` (~438-447, nhãn khớp 1-1 BE)
- Create: `hrm-api/Modules/Assign/Support/PrincipleOrderApproval.php`
- Test: `Modules/Assign/Tests/Feature/PrincipleOrderApprovalFlagTest.php`

**Interfaces:**
- Produces: field `department_lead_approve_principle_order` => `['label' => 'Trưởng phòng duyệt đơn hàng nguyên tắc', 'type' => 'boolean', 'required' => true]`
  (giữ ngữ nghĩa ERP **1 = TP duyệt, 0 = tự duyệt**, không đảo nhãn); `PrincipleOrderApproval::selfApprove(int $departmentId): bool` (đọc
  `DB::table('departments')` lúc gọi, không cache; phòng không tồn tại / NULL ⇒ **false** = TP duyệt, fail-closed).

- [ ] **Step 1: Test** — `test_flag_zero_is_self_approve`, `test_flag_one_needs_tp`, `test_missing_department_needs_tp`, `test_regulation_tab_saves_flag`
  (lưu qua API màn Quy chế ⇒ cột đổi; ERP đọc chung cột).
- [ ] **Step 2:** Chạy ⇒ FAIL. **Step 3:** Cài. **Step 4:** Chạy ⇒ PASS; Playwright mở màn Quy chế phòng ⇒ ô hiện đúng giá trị phòng cờ 1.

### Task 19: ĐHNT — lập / sửa / xoá (BE)

**Files:**
- Create: `hrm-api/Modules/Assign/Services/PrincipleOrderService.php`
- Create: `hrm-api/Modules/Assign/Http/Requests/Contract/PrincipleOrderStoreRequest.php` (dùng cho cả sửa)
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ContractController.php` (`viewTypes` nhận `?type=6`; `store`/`update` rẽ khi type 6), `Routes/api.php`
- Modify: `hrm-api/Modules/Assign/Transformers/DetailContractResource.php`, `ContractResource.php` (cờ `is_can_create_order` trên HĐNT; `parent_contract_code` trên ĐHNT)
- Test: `Modules/Assign/Tests/Feature/PrincipleOrderCreateTest.php`

**Interfaces:**
- Consumes: Task 17, `PrincipleContractPriceBook::linesFor`.
- Produces:
  - `GET /assign/contracts/{hdnt}/principle-order-lines` ⇒ `linesFor()` dạng mảng (kèm `key`) — dùng cho form lập; 422 nếu không lập được (cùng điều kiện dưới).
  - `POST /assign/contracts/principle-orders` body `{parent_contract_id, code_input, description?, lines: [{key, qty}], promotions?, service_items?,
    delivery_address?, need_install?, customer_contact_id?, print_template_id?, template?, template_print_product?, files?}` ⇒ type 6.
  - `PUT /assign/contracts/{id}` khi type 6 ⇒ `PrincipleOrderService::update` (chỉ status 3/13, người lập); **không đổi được `parent_contract_id`** (sửa lỗi ERP mới #4).
  - `PrincipleOrderService::assertCanCreate(Contract $hdnt)`: type 4, status **6** (21 / 20 / khác ⇒ 422 `MSG_HDNT_NOT_ACTIVE`), người gọi = người lập HĐNT (403).
  - Dòng: mỗi `key` phải có trong `linesFor` (thiếu ⇒ 422 `lines.{i}.key` "Hàng không thuộc hợp đồng nguyên tắc"); `qty` số ≥ 0; ít nhất 1 dòng > 0 khi gửi duyệt
    (Lưu nháp cho phép tất cả 0); dòng 0 không lưu. Giá / VAT / tên / mã lấy từ sổ giá (VAT theo câu hỏi 6). Lỗi báo **đồng thời** mọi dòng.
  - Giá niêm yết đổi (câu hỏi 1): nếu chọn "chặn như ERP" ⇒ dòng SL > 0 có `listed_price` ≠ giá niêm yết hiện hành theo loại giá + công ty
    (`repriceErpItems` như BG NT) ⇒ 422 theo dòng "Giá niêm yết đã đổi — lập phụ lục bổ sung HĐNT trước".
  - Chép từ HĐNT, đè FE (cả lập lẫn sửa): `company_id, department_id, customer_*`, bên bán / tài khoản / người ký, `price_type_id`, điều khoản
    `credit_limit, payment_method, duration_payment_day, payment_slow_limit, payment_method_content`, `print_template_id, template, template_original,
    template_print_product` (lúc lập; sửa sau đó ⇒ `need_legal_approval` qua `resolveTemplateFields` có sẵn), HTHT phòng / NV thực hiện (`syncImplements`
    từ HĐNT — sửa lỗi ERP mới #5). Dịch vụ đi kèm chép từ HĐNT lúc lập, sửa / xoá được (như ERP). Không `until_date`. **Có tiến độ thanh toán + kế hoạch giao hàng**
    (câu 5, khác ERP) — lưu bằng đúng bảng / khối của HĐ bán (type 1), không chép từ HĐNT, người lập nhập.
  - Mã: `getNextCode($code_input)` ⇒ `DHNT_{cty}_{phòng}_{yy}_{STT}_{code_input}` (phòng = phòng HĐNT).
  - Xoá: người lập, status 3/13 ⇒ xoá hẳn như HĐ bán (`destroy` nhánh HĐ gốc sau Task 17).
  - `is_can_create_order` (HĐNT) = người lập + status 6 + `linesFor` không rỗng.

- [ ] **Step 1: Test** — `test_create_dhnt_prices_from_price_book` (gửi giá 1 ⇒ lưu `allocated_price` = sổ giá, `quoted_price` = niêm yết, tổng = Σ SL × giá);
  `test_plbs_price_wins_on_order` (HĐNT + PLBS đè giá ⇒ đơn lấy giá PLBS); `test_unit_mismatch_rejected` (cùng hàng khác ĐVT không có trong sổ ⇒ 422 đúng dòng);
  `test_zero_lines_dropped_and_submit_needs_one` (nháp toàn 0 ⇒ lưu; gửi duyệt toàn 0 ⇒ 422); `test_only_hdnt_creator` (403);
  `test_hdnt_must_be_active` (HĐNT 3 / 21 / 20 ⇒ 422); `test_copies_terms_party_template_from_hdnt` (FE gửi `credit_limit` khác ⇒ vẫn = HĐNT);
  `test_cannot_change_parent_on_update`; `test_code_prefix_dhnt`; `test_delete_draft`; `test_hdnt_flag_can_create_order`;
  `test_errors_reported_together` (2 dòng sai + thiếu `code_input` ⇒ 3 lỗi một lần); + ca câu hỏi 1 / câu hỏi 6 theo đáp án.
- [ ] **Step 2:** Chạy `vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleOrderCreateTest.php` ⇒ FAIL.
- [ ] **Step 3:** Cài.
- [ ] **Step 4:** Chạy ⇒ PASS; `--filter Principle` xanh.

### Task 20: ĐHNT — gửi duyệt, tự duyệt / TP / Pháp chế, hiệu lực, Không duyệt, Hủy duyệt, HTHT, thông báo, Trung tâm phê duyệt (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ContractService.php` (`submit`, `canActOnApprovalStep`, `applyPendingApprovalScope`, `approve`, `composeBgdReasons`,
  `recomputeEffectiveDates`, `activateIfEffective`, `cancelApprove`/`canCancelApprove`)
- Modify: `hrm-api/Modules/Assign/Services/ContractSupportAccountingService.php` (`rootSupportAccounting`, `inheritedDepartments` nhận type 6 qua `principleRoot()`)
- Modify: `hrm-api/Modules/Assign/Services/ContractNotificationService.php` (`prefixOf` type 6 ⇒ `[DHNT]`, `urlOf`), `app/Support/NotificationMeta` bảng prefix (khai `DHNT`)
- Modify: `hrm-api/Modules/ApprovalCenter/Definitions/Assign/ContractDefinition.php` (`INBOX_TYPES` + 6, `version()` 4 ⇒ 5, người duyệt bước 2 của type 6)
- Test: `Modules/Assign/Tests/Feature/PrincipleOrderApproveTest.php`, `tests/Feature/ApprovalCenter/Assign/ContractDefinitionTest.php` (thêm ca)

**Interfaces:**
- Consumes: Task 18 (`PrincipleOrderApproval::selfApprove`), Task 19.
- Produces:
  - `submit` type 6: lỗi = dòng SL > 0 + `printTemplateErrors` + KM `submitErrors` + `assertCanCreate(HĐNT)` (HĐNT phải còn 6) + kiểm kế hoạch giao hàng
    và tiến độ thanh toán **như HĐ bán type 1** (câu 5) — không kiểm thời hạn thực hiện, `until_date`. 3/13 ⇒ 2.
  - `canActOnApprovalStep` bước 2 của type 6: `selfApprove(dept đơn)` ⇒ chỉ `auth()->id() === created_by`; ngược lại ⇒ quyền TP (câu hỏi 3) +
    `managesContractDepartment`. Người lập ở phòng cờ 1 ⇒ 403 dù là TP (trừ khi chính họ quản lý phòng — giữ luật HĐ bán: kiểm như mọi TP).
  - `approve` type 6: bước 2 ⇒ `need_legal_approval` ? 14 : **6**; bước 14 ⇒ **6**. Không `assertNoBgdNeeded`, `composeBgdReasons` trả `[]` cho type 6,
    `transferToBgd` 422. Khi chuyển 6: `effective_date = today`, `execution_end_date = HĐNT.until_date`, `approved_at/by` như HĐ bán; kiểm lại HĐNT còn 6
    (trong transaction, `lockForUpdate` HĐNT) — không ⇒ 422 "HĐNT không còn hiệu lực".
  - Không duyệt (`reject`, lý do bắt buộc) ⇒ 13 như HĐ bán.
  - Hủy duyệt (câu hỏi 7, khuyến nghị): từ 6, người đã duyệt bước cuối, khi chưa có YCXH (≠ Đang tạo) / mượn bán / PLG / phiếu thu ⇒ 13, ghi lịch sử.
  - HTHT ĐHNT: tính khi duyệt như HĐ bán; % TNDN + `discount_tndn_percent` + phòng chính / hỗ trợ / NV / quy chế **kế thừa HĐNT** (ERP
    `FirmSupportAccountingService.php:88-93, 586-597`); thưởng NVKD **có** (như ERP — khác HĐNT; ghi lại nếu user muốn khác).
  - Thông báo `[DHNT] Chờ duyệt / Đã duyệt / Không duyệt / Hủy duyệt: {mã}` — cờ 0 **không** gửi "chờ duyệt" cho TP (sửa lỗi ERP mới #10); cờ 1 gửi TP phòng đơn.
  - Trung tâm phê duyệt: type 6 status 2/14 vào hộp; người duyệt bước 2 = người lập (cờ 0) hoặc TP theo quyền + phòng (cờ 1); nhãn chung
    "Hợp đồng bán hàng" + `[DHNT]`; link `detailUrl()`. Sau sửa: **hỏi user** trước khi chạy `approval-inbox:backfill contract` + `approval-inbox:verify` trên rehearsal.

- [ ] **Step 1: Test** — `test_submit_dhnt_skips_delivery_payment_execution`; `test_self_approve_dept_creator_approves_to_effective` (cờ 0 ⇒ 2 ⇒ 6,
  `effective_date` hôm nay, `execution_end_date` = `until_date` HĐNT, `can_export` true); `test_self_approve_dept_other_user_403` (kể cả TP có quyền);
  `test_tp_dept_creator_cannot_self_approve`; `test_tp_needs_permission_and_manages_dept`; `test_edited_template_goes_legal_then_effective`
  (2 ⇒ 14 ⇒ 6, cả nhánh tự duyệt); `test_never_bgd` (đơn có lý do BGĐ kiểu HĐ bán ⇒ vẫn 6; `transferToBgd` 422); `test_flag_read_at_approve_time`;
  `test_approve_blocked_when_hdnt_left_active`; `test_reject_back_to_13`; `test_cancel_approve_rules` (theo câu hỏi 7); `test_htht_inherits_hdnt_tndn_and_depts`;
  `test_notifications_dhnt_prefix_and_no_tp_ping_on_self_approve`. ContractDefinitionTest: `test_inbox_dhnt_self_approve_assignee_is_creator`,
  `test_inbox_dhnt_tp_assignee_by_permission_and_department`.
- [ ] **Step 2:** Chạy 2 file ⇒ FAIL.
- [ ] **Step 3:** Cài.
- [ ] **Step 4:** Chạy ⇒ PASS; `--filter Contract` = baseline + ca mới; `ContractDefinitionTest` ca cũ xanh.

### Task 21: ĐHNT theo vòng đời HĐNT + vòng đời riêng (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/PrincipleContractActivationService.php` (`expireUnexportedOrders`, comment `reviveChildren`)
- Modify: `hrm-api/Modules/Assign/Services/PrincipleContractExtendService.php` (`approve`: cập nhật `execution_end_date` ĐHNT con còn sống)
- Modify: `hrm-api/Modules/Assign/Services/ContractService.php` (`liquidate` TODO ~2240; `markInProgress`, `close` cho type 6), `app/Console/Commands/Assign/ActivateSignedContractsCommand.php` (lượt Đang thực hiện nhận type 6)
- Test: `Modules/Assign/Tests/Feature/PrincipleOrderLifecycleTest.php`

**Interfaces:**
- Consumes: Task 19–20, `expireChildren` (đã gọi `expireUnexportedOrders`).
- Produces:
  - `expireUnexportedOrders(Contract $hdnt): array` (trả mã đơn bị đẩy): ĐHNT `parent_contract_id = HĐNT`, status 6, **không** có `product_export_requests`
    (`emplement_contract_id` = đơn, status ≠ Đang tạo) và **không** có `borrow_sell_requests` (status ≠ 3) ⇒ 20 + lịch sử `expire` ghi mã HĐNT
    (khuôn `expireErpHdnt` 232-262, đếm bằng 1 truy vấn `whereNotExists`, không loop). Đơn 19 / đơn có YCXH giữ nguyên.
  - Gọi ở cả 3 đường đã có: lệnh đêm hết hạn HĐNT, HĐNT mới thay (`onActivated`), từ chối gia hạn từ Hết hiệu lực.
  - Đơn chưa duyệt (3/13/2/14) khi HĐNT rời 6: giữ trạng thái, bị chặn ở `submit` / `approve` (Task 20) — không tự đổi (như PLBS).
  - Gia hạn duyệt: ĐHNT 6/19 ⇒ `execution_end_date` = `until_date` mới; ĐHNT 20 **không** sống lại (spec §8.3).
  - `markInProgress` 6 ⇒ 19 khi có YCXH (như HĐ bán); `close` / `liquidate` ĐHNT theo luật HĐ bán (sau Task 17 không còn rơi nhánh phụ lục);
    `liquidate` HĐNT: chặn khi còn ĐHNT chưa kết thúc (điền TODO).

- [ ] **Step 1: Test** — `test_hdnt_expiry_expires_only_unexported_orders` (3 đơn: không YCXH ⇒ 20; YCXH đã gửi ⇒ giữ; mượn bán ⇒ giữ; YCXH Đang tạo ⇒ 20);
  `test_replaced_hdnt_expires_its_orders`; `test_reject_extend_from_expired_expires_orders`; `test_extend_approve_updates_order_execution_end`;
  `test_expired_order_not_revived_on_extend`; `test_pending_order_blocked_after_hdnt_expired`; `test_exported_order_still_requests_export_after_hdnt_expired`;
  `test_mark_in_progress_on_first_export_request`; `test_liquidate_hdnt_blocked_by_open_orders`; `test_single_query_expire` (đếm query cố định với 50 đơn).
- [ ] **Step 2:** Chạy ⇒ FAIL. **Step 3:** Cài. **Step 4:** Chạy ⇒ PASS + `PrincipleContractExtendTest`, `PrincipleContractActivationTest`, `PrincipleAnnexLifecycleTest` xanh.

### Task 22: ĐHNT — yêu cầu xuất hàng 21/22 + KM (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ProductExportRequestPickerService.php` (`hrmContracts` ~168-230)
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ProductExportRequestController.php` (rule `emplement_contract_id` ~1860, `contractMissingBaseOnSubmit` ~1654, nhánh 496/596)
- Modify: `hrm-api/Modules/Assign/Services/ContractExportProgressService.php`, `Modules/Sale/Services/ContractDeliveredQtyService.php` (nếu bảng kiểm Task 17 đánh "đổi")
- Modify: `hrm-api/Modules/Assign/Services/ContractPromotionService.php` (KM lập trực tiếp trên đơn, không từ báo giá)
- Test: `Modules/Assign/Tests/Feature/PrincipleOrderExportTest.php`

**Interfaces:**
- Consumes: Task 17, 20, 21.
- Produces:
  - Picker YCXH loại 21 (hàng cha) + 20 (hàng con) nhận `c.type = 6` (status ∈ EXPORTABLE, có `effective_date`); điều kiện `execution_deadline_days > 0`
    **không** áp cho type 6 (ĐHNT dùng `execution_end_date` = hạn HĐNT). Rule `emplement_contract_id` = `SALE_TYPES ∪ {6}`. SL còn lại theo `contractRemainingByLine`.
  - Loại 22 (KM): `createFromContractPromotion` chạy được với ĐHNT (đã không lọc type — khoá bằng test).
  - Giá trên YCXH = `allocated_price` của dòng đơn. Giá niêm yết đổi sau khi đơn duyệt (câu hỏi 2): khuyến nghị **không** chặn.
  - KM ĐHNT: chọn CTKM trực tiếp trên form đơn theo khuôn Phase 38 (`ContractPromotionService::sync`, `submitErrors`), cơ sở SL = `qty_needed`, giá = `allocated_price`.
  - HĐNT / PLBS HĐNT vẫn **không** vào picker (giữ ca NoLeak cũ).

- [ ] **Step 1: Test** — `test_picker_lists_effective_dhnt`; `test_picker_hides_draft_and_expired_dhnt`; `test_create_export_request_type21_from_dhnt` (giá = `allocated_price`);
  `test_export_request_type22_promotion_from_dhnt`; `test_dhnt_not_missing_execution_base` (không 409); `test_remaining_qty_after_partial_export`;
  `test_hdnt_still_not_in_picker`; `test_promotion_sync_on_dhnt_uses_allocated_price`.
- [ ] **Step 2:** Chạy ⇒ FAIL. **Step 3:** Cài. **Step 4:** Chạy ⇒ PASS + `--filter 'ProductExportRequest|ContractPromotion'` không ca cũ nào đổi.

### Task 23: ĐHNT — danh sách, chi tiết, chờ duyệt (BE)

**Files:**
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ContractController.php` (`index`/`export`/`filterOptions`/`pendingApprovalBaseQuery` khi `?type=6`)
- Modify: `hrm-api/Modules/Assign/Services/ContractViewScope.php` (tập loại theo `viewTypes`)
- Modify: `hrm-api/Modules/Assign/Transformers/ContractResource.php`, `DetailContractResource.php` (cờ hành động type 6; HĐNT trả `orders_count` + link danh sách đơn)
- Test: `Modules/Assign/Tests/Feature/PrincipleOrderViewTest.php`

**Interfaces:**
- Produces: `GET /assign/contracts?type=6` — chỉ type 6, bộ lọc thêm `parent_contract_id` (đơn của 1 HĐNT), khách, trạng thái, người lập, ngày; quyền xem
  **dùng chung quyền xem HĐNT** (= "Xem hợp đồng dự án TKT", phạm vi 4 cấp; ẩn giá theo "Xem hợp đồng ẩn giá"); Đang tạo chỉ người lập thấy.
  `GET /assign/contracts/pending-approval?type=6` — đơn status 2/14 mà người gọi duyệt được (gồm đơn tự duyệt của chính mình). Cờ trên dòng /
  chi tiết: `is_can_edit`, `is_can_delete`, `is_can_submit`, `is_can_approve`, `is_can_reject`, `is_can_cancel_approve`, `is_can_create_export_request`,
  `is_can_print` — cùng 1 nguồn cho danh sách và chi tiết.

- [ ] **Step 1: Test** — `test_list_type6_only_orders`; `test_filter_by_hdnt`; `test_view_scope_levels_and_hidden_price`; `test_draft_visible_only_creator`;
  `test_pending_includes_self_approve_order_for_creator`; `test_pending_tp_dept_scope`; `test_action_flags_same_on_list_and_detail`;
  `test_show_without_type6_param_404`.
- [ ] **Step 2:** Chạy ⇒ FAIL. **Step 3:** Cài. **Step 4:** Chạy ⇒ PASS.

### Task 24: ĐHNT — FE + e2e

**Files:**
- Create: `HRM/.plans/gop-db/hop-dong-nguyen-tac/mockup-dhnt.html` (copy khuôn `mockup-hdnt.html`, đo style V2 thật) — **user chốt mockup trước Step 2**
- Create: `hrm-client/pages/assign/principle-orders/index.vue`, `create.vue`, `_id/index.vue`, `_id/edit.vue`, `_id/support-accounting.vue`, `pending-approval/index.vue` (vỏ mỏng, `contractType = 6`)
- Modify: `hrm-client/pages/assign/contracts/_id/edit.vue` (chế độ ĐHNT: chọn HĐNT, bảng hàng chỉ nhập SL, tab theo mockup), `_id/index.vue` (nút "Tạo đơn hàng" trên HĐNT; chi tiết đơn có link HĐNT, ẩn Gia hạn / PLBS), `components/ContractAnnexTab.vue` nếu cần
- Modify: `hrm-client/components/subsystem-menu/sale-hub.js` (:75, :385 thay placeholder bằng link thật), menu ⋮ danh sách HĐNT ("Tạo đơn hàng")
- Modify: `hrm-api/database/seeders/HideErpMenusMenuSettingSeeder.php` — **không đụng**; khoá menu mới vẫn ẩn ở Cài đặt phân hệ tới go-live (kiểm khoá khớp)
- Test: `HRM/e2e/tests/assign/principle-orders.spec.ts`

**Interfaces:** Consumes Task 19–23.

- [ ] **Step 1:** Mockup: danh sách ĐHNT (lọc HĐNT / khách / trạng thái / ngày; cột Mã, HĐNT, Khách, Tổng, Người lập, Ngày, Trạng thái); form lập (ô HĐNT chỉ đọc
  khi vào từ HĐNT; bảng hàng từ sổ giá: Mã · Tên · ĐVT · Giá niêm yết · Giá bán (HĐNT) · VAT · SL nhập · Thành tiền, dòng 0 mờ; tab KM · Giao hàng
  (địa chỉ, lắp đặt, **kế hoạch giao hàng**) · **Tiến độ thanh toán** · Dịch vụ đi kèm · Điều khoản "Theo HĐNT" chỉ đọc · Mẫu in · Đính kèm); nút "Lưu nháp" / "Lưu và gửi duyệt";
  chi tiết + màn Duyệt (HTHT) với nút Duyệt / Không duyệt; chi tiết HĐNT có tab / khối "Đơn hàng".
- [ ] **Step 2:** Cài FE theo mockup đã chốt; `grep -rn '<input \|<textarea\|<select \|<button ' ` trên file sửa phải rỗng; `unsavedChangesMixin` ở form.
- [ ] **Step 3: e2e** (namdangit, có + không quyền; phòng cờ 0 và cờ 1 — đặt cờ bằng API Quy chế, trả lại cuối spec) — `lap DHNT tu HDNT chi nhap SL`,
  `gia lay theo HDNT va PLBS`, `gui duyet toan SL 0 bao loi`, `phong tu duyet: nguoi lap Duyet o man HTHT -> Co hieu luc`, `phong TP duyet: nguoi lap khong thay nut Duyet`,
  `sua mau in -> cho Phap che`, `HTHT lech quy che: an Duyet, Chuyen duyet BGD -> BGD Duyet -> Co hieu luc` (đổi 06/12 theo chốt (c) theo ERP; mockup E2–E4), `lap YCXH tu DHNT co hieu luc`, `HDNT 21 khong thay nut Tao don hang`,
  `DHNT khong hien o danh sach HD ban`.
- [ ] **Step 4:** Đo DOM (khoảng cách nút 12px, số cột, badge màu BE) bằng Playwright MCP trên cổng tạm của nhánh.
- [ ] **Step 5:** Chạy toàn bộ `principle-orders`, `principle-contracts`, `principle-contract-annexes`, `quotation-principle`, `contract-annexes-*` — đọc dòng tổng kết (serial).

### Chốt mockup ĐHNT (05/12, file `mockup-dhnt.html`)
1. Điều kiện thanh toán "Kể từ ngày ký" ⇒ **tính từ ngày đơn có hiệu lực** (ngày duyệt xong); chữ "Kể từ ngày đơn có hiệu lực".
2. HTHT ĐHNT **khớp ERP** (đã đọc ERP `PrincipleOrderService.php:104-131, 181-278` + `FirmSupportAccountingService.php:200-299`): Giá công bố =
   Σ SL × **giá HĐNT** (`allocated_price`), Giảm giá = 0, định mức chiết khấu tính trên `allocated_price` × `sale_max_percent`; không hiện chênh
   với giá niêm yết (đã xét lúc duyệt HĐNT/PLBS).
3. Chữ nút **giữ như HĐ bán HRM**: "Gửi duyệt", "Từ chối", "Yêu cầu xuất hàng" (thay chữ "Lưu và gửi duyệt" / "Không duyệt" / "Lập yêu cầu xuất hàng" trong Task 24).
4. Điểm UI mockup tự chốt: cột SL ngay sau ĐVT; bỏ tab Thực hiện; điều khoản TT theo HĐNT chỉ đọc nằm trên bảng tiến độ TT cùng tab.
→ **Mockup chờ user DUYỆT** (đã trả lời 3 câu; chưa nói duyệt mockup). Task 24 FE chỉ code khi user duyệt mockup + cho phép riêng.

### Chốt thêm khi code (05/12)
- TP (có quyền + quản lý phòng) tự lập ĐHNT ở phòng cờ 1 ⇒ **vẫn tự duyệt được đơn của mình, giữ như HĐ bán** (user chốt "giữ").

### Checkpoint Đợt 3 — 2026-12-05
Vừa hoàn thành: Task 17–23 BE (+ contract-link.js, regulation-config/data.js) — api 1c2f2a37d..8c44bba36 (11 commit), client 4290e1939..5ecdcc6d8 (2 commit), chưa push.
  Review từng task sạch; review cuối toàn nhánh "Ready with fixes" ⇒ đã sửa I2 (lộ sổ giá), I3 (hộp chờ duyệt xét HĐNT còn hiệu lực, ContractDefinition v6),
  I4 (đệm currentEmployeeId), M4, M7; bảng kiểm mục F cập nhật. Sửa thêm lỗ hổng HTHT lệch quy chế ở bước TP/Pháp chế (bản rà bảo mật) + giá in ĐHNT.
  Ledger: wt-hop-dong-nguyen-tac/hrm-api/.superpowers/sdd/plan/progress.md.
Đang làm dở: không.
Bước tiếp theo: user trả lời câu kiểm giá lúc gửi/duyệt (I1); duyệt mockup-dhnt.html + cho phép code Task 24 FE.
Blocked: các câu chờ user — (a) chạy approval-inbox:backfill contract + verify trên rehearsal (định nghĩa v4⇒6; đổi trạng thái HĐNT không tự sync dòng ĐHNT con);
  (b) dueConfig "hàng quá hạn" áp cho người lập tự duyệt?; (c) đổi tỷ lệ/14.1 HTHT trên ĐHNT đang chặn; (d) cờ hạch toán / Xem HTHT ĐHNT trước Đợt 5;
  (e) nhắc KHGH / tiến độ TT / sắp hết hạn cho ĐHNT chưa task nào nhận. Đã chạy nhầm tests/Feature/Rbac trên rehearsal (rủi ro thấp theo đọc code, chưa so dữ liệu).
  Để Đợt 5: test hạch toán PXH từ YCXH ĐHNT + báo cáo theo bút toán (M5); xoá đơn để mồ côi implements/KHGH (M3, như HĐ bán).

### User chốt sau Checkpoint Đợt 3 (06/12)
- **I1 kiểm lại giá**: (1) kiểm lại giá niêm yết cả lúc gửi duyệt và lúc duyệt (thêm so với ERP — ERP chỉ kiểm lúc lưu).
- **(a) backfill Trung tâm phê duyệt**: cho chạy `approval-inbox:backfill contract` + `verify` trên rehearsal (chạy sau đợt sửa BE dưới đây vì định nghĩa còn đổi).
- **(b) "hàng quá hạn"**: CÓ áp cho người lập tự duyệt ĐHNT (phòng cờ 0), như TP.
- **(c) đổi tỷ lệ HTHT / 14.1 trên ĐHNT**: **theo ERP**. ERP (FirmContractController::approve 610–700, FirmContract::canApprove/canTranferApprove 1120–1188,
  accounting/formJs.blade.php 39–100): người duyệt ĐHNT (TP hoặc người lập tự duyệt) được sửa HTHT; lệch quy chế mà không phải BGĐ
  (`sale.ban_giam_doc_chung_tu.approve`) thì phải "Chuyển duyệt" cho người khác (approver_id), người được chuyển Duyệt ⇒ Có hiệu lực.
  ⇒ HRM: mở bước BGĐ (15) cho ĐHNT y như HĐ bán (Chuyển duyệt BGĐ ở bước cuối trước BGĐ, BGĐ duyệt được lệch quy chế), BGĐ duyệt xong ⇒ 6 (không qua 16/17).
- **(d) cờ hạch toán / Xem HTHT ĐHNT trước Đợt 5**: không cần ẩn.
- **Mockup `mockup-dhnt.html`**: DUYỆT (06/12). Thêm nút "Chuyển duyệt BGĐ" + bước BGĐ cho ĐHNT theo câu (c) — vẽ bổ sung.
- Còn: (e) nhắc KHGH / tiến độ TT / sắp hết hạn cho ĐHNT chưa task nào nhận.
- **Đã code 06/12** (api 8c44bba36..b94085c5e, 5 commit, chưa push): A kiểm lại giá gửi/duyệt/chuyển BGĐ (6dd9bdbb4); B dueConfig người tự duyệt —
  middleware `manager` cũ chỉ xét phòng người bấm quản lý nên người tự duyệt lọt, nay xét NV phòng của đơn + người lập theo công ty đơn (5959d4092);
  C bước BGĐ ĐHNT 15 → 6, chỉ ĐK "HTHT lệch quy chế" (af848e87d, 4f7ec9386); fix review I1 quyền BGĐ chỉ miễn ở đúng công ty của HĐ (`holdsBgdPermissionFor`,
  áp mọi type; HĐ bán dữ liệu nhất quán không đổi) + ContractDefinition v8 (b94085c5e). Review + re-review sạch.
  Backfill `approval-inbox:backfill contract` + `verify` trên rehearsal 06/12: 1 phiếu chờ, 426 cặp, chênh lệch 0.
  Chờ user xác nhận ruling: B xét cả NV cùng phòng của đơn (như TP); C chỉ ĐK HTHT lệch (không giá trị/công nợ); câu lỗi giá có mã hàng đầu câu.
- Mockup thêm khung E2–E4 (bước BGĐ) + lọc "Chờ BGĐ duyệt" ở A/G (06/12).

### Task 24 xong (06/12)
- FE client 5ecdcc6d8..dfdeb951f (6 commit) + sửa BE sau review api b94085c5e..eababb848 (3 commit), chưa push. Review sạch.
- e2e principle-orders 12 passed; hồi quy 9 file 88 passed, 0 failed, 0 did not run.
- M4: user chốt 06/12 bắt buộc chọn Lắp đặt khi Gửi duyệt (Lưu nháp để trống được) — XONG api 7bd15532b · client c652a85cc, e2e principle-orders 13 passed.
- Review cuối lần 2 (06/12): sửa giá đơn lệch sổ HĐNT sau PLBS (user chốt chặn + báo "mở Sửa đơn để cập nhật giá"), test HĐ bán quyền BGĐ, docblock — api 88b70a58b..da7e4827b, e2e 14 passed. Toast màn Chi tiết + câu riêng ở bước duyệt đã sửa (api a9742e2ce · client 535bdf838). Deploy: chạy lại approval-inbox:backfill contract.
- Minor để sau: Mi1 docblock ProductExportRequestController:426 bị tách; Mi2 cờ phòng truy vấn 2 lần/dòng; Mi3 nhãn bước đã duyệt theo cờ phòng hiện tại; Mi4 chữ "Chờ duyệt" viết cứng 2 file FE.

### Tồn sau merge gop_db (07/12)
- T1 (XONG 07/12, client 1274ae2a5): mục chỉ để chặn URL (`sale.js::ROUTE_ONLY_ITEMS`) vẫn hiện ở sidebar vì `hub.js::isScreenVisible` bỏ qua `isShow: false` — có sẵn trên gop_db ("Danh sách HĐ chờ duyệt"), nhánh thêm "HĐNT chờ duyệt".
- T2 (XONG 07/12, api 33d66069e · client c6b416cd1): ĐHNT đổi SL chưa lưu ⇒ xem trước biến thanh toán trên mẫu in tính theo tổng đã lưu (`ContractPrintService::buildPaymentRows`), đúng lại sau Lưu nháp.
- NGOÀI phạm vi HĐNT (code gop_db, rà bảo mật tự động 07/12 báo, CHƯA kiểm xong tới service / request): `BusinessTripAssignController::storeApprove` :153 và `finishExtendApprove` :516 chỉ kiểm người duyệt khi phiếu đang chờ duyệt ⇒ phiếu ở trạng thái khác có thể bị đổi bởi người không có quyền; `CheckConversationAccess` theo `messageId` không xét tin đã ẩn / đã xoá lịch sử (`showPoll`).
- NGOÀI phạm vi HĐNT (code chat trên gop_db, 97e6b1b4f): rà tự động báo chèn mã HTML qua tên nhóm / tên nhắc hẹn ở `pages/assign/messages/join/_token.vue` (:106 + thông báo "Đã tham gia nhóm"), `components/chat/ChatPane.vue` :1869, :1904, `pages/assign/workspaces/_id/index.vue` :17 — chưa thử trên trình duyệt.
- e2e chập chờn: principle-contracts "gia han -> cho duyet -> tu choi" (gõ trước khi popup mở xong); contract-annexes-supplement S11 (toast tự tắt).

### Câu hỏi mở Đợt 3 (cần user trả lời trước khi code — số trong ngoặc là khuyến nghị)
1. **Giá niêm yết đổi sau khi HĐNT/PLBS duyệt** — lập ĐHNT có bị chặn? ERP chặn (`validateDifferenceListPrice`: dòng có SL mà giá niêm yết lúc lập HĐNT ≠ giá
   hiện hành ⇒ không lập được, phải lập PLBS mới). (Khuyến nghị: chặn như ERP, báo theo từng dòng + gợi ý lập PLBS — đúng luật "an toàn nhất" về giá.)
   → **User chốt 05/12: (1) chặn như ERP**, báo theo dòng + gợi ý lập PLBS.
2. **Lập YCXH khi giá niêm yết đổi sau khi ĐHNT đã duyệt** — ERP chặn xuất (`checkDiffPrice`) ⇒ đơn đã duyệt có thể kẹt không xuất được. (Khuyến nghị: không chặn —
   giá đơn đã chốt lúc duyệt; câu 1 đã chặn ở đầu vào.)
   → **User chốt 05/12: (1) không chặn.**
3. **TP duyệt ĐHNT (phòng cờ 1)** cần quyền "Duyệt hợp đồng nguyên tắc" + quản lý phòng, hay chỉ cần quản lý phòng như ERP? (Khuyến nghị: quyền + quản lý phòng —
   đúng luật HRM kiểm quyền ở BE, và code đã nối sẵn.)
   → **User chốt 05/12: (1) quyền "Duyệt hợp đồng nguyên tắc" + quản lý phòng của đơn.**
4. **Tự duyệt (cờ 0)**: người lập bấm "Lưu và gửi duyệt" rồi bấm Duyệt ở màn HTHT (như ERP, 2 bước, xem được HTHT trước khi duyệt) — hay 1 nút "Lưu và duyệt"
   đi thẳng Có hiệu lực? (Khuyến nghị: 2 bước như ERP.)
   → **User chốt 05/12: (1) 2 bước như ERP** (Lưu và gửi duyệt → xem HTHT → Duyệt).
5. **Nội dung đơn**: ERP có KM, dịch vụ đi kèm (chép HĐNT), chi phí vận chuyển, chi phí thị trường; không tiến độ thanh toán, không kế hoạch giao hàng.
   (Khuyến nghị: KM + Giao hàng (địa chỉ, lắp đặt) + Dịch vụ đi kèm chép HĐNT; **không** tiến độ thanh toán / kế hoạch giao hàng; chi phí vận chuyển / thị trường
   theo đúng cách HĐ bán HRM đang làm ở HTHT — user chốt cuối ở mockup.)
   → **User chốt 05/12: (1)+(2)+(3)** — KM + Giao hàng + Dịch vụ đi kèm chép HĐNT **và thêm** tiến độ thanh toán + kế hoạch giao hàng (khác ERP),
   dùng lại khối / bộ kiểm của HĐ bán type 1. Đã sửa Task 19, 20, 24 theo chốt này.
6. **VAT dòng**: ERP lấy VAT **hiện hành** của sản phẩm. (Khuyến nghị: VAT trên dòng HĐNT/PLBS đã duyệt — nhất quán với giá chốt; đổi VAT thì lập PLBS.)
   → **User chốt 05/12: (1) VAT theo dòng HĐNT/PLBS đã duyệt** (`linesFor` đã trả `vat_percent`, dòng 59; FE không sửa được).
7. **Hủy duyệt ĐHNT**: ERP cho người duyệt hủy khi đơn chưa có hạch toán / YCXH / mượn bán / thu tiền… (Khuyến nghị: cho, cùng điều kiện, về "Không duyệt" để
   sửa — như Hủy duyệt HĐ bán HRM.)
   → **User chốt 05/12: (1) cho hủy duyệt** — người có quyền duyệt bước đó; chặn khi đã có YCXH / mượn bán / PLG / thu tiền; về "Không duyệt".
8. **Thưởng NVKD trên ĐHNT**: ERP **có** (HĐNT thì không). (Khuyến nghị: có, như ERP.)
   → **User chốt 05/12: (1) có thưởng NVKD trên ĐHNT**, cùng cách tính HĐ bán HRM.
9. **Nhánh + commit**: (Khuyến nghị: tiếp `gop_db-hop-dong-nguyen-tac`, agent commit từng task, không push / merge — như Đợt 2.)
   → **User chốt 05/12: (1) tiếp nhánh `gop_db-hop-dong-nguyen-tac`**, agent commit từng task, không push / merge.

### Lỗi ERP mới phát hiện ở luồng ĐHNT (05/12, không chép sang HRM)
Duyệt được đơn Đang tạo / Không duyệt khi phòng cờ 0 (`FCC:619` chỉ kiểm `canTranferApprove`) · lộ xem mọi ĐHNT chưa có người duyệt cho người phòng cờ 0
(`FC:935, 1212`) · `cancelApprove` không kiểm quyền (`FCC:1026`) · sửa đơn đổi được HĐNT, bỏ kiểm phạm vi / giá (`POC:273-297`) · sửa không lưu phòng/NV thực hiện ·
tên người liên hệ lưu sai · `has_invoice` luôn 1 · gửi "cần duyệt" cho TP cả khi tự duyệt · route lập đơn thiếu chặn hàng quá hạn (`checkDueConfigs`).

---

## ĐỢT 4 — Phụ lục giảm đơn hàng nguyên tắc (PLG ĐHNT, type 7) (chi tiết, viết 07/12)

**Goal:** Người lập ĐHNT bớt được phần chưa giao của đơn (SL hàng, quà KM, dịch vụ / chi phí, vận chuyển) bằng phụ lục giảm, duyệt xong đơn giảm đúng SL và giá trị.

**Cách làm:** dùng lại PLG của HĐ bán (Phase 40): cùng bảng `hrm_contracts` + `hrm_contract_annex_decreases`, cùng service, cùng màn; chỉ rẽ ở giá
(giá HĐNT), người duyệt, đích duyệt và nơi xem. **Không migration, không quyền mới, không route mới.**

**Nguồn đã đọc (07/12):** HRM nhánh `gop_db-hop-dong-nguyen-tac` (api 33d66069e · client c6b416cd1, trùng code `gop_db` đang chạy prod); ERP `origin/gop_db`
45f69aad26: `FirmContractAnnexesController`, `FirmContractAnnexService`, `FirmContract::canApprove/canAdditionAnnex/canCancelApprove`,
`FirmContractDatatable:193-196`, `FirmContractAnnexDatatable`, `views/sale/firm/annexes/principle/*`. Prod ERP có 85 PLG ĐHNT (2025: 26 · 2026: 59) trên khoảng 6.400 đơn.

### ERP đang làm gì
- Lập: người lập đơn, đơn **Có hiệu lực** (`canAdditionAnnex`). ĐHNT chỉ có "Lập phụ lục giảm", không có phụ lục bổ sung.
- Form: hàng (SL giảm), dịch vụ đi kèm (bỏ cả khoản), vận chuyển, mẫu in (bắt buộc), diễn giải; các bên chỉ đọc theo đơn. Hàng nằm trong CTKM ⇒ hỏi xác nhận lúc gửi.
- Duyệt: **1 bước, người quản lý phòng**. Cờ tự duyệt của phòng chỉ áp cho đơn (type 8), KHÔNG áp cho PLG (type 10). Duyệt xong **Có hiệu lực ngay**, không KH ký, không HTHT.
- Danh sách phụ lục ERP không có nút Hủy duyệt.

### Lỗi ERP phát hiện (không chép sang HRM)
1. Lúc duyệt chỉ so SL giảm với SL còn trên đơn, không trừ phần đã xuất / đang chờ xuất (`validateProductsAndCosts`) ⇒ giảm được cả hàng đã giao. HRM kiểm đủ ở 3 lần (lưu, gửi, hiệu lực).
2. Kiểm không đạt thì `return` giữa transaction, không rollback (`approve`).
3. `store` không kiểm người lập / trạng thái đơn; lỗi thì `dd($e)`.
4. Tổng tiền lấy theo số FE gửi. HRM tính ở BE.
5. Sửa phụ lục bỏ hết hàng thì dòng hàng cũ không bị xoá (`syncProducts` chỉ chạy khi còn dòng).
6. Hai phụ lục cùng mở không giữ chỗ lẫn nhau. HRM đã có `heldByOpenAnnexes`.

### Chốt kỹ thuật của plan (sai thì sửa 1 chỗ)
- `type = 7`, `parent_contract_id = root_contract_id = id ĐHNT`; mã `<mã đơn>_PLG<n>` (`nextAnnexCode`).
- `Contract::isPlg()` mở rộng = type ∈ {3, 7} (mọi chỗ gọi hiện có đều cần đúng nghĩa "phụ lục giảm"); thêm `isPlgDhnt()` = 7. Chỗ dùng hằng `TYPE_PLG` sửa từng chỗ theo bảng Task 25.
- Loại phụ lục do BE suy từ chứng từ cha (`Contract::decreaseTypeFor($parent)`: ĐHNT ⇒ 7, còn lại ⇒ 3). API giữ nguyên: `GET contracts/{id}/annex-decrease-form`, `POST contracts/{id}/annexes/decrease`,
  `contract-annexes/decrease/{id}`, `DELETE contract-annexes/{id}` và các route duyệt `contracts/{id}/*`.
- **Đơn giá giảm = giá HĐNT của dòng đơn** (`$parent->lineUnitPrice($line)` = `allocated_price`). Code PLG hiện dùng `quoted_price` (giá niêm yết) ⇒ để nguyên là sai tiền.
- Cha hợp lệ: ĐHNT Có hiệu lực (6) hoặc Đang thực hiện (19), như PLG HĐ bán. **Không** đòi HĐNT còn hiệu lực: đơn xuất dở của HĐNT hết hạn vẫn cần giảm phần không giao nữa (ERP cũng không kiểm).
- Không kiểm lại giá niêm yết (chỉ giảm SL theo giá đã chốt của đơn).
- Mẫu in: dùng mẫu phụ lục giảm đang có (`PLHDB` khách cá nhân, `PLHDBTC` khách tổ chức, prod có đủ id 79, 80), người lập đổi được.
- Nơi xem: tab "Phụ lục" ở chi tiết ĐHNT + "ĐHNT chờ duyệt" + Trung tâm phê duyệt. Không lọt danh sách "Phụ lục hợp đồng" của HĐ bán. Không có màn danh sách riêng (như PLBS HĐNT Đợt 2).
- ĐHNT có thêm "Giá trị sau phụ lục"; tiến độ thanh toán tính phải thu theo giá trị sau giảm (như HĐ bán).
- Không tự tính lại CTKM khi giảm hàng mua; chỉ cảnh báo lúc gửi như ERP. Quà giảm bằng dòng quà của phụ lục.
- Thu tiền / công nợ / quyết toán theo ĐHNT vẫn là Đợt 5; Đợt 5 phải đọc giá trị ĐHNT **sau PLG**.

### Câu hỏi Đợt 4 — USER CHỐT ĐỦ 07/12: 1-1-1 (Trưởng phòng luôn duyệt · có hiệu lực ngay, không KH ký · không hủy duyệt khi đã hiệu lực)
1. **Ai duyệt phụ lục giảm khi phòng cho người lập tự duyệt đơn (138/148 phòng trên prod)?** (1) Luôn là Trưởng phòng, như ERP — khuyến nghị. (2) Theo cờ của phòng như đơn: phòng tự duyệt thì người lập tự duyệt luôn phụ lục.
2. **Duyệt xong có chờ khách ký không?** (1) Có hiệu lực ngay, như ERP và như ĐHNT — khuyến nghị. (2) Chờ khách ký rồi mới hiệu lực, như PLG của HĐ bán.
3. **Phụ lục giảm đã có hiệu lực thì có hủy duyệt được không?** (1) Không, như ERP và PLG HĐ bán — khuyến nghị. (2) Có: người duyệt bước cuối hủy, hệ thống cộng trả SL.

Các task dưới đã viết đúng theo phương án chốt.

### Global Constraints (Đợt 4)
- Nhánh: làm tiếp `gop_db-hop-dong-nguyen-tac` hay tách nhánh mới từ `gop_db` — **hỏi user khi xin phép code**. Nhánh đã merge và đang chạy prod.
- Mọi bước code / commit / push / deploy phải hỏi riêng. Đợt này không migration; phát sinh ⇒ dừng hỏi.
- **Không đổi hành vi type 1–6** (đã chạy prod): tiền, luồng duyệt, KH ký của PLG type 3 giữ nguyên từng số. Chạy lại `ContractAnnex*Test`, `Principle*Test`, `ContractDefinitionTest` từng file.
- Quyền bước Trưởng phòng: "Duyệt hợp đồng nguyên tắc" + quản lý phòng của đơn. Kiểm ở BE, super admin không bypass.
- FE dùng `V2Base*`, nút không dùng được thì ẩn, mockup user duyệt trước khi code FE, đo DOM bằng Playwright.
- PHPUnit chạy DB rehearsal với `DatabaseTransactions`, từng file; không chạy `tests/Feature/Rbac`.

### Review Focus (Đợt 4)
1. Dòng có giá HĐNT khác giá niêm yết ⇒ tiền giảm theo giá HĐNT; giảm hết SL thì tiền dòng giảm = tiền dòng trên đơn. Test Task 26.
2. Hàng đã xuất / đang nằm trên YCXH trong lúc phụ lục chờ duyệt ⇒ Duyệt bị chặn 422, phụ lục và đơn giữ nguyên. Test Task 27.
3. Người lập ở phòng tự duyệt đơn không tự duyệt được phụ lục (câu 1); người giữ quyền duyệt HĐ bán nhưng không có "Duyệt hợp đồng nguyên tắc" cũng không. Test Task 27.
4. HĐNT hết hạn kéo đơn về Hết hiệu lực khi đơn đang có phụ lục chờ duyệt ⇒ phụ lục không thành hiệu lực. Test Task 28.
5. PLG ĐHNT lọt sang danh sách phụ lục HĐ bán, ô chọn hợp đồng ở YCXH (mã cũng bắt đầu `DHNT_`), hoặc người ngoài phạm vi xem được ⇒ phải không. Test Task 25 + 28.

### Task 25: Nền loại 7 + giá trị sau phụ lục (BE)

**Files:**
- Modify: `Modules/Assign/Entities/Contract/Contract.php`, `Modules/Assign/Services/ContractAnnexValueService.php`, `ContractAnnexDecreaseLimitService.php:174`, `app/Http/Middleware/CheckContractNotPlg.php:22`
- Modify: `bang-kiem-noi-doc-hrm-contracts.md` (mục G "type 7": mọi chỗ `TYPE_PLG`, `isPlg()`, `onlyAnnexes()`, `annexTypesOfRoot`, `isAnnex()`)
- Test: `PrincipleContractModelTest.php`, `PrincipleNoLeakTest.php`, `ContractAnnexValueServiceTest.php`

**Interfaces — Produces:**
- `isPlg(): bool` = {3, 7}; `isPlgDhnt(): bool`; `static decreaseTypeFor(Contract $parent): int`; `annexTypesOfRoot(ĐHNT)` ⇒ `[7]`; `principleRoot()` type 7 ⇒ HĐNT của đơn gốc.
- `nextAnnexCode($dhnt, 7)` ⇒ `<mã đơn>_PLG<n>` (không cấp lại số đã xoá).
- `value_after_annexes` của ĐHNT = tổng đơn − Σ PLG type 7 Có hiệu lực, ở cả accessor lẫn `scopeWithValueAfterAnnexes`; HĐNT / PLBS HĐNT vẫn null.
- `onlyAnnexes()` và `SALE_TYPES` GIỮ {2, 3} / {1, 2, 3}. `ContractAnnexValueService::compute()` đổi từ `onlyAnnexes()` sang `annexTypesOfRoot($root)`.

- [ ] **Step 1 — test đỏ:** `test_plg_dhnt_type_helpers`; `test_next_code_plg_dhnt_skips_deleted`; `test_dhnt_value_after_effective_plg` (đơn 10,000,000, PLG hiệu lực 3,000,000, PLG chờ duyệt 1,000,000 ⇒ 7,000,000, accessor = scope);
  `test_sale_contract_value_unchanged`; `test_plg_dhnt_not_in_sale_annex_list_and_export_picker`; `test_contract_put_delete_rejects_plg_dhnt` (404).
- [ ] **Step 2:** chạy từng file, đúng các ca mới đỏ.
- [ ] **Step 3:** cài theo Interfaces; `heldByOpenAnnexes` lọc theo `decreaseTypeFor($parent)`; rà hết bảng kiểm mục G, mỗi chỗ ghi "đổi / giữ + lý do". Riêng `ContractAnnexController:152`, `ContractController:248` (số âm khi xuất file) và `RevenueStandardContract`, `MonitorContractImplement` (chỉ đọc HĐ gốc type 1, giữ).
- [ ] **Step 4:** test xanh + `ContractAnnexModelTest`, `ContractAnnexNoLeakTest`, `ContractAnnexReportsTest` không đổi. Commit.

### Task 26: PLG ĐHNT — lập / sửa / xoá (BE)

**Files:**
- Modify: `Modules/Assign/Services/ContractAnnexService.php` (`assertParentState`, `defaultTemplateId`, `templateFields`, `decreaseFormData`, `parentInfo`, `createDecrease`, `updateDecrease`, `productMoney`, `productSnapshot`),
  `Http/Controllers/Api/V1/ContractAnnexController.php` (`decreaseForm`, `storeDecrease`, `destroy`, `findPlg`), `Services/ContractPrintService.php:430`
- Test: Create `Modules/Assign/Tests/Feature/PrincipleOrderAnnexTest.php`

**Interfaces — Produces:** snapshot dòng hàng và `products[]` của form có thêm `unit_price` (giá thật dùng tính tiền); `productMoney(Contract $parent, ContractProductPrice $p, float $qty)`; `parentInfo` trả `root_type` (1 | 6) và `root_value_after_annexes` cho ĐHNT. Bản in đọc `unit_price ?? quoted_price`.
Form (mockup C1, E) trả thêm cho cha là ĐHNT: `products[].pending_qty` và `gifts[].pending_qty` (SL đang chờ xuất: hàng = SL trên YCXH chưa huỷ của `contractRemainingByLine` trừ `exported_qty` thực xuất; quà = `exporting_qty` của `giftRows`), `products[].in_promotion` (hàng mua thuộc CTKM của đơn, đọc `hrm_contract_promotions.products`). Cha HĐ bán: được trả thêm khoá, không đổi khoá cũ.

- [ ] **Step 1 — test đỏ:**
  - `test_create_uses_hdnt_price`: niêm yết 1,200,000, giá HĐNT 1,000,000, VAT 8%, giảm 3 ⇒ trước VAT 3,000,000 · VAT 240,000 · sau VAT 3,240,000; type 7; `root_contract_id` = id đơn.
  - `test_decrease_full_line_equals_order_line`; `test_client_price_ignored`.
  - `test_only_creator_and_active_order` (người khác 403; đơn 3 / 2 / 13 / 20 ⇒ 422; đơn 6, 19 ⇒ được; HĐNT đã hết hạn mà đơn còn 19 ⇒ được).
  - `test_limit_excludes_exported_pending_and_other_open_annex`; `test_gift_service_shipping_decrease`.
  - `test_form_returns_pending_qty_and_in_promotion` (đơn 5, đã xuất 2, YCXH chờ 1 ⇒ pending 1, còn giảm 2).
  - `test_update_replaces_rows`, `test_delete_logs_annex_deleted`; `test_default_template_by_customer_type`; `test_sale_plg_money_unchanged` (type 3 đúng số cũ).
- [ ] **Step 2:** chạy file mới, đỏ đúng chỗ.
- [ ] **Step 3:** cài. `assertParentState($parent, 7)`: cha là ĐHNT và status ∈ `EXPORTABLE_STATUSES`, sai ⇒ 422 "Đơn hàng nguyên tắc chưa có hiệu lực hoặc đã kết thúc, không lập được phụ lục giảm."; `TYPE_PLG` trên ĐHNT vẫn bị từ chối.
- [ ] **Step 4:** xanh + `ContractAnnexDecreaseApiTest`, `ContractAnnexDecreaseLimitTest`, `ContractAnnexPrintTest`. Commit.

### Task 27: PLG ĐHNT — gửi duyệt, duyệt, hiệu lực, thông báo, Trung tâm phê duyệt (BE)

**Files:**
- Modify: `Services/ContractService.php` (`approve`, `composeBgdReasons`, `applyPendingApprovalScope` nếu cần), `Http/Controllers/Api/V1/ContractController.php` (`approve` câu báo, `submit`), `Services/ContractNotificationService.php` (`typeOf`, `prefixOf`),
  `Modules/ApprovalCenter/Definitions/Assign/ContractDefinition.php` (INBOX_TYPES + 7, `truth`, link, tiền tố, version 10)
- Test: `PrincipleOrderAnnexTest.php`, `ContractDefinitionTest.php`

**Luồng:** `3 / 13 →(gửi) 2 →(sửa mẫu in) 14 → 6`; Chuyển duyệt BGĐ là tuỳ chọn ở bước cuối (`15 → 6`), không có điều kiện nào bắt buộc BGĐ. Không 16 / 17 (câu 2). Không ghi HTHT.

**Interfaces — Produces:** `ContractService::approvePlgDhnt(Contract $annex, string $step, ?int $employeeId, ?string $note): Contract` — bước cuối chạy trong 1 transaction: chuyển 6 + `effective_date` = hôm nay → `ContractAnnexService::onActivated()` (khoá đơn, kiểm trạng thái đơn, kiểm giới hạn lần 3, ghi `decreased_qty` / `is_decreased` / `shipping_decreased`, chụp giá trị trước / sau). Thông báo `principle_order_annex_*`, tiền tố `[DHNT]`.

- [ ] **Step 1 — test đỏ:**
  - `test_tp_approves_activates_and_decreases_order`: đơn 10, giảm 3 ⇒ `decreased_qty` 3, YCXH còn 7, không qua 16.
  - `test_self_approve_department_creator_cannot_approve` (câu 1): cờ 0, người lập ⇒ 403; người quản lý phòng có "Duyệt hợp đồng nguyên tắc" ⇒ được.
  - `test_sale_approver_without_principle_permission_rejected`; `test_manager_of_other_department_rejected`.
  - `test_edited_template_goes_legal_then_active`; `test_transfer_bgd_optional`; `test_reject_returns_13_and_releases_nothing_on_order`.
  - `test_approve_blocked_when_exported_meanwhile` (422, phụ lục giữ 2, đơn không đổi; lỗi khoá `decreases.{i}.qty` ghi rõ mặt hàng đúng mockup G: "CN-2T-4000 - Cầu nâng 2 trụ, tải trọng 4 tấn: phụ lục giảm 1, hiện còn giảm được 0"; quà / dịch vụ / vận chuyển cũng ghi tên. Chỉ type 7 ở bước duyệt, type 3 giữ câu cũ); `test_two_annexes_cannot_exceed`.
  - `test_cancel_approve_not_allowed_after_active` (câu 3); `test_order_cancel_approve_blocked_by_plg` (đã có chốt, thêm ca dữ liệu thật); `test_submit_requires_print_template`.
  - `test_notification_type_and_url`; ContractDefinition: người duyệt = người quản lý phòng có mã nguyên tắc, `truth` khớp `is_can_approve`, dòng type 1–6 không đổi.
- [ ] **Step 2:** đỏ. **Step 3:** cài; `isDhnt()` ở `canActOnApprovalStep` giữ nguyên nên phụ lục tự đi nhánh TP. `composeBgdReasons` type 7 ⇒ `[]`.
- [ ] **Step 4:** xanh + `PrincipleOrderApproveTest`, `ContractAnnexApprovalFlowTest`, `ContractPendingApprovalTest`, `ContractApproveGuardsTest`. Commit.

### Task 28: PLG ĐHNT — xem, chờ duyệt, vòng đời đơn (BE)

**Files:**
- Modify: `ContractController.php` (`viewTypes` `?type=6` ⇒ `[6, 7]`, `isPrincipleOrderRequest` và danh sách / xuất file / ô lọc ĐHNT vẫn chỉ type 6), `ContractAnnexController::showDecrease` (phạm vi theo loại), `Transformers/ContractResource.php:175`, `DetailContractResource.php:572,632`, `ContractAnnexDecreaseResource.php`,
  `Services/PrincipleContractActivationService.php` (`expireUnexportedOrders`)
- Test: `PrincipleOrderAnnexTest.php`, `PrincipleOrderViewTest.php`, `PrincipleOrderLifecycleTest.php`

**Interfaces — Produces:** ĐHNT trả `is_can_create_plg`, `annexes[]` (type 7), `value_after_annexes`; `GET contracts/pending-approval?type=6` gồm cả 7; in / lịch sử / ý kiến Pháp chế / đính kèm của type 7 chạy với `?type=6`. `parentInfo` (form lập + chi tiết PLG ĐHNT) trả thêm `principle_contract_id`, `principle_contract_code` (HĐNT của đơn — ô "Hợp đồng nguyên tắc" ở mockup) và `effective_date` của đơn.

- [ ] **Step 1 — test đỏ:** `test_order_detail_returns_annexes_and_create_flag`; `test_order_list_excludes_plg_and_has_value_after_annexes` (số truy vấn không tăng theo số dòng); `test_pending_list_includes_plg_for_manager_only`;
  `test_view_scope_same_as_order` (ngoài phạm vi 403, ẩn giá ⇒ không số tiền); `test_payment_schedule_uses_value_after_plg`;
  `test_hdnt_expired_closes_open_plg_of_expired_orders` (đơn thành 20 ⇒ phụ lục đang mở chuyển Đóng 18 + lịch sử; đơn xuất dở giữ 6 / 19 thì phụ lục giữ nguyên); `test_liquidate_order_blocked_by_open_plg`.
  `test_pending_export_rows_negative_for_plg_dhnt` (xuất file ĐHNT chờ duyệt, `ContractController:248`). `test_type6_shell_does_not_expose_sale_only_apis_for_plg` (mở `?type=6` ⇒ [6, 7] thì `support-accounting`, `profit-analysis`, `export-progress` và mọi API chỉ dành cho đơn vẫn 404 / 422 với type 7; rà đủ các chỗ dùng `findViewableContract`). `test_annex_history_hides_money_when_price_hidden` (**user chốt 07/12: sửa cho CẢ type 3 và 7, được phép sửa `Modules/Assign/Services/ContractHistoryService.php`** — khối Lịch sử PLG lộ "Giá trị phụ lục" và tiền vận chuyển trong "Dòng giảm" (`ContractAnnexService::historySnapshot`) cho người xem ẩn giá: bỏ "Giá trị phụ lục"; "Dòng giảm" giữ SL hàng / quà / "Cả khoản", chỉ che số tiền của dòng vận chuyển; áp cả log ĐÃ LƯU của type 3; người được xem giá thấy y như cũ; kiểm qua API lịch sử thật). `ContractDefinition`: đơn không còn 6 / 19 mà phụ lục còn chờ ⇒ approvable = false + lý do, khớp `is_can_approve` (review Task 27 M3). `test_print_plg_dhnt_uses_order_effective_date` (ĐHNT không có `sign_date` ⇒ `NGAY_KY_HOP_DONG*`, `NGAY`, `THANG`, `NAM` lấy `effective_date` của đơn, `ContractPrintService::annexVariables`); test ẩn giá kiểm thêm `money`, `total_after_vat`, `root_value_after_annexes` (review Task 26). Sửa kèm ghi chú cũ chưa nhắc ĐHNT ⇒ [7]: `DetailContractResource.php:565, 626, 635`, `ContractService.php:1807`, `ContractPaymentScheduleService.php:75` (review Task 25).
- [ ] **Step 2:** đỏ. **Step 3:** cài. **Step 4:** xanh + `PrincipleAnnexViewTest`, `PrincipleOrderExportTest`. Commit.

### Task 29: PLG ĐHNT — FE + e2e

**Files:**
- Create: `mockup-plg-dhnt.html` (khuôn `mockup-dhnt.html`): tab Phụ lục của ĐHNT, form lập, chi tiết + duyệt, dòng ở ĐHNT chờ duyệt — **user duyệt trước Step 2**
- Modify: `utils/contract-link.js` (`HRM_CONTRACT_TYPE_PLG_DHNT = 7`, `isDecreaseAnnex(type)` = {3, 7}; `hrmContractPath`, `canPrintContract`, `withContractType`, `annexDoneUrl`), `utils/notificationIcon.js`,
  `pages/assign/contract-annexes/components/DecreaseAnnexForm.vue` (giá theo `unit_price`, chữ "đơn hàng", nơi quay về), `contract-annexes/decrease/_id/index.vue`, `contracts/components/ContractAnnexTab.vue`, `contracts/_id/index.vue`, `contracts/index.vue`, `contracts/pending-approval/index.vue`
- Test: Create `HRM/e2e/tests/assign/principle-order-annexes.spec.ts`

- [ ] **Step 1:** mockup; nhãn tiền "Giá niêm yết" / "Giá bán (HĐNT)" như form ĐHNT; "Giá trị đơn hàng trước / sau điều chỉnh".
- [ ] **Step 2:** cài FE. Menu ⋮ danh sách và nút ở chi tiết cùng có "Lập phụ lục giảm" theo `is_can_create_plg`. Gửi duyệt mà có hàng thuộc CTKM ⇒ hỏi xác nhận: "Hàng giảm nằm trong chương trình khuyến mại, giảm xong có thể không còn đủ điều kiện hưởng khuyến mại. Vẫn gửi duyệt?"
- [ ] **Step 3 — e2e** (namdangit + tài khoản thật có / không quyền): lập phụ lục từ đơn, tiền theo giá HĐNT; vượt SL còn giảm báo đỏ đúng ô; hàng KM hỏi xác nhận; người lập phòng tự duyệt không thấy nút Duyệt; Trưởng phòng duyệt ⇒ Có hiệu lực, giá trị đơn và SL còn xuất giảm đúng;
  từ chối rồi sửa gửi lại; người ngoài phạm vi không xem được; phụ lục không hiện ở danh sách "Phụ lục hợp đồng"; PLG của HĐ bán vẫn chờ KH ký như cũ.
- [ ] **Step 4:** đo DOM, chạy lại `principle-orders`, `contract-annexes-*`, `principle-contracts`, `contracts-pending-approval`; đọc dòng tổng kết.

### Mockup Đợt 4 — USER DUYỆT 07/12 (`mockup-plg-dhnt.html`, 17 khung)
Gồm cả 2 điểm khác PLG HĐ bán: khối "Tuyến duyệt" ở chi tiết phụ lục (dùng lại `ApprovalRoute.vue`, thêm nhánh type 7; API đã trả `approval_history`) và câu chặn duyệt ghi rõ mặt hàng trong hộp Duyệt. PLG HĐ bán giữ nguyên. Danh sách ĐHNT thêm cột "Giá trị sau phụ lục", màn chờ duyệt thêm cột "Loại". Code FE (Task 29) vẫn phải xin phép riêng.

### User chốt thêm khi code Đợt 4 (07/12)
- Che giá trong Lịch sử phụ lục giảm: sửa cả type 3 và 7.
- Response thao tác duyệt (Từ chối…) lộ giá cho người duyệt bị ẩn giá, có sẵn trên prod: sửa cho mọi loại 1–7 (`ContractController::flowResource`).
- Lý do BGĐ (`bgd_reasons`) ở chi tiết có số tiền, lộ cho người duyệt bị ẩn giá (có sẵn trên prod): che cho mọi loại; cho phép sửa luôn chỗ lộ giá cùng kiểu trong API hợp đồng, liệt kê lại cho user.
- Người bị ẩn giá: chặn Duyệt / Chuyển duyệt BGĐ ở máy chủ cho mọi loại (Từ chối vẫn được); lọc theo giá trị bỏ qua dòng ẩn giá, sắp theo giá trị xếp chúng xuống cuối. Chữ tự do người lập gõ: để nguyên.
- BE Đợt 4 phải deploy CÙNG FE Task 29.
- Ngoài phạm vi, chưa sửa: form lập PLG của HĐ bán hiện "Đã xuất" = 0 (đọc cột `exported_qty` không được ghi); lập YCXH không khoá dòng hợp đồng.

### Triển khai Đợt 4
Không migration, không catalog-sync. Deploy xong chạy `approval-inbox:backfill contract` (ContractDefinition v10). HĐNT / ĐHNT đang mở cho mọi người trên prod ⇒ deploy là dùng được ngay, không có lớp ẩn menu.

### Checkpoint — 2026-12-07 (wrap up)
Vừa hoàn thành:
- Đợt 1–3 merge `gop_db` + DEPLOY PROD TPE 07/12 (api ef62c2de7 · client 8c40250aa), user chọn mở cho mọi người.
- Đợt 4 PLG ĐHNT: plan + 3 câu chốt (1-1-1) + mockup `mockup-plg-dhnt.html` USER DUYỆT; BE Task 25–28 CODE XONG + review sạch: hrm-api nhánh `gop_db-plg-don-hang-nguyen-tac` (worktree `wt-hop-dong-nguyen-tac/hrm-api`) 94ca40995..c5d51dc1f, chưa push.
- Kèm (user cho phép): che giá cho người bị ẩn giá ở Lịch sử PLG (type 3+7), response thao tác duyệt (mọi loại), `bgd_reasons`, lý do gia hạn; bài quét `ContractFlowResponseHidePriceTest`.
Đang làm dở:
- (Cập nhật cuối phiên) Agent ĐÃ CODE XONG, CHƯA REVIEW: commits befeaa084, c293f901e, 22359a86e (HEAD nhánh 22359a86e). Việc phiên sau: review `c5d51dc1f..22359a86e`; chạy `tests/Feature/ProductExportRequest/ContractSubmitTest` ở c5d51dc1f để biết 11 ca lỗi có sẵn hay mới; xét lọc theo tiền chậm 2 → 61 ms với người có quyền ẩn giá.
- Agent nền đang code "chặn Duyệt / Chuyển BGĐ khi ẩn giá cho mọi loại + lọc / sắp theo giá trị không lộ" (user chọn 1, brief `hide-price-brief.md`, report sẽ ở `hide-price-report.md` trong `wt-hop-dong-nguyen-tac/hrm-api/.superpowers/sdd/plan/`). Phiên sau: đọc report, `git log` nhánh, kiểm hồi quy, cho review rồi ghi ledger.
Bước tiếp theo:
1. Review phần chặn duyệt / dò giá ở trên.
2. Xin phép FE Task 29 (hrm-client nhánh mới `gop_db-plg-don-hang-nguyen-tac` từ gop_db; câu hỏi đã soạn, user CHƯA trả lời — đã nói "wrap up").
3. Review cuối toàn nhánh BE + FE, rồi hỏi push / merge / deploy. BE và FE Đợt 4 PHẢI deploy cùng.
Blocked / chờ user: FE Task 29 chưa có lệnh; Đợt 5 (tài chính ĐHNT) gấp vì prod đã mở.
Tồn ngoài phạm vi: form PLG HĐ bán hiện "Đã xuất" = 0; lập YCXH không khoá dòng hợp đồng; chữ tự do người lập gõ số tiền; Minor N1 bài quét; bảo mật chat / công tác (07/12, đã ghi mục "Tồn sau merge gop_db").
Ledger SDD: `wt-hop-dong-nguyen-tac/hrm-api/.superpowers/sdd/plan/progress.md`.

## ĐỢT 2–5 — khung (viết chi tiết khi tới lượt)

- **Đợt 2 · PLBS HĐNT:** `ContractAnnexService` nhận cha type 4 ⇒ type 5; báo giá NT mới trúng thầu cùng khách; mã `_PLBS<n>`;
  cùng luồng duyệt Task 6; giá: hàm `PrincipleContractPriceBook::linesFor(Contract $hdnt): array` gom HĐNT + PLBS Có hiệu lực
  theo `(erp_product_id, unit_id)`, PLBS **duyệt sau cùng thắng** (`ORDER BY approved_at, id`); hết hiệu lực theo HĐNT.
- **Đợt 3 · ĐHNT:** lập từ HĐNT Có hiệu lực (người lập HĐNT), hàng từ `linesFor`, nhập SL; BE lấy giá từ `linesFor`; luồng duyệt
  cờ phòng của **đơn** (0 tự duyệt / 1 TP) → Pháp chế nếu sửa mẫu in → Có hiệu lực (`effective_date` = ngày duyệt xong,
  `execution_end_date` = `until_date` HĐNT); không BGĐ, không KH ký; tab Mẫu in; YCXH 21/22, KM Phase 38, HTHT kế thừa % TNDN;
  `can_export` không phụ thuộc trạng thái HĐNT; HĐNT hết hiệu lực ⇒ đơn chưa xuất hết hiệu lực, đơn xuất dở sống; chặn lập đơn
  khi HĐNT ≠ Có hiệu lực (kể cả 21). Bổ sung phần ĐHNT trong `onActivated`.
- **Đợt 4 · PLG ĐHNT:** đã viết chi tiết ở mục "ĐỢT 4" phía trên (07/12).
- **Đợt 5 · Chuyển đổi + tài chính** (08/12: thu tiền, chi trả lại khách, điều chỉnh công nợ theo ĐHNT đã code ở `../thu-chi-hop-dong-ban/`, chưa commit; còn xuất giữ, mượn bán, công nợ đầu kỳ, quyết toán)**:** ERP ẩn nút + chặn route `principleContract.create/store`, `firmContractAdditionAnnexes.create?contract_type=7`
  (push ERP = deploy prod ⇒ đúng ngày go-live, hỏi user); nguồn thu tiền / xuất giữ / mượn bán / điều chỉnh công nợ / công nợ đầu kỳ
  HRM đọc thêm type 6 (danh sách nơi từ bảng kiểm Task 1); Trung tâm phê duyệt có HĐNT, gia hạn, ĐHNT.

### Checkpoint — 2026-12-03 (Đợt 1 code xong)
Vừa hoàn thành: Đợt 1 Task 1–8 + fix rà cuối toàn nhánh. Nhánh `gop_db-hop-dong-nguyen-tac` (worktree `websites/wt-hop-dong-nguyen-tac`):
hrm-api f88920f5d..ace89ec79 (14 commit), hrm-client a3d0f0a84..194430ada (7 commit). CHƯA push/merge.
DB rehearsal `hrm_erp_rbac_rehearsal`: đã chạy 3 migration 2026_12_03_20000{1,2,3} + catalog-sync toàn bộ.
Test: PHPUnit Principle 97 OK; Contract filter = baseline (6E+2F có sẵn); e2e principle-contracts 10/10, quotation-principle 8/8.
Sổ theo dõi + báo cáo từng task: `sdd-dot1/` (progress.md có mọi Ruling + minor hoãn).
Đang làm dở: —
Bước tiếp theo: user trả lời 5 câu nghiệp vụ (quyền xem riêng HĐNT, thanh lý HĐNT, HĐNT ERP status 11, BG NT nháp khi giá đổi, Trung tâm phê duyệt);
user quyết merge/push; khi merge cùng nhánh gop_db-tao-nhu-cau-doc-lap phải chạy lại customer-demand-quotation.spec.ts; deploy prod: migration (quotations dựng lại bảng do index ⇒ ngoài giờ),
catalog-sync (xem dry-run prod trước), Cài đặt phân hệ giữ tắt mục HĐNT tới go-live; viết chi tiết Đợt 2 (PLBS HĐNT).
Blocked:

### Checkpoint — 2026-12-04 (bổ sung Task 9)
Vừa hoàn thành: Task 9 — HĐNT được Thanh lý (chỉ từ Có hiệu lực, như HĐ bán) + HĐNT vào Trung tâm phê duyệt (nhãn chung "Hợp đồng bán hàng", mã HĐNT_ + [HDNT], link màn HĐNT).
Nhánh gop_db-hop-dong-nguyen-tac: hrm-api tới a04999959, hrm-client tới 801cbf451. CHƯA push/merge (chờ user yêu cầu).
DB rehearsal: đã chạy thêm 4 migration ApprovalCenter 2026_11_16_* + approval-inbox:backfill contract.
Test: Principle 102 OK, ContractDefinitionTest 8/8, e2e principle-contracts 11/11; Playwright TT phê duyệt OK.
Deploy prod lưu ý: TT phê duyệt ẩn dòng theo Cài đặt phân hệ chung — dòng HĐNT theo menu HĐ bán (user chọn giữ).
Đang làm dở: —
Bước tiếp theo: user yêu cầu merge/push; viết chi tiết Đợt 2 (PLBS HĐNT).
Blocked:

### Checkpoint — 2026-12-04 (Đợt 2 code xong)
Vừa hoàn thành: Đợt 2 PLBS HĐNT Task 10–16 + rà cuối + fix. Nhánh gop_db-hop-dong-nguyen-tac: hrm-api tới 1c2f2a37d (+9 commit từ a04999959, gồm fix dưới giá net theo ĐMGG hiện hành), hrm-client tới 4290e1939 (+3, gồm fix tab Bản in màn Duyệt PLBS bán). CHƯA push/merge.
Test: Principle|Annex 264 OK; e2e principle-contract-annexes, principle-contracts, quotation-principle, contract-annexes-* xanh (xem sdd-dot2/). Không migration mới.
Đang làm dở: —
Bước tiếp theo: user trả lời "dưới giá net" theo ĐMGG chụp hay hiện hành; user yêu cầu merge/push; viết chi tiết Đợt 3 (ĐHNT). Deploy: backfill TT phê duyệt (version contract 4) — hỏi user.
Ngoài luồng: màn Duyệt PLBS HĐ bán (type 2) tab Bản in 422 — có từ Phase 40 (4f17bb49fe), chưa sửa.
Blocked:

### Checkpoint — 2026-12-04 (wrap up)
Vừa hoàn thành: Đợt 1 + Task 9 + Đợt 2 + fix "dưới giá net theo ĐMGG hiện hành" + fix tab Bản in màn Duyệt PLBS bán. hrm-api 1c2f2a37d · hrm-client 4290e1939 (nhánh gop_db-hop-dong-nguyen-tac, CHƯA push — user chọn chưa push 04/12).
Đang làm dở: — (không agent/server nào chạy)
Bước tiếp theo: đọc HANDOFF.md; chờ user chọn: viết chi tiết Đợt 3 ĐHNT · merge/push (hỏi phạm vi) · dừng.
Blocked:

### Checkpoint — 2026-12-05 (viết chi tiết Đợt 3)
Vừa hoàn thành: viết chi tiết Đợt 3 ĐHNT (Task 17–24) + 9 câu hỏi mở, sau khi khảo sát ERP (PrincipleOrderController/Service, FirmContract, FirmSupportAccountingService) và HRM (HEAD api 1c2f2a37d · client 4290e1939). Đã tự kiểm lại: isAnnex gồm type 6, usesAllocatedPrice chỉ [4,5], ERP kế thừa TNDN cho ĐHNT (FirmSupportAccountingService:88-93), cờ phòng rehearsal 93×0 / 10×1, không có mẫu in ĐHNT.
Đang làm dở: —
Bước tiếp theo: user duyệt plan Đợt 3 + trả lời lần lượt 9 câu hỏi mở; sau đó HỎI RIÊNG phạm vi code (repo · nhánh · file).
Blocked:
