# Thu / chi cho hợp đồng bán HRM — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Đơn hàng nguyên tắc (ĐHNT) chọn được ở phiếu thu / chi, và "Đã thu" trên hợp đồng trừ tiền đã chi trả lại khách.

**Architecture:** ĐHNT chung bảng `hrm_contracts` (type 6) và chung `contractable_type` với HĐ bán, nên chỉ nới điều kiện `type` ở 4 ô chọn và mở rộng truy vấn sổ cái ở `collected()`. Không đổi cấu trúc phiếu hay bút toán.

**Tech Stack:** Laravel (PHP 7.4), PHPUnit, Nuxt 2, Playwright.

**Spec:** `HRM/.plans/gop-db/thu-chi-hop-dong-ban/design.md`

**Trạng thái:** chưa code. Cần user cho phép riêng trước Task 1 (xem "Cổng trước khi code").

## Global Constraints
- Nhánh mới `gop_db-thu-chi-hop-dong-ban` tách từ `origin/gop_db` ở cả 2 repo, worktree `websites/wt-thu-chi-hop-dong-ban/{hrm-api,hrm-client}`. `vendor` chép bằng `cp -Rc`, không symlink.
- Không migration, không seeder, không quyền mới, không sửa ERP.
- Không commit / push khi user chưa báo. Xong task để nguyên thay đổi trong worktree.
- Chỉ type 1 và 6 chọn được. Type 2, 3, 4, 5, 7 không bao giờ hiện.
- `ContractPaymentScheduleService::RECEIPT_TYPES`, `ContractService::IN_PROGRESS_LEDGER_TYPES`, `firstDepositDate()` và `warn()` giữ nguyên.
- PHPUnit chạy trên DB `hrm_erp_rbac_rehearsal` (test có `DatabaseTransactions`). Chỉ chạy `Modules/Assign/Tests`, không chạy `tests/Feature/Rbac`.
- Trên DB rehearsal chỉ **lưu nháp** phiếu, không gửi duyệt: gửi duyệt có thể bắn push tới nhân viên thật.

## Review Focus
1. ĐHNT do người khác lập, ở màn chỉ cho chọn hợp đồng của mình ⇒ không hiện (Task 1).
2. ĐHNT chưa hiệu lực ở ô chọn Phiếu điều chỉnh công nợ, nơi HĐ bán không lọc trạng thái ⇒ không hiện (Task 1).
3. Trả lại bằng ủy nhiệm chi thay vì phiếu chi ⇒ vẫn trừ (Task 2).
4. Trả lại nhiều hơn đã thu ⇒ "Đã thu" = 0, không âm (Task 2).
5. Phiếu chi gắn HĐ nhưng không ghi TK con của 131 (vd chi thưởng) ⇒ không làm giảm "Đã thu" (Task 2).

## Cổng trước khi code
Hỏi user 1 câu, nêu: 2 repo, nhánh và worktree ở trên, các file dưới đây, chạy PHPUnit và Playwright trên DB `hrm_erp_rbac_rehearsal`, không migration. Chỉ bắt đầu khi user trả lời "làm".

---

### Task 1: ĐHNT chọn được ở 4 ô chọn hợp đồng

**Files** (hrm-api, số dòng theo `origin/gop_db` c166bb536):
- Modify: `Modules/Assign/Entities/Contract/Contract.php:185` (cạnh `EXPORT_REQUEST_TYPES`)
- Modify: `Modules/Finance/Services/BillIncomeRequestService.php:501`
- Modify: `Modules/Finance/Services/BillPaymentCustomerContractSource.php:85`
- Modify: `Modules/Finance/Services/BillAdjustDeptFastPickService.php:76`
- Modify: `Modules/Finance/Services/BillAdjustDeptPickerService.php:381`
- Test: `Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php`

**Interfaces:**
- Produces: `Contract::INCOME_PAYMENT_TYPES = [self::TYPE_CONTRACT, self::TYPE_DHNT]`

- [x] **Step 1: Sửa test theo hành vi mới**

Thêm vào `PrincipleNoLeakTest` helper gom id của cả 4 ô chọn, khoá là tên ô chọn; dùng đúng cách gọi đang có ở mục 6 và 7 của `test_dhnt_does_not_leak_into_sale_flows`:

```php
/** @return array<string,int[]> 'thu:<usage>' (4 usage, null ghi 'mac_dinh') | 'chi_tra_kh' | 'dieu_chinh' | 'chon_nhanh' */
private function incomePaymentPickerIds(): array
```

Ca mới:

```php
public function test_dhnt_selectable_in_income_and_payment_pickers()
{
    $sale = $this->make();
    $hdnt = $this->make(['type' => Contract::TYPE_HDNT]);
    $order = ['type' => Contract::TYPE_DHNT, 'parent_contract_id' => $hdnt, 'root_contract_id' => null];
    $active = $this->make($order);
    $inProgress = $this->make($order + ['status' => Contract::STATUS_DANG_THUC_HIEN]);
    $draft = $this->make($order + ['status' => Contract::STATUS_DANG_TAO]);
    $pending = $this->make($order + ['status' => Contract::STATUS_CHO_PHAP_CHE_DUYET]);
    $others = [$hdnt];
    foreach ([2, 3, 5, 7] as $type) {
        $others[] = $this->make(['type' => $type, 'parent_contract_id' => $active, 'root_contract_id' => $active, 'annex_seq' => 1]);
    }
    foreach ($this->incomePaymentPickerIds() as $where => $ids) {
        foreach ([$sale, $active, $inProgress] as $id) {
            $this->assertContains($id, $ids, "$where: thiếu $id");
        }
        foreach (array_merge([$draft, $pending], $others) as $id) {
            $this->assertNotContains($id, $ids, "$where: lọt $id");
        }
    }
}

public function test_dhnt_of_other_creator_hidden_in_own_contract_pickers()
{
    $hdnt = $this->make(['type' => Contract::TYPE_HDNT]);
    $foreign = $this->make(['type' => Contract::TYPE_DHNT, 'parent_contract_id' => $hdnt, 'created_by' => self::USER + 1]);
    $ids = $this->incomePaymentPickerIds();
    foreach (['thu:bill_income_request', 'thu:addition_accounting_request', 'thu:bill_adjust_dept_request', 'chi_tra_kh', 'chon_nhanh'] as $where) {
        $this->assertNotContains($foreign, $ids[$where], $where);
    }
}
```

Ca cũ đang khẳng định ngược lại:
- `test_dhnt_does_not_leak_into_sale_flows`: bỏ mục 6 và 7, giữ 1–5 và 8; sửa docblock (bỏ "thu tiền" khỏi danh sách chưa mở).
- `test_contract_income_and_payment_pickers_exclude_principle_rows` và `test_contract_adjust_debt_pickers_exclude_principle_rows`: bỏ dòng type 6 khỏi `$set` trước khi assert (lọc theo `type` trong DB), giữ type 4, 5, 7.

- [x] **Step 2: Chạy, phải đỏ**

Run: `php vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php`
Expected: FAIL ở `test_dhnt_selectable_in_income_and_payment_pickers` với "thiếu …"; các ca khác xanh.

- [x] **Step 3: Nới điều kiện**

Thêm hằng ở `Contract`. Ba nơi đầu đổi `where('type', TYPE_CONTRACT)` thành `whereIn('type', Contract::INCOME_PAYMENT_TYPES)`.
`BillAdjustDeptPickerService` không lọc trạng thái cho HĐ bán và phải giữ vậy, nên điều kiện là:
`type = 1 OR (type = 6 AND status IN BillIncomeRequestService::HRM_CONTRACT_SELECTABLE_STATUSES)`, bọc trong một nhóm `where(function …)`.
Sửa docblock hai chỗ đang ghi "chỉ HĐ gốc" cho đúng.

- [x] **Step 4: Chạy lại, phải xanh**

Run: `php vendor/bin/phpunit --filter 'PrincipleNoLeakTest|ContractAnnexNoLeakTest' Modules/Assign/Tests`
Expected: OK, không có ca skipped mới.

### Task 2: "Đã thu" trừ tiền đã chi trả lại khách

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ContractPaymentScheduleService.php:38-98`
- Modify: `hrm-client/pages/assign/contracts/components/ContractPaymentScheduleView.vue:97`
- Test: `hrm-api/Modules/Assign/Tests/Feature/ContractPaymentScheduleTest.php`

**Interfaces:**
- Produces: `ContractPaymentScheduleService::REFUND_TYPES = ['App\\Model\\IncomeExpenditure\\BillPayment', 'App\\Model\\IncomeExpenditure\\BillPaymentAuthorization']`
- `collected(Contract $contract): float` giữ nguyên chữ ký.

- [x] **Step 1: Viết test đỏ**

Thêm tham số cuối `?int $accountId = null` cho helper `receipt()` (null ⇒ TK con 131 như hiện nay).

```php
public function test_da_thu_tru_tien_chi_tra_lai_khach(): void
{
    foreach ([[], ['type' => Contract::TYPE_DHNT]] as $attrs) {
        foreach (ContractPaymentScheduleService::REFUND_TYPES as $kind) {
            $c = $this->contract($attrs);
            $this->standard($c);
            $this->receipt($c, 300000000);
            $this->receipt($c, 100000000, 1, $kind);
            $s = $this->svc->summary($c, Carbon::parse('2026-11-12'));
            $this->assertEquals(200000000, $s['collected']);
            $this->assertSame('qua_han', $s['rows'][0]['status']); // hạn 11/11, còn thiếu 100tr
            $this->assertEquals(100000000, $s['rows'][0]['remaining']);
        }
    }
}

public function test_tra_lai_nhieu_hon_da_thu_thi_bang_0(): void
{
    $c = $this->contract();
    $this->receipt($c, 50000000);
    $this->receipt($c, 80000000, 1, ContractPaymentScheduleService::REFUND_TYPES[0]);
    $this->assertEquals(0, $this->svc->collected($c));
}

public function test_phieu_chi_ngoai_tk_131_khong_giam_da_thu(): void
{
    $c = $this->contract();
    $this->receipt($c, 50000000);
    $bonus = DB::table('accounts')->where('identify_number', 3351)->value('id');
    $this->receipt($c, 20000000, 1, ContractPaymentScheduleService::REFUND_TYPES[0], $bonus);
    $this->assertEquals(50000000, $this->svc->collected($c));
}

public function test_chung_tu_tra_lai_khong_phai_chung_tu_thu(): void
{
    // RECEIPT_TYPES còn dùng để chặn Hủy duyệt ĐHNT ("chứng từ thu tiền")
    $this->assertSame([], array_intersect(ContractPaymentScheduleService::RECEIPT_TYPES, ContractPaymentScheduleService::REFUND_TYPES));
}
```

- [x] **Step 2: Chạy, phải đỏ**

Run: `php vendor/bin/phpunit Modules/Assign/Tests/Feature/ContractPaymentScheduleTest.php`
Expected: FAIL "Undefined class constant 'REFUND_TYPES'".

- [x] **Step 3: Sửa `collected()`**

Thêm `REFUND_TYPES`; `whereIn('invoiceable_type', …)` trong `collected()` dùng hợp của `RECEIPT_TYPES` và `REFUND_TYPES`. Công thức Có − Nợ và chặn âm giữ nguyên. Sửa docblock.

- [x] **Step 4: Sửa câu chú thích ở FE**

Câu đầu của `.cps-hint` thành:
`Đã thu = phiếu thu / báo có / điều chỉnh công nợ đã hạch toán gắn hợp đồng, trừ tiền đã chi trả lại khách, tính lần lượt vào các lần theo thứ tự hạn.`

- [x] **Step 5: Chạy lại, phải xanh**

Run: `php vendor/bin/phpunit --filter 'ContractPaymentSchedule|Principle|Annex' Modules/Assign/Tests`
Expected: OK. Có ca đỏ thì chạy ca đó trên `origin/gop_db` để biết đỏ sẵn hay do sửa, ghi kết quả vào checkpoint.

### Task 3: Kiểm trên trình duyệt + e2e

**Files** (`HRM/e2e/tests/assign/`):
- Modify: `principle-orders.spec.ts` (dữ liệu từ `principle-orders.seed.php`)
- Modify: `contracts-payment-schedule.spec.ts`

**Interfaces:**
- Consumes: Task 1 và Task 2 chạy trên server của worktree. Dùng lại cổng 3061 / 8061 nếu rảnh; đang có phiên khác dùng thì hỏi user.

- [x] **Step 1: Thêm ca e2e cho ĐHNT** (tài khoản namdangit, đơn do tài khoản này lập, trạng thái Có hiệu lực)
  - `/finance/bill-income-requests/create`, thu bán hàng, chọn khách của đơn: popup hợp đồng có đúng 1 dòng mang mã đơn, không có mã HĐNT cha; chọn rồi **lưu nháp**; mở lại phiếu thấy mã đơn.
  - `/finance/bill-payment-requests/create`, loại "Chi trả lại khách hàng": như trên, lưu nháp.
  - Cuối ca xoá 2 phiếu nháp vừa tạo.
- [x] **Step 2: Thêm ca e2e cho bảng tiến độ**: chèn bút toán thu 300 triệu và phiếu chi trả lại 100 triệu theo cách spec đang chèn dữ liệu; chip "Đã thu" trên DOM là 200.000.000, `.cps-hint` chứa "trừ tiền đã chi trả lại khách". Dọn bút toán sau ca.
- [x] **Step 3: Chạy toàn bộ 2 spec**

Run (trong `HRM/e2e`, biến môi trường theo `hop-dong-nguyen-tac/HANDOFF.md` dòng 60, `API_REPO` trỏ worktree mới): `npx playwright test principle-orders contracts-payment-schedule --project=chromium --no-deps --retries=0`
Expected: dòng tổng kết toàn "passed", 0 "failed", 0 "did not run".

- [x] **Step 4: Đo tay bằng Playwright** ô chọn ở Phiếu điều chỉnh công nợ và Báo có: có mã đơn, không có HĐNT. Ghi số dòng đếm được vào checkpoint.
- [x] **Step 5: Cập nhật hồ sơ**: checkpoint cuối file này, `gop-db/STATUS.md`, và dòng "Đợt 5" trong `hop-dong-nguyen-tac/plan.md` (thu tiền + điều chỉnh công nợ đã làm; còn xuất giữ, mượn bán, công nợ đầu kỳ, quyết toán).

## Khi gộp
Nhánh `gop_db-plg-don-hang-nguyen-tac` (Đợt 4) cũng sửa `Contract.php`, `ContractPaymentScheduleService.php`, `PrincipleNoLeakTest.php`. Nhánh nào gộp sau phải chạy lại Task 2 Step 5 và kiểm tiến độ thu của đơn tính theo giá trị sau PLG.

### Checkpoint — 2026-12-08
Vừa hoàn thành: cả 3 task + review độc lập. CHƯA commit (các bước Commit trong plan không chạy, user chưa cho). Worktree `wt-thu-chi-hop-dong-ban`, nhánh `gop_db-thu-chi-hop-dong-ban`.
Kiểm: PHPUnit 378 ca, còn 1 lỗi sẵn có (rehearsal thiếu cột vehicle_brand_id); Finance 16 ca, 3 đỏ sẵn có ở BillAdjustDeptFastDeliveryTest (403, đỏ y hệt trên bản gốc); e2e principle-orders 19/19, contracts-payment-schedule 2/2. Popup Báo có và Phiếu điều chỉnh công nợ: mã đơn 1 dòng, HĐNT 0 dòng.
Đang làm dở: không
Bước tiếp theo: user quyết 3 điểm ngoài phạm vi đã xin phép:
1. Link: mã ĐHNT ở popup/bảng thu chi dẫn /assign/contracts/{id} ⇒ "Không tìm thấy hợp đồng". 4 file FE: ContractSearchModal:325, bill-adjust-depts/ContractPickerModal:186, FastContractModal:410, AdditionDetailTable:233 (truyền loại theo isPrincipleOrderCode).
2. Hủy duyệt ĐHNT chỉ chặn khi tiền đã hạch toán, không xét đề nghị thu/chi còn chờ duyệt (ContractService::dhntCancelBlockers).
3. Đơn đã thu cọc vẫn bị Hết hiệu lực nếu HĐNT mới thay trong ngày, trước lệnh 00:20 (PrincipleContractActivationService::expireUnexportedOrders).
Blocked:

### Task 4: 3 điểm bổ sung (user cho sửa 08/12)
- [x] A. Mã ĐHNT ở popup/bảng thu chi mở `/assign/principle-orders/{id}` (4 file FE, không sửa util chung)
- [x] B. Phiếu thu/chi/điều chỉnh công nợ đang chờ xử lý chặn Hủy duyệt ĐHNT (`ContractService::pendingMoneyDocuments`); Đang tạo/Hủy/Không duyệt không chặn
- [x] C. Đơn đã hạch toán thu tiền giữ hiệu lực khi HĐNT hết hạn/bị thay (`PrincipleContractActivationService::expireUnexportedOrders`)

### Checkpoint — 2026-12-08 (2)
Vừa hoàn thành: Task 4, cả 3 điểm. CHƯA commit.
Kiểm: PHPUnit `Contract|Principle|Annex` 871 ca, 11 đỏ sẵn có (10 ca HthtStepFlow/LiquidateCreator/ProfitAnalysis đỏ y hệt trên bản gốc; 1 ca thiếu cột vehicle_brand_id); e2e principle-orders 21/21, contracts-payment-schedule 2/2.
Đang làm dở: không
Bước tiếp theo: user cho commit/push/deploy (api + client, không migration, không quyền mới)
Ghi nhận, chưa sửa: link ĐHNT cùng kiểu ở customer-ledger-details:492, employee-debt-details:533, utils/finance/customerDebtContractLink.js (reviewer nêu, chưa chạy thử)
Blocked:

### Task 5: link ĐHNT ở báo cáo công nợ (user cho sửa 08/12)
- [x] 3 file: `customer-ledger-details`, `employee-debt-details`, `utils/finance/customerDebtContractLink.js` ⇒ 5 màn (2 sổ chi tiết + `/sale/customer-debt-details`, `-by-employee`, `-compare`)

### Checkpoint — 2026-12-08 (3)
Vừa hoàn thành: Task 5. CHƯA commit.
Kiểm: ca e2e "ma don o 5 bao cao cong no" đỏ cả 5 màn trước khi sửa, xanh sau khi sửa; principle-orders 22/22.
Đang làm dở: không
Bước tiếp theo: user cho commit/push/deploy (api + client, không migration, không quyền mới)
Ghi nhận, chưa kiểm: nhiều màn khác cũng gọi contractLink không truyền loại HĐ (bonus-*, sales-income-summary, transport-cost-by-staff, delivery-requests, handover-*, assembly-requests, stock-*, declare-debt/ContractCodeLink…); chưa biết ĐHNT có hiện ở đó không.
Blocked:

### Rà link ĐHNT toàn hệ thống — 2026-12-08 (chỉ đọc code + dữ liệu, CHƯA sửa, chưa chạy trình duyệt)
**Dẫn sai (11 file FE, ĐHNT vào được theo code):**
- [ ] `finance/product-export-requests/index.vue:114` (YCXH danh sách)
- [ ] `finance/product-export-requests/components/ProductExportRequestForm.vue:274` (YCXH loại 22 – Xuất khuyến mại hợp đồng)
- [ ] `finance/product-export-requests/components/ContractCostModal.vue:205` (popup HĐ chi phí loại 99; nguồn `hrm` không lọc loại/trạng thái ⇒ hiện cả phụ lục, HĐNT)
- [ ] `finance/warehouse-export-requests/index.vue:121`, `_id/index.vue:358` (ĐNXK)
- [ ] `finance/product-exports/index.vue:130`, `_id/index.vue:55` (PXH)
- [ ] `warehouse/import-requests/index.vue:119`, `_id/index.vue:44` (ĐNNK hàng trả lại)
- [ ] `components/sale-by-product-report/SaleByProductDetailModal.vue:306`, `SaleByProductAllItemsModal.vue:256`

**Chưa gặp, sẽ sai khi ĐHNT có thưởng TK 3351 (làm cùng Quyết toán):** bonus-month-report, bonus-quarter-report, bonus-business-employee, BonusContractReportService:399, quyết toán năng suất quý (ContractDetailModal + CONTRACT_SOURCES).
**Sẽ sai khi mở mượn bán cho ĐHNT:** borrow-sell-requests ContractPickerModal, BorrowSell(Request)ListResource::contractUrl.
**Không dính (API chỉ lấy HĐ loại 1 / HĐ ERP):** yêu cầu giao hàng, 2 biên bản bàn giao, lắp đặt / giao việc, hạch toán dịch vụ, định mức doanh thu, tồn kho, chi phí vận chuyển, thu nhập bán hàng, công nợ đầu kỳ, meeting, theo dõi thực hiện HĐ, danh sách phụ lục.
Chưa kiểm xong: CoordinationDetail (phối hợp KD); ProductExportResource:321 đọc `delivery_cost` từ bảng `contracts` (ERP) theo id HĐ HRM.

### Logic ERP cho ĐHNT: quyết toán/thưởng + mượn bán — 2026-12-08 (đọc ERP origin/gop_db 2a9721c7d4 + số liệu DB `hrm_erp_rbac_rehearsal`, chỉ đọc)
**Quyết toán/thưởng:** quyết toán theo TỪNG ĐHNT (FirmContract type 8), không theo HĐNT (type 7: 0 bút toán 3351). Số liệu: 2,677 quyết toán, mỗi đơn đúng 1.
- Xuất hàng / bán hàng mượn: Có 35241 (tạm trích TNST, TNSQ, TTHHD, RRP). Duyệt quyết toán: Nợ 35241 / Có 3351 (TNST, TNSQ, TTHHD). Trả: ClosingEntry Nợ 3351.
- Điều kiện: `FirmSettlementContractService::canCreateSettlementContract` (xuất + hạch toán xong, phụ lục duyệt hết, biên bản nghiệm thu nếu lắp đặt, hết công nợ 1311).
- Khác HĐ bán: doanh số, CK, giá vốn dịch vụ dùng `allocated_price` thay `price` (`:573`, `:760`, `:973`, `:1014`).

**Mượn bán:** ERP CHO chọn ĐHNT (`SearchContractService` type=can_export: HĐ, PLBS, HĐDA, PLBS HĐDA, ĐHNT; không có HĐNT). Số liệu: 2,345/5,077 phiếu bán hàng mượn theo HĐ hãng là của ĐHNT.
- Điều kiện: `canProductExport()` = Có hiệu lực + đúng người lập; có HTHT; hàng từ YC xuất mượn hợp lệ.
- Riêng ĐHNT: `BorrowSellRequestsController::checkDiffPrice` chặn khi giá danh mục hiện tại khác giá trên đơn (trừ trạng thái 3, 4).
- HĐNT mới có hiệu lực ⇒ đơn cũ chưa có YCXH/YC mượn bán bị hết hiệu lực; có YC mượn bán (khác Đang tạo) thì giữ.

**HRM hiện tại:** picker mượn bán chỉ HĐ bán + PLBS (`whereSelectableContractOrPlbs`, dùng chung với hạch toán dịch vụ ⇒ không sửa thẳng hàm này). Chưa có quyết toán cho HĐ HRM.
Chưa kiểm: PXH của ĐHNT HRM có ghi đủ 35241 không; API lưu YC mượn bán HRM có chặn loại HĐ không.
