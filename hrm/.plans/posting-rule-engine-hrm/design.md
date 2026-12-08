# Cấu hình hạch toán HRM (Posting Rule Engine) — Design

**Ngày:** 2026-12-04 · **Phụ trách:** @nguyentrancu97 · **Dự án:** HRM (hrm-api + hrm-client), code nhánh `develop` (DB gộp gop_db)
**Nền tảng:** port từ ERP `.plans/posting-rule-engine/design.md` (ERP nhánh local `gop_db-cau-hinh-hach-toan`, commit `9d37b9173d`, đã kiểm chứng shadow 507/509 khớp).

## 1. Ý định / Vì sao
Kế toán muốn **tự điều chỉnh công thức hạch toán** (tài khoản, công thức tiền, điều kiện, đối tượng, mã phí, vụ việc) cho các phiếu ghi sổ — không phải nhờ dev sửa code. Hệ thống đang chuyển dần nghiệp vụ sang HRM, nên **cấu hình chỉ làm ở HRM; ERP giữ nguyên** (vẫn hạch toán hard-code như hiện tại, không có màn cấu hình).

## 2. Quyết định đã chốt với user (04/12/2026)
| # | Quyết định |
|---|---|
| Nơi cấu hình | Chỉ HRM. ERP để nguyên: nhánh ERP `gop_db-cau-hinh-hach-toan` **không push/deploy**. |
| Phạm vi | **Toàn bộ nghiệp vụ HRM đang ghi sổ** (bảng §5), **trừ phiếu xuất loại 14 – Xuất bán HĐ hãng** (HĐ hãng không dùng ở HRM nữa, thay bằng HĐ mới HRM = loại 21). |
| Cách làm | **Hướng A** — chuyển nguyên bộ máy công thức của ERP: nhóm bút toán + điều kiện + dòng định khoản có công thức ƒx + nhóm lặp (`loop_source`). Code chỉ cung cấp "biến" cho từng loại phiếu (VariableProvider); cấu hình = dữ liệu. |
| Bật/Tắt | 2 giai đoạn: chạy thử (so với code cũ) → **Bật trên màn bởi quyền RIÊNG** `accounting.cau_hinh_hach_toan.toggle`; sau khi bật sửa công thức có hiệu lực ngay (§7). |
| Phương án đã cân nhắc | **B** – chỉ cấu hình số TK (code giữ cấu trúc): nhanh, ít rủi ro nhưng kế toán không thêm/đổi công thức được → trái mục tiêu. **C** – A cho phiếu hay đổi, B cho phiếu cố định: 2 kiểu màn, phức tạp cho người dùng. User chọn **A**. |

## 3. Mục tiêu / Không làm / Thất bại nếu
- **Mục tiêu:** mọi bút toán HRM sinh từ cấu hình; kế toán sửa trên màn → phiếu ghi sổ sau đó theo cấu hình mới; có lịch sử thay đổi.
- **Không làm:** ERP (không đụng code ERP, không màn ERP); loại 14; hạch toán lại phiếu cũ khi đổi cấu hình; khôi phục phiên bản cũ từ lịch sử (chỉ lưu snapshot); cấu hình theo từng công ty (xem §8 – call của tôi).
- **Thất bại dù chạy được:** (1) bật engine cho 1 loại phiếu khi chưa đối chiếu khớp → sổ sai hàng loạt; (2) cấu hình HRM làm thay đổi bút toán ERP; (3) cấu hình lỗi làm **chặn** việc hoàn tất phiếu (phiếu nghiệp vụ không được kẹt vì cấu hình hạch toán).

## 4. Ràng buộc
- hrm-api Laravel 8, PHP 7.4 local / 8.1 Docker → `symfony/expression-language` **^5.4** (cài được cả 7.4 lẫn 8.1). Thêm vào composer.json.
- Ghi sổ vẫn qua `Modules/Finance/Entities/Account/AccountDetail::createDataSaveDept/saveAccountDetail` (key **cột thô**: `customer_id`, `employee_id`, `work_id`, `obj_department_id`, `group`… — KHÁC ERP dùng `::class`). Engine phải xuất đúng định dạng này. Không đổi bảng `account_details`.
- DB gộp: ERP và HRM chung DB. Bảng cấu hình thuộc HRM (migration hrm-api). ERP không đọc. Tên bảng giữ `posting_*` (ERP branch không deploy nên không trùng). DB local `erp_hrm_check` đang có bảng `posting_*` do ERP tạo hôm 04/12 → drop/tạo lại bằng migration HRM.
- Quyền theo RBAC mã quyền HRM: Catalog `hrm-api/app/Support/Permissions/Catalog/accounting.php`. Entry `accounting.cau_hinh_hach_toan.manage` đang nằm **chưa commit** trên develop với `platforms => ['erp']` → đổi thành `['hrm']`. Route gắn `checkPermission:accounting.cau_hinh_hach_toan.manage`.
- Idempotent hiện có (bỏ qua nếu đã có bút toán theo `invoiceable_id/type`) và điều kiện chỉ ghi sổ khi phiếu hoàn tất — **giữ nguyên ở lớp service gọi**, engine chỉ thay phần "sinh mảng bút toán".
- Regression test hạch toán HRM hiện có (`Modules/Assign/Tests/Feature/ProductExportPostingRegressionTest`, `PxkPhase3Posting12_18_99Test`, …) phải xanh ở cả chế độ code cũ và engine.
- Không chạy 2 process phpunit song song (DB thật).

## 5. Phạm vi nghiệp vụ & thứ tự đợt
Mỗi nghiệp vụ = 1 `posting_doc_type` (code dạng `<nguồn>.<loại>`), 1 VariableProvider, 1 cấu hình mẫu dựng lại đúng logic code hiện tại.

| Đợt | Nghiệp vụ (service hiện tại, `hrm-api/Modules/`) |
|---|---|
| **1 – Nền + pilot** | Bộ máy, bảng, màn, quyền, shadow. Pilot: **PXH loại 21 Xuất bán HĐ** (`Assign/Services/ProductExportPostingService` + `SupportAccountingTrait`, 8 cụm — dựng từ cấu hình v4 ERP) và **loại 20** (1 cặp Nợ1541/Có1561/155). |
| 2 – Phiếu xuất còn lại | loại 4, 17, 3, 19, 9/10, 18, 12, 99; bốc xếp/vận chuyển (`postArrangeDeliveryAccounting`); nhập cha tự động (`postParentImportAccounting`); xuất bán hàng mượn (`Finance/Services/BorrowSell/BorrowSellPostingService`). |
| 3 – Phiếu nhập | `Finance/Services/ProductImportAccountingService` (base) + DomesticPurchase, ForeignPurchase, SaleReturn, BorrowSellReturn, SplitJoin. |
| 4 – Thu chi | BillIncome, BillIncomeReport, BillPayment, PaymentEmployee, BillPaymentAuthorization, BillPaymentAuthorizationEmployee, BillAdjustDept (phiếu kế toán). |
| 5 – Khác | FirmContractServiceAccountingPosting (HĐBH), WrAccountingServicePosting (HĐDV), BuyService, ProductTransfer, InventoryAuditReportWrite, InventoryImportWrite, ClosingEntry (kết chuyển), BillProductivitySettlementQuarter, DeclareDebtPosting. |

Mỗi đợt sau đợt 1 = thêm provider + cấu hình mẫu + shadow; không đổi bộ máy trừ khi cần biến/TK động mới.
Ghi chú: một số service ghi `DB::table('account_details')` trực tiếp (BillProductivitySettlementQuarter, ClosingEntry) → khi chuyển phải đi qua đường ghi sổ chung để shadow so được.

## 6. Kiến trúc (giữ nguyên ERP, đổi nơi đặt)
```
hrm-client màn cấu hình (Vue/Nuxt) → API /v1/finance/posting-rules → bảng posting_*
                                                                       ↓
Service ghi sổ hiện tại ──(điểm chèn)──► PostingEngine::generate(docCode, record) → mảng bút toán (định dạng createDataSaveDept HRM)
                                              ↑ VariableProviderRegistry (code, mỗi loại phiếu)
                                              ↑ DynamicAccountResolverRegistry (code; TK @động: vd TK nợ/có lấy từ cột phiếu/kho ở loại 18/19/9/10)
```
- Đặt code: `hrm-api/Modules/Finance/` (Entities/Posting/*, Services/Posting/*, Http/Controllers/V1/PostingRuleController, Database/Migrations). Port từ ERP các file: `PostingEngine`, `PostingShadowComparer`, `SafeExpressionLanguage`, 2 Registry, 2 interface, 5 model, 2 migration, `config/posting.php` (đặt ở `Modules/Finance/Config` hoặc `config/posting.php` – builder chọn).
- Schema 5 bảng giống ERP §4 (`posting_doc_types`, `posting_groups` có `loop_source`, `posting_lines`, `posting_config_histories`, `posting_shadow_logs`).
- Mapping dòng → `account_details` như ERP §5, nhưng xuất key cột thô HRM.
- Nguyên tắc provider: **tái dùng hàm tính hiện có** của service HRM (không viết lại số học) để engine ra trùng code cũ — giống cách ERP gọi `prepareData/costAccounting`. Nếu hàm tính đang dính chung với hàm ghi sổ thì tách ra method riêng (refactor nhỏ, không đổi kết quả, regression test bảo vệ).

## 7. Chạy thử (shadow) → Bật/Tắt (chốt user 04/12: TÁCH QUYỀN bật tắt)
Mỗi loại phiếu có 2 trạng thái, lưu ở DB (`posting_doc_types.engine_enabled` + `engine_toggled_by/at`) — **không dùng env `POSTING_ENGINE_DOCS`**:
1. **Chạy thử (mặc định):** service vẫn ghi sổ bằng code cũ; sau khi code cũ có `$accounts`, gọi engine, so bằng `PostingShadowComparer`, ghi `posting_shadow_logs`. Cấu hình mẫu = đúng code hiện tại.
2. **Đang dùng:** người có quyền **Bật/Tắt** bấm "Bật" trên màn → ghi sổ hoàn toàn theo cấu hình, code cũ KHÔNG còn được dùng làm chuẩn (bỏ guard "khớp code cũ" của ERP để sửa công thức có tác dụng). Guard còn lại: **cân Nợ = Có + mọi TK tồn tại**; không đạt → không ghi bút toán, ghi log lỗi (xem được trên màn), phiếu nghiệp vụ vẫn hoàn tất bình thường. "Tắt" → quay về code cũ.
- **Mọi lỗi của engine bị nuốt + log** — không bao giờ làm kẹt việc hoàn tất phiếu (anti-goal 3).
- Bật/Tắt ghi vào `posting_config_histories` (ai, lúc nào, bật hay tắt).
- Màn hiển thị tỉ lệ khớp shadow để người bật quyết định; chặn cứng thì không (call của tôi: người có quyền chịu trách nhiệm).
- Lệch làm tròn đã biết: cụm thưởng loại 21 (2đ, công thức `{TY_LE_XUAT_TRU_VC} * {QUY_THUONG_HD} * {item.rate} / 100`) — chấp nhận như ERP Phase 9.

### Quyền (2 mã, Catalog `accounting.php`, platforms `['hrm']`)
| Mã | Cho phép |
|---|---|
| `accounting.cau_hinh_hach_toan.manage` | Xem màn, sửa + lưu cấu hình, xem lịch sử/log đối chiếu |
| `accounting.cau_hinh_hach_toan.toggle` (mới) | Bật/Tắt áp dụng cấu hình cho từng loại phiếu (depends_on `.manage`) |

## 8. Màn cấu hình (hrm-client)
- Port giao diện ERP đã duyệt (ảnh: toolbar Loại phiếu + Lưu cấu hình + Lịch sử + Thêm nhóm bút toán; card nhóm có Lặp theo, Điều kiện áp dụng, bảng Dòng định khoản Nợ/Có · Tài khoản · ƒx Giá trị · Đối tượng · Mã phí · Mã vụ việc; badge nNợ–nCó; bật/tắt; kéo-thả) sang Vue (Nuxt 2, `vuedraggable`, `v-select2-component` – có sẵn). Popup ƒx có token biến + xem trước bằng dữ liệu mẫu từ catalog.
- **Thêm so với ERP (call của tôi):** vì ~30 loại phiếu, chọn loại phiếu bằng **danh sách bên trái nhóm theo đợt/phân hệ** (Phiếu xuất / Phiếu nhập / Thu chi / Khác) có chấm trạng thái (chưa cấu hình / shadow / đang dùng engine) thay vì 1 dropdown. Ý tưởng lấy từ mock UI tháng 7 (`.plans/accounting-posting-config`, chưa merge, mô hình cột TK Nợ/TK Có khác — **bị thay thế** bởi thiết kế này).
- Vị trí: menu Tài chính/Kế toán của develop (`pages/finance/posting-rules/index.vue`). Layout `accounting` chỉ có ở nhánh `tpe-develop-accounting` chưa merge → không dùng.
- Validate giống ERP §12 (1Nợ–nCó hoặc nNợ–1Có, biến ∈ catalog, TK tồn tại); convention validation inline HRM.
- **Cấu hình chung toàn hệ thống, không theo công ty** (call của tôi: code hiện tại hard-code TK như nhau cho mọi công ty, danh mục `accounts` dùng chung). Bối cảnh công ty của bút toán vẫn lấy từ phiếu.
- Lưu = version++ + snapshot vào `posting_config_histories`; màn Lịch sử chỉ xem. Áp dụng cho phiếu ghi sổ **sau** khi lưu; không hạch toán lại phiếu cũ (call của tôi).

## 8b. Đợt 2.5 — Giao diện dễ dùng cho kế toán (user chốt 07/12/2026: "ok làm cả 3 ý")
**Vì sao:** user hỏi "cấu hình như này có khó dùng khó hiểu quá không… người chỉ cần hiểu nghiệp vụ kế toán có thể làm được". Engine KHÔNG đổi — chỉ đổi cách trình bày + thêm xem thử.
**Approaches đã cân nhắc:** (A) giữ màn công thức như ERP, chỉ thêm chú thích — rẻ nhưng vẫn phải hiểu `{VAR}`/`@obj`; (B) **chọn**: 2 chế độ Đơn giản/Nâng cao trên cùng dữ liệu + xem thử với phiếu thật; (C) wizard từng bước — không hợp vì kế toán cần nhìn cả bút toán cùng lúc.
1. **Câu kế toán**: "Lặp theo" → "Ghi cho" (Cả phiếu (ghi 1 lần) / Từng dòng: …); "Khi nào ghi" hiện "Luôn ghi" hoặc điều kiện viết bằng chữ; TK hiện "số - tên"; TK động/đối tượng mô tả bằng chữ ("TK theo phiếu: …", "Theo từng dòng đang ghi"); nút "Thêm dòng Nợ"/"Thêm dòng Có".
2. **Số tiền** (chế độ Đơn giản) = chọn khoản tiền theo tên nghiệp vụ + "Cộng/Trừ khoản khác" (`AmountPicker`). Chỉ hiểu dạng `{A} ± {B}…`; công thức khác hiện "Công thức riêng" + chữ đọc được, sửa ở Nâng cao — KHÔNG tự viết lại công thức của user.
3. **Đơn giản / Nâng cao** (mặc định Đơn giản, nhớ ở localStorage `posting-rules.mode`): Nâng cao mới hiện ô điều kiện, ô đối ứng chỉ định, ô công thức tự do + ƒx. Đơn giản ẩn Đối ứng (chỉ báo 1 dòng khi khác Tự động).
4. **Xem thử với phiếu thật** (nút "Xem thử" ở footer): chọn 1 phiếu đã ghi sổ (≤20, lọc theo mã) → chạy cấu hình ĐANG SỬA (chưa lưu) bằng `PostingEngine::preview`, đặt cạnh bút toán đang có trên sổ, kết luận Khớp/Khác (so tập TK+Nợ/Có+số tiền làm tròn đồng). Không ghi gì. Phiếu chưa có bút toán trên sổ → nói rõ "chưa có để so". API: `GET finance/posting-rules/preview-slips?code=&search=`, `POST finance/posting-rules/preview`.

5. **Sửa theo phản hồi 07/12 chiều** (user: "không cần chia đơn giản nâng cao, dùng 1 kiểu thôi, chỗ số tiền để soạn công thức cũng được, đối tượng kia hơi khó hiểu") — THAY ý 2 và 3 ở trên: bỏ nút Đơn giản/Nâng cao, **chỉ 1 màn**: giữ câu chữ nghiệp vụ (ý 1), luôn hiện ô điều kiện + đối ứng; ô Số tiền = ô công thức + nút ƒx (bỏ `AmountPicker`). Cột **Đối tượng**: tiêu đề có ⓘ giải thích (ghi kèm bút toán là của khách hàng/NCC/nhân viên/phòng/hàng nào để lên sổ chi tiết), ô trống ghi "Không gắn đối tượng", `@item` gọi theo dữ liệu dòng lặp ("Hàng hoá của từng dòng", "Nhân viên + phòng của từng dòng", "Phòng ban của từng dòng"…). HĐ xuất bán bỏ mục trùng "Phiếu (khách hàng của HĐ)" — `@phieu` vẫn hiểu ngầm (back-compat) nhưng không liệt kê; seed + DB local chuyển sang `@customer` (cùng giá trị, hạch toán không đổi).
6. **Công thức dễ đọc** (user 07/12: "các ký hiệu trong công thức phải thân thiện hơn, đọc không hiểu gì"): ô Số tiền / Điều kiện và popup ƒx HIỂN THỊ + cho GÕ bằng tên khoản trong ngoặc vuông và ký hiệu thường: `[Tiền hàng] × 10 ÷ 100`, `[Loại phiếu] = 'x' và [Tiền hàng] ≥ 0` (× ÷ − = ≠ ≥ ≤ và hoặc); khoản của dòng lặp có hậu tố "(từng dòng)". DB/BE vẫn lưu mã cũ (`{TIEN_HANG} * 10 / 100`) — đổi qua lại ở FE (`utils/posting-formula.js`, `FormulaInput.vue`), đổi về mã lúc rời ô / Áp dụng. Tên không khớp khoản nào → giữ nguyên chữ, popup báo lỗi, BE báo "Khoản [..] không có trong phiếu này — bấm ƒx để chọn lại". Nhãn khoản ở catalog bỏ hết mã kỹ thuật (Giá vốn, Số tiền, Quỹ rủi ro, Thưởng NS tháng/quý, Cấp đối tượng…). Engine không đổi.
7. **Danh sách lặp dùng chung, nhóm vẫn tách theo TK** (user 07/12: "nó lặp hàng hoá khác nhau à sao phải phân biệt vậy" → chốt: "tách thành 2 nhóm nhưng chỗ ghi cho thì là từng dòng từng mặt hàng xuất thôi, không cần gộp vào 1 nhóm").
   - Xuất bán HĐ (21): bỏ 2 danh sách `products_assembly` / `products_stock` → 1 danh sách `products` "Từng mặt hàng xuất"; mỗi dòng có `gia_von_155` (giá vốn nếu từ kho lắp ráp HĐ, không thì 0) và `gia_von_1561`. Vẫn 2 nhóm: "…thành phẩm lắp ráp" Có 155 `{item.gia_von_155}` / Nợ 632 `{GIA_VON_155}`; "…hàng hoá" Có 1561 `{item.gia_von_1561}` / Nợ 632 `{GIA_VON_1561}`. Dòng 0đ engine tự bỏ. 9 nhóm / 20 dòng.
   - Bán hàng mượn: `products_157` / `products_1561` → 1 danh sách `products`; 2 nhóm giữ điều kiện LOAI_HD (Có 157 HĐ hãng/HRM, Có 1561 HĐ dịch vụ), Nợ 632 `{GIA_VON}` (tổng giá vốn, thay GIA_VON_157/GIA_VON_1561).
   - Đã thử gộp 1 nhóm Có `@item.credit_account` (commit `0de03eaf9`) → user không muốn, trả lại 2 nhóm; bốc xếp giữ 2 nhóm có/không VAT như cũ.
8. **Danh sách lặp tổng quát theo người / phòng** (user chốt 08/12: "4 mục này đều lặp theo người tham gia, phòng tham gia… ra đủ các dòng định khoản so với logic fix cứng cũ"):
   - Xuất bán HĐ (21): bỏ `bonus_recipients` / `tndn_recipients` / `commission_recipients` → 1 danh sách `htht_rows` "Từng người tham gia HĐ" (field `bonus`, `tncn`, `rate`, `month`, `after`); `risk_departments` đổi tên "Từng phòng tham gia HĐ". Vẫn 4 nhóm riêng Thưởng HĐ / TNCN / NS tháng / NS quý, cùng lặp `htht_rows`. Thứ tự: người phòng chính (thưởng + TNCN chung 1 dòng) → người nhận thưởng năng suất.
   - **Engine (hàm dùng chung, user duyệt)**: dòng danh sách mà MỌI field `{item.x}` nhóm dùng đều `null` = "không nhận khoản này" → bỏ khỏi nhóm, KHÔNG tốn số group. Giá trị `0` vẫn tốn group như luồng cũ (người nhận 0đ). Nhóm chỉ dùng `@item` ở TK/đối tượng (không có `{item.x}` trong số tiền) không bị ảnh hưởng.
   - Bán hàng mượn / bán SC-BD giữ `htht_rows` cũ (field 0, có dòng giữ chỗ group TNCN), chỉ đổi nhãn cho đồng bộ.
   - Ô "Ghi cho": tên danh sách đã bắt đầu bằng "Từng…" thì không thêm tiền tố "Từng dòng:".

## 9. API (hrm-api, prefix `/v1/finance/posting-rules`, middleware `checkPermission:accounting.cau_hinh_hach_toan.manage`)
`GET /doc-types` (danh sách + trạng thái) · `GET /config?doc_type=` (groups+lines+catalog biến/collections/TK động + danh mục accounts/cost_debts/works) · `POST /save` · `POST /toggle` (mã `.toggle`) · `GET /history?doc_type=` · `GET /shadow-logs?doc_type=` (để xem tình hình đối chiếu – call của tôi, chỉ đọc).

## 10. Dữ liệu mẫu / deploy
- Mỗi loại phiếu có **cấu hình mẫu** dựng lại đúng code hiện tại, nạp bằng seeder/command idempotent (`php artisan posting:seed-config {doc}`), để deploy là có ngay và shadow khớp từ đầu. Loại 21 lấy từ cấu hình v4 ERP (DB local `dev_erp_2`: doc 6, 8 nhóm, 18 dòng), đổi biến cho khớp provider HRM.
- Deploy mỗi đợt: `composer install` (expression-language) → migrate → `permission:catalog-sync` + gán mã cho vai trò kế toán → seed cấu hình mẫu → theo dõi shadow → người có quyền Bật/Tắt bật trên màn.

## 10b. Các call của tôi sau builder check (user có thể sửa)
- **Phạm vi plan:** plan chi tiết cho **đợt 1**; mỗi đợt 2–5 viết plan riêng khi tới (nhưng interface provider/resolver đợt 1 phải đủ cho phiếu thu chi: TK động, đối tượng KH/NCC/NV).
- **Ghi sổ nhiều lần / nguồn khác nhau → tách doc type riêng:** bốc xếp-vận chuyển (gắn `WarehouseExport`), nhập cha tự động, xuất bán loại 21 là 3 doc type riêng, mỗi cái 1 lần gọi engine, khóa idempotent riêng như code hiện tại. Không thêm "đích ghi" theo nhóm.
- **Phiếu xoá bút toán rồi ghi lại (vd BillIncomeReport, ServiceAccounting khi sửa):** dùng **cấu hình hiện hành** tại thời điểm ghi lại (đúng như hành vi khi sửa code hiện nay). Không lưu version cấu hình vào bút toán.
- **Đối chiếu dữ liệu thật:** DB production `hrm_erp_gop` chỉ được ĐỌC. Script đối chiếu chạy engine đọc dữ liệu prod (hoặc bản copy local), kết quả ghi ra file/DB local — **không ghi `posting_shadow_logs` lên prod**. Loại có ít phiếu thật (20/21) → bổ sung bằng regression test fixture hiện có; đủ khi mọi test + toàn bộ phiếu thật có sẵn đều khớp.

## 11. Để builder quyết
Tên class/namespace cụ thể; chia nhỏ task; cách tách hàm tính trong từng service; định dạng diff shadow; chi tiết UI nhỏ (màu badge, empty state); vị trí file config.

## 12. Tài liệu tham chiếu
- ERP design/plan: `ERP/.plans/posting-rule-engine/{design.md,plan.md}` (Phase 1–10).
- ERP code để port: worktree `ERP/TanPhatDev-wt-posting` — `app/Services/Posting/*`, `app/Model/Accounting/Posting/*`, `app/Http/Controllers/Accounting/PostingRuleController.php`, `resources/views/accounting/posting_rules/*`, 2 migration `2026_07_24_*`.
- Recon HRM 04/12: danh sách service ghi sổ §5.

**9. Ô công thức hiện khoản tiền dạng THẺ màu (08/12/2026, user chốt).** Ô công thức ở bảng dòng định khoản, ô điều kiện nhóm và ô trong popup ƒx không còn hiện `[Tên khoản]`; mỗi khoản là 1 thẻ (xanh dương = khoản của phiếu, xanh lá = khoản của từng dòng), số + phép tính gõ thường, Backspace xoá nguyên thẻ. Component `hrm-client/components/finance/posting-rules/FormulaChipEditor.vue` (contenteditable; chưa có pattern tương tự trong project nên tách riêng). Giá trị bên trong vẫn là chữ thân thiện `[Tên] × 2` → đổi mã / kiểm tra / lưu không đổi. Tên gõ tay không có trong danh mục giữ nguyên dạng chữ `[...]` để báo lỗi. Chip gợi ý "Khoản tiền của từng dòng" hiện đúng chữ sẽ chèn và ẩn field định danh (`*_id`, `obj_key`, `account_*`).
