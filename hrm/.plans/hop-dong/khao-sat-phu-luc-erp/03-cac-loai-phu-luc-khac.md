# 03 — Các loại phụ lục ERP khác (ngoài PL bổ sung / PL giảm của HĐ hãng type 2/3)

> Khảo sát 27/11/2026. Code đọc trên `origin/gop_db` @ `64d24fd238` (repo ERP `TanPhatDev`), bằng `git show` / `git grep`.
> DB: `hrm_erp_rbac_rehearsal` (chỉ SELECT qua tinker trong `wt-thanh-ly-nguoi-lap/hrm-api`). Dữ liệu `firm_contracts` trong DB này
> chạy từ **02/08/2025 → 21/10/2026** (27.951 dòng) — "ngày gần nhất" bên dưới là theo bản DB này, không phải prod hôm nay.
> Mọi đường dẫn `file:dòng` là trong repo ERP, theo `origin/gop_db`.
> Phần giống hệt PL type 2/3 KHÔNG mô tả lại (xem báo cáo 01/02); ở đây chỉ ghi chỗ KHÁC.

---

## 1. Bảng nghĩa `firm_contracts.type` (đã kiểm trong code)

Nguồn: `app/Model/Sale/Firm/Contract/FirmContract.php:62-85` (hằng số + `TITLE`).

| type | Hằng số | `TITLE` (nguyên văn) | Là phụ lục? | Cha (`parent_contract_id`) — đối chiếu DB |
|---|---|---|---|---|
| 1 | `HOP_DONG` | Hợp đồng vật tư - Hàng hoá - Thiết bị | HĐ gốc | — |
| 2 | `PL_BO_SUNG` | Phụ lục bổ sung | PL | type 1 (1.141) |
| 3 | `PL_GIAM` | Phụ lục giảm | PL | type 1 (874) · type 2 (193) |
| 4 | `HOP_DONG_DU_AN` | Hợp đồng Dự án | HĐ gốc | — |
| 5 | `HDDA_PLBS` | Phụ lục bổ sung - HĐ dự án | **PL** | type 4 (213) |
| 6 | `HDDA_PLG` | Phụ lục giảm - HĐ dự án | **PL** | type 4 (39) · type 5 (6) |
| 7 | `HOP_DONG_NGUYEN_TAC` | Hợp đồng nguyên tắc | HĐ gốc | — |
| 8 | `DON_HANG_NGUYEN_TAC` | Đơn hàng nguyên tắc | **KHÔNG phải PL** — là đơn hàng con của HĐNT (có `parent_contract_id` = HĐNT) | type 7 (5.948) |
| 9 | `HDNT_PLBS` | Phụ lục bổ sung - HĐ nguyên tắc | **PL** | type 7 (628) |
| 10 | `DHNT_PLG` | Phụ lục giảm - ĐH nguyên tắc | **PL** | type 8 (75) |

Ghép cặp được phép (kiểm ở nút tạo, mục 2.1):
- HĐ hãng (1): PLBS (2) + PLG (3) — ngoài phạm vi file này.
- HĐ dự án (4): PLBS (5) + PLG (6).
- HĐ nguyên tắc (7): **chỉ PLBS (9)**, KHÔNG có PL giảm HĐNT.
- Đơn hàng nguyên tắc (8): **chỉ PLG (10)**, KHÔNG có PL bổ sung đơn hàng.
- Một PLBS 2/5 cũng làm "cha" cho 1 PL giảm (PLG gắn vào chính PLBS): DB có 193 dòng type 3 cha là type 2, 6 dòng type 6 cha là type 5. PLBS HĐNT (9) thì không.

Quan hệ trên model: `all_annexes` = mọi con trừ type 8 (`FirmContract.php:768-772`); `addition_annexes` = type 2/5/9 (`:777-781`);
`decrease_annexes` = type 3/6/10 (`:786-790`). Số phụ lục sinh ở BE: `generateAnnexCode()` = `<mã HĐ cha>_PLBS<n>` hoặc `_PLG<n>`,
đếm chung 1 dãy cho cả họ 2/5/9 (hoặc 3/6/10) của cùng HĐ cha (`FirmContract.php:388-431`). Ví dụ thật:
`HĐDA_TPE_HN-DATD_26_0102_..._PLBS1` (id 29957), `HĐNT_TPV_MT_KD_26_0019_TTN_PLBS2` (id 29906), `DHNT_TPV_MT_KD_26_1730_..._PLG1` (id 29607).

**Nha khoa (ZT)**: có bộ controller song song `ZTFirmContractAdditionAnnexesController`, `ZtecFirmContractAnnexesController`,
`ZtPrincipleContractController`… nhưng DB: `firm_contracts.is_zt` = NULL cho **toàn bộ 27.951 dòng** ⇒ chưa từng dùng. Bỏ qua.

---

## 2. PL của HĐ dự án (5 = PLBS HĐDA, 6 = PLG HĐDA)

**Dùng CHUNG controller / service / view với type 2/3** — không có màn riêng.
- PLBS: `app/Http/Controllers/Sale/Firm/FirmContractAdditionAnnexesController.php` (view `sale.firm.addition_annexes.*`).
- PLG: `app/Http/Controllers/Sale/Firm/FirmContractAnnexesController.php` + `app/Services/Sale/Firm/Contract/FirmContractAnnexService.php` (view `sale.firm.annexes.*`).
- Form PLBS/PLG HĐDA = đúng form của type 2/3 (`resources/views/sale/firm/addition_annexes/form.blade.php`, `annexes/form.blade.php`) — grep không thấy nhánh `ng-if` nào theo type 4/5/6 trong form.

### 2.1 Điểm khác so với 2/3 (đã kiểm trong code)
| # | Khác ở đâu | Chi tiết | Nguồn |
|---|---|---|---|
| 1 | Chọn type khi tạo | `create?contract_type=4` ⇒ type 5 + lọc báo giá `quotation_type = BG_DU_AN (2)`; PLG: `contract_type` ∉ {1,2,3,8,10} ⇒ type 6 | `FirmContractAdditionAnnexesController.php:71-83`; `FirmContractAnnexesController.php:62-71` |
| 2 | Báo giá nguồn của PLBS | Popup chọn báo giá lọc `type=contract`, `quotation_type`, cùng `price_type` + `customer_id` của HĐ cha; BE chỉ nhận báo giá `canCreateContract()` (người tạo BG = mình, BG Đã duyệt, không có hàng tạm). DB: 213/213 PLBS HĐDA lấy BG loại 2 | `resources/views/sale/firm/contracts/formJs.blade.php:100-110`; `FirmQuotation.php:490-498`; store `FirmContractAdditionAnnexesController.php:155-159` |
| 3 | Tên màn HTHT | PLBS HĐDA: "Phân tích giá" (2/9: "Hỗ trợ hạch toán"); ở danh sách PLBS: nút "Xem phân tích giá" (2/9: "Xem HTHT") | `FirmContractAdditionAnnexesController.php:298-302`; `app/Datatables/Sale/Firm/FirmContractAdditionAnnexDatatable.php:73-77` |
| 4 | Duyệt PLG HĐDA bị trần giá trị phòng | `canApprove()` (dùng cho duyệt PL giảm) khi chưa có `approver_id`: trưởng phòng chỉ duyệt được nếu `department.max_value_contract` trống hoặc ≥ `total_after_vat`, **trừ** type 3 và 8. ⇒ type 6 và 10 BỊ giới hạn hạn mức, type 3 thì không | `FirmContract.php:1120-1155` (dòng 1146) ; `FirmContractAnnexesController.php:301-307` |
| 5 | Ảnh hưởng HĐ gốc (cộng/trừ tổng) | Giống 2/3: lưu PL ⇒ `total_after_adjustment = total_before_adjustment ± total_after_vat`, ghi `parent.payed_cost` (chạy cả khi Lưu nháp). DB: 213/213 type 5 và 38/45 type 6 có `total_after_adjustment ≠ 0` | `FirmContractService.php:533-543`; `FirmContractAnnexService.php:240-250` |
| 6 | Xuất hàng | PLBS HĐDA được chọn làm chứng từ xuất (`can_export` gồm 1,2,4,5,8) | `FirmContractDatatable.php:441-450` |
| 7 | Excel danh sách | Tên file `danh_sach_phu_luc_bo_sung_hop_dong_du_an.xlsx` / `danh_sach_phu_luc_giam_hop_dong_du_an.xlsx` | `FirmContractAdditionAnnexesController.php:529-536`; `FirmContractAnnexesController.php:373-381` |

Còn lại (tab hàng hoá/dịch vụ/chi phí/vận chuyển/thanh toán/mẫu in, validate, duyệt PLBS qua `canTranferApprove` + chặn
"Phụ lục bổ sung hợp đồng hãng vượt quá hạn mức Doanh số vượt trội. Vui lòng chuyển duyệt BGD", xoá, in) = như type 2/3.

### 2.2 Số liệu DB (type 5/6)
| type | Tổng | Theo status | Đầu tiên | Gần nhất |
|---|---|---|---|---|
| 5 PLBS HĐDA | 213 | 3 Có hiệu lực: 213 | 18/08/2025 | **21/10/2026** |
| 6 PLG HĐDA | 45 | 3 Có hiệu lực: 44 · 13 Đóng: 1 | 04/09/2025 | **24/09/2026** |

213 PLBS nằm trên 69 HĐ dự án, nhiều nhất 23 PLBS / 1 HĐ. 100% PL cùng người lập, cùng khách, cùng công ty với HĐ cha.
PLBS HĐDA: 575 dòng hàng, chỉ 18 dòng trùng mã hàng của HĐ cha ⇒ chủ yếu **thêm hàng mới**.

---

## 3. PL bổ sung HĐ nguyên tắc (type 9) — KHÁC NHIỀU nhất

Controller tạo/sửa/xem: vẫn `FirmContractAdditionAnnexesController`, nhưng view riêng `sale.firm.addition_annexes.principle.*`
(`FirmContractAdditionAnnexesController.php:88, 194, 225`). Duyệt/từ chối đi qua **`PrincipleContractController`** (luồng HĐNT),
KHÔNG qua `firmContractAdditionAnnexes.approve`.

### 3.1 Nghĩa nghiệp vụ
HĐNT (7) là **bảng giá khung** cho 1 khách + 1 `price_type`; đơn hàng nguyên tắc (8) lập từ HĐNT chọn hàng trong danh mục đó.
PLBS HĐNT = **bổ sung mã hàng hoặc điều chỉnh giá** trong khung HĐNT:
- Đơn hàng lấy danh mục hàng = `final_products` của HĐNT (các dòng có `root_firm_contract_id = HĐNT`, gồm cả hàng của PLBS 9),
  CHỈ lấy dòng thuộc chứng từ status 3; gộp theo khoá `product_id|unit_id` ⇒ dòng sau đè dòng trước (giá PLBS đè giá HĐNT) —
  `FirmContractService.php:111-170` (lọc status ở dòng ~133-139). Dòng hàng PLBS ghi `root_firm_contract_id = parent_contract_id` (`FirmContractService.php:804-808`).
- DB: 9.756 dòng hàng PLBS HĐNT, **6.483 dòng (66%) trùng mã hàng đã có ở HĐNT** ⇒ phần lớn là chỉnh giá; số lượng luôn ≠ 0.

### 3.2 Form (`resources/views/sale/firm/addition_annexes/principle/form.blade.php`, 440 dòng — form PLBS thường 993 dòng)
- Đầu form: Hợp đồng · Báo giá (bắt buộc, BG loại `BG_HD_NGUYEN_TAC` = 3, cùng khách + bảng giá) · Số phụ lục · Khách hàng (hiện "mã - tên") · Điện thoại · Địa chỉ · CMND/MST · Ngày cấp · Nơi cấp · Người đại diện · Chức vụ · Bảng giá · Diễn giải.
- Tab chỉ có **"Hàng hóa"**, **"Dịch vụ đi kèm"**, "Phụ lục" (chỉ khi xem). KHÔNG có: Tổng hợp theo VAT, Chi phí khác, Điều khoản thanh toán, Mẫu in, Xuất hàng (form thường có — diff `form.blade.php` vs `principle/form.blade.php`).
- Bảng hàng: STT · Ảnh · Tên hàng · Model · Mã hàng · ĐVT · Số lượng (chỉ đọc) · Giá niêm yết · **Giá điều chỉnh** (ô nhập `allocated_price`) · Thành tiền · Chênh lệch (`principle/form.blade.php:180-217`). Không có DS vượt trội / giảm giá / VAT từng dòng như form thường.
- Dịch vụ đi kèm: STT · Tên dịch vụ · Giá niêm yết · Giá bán · Ghi chú.
- Ký duyệt: chỉ đọc, lấy người ký + chức danh của HĐNT cha (`principle/form.blade.php:394-405`).
- Thông tin thanh toán dùng `sale.firm.contracts.principle.payment-info`; BE **chép đè từ HĐNT**: `template`, `template_print_product`, `credit_limit`, `payment_method`, `duration_payment_day`, `payment_slow_limit`, `payment_method_content` (`FirmContractService.php:297-309, 328-340`) ⇒ PLBS HĐNT không tự đổi điều khoản thanh toán / mẫu in. (PLBS 2/5 thì `addition_keys = []`.)
- Nút: "Lưu" (`submitData(1)`), "Lưu & gửi duyệt", khi xem: "In"; người có `canApprove()` thấy nút "Duyệt" → `principleContract.supportAccounting` (`principle/form.blade.php:412-440`).
- `vehicle_manufact_id` không lưu cho type 7/9 (`FirmContractService.php:437-439`).

### 3.3 Duyệt (khác 2/3/5)
- Gửi duyệt ⇒ thông báo cho **mọi người có quyền `sale.hop_dong_nguyen_tac.approve`** (không phải trưởng phòng) — `FirmContractService.php:566-571`.
- Màn duyệt: `PrincipleContractController::supportAccounting` → view `sale.firm.contracts.principle.approve`, tiêu đề "Hỗ trợ hạch toán" (`PrincipleContractController.php:407-438`). HTHT tính "hàng dưới giá net" cho 7/9 (`FirmSupportAccountingService.php:117-125`); thuế TNDN kế thừa HTHT của HĐ cha (`:88-93`).
- `approve()` kiểm `canPreApprove()`; báo lỗi nguyên văn "Không thể duyệt hiệu lực hợp đồng này. Vui lòng kiểm tra lại!". Khi duyệt không chuyển BGD: chặn "Hợp đồng có hàng điều chỉnh giá. Vui lòng chuyển duyệt BGD" và riêng type 9 "PLBS có hàng bán dưới giá net. Vui lòng chuyển duyệt BGD" (`PrincipleContractController.php:447-484`). Route có middleware `checkDueConfigsManager:Duyệt hợp đồng bán` (`routes/web.php:4025`).
- Từ chối: `denyApprove` (`PrincipleContractController.php:607-636`) — xem mục Lỗi.
- Ở danh sách PLBS: "Xem HTHT"/"Duyệt" của type 9 trỏ `principleContract.supportAccounting`; type 9 KHÔNG có Quản lý hợp đồng / vận chuyển / xuất giữ / xuất hàng / "Lập phụ lục giảm" (`FirmContractAdditionAnnexDatatable.php:78-125`, khối `if ($object->type != FirmContract::HDNT_PLBS)`).

### 3.4 Ảnh hưởng HĐ gốc — KHÁC 2/5
- **Không** cộng vào tổng HĐ gốc: `total_after_adjustment` / `parent.payed_cost` chỉ tính cho 2,3,5,6 (`FirmContractService.php:533-543`). DB: 0/628 dòng type 9 có `total_after_adjustment ≠ 0`.
  (Riêng màn tạo PLBS hiển thị "tổng sau PL" của HĐ cha thì có cộng type 9 — `FirmContractService.php:194-205`.)
- **Hết hiệu lực theo HĐNT**: HĐNT quá `until_date` (lệnh `UpdateContractExpried`) hoặc khi duyệt 1 HĐNT mới cùng khách + `price_type` ⇒ HĐNT cũ + toàn bộ PLBS 9 đang hiệu lực của nó chuyển `HET_HIEU_LUC (12)` (`app/Console/Commands/UpdateContractExpried.php:52-100`; `PrincipleContractController.php:515-570`).

### 3.5 Số liệu DB (type 9)
| Tổng | Theo status | Đầu tiên | Gần nhất |
|---|---|---|---|
| 628 | 1 Đang tạo: 2 · 3 Có hiệu lực: 370 · 4 Từ chối: 12 · 12 Hết hiệu lực: 239 · 13 Đóng: 5 | 06/08/2025 | **20/10/2026** |

628 PLBS trên 324 HĐNT, tối đa 14 PLBS / 1 HĐNT. 628/628 có báo giá loại 3.

---

## 4. PL giảm đơn hàng nguyên tắc (type 10)

Controller `FirmContractAnnexesController`, view riêng `sale.firm.annexes.principle.*` (`FirmContractAnnexesController.php:74, 184, 206`).
Cha là **đơn hàng nguyên tắc (8)**, không phải HĐNT. Nút "Lập phụ lục giảm" hiện ở dòng đơn hàng (type 8 đi qua `getFirmContractActions`,
PLBS bị ẩn cho type 8) — `FirmContractDatatable.php:189-196`.

Khác so với PLG type 3 (đã kiểm trong code):
| # | Khác | Nguồn |
|---|---|---|
| 1 | Form gọn: tab Hàng hóa · Dịch vụ đính kèm · Vận chuyển (chỉ khi `form.allowDiscountDelivery`) · Mẫu in (*). **Không có tab "Chi phí khác"**. Bảng hàng: STT · Ảnh · Tên hàng · Model · Mã hàng · ĐVT · Số lượng (Trên hợp đồng / Giảm) · Giá niêm yết · Giá bán · Thành tiền · Nhóm — không có DS vượt trội / giảm giá / VAT từng dòng | `resources/views/sale/firm/annexes/principle/form.blade.php:134-180` so với `annexes/form.blade.php:161-190` |
| 2 | Không trừ vào tổng đơn hàng: `total_after_adjustment`/`payed_cost` không tính cho type 10. DB: 0/75 dòng có `total_after_adjustment ≠ 0` | `FirmContractAnnexService.php:240-250` |
| 3 | Duyệt bị trần `max_value_contract` của phòng (như type 6, khác type 3) | `FirmContract.php:1146` |
| 4 | Câu thông báo gửi duyệt: "Bạn có một phụ lục giảm đơn hàng nguyên tắc cần duyệt từ …" (type 3/6: "… phụ lục giảm của hợp đồng hãng …") | `FirmContractAnnexService.php:259-264` |
| 5 | Khi duyệt: trừ số lượng dòng hàng của ĐH cha, đánh dấu chi phí `is_decrease`, trừ vận chuyển — CÙNG hàm `approve()` với type 3/6 | `FirmContractAnnexService.php:534-583` |

Số liệu DB: **75** dòng, 100% status 3 Có hiệu lực, 73 đơn hàng có PLG (tối đa 2/đơn), 111 dòng hàng (100% trùng mã hàng ĐH cha);
đầu tiên 12/08/2025, gần nhất **15/10/2026**.

Ghi chú: type 5/6/10 trong DB gần như chỉ có status 3 (không có dòng Đang tạo / Chờ duyệt / Từ chối), trong khi type 2/3/9 có đủ.
Chưa kiểm xong nguyên nhân (đã dọn dữ liệu nháp lúc chuyển? hay luồng thật luôn duyệt ngay?) — code không có nhánh tự duyệt riêng cho 5/6/10.

---

## 5. Các model phụ lục "cũ" — gắn bảng cũ, KHÔNG còn dùng

| Model / bảng | Gắn với | Nội dung | Route / menu | DB |
|---|---|---|---|---|
| `App\Model\Sale\ContractAnnex` → `contract_annexes` (+ `contract_annex_products`, `ContractAnnexCost`) | HĐ cũ `App\Contract` (bảng `contracts`) qua `contract_id` (`ContractAnnex.php:46-48`) | PL giảm kiểu cũ: dòng hàng + chi phí (type 1) / dịch vụ đi kèm (type 2), duyệt `approve/reject` | Route `ContractAnnex.*` vẫn khai (`routes/web.php:3714-3726`), menu chỉ còn ở `layouts/topmenubar_old.blade.php:933-955` — file này KHÔNG được include (`layouts/app.blade.php:86` include `layouts.topmenubar`) | **0 dòng** |
| `App\Model\Sale\ContractTermAnnex` → `contract_term_annexes` | `contracts` qua `contract_id` (FK, `migrations/2021_06_17_113511_create_contract_term_annexes.php`) | "Phụ lục thay đổi điều khoản": chỉ có `code`, `template` (longText — lời văn), file đính kèm, người duyệt + chức vụ, `status`, `comment`; không có hàng/tiền | Route `ContractTermAnnex.*` (`routes/web.php:3742-3753`); menu chỉ ở `topmenubar_old.blade.php:1001-1029` | **0 dòng** |
| `App\Model\Sale\ContractAdditionAnnex` (bảng `contracts`, type `PL_BO_SUNG = 6` của `App\Contract`) | `contracts` | PL bổ sung kiểu cũ | Controller `Sale\ContractAdditionAnnexController` **không có route** | bảng `contracts` chỉ 1 dòng (type 3, 11/01/2024) |
| `App\Model\Sale\RuleContractAnnex` (bảng `contracts`, `PL_HDNT = 7`) | HĐ nguyên tắc cũ `RuleContract` | PL HĐNT kiểu cũ | Route `RuleContractAnnex.*` (`routes/web.php:3755-3767`); menu topmenubar chỉ còn 2 dòng placeholder "(chưa có)" trỏ `ruleContract.index` | 0 |
| `App\Model\Sale\ServiceContractAnnex` → `service_contract_annexes` (+ products/items/cost) | HĐ dịch vụ `ServiceContract` (`service_contracts`) qua `service_contract_id` (`ServiceContractAnnex.php:49-51`) | PL giảm HĐ dịch vụ | Route `ServiceContractAnnex.*` (`routes/web.php:3728-3740`), không có trong menu đang dùng | **0 dòng**; `service_contracts` 0 dòng |
| `App\Model\Sale\ServiceContractAdditionAnnex` (bảng `service_contracts`, `PL_BO_SUNG = 2`) | `service_contracts` | PL bổ sung HĐ dịch vụ | Controller không có route | 0 |
| `App\Model\Sale\ProjectContract` (+ `Sale\ProjectContractsController`) | HĐ dự án kiểu cũ (bảng `project_contracts`) | Không có PL riêng | Route `projectContracts.*` (`routes/web.php:3852-3869`) | **0 dòng** — HĐ dự án thật nay là `firm_contracts.type = 4` |

Kết luận: toàn bộ nhóm này là code chết về dữ liệu (0 dòng), không cần port. Đã kiểm bằng: đếm bảng + grep route + grep menu đang include.

---

## 6. Menu / màn có chữ "phụ lục" (layout đang dùng `resources/views/layouts/topmenubar.blade.php`)

### Thuộc bán hàng (trong phạm vi)
Nhóm "Hợp đồng" (`topmenubar.blade.php:504-592`):
- "Hợp đồng Vật tư - Hàng Hoá - Thiết bị" › "Phụ lục bổ sung" (`firmContractAdditionAnnexes.index?type=all`, :510) · "Phụ lục giảm" (`firmContractAnnexes.index?type=all`, :512) — type 2/3.
- "HĐ Nguyên tắc" › "Phụ lục bổ sung" (`…AdditionAnnexes.index?type=all&contract_type=9`, :539) — type 9.
- "Đơn hàng nguyên tắc" › "Phụ lục giảm" (`…Annexes.index?type=all&contract_type=10`, :551) — type 10.
- "HĐ Nguyên tắc nha khoa" › "Phụ lục bổ sung" (:561) · "Đơn hàng nguyên tắc nha khoa" › "Phụ lục giảm" (:570) — ZT, 0 dữ liệu.
- "Hợp đồng dự án" › "Phụ lục bổ sung" (`contract_type=5`, :587) · "Phụ lục giảm" (`contract_type=6`, :589).

Nhóm "Duyệt" (`topmenubar.blade.php:2055-2120`, gate `sale.hop_dong.approve` / `sale.hop_dong_nguyen_tac.approve`):
- "Phụ lục bổ sung chờ duyệt", "Phụ lục giảm chờ duyệt" (HĐ vật tư, :2061-2062).
- "Phụ lục bổ sung HĐNT bán hàng chờ duyệt (chưa có)" (:2082), "Phụ lục giảm đơn hàng nguyên tắc chờ duyệt (chưa có)" (:2089) — placeholder trỏ `ruleContract.index`.
- "Phụ lục bổ sung HĐNT Nha khoa chờ duyệt" (:2102), "Phụ lục giảm đơn hàng nguyên tắc nha khoa chờ duyệt" (:2110).
- "Phụ lục bổ sung hợp đồng dự án chờ duyệt" (:2118), "Phụ lục giảm hợp đồng dự án chờ duyệt" (:2119).
- Dashboard `HomeController.php:745-896` cũng đếm chờ duyệt cho 9, 10, 5, 6.

### Ngoài phạm vi (chỉ ghi tên)
- "Hợp đồng sửa chữa - bảo dưỡng - bảo trì" › "Phụ lục bổ sung" / "Phụ lục giảm" (+ 2 mục chờ duyệt) — `WarrantyRepairContract(Addition)Annex`, bảng `wr_service_contracts` (bảo hành/SC, 8.374 dòng gồm cả HĐ) — ngoài phạm vi.
- "Phụ lục bổ sung hợp đồng mua hàng" / "Phụ lục giảm hợp đồng mua hàng" (`buyContract2`, `buyContractAnnex2`, :1564-1565) — HĐ mua.
- "Phụ lục bổ sung hợp đồng mua hàng" (`inlandBuyContractNew` type 4/5, :1640, :1669), "Danh sách phụ lục hợp đồng mua hàng ngoài" / "Danh sách phụ lục giảm hợp đồng mua hàng ngoài" (:1696-1697), khối "Phụ lục hợp đồng mua" link `#` (:1712-1719) — HĐ mua.
- `delivery_contracts/annex*` (HĐ vận chuyển), `rule_inland_buy_contracts/annex*`, `order_summaries/annex`, `summary_annexs` (PL đơn hàng theo hãng — mua) — ngoài phạm vi.
- HĐ lao động: không thấy menu "phụ lục" trong topmenubar ERP.

---

## 7. Lỗi / điểm lạ ERP (đã thấy trong code)

1. **`denyApprove` HĐNT không kiểm quyền**: đoạn `canApprove()` bị comment (`PrincipleContractController.php:610-612`), route `principleContract.denyApprove` không có middleware riêng (`routes/web.php:4026`) ⇒ áp cả PLBS HĐNT (9): ai gọi POST là đổi sang Từ chối. *Chưa kiểm xong* middleware của group ngoài cùng (chỉ chắc có auth).
2. `FirmContractAnnexesController::store` có `dd($e);` trong `catch` trước `DB::rollBack()` (`:162`) ⇒ lỗi lưu PL giảm (3/6/10) in dump ra màn, không rollback.
3. `FirmContractAdditionAnnexesController::edit` so `$contract_type` (đã là 5/9) với 4/7 nên `quotation_type` luôn = `BG_HANG` khi sửa (`:213-221`). Ảnh hưởng thấp vì form sửa ẩn/khoá nút chọn lại báo giá, nhưng nếu gọi `getDataForContract` thì lọc sai loại.
4. `FirmContractAnnexesController::create`: `contract_type` ∉ {1,2,3,8,10} đều thành 6 ⇒ gõ tay URL `contract_type=7` (HĐNT) sẽ tạo "PL giảm HĐ dự án" cho HĐNT (`:62-71`). UI không có nút này nên DB chưa có ca nào.
5. Câu thông báo gửi duyệt PLBS 2/5 lặp chữ: "Bạn có một phụ lục bổ sung $title …" với `$title` = "Phụ lục bổ sung" / "Phụ lục bổ sung - HĐ dự án" (`FirmContractService.php:561`).
6. Thông báo duyệt PLBS (2/5) luôn gọi "phụ lục bổ sung hợp đồng hãng" kể cả PLBS HĐDA (`FirmContractAdditionAnnexesController.php:350-388`).
7. Menu: "Phụ lục bổ sung/giảm hợp đồng dự án chờ duyệt" dùng `type=all` thay vì `type=waiting` (`topmenubar.blade.php:2118-2119`); "Phụ lục bổ sung HĐNT Nha khoa chờ duyệt" trỏ `contract_type=10` (phải là 9) (:2102); 2 mục "(chưa có)" trỏ nhầm `ruleContract.index` (:2082, :2089).
8. Lưu nháp PL 2/3/5/6 đã ghi đè `parent.payed_cost` (tính ở `saveFirmContractData`, không đợi duyệt) — `FirmContractService.php:533-543`, `FirmContractAnnexService.php:240-250`. (Chi tiết thuộc phạm vi báo cáo 01/02.)
9. Hiển thị "tổng sau PL" khi lập PL giảm chỉ trừ PLG nếu `delivery_before_vat > 0` (`FirmContractAnnexService.php:136-146`) — điều kiện lạ; chi tiết để báo cáo 02 kiểm.

---

## 8. Kết luận — các LOẠI phụ lục áp được cho HĐ bán HRM

HRM gộp HĐ hãng / HĐ dự án / HĐ nguyên tắc thành 1 HĐ ⇒ quy về 3 loại nghiệp vụ (đơn hàng nguyên tắc type 8 không phải phụ lục):

| # | Loại PL cho HĐ bán HRM | Tương ứng ERP | Số dòng thật | Gần nhất (DB rehearsal) | Ghi chú thiết kế |
|---|---|---|---|---|---|
| A | **Phụ lục bổ sung** (thêm hàng/dịch vụ/chi phí từ 1 báo giá mới cùng khách + bảng giá; cộng vào giá trị HĐ; HTHT/duyệt như HĐ) | 2 + 5 | 1.141 + 213 = **1.354** | 21/10/2026 | 5 khác 2 chỉ ở loại báo giá + tên màn "Phân tích giá" ⇒ HRM gộp 1 loại |
| B | **Phụ lục giảm** (giảm số lượng hàng / chi phí / vận chuyển đã ký; trừ giá trị; duyệt xong trừ SL dòng HĐ) | 3 + 6 + 10 | 1.067 + 45 + 75 = **1.187** | 21/10/2026 (type 3); 24/09/2026 (6); 15/10/2026 (10) | 6/10 thêm trần `max_value_contract` khi trưởng phòng duyệt; 10 form gọn, không trừ `payed_cost`. Cha có thể là HĐ hoặc 1 PLBS |
| C | **Phụ lục bổ sung kiểu nguyên tắc** (bổ sung mã hàng / **điều chỉnh giá** trong khung bảng giá; KHÔNG cộng giá trị HĐ; kế thừa điều khoản thanh toán + mẫu in của HĐ; hết hiệu lực theo HĐ) | 9 | **628** | 20/10/2026 | Chỉ cần nếu HĐ bán HRM có dùng như HĐ nguyên tắc (khung giá + nhiều đơn hàng). Cần user chốt |
| — | Phụ lục thay đổi điều khoản (chỉ lời văn) | `contract_term_annexes` | 0 | — | ERP không còn dùng; muốn có thì là loại mới, không phải port |
| — | PL HĐ cũ / HĐ dịch vụ / HĐNT cũ / HĐ dự án cũ | `contract_annexes`, `service_contract_annexes`, `RuleContractAnnex`, `ContractAdditionAnnex`, `ServiceContractAdditionAnnex` | 0 | — | Code chết, bỏ |

Đã kiểm bằng: đọc code trên `origin/gop_db` (các file:dòng ở trên) + SELECT trên `hrm_erp_rbac_rehearsal` (đếm theo type × status,
theo type của cha, cột `total_after_adjustment`, loại báo giá, dòng hàng trùng HĐ cha, `is_zt`).

### Chưa kiểm xong
- Vì sao type 5/6/10 chỉ có status 3 (không có Đang tạo / Chờ duyệt / Từ chối) trong DB.
- Middleware của group route ngoài cùng cho `principleContract.denyApprove` (mục 7.1).
- Chưa mở màn ERP thật (Playwright) để đối chiếu giao diện form PLBS HĐNT / PLG ĐHNT — mô tả form lấy từ blade.
- Chưa so chi tiết `FirmContractAdditionAnnexStoreRequest` / `FirmContractAnnexStoreRequest` theo type (giả định giống 2/3 vì cùng request class; báo cáo 01/02 nên chép rule).
- HDDA / HĐNT có quyền xem/duyệt riêng ngoài `sale.hop_dong_nguyen_tac.approve` không — chưa tra Catalog quyền.
