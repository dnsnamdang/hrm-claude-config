# Task 16 — PLBS HĐNT FE (Step 2 code + Step 3 e2e): báo cáo

Trạng thái: **XONG**. Commit hrm-client `0bbd4f00d` (trên 801cbf451), nhánh gop_db-hop-dong-nguyen-tac, chưa push.
Không sửa hrm-api. Không git stash. Không khởi động lại :3061 / :8061. Không migration / ghi DB ngoài dữ liệu e2e (đã dọn).

## File sửa (hrm-client)
- `utils/contract-link.js`: `HRM_CONTRACT_TYPE_PLBS_HDNT = 5`; `isPrincipleContract` nhận 4 | 5 (⇒ `contractBasePath`, `withContractType` (`?type=4`),
  `hrmContractPath(id, 5)` = `/assign/principle-contracts/{id}`, `canPrintContract` tự đúng cho type 5); thêm `isPlbsHdnt`;
  `annexDoneUrl(from, rootId, rootType = 1)` — gốc HĐNT ⇒ tab Phụ lục / danh sách / chờ duyệt của màn HĐNT (mặc định 1 = y như cũ).
- `pages/assign/contracts/_id/index.vue` (chi tiết): `isPlbsHdnt`; `isAnnex` gồm type 5; tabs nhánh HĐNT: HĐNT thêm tab Phụ lục, PLBS HĐNT bỏ
  Thực hiện; tiêu đề "Phụ lục bổ sung HĐNT: …", h6 "Thông tin phụ lục bổ sung HĐNT"; chip Hợp đồng gốc ⇒ `/assign/principle-contracts/{root}?tab=annex`;
  `annexDoneUrl` theo loại gốc; dải BGĐ "Phụ lục cần…" (chỉ type 5); "Chưa có dịch vụ" cho vỏ HĐNT; head title; truyền `contract-type` cho ContractAnnexTab.
- `pages/assign/contracts/_id/edit.vue` (form): `isAnnexMode` gồm type 5; `isPlbsHdnt` (= annex + vỏ HĐNT); khối Hạn đến ngày / Ngày hiệu lực chỉ HĐNT gốc;
  `loadRootContract` gọi kèm `?type=4`; `applyRootParties` chép Bảng giá + 5 điều khoản TT từ HĐNT; tab Điều khoản: dòng ghi chú
  `.hd-terms-inherit`, 5 ô disabled, bỏ dấu *; tabs bỏ Thực hiện; mẫu in lấy loại con `sale_contract` (BE defaultTemplateId(5) tra trong đó);
  validate: hạn / điều khoản chỉ kiểm HĐNT gốc, không kiểm kế hoạch giao / tiến độ TT cho type 5; payload type 5 không gửi `type`, hạn,
  5 điều khoản, `need_install`; thiếu báo giá ⇒ lỗi dưới ô "Báo giá nguồn" cùng lượt (chỉ type 5 — HĐ bán giữ toast cũ); chọn BG xoá lỗi;
  tiêu đề "Lập phụ lục bổ sung HĐNT: {mã HĐNT}" / "Sửa phụ lục bổ sung HĐNT: …"; `annexDoneUrl` theo loại gốc.
- `contract-form.scss`: `.contract-edit.is-plbs-hdnt` bỏ `::after ' *'` của tab terms.
- `components/ContractAnnexTab.vue`: prop `contractType`; `plbsPath` = `${contractBasePath(type)}/create?parent_contract_id=…&from=root-tab`.
- `components/ContractQuotationSearchModal.vue`: gợi ý riêng khi `principle && parentContractId`.
- `components/ContractPrintModal.vue`: `isSupplement` (2 | 5) ⇒ "In phụ lục bổ sung" mode `annex`.
- `_id/support-accounting.vue`: `isPlbsHdnt` / `docWord`; tiêu đề "Duyệt phụ lục bổ sung HĐNT: …"; dải BGĐ / Pháp chế "Phụ lục cần…"; tab
  "Bản in phụ lục"; popup Duyệt / Từ chối, nút "Sửa phụ lục"; print-data mode `annex` cho type 5.
- `pending-approval/index.vue`: chỉ comment (cột Loại có sẵn; link + Duyệt đi màn HĐNT nhờ `isPrincipleContract` gồm 5).
- grep `<input |<textarea|<select |<button ` trên phần thêm mới: rỗng (2 `<input type="file" class="d-none">` có sẵn từ trước ở index/edit).

## Mockup → code
| Khung | Code |
|---|---|
| A tab Phụ lục HĐNT | tab `annex` trong nhánh HĐNT; ContractAnnexTab 7 cột (không Chứng từ cha, giữ Giá trị phụ lục), chỉ nút Lập PLBS (cờ BE) |
| B1 popup | ContractQuotationSearchModal `principle` + `parent-contract-id`, câu "cùng bảng giá với hợp đồng nguyên tắc gốc" |
| B2 form | lưới 7 ô: Báo giá nguồn · Hợp đồng gốc · Bảng giá · Ngày ký · Nhóm ngành · Bảo hành · Diễn giải(2); 4 tab; bảng 11 cột Giá điều chỉnh |
| B3 điều khoản | 4 ô + nội dung khoá, không *, ghi chú "Theo hợp đồng nguyên tắc {mã} — phụ lục bổ sung không đổi điều khoản thanh toán." |
| C lỗi | "Vui lòng chọn báo giá" dưới ô cùng lượt; mẫu in: BE gán mặc định / 422 như cũ |
| D chi tiết | tiêu đề, chip Hợp đồng gốc, Số phụ lục, Diễn giải cả hàng, không Hạn đến ngày / Gia hạn / Thanh lý / YCXH, "Đóng phụ lục" |
| E Duyệt | tiêu đề + dải "Phụ lục cần Ban giám đốc duyệt", Duyệt ẩn theo BE, tab "Bản in phụ lục" |

Lệch nhỏ với mockup: thứ tự ô chi tiết giữ khuôn PLBS HĐ bán (Báo giá nguồn · Số phụ lục · Hợp đồng gốc…; mockup chèn chip ngay sau Báo giá nguồn).
Chi tiết Chờ KH ký có thêm nút "Hỗ trợ hạch toán" (cờ BE `is_can_view_support_accounting` thật; mockup dữ liệu giả không bật).

## 6 chỗ Đợt 1 coi type 5 như HĐNT (mockup report) — đã sửa
1. Tab Phụ lục bị ẩn với HĐNT ⇒ bật (đo: tabs `goods,impl,terms,print,files,annex`).
2. Màn Lập hiện Hạn đến ngày *, tab Thực hiện *, Bảng giá trống ⇒ bỏ 2 ô + tab; Bảng giá lấy từ HĐNT trước khi chọn BG (đo: input = tên loại giá HĐNT).
3. Chi tiết type 5 hiện như HĐNT ⇒ chế độ phụ lục (tiêu đề, Số phụ lục, không Hạn đến ngày, Đóng phụ lục, chip Hợp đồng gốc).
4. Popup ghi "cùng dự án" ⇒ "cùng bảng giá với hợp đồng nguyên tắc gốc".
5. Màn Duyệt "Duyệt hợp đồng:" ⇒ "Duyệt phụ lục bổ sung HĐNT:".
6. Dấu * tab Điều khoản ⇒ bỏ cho type 5 (đo `getComputedStyle(::after).content`: terms `none`, print `" *"`).
Thêm phát hiện khi làm: (7) form Lập gọi HĐNT gốc không kèm `?type=4` ⇒ không nạp được gốc; (8) bản in type 5 gửi mode `contract` (BE 422 với phụ lục) ở popup In + tab Mẫu in + màn Duyệt ⇒ `annex`; (9) LegalNotes/HTHT/Profit/history của type 5 không kèm `type=4` ⇒ nay kèm (qua helper).

## Số đo DOM (Playwright 1440×900, :3061/:8061, DB rehearsal)
- Nút "Lập phụ lục bổ sung": nền `rgb(26,188,156)`, cao 32, bo 8px, cách mép phải khối 12px.
- Màn Duyệt PLBS lệch giá: nút đáy `Chuyển duyệt BGĐ · Từ chối · Quay lại`, khoảng cách [12, 12].
- Chi tiết Chờ KH ký: `KH đã ký · Hỗ trợ hạch toán · In · Đóng phụ lục · Quay lại`, khoảng cách [12,12,12,12].
- Badge PLBS ở tab Phụ lục HĐNT: "Có hiệu lực" màu BE `#2563EB` = `rgb(37, 99, 235)` computed.
- Form: 7 ô lưới, 11 cột bảng hàng, 4 tab; tab Điều khoản 4 `.ff.is-disabled`, 0 `.ff__req`, select2 `--disabled`, textarea disabled.
- Payload POST/PUT type 5: không có `until_date, credit_limit, payment_method, duration_payment_day, payment_slow_limit, payment_method_content, need_install, type`.

## e2e
`HRM/e2e/tests/assign/principle-contract-annexes.spec.ts` (9 ca, chạy `--project=chromium --no-deps --retries=0`; dùng `--no-deps` vì project
`api-setup` hỏng sẵn do PHP warning imagick): **`9 passed (4.4m)`**.
Ca: tab Phu luc HDNT chi co nut Lap PLBS · bao gia khac loai gia khong hien trong popup · lap PLBS HDNT tu bao gia NT moi · cac ben + dieu khoan
chi doc theo HDNT · PLBS lech gia hien Chuyen duyet BGD · TP khong quyen HDNT khong thay nut Duyet PLBS (giả lập cờ + tài khoản không quyền xem
thật 403) · ky xong PLBS Co hieu luc hien o tab Phu luc (ký thật qua popup) · PLBS HDNT khong hien o danh sach phu luc HD ban · nguoi khong
lap HDNT khong thay nut Lap PLBS (đổi created_by thật ⇒ cờ BE false, rồi trả lại).
Thông báo gắn HĐNT/PLBS test: trước 0 · sau 0. afterAll dọn `{"quotations":3,"contracts":2}` (kể cả approval_inbox_items, files, notifications).

Hồi quy:
- `principle-contracts.spec.ts` + `quotation-principle.spec.ts`: **`19 passed (10.2m)`**.
- `contract-annexes-tab/supplement/decrease/list/print.spec.ts`: **`3 skipped · 43 passed (13.0m)`** — 3 skip là `test.skip` có điều kiện
  sẵn trong spec (thiếu tài khoản `e2e_cmd_noperm` / dữ liệu PLBS-PLG Có hiệu lực), không có "did not run".

## BE gaps / lưu ý
- Không thấy lỗ hổng BE chặn task. Ghi nhận:
  1. File PDF ký thật ở ca 7 được BE lưu (storage); dòng DB đã xoá, tệp lưu trữ còn lại.
  2. Màn Duyệt của **PLBS HĐ bán** (type 2) vẫn tải bản in mode `contract` ⇒ BE 422 trong tab Bản in (lỗi có sẵn từ Phase 40, ngoài phạm vi — chỉ sửa cho type 5 để không đổi hành vi HĐ bán). Đề xuất sửa riêng.
  3. Ca "TP không quyền HĐNT" vẫn phải giả lập cờ như Đợt 1 (rehearsal không có TP thiếu đúng quyền "Duyệt hợp đồng nguyên tắc" mà quản lý phòng); luật BE đã phủ ở PrincipleAnnexApproveTest.
