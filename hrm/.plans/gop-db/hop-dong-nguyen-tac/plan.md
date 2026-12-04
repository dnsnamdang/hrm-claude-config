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
| 2 | PLBS HĐNT (từ báo giá NT mới, đè giá, cùng luồng duyệt, hết hiệu lực theo HĐNT) | CODE XONG 04/12 (chưa push) |
| 3 | Đơn hàng NT (lập từ HĐNT, giá BE tự lấy, tự duyệt theo cờ phòng, Pháp chế khi sửa mẫu in, hiệu lực theo duyệt, xuất hàng 21/22, KM, HTHT kế thừa TNDN, chết theo HĐNT trừ đơn xuất dở) | Khung |
| 4 | PLG đơn hàng NT (khuôn PLG Phase 40) | Khung |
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

## ĐỢT 2–5 — khung (viết chi tiết khi tới lượt)

- **Đợt 2 · PLBS HĐNT:** `ContractAnnexService` nhận cha type 4 ⇒ type 5; báo giá NT mới trúng thầu cùng khách; mã `_PLBS<n>`;
  cùng luồng duyệt Task 6; giá: hàm `PrincipleContractPriceBook::linesFor(Contract $hdnt): array` gom HĐNT + PLBS Có hiệu lực
  theo `(erp_product_id, unit_id)`, PLBS **duyệt sau cùng thắng** (`ORDER BY approved_at, id`); hết hiệu lực theo HĐNT.
- **Đợt 3 · ĐHNT:** lập từ HĐNT Có hiệu lực (người lập HĐNT), hàng từ `linesFor`, nhập SL; BE lấy giá từ `linesFor`; luồng duyệt
  cờ phòng của **đơn** (0 tự duyệt / 1 TP) → Pháp chế nếu sửa mẫu in → Có hiệu lực (`effective_date` = ngày duyệt xong,
  `execution_end_date` = `until_date` HĐNT); không BGĐ, không KH ký; tab Mẫu in; YCXH 21/22, KM Phase 38, HTHT kế thừa % TNDN;
  `can_export` không phụ thuộc trạng thái HĐNT; HĐNT hết hiệu lực ⇒ đơn chưa xuất hết hiệu lực, đơn xuất dở sống; chặn lập đơn
  khi HĐNT ≠ Có hiệu lực (kể cả 21). Bổ sung phần ĐHNT trong `onActivated`.
- **Đợt 4 · PLG ĐHNT:** khuôn PLG Phase 40, cha type 6 ⇒ type 7.
- **Đợt 5 · Chuyển đổi + tài chính:** ERP ẩn nút + chặn route `principleContract.create/store`, `firmContractAdditionAnnexes.create?contract_type=7`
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
