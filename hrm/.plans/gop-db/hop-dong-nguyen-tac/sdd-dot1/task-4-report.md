# Task 4 Step 2 — Báo giá NT FE: báo cáo

Status: **DONE_WITH_CONCERNS** — code xong và đã commit, nhưng **CHƯA kiểm trên trình duyệt** vì chưa có server cho nhánh này (cần user cho mở cổng).
Commit hrm-client `9323d24d4` trên nhánh `gop_db-hop-dong-nguyen-tac` (base `a3d0f0a84`), chưa push.
E2E: `HRM/e2e/tests/assign/quotation-principle.spec.ts` (7 ca, CHƯA chạy).

Lưu ý: không có file `task-4-brief.md`. Brief lấy từ `plan.md` mục Task 4, đọc cùng task-4-mockup-report.md, comment đầu file mockup và task-3-report.md.

## File sửa
- `components/QuotationTypeSelect.vue`
  - Thêm lựa chọn `principle` "Báo giá nguyên tắc" (có mô tả Info) vào `QUOTATION_TYPE_OPTIONS`.
  - `quotationTypeFilterParams(filters)` đổi lựa chọn thành tham số BE:
    - thường ⇒ `quotation_type=normal` + `is_principle=0`
    - nguyên tắc ⇒ `quotation_type=normal` + `is_principle=1`
    - tổng ⇒ `summary`, không gửi `is_principle`
  - `PRINCIPLE_QUOTATION_BADGE` (Báo giá NT, #2563EB) là nguồn màu duy nhất cho nhãn này.
- `pages/assign/quotations/index.vue`
  - `fetchData` và `runExport` đều gọi `quotationTypeFilterParams`, nên danh sách và file Excel lọc giống nhau.
  - Cột "Loại báo giá": badge "Báo giá NT" (title lấy `quotation_kind_name`). Thứ tự ưu tiên: Báo giá tổng → NT → type_name.
- `pages/assign/quotations/_id/edit.vue` (create.vue kế thừa file này)
  - Ô đầu lưới:
    - Tạo mới: `V2BaseSegmented` [Báo giá thường | Báo giá nguyên tắc], icon `ri-file-list-3-line` / `ri-file-shield-2-line` như mockup.
    - Sửa: ô Mã kèm badge "Báo giá NT" (`data-testid=q-kind-badge`).
  - BG NT (`isPrinciple` = `item.is_principle`) ẩn:
    - các ô Báo giá mẫu, BOM mẫu, Chọn báo giá đã có, Dự án, BOM tổng hợp;
    - nhóm GG, nhóm Làm tròn và nút Xoá giảm giá trên thanh công cụ (giữ VAT đồng loạt);
    - tab CTKM và panel KM;
    - dòng "III Chi phí" ở Tổng hợp. Dòng này chỉ hiện lại nếu lỡ có dịch vụ `revenue_calculation=0`. Số thứ tự đánh lại I–IV.
  - Đổi tên nhóm B thành "Dịch vụ đi kèm" (computed `serviceSectionTitle`).
  - Loại tiền tệ khoá khi NT.
  - Ô giá bán dòng cha/con: thêm điều kiện `|| isPrinciple` vào `disabled`.
  - Icon Info đầu cột "Giá bán": khuôn skill info-icon-tooltip (`b-popover` + `.info-popover`, `#94a3b8`, 14px), **không** dùng `title` / `v-b-tooltip` như bản mockup. Lý do: CLAUDE.md cấm hai cách đó.
  - Popup thêm hàng: `:hide-manual-create="isPrinciple"` (prop có sẵn) để ẩn nút "Thêm hàng tạm".
  - Khối `principleRuleErrors`: lỗi BE ở các key không có ô riêng (products, service_items, promotions, quotation_discounts, shipping_*, project_id…) hiện cùng lúc ngay trên bảng hàng bằng `.text-small-error`.
  - Ô Khách hàng (mọi báo giá không dự án):
    - Dùng `V2BasePickerInput` (`data-testid=q-customer-picker`); `@open` mở popup `choose-erp-customer` có sẵn.
    - `@clear` gọi `onClearCustomer` (`clearCustomerSnapshot` + đóng form thêm liên hệ + bỏ lỗi).
    - Câu gợi ý chuyển vào `V2BaseFieldHint` cạnh nhãn, nội dung đổi theo loại báo giá.
  - `onQuotationKindChange`. Khi sang NT mà đang có dự án / giảm giá / KM thì hỏi `$confirm` (huỷ ⇒ nút gạt giữ nguyên). Đồng ý thì:
    - `clearProjectOnCreate()`: tách từ nhánh bỏ dự án của `onProjectSelect`, hành vi cũ giữ nguyên.
    - `clearAllDiscountData`, `discountMethod=null`, xoá KM.
    - `forceVndCurrency()`: VNĐ + làm tròn '0'.
    - Hàng tạm **không** tự xoá: BE báo lỗi key products và lỗi hiện trên bảng.
  - Payload:
    - Tạo mới: gửi `is_principle: 0|1`. Cập nhật: không gửi.
    - BG NT: `stripPrincipleDiscountFields` bỏ `promotions`, `quotation_discounts`, `shipping_discount`, `shipping_allocated_discount` và `discount_*` trên từng dòng hàng/dịch vụ; `discount_method=null`. Đã kiểm BE đọc các key này bằng `?? 0` / `array_key_exists` (QuotationService:161-162, 224-227, 2482-2493, 4995-5016) nên bỏ khoá không gây lỗi.
  - `unsavedSnapshotSource` thêm `is_principle`: đổi loại rồi thoát sẽ được hỏi.
  - Sao chép (copy-draft): `applyDetail` lấy `is_principle` của bản gốc (xem Concerns).
- `pages/assign/quotations/_id/index.vue` (Chi tiết)
  - BG NT: ô "Loại báo giá: {quotation_kind_name}" thay ô Dự án (`data-testid=q-kind-readonly`).
  - Bỏ chip "Giảm giá", tab CTKM và panel KM.
  - Nhóm B "Dịch vụ đi kèm", dòng trống "Chưa có dịch vụ".
  - Bỏ dòng III Chi phí khi `chi_phi.truoc_vat = 0`, đánh số lại.

## Đối chiếu mockup (comment đầu file)
| # | Điểm | Code |
|---|---|---|
| 1 | Lọc Loại: thêm lựa chọn, không thêm ô | QUOTATION_TYPE_OPTIONS + quotationTypeFilterParams |
| 2 | Nhãn "Báo giá NT" #2563EB trong cột Loại | index.vue `#cell-quotationType` |
| 3 | Nút gạt ở ô đầu lưới | edit.vue ô đầu |
| 4 | Các phần ẩn | v-if `!isPrinciple` / productTabs / showChiPhiSummaryRow / serviceSectionTitle |
| 5 | Giá bán chỉ đọc + Info | disabled + b-popover |
| 6 | Popup thêm hàng ẩn hàng tạm | hide-manual-create |
| 7 | Khoá VNĐ; ô KH 1 dòng + ⓘ (mọi BG không dự án) | currency disabled, V2BasePickerInput + V2BaseFieldHint |
| 8 | 422 nhiều key hiện cùng lúc | applyServerValidationErrors có sẵn + khối principleRuleErrors |
| 9 | Sửa: badge cạnh mã; Chi tiết: ô Loại thay Dự án | edit.vue / index.vue |
| 10 | Footer không đổi | không đụng |

## Tự kiểm (đã chạy)
- `vue-template-compiler` (mượn từ node_modules của wt-tao-nhu-cau-doc-lap) compile template 4 file: **0 lỗi**. `node --check` phần script (node 20): **OK**. Không có eslint (thư mục kia không có .bin/eslint), nên bỏ bước eslint.
- Grep HTML thô (`<input |<textarea|<select |<button |<label |class="btn |class="form-control`, bỏ V2Base):
  - các dòng **thêm mới**: **rỗng**;
  - toàn file vẫn còn edit.vue 19 / _id/index.vue 2 dòng, bằng đúng số trước khi sửa (`git show HEAD:` cũng ra 19 / 2). Đây là HTML thô có sẵn từ trước (`b-form-select` GG/Làm tròn, nút icon dòng dịch vụ…).
- Grep `vi-VN`: chỉ ra 3 kết quả, đều ở file không đụng tới và là comment hoặc ngày (MeetingInvestmentSurvey, prospective-project-results/format.js, CommentNode). Diff không có `vi-VN`, không có `v-b-tooltip` mới.
- Spec e2e: `npx playwright test … --list` (node 20) dịch được, liệt kê 7 ca. **Chưa chạy.**

## Cần kiểm trên trình duyệt (Playwright, sau khi user cho mở cổng)
Bộ spec đã viết sẵn các phép đo dưới đây. Chạy toàn bộ spec, sau đó chạy lại các spec báo giá cũ (`quotations-*`, `quotation-*`, `customer-demand-quotation`).

Màn tạo mới:
1. Hàng đầu lưới cao ≤ 50px (mockup đo 47px) ở cả 1366 và 1920, với cả loại thường lẫn NT.
2. Ô KH: `input.readOnly`, cao 32px, có kính lúp, không còn nút "Đổi/Chọn khách hàng"; `aria-label` của ⓘ đúng câu theo loại.
3. Sau khi chọn NT:
   - tab chỉ còn [Chi tiết, Tổng hợp theo VAT, Files];
   - thanh công cụ không còn "GG:" và "Làm tròn";
   - lưới không có ô lẻ: số ô % số cột (`gridTemplateColumns`) = 0;
   - `select.disabled` của Loại tiền tệ = true, hiển thị VNĐ;
   - Tổng hợp còn I Hàng hoá · II Dịch vụ · III Chi phí vận chuyển · IV Tổng.

Màn Sửa (giả lập NT):
4. Mọi ô Giá bán `disabled`, có icon Info, không có cột GG.
5. Badge "Báo giá NT" màu `rgb(37, 99, 235)`, cao khoảng 25px, nằm trong ô "Mã báo giá".
6. PUT khi Lưu nháp: không có `promotions`, `quotation_discounts`, `shipping_*discount`, `discount_*` của dòng, `is_principle`.

Luồng lỗi 422:
7. POST có `is_principle=1`. Câu "Chỉ nhân viên phụ trách đại lý…" màu `rgb(255,0,0)` nằm dưới ô KH, ô KH có `.is-invalid`.

Danh sách:
8. Tham số request đúng cho cả 3 lựa chọn của ô lọc Loại.
9. Badge NT màu `rgb(37,99,235)`.

Màn Chi tiết:
10. Số ô lưới bằng số ô của báo giá thường, có ô Loại báo giá.

Đo thêm bằng tay:
- Đo lại tooltip ⓘ và popover giá bán không bị cắt ở 1366.
- Kiểm `$confirm` khi đang có dự án mà chuyển sang NT.

## Spec e2e — cách làm khác brief
- Đăng nhập bằng **JWT mint qua tinker** (namdangit + 1 NV phụ trách đại lý cho ca có quyền), không dùng `.auth/user.json`. Lý do:
  - ca phân quyền cần token của người thứ 2;
  - user.json từng bị 401 (progress.md).
  - Khuôn này theo customer-demand-create.spec.ts.
- DB rehearsal chưa có báo giá NT nào, nên NT-03, NT-07 và badge ở NT-06 **giả lập** bằng route.fulfill: sửa response chi tiết/danh sách của một báo giá thật. Ở các ca giả lập, mọi request ghi đều bị chặn (418).
- NT-04 và NT-05 gọi BE thật nhưng luôn ra 422, không ghi DB:
  - luật đại lý nằm ở FormRequest;
  - NT-05 cố ý kèm `shipping_discount > 0`, kể cả lượt của NV có quyền.
- Ô lọc "Loại báo giá" phải đang hiện trong bộ lọc (cài đặt bộ lọc theo user). Nếu bị tắt thì NT-06 fail kèm câu báo rõ.

## Concerns
1. **Màu badge hard-code ở FE** (#2563EB, trong `PRINCIPLE_QUOTATION_BADGE`), trái quy tắc "màu do BE trả".
   - BE Task 3 chỉ trả `quotation_kind_name`, không trả màu.
   - Cách làm hiện tại giống badge "Báo giá tổng" có sẵn (#0EA5E9 cũng hard-code).
   - Muốn đúng chuẩn thì BE thêm `quotation_kind_color`. Cần quyết định.
2. Popup "Thêm dịch vụ" vẫn liệt kê cả **chi phí khác** (revenue_calculation=0).
   - Mockup ghi "popup chỉ còn dịch vụ", nhưng muốn lọc thì phải sửa component dùng chung `CostCatalogPanel` / `QuotationProductSearchModal`. CLAUDE.md yêu cầu hỏi trước khi sửa hàm dùng chung, nên chưa làm.
   - BE cũng không chặn. Hiện dòng III Chi phí tự hiện lại nếu có.
3. Popup chọn KH **không lọc** theo NV phụ trách đại lý: người lập vẫn chọn được KH bất kỳ, BE trả 422 lúc lưu. Lọc sẵn cần BE thêm tham số cho `assign/customers`.
4. Sao chép báo giá NT (copy-draft) ở FE mang theo cờ NT, vì `applyDetail` lấy `is_principle` của bản gốc nên POST gửi `is_principle=1` và đi qua luật NT. Trong khi đó `copy()` phía BE (minor deferred ở Task 3) tạo ra báo giá thường. Hai đường đang lệch nhau, cần chốt một hướng.
5. Import Excel và "Dữ liệu mẫu" vẫn mở với BG NT. Hai đường này có thể đưa hàng tạm vào; BE chặn bằng lỗi products, lỗi hiện trên bảng.
6. Gửi duyệt (strict) vẫn validate ở FE trước, nên lỗi đại lý chỉ hiện sau khi các ô bắt buộc ở FE đã đủ. Đây là hành vi sẵn có của form, không đổi. Lưu nháp thì báo đồng thời mọi key BE trả.
7. Câu lỗi BE là "Chỉ nhân viên phụ trách đại lý của khách hàng mới được lập báo giá nguyên tắc.", khác câu trong mockup C ("Bạn không phải NV phụ trách đại lý của khách hàng này."). FE hiện nguyên câu BE trả.

---

## Fix round 1 (sau review) — commit hrm-client `02339bbb1`
- **I1 (e2e NT-03):** response giả lập được chèn thêm 1 dòng hàng TẠM cấp cha bằng `withTempRow`. Dòng này nhân bản từ dòng cha đầu, `erp_product_id=null`, tên "E2E dòng hàng tạm NT-03". Ca chạy 2 lượt trên cùng báo giá:
  - Đối chứng: báo giá thường + dòng tạm ⇒ ô Giá bán của dòng tạm phải `disabled=false`.
  - BG NT + dòng tạm ⇒ cùng ô đó phải `disabled=true`. Chỉ điều kiện `|| isPrinciple` mới khoá được dòng này.
  - Thêm helper `priceCellOfRow`. `mockPrincipleDetail` nhận `{ principle, tempRow }` và trả hàm gỡ route.
- **I2 (e2e NT-04):**
  - Response POST có `data.id` ⇒ ghi vào `createdQuotationIds` rồi FAIL ngay, câu báo nêu rõ id.
  - `test.afterAll` mới:
    - quét thêm qua tinker các BG NT do namdangit tạo cho KH test kể từ mốc `now()` lúc beforeAll;
    - xoá từng bản ghi bằng `DELETE /api/v1/assign/quotations/{id}`, log status, xoá không được thì in "XOÁ TAY".
- **Minor:**
  - Đưa comment của `resetProjectSelection` về đúng chỗ.
  - `onClearCustomer` xoá luôn `contactList`.
- **Màu badge (theo quyết định của controller):**
  - `PRINCIPLE_QUOTATION_BADGE` bỏ `color`.
  - Badge NT (danh sách + màn Sửa) và badge Báo giá tổng (danh sách, trước đây hard-code #0EA5E9) đều dùng `item.quotation_kind_color || item.type_color`.
  - hrm-api HEAD (`c72c5fe6d`) lúc tôi đọc **chưa có** trường `quotation_kind_color`, nên FE dùng đúng tên controller đưa. Nếu BE đặt tên khác thì phải đổi ở 3 chỗ: index.vue (2 badge) và edit.vue (badge cạnh mã).
  - E2E NT-03/NT-06 giả lập `quotation_kind_color: '#2563EB'` như BE sẽ trả.
- **Không đụng** popup "Thêm dịch vụ" (chờ user).
- **Tự kiểm:**
  - vue-template-compiler 0 lỗi, `node --check` OK;
  - không còn `#2563EB` / `#0EA5E9` trong 3 file đã sửa;
  - các dòng thêm mới không có HTML thô, không có `vi-VN`;
  - `playwright --list` liệt kê đủ 7 ca. Vẫn **chưa chạy** e2e.

---

## Browser verification (03/12, server tạm :3061 / :8061, DB hrm_erp_rbac_rehearsal)
Commit sửa thêm: hrm-client `f13ed0e96` (chỉ `pages/assign/quotations/_id/edit.vue`, add theo đúng đường dẫn). Spec e2e sửa tại chỗ (nằm ngoài git).

### E2E
- **`quotation-principle.spec.ts`: `7 passed (1.8m)`**, chạy riêng.
  - Chạy cùng cả bộ cũng ra 7/7 ✓.
  - Trước đó có 3 vòng đỏ, đã sửa (xem mục Sửa).
- **Cả bộ `quotation`** (47 ca, config tạm trong scratchpad, cả 2 token mint mới cho origin :3061): **`3 failed · 3 did not run · 41 passed (12.5m)`**.
  - Cả 3 ca hỏng và 3 ca không chạy đều do **môi trường**, không do thay đổi của mình:
    1. `customer-demand-quotation` ca 1 hỏng ở beforeAll, kéo theo ca 2–4 "did not run". Tinker dựng fixture báo `Unknown column 'customer_id' in meeting_investment_demands`, tức DB rehearsal chưa có migration của feature "tạo nhu cầu độc lập" (feature đó chưa có trên nhánh này). Ca chưa tới được màn báo giá.
    2. `quotation-unit-select` và `quotation-unit-select-nocost` hỏng: fixture đọc từ `.auth/api.json`, provision trên DB của :8000 (quotation 578/579, employee 1710/1711). Đã tra bằng tinker: trên rehearsal **không có** các id này, nên màn Sửa không có bảng hàng.
  - Hai spec dùng màn tạo mới / ô Khách hàng sau đổi PickerInput đều xanh: `quotations-dong-nhat` (22/22, gồm QD-POP2 màn tạo + QD-C7 sửa chưa lưu) và `quotations-promotion-tab` (7/7, gồm T7 lưới 3 cột).
  - `customer-demand-quotation` có điền sẵn KH ở màn tạo nhưng **chưa chạy được** (lý do ở mục 1): còn nợ, cần DB có cột đó.

### Số đo DOM (Playwright, đo từ DOM)
- Hàng đầu lưới Thông tin chung: **47px ở cả 1366 và 1920**, với cả báo giá thường lẫn NT. Hàng có 3 ô; nút gạt cao 34px.
- Lưới không có ô lẻ:
  - Tạo thường: 20 ô / 3 cột (ô Sao chép span2 không có mặt).
  - Tạo NT: 15 ô.
  - Chi tiết thường và chi tiết NT đều 19 ô, quy đổi 21 slot (Ghi chú trải đủ hàng). Riêng chi tiết NT: ô "Dự án" thay bằng "Loại báo giá".
- Ô chọn KH:
  - Cao **31px**, bằng các `V2BaseInput sm` khác trong lưới (Email / Địa chỉ giao hàng / Giao hàng / Bảo hành đều 31px; select2 32px — chênh lệch này có từ trước).
  - Có `readOnly` và kính lúp.
  - Tên dài: `scrollWidth > clientWidth`, `text-overflow: ellipsis`, `title` = cả chuỗi.
  - Bấm × ⇒ `customer_id=null`, tên rỗng, `contactList=0`, nhu cầu KH = null, nút × biến mất.
- Tooltip ⓘ ô KH ở 1366: nằm trong khung nhìn, x 426–766, y 78–143.
- Popover Info cột Giá bán (màn Sửa NT giả lập, 1366):
  - Hiện, nằm trong khung nhìn (x 505–919, y 518–558).
  - z-index 10000, `elementFromPoint` ra chính popover, tức không bị bảng che.
- `$confirm` khi gạt sang NT lúc đang có GG mặt hàng:
  - Bấm **Hủy**: nút gạt giữ "Báo giá thường" (aria-checked, thumb translateX 2px), nhóm GG còn, popup đóng.
  - Bấm **Xác nhận**: chuyển NT, nhóm GG ẩn.
- Lỗi 422 nhiều key (POST giả 422 gồm customer_id + products + shipping_discount + scope_id): mỗi câu hiện **đúng 1 lần**, cùng lúc. Câu products / shipping nằm trong khối `q-principle-errors`, câu customer / scope dưới ô tương ứng. Không trùng với chỗ hiển thị lỗi có sẵn.
- NT-03:
  - Dòng hàng tạm: báo giá thường `disabled=false`, NT `disabled=true`.
  - Badge cạnh mã `rgb(37,99,235)`, cao 25px.
  - PUT không có khoá KM / giảm giá.
- NT-04 (BE thật): 422 chỉ có key `customer_id`. Câu đỏ `rgb(255,0,0)` dưới ô KH, ô có `is-invalid`.
- NT-05: NV phụ trách đại lý 601 qua bước validate (chỉ còn `shipping_discount`). NV 412 bị chặn 423 "Có hàng giữ quá hạn!" (guard due-config, không liên quan) nên spec tự bỏ qua NV đó.

### Sửa
1. **Lỗi thật (FE)** `forceVndCurrency`: danh mục tiền tệ nạp nền.
   - Trên server dev đơn luồng, `bom-lists/currencies` về sau khoảng 17s. Nếu gạt sang NT trước lúc đó thì bỏ qua không ép VNĐ.
   - Sửa: gắn vào `_currenciesReady` để ép lại khi danh mục về.
   - Trường hợp ô trống thì `applyDefaultVndCurrency` vốn đã lấp, nhưng thêm nhánh này cho chắc.
2. **Spec:**
   - `openCreate` chờ ô Loại tiền tệ hiện VNĐ.
   - NT-05b thử lần lượt tối đa 15 NV phụ trách đại lý, bỏ NV bị chặn trước bước validate.
   - NT-06 tự mở "Tìm kiếm nâng cao" khi panel đang thu gọn, cuối ca "Làm mới" bộ lọc.
   - Thêm `afterEach` gỡ route (`unrouteAll ignoreErrors`).
3. **⚠️ Bỏ phần quét dọn theo dấu trong afterAll (đã thêm ở fix round 1).**
   - Lượt chạy thử, phép quét (namdangit + KH test + is_principle + created_at ≥ mốc) đã vớ phải báo giá **7981 "E2EHDNT-fde615"** — fixture của spec HĐNT chạy song song, cùng KH, cùng user.
   - DELETE trả 422 nên **không bị xoá**; sau đó chính spec kia đã tự dọn 7981.
   - Nay afterAll chỉ xoá id bắt được từ response của chính spec này.

### Dọn dữ liệu
- Tinker: `quotations` tạo từ 20:30 = 0, `meeting_investment_demands` tạo từ 21:00 = 0. Không còn dữ liệu nào do mình tạo.
- Token / config tạm nằm ở scratchpad (`e2e3061/`, `pw/`), không đụng `e2e/.auth` của team.
- Không đụng server :3061/:8061, :3000/:8000.

### Còn nợ
- `customer-demand-quotation` (điền sẵn KH ở màn tạo, ô KH mới) chưa chạy được trên rehearsal vì thiếu cột.
- Popup "Thêm dịch vụ" (chờ user).
- Lọc KH theo NV phụ trách đại lý trong popup chọn KH.

---

## Fix round 2 — commit hrm-client `906e54723`
- **Lỗi controller tìm ra ở `f13ed0e96`:** `forceVndCurrency()` không tìm thấy VNĐ là tự hẹn chạy lại qua `_currenciesReady.then(...)`. Nếu danh mục tiền tệ đã nạp xong (promise đã resolve) mà không có VNĐ, hoặc nạp lỗi nên danh mục rỗng, thì mỗi lần chạy lại lại hẹn tiếp ⇒ microtask lặp vô hạn, treo trang.
- **Sửa:** thêm tham số `forceVndCurrency(retried = false)`. Chỉ hẹn chạy lại khi đủ cả 3 điều kiện: `!retried`, danh mục **chưa có** (`currencyOptions` rỗng) và có `_currenciesReady`. Lần chạy lại gọi `forceVndCurrency(true)`, nên tối đa chạy lại 1 lần. Danh mục đã nạp mà không có VNĐ thì dừng; BE vẫn chặn bằng key `currency_id`.
- Commit chỉ gồm `pages/assign/quotations/_id/edit.vue`.
- **Kiểm:** compile template 0 lỗi, `node --check` OK. Chạy lại `quotation-principle.spec.ts` trên :3061/:8061: **`7 passed (2.3m)`**.
