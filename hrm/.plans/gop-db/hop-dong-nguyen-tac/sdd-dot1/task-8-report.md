# Task 8 — HĐNT FE (danh sách, form, chi tiết, gia hạn): báo cáo

Trạng thái: **XONG Step 2 + Step 3**. Commit hrm-client `46a488d37`, nhánh gop_db-hop-dong-nguyen-tac, chưa push.
Không sửa hrm-api. Không dùng git stash. Không khởi động lại server :3061 / :8061.

## File
Mới:
- `pages/assign/principle-contracts/index.vue`, `create.vue`, `_id/index.vue`, `_id/edit.vue`, `_id/support-accounting.vue`.
  Đây là vỏ mỏng: `extends` màn HĐ bán + `props.contractType` mặc định 4.
  - Có thêm màn Duyệt, vì bước TP / BGĐ của HĐNT đi qua màn HTHT như HĐ bán.
- `pages/assign/contracts/components/PrincipleExtendModal.vue`: popup Gia hạn (V2BaseModal).
- `pages/assign/contracts/components/PrincipleExtendReviewModal.vue`: popup Từ chối gia hạn, lý do bắt buộc.
- e2e `HRM/e2e/tests/assign/principle-contracts.spec.ts`.

Sửa:
- `pages/assign/contracts/index.vue`, `_id/index.vue`, `_id/edit.vue`, `_id/support-accounting.vue`.
  - Thêm prop `contractType` (mặc định 1 ⇒ HĐ bán giữ y cũ).
  - Rẽ nhánh theo `isPrinciple`.
- `components/approval/LegalNotesPanel.vue`, `ContractHthtTab.vue`, `ContractProfitTab.vue`: gắn `type=4` vào URL khi HĐ là type 4.
- `ContractPrintModal.vue`:
  - Gửi `type=4` cho print-data.
  - HĐNT không có mục "In biên bản giao nhận".
- `ContractQuotationSearchModal.vue`: prop `principle` ⇒ `is_principle=1`, tiêu đề "Chọn báo giá nguyên tắc trúng thầu".
- `utils/contract-link.js`:
  - Thêm `HRM_CONTRACT_TYPE_HDNT`, `isPrincipleContract`, `contractBasePath`, `withContractType`.
  - `hrmContractPath(id, 4)` ⇒ `/assign/principle-contracts/{id}`.
- `components/modal/CatalogHistoryModal.vue`: thêm prop `params` truyền xuống SystemInfoSection. Mặc định `{}` nên không đổi hành vi cũ.
- `components/subsystem-menu/sale-hub.js`: "Danh sách HĐNT" ⇒ `/assign/principle-contracts`.
- `utils/notificationIcon.js`: `HDNT` (icon hợp đồng, màu nhóm giá).
  - Bấm thông báo đi theo `data.url` có sẵn (BasicSubsystem → markAsRead → `$router.push(url)`), nên không cần handler riêng theo type.

## Mockup → code
- **A — Danh sách**
  - Lọc: Công ty…Người tạo · Khách hàng · Trạng thái (11 trạng thái HĐNT, có 21) · Bảng giá · Ngày ký · Ngày hiệu lực · **Hạn đến ngày** · Ngày tạo · Người duyệt · Hàng hoá.
  - Cột: có "Hạn đến ngày"; bỏ Ngày hết hiệu lực và 3 cột giá trị.
  - Request luôn kèm `type=4`; khoá cấu hình cột và localStorage riêng.
  - Hành động: Sửa · Xóa · Duyệt · Duyệt gia hạn (điều hướng) · Gia hạn (popup) · Xem HTHT · In · Lịch sử.
  - Bỏ: Thanh lý, PLBS/PLG, YCXH, YC hạch toán.
- **B1 — Form**
  - Cảnh báo `principle_conflicts` bằng V2BaseWarningList.
  - Lưới Thông tin 8 ô (đo được 8): Ngày hiệu lực "(theo ngày ký)", Hạn đến ngày *. Ẩn ĐK hiệu lực, ngày hết hạn, thời hạn và mốc.
  - 5 tab: Chi tiết · Thực hiện · Điều khoản · Mẫu in · Đính kèm.
  - Bảng 11 cột (Giá niêm yết · **Giá điều chỉnh** V2BaseCurrencyInput ở dòng cha + ⓘ V2BaseFieldHint · Thành tiền = SL × giá điều chỉnh · VAT).
  - Dòng khác niêm yết: `text-warning font-weight-bold` + tooltip, giống mockup.
  - Nhóm B đặt tên "B — Dịch vụ đi kèm" (user chốt giữ). Bỏ ô "Giảm giá".
  - **Không có Thưởng NVKD** (ở form lẫn chi tiết, user chốt).
- **B2 — Tab Điều khoản**: lưới Hạn mức tín dụng (tiền) · Thời gian thanh toán (4 lựa chọn ERP) · Hạn thanh toán (ngày) · **Được thanh toán chậm**.
  - "Được thanh toán chậm" là select số lần "Không cho phép / 1–5 lần", id dạng chuỗi.
  - Nội dung điều khoản: V2BaseTextarea cả hàng.
  - Ẩn / hiện theo ERP: "Thanh toán ngay" ⇒ ẩn Hạn thanh toán; chỉ "gối đầu" mới có số lần chậm.
  - Chi tiết hiện `*****` cho hạn mức khi ẩn giá.
- **C — Gửi duyệt**: FE kiểm Hạn đến ngày (bắt buộc, sau hôm nay), số lần chậm (khi gối đầu) và mẫu in **cùng một lượt**, với cùng câu chữ của BE. Payload HĐNT gồm:
  - `type:4` (lúc lập);
  - `process_payments:[]`, `delivery_batches:[]`, `promotions:[]`;
  - `need_install:0`, `sales_bonus:null`;
  - `line_adjustments.*.allocated_price`.
- **D / F — Chi tiết**
  - Nút Gia hạn (`is_can_extend`).
  - Duyệt gia hạn (`is_can_approve_extend`, hỏi lại bằng `$confirm`) · In · Từ chối (danger, title "Từ chối gia hạn") · Quay lại.
  - V2BaseHighlightNote "Đề nghị gia hạn đến … — chờ duyệt" kèm lý do. Có alert "Gia hạn bị từ chối: …".
  - FE ẩn các nút YCXH, Thanh lý, Bảo lãnh, Mốc, YC hạch toán khi là HĐNT. Ẩn tab Xuất hàng / Giao hàng / KM / Phụ lục.
- **E — Popup Gia hạn**: Hạn đến ngày mới * · Lý do · Tệp (bắt buộc khi HĐ chưa có tệp). Footer [Gửi gia hạn] → [Hủy].
- **F2 — Popup Từ chối**: Lý do * ("Vui lòng nhập lý do từ chối"). Footer [Từ chối] danger → [Hủy].
- **G — Lịch sử**: dùng chung CatalogHistoryModal, kèm `params {type:4}`.

## Số đo DOM (Playwright, 1440×900, DB rehearsal)
- Form: thead 11 ô đúng thứ tự mockup · 5 tab (goods, impl, terms, print, files) · lưới Thông tin 8 ô.
  - `.hd-paysum` không có "Thưởng NVKD" · có 1 dòng "B — Dịch vụ đi kèm".
- Giá điều chỉnh khác niêm yết: ô nhập màu `rgb(247,184,75)` (text-warning của theme, đúng mockup), font-weight 700.
  - Thành tiền dòng = SL × giá mới; TỔNG giảm đúng 1000 × SL.
  - BE `total_after_vat` sau Lưu nháp bằng TỔNG FE.
- Gửi duyệt thiếu: 3 lỗi hiện cùng lúc (Hạn đến ngày "Bắt buộc phải nhập", mẫu "Vui lòng chọn mẫu hợp đồng", số lần chậm). Tab đỏ: `['print','terms']`. 0 request ghi.
- Popup Gia hạn: modal 500×497 tại (470,28), nút Gửi cao 32px.
  - Bấm Gửi khi trống ⇒ 2 lỗi cùng lúc, 0 request.
  - Nút Từ chối nền `rgb(220,38,38)`.
- Màn Duyệt HĐNT: dải BGĐ có "Có hàng điều chỉnh giá"; có "Chuyển duyệt BGĐ", **không** có nút Duyệt. Mọi GET HĐ/HTHT đều có `type=4`.
- Danh sách: link mã ⇒ `/assign/principle-contracts/{id}`. Lọc hạn gửi `until_date_from/to` + `type=4`.

## e2e
`principle-contracts.spec.ts` (7 ca, chạy với `--retries=0`). Kết quả: **`7 passed (3.2m)`**.
1. lap HDNT tu bao gia NT
2. gia dieu chinh doi tong
3. gui duyet thieu han bao loi dong thoi
4. lech gia hien Chuyen duyet BGD
5. TP khong quyen DHNT khong thay nut Duyet
6. gia han -> cho duyet -> tu choi ve Co hieu luc
7. HDNT khong hien o danh sach HD ban

Dữ liệu test:
- Báo giá NT Trúng thầu dựng bằng trait `BuildsBomQuotation`, mã `E2EHDNT-…`. Hàng ERP chọn loại đã có hệ số DSTC nên **không sửa danh mục DSTC**.
- HĐNT lập thật qua UI.
- Trạng thái 2 / 6 đặt bằng UPDATE dòng test.
- Gửi gia hạn thật với phòng tạm 999999, không ai quản lý ⇒ BE không có người nhận.
  - Đồng thời kiểm được: người duyệt có quyền nhưng ngoài phòng thì không thấy Duyệt gia hạn.
- Từ chối thật do chính người lập bấm ⇒ BE bỏ qua người thao tác. Đếm `notifications` trước / sau bằng nhau ⇒ **0 thông báo bắn ra**.
- afterAll dọn hết: đã kiểm còn 0 báo giá E2EHDNT, 0 hrm_contracts type 4, 0 bom_lists BGTC-.

Ca 5 gồm 2 phần:
- (a) **Giả lập cờ** `is_can_approve=false` trong response. DB rehearsal không có TP nào có quyền duyệt HĐ bán, thiếu quyền NT mà vẫn quản lý phòng 111: đã dò bằng tinker, 2 người tpOnly đều không quản lý 111 và không có quyền xem. Luật BE đã phủ ở `PrincipleContractApproveTest`.
- (b) Tài khoản thật không có quyền xem: API trả 403. UI bị chặn ở tầng menu ("Tính năng đang phát triển"), không lộ mã HĐNT, không có nút thao tác.

**HĐ bán `contracts-*`** (169 ca):
- Lệnh chuẩn `--project=chromium` trên :3061 bị lỗi hàng loạt (21 failed) vì `.auth/user.json` giữ token của origin :3000. Chạy lại bằng config tạm trong scratchpad (storageState origin :3061, giống cách làm ở Task 4): **`9 failed · 10 skipped · 50 did not run · 100 passed (16.5m)`**.
- Chạy bổ sung các ca "did not run" (bỏ các ca hỏng sẵn có): `38 passed · 2 failed` rồi `36 passed · 1 failed · 18 did not run`.
- Các ca fail đều không do task này:
  - F12, F16, F33 (approval-flow): spec chờ người lập HĐ Không duyệt chỉ thấy tab "Bản in", trong khi code hiện hành (chốt 21/11, không sửa ở task này) cho thấy cả tab HTHT.
  - DLV-1: popup đợt giao không còn `.cdb-take-all`.
  - P24-M2: không còn `.hd-tpl-readonly`.
  - EX-1: HĐ 734 thật đang ở trạng thái 19 nên có tab Xuất hàng. EX-2 hỏng ở ContractExportTab, file không đụng tới.
  - EXP-1 (regulation-config) và S5 (YC hạch toán) là màn khác.
  - P23-L1: cần TEST_PASSWORD.
  - HIS-2: `getByText('Lịch sử').last()` bắt nhầm chữ ẩn ở dòng 4 (ảnh chụp cho thấy menu ⋮ có "Lịch sử").
  - E422-1: chạy lại thì pass (cuộn chậm).
- Probe màn chi tiết / sửa HĐ bán 10503: tab và 15 cột giữ nguyên như trước.

## BE còn thiếu (báo, chưa sửa)
1. API danh sách không trả `price_type_id/name` ⇒ chưa có cột "Bảng giá" của mockup (lọc Bảng giá thì có).
2. `ExportColumnRegistry['contracts']` thiếu `until_date_text` ⇒ xuất Excel HĐNT chưa có cột Hạn đến ngày.
3. `need_install` vẫn `required` với HĐNT dù HĐNT không có tab Giao hàng ⇒ FE tạm gửi 0.
4. BE không bắt `payment_method` / `duration_payment_day` lúc gửi duyệt, trong khi mockup / ERP đánh * ⇒ FE chỉ đánh * cho "Được thanh toán chậm", là ô BE có bắt.
5. `is_can_liquidate` vẫn có thể true với HĐNT (task-6 đã ghi) ⇒ FE ẩn.
6. Detail chưa trả người gửi gia hạn ⇒ ghi chú F chỉ có hạn + lý do.
7. pendingApproval / Trung tâm phê duyệt chưa có HĐNT ⇒ người duyệt vào từ thông báo hoặc danh sách HĐNT.

## Lưu ý
- **Cài đặt phân hệ**: trên rehearsal, nhóm cha `sale::Bán hàng::Hợp đồng nguyên tắc bán hàng` đang bị ẩn ⇒ mục mới "Danh sách HĐNT" tự ẩn theo nhóm cha với người không thuộc "xem đầy đủ".
  - Khi deploy prod cần kiểm key nhóm cha này (hoặc key `…::Danh sách HĐNT`) vẫn đang tắt.
- TPE_APP chưa khai icon `HDNT` (ngoài phạm vi). `HDB` cũng chưa có trong `notificationIcon.js` của web (có sẵn từ trước).
- Màn Duyệt HĐNT dùng lại HTHT của HĐ bán: mới kiểm hiện dải BGĐ + Chuyển duyệt, **chưa chạy thật** Duyệt / Chuyển BGĐ cho HĐNT, vì sẽ bắn thông báo cho TP thật trên rehearsal.
- Chạy e2e trên :3061 cần `BASE_URL/API_BASE/API_REPO` như trong đầu spec. Spec tự mint token nên không phụ thuộc `.auth`.

## Fix round 1 (commit hrm-client 51f50f8df)

**Các mục sửa**

- **I1 — Gửi duyệt HĐNT** (`edit.vue` validateForm): kiểm cùng bộ điều kiện với BE Follow-up 3, trong **một lượt** với mẫu in.
  - Các ô kiểm, khoá lỗi trùng khoá BE, câu "Bắt buộc phải nhập":
    - `until_date` (sau hôm nay)
    - `payment_method` (1–4)
    - `payment_method_content`
    - `duration_payment_day` (khi Thời gian TT = 1/2/4)
    - `payment_slow_limit` (khi = 2; giá trị 0 hợp lệ)
  - Dấu `*`:
    - Luôn có: Thời gian TT, Nội dung điều khoản (V2BaseLabel required).
    - Theo điều kiện: Hạn TT có `*` khi 1/2/4; Được thanh toán chậm chỉ hiện khi gối đầu và có `*`.
  - Lưu nháp vẫn nới bắt buộc, chỉ chặn định dạng: Hạn TT phải là số nguyên 0–31, quá thì báo "Không được lớn hơn 31.".
- **I2** — `canPrintContract` trả false cho type 4 khi `hide_price`. Danh sách (⋮) và footer chi tiết dùng chung hàm này.
- **I3** — Duyệt gia hạn (`$confirm`) / Từ chối gia hạn xong thì `goToList()`: về danh sách HĐNT, hoặc về hàng chờ HĐNT nếu vào từ `?from=pending-approval`.

**Nối BE Follow-up 3**

- Cột "Bảng giá" lấy từ `price_type_name`.
- Xuất Excel dùng màn cột `principle_contracts`: Mã HĐNT, Mã BG, KH, Bảng giá, Ngày ký, Ngày hiệu lực, Hạn đến ngày, Giá trị, Trạng thái, Người tạo/cập nhật.
- Không gửi `need_install` cho HĐNT.
- Thêm màn **HĐNT chờ duyệt** `/assign/principle-contracts/pending-approval`:
  - Vỏ mỏng extends màn HĐ chờ duyệt, `contractType=4` ⇒ gọi `pending-approval(+export)?type=4`.
  - Link vào chi tiết HĐNT kèm `from=pending-approval`; FE tự suy đường dẫn vì BE `detail_url` chưa rẽ type 4.
  - Duyệt từ màn này sẽ sang màn Duyệt HĐNT.
- Menu Phê Duyệt › HĐ Nguyên tắc › "HĐNT chờ duyệt": codes = duyệt HĐNT | Pháp chế | BGĐ.
  - Khi deploy cần giữ TẮT ở Cài đặt phân hệ. Trên rehearsal key `sale::Phê Duyệt::HĐ Nguyên tắc` đang ẩn.
- Minor: `openExtend` ở danh sách báo lỗi (toast) với lỗi khác 403, không nuốt im lặng.

**e2e `principle-contracts.spec.ts`: `8 passed (2.5m)`** (`--retries=0`, chạy trên 3061/8061, dữ liệu test dọn về 0)

Các ca thêm hoặc sửa:
- Ca 1: payload không còn `need_install`.
- Ca 3: gối đầu thiếu Hạn TT + số lần chậm + nội dung, cùng thiếu hạn + mẫu in ⇒ mọi lỗi hiện cùng lúc. Kiểm thêm:
  - Đo dấu `*`: `.hd-pay-method .ff__req` = 1, `.v2-label__required` của Nội dung = 1, Hạn TT = 1, chậm trả = 1.
  - Chưa chọn Thời gian TT ⇒ lỗi ô đó, Hạn TT không có `*`, chậm trả ẩn.
  - Theo tháng + Hạn TT 32 ⇒ Lưu nháp báo "Không được lớn hơn 31.".
  - 0 request ghi.
- Ca 4: hàng chờ duyệt HĐNT:
  - Request có `type=4` và có HĐNT này; link `/assign/principle-contracts/{id}?from=pending-approval`.
  - Hàng chờ HĐ bán (không type) không có HĐNT.
- Ca 6:
  - Từ chối gia hạn ⇒ về `/assign/principle-contracts`, mở lại thấy dải lý do.
  - Lần 2 gửi gia hạn đến +120 ngày rồi Duyệt gia hạn: popup xác nhận nêu ngày ⇒ POST 200 ⇒ về danh sách, BE `Có hiệu lực` + `until_date` mới.
  - Số thông báo không đổi.
- Ca 7 mới — "HDNT an gia khong co nut In": giả lập `hide_price` trong response.
  - Chi tiết: có nút Lịch sử, `.hd-btn-print` = 0.
  - Danh sách: tập hành động hiện có `history`, không có `print`; không có phần tử title "In hợp đồng" trong dòng.
- Ca 8: có cột "Bảng giá" (dòng hiện "Đại lý cấp 1"); Hạn đến ngày là hạn mới sau duyệt gia hạn.

**BE còn thiếu (mới phát hiện):** `Contract::detailUrl()` vẫn trả `/assign/contracts/{id}` cho type 4 (danh sách chờ duyệt, thông báo cũ…). FE đã tự suy đường dẫn ở màn chờ duyệt.
