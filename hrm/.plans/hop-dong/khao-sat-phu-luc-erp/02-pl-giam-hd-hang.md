# 02 — Phụ lục GIẢM của HĐ hãng ERP (`firm_contracts.type = 3`)

> Khảo sát 27/11/2026. Mọi `file:dòng` tính theo `origin/gop_db` của repo ERP `TanPhatDev` (đọc bằng `git show`).
> DB đối chiếu: `hrm_erp_rehearsal` qua tinker (chỉ SELECT).
> Ký hiệu: ✅ = đã kiểm trong code/DB · ⚠️ = chưa kiểm xong / suy luận.

## 0. Tệp nguồn

| Vai trò | File |
|---|---|
| Controller | `app/Http/Controllers/Sale/Firm/FirmContractAnnexesController.php` (397 dòng) |
| Service | `app/Services/Sale/Firm/Contract/FirmContractAnnexService.php` (598 dòng) |
| Request | `app/Http/Requests/Sale/Firm/Annex/FirmContractAnnexStoreRequest.php`, `...UpdateRequest.php` (cả 2 `extends BaseRequest`) |
| Datatable | `app/Datatables/Sale/Firm/FirmContractAnnexDatatable.php` (dùng chung query `FirmContractDatatable::searchByFilter`) |
| Model | `app/Model/Sale/Firm/Contract/FirmContract.php` (cùng bảng `firm_contracts` với HĐ) + `FirmContractTabProduct` (`firm_contract_tab_products`) + `FirmContractCost` (`firm_contract_costs`) |
| View | `resources/views/sale/firm/annexes/{index,create,edit,form,formJs,show,payment-info}.blade.php` (thư mục `principle/` là cho DHNT_PLG type 10 — ngoài phạm vi) |
| JS AngularJS | `resources/views/partials/classes/sale/firm/contract/FirmContractAnnex.blade.php`, `FirmContractAnnexProduct.blade.php`, `FirmContractAnnexCost.blade.php` |
| In | `app/Services/PrintTemplate/FirmContractPrint.php` qua `FirmContractController@print`. ✅ **`PrintContractAnnexService` KHÔNG dùng cho PL giảm HĐ hãng** — chỉ dùng ở `ContractAnnexController:423` và `ServiceContractAnnexController:444` (HĐ bảng cũ `contracts` / HĐ dịch vụ). |
| Route | `routes/web.php:3993-4004` (prefix `firm-contracts-annexes`) |

Controller dùng chung cho 3 loại PL giảm: `PL_GIAM=3`, `HDDA_PLG=6`, `DHNT_PLG=10` (`FirmContract.php:62-72`). Tên hiển thị `TITLE[3] = 'Phụ lục giảm'` (`FirmContract.php:74-85`).

---

## 1. Lập từ đâu — điều kiện HĐ gốc — số lượng PL

### 1.1 Điểm vào ✅
- Menu cột HĐ ở màn **Danh sách HĐ** (`FirmContractDatatable.php:192-196`): mục `Lập phụ lục giảm` → `GET firm-contracts-annexes/create?firm_contract_id={id}&contract_type={type}`. Hiện khi `canAdditionAnnex()`.
  (title HTML ghi nhầm `Lập phụ lục bổ sung`, chữ hiển thị đúng `Lập phụ lục giảm`.)
- Menu cột ở màn **Danh sách Phụ lục bổ sung** (`FirmContractAdditionAnnexDatatable.php:122-124`): cũng có `Lập phụ lục giảm` cho chính dòng PLBS (trừ PLBS HĐ nguyên tắc type 9) ⇒ **PL giảm có thể có cha là một PLBS (type 2)**, không chỉ HĐ gốc.
  - DB ✅: 1.067 PL giảm type 3 → cha type 1 (HĐ) **874**, cha type 2 (PLBS) **193**.
- Menu không có nút "Thêm mới" ở danh sách PL giảm (`index.blade.php:129` bị comment).
- `create()` (`Controller:61-80`) đổi `contract_type` của cha thành loại PL: 1/2/3 → `PL_GIAM` (3); 8/10 → `DHNT_PLG`; còn lại (4, 5, 6, **và cả 7, 9**) → `HDDA_PLG`.

### 1.2 Điều kiện HĐ gốc ✅
`canAdditionAnnex()` (`FirmContract.php:1417-1420`):
```php
return $this->created_by == auth()->id() && in_array($this->status, [self::CO_HIEU_LUC]);
```
- Chỉ **người lập HĐ gốc** (created_by) và HĐ (hoặc PLBS) đang **Có hiệu lực (3)**.
- **Không kiểm mã quyền nào**. Route nhóm `firm-contracts-annexes` không gắn `checkPermission` (`routes/web.php:3993-4004`); `FirmContractAnnexStoreRequest::authorize()` trả `true`.
- ⚠️ Điều kiện này **chỉ là ẩn/hiện mục menu**. `create()` và `store()` **không kiểm lại** trạng thái/người lập của HĐ cha — gõ URL `create?firm_contract_id=X` với HĐ bất kỳ vẫn mở form và lưu được (đọc code; chưa chạy thử).
- DB ✅: 1.067/1.067 PL giảm có `created_by` = `created_by` của cha (thực tế chỉ người lập HĐ tạo).
- Tên quyền liên quan (nguyên văn, Catalog `hrm-api/app/Support/Permissions/Catalog/sale.php`): `Duyệt hợp đồng` (`sale.hop_dong.approve`) chỉ gate **mục menu** "Phụ lục giảm chờ duyệt" (`topmenubar.blade.php:2055-2062`); `Xem hợp đồng` (`sale.hop_dong.view`, phạm vi 1-4) gate phạm vi danh sách `type=all`. Không có quyền riêng cho PL giảm.

### 1.3 Một HĐ mấy PL giảm ✅
- **Không giới hạn**. Không có kiểm "đang có PL giảm chờ duyệt" — tạo song song nhiều PL giảm Đang tạo/Chờ duyệt được.
- DB: số PL giảm / 1 cha: 1 PL = 714 cha · 2 = 104 · 3 = 27 · 4 = 11 · 5 = 2 · 10 = 1.

### 1.4 Giảm trên HĐ đã có PLBS ✅
- Dữ liệu lấy cho form: `getDataForAnnex($id)` (`Service:36-152`) — hàng hoá là `firm_contract_tab_products WHERE firm_contract_id = <cha>` (`Service:92-110`) ⇒ **chỉ hàng của chính chứng từ cha**. PL giảm lập từ HĐ gốc KHÔNG thấy hàng của PLBS; muốn giảm hàng PLBS thì phải lập PL giảm từ dòng PLBS (vì vậy có 193 PL giảm cha là PLBS). Chi phí cũng vậy (`Service:113-120`).
- Giá trị "trước điều chỉnh" (`total_before_adjustment`) = `final_total_after_vat` (`Service:133-150`):
  `total_after_vat` của cha + Σ PLBS Có hiệu lực − Σ PLG Có hiệu lực, **NHƯNG nhánh trừ PL giảm nằm trong `if($delivery_before_vat > 0)`** ⇒ HĐ không có phí vận chuyển (hoặc đã hạch toán VC) thì các PL giảm đã duyệt trước **không bị trừ**. Xem lỗi L1.
- Ví dụ thật (HĐ id 22668, không có VC): PLBS1 +483.786, PLBS2 +1.015.951, PLG1 −1.083.633, PLBS3 +140.000, PLG2 −454.738 (đều Có hiệu lực) → PLG3 (id 29978) lưu `total_before_adjustment = 161.148.180` = 159.508.443 + 483.786 + 1.015.951 + 140.000 — **bỏ qua PLG1, PLG2**. Trong khi PLBS3 (id 25715) lưu `total_before_adjustment = 159.924.547` = có trừ PLG1 (service PLBS dùng `FirmContractService.php:196-206`, không có điều kiện VC).

---

## 2. Form lập / sửa

Tiêu đề trang: `Lập Phụ lục giảm hợp đồng hãng` (create.blade:10) · `Phụ lục giảm hợp đồng hãng: {code}` (edit.blade:10) · `Chi tiết Phụ lục giảm: {code}` (show).

### 2.1 Khối "Thông tin Hợp đồng - Khách hàng" (form.blade:16-130) — hầu hết chỉ đọc, lấy từ HĐ cha
Góc phải header: `Ngày tạo: <% form.created_time %>`.

| Nhãn (nguyên văn) | Ghi chú |
|---|---|
| `Hợp đồng` (*) | mã HĐ cha, disabled; nút kính lúp `searchContract.open()` **không có định nghĩa** trong formJs (nút chết) |
| `Số phụ lục` (*) | disabled, FE tự gợi ý `<mã cha>_PLG<n>` |
| `Khách hàng` · `Điện thoại` · `Địa chỉ` · `CMND/MST` · `Ngày cấp` · `Nơi cấp` | disabled |
| `Người đại diện` · `Chức vụ` · `Bảng giá` | chỉ hiện khi `customer_type > 1` (tổ chức) |
| `Diễn giải ` | ô nhập DUY NHẤT của khối (→ `note`); **chỉ hiện khi KH tổ chức** (`ng-if="form.parent_contract.customer_type > 1"`, form.blade:122-127) |

### 2.2 Khối "Thông tin hàng hóa" — 5 tab (form.blade:131-421)
Tab: `Hàng hóa` · `Dịch vụ đính kèm` · `Chi phí` · `Vận chuyển` (chỉ khi `allowDiscountDelivery`) · `Mẫu in (*)`.

**Tab Hàng hóa** — cột: `STT`, `Ảnh`, `Tên hàng` (+ nút `Thêm ghi chú`), `Model`, `Mã hàng`, `ĐVT`, `Số lượng` gộp 2 cột `Trên hợp đồng` | `Giảm`, `Đơn giá`, `Thành tiền`, `Doanh số vượt trội`, `Đơn giá bán`, `Thành tiền bán`, `Giảm giá`, `Đơn giá sau giảm`, `Thành tiền sau giảm`, `VAT`, `Thành tiền bán sau VAT`, `Nhóm`, nút `+` / `−`. Rỗng: `Chưa có hàng hóa nào`.
- Nút `+` mở popup chọn hàng dùng chung với `{firm_contract_id: <cha>}` → banner `Chỉ hiện hàng thuộc hợp đồng gốc` (`partials/modals/js/searchProductJs.blade.php`). Chọn 1 mã → `addProduct()` (FirmContractAnnex.blade:97-110) thêm **mọi dòng của mã đó** trong `final_products` của cha (mỗi nhóm/tab 1 dòng, khoá = `product_id + root_firm_contract_tab_id`), **SL Giảm mặc định = toàn bộ SL còn được giảm**; chọn lại mã đã có thì `quantity++`.
- Chỉ sửa được ô `Giảm` (SL). Giá, chiết khấu, VAT, nhóm copy nguyên từ dòng HĐ cha — **không giảm giá trị/đơn giá được**, chỉ giảm SL hoặc bỏ mã (giảm hết SL).
- "SL trên hợp đồng" (`contract_quantity`) — **giới hạn giảm** ✅ (`Service:58-110`):
  ```
  contract_quantity = GREATEST( fctp.quantity
                                − (fctp.exported_qty + fctp.returned_qty)
                                − (SL đang yêu cầu ở kho wr.qty + SL đang yêu cầu xuất pr.qty), 0)
  ```
  - `fctp.quantity` = SL hiện tại của dòng HĐ cha (đã bị trừ bởi các PL giảm đã duyệt trước, xem §5).
  - `pr.qty` = Σ `product_export_request_tab_products.qty` của **YC xuất hàng** (`product_export_requests`) loại `XUAT_BAN_HD_HANG`, `is_completed = false`, `status IN (7,2,3)`, `need_export = true`, và chưa có đề nghị xuất kho hoặc đề nghị xuất kho `status = 3`.
  - `wr.qty` = `warehouse_export_request_tab_products.qty` của **đề nghị xuất kho** (`warehouse_export_requests`) loại `XUAT_BAN_HD_HANG`, `is_complete = false`, `status ∉ {3,5}`, `need_export = true`. ⚠️ subquery `select werd.qty` + `groupBy` **không SUM** (dòng 79) — nhiều dòng cùng mã chỉ lấy 1 giá trị (chưa chạy thử để chứng minh lệch).
  - ⇒ Không giảm được phần **đã xuất**, **đã trả lại**, **đang có YC xuất / đề nghị xuất kho mở**. Hàng **đang giữ (YC xuất giữ)** KHÔNG bị trừ ra.
  - PL giảm khác đang **Chờ duyệt/Đang tạo không giữ chỗ** SL ⇒ 2 PL giảm song song có thể cùng giảm 1 phần SL.
- FE chặn: setter `quantity` tự **kéo về `contract_quantity`** nếu gõ lớn hơn (FirmContractAnnexProduct.blade:30-35) — không báo lỗi.
- BE (store/update) **không kiểm** `quantity ≤ contract_quantity`; chỉ `min:1`. Lúc **duyệt** mới kiểm `quantity ≤ fctp.quantity` (SL tổng, không trừ đã xuất) — xem L4.
- **Hàng khuyến mại**: ✅ không giảm được. Nguồn hàng chỉ là `firm_contract_tab_products`; hàng KM nằm ở `firm_contract_combo_group_option_products` không được nạp. Bản in bỏ qua dòng con `child_parent_id != null` (FirmContractPrint.php:497-499) nhưng form vẫn hiện.
- `Thêm ghi chú`: nhập được nhưng **không được lưu** (syncProducts không đọc `$product['note']`, copy `note` của dòng HĐ cha qua `replicate()` — `Service:305-316`) và rule `products.*.note => nullable|numeric|min:1` ⇒ gõ chữ sẽ **fail validate** (lỗi L6).

**Tab Dịch vụ đính kèm / Chi phí** — cột: `STT`, `Tên dịch vụ` / `Tên chi phí`, `Đơn giá`, `Doanh số vượt trội`, `TT sau điều chỉnh`, `Giảm giá`, `Giá trị trước VAT`, `VAT` (`%` | `Số tiền`), `Giá trị sau VAT`, `+`/`−`. Rỗng: `Chưa có dịch vụ đính kèm nào` / `Chưa có chi phí nào`.
- Popup chọn (`searchCost`, formJs:46-94) tiêu đề `Dịch vụ đính kèm` / `Chi phí`, cột `Tên dịch vụ đính kèm`/`Tên chi phí`, `Ngày tạo`.
- Nguồn: chi phí của cha với `is_decrease = false AND exported = false` (`Service:113-131`), tách theo `revenue_calculation` (1 = dịch vụ đính kèm, 0 = chi phí). ⇒ **Giảm cả khoản**, không giảm 1 phần giá trị; khoản đã hạch toán (`exported`) không giảm được.
- BE gộp mọi dòng chi phí cùng `cost_id` chưa xuất của cha thành 1 dòng (`syncCosts`, `Service:326-354`).

**Tab Vận chuyển** (form.blade:342-370) — chỉ khi `parent.accounted_delivery_cost == 0 && contract_delivery_cost > 0` (JS:337-342). Cột: `STT`, `Tên dịch vụ` (cố định `Chi phí vận chuyển`), `Giá trị trên HĐ`, `Giá trị giảm` (ô nhập), `VAT`, `Giá trị sau VAT`.
- `Giá trị trên HĐ` = `delivery_before_vat` cha (nếu chưa hạch toán VC) + VC các PLBS có hiệu lực − `delivery_decrease_annex` các PL giảm có hiệu lực (`Service:133-150`).
- Nhập > giá trị trên HĐ → FE tự kéo về bằng (JS:348-351). Chia tỷ lệ ra `delivery_cost/extra/discount` theo cha (JS:365-390); VAT = `delivery_vat_percent` của cha.

**Tab Mẫu in (*)** — select `Chọn mẫu in` + CKEditor nội dung. Danh sách mẫu theo loại KH (JS:79-87):
KH cá nhân (`customer_type == 1`) → mẫu id **91** `PHU_LUC_GIAM_HOP_DONG_BAN`; còn lại → id **96** `PHU_LUC_GIAM_HOP_DONG_BAN_TO_CHUC` (`ReportTemplate.php:99,104,630-642`). Đổi mẫu khi đã có nội dung → swal `Thông tin mẫu in sẽ bị thay đổi!` / `Bạn có chắc chắn muốn thực hiện?` / `Xác nhận` / `Hủy`. DB: template 96 = 992 PL, 91 = 75 PL.

### 2.3 Khối "Thông tin thanh toán" (payment-info.blade) — chỉ hiển thị, ẩn khi `is_hide_price`
- Bảng `Theo Phụ lục giảm`: dòng `I Hàng hóa`, `II Dịch vụ đi kèm`, `III Chi phí`, `IV Vận chuyển`, `Tổng cộng`, `Thưởng NVKD`; cột `STT`, `Nhóm`, `Thành tiền`, `Doanh số vượt trội`, `Giảm giá`, `Thành tiền trước thuế`, `Thuế VAT`, `Thành tiền sau thuế`.
- Bảng `Tổng hợp theo hợp đồng`: = cột tương ứng của **HĐ cha (giá trị gốc)** − PL này. Không tính các PLBS/PLG khác (lệch với `total_before_adjustment`).
- **Không có tiến độ thanh toán** (DB: 0 dòng `firm_contract_process_payments` thuộc PL giảm type 3), không có ô đính kèm (DB: 0 dòng `files` table=`firm_contracts` cho PL giảm).

### 2.4 Cột phải (chỉ đọc, từ HĐ cha)
`Tài khoản ngân hàng` (Số tài khoản, Tên tài khoản, Ngân hàng, Tỉnh/TP, Chi nhánh) · `Liên hệ` (Tên liên hệ, Địa chỉ liên hệ, Điện thoại ) · `Tài khoản công ty` (Số tài khoản, Tên tài khoản, Ngân hàng, Chi nhánh) · `Ký hợp đồng` (`Ký duyệt` (*) = người ký HĐ cha + chức danh snapshot). Không chọn người duyệt (include `searchEmployee_v2` ở formJs:39 với `chooseApprover` — class không có hàm này, code chết).

### 2.5 Công thức tiền (JS `FirmContractAnnex.blade.php`)
- Dòng hàng: `total_cost = SL×price`; `total_extra = SL×price_extra`; `discount = SL×price_discount`; `total_cost_after_discount = round((price_with_extra − price_discount)×SL)`.
- Tổng hàng: `before_vat = Σtotal_cost + Σextra − Σdiscount`; `vat = round(Σ SL×allocated_price×vat%/100)` (JS:227-232); `after_vat = before + vat`.
- Cột `Thành tiền bán sau VAT` ở dòng = `total_cost_with_extra×(1+vat%)` — **trước giảm giá** (lệch với tổng, L9).
- DV/CP: cộng thẳng `price`, `value_extra`, `value_discount`, `vat_cost` của khoản.
- Tổng = hàng + DV + CP + VC. `total_market_costs` (Thưởng NVKD) = (before_vat hàng + DV) × tỷ lệ Thưởng NVKD/(hàng+DV) của cha. `vat_extra_cost` (thuế TNCN tạm tính) tính ngầm, không hiện.
- BE nhận nguyên các tổng từ FE và lưu (không tính lại) — `Controller:94-151`.

### 2.6 Nút
`Lưu` (status 1 = Đang tạo) · `Lưu & gửi duyệt` (status 2 = Chờ duyệt) · `Hủy` (về danh sách `?type=all`). Thành công → về danh sách + toast `response.message`; lỗi validate → toast `Thao tác thất bại`; lỗi mạng → `Đã có lỗi xảy ra`.

---

## 3. Validate & số phụ lục

### 3.1 Rule BE — Store (`FirmContractAnnexStoreRequest.php:25-67`)
```
type in:3,6,10 (required) · code required|unique:firm_contracts · parent_contract_id required|exists
template required · template_id required|exists:report_templates · status required|in:1,2
delivery_decrease_annex nullable|numeric|min:0|max:999999999999
delivery_after_decrease_annex nullable|numeric|max:999999999999 · delivery_cost nullable|numeric|min:0|max:...
products nullable|array|min:1; products.*.root_firm_contract_tab_id required|exists:firm_contract_tabs
products.*.group_name required · products.*.product_id required|exists:products
products.*.contract_quantity required|numeric|min:1 · products.*.quantity required|numeric|min:1
products.*.note nullable|numeric|min:1
costs / revenue_costs nullable|array|min:1; *.cost_id required|exists:costs
```
"Phải có ít nhất 1 thứ": nếu không có `products`, `costs`, `revenue_costs` và `delivery_decrease_annex` rỗng/0 thì cả 4 thành required (`delivery_decrease_annex => required|min:1|max:...`, thiếu `numeric`).
Update (`...UpdateRequest.php:24-52`) giống Store nhưng **bỏ** `type`, `code`, `parent_contract_id` và **bỏ khối "ít nhất 1 thứ"** ⇒ sửa có thể lưu PL rỗng (đọc code).

**Áp cho cả `Lưu` (nháp)** — không nới required.

### 3.2 Câu lỗi (ERP `config/app.php` locale `en`, file `resources/lang/en/validation.php` đã Việt hoá)
- `required` → `Bắt buộc phải nhập` · `unique` → `Đã tồn tại trên hệ thống` · `exists`/`in`/`numeric` → `Không hợp lệ` · `min.numeric` → `Phải lớn hơn :min.` (vd SL 0.5 → `Phải lớn hơn 1.`) · `max.numeric` → `Không được lớn hơn :max.` · `min.array` → `Không hợp lệ`.
- `BaseRequest::failedValidation` trả HTTP 200 `{success:false, message:"Thao tác thất bại", errors}`.
- Chỗ hiện lỗi trên form: `parent_contract_id`, `code`, `products`, `products.{i}.quantity`, `delivery_decrease_annex`/`delivery_after_decrease_annex`, `template_id`, `template` (tab Mẫu in đỏ + icon, `title="Vui lòng kiểm tra lại mục này"`). **Không có chỗ hiện** lỗi `costs`, `revenue_costs`, `products.*.note` ⇒ chỉ thấy toast.
- Lỗi nghiệp vụ trước khi lưu (`Controller:89-92`, `225-228`): DSTC — `Không thể lập hợp đồng. Các hàng hoá sau chưa đủ điều kiện tính doanh số tiêu chuẩn:` + từng dòng `• <mã - tên>: chưa gắn tính chất hàng hoá` / `: tính chất "<tên>" chưa cài hệ số quy đổi DSTC` / `: hệ số quy đổi DSTC phải lớn hơn 0` (`Concerns/ValidatesProductNatureDstc.php:29-70,178-211`).
- Lỗi lúc duyệt (`Service:485-528`): `Có hàng hóa không hợp lệ` · `Hàng <tên hàng> không đủ số lượng` · `Có dịch vụ, chi phí không hợp lệ`. Không quyền duyệt: `Bạn không có quyền duyệt hiệu lực hợp đồng này!` (`Controller:308`).
- Xoá không được: `Không thể xóa!`; xoá xong: `Thao tác thành công!` (`Controller:347-366`).

### 3.3 Mã / số phụ lục ✅
- `FirmContract::generateAnnexCode($parent, $type)` (`FirmContract.php:388-433`): `<code chứng từ cha>_PLG<STT>`; STT = max số hiện có cùng họ PL giảm (type 3/6/10) của cha + 1, không tái dùng số đã xoá; vòng `while` chống trùng. Tính ở BE trong `store()` (`Controller:155-156`) **sau** validate — `code` FE gửi chỉ để qua rule `required|unique`.
- Cha là PLBS ⇒ mã dạng `..._PLBS5_PLG1` (vd id 29844).
- Có từ commit `cb663c5c30` (11/06/2026 "fix lỗi mã phụ lục"). Trước đó user tự gõ (`...-PL`, `...-PLG`, `...-PL01`). DB: 368/1.067 PL theo mẫu `_PLG`.
- Sửa không đổi mã (update không nhận `code`).

---

## 4. Trạng thái — luồng duyệt — thông báo

### 4.1 Trạng thái dùng cho PL giảm (`FirmContract::STATUSES`, dòng 100-167)
| id | Tên (nguyên văn) | Khi nào |
|---|---|---|
| 1 | `Đang tạo` | bấm `Lưu` |
| 2 | `Chờ duyệt` | bấm `Lưu & gửi duyệt` |
| 3 | `Có hiệu lực` (bộ lọc danh sách ghi `Đã duyệt`) | `Duyệt` |
| 4 | `Không duyệt` | `Không duyệt` |
| 13 | `Đóng` | khi **HĐ cha bị Đóng** — `FirmContractController@close` chuyển mọi `all_annexes` sang 13 (`FirmContractController.php:1015-1038`) |

DB ✅ type 3: status 3 = 1.050 · 1 = 10 · 4 = 3 · 13 = 3 · 2 = 1. Không có `HUY` (5).
Không có: huỷ duyệt PL giảm, chuyển duyệt, lịch sử duyệt riêng, thu hồi.

### 4.2 Ai duyệt ✅ — `canApprove()` (`FirmContract.php:1120-1155`), PL giảm luôn đi nhánh `approver_id` rỗng (store không gán người duyệt):
- Status phải = 2.
- User ∈ `EmployeeManageDepartment` của `department_id` PL (= phòng của người lập lúc tạo, gán ở hook `created`, `FirmContract.php:172-179`; `company_id` lấy qua accessor `EmployeeInfo::getCompanyIdAttribute()` = công ty đang chọn trong session).
- `is_market` của PL ≠ true.
- **PL giảm bỏ qua hạn mức `departments.max_value_contract`** (`... || $this->type == self::PL_GIAM || ...`, dòng 1146).
- **Không kiểm mã quyền nào** (kể cả `Duyệt hợp đồng`). Người lập nếu cũng là TP quản lý phòng thì tự duyệt được.
- Route duyệt có middleware `checkDueConfigsManager:Duyệt hợp đồng bán` (`routes/web.php:4001`) — chặn TP có NV quá hạn (`CheckDueConfigsManager.php`), trả `show_overdue_modal`.
- Nút ở màn chi tiết: `Duyệt` / `Không duyệt` / `Hủy` (show.blade:454-470), không có ô lý do. Danh sách: mục `Duyệt` dẫn sang màn chi tiết.
- Danh sách chờ duyệt `?type=waiting` (`FirmContractDatatable.php:343-360`) + ô dashboard `Phụ lục giảm Hợp đồng bán hàng chờ duyệt` (`HomeController.php:675-692`): status 2, cùng `company_id` user, `approver_id = user` HOẶC (`department_id` thuộc phòng user quản lý và chưa có approver).

### 4.3 Thông báo ✅ (`NotificationHelper::sendNotify`, không theo convention HRM)
- Mỗi lần lưu với status 2 (cả tạo lẫn sửa) → gửi **từng** NV quản lý phòng (`EmployeeManageDepartment` theo `department_id` PL): `Bạn có một phụ lục giảm của hợp đồng hãng cần duyệt từ <họ tên người lưu>`, link `firmContractAnnexes.show` (`Service:253-270`).
- Duyệt → người lập (`$request->approver_id ?: created_by`; FE không gửi `approver_id`): `<họ tên người duyệt> đã duyệt hiệu lực Phụ lục giảm của bạn.` (link show). Không duyệt → `<họ tên> không duyệt hiệu lực Phụ lục giảm của bạn.` (link edit) (`Controller:319-333`).

---

## 5. Khi PL giảm được DUYỆT — ảnh hưởng HĐ cha

`approve()` (`Controller:303-341`) → gán `status`, `approved_time`, `approver_id = người duyệt` → nếu 3: `validateProductsAndCosts()` rồi `FirmContractAnnexService::approve()` (`Service:534-579`):

| Hạng mục | Tác động | Kiểm |
|---|---|---|
| **SL hàng HĐ cha** | Trừ thẳng `firm_contract_tab_products.quantity` của dòng cha (theo `parent_id = root_firm_contract_tab_id` + `product_id`), không âm. ⇒ SL còn được xuất (= quantity − exported − returned) giảm tương ứng. Không ghi lại đơn giá/thành tiền dòng cha. | ✅ code + DB: dòng 257299 của HĐ 22668 quantity = 0 sau PLG3 giảm 1 |
| **Chi phí / DV đính kèm** | Đặt `is_decrease = 1` cho **mọi** dòng chi phí cùng `cost_id` chưa xuất của cha ⇒ biến mất khỏi danh sách chọn, được coi như "đã hạch toán" khi xét thanh lý. | ✅ code + DB: cost 2609 (HĐ 24158) `is_decrease=1` sau PL 29844 |
| **Vận chuyển** | `updateDeliveryDecreaseAnnex()` (dòng 586-597): cộng dồn `delivery_decrease_annex` vào cha, `delivery_after_decrease_annex` = còn lại (giảm hết thì = `delivery_before_vat` và 0). | ✅ code + DB: PL 29262 giảm 3.000.000 → cha 27791 `delivery_after_decrease_annex = 0` |
| **Giá trị HĐ cha** | `total_after_vat` và các cột tổng của cha **không đổi**. Giá trị sau điều chỉnh chỉ tính động (`final_total_after_vat`) hoặc nằm ở `payed_cost`. | ✅ DB 22668 total_after_vat giữ 159.508.443 |
| **`payed_cost` của cha** | Ghi = `total_after_adjustment` của PL ở **mọi lần lưu** (kể cả Đang tạo/Chờ duyệt), **không phải lúc duyệt** (`Service:239-250`). | ✅ code + DB: HĐ 28348 `payed_cost = 135.945.648` = `total_after_adjustment` của PL 29867 đang **Chờ duyệt** |
| **Công nợ** | Không sinh bút toán/`account_details` nào khi duyệt. Công nợ HĐ hãng hình thành theo phiếu xuất / thu tiền… (whitelist `AccountDetailService.php:138-150`; đoạn trừ PL giảm khỏi nợ đang comment). PL giảm chỉ làm **không xuất được phần đã giảm**. | ✅ code (không thấy ghi sổ); ⚠️ chưa rà hết các báo cáo công nợ |
| **HTHT (hỗ trợ hạch toán)** | Không có route `supportAccounting` cho PL giảm (view `annexes/support-accounting.blade.php` có nhưng không route). Báo cáo `RevenueStandardContractService::getDataAnnex` (dòng 101-140) có đọc PL giảm để tính "giảm vượt định mức"/thưởng. | ⚠️ chưa rà kỹ báo cáo |
| **Quyết toán** | `isApprovedAllAnnex()` (`FirmContractService.php:1670-1693`) chặn quyết toán khi còn PL (bổ sung/giảm) `Đang tạo` / `Chờ duyệt` / `Không duyệt`: `Hợp đồng có phụ lục giảm đang tạo.` / `... chưa duyệt.` / `... không duyệt.` | ✅ code |
| **Thanh lý** | `canCreateLiquidationRecord()` → `isExportedAndAccounted()` (`FirmContractService.php:1530-1665`): đòi mọi dòng hàng `quantity ≤ exported + returned`, mọi chi phí đã hạch toán **hoặc `is_decrease`**, VC còn lại (`delivery_after_decrease_annex`) = 0 hoặc đã hạch toán, và công nợ 1311 đã hết. ⇒ **Có**: duyệt 1 PL giảm hết phần chưa xuất + chi phí/VC chưa hạch toán là đủ điều kiện "xuất/hạch toán", HĐ thanh lý được nếu đã thu hết nợ. Lưu ý chỉ kiểm cha + PLBS, không có nhánh PL giảm (vì PL giảm không còn gì để xuất). Không tự thanh lý — người lập vẫn phải lập Biên bản thanh lý. | ✅ code; chưa chạy thử |
| **Biên bản nghiệm thu bàn giao** | `canHandoverAcceptanceRecord()` (`FirmContract.php:1391-1415`) đòi `quantity ≤ exported + returned` của cha + PLBS ⇒ cũng thông sau PL giảm. | ✅ code |
| **Huỷ duyệt HĐ cha** | `canCancelApprove()` trả false nếu cha có bất kỳ PL con (`FirmContract.php:1061-1078`). | ✅ code |
| **Màn HĐ cha** | Ô `Phụ lục giảm` liệt kê mã PL (trừ `TU_CHOI`, `HUY`, `DANG_TAO`) (`FirmContractController.php:1307-1313`, `contracts/form.blade.php:1357-1362`). | ✅ code |

Không duyệt (4): chỉ đổi trạng thái + thông báo; người lập sửa lại được. `getDataForEdit()` khi status 4 nạp lại `contract_quantity` mới nhất và `quantity = min(cũ, mới)`, **tự bỏ** dòng hàng/chi phí không còn ở HĐ cha (`Service:425-475`) — không báo user.

---

## 6. Sửa / Xoá / Xem / Danh sách / In

- **Sửa** (`edit`/`update`, `Controller:194-295`): `canEdit()` = `created_by == user (hoặc current_employee trong session)` **và** status ∈ {1 Đang tạo, 4 Không duyệt} (`FirmContract.php:957-965`). Không qua được → view `not_found`. Mục menu `Sửa phụ lục` (mở tab mới). Lưu lại xoá hết dòng hàng/chi phí của PL rồi chép lại từ cha (`syncProducts` chỉ chạy khi có ≥1 hàng — gửi rỗng thì **giữ hàng cũ**, `Service:292-319`).
- **Xoá** (`GET {id}/delete`): `canDelete()` = điều kiện như sửa. Xoá cứng (`removeFromDB`, `FirmContract.php:1710-1735`): xoá products/tabs/groups/costs/payments/... rồi xoá bản ghi. **Không hoàn `payed_cost` của cha** (L2). Menu `Xóa phụ lục` (class `delete` → popup xác nhận chung `partials.confirm`).
- **Xem** (`show`, `Controller:173-187`): `canView()` = trong phạm vi xem giá (người lập / người duyệt / quyền `Xem hợp đồng` theo phạm vi) **hoặc** phòng ban hỗ trợ / cộng tác viên / đang trong luồng duyệt **hoặc** có quyền `Xem hợp đồng ẩn giá` (`FirmContract.php:854-935`). Có quyền ẩn giá mà ngoài phạm vi ⇒ ẩn cột tiền + khối thanh toán (`FirmContractPriceHider::strip`). Không có tab lịch sử, không file.
- **Danh sách** (`index.blade.php`): tiêu đề `Danh sách Phụ lục giảm`. Cột: `STT`, `Số phụ lục` (link xem), `Số hợp đồng` (link HĐ cha), `Khách hàng` (`mã - tên`), `Người lập`, `Ngày lập`, `Người duyệt`, `Ngày duyệt`, `Trạng thái`, `Hành động`. Bộ lọc: `Số phụ lục`, `Số hợp đồng gốc`, `Số điện thoại` (⚠️ không thấy BE xử lý `customer_phone` trong `searchByFilter`), `Khách hàng`, `Trạng thái` (`Đang tạo`, `Chờ duyệt`, `Đã duyệt`, `Không duyệt`), `Người duyệt`, `Người lập`, `Mã hàng hóa`, `Tên hàng hóa`, `Model` + lọc thời gian. Menu: `Phụ lục giảm` (`?type=all`, phạm vi theo `Xem hợp đồng`: Tất cả/Công ty/Phòng/Bộ phận/chỉ của mình; Đang tạo chỉ người lập thấy — `FirmContractDatatable.php:375-418`) và `Phụ lục giảm chờ duyệt` (`?type=waiting`). Sau duyệt chuyển về `?type=approve` (status ∈ 2,3,4,8,9 và `approver_id = user`).
- **Xuất Excel** (`exportList`, `Controller:368-395`): < 3.000 dòng tải `danh_sach_phu_luc_giam_hop_dong_ban_vat_tu_hang_hoa_thiet_bi.xlsx`; ≥ 3.000 gửi mail: `Danh sách phụ lục giảm hợp đồng bán vật tư, hàng hóa, thiết bị sẽ được gửi về mail sau ít phút!`.
- **In** — mục `In hợp đồng & phụ lục` → popup `In hợp đồng`, chọn `Mẫu in`: `In hợp đồng` · `In phụ lục hàng hóa - mẫu 1` · `In phụ lục hàng hóa - mẫu 2` (cả 2 mẫu cùng URL `?template_type=1`), nút `IN`.
  - `In hợp đồng` → `FirmContractController@print` (`FirmContractController.php:1099-1130`): `fillReport(<nội dung template đã lưu trên PL>, FirmContractPrint::handlePrint())`. Với type 3 (`FirmContractPrint.php:123-127`, `484-621`): `{{CHI_TIET_HOP_DONG}}` = bảng `STT | Tên sản phẩm | ĐVT | SL Giảm | Đơn giá | Thành tiền | VAT` (đơn giá = `price_with_extra`) + khối `TỔNG THANH TOÁN`: `Tổng giá trị trước điều chỉnh phát sinh giảm` (= `total_after_vat` HĐ cha gốc), `Giá trị phát sinh giảm` (`total_before_vat`), `Thuế VAT giá trị phát sinh giảm`, `Tổng giá trị phát sinh giảm sau VAT`, `Tổng giá trị thanh toán sau điều chỉnh giảm` (= cha − PL); biến `{{SO_HOP_DONG_GOC}}`, `{{NGAY_DUYET_HOP_DONG_GOC}}`, `{{THANH_TIEN_BANG_CHU}}`, `{{SO_PHU_LUC}}`. **Chỉ in hàng hoá**, không in DV/chi phí/VC (đoạn DV bị comment). QR khi status ∈ {3,6,9,10}. Ẩn giá → `*****`.
  - Route in đặt **ngoài nhóm middleware đăng nhập** (`routes/web.php:71`) và `print()` không gọi `canView()`.

---

## 7. DB

### 7.1 Cột riêng / có dữ liệu ở PL giảm (bảng `firm_contracts`, type = 3)
- `parent_contract_id` (HĐ hoặc PLBS cha), `code`, `type = 3`, `status`, `note` (99/1.067 có), `template_id` (91/96), `template` (HTML đã soạn), `approver_id` (1.056 có), `approved_time`.
- Tổng giá trị: `total_product_*`, `total_revenue_*`, `total_other_*`, `delivery_*`, `total_cost/extra/discount/before_vat/vat/after_vat`, `vat_extra_cost_percent`, `vat_extra_cost`, `total_market_costs`.
- Riêng PL: `total_before_adjustment`, `total_after_adjustment` (= before − total_after_vat), `contract_delivery_cost` (281 có > 0), `delivery_decrease_annex` (88 có > 0), `delivery_after_decrease_annex`.
- Copy từ cha khi tạo (`copyDataFromParentContract`, `Service:179-224`): người ký + chức danh, `price_type`, `guarantee`, `need_install`, `has_invoice`, toàn bộ thông tin KH, người đại diện, TK ngân hàng KH, CMND, TK công ty.
- `is_zt` = NULL cho toàn bộ (danh sách lọc `whereNull('is_zt')`).
- Bảng con: `firm_contract_tab_products` (dòng PL: `firm_contract_id = PL`, `parent_id = 0`, `root_firm_contract_tab_id` = tab của cha, `quantity` = SL giảm, `contract_quantity` = SL còn giảm được lúc lưu, `root_quantity` = SL dòng cha lúc lưu, còn lại replicate dòng cha) — 2.051 dòng / 968 PL; `firm_contract_costs` — 35 PL có chi phí; 71 PL chỉ giảm vận chuyển; 7 PL vừa hàng vừa chi phí. Không dùng `firm_contract_tabs`, `firm_contract_process_payments`, `files`.

### 7.2 Số dòng theo status (type 3, tổng 1.067, tạo từ 08/08/2025 → 21/10/2026)
`3 Có hiệu lực` 1.050 · `1 Đang tạo` 10 · `4 Không duyệt` 3 · `13 Đóng` 3 · `2 Chờ duyệt` 1.

### 7.3 Ví dụ thật
- **id 29978** `…_PLG3`, cha HĐ id 22668 (type 1), Có hiệu lực 21/10/2026: 1 dòng hàng (product 45444, SL giảm 1, `contract_quantity` 1, `root_quantity` 1, đơn giá 2.300.000, chiết khấu 239.521, VAT 8%) → `total_after_vat` 2.225.317, `total_before_adjustment` 161.148.180 (sai, bỏ sót PLG1+PLG2), `total_after_adjustment` 158.922.863. Sau duyệt dòng cha 257299 `quantity` = 0.
- **id 29844** `…_PLBS5_PLG1`, cha là **PLBS** id 24158: chỉ giảm DV đính kèm cost_id 47 "Lắp thiết bị" 1.000.000 + VAT 80.000 → `total_after_vat` 1.080.000; dòng chi phí cha 2609 `is_decrease = 1`; `payed_cost` của PLBS 24158 = 88.197.863.
- **id 29262** `…_PLBS1_PLG1`: chỉ giảm vận chuyển 3.000.000 (+VAT 240.000) → cha 27791 `delivery_decrease_annex` 3.000.000, `delivery_after_decrease_annex` 0.

---

## 8. Lỗi / điểm lạ ERP

| # | Mô tả | Mức kiểm |
|---|---|---|
| L1 | `getDataForAnnex` chỉ trừ PL giảm đã duyệt khỏi "giá trị trước điều chỉnh" **khi cha còn phí VC** (`Service:142-145`). HĐ không có VC ⇒ `total_before_adjustment`/`total_after_adjustment` của PL giảm thứ 2 trở đi sai (bỏ sót các PL giảm trước). Service PLBS (`FirmContractService.php:196-206`) tính đúng ⇒ 2 loại PL lệch nhau. | ✅ code + DB (HĐ 22668: PLG3 bỏ sót 1.538.371) |
| L2 | `payed_cost` của cha bị ghi đè ở **mỗi lần lưu** PL (bổ sung lẫn giảm), kể cả Đang tạo/Chờ duyệt; không hoàn khi Không duyệt / Xoá. Giá trị = PL lưu sau cùng, không phải tổng thật. | ✅ code + DB (HĐ 28348 bị giảm khi PL còn Chờ duyệt; HĐ 22668 `payed_cost` = PLBS4 đang chờ) |
| L3 | PL giảm Chờ duyệt không giữ SL ⇒ nhiều PL song song cùng giảm 1 phần; lúc duyệt `approve()` âm thầm kẹp về 0. | ✅ code |
| L4 | Kiểm lúc duyệt (`validateProductsAndCosts`) so với `fctp.quantity` (SL tổng) chứ không so SL còn chưa xuất ⇒ hàng đã được xuất/đang YC xuất sau lúc lập PL vẫn duyệt giảm được, dẫn tới `quantity < exported_qty`. | ✅ code; chưa tái hiện |
| L5 | `approve()` gán & `save()` status **trước** khi validate; validate fail thì `return` mà không `rollBack` (dựa vào kết thúc request để huỷ transaction). Giá trị `status` từ request không validate (gửi 13, 1… vẫn nhận). | ✅ code; ⚠️ chưa chạy thử |
| L6 | `products.*.note` rule `numeric|min:1` + ghi chú nhập không được lưu (copy note dòng cha). Gõ chữ vào `Thêm ghi chú` ⇒ toast `Thao tác thất bại`, không ô nào đỏ. | ✅ code (DB: chỉ 8 dòng có note, đều từ cha) |
| L7 | `store()` có `dd($e)` trong `catch` (`Controller:162`) ⇒ lỗi khi lưu in dump thay vì trả JSON, không `rollBack`. | ✅ code |
| L8 | `delete()` thất bại redirect `route('sale.firm.annexes.index')` (dùng `$this->view` thay `$this->route`) — route không tồn tại ⇒ lỗi 500 thay vì `Không thể xóa!`. | ✅ code |
| L9 | Cột dòng `Thành tiền bán sau VAT` tính trên giá **trước** giảm giá; tổng VAT tính trên `allocated_price`. Bảng `Tổng hợp theo hợp đồng` lấy giá trị **gốc** của cha, bỏ qua các PL khác; bản in "Tổng giá trị trước điều chỉnh" cũng lấy `total_after_vat` gốc của cha (khác `total_before_adjustment`). Bản in không có DV/chi phí/VC. | ✅ code |
| L10 | Không kiểm quyền/điều kiện cha ở `create`/`store`; route không `checkPermission`; duyệt không cần mã quyền; route in công khai không kiểm `canView`. | ✅ code |
| L11 | Update request bỏ ràng buộc "phải có ≥1 hàng/chi phí/VC"; `syncProducts` gửi rỗng thì giữ hàng cũ nhưng `syncCosts` gửi rỗng thì xoá chi phí. | ✅ code |
| L12 | Ô `Diễn giải` chỉ hiện với KH tổ chức; nút tìm HĐ (`searchContract`) và `chooseApprover` là code chết; mẫu in `mẫu 2` trùng URL `mẫu 1`. | ✅ code |
| L13 | `create()` map loại cha 7 (HĐ nguyên tắc) / 9 sang `HDDA_PLG` (PL giảm HĐ dự án). | ✅ code (ngoài phạm vi type 3, chưa đối chiếu DB) |
| L14 | `wr.qty` trong công thức SL còn giảm không `SUM` (`Service:79`). `RevenueStandardContractService` dùng `$p->root_qty` (cột thực tế là `root_quantity`). | ⚠️ đọc code, chưa chạy thử |
| L15 | Rule `min:1` cho `quantity`/`contract_quantity` ⇒ không giảm được SL lẻ < 1 (hàng theo mét/kg). | ✅ code (DB: 0 dòng < 1) |

## 9. Chưa kiểm xong
- Không chạy thử UI/API (chỉ đọc code + đối chiếu DB). Các điểm L4, L5, L14 và việc `create?firm_contract_id=` bỏ qua `canAdditionAnnex` mới ở mức đọc code.
- Chưa rà hết các báo cáo/công nợ đọc PL giảm (`RevenueStandardContractService`, `DeclareDebtBeginning`, `SearchContractService:476`, báo cáo lãi/lỗ HTHT).
- Chưa rà luồng YC xuất hàng có dùng thêm điều kiện riêng về PL giảm hay chỉ dựa `quantity − exported`.
- Chưa đếm toàn bộ số PL giảm bị sai `total_before_adjustment` do L1 (mới chứng minh bằng 1 HĐ).
