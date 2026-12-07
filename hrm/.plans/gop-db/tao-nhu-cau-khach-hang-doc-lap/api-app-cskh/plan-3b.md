# Báo giá nhanh cho app + Loại xe báo giá Toyota — Đợt 3b Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Cổng Toyota lưu và bắt buộc **Loại xe** cho báo giá (thay Nhóm ngành) ở cả web lẫn app; khoá bằng test hợp đồng các API báo giá web mà app dùng lại cho báo giá nhanh.

**Architecture:** App dùng lại NGUYÊN API báo giá web (lưu phẳng không nhóm, tìm hàng `master-data/products/product-picker`, gửi duyệt / tự duyệt, đính kèm `files/upload`) — khảo sát 06/12 xác nhận đủ. Việc mới: cột `vehicle_brand_id` + `vehicle_brand_name` (snapshot) trên `quotations`; lưu / tự điền theo nhu cầu; `assertSubmittable` rẽ nhánh theo cổng (`MeetingInvestmentDemand::formVariant()`); form + chi tiết báo giá web đổi ô theo cổng.

**Tech Stack:** Laravel 8 · Nuxt 2 (V2Base*) · PHPUnit trên DB local `db_gop_6_11` · Playwright (node 20).

**Spec:** `../app-cskh-truoc-ban/design.md` (A2, A7, A12) · `../app-cskh-truoc-ban/plan.md` T10–T12 (chốt 06/12). Khảo sát luồng báo giá: báo cáo agent 06/12 (tóm tắt ở mục "Hiện trạng" dưới).

**Repo / nhánh:** hrm-api + hrm-client · `gop_db-tao-nhu-cau-doc-lap` (worktree `websites/wt-tao-nhu-cau-doc-lap`).

## Hiện trạng (khảo sát 06/12)
- Lưu: `POST/PUT assign/quotations` (`QuotationStoreRequest` / `QuotationUpdateRequest` → `QuotationService::create` :51 / `update` :1809). `groups` rỗng ⇒ danh sách phẳng hợp lệ; tổng tiền máy chủ tính (`recomputeTotals`). Hàng ERP: đơn giá + VAT ép theo bảng giá; hàng tạm lấy giá gửi lên. Đổi giảm giá cần quyền `presale.giam_gia_bao_gia.create`.
- Gửi duyệt: `assertSubmittable` QS:3914 — bắt buộc điều khoản thanh toán, người liên hệ (KH tổ chức), **Nhóm ngành (QS:3936)**, địa chỉ giao hàng… ; cấp duyệt `calculateLevel`; cấp 1 tự duyệt.
- `quotations` KHÔNG có cột loại xe; `CustomerDemandOptionResource` không trả loại xe; form web không rẽ nhánh theo cổng. Danh sách + bản in báo giá không hiện Nhóm ngành (chỉ form `pages/assign/quotations/_id/edit.vue:195` và chi tiết `_id/index.vue:126`).

## Global Constraints
- TPE không đổi hành vi (Nhóm ngành giữ nguyên ở form, chi tiết, luật gửi duyệt).
- Toyota = `MeetingInvestmentDemand::formVariant() === 'toyota'` (cấu hình `CUSTOMER_DEMAND_FORM`).
- Danh mục Loại xe: bảng `vehicle_brands` (`status = 1` đang dùng); giá trị đang lưu đã khoá vẫn hiện, 🔒 tự động qua `V2BaseSelect`.
- Câu báo gửi duyệt Toyota: **"Vui lòng chọn loại xe trước khi gửi duyệt."** (khuôn câu Nhóm ngành hiện có).
- Lưu nháp không bắt buộc Loại xe; gửi duyệt mới bắt buộc (như Nhóm ngành).
- Migration: CHỈ `2026_12_08_000001_add_vehicle_brand_to_quotations` (thêm 2 cột nullable + index), chạy lẻ `--path` vào `db_gop_6_11` sau khi user cho phép.
- FE kiểm bằng Playwright đo DOM; chạy lại toàn bộ spec báo giá đang có.

## Review Focus
1. Báo giá có Dự án TKT (TPE): luồng Nhóm ngành theo dự án giữ nguyên.
2. Đổi nhu cầu trên báo giá Toyota: Loại xe tự điền lại theo nhu cầu mới chỉ khi người dùng chưa chọn tay khác (giá trị đang trống hoặc bằng loại xe nhu cầu cũ).
3. Loại xe đã khoá vẫn lưu lại được khi sửa báo giá đang dùng nó; không chọn mới được.
4. Báo giá tổng hợp (`is_summary`) không đổi luật.
5. Cổng TPE gửi `vehicle_brand_id` lên: lưu nhưng không ảnh hưởng luật gửi duyệt.

---

### Task 0: Migration (xin phép chạy)
- Create: `Modules/Assign/Database/Migrations/2026_12_08_000001_add_vehicle_brand_to_quotations.php` — `vehicle_brand_id` unsignedBigInteger nullable index (sau `scope_id`), `vehicle_brand_name` string(255) nullable (snapshot lúc lưu, khuôn nhu cầu).
- [x] `migrate --path=… --pretend --force` → chỉ `ALTER TABLE quotations ADD …`; chạy thật sau khi được phép; `Schema::hasColumn` = true.

### Task 1: BE — lưu Loại xe, tự điền theo nhu cầu, trả về ở chi tiết + ô chọn nhu cầu
**Files:** `QuotationStoreRequest.php`, `QuotationUpdateRequest.php`, `QuotationService.php` (`create`, `update`), `Entities/Quotation.php` (fillable), `Transformers/DetailQuotationResource.php`, `Transformers/ProspectiveProjectResource/CustomerDemandOptionResource.php`. Test: `tests/Feature/CustomerCareApp/QuotationVehicleBrandTest.php`.
- Rule `vehicle_brand_id`: `nullable|integer|exists:vehicle_brands,id` với `status = 1` HOẶC đúng id báo giá đang giữ (khuôn `CustomerDemandWriteRequest:93`).
- Lưu: có `vehicle_brand_id` ⇒ ghi id + tên snapshot; không gửi mà có `customer_demand_id` (đã qua `resolveDemandId`) ⇒ lấy `vehicle_brand_id/name` của nhu cầu; gửi `null` tường minh ⇒ xoá.
- Chi tiết trả `vehicle_brand_id`, `vehicle_brand_name`, `vehicle_brand_is_locked`, `form_variant`. Ô chọn nhu cầu trả `vehicle_brand_id`, `vehicle_brand_name`.
- [x] Test fail trước: `test_store_saves_vehicle_brand_snapshot`; `test_store_fills_vehicle_brand_from_demand`; `test_update_keeps_locked_brand_and_rejects_other_locked`; `test_detail_returns_vehicle_brand_and_variant`; `test_demand_options_return_vehicle_brand`.
- [x] Cài đặt → PASS; chạy lại test báo giá có sẵn trong `Modules/Assign/Tests/Feature/Quotation*` và `tests/Feature/CustomerDemand/QuotationDemandScopeTest.php`, `ProjectQuotationLinkTest.php` → PASS.
- [x] Commit `feat(quotation): lưu Loại xe cho báo giá, tự điền theo nhu cầu`.

### Task 2: BE — gửi duyệt theo cổng
**Files:** `QuotationService::assertSubmittable` (QS:3936). Test: cùng file Task 1.
- Toyota + không dự án + không phải báo giá tổng hợp ⇒ bắt buộc `vehicle_brand_id` (câu ở Global Constraints), KHÔNG bắt buộc `scope_id`. TPE giữ nguyên.
- [x] Test fail trước: `test_toyota_submit_requires_vehicle_brand_not_scope`; `test_tpe_submit_still_requires_scope` (bật / tắt `config('assign.customer_demand_form')` như `StoreUpdateTest`); `test_preview_submit_same_rule` (`/preview-submit`).
- [x] Cài đặt → PASS; chạy lại `QuotationIndustryScopeTest` nếu chạy được trên DB local (test đó cần DB rehearsal — ghi rõ nếu bỏ qua).
- [x] Commit `feat(quotation): cổng Toyota gửi duyệt bắt buộc Loại xe thay Nhóm ngành`.

### Task 3: BE — test hợp đồng API báo giá web mà app dùng
**Files:** Test: `tests/Feature/CustomerCareApp/QuickQuotationContractTest.php` (không sửa code nếu xanh).
- [x] `test_store_flat_lines_without_groups` (KH + nhu cầu + 2 dòng phẳng, `groups` rỗng ⇒ 200, `type = 2`, tổng tiền máy chủ tính đúng `quoted_price × qty − discount + VAT`).
- [x] `test_update_flat_lines_replaces_rows` (gửi lại danh sách ⇒ dòng không gửi bị xoá).
- [x] `test_my_quotations_list_by_creator` (`GET assign/quotations?employee_id=<tôi>&status=1`).
- [x] `test_submit_level_flow` (`calculate-level` rồi `submit` / `self-approve` cho báo giá đủ điều kiện).
- [x] Đỏ ⇒ dừng, báo user (lệch API web là việc ngoài đợt). Commit `test(quotation): khoá hợp đồng API báo giá cho app`.

### Task 4: FE web — form + chi tiết báo giá theo cổng
**Files:** `hrm-client/pages/assign/quotations/_id/edit.vue` (ô :195, `validateForm` :4936, `onDemandPicked` :4079 / `initFromDemand` :4043, payload), `pages/assign/quotations/_id/index.vue` (:126). Cổng lấy từ `form_variant` của chi tiết; màn tạo mới lấy `variant` từ `assign/customer-demands/form-options`.
- Toyota: ô **Loại xe** cùng chỗ, `V2BaseSelect` danh mục `fetchVehicleOptions(store, 'vehicle-brands')` + giá trị đang lưu (khoá ⇒ 🔒), dấu * khi không có dự án, lỗi dưới ô khi gửi duyệt thiếu; chọn nhu cầu tự điền (Review Focus 2). Chi tiết ghi "Loại xe". TPE không đổi.
- [x] Tái hiện trước: Playwright trên cổng Toyota (bật `CUSTOMER_DEMAND_FORM=toyota` cho server API test) — form hiện "Nhóm ngành".
- [x] Sửa → đo DOM: nhãn "Loại xe", số option = số loại xe đang dùng (+ giá trị khoá), chọn nhu cầu ⇒ ô có tên loại xe của nhu cầu, gửi duyệt thiếu ⇒ text lỗi màu đỏ dưới ô; cổng TPE vẫn "Nhóm ngành".
- [x] Bổ sung ca e2e `HRM/e2e/tests/assign/quotation-vehicle-brand.spec.ts`; chạy lại toàn bộ spec báo giá đang có.
- [x] Commit `feat(quotation): form báo giá cổng Toyota dùng Loại xe`.

### Task 5: Tài liệu + chạy toàn bộ
- [x] `artisan test tests/Feature/CustomerCareApp` + các test báo giá + `tests/Feature/CustomerDemand` → PASS; không sót dữ liệu test.
- [x] Bổ sung `api.md` mục 9 "Báo giá nhanh": các API web app dùng (lưu phẳng, tìm hàng + tham số lọc, gửi duyệt / tự duyệt, đính kèm, danh sách báo giá của tôi), điều kiện gửi duyệt theo cổng, khoá cài đặt bộ lọc `quotation_product_picker` (mặc định do app giữ, T11).
- [x] Cập nhật `../app-cskh-truoc-ban/plan.md` + memory.

## Ngoài phạm vi (ghi lại)
- Hợp đồng lập từ báo giá Toyota vẫn hiện "Nhóm ngành" kế thừa (sẽ trống) ở chi tiết HĐ — chưa đổi.
- `calculate-level` không kiểm người gọi; `update / destroy / submit` không đi qua phạm vi xem (chỉ kiểm người tạo) — có sẵn từ trước.

### Checkpoint — 06/12/2026 CODE XONG Đợt 3b
Vừa hoàn thành: Task 1–5 + soát tổng (fable) + sửa C1/I1/I2/I3/minor-1/minor-2.
Commit (CHƯA PUSH, nhánh gop_db-tao-nhu-cau-doc-lap): hrm-api 219851bda · de013ca33 · aca21d21a; hrm-client 3c95cd3e1 · 36fab25cf. Migration `2026_12_08_000001_add_vehicle_brand_to_quotations` đã chạy db_gop_6_11.
Kiểm: PHPUnit QuotationVehicleBrandTest 9/9 + QuickQuotationContractTest 4/4; e2e quotation-vehicle-brand.spec.ts 7/7 (V5/V6/V7 đã chứng minh đỏ trên code cũ).
Lệch plan (ledger-3b.md): bỏ test_preview_submit_same_rule (cùng assertSubmittable); test_submit_level_flow chỉ còn calculate-level (DB local thiếu approval_inbox_items).
Hoãn (minor): lịch sử báo giá chưa ghi Loại xe; 422 Loại xe khoá khi Sửa là 1 câu; FE coi "khoá" theo getAll; HĐ Toyota vẫn ghi Nhóm ngành; calculate-level thiếu kiểm quyền (có sẵn).
Bước tiếp theo: hỏi push 3b; Đợt 4 (TPE_APP).
