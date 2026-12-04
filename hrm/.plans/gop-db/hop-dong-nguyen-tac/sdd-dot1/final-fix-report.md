# Final fix — Đợt 1 Báo giá / HĐ nguyên tắc HRM

Commit:
- hrm-api `ace89ec79` (trên 222a889c0)
- hrm-client `194430ada` (trên 51f50f8df)

Chưa push. e2e (`HRM/e2e`, không nằm trong git) đã sửa tại chỗ:
- bản cũ lưu ở scratchpad `principle-contracts.spec.ts.bak`
- bản cũ lưu ở scratchpad `quotation-principle.spec.ts.bak`

## I1 — Báo giá NT: Lập / Xem hợp đồng đi đúng màn HĐNT (hrm-client)

BE đã trả sẵn `contract_type` kèm `contract_id`, không phải sửa BE:
- `QuotationResource:120`
- `DetailQuotationResource:316`

Sửa ở FE:
- `pages/assign/quotations/index.vue` (⋮ danh sách):
  - `create-contract`: `is_principle` ⇒ `/assign/principle-contracts/create?quotation_id=`
  - `view-contract`: dùng `hrmContractPath(contract_id, contract_type)`
- `pages/assign/quotations/_id/index.vue`: thêm 2 computed `createContractPath` / `viewContractPath`, áp cùng quy tắc như danh sách.

Màn `principle-contracts/create` (extends `contracts/_id/edit.vue`) đã nhận `?quotation_id=` từ trước, qua `initCreateMode` → `loadQuotation`.

e2e: thêm `quotation-principle.spec.ts` NT-08. Cờ được giả lập trong response vì DB chưa có báo giá NT trúng thầu thật.
- Bấm thật "Lập hợp đồng" ⇒ URL `/assign/principle-contracts/create?quotation_id=4048`.
- Bấm thật "Xem hợp đồng" (contract_type 4) ⇒ `/assign/principle-contracts/987654`.
- Đối chứng ở chi tiết và ⋮ danh sách:
  - Báo giá thường ⇒ `/assign/contracts/...`
  - PLBS (type 2) ⇒ `/assign/contracts/{id}`

## I2 — HTHT + phân tích lợi nhuận HĐNT tính theo giá điều chỉnh (hrm-api)

Thêm 2 hàm trên model `Contract`:
- `usesAllocatedPrice()`: true với type 4 / 5.
- `lineUnitPrice(ContractProductPrice)`: trả `allocated_price`; nếu NULL thì trả `quoted_price`.

`ContractService::usesAllocatedPrice` gọi lại hàm của model.

`ContractSupportAccountingService::getAccountingInfo` (dòng hàng cha):
- `price` = unit × SL.
- `discount_rate` (định mức GG) cũng tính trên unit.

`ContractProfitAnalysisService::productRows`: `$price = lineUnitPrice`.

Dòng dịch vụ (`ContractServiceItem`) không có `allocated_price` nên giữ nguyên.

HĐ bán type 1–3 không đổi.

## I3 — Báo giá NT không đồng bộ ERP

`QuotationService::syncToErpAfterApproval`: thoát ngay khi `is_principle`. Áp cho cả 3 chỗ gọi (TP duyệt cuối / BGĐ duyệt / …).

## I4 — `Contract::detailUrl()`

Type 4 ⇒ `/assign/principle-contracts/{id}`. Khớp `ContractNotificationService::urlOf`: chỉ `isHdnt()`; type 5 giữ `/assign/contracts`.

## M3 — HĐNT không có nút yêu cầu hạch toán DV / CP / VC

`HrmContractServiceAccountingSource::assertBase` ném "Hợp đồng nguyên tắc không yêu cầu hạch toán dịch vụ, chi phí, vận chuyển" khi `isPrinciple()` (type 4–7). Hệ quả:
- `requestFlags` ⇒ cả 3 cờ đều false: `is_can_request_service_accounting`, `is_can_request_cost_accounting`, `is_can_request_shipping_accounting`.
- `assertCanRequest` chặn luôn việc tạo yêu cầu.

## Test BE

File mới `Modules/Assign/Tests/Feature/PrincipleFinalFixTest.php`, 6 ca: **OK (6 tests, 17 assertions)**.
- Đỏ trước khi sửa: 5/6 ca fail.
- Ca sync ERP: ban đầu dùng mock Mockery, nhưng `syncToErpAfterApproval` nuốt exception nên ca vẫn xanh dù chưa sửa. Đã đổi sang ghi lại id được gọi ⇒ đỏ khi chưa sửa, xanh sau khi sửa.

Các ca:
- HTHT:
  - HĐNT (SL 2, niêm yết 1.000.000, điều chỉnh 900.000) ⇒ `price.product` = 1.800.000, `discount_rate.product` = 180.000.
  - HĐ bán ⇒ 2.000.000 / 200.000.
  - `allocated_price` NULL ⇒ 2.000.000.
- Phân tích lợi nhuận:
  - HĐNT ⇒ `price_contract` 900.000, `net_price` 810.000.
  - HĐ bán ⇒ 1.000.000 / 900.000.
- `detailUrl`: type 4 / 1 / 3.
- Cờ yêu cầu hạch toán:
  - HĐNT ⇒ cả 3 false, `assertBase` ném lỗi.
  - Đối chứng HĐ bán cùng điều kiện ⇒ `shipping` true.
- Sync ERP: chỉ báo giá thường được gọi `sync`.

Hồi quy (DB `hrm_erp_rbac_rehearsal`):

| Bộ test | Kết quả | So với baseline |
|---|---|---|
| `--filter Principle Modules/Assign/Tests/Feature` | **OK (97 tests, 545 assertions)** | — |
| `--filter Contract Modules/Assign/Tests` | 663 tests, 7 errors, 2 failures | Xem dưới |
| `--filter Quotation Modules/Assign/Tests` | 4 errors + 3 failures | Trùng đúng 7 ca baseline (`t3-baseline-fails.txt`) |
| Finance `HrmContractServiceAccountingSourceTest` + `ServiceAccountingRequestHrmContractTest` | **OK (9 tests)** | — |

Chi tiết bộ `--filter Contract`:
- 6 errors + 2 failures trùng baseline `t6-contract.txt`: `ContractHthtStepFlowTest` ×7, `ContractProfitAnalysisTest::test_hd_734_doi_chieu_tay`.
- `test_hd_734_doi_chieu_tay` vẫn fail với đúng câu cũ "actual size 13 matches expected size 11" (lệch dữ liệu HĐ 734 thật, có trước I2). Chạy lẻ cả file `ContractProfitAnalysisTest`: 28 tests, chỉ fail đúng ca này.
- Error thứ 7 là `ContractGuaranteeExecutionBaseTest`: test tự sinh `quotation_id = random_int(997000, 997999)` và trùng khoá unique, nên chập chờn. Chạy lẻ lại: **OK (6 tests)**.

## F1 — Popup gia hạn: cảnh báo chưa lưu (hrm-client)

Áp `unsavedModalMixin` cho `PrincipleExtendModal` và `PrincipleExtendReviewModal`, theo skill unsaved-changes (mục modal):
- `V2BaseModal ref="modal"`, `@shown="onUnsavedModalShown"`, `@hide="onUnsavedModalHide"`.
- `unsavedModalRef()` trả `'modal'`.
- Snapshot:
  - `PrincipleExtendModal`: `{ form, fileName }`
  - `PrincipleExtendReviewModal`: `{ reason }`
- Gửi thành công ⇒ gọi `markFormSaved()` trước `close()`.

Đã kiểm trên DOM thật (e2e ca 6):
- Chưa nhập gì ⇒ Hủy đóng thẳng, 0 popup xác nhận.
- Gõ lý do ⇒ Hủy ⇒ hiện popup "Thông tin chưa lưu". Ở lại ⇒ popup gia hạn vẫn mở, `form.reason` còn nguyên.
- Esc ⇒ hỏi lại. Thoát ⇒ đóng popup, 0 request ghi.
- Popup Từ chối: gõ lý do ⇒ Hủy ⇒ hỏi. Ở lại ⇒ textarea giữ chữ. Từ chối thành công ⇒ không hỏi.
- Gia hạn từ ⋮ danh sách: gửi thành công ⇒ popup đóng, 0 popup xác nhận.

## F2 — e2e `principle-contracts.spec.ts`

Tách và thêm ca:
- **"duyet gia han thanh cong"** (tách khỏi ca 6 thành ca riêng):
  - Người duyệt là namdangit: quản lý thật phòng `fx.dept`, có quyền "Duyệt hợp đồng nguyên tắc", cờ BE `is_can_approve_extend` thật.
  - Bấm Duyệt gia hạn ⇒ có popup xác nhận ⇒ về `/assign/principle-contracts`.
  - API trả Có hiệu lực + hạn mới.
  - Dòng danh sách hiện "Có hiệu lực" + hạn mới.
  - 0 thông báo bắn ra.
- **"gia han tu menu ⋮ o danh sach"**:
  - `getRowActions` có `extend`, không có `approve_extend`.
  - Bấm "Gia hạn" ở dòng: icon nếu đang hiện, không thì mở ⋮ rồi chọn.
  - Popup có tiêu đề kèm mã HĐNT; tệp không bắt buộc vì HĐ đã có tệp.
  - Gửi ⇒ POST 200 ⇒ danh sách tải lại ⇒ dòng "Gia hạn chờ duyệt", hạn cũ giữ nguyên.
  - Phòng tạm 999999 ⇒ 0 thông báo.
  - Cuối ca trả HĐNT về trạng thái 6 và phòng thật.

Kết quả chạy trên 3061/8061, `--retries=0`: **10 passed (3.1m)**. Lượt đầu có 1 fail ở bước Esc vì focus không nằm trên popup. Đã sửa e2e: đặt focus vào ô lý do trước khi bấm Esc. Đây không phải lỗi code.

Dọn dữ liệu sau khi chạy: 0 báo giá `E2EHDNT-%`, 0 `hrm_contracts` type 4.

`quotation-principle.spec.ts` (gồm NT-08 mới): **8 passed (1.9m)**.

## F3 — Ô chọn KH 1 dòng với báo giá thường + nhu cầu khách hàng

**Không kiểm được đúng luồng "Lập báo giá từ nhu cầu khách hàng"**, vì luồng này **không có trên nhánh này**:
- Code nằm ở commit `4b004e4c2` "feat(customer-demand): … lập báo giá từ nhu cầu", chỉ có trên nhánh `gop_db-tao-nhu-cau-doc-lap`.
- Đã kiểm bằng `git merge-base --is-ancestor`: commit này không thuộc HEAD lẫn `origin/gop_db`.
- `edit.vue` của nhánh này không có `initFromDemand` / `onDemandPicked`, `CustomerDemandList.vue` không có hành động "Lập báo giá".

Phần đó ngoài phạm vi kiểm trên DB và nhánh này. Lỗi tinker của spec (`meeting_investment_demands.customer_id`) cũng thuộc nhánh kia.

Kiểm thay bằng luồng có thật trên nhánh này: báo giá THƯỜNG tạo độc lập, chọn KH, chọn Nhu cầu khách hàng, Lưu nháp. Dùng probe Playwright (`scratchpad/f3/probe.js`) trên 3061/8061, tài khoản namdangit, KH 41157 `15TPHPAN-340` có nhu cầu 526 Đang theo dõi. Kết quả:
- Nút gạt ở "Báo giá thường".
- Ô KH là picker 1 dòng: giá trị "15TPHPAN-340 - CÔNG TY TNHH XE CƯNG", cao 31px, không còn nút "Đổi khách hàng".
- Chọn KH ⇒ gọi `customer-demand-options` ⇒ trả [526, 361]. Ô Nhu cầu hiện "Gara tổng hợp · … — TPE.MET.KH.26.2172".
- Lưu nháp ⇒ POST 200 "Đã tạo báo giá", gửi `customer_id` 41157 / `customer_demand_id` 526 / `is_principle` 0 ⇒ về danh sách. 0 lỗi console.
- Báo giá vừa tạo (id 8506, BG-2026-06162) cùng 1 dòng `quotation_histories` đã xoá.

**Còn rủi ro khi merge 2 nhánh:**
- `gop_db-tao-nhu-cau-doc-lap` sửa cùng khối KH trong `edit.vue`. Nhánh đó mở màn tạo với KH điền sẵn từ nhu cầu (`initFromDemand`), trong khi nhánh này đổi ô KH sang `V2BasePickerInput` + `customerPickerDisplay`.
- Sau khi merge cần chạy lại `customer-demand-quotation.spec.ts` trên DB có cột `meeting_investment_demands.customer_id` (migration của nhánh kia).
