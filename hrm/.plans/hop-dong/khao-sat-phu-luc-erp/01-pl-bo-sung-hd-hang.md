# 01 — Phụ lục bổ sung (PLBS) của HĐ hãng ERP — `firm_contracts.type = 2`

> Khảo sát 27/11/2026. Nguồn code: ERP `TanPhatDev` nhánh **`origin/gop_db`** (đọc bằng `git show`, mọi `file:dòng` bên dưới là của origin/gop_db).
> DB đối chiếu: `hrm_erp_rbac_rehearsal` (chỉ SELECT, qua tinker của `wt-thanh-ly-nguoi-lap/hrm-api`).
> Ký hiệu: **[code]** = đã đọc tới nơi tính giá trị · **[DB]** = đã đối chiếu dữ liệu · **[CHƯA KIỂM XONG]** = chưa lần hết.

---

## 0. Tóm tắt bản chất (đọc trước)

- **PLBS là một chứng từ HĐ riêng, cùng bảng `firm_contracts`**, `type = 2`, nối về HĐ gốc qua **`parent_contract_id`**. Nó có bộ con riêng y hệt HĐ (tabs, dòng hàng, groups VAT, chi phí, tiến độ thanh toán, HTHT riêng). [code+DB]
- **PLBS lập từ MỘT BÁO GIÁ MỚI** (`firm_quotation_id`, bắt buộc), không phải sửa số lượng HĐ gốc. Hàng hoá/SL/giá/VAT/dịch vụ/chi phí lấy nguyên từ báo giá đó; trên form chỉ nhập **Doanh số vượt trội, Giảm giá, vận chuyển, thưởng NVKD, tiến độ thanh toán, mẫu in, diễn giải**. [code]
- Thông tin khách hàng / người ký / tài khoản / bảng giá **copy từ HĐ gốc ở BE** (FE gửi gì cũng bị đè). [code]
- **Không cộng dòng hàng vào HĐ gốc**. Chỉ ghi đè 1 cột tiền trên HĐ gốc: `parent.payed_cost = total_after_adjustment` của PL (ngay khi LƯU, kể cả lúc Đang tạo). `parent.total_after_vat` giữ nguyên. [code+DB]
- **YCXH / xuất bán hàng mượn / YC hạch toán dịch vụ–chi phí lập trên chính PL**, nhưng **bút toán (account_details) ghi về HĐ gốc**. [code+DB]
- Duyệt: trưởng phòng (EmployeeManageDepartment của phòng lập) → Duyệt / Không duyệt / Chuyển duyệt cho người khác. HTHT của PL **kế thừa** TNDN + phòng thực hiện + quy chế đã duyệt của HTHT HĐ gốc. [code]

---

## 1. Lập từ đâu — điều kiện

### 1.1 Lối vào
- Màn **Danh sách HĐ** (`firmContract.index`), cột Hành động (bánh răng) của HĐ type 1: mục **"Lập phụ lục bổ sung"** → `GET /admin/sale/firm-contracts-addition-annexes/create?firm_contract_id={id}&contract_type={type}`.
  `app/Datatables/Sale/Firm/FirmContractDatatable.php:192-195` (HĐ thường/HĐDA), `:290-292` (HĐ nguyên tắc, type 7 → tạo type 9). ĐH nguyên tắc (type 8) không có mục này (`:193`).
- Ngay sau mục đó là **"Lập phụ lục giảm"** (cùng điều kiện, `:195`).
- Không có nút "Tạo mới" ở màn danh sách PLBS (dòng `create_link` bị comment — `resources/views/sale/firm/addition_annexes/index.blade.php:132`).
- JS create còn đọc `?firm-quotation=<id>` để nạp sẵn báo giá (`resources/views/sale/firm/addition_annexes/create.blade.php:45-51`), nhưng **không tìm thấy nơi nào sinh link có tham số này** (grep cả `app` + `resources`). [code]

### 1.2 Điều kiện HĐ gốc — `FirmContract::canAdditionAnnex()`
`app/Model/Sale/Firm/Contract/FirmContract.php:1417-1420`:
```php
return $this->created_by == auth()->id() && in_array($this->status, [self::CO_HIEU_LUC]);
```
- Chỉ **người lập HĐ gốc** + HĐ gốc **Có hiệu lực (3)**. **Không kiểm quyền (permission) nào**. [code]
- [DB] 1.141/1.141 PLBS có `created_by` = người lập HĐ gốc, `customer_id` và `price_type` trùng HĐ gốc.
- ⚠️ Điều kiện này **chỉ dùng để hiện nút**. `create()` và `store()` **không gọi lại** `canAdditionAnnex()` (xem mục 8).

### 1.3 Map loại HĐ gốc → loại PL (`FirmContractAdditionAnnexesController::create`, `:69-99`)
| `contract_type` HĐ gốc | type PL tạo ra | loại báo giá được chọn | view |
|---|---|---|---|
| 1 HĐ hãng (mặc định) | **2 PL_BO_SUNG** | `quotation_type = 1` BG_HANG | `addition_annexes/create` |
| 4 HĐ dự án | 5 HDDA_PLBS | 2 BG_DU_AN | như trên |
| 7 HĐ nguyên tắc | 9 HDNT_PLBS | 3 BG_HD_NGUYEN_TAC | `addition_annexes/principle/create` |

Tiêu đề trang: `Lập Phụ lục bổ sung {TITLE[contract_type gốc]}` → với HĐ hãng: **"Lập Phụ lục bổ sung Hợp đồng vật tư - Hàng hoá - Thiết bị"** (`create.blade.php:9-11`, `FirmContract.php:74-85`).

### 1.4 Số lượng PL
- **1 HĐ được nhiều PLBS**, không giới hạn. [code — không có chặn] [DB] 686 HĐ gốc có PLBS; phân bố số PLBS/HĐ: 1 PL: 438 · 2: 152 · 3: 43 · 4: 26 · 5: 13 · 6: 7 · 7: 4 · 8: 1 · 11: 1 · 12: 1.
- **Không chặn lập PL mới khi PL trước còn Đang tạo/Chờ duyệt.** [code]
- **PL có lập tiếp PL được không:**
  - Lập **PLBS từ PLBS: KHÔNG** — `FirmContractAdditionAnnexDatatable` không có mục "Lập phụ lục bổ sung". [code] [DB] 100% PLBS có HĐ gốc type 1.
  - Lập **Phụ lục giảm từ PLBS: CÓ** — mục **"Lập phụ lục giảm"** ở danh sách PLBS khi `canAdditionAnnex()` (PL Có hiệu lực + mình lập) → `firmContractAnnexes.create?firm_contract_id={id PL}` (`app/Datatables/Sale/Firm/FirmContractAdditionAnnexDatatable.php:122-124`). [DB] **193** PL giảm (type 3) có `parent_contract_id` trỏ vào 1 PLBS.

---

## 2. Form lập / sửa PLBS

View: `resources/views/sale/firm/addition_annexes/form.blade.php` (dùng chung create/edit/show). JS: class `FirmContractAdditionAnnex extends FirmContract` (`resources/views/partials/classes/sale/firm/contract/FirmContractAdditionAnnex.blade.php`) + `resources/views/sale/firm/contracts/formJs.blade.php` (dùng chung với HĐ).

### 2.1 Khối "Thông tin Hợp đồng - Khách hàng" (`form.blade.php:17-153`), góc phải: `Ngày tạo: …`
| Nhãn (nguyên văn) | Nguồn | Nhập? |
|---|---|---|
| **Hợp đồng** (*) | mã HĐ gốc; nút kính lúp `searchContract.open()` bị disable khi có id, và hàm `searchContract` **không được khai** trong formJs → thực tế cố định theo `firm_contract_id` trên URL. Màn xem: link sang HĐ gốc | không |
| **Báo giá** (*) | link báo giá + nút kính lúp `chooseQuotationModal.open()` (chỉ khi tạo mới, `ng-if="!form.id"`) | **chọn** |
| **Số phụ lục** (*) | tự sinh, disabled | không |
| Khách hàng · Điện thoại · Địa chỉ · CMND/MST · Ngày cấp · Nơi cấp | `form.parent_contract.*` (HĐ gốc), disabled | không |
| (chỉ KH tổ chức `customer_type > 1`) Người đại diện · Chức vụ · **Bảng giá** · **Diễn giải** | 3 ô đầu từ HĐ gốc (disabled); **Diễn giải** = `form.note` | Diễn giải **nhập** |

⚠️ Ô **Diễn giải** nằm trong khối `ng-if="form.parent_contract.customer_type > 1"` (`:122-151`) ⇒ **KH cá nhân không có ô Diễn giải**. [code] [DB] 191/1.141 PL có `note`.

Popup **chọn Báo giá** (`formJs.blade.php:100-127`): tiêu đề "Báo giá", cột `STT · Số báo giá · Khách hàng · Ngày lập`, ô lọc `Số báo giá`, `Khách hàng`. Lọc gửi lên `firmQuotation.searchData`: `type=contract` ⇒ `created_by = mình` **và** `status = DA_DUYET (2)` (`app/Datatables/Sale/Firm/FirmQuotationDatatable.php:159-161`), `quotation_type` theo bảng 1.3, `price_type` = bảng giá HĐ gốc, `customer_id` = KH HĐ gốc. Chọn xong gọi `/admin/sale/firm-quotations/{id}/getDataForContract` (`FirmQuotationController::getDataForContract`, `app/Http/Controllers/Sale/Firm/FirmQuotationController.php:391+`) — chặn `Báo giá đã chọn không hợp lệ` nếu `!canCreateContract()` và kiểm phân chia thị trường (`Báo giá đã chọn không thuộc phân công của phân chia thị trường của nhân viên`). Thành công: toast **"Thêm thành công"** (`partials/classes/sale/firm/contract/FirmContract.blade.php:525`).
`FirmQuotation::canCreateContract()` = người lập BG + BG `Đã duyệt` + không có hàng tạm (`app/Model/Sale/Firm/Quotation/FirmQuotation.php:490-498`).

### 2.2 Khối "Thông tin hàng hóa" — các tab (`form.blade.php:154-828`)
Tab: **Hàng hóa** · **Tổng hợp theo VAT** · **Dịch vụ đi kèm** · **Chi phí khác** · **Điều khoản thanh toán (\*)** · **Mẫu in (\*)** · (chỉ màn xem) **Xuất hàng** · **Phụ lục**.

**Tab Hàng hóa** — mỗi tab con = 1 tab của báo giá (`tab.name`):
- Hàng phân bổ: ô `Số tiền phân bổ` + radio `Số lượng` / `Giá trị` + nút **"Phân bổ"** (phân bổ doanh số vượt trội) (`:215-244`).
- Bảng cột: `STT · Tên hàng · Model · Mã hàng · ĐVT · Số lượng · Đơn giá · Thành tiền · Doanh số vượt trội · Đơn giá bán · Thành tiền bán · Giảm giá · Đơn giá sau giảm · Thành tiền sau giảm · VAT · Thành tiền bán sau VAT · Định mức đàm phán giá` (`:284-300`). Cột tiền ẩn khi `is_hide_price`.
- **Chỉ nhập 2 ô/dòng**: **Doanh số vượt trội** (`product.total_extra_cost`) và **Giảm giá** (`product.discount`). **Số lượng, Đơn giá, VAT KHÔNG sửa được** — lấy nguyên từ báo giá. Không thêm/xoá dòng trên form. [code]
- Dòng tô đỏ (`invalid`) khi cùng sản phẩm xuất hiện nhiều lần mà `price_with_extra` khác nhau (`checkValidTabProduct`, `FirmContract.blade.php:817-829`).
- Tab combo (`tab.tab_combo_product`): bảng `STT · Tên hàng · Model · Mã hàng hóa · ĐVT · SL` chỉ đọc.
- Chân tab (chỉ đọc): `Thành tiền · Doanh số vượt trội · Thành tiền sau điều chỉnh · Giảm giá đơn hàng · Thành tiền sau giảm giá · VAT · Thành tiền sau VAT`.

**Giá lấy từ đâu:** đơn giá/SL/VAT = dòng báo giá mới (`selectQuotation()` gán `this.tabs = quotation.tabs`, `FirmContract.blade.php:460-526`); BE dựng dòng PL từ `firm_quotation_tab_products` (`syncTabsFromQuotation`, `FirmContractService.php:778+`). Không đọc bảng giá trực tiếp — chỉ ép báo giá phải cùng `price_type` HĐ gốc ở bộ lọc popup.

**Mã mới hay tăng SL mã cũ:** PL là danh sách hàng độc lập của báo giá mới, có thể là mã mới hoặc trùng mã HĐ gốc. [DB] 3.699 dòng hàng PLBS, chỉ **619 dòng (17%)** trùng `product_id` với HĐ gốc, 83% là mã không có trong HĐ gốc.

**Tab Tổng hợp theo VAT** (`:414-515`): nhóm theo VAT, bảng `STT · Tên hàng · Model · Mã hàng · ĐVT · Số lượng · Đơn giá · Thành tiền · Doanh số vượt trội · Đơn giá bán · Thành tiền bán`, chân `Thành tiền · Doanh số vượt trội · Thành tiền sau điều chỉnh · VAT (% + giá trị) · Thành tiền sau VAT`. Chỉ đọc.

**Tab Dịch vụ đi kèm** (`:517-597`) = `revenue_costs` của BG, **Tab Chi phí khác** (`:599-680`) = `costs` của BG. Cột: `STT · Chi phí · Đơn giá · Doanh số vượt trội · TT sau điều chỉnh · Giảm giá · Giá trị trước VAT (thành tiền sau giảm) · VAT % · VAT Giá trị · Giá trị sau VAT · Ghi chú`. Nhập: **Doanh số vượt trội** (`value_extra`), **Giảm giá** (`value_discount`, có nút `%` mở popup **"Nhập % giá trị"** — nút `Hủy` / `Chấp nhận`). Có phân bổ `Số tiền phân bổ` + `Số lượng`/`Giá trị` + **"Phân bổ"**. Rỗng: `Không có chi phí`. [DB] 124 dòng chi phí trên PLBS.

**Tab Điều khoản thanh toán** (`:682-722`): bảng `STT · % thanh toán · Số tiền thanh toán` + dòng `Nội dung bổ sung...`. `ng-blur="form.checkPayment()"` tự thêm dòng cho % còn lại / cắt % vượt (`FirmContract.blade.php:303-329`). Tiến độ là **của riêng PL** (`firm_contract_process_payments.firm_contract_id = id PL`). [DB] 1.292 dòng tiến độ thanh toán trên PLBS.

**Tab Mẫu in** (`:724-757`): 2 tab con **"Mẫu in hợp đồng"** (CKEditor `form.template`) và **"Mẫu in phụ lục hàng hóa"** (`form.template_print_product`). Mặc định lúc tạo = nội dung `report_templates` **id 97 "Phụ lục bổ sung hợp đồng bán tổ chức"** và **id 106 "Phụ lục hàng hóa hợp đồng bán hàng"** (`create.blade.php:31-32`) — **luôn mẫu tổ chức**, kể cả KH cá nhân (mẫu 92 cho cá nhân được nạp vào `this.templates` nhưng không dùng, `FirmContractAdditionAnnex.blade.php:41-45`). Nội dung HTML được **lưu snapshot** vào `firm_contracts.template` / `template_print_product`. [DB] 1.120/1.141 PL có `{{SO_PHU_LUC}}` trong template.

**Tab Xuất hàng** (chỉ màn xem, `:758-801`): `STT · Tên hàng · Mã hàng · Model · ĐVT · Số lượng Đã lập · Đã xuất` — theo dòng hàng của **chính PL**.
**Tab Phụ lục** (chỉ màn xem, `:802-823`): 2 vùng **"Phụ lục giảm"** và **"Phụ lục bổ sung"** (rỗng: `Chưa có phụ lục`) = PL con của chính PL này.

### 2.3 Khối "Thông tin thanh toán" (`resources/views/sale/firm/addition_annexes/payment-info.blade.php`, ẩn khi ẩn giá)
Bảng `STT · Nhóm · Thành tiền · Doanh số vượt trội · Giảm giá · Thành tiền trước thuế · Thuế VAT · Thành tiền sau thuế`, các dòng **I Hàng hóa · II Dịch vụ đi kèm · III Chi phí · IV Vận chuyển · Tổng cộng**. Nhập được: **Vận chuyển → Doanh số vượt trội** (`delivery_extra`) + **giảm giá vận chuyển** (% / tiền), **giảm giá hàng hoá** (`total_product_discount`). Dưới bảng:
- **Giá trị trước điều chỉnh** = `parent_contract.final_total_after_vat` (FE) — tính ở `FirmContractService::getDataForAdditionAnnex` (`app/Services/Sale/Firm/Contract/FirmContractService.php:177-212`): `total_after_vat HĐ gốc + Σ PLBS Có hiệu lực − Σ PL giảm Có hiệu lực`.
- **Giá trị sau điều chỉnh** = trước điều chỉnh + `total_after_vat` của PL (`FirmContractAdditionAnnex.blade.php:48-62`).
- **Thuế TNCN tạm tính** (`vat_extra_cost_percent` + `vat_extra_cost`).
- **Thưởng NVKD** (%, tiền) + các dòng `Thưởng NVKD n` nhập tiền, nút `+` thêm dòng (`market_costs`). [DB] 223 PL có `total_market_costs > 0`.

### 2.4 Cột phải (tất cả chỉ đọc, từ HĐ gốc)
- **Tài khoản ngân hàng** (KH): Số tài khoản · Tên tài khoản · Ngân hàng · Tỉnh/TP · Chi nhánh.
- **Liên hệ**: Tên liên hệ · Địa chỉ liên hệ · Điện thoại.
- **Tài khoản công ty**: Số tài khoản · Tên tài khoản · Ngân hàng · Chi nhánh.
- **Ký hợp đồng**: **Ký duyệt** (*) (người ký HĐ gốc) + chức danh readonly (`partials.signer_title.readonly`, `signer_title_name` HĐ gốc).

### 2.5 Ô kế thừa ở BE — `copyDataFromParentContract` (`FirmContractService.php:352-431`)
BE đè các cột sau bằng giá trị HĐ gốc (bất kể FE gửi): `is_market, signer_id, signer_role_id, signer_title_id, signer_title_name, price_type, guarantee, need_install, has_invoice, customer_id, customer_name, customer_type, customer_address, customer_mobile, customer_fax, customer_contact_name, contact_address, customer_contact_phone, customer_deputy_id, deputy_name, deputy_role, account_number, account_name, bank_name, bank_branch, bank_province_id, vehicle_manufact_id, identity_card_number, identity_card_date, identity_card_place, company_account_id, company_account_number, company_account_name, company_bank_name, company_bank_branch`. (PL HĐ nguyên tắc type 9 copy thêm template + điều khoản công nợ.) [code]

### 2.6 Đính kèm
**PLBS không có đính kèm**: form không có ô chọn tệp; `store()`/`update()` không nhận `attachments` (`FirmContractAdditionAnnexesController.php:118-151`, `:244-269`). [code] [DB] 0/1.141 PL có `attachments`.

### 2.7 Nút cuối form (`form.blade.php:953-975`)
- Người duyệt mở form khi `canTranferApprove()` → chỉ nút **"Duyệt"** (link sang màn HTHT).
- Ngược lại (khi không phải màn xem): **"Lưu"** (`submitData(1)` ⇒ `status=1` Đang tạo) · **"Lưu & gửi duyệt"** (`submitData()` ⇒ `status=2` Chờ duyệt) · **"Hủy"** (về `firmContract.index` — danh sách HĐ, không phải danh sách PL).
- Lưu thành công → chuyển `firmContractAdditionAnnexes.index?contract_type=2&type=all` (tạo) / `?contract_type=2` (sửa) (`create.blade.php:36-40`, `edit.blade.php:35-39`).

---

## 3. Validate + số phụ lục

### 3.1 Request (`app/Http/Requests/Sale/Firm/AdditionAnnex/FirmContractAdditionAnnexStoreRequest.php`; Update ở file cùng thư mục)
Lỗi trả JSON `{success:false, message:"Thao tác thất bại", errors}` (`app/Http/Requests/BaseRequest.php`). Câu lỗi lấy từ `resources/lang/en/validation.php` (locale `en` nhưng file đã dịch): `required`/`required_without` = **"Bắt buộc phải nhập"**, `unique` = **"Đã tồn tại trên hệ thống"**, `exists`/`in`/`numeric` = **"Không hợp lệ"**, `min.numeric` = **"Phải lớn hơn :min."**, `max.numeric` = **"Không được lớn hơn :max."**, `min.array` = **"Không hợp lệ"**.

| Trường | Store | Update |
|---|---|---|
| `type` | `required\|in:2,5,9` | — |
| `code` | `required\|unique:firm_contracts` | — |
| `parent_contract_id` | `required\|exists:firm_contracts,id` | — |
| `firm_quotation_id` | `required\|exists:firm_quotations,id` | như store |
| `template`, `template_print_product` | `nullable` | **`required`** |
| `status` | `required\|in:1,2` | như store |
| `delivery_extra`, `delivery_discount` | `nullable\|numeric\|min:0\|max:999999999999` | như store |
| `delivery_discount_percent` | `nullable\|numeric\|min:0\|max:100` | như store |
| `tabs` | `nullable\|array\|min:1`; `tabs.*.firm_quotation_tab_id` required+exists; `tabs.*.products` `required_without:tabs.*.tab_combo_product\|array\|min:1`; product: `firm_quotation_tab_product_id`, `product_id`, `unit_id` required+exists; `price_extra` `nullable\|numeric\|min:0` | như store |
| `groups` | `nullable\|array\|min:1`; `groups.*.products` required; `product_id`, `unit_id` required+exists; `price_extra` `nullable\|numeric\|min:0` | như store |
| `costs.*.firm_quotation_cost_id` | `nullable\|exists` | **`required\|exists`** |
| `revenue_costs.*.firm_quotation_cost_id` | `required\|exists` | như store |
| `costs.* / revenue_costs.*` `value_extra`, `value_discount` | `nullable\|numeric\|min:0` | như store |
| `market_costs.*.amount` | `required\|numeric\|min:0\|max:999999999999` | như store |
| `contract_process_payments` | `nullable\|array\|min:1` | **`required\|array\|min:1`** |
| `contract_process_payments.*.amount` | `required\|numeric\|min:0\|max:999999999999` | như store |
| `contract_process_payments.*.percent` | `required\|numeric\|min:1\|max:100` | như store |
| `contract_process_payments.*.addition_content` | `nullable\|string` | như store |

### 3.2 Kiểm nghiệp vụ ở controller (`FirmContractAdditionAnnexesController::store`, `:106-173`)
1. `validateDifferencePrice` (`FirmContractService.php:216-267`): cùng `product_id-unit_id` mà `round(price_extra)` khác nhau → **"{Tên hàng} có chênh lệch giá"**.
2. `validateProductNatureDstc` (`app/Services/Sale/Firm/Contract/Concerns/ValidatesProductNatureDstc.php:29+`): hàng chưa gắn tính chất / tính chất chưa có hệ số DSTC / hệ số = 0 → chặn (câu do `buildProductNatureDstcMessage` dựng — chưa chép nguyên văn).
3. Báo giá `!canCreateContract()` → **"Báo giá đã chọn không hợp lệ"** (`:157-159`).
4. Lỗi khác: trả nguyên `$e->getMessage()`.
- Update (`:236-281`): không chạy 1, 2, 3; `!canEdit()` → trả view `not_found`.
- Lỗi mạng/500 ở FE: toast **"Đã có lỗi xảy ra"** (`formJs.blade.php:247-249`).

### 3.3 Số phụ lục
- **BE tự sinh, bỏ qua `code` FE gửi** (`:161-163`) bằng `FirmContract::generateAnnexCode($parent, $type)` (`FirmContract.php:409-433`): `"{mã HĐ gốc}_PLBS{STT}"`, STT = max số đuôi các PL cùng họ (2, 5, 9) của HĐ gốc + 1, **không tái dùng số đã xoá**, có vòng lặp chống trùng. Ví dụ [DB]: `HĐ_TPE_HN_KD2_26_1141_TT - TP_PLBS2`.
- FE cũng tính trước để hiển thị (`nextAnnexSeq`, `FirmContractAdditionAnnex.blade.php:14-38`) từ `all_annexes`.
- Cơ chế có từ commit `cb663c5c30` (11/06/2026 "fix lỗi mã phụ lục") nhưng dữ liệu theo khuôn `_PLBS` có từ 11/08/2025. [DB] **686/1.141** PL không theo khuôn này — mã cũ kiểu `{mã HĐ}-PL`, `-PL1`, `-PLCHDP` (do trước đây cho nhập tay).
- Sửa PL **không đổi mã** (update không nhận `code`).

---

## 4. Trạng thái + luồng duyệt

### 4.1 Trạng thái (`FirmContract.php:100-167`, dùng chung HĐ)
`1 Đang tạo` · `2 Chờ duyệt` · `3 Có hiệu lực` · `4 Không duyệt` · `13 Đóng` (+ các trạng thái HĐ khác không gặp ở PLBS). Màu do `getStatus($status, STATUSES)`.

[DB] PLBS theo status: **3 Có hiệu lực: 1.120 · 13 Đóng: 7 · 4 Không duyệt: 6 · 1 Đang tạo: 5 · 2 Chờ duyệt: 3**.

### 4.2 Gửi duyệt
- "Lưu & gửi duyệt" ⇒ `status=2`. Mỗi lần lưu với status 2, `saveFirmContractData` gửi thông báo cho **mọi NV quản lý phòng** (`EmployeeManageDepartment` của `department_id` PL = phòng người lập, gán ở hook `created`, `FirmContract.php:169-180`): **"Bạn có một phụ lục bổ sung Phụ lục bổ sung cần duyệt từ {tên người lập}"**, link màn HTHT (`FirmContractService.php:552-565`). (Lặp chữ vì ghép với `TITLE[2]`.)

### 4.3 Màn duyệt = màn HTHT (`firmContractAdditionAnnexes.supportAccounting`, view `support-accounting.blade.php`)
Tiêu đề **"Hỗ trợ hạch toán: {mã PL}"** (type 5: "Phân tích giá"). Khối: **Thông tin Khách hàng - Hợp đồng** (Khách hàng · Số hợp đồng · Bảng giá; link `{n} Hợp đồng chưa hoàn thành`) · **Thông tin hạch toán** (basic-info, phòng chính/hỗ trợ, kết quả kinh doanh nếu có quyền **"Xem đầy đủ hỗ trợ hạch toán"** `sale.ho_tro_hach_toan_day_du.view`; link **"Xem phân tích lãi lỗ"** nếu `canViewReportAnalysis()` = quyền **"Xem báo cáo phân tích lãi lỗ theo HTHT hợp đồng"** phạm vi ≥ công ty) · **Lịch sử duyệt** (`Tài khoản · Nội dung · Hành động · Thời gian`).

Nút (`:119-144`):
| Nút | Điều kiện |
|---|---|
| **Chuyển duyệt** | `canTranferApprove()` |
| **Không duyệt** | `canTranferApprove()` |
| **Duyệt** | `canApprove() && candisApprove()` **và** `!(department_main.regulation.change_approver \|\| form.switch_approve) \|\| isBigBoss` |
| **Hủy** | luôn (về `firmContract.index?type=approved`) |

- `canTranferApprove()` (`FirmContract.php:1158-1191`): có `approver_id` ⇒ chỉ đúng người đó + Chờ duyệt; chưa có ⇒ người thuộc `EmployeeManageDepartment` của phòng PL + Chờ duyệt. **Không kiểm permission.**
- `canApprove()` (`:1120-1155`): như trên, nhưng khi chưa có approver còn đòi `!is_market` **và** (`departments.max_value_contract` rỗng **hoặc** ≥ `total_after_vat` của PL). PLBS **không** được miễn hạn mức như PL giảm.
- `candisApprove()` (`:1229-1235`): true khi phòng của **người đang đăng nhập** KHÔNG bật `department_lead_disapprove_contract`.
- `isBigBoss` = quyền **"Duyệt chứng từ bán hàng và bảo hiểm với tư cách ban giám đốc"** (`sale.ban_giam_doc_chung_tu.approve`).
- **Chuyển duyệt**: mở popup chọn NV (`searchEmployeeType='Duyệt hợp đồng'`, `level=2`) → swal **"Bạn chắc chắn muốn chuyển hợp đồng này cho {tên} duyệt hiệu lực?"** + ô **"Ghi chú chuyển duyệt" (\*)**, bỏ trống: **"Bạn phải nhập ghi chú chuyển duyệt"**. [CHƯA KIỂM XONG] backend lọc danh sách NV theo type/level.
- **Không duyệt**: swal **"Bạn chắc chắn không duyệt hợp đồng này?"** + **"Ghi chú" (\*)**, trống: **"Bạn phải nhập ghi chú"**.
- **Duyệt** (BGĐ, thưởng thực hiện HĐ vượt quy chế): swal **"Tiền thưởng thực hiện hợp đồng vượt quy chế, bạn có đồng ý duyệt không?"**. FE còn chặn: **"Đề xuất không hợp lệ. Vui lòng kiểm tra lại mục 14.1!"**, **"Vui lòng chuyển duyệt để được phê duyệt đề xuất mới của bạn."**.
- Validate POST duyệt: `FirmContractApproveRequest` (TNDN %, phòng chính/hỗ trợ…) + **"Tổng tỷ lệ Doanh số tính thưởng năng suất của các phòng phải là 100%."** (`app/Http/Requests/Sale/Firm/Contract/FirmContractApproveRequest.php:66-93`).
- Route duyệt có middleware `checkDueConfigsManager:Duyệt hợp đồng bán` — chặn TP nếu phòng có NV quá hạn (`routes/web.php:3974`, `app/Http/Middleware/CheckDueConfigsManager.php`).

### 4.4 Xử lý duyệt (`FirmContractAdditionAnnexesController::approve`, `:314-400`)
- Chặn đầu: `!canTranferApprove()` → **"Không thể duyệt hiệu lực hợp đồng này. Vui lòng kiểm tra lại!"**.
- **Chuyển duyệt** (`approver_id` có): gán `approver_id`, ghi lịch sử `CHUYEN_DUYET`, vẫn Chờ duyệt, tính HTHT (status HTHT = 1). Thông báo cho người nhận: **"Bạn có một phụ lục bổ sung hợp đồng hãng cần duyệt hiệu lực từ {tên}"**.
- **Duyệt** (`status=1`) → `CO_HIEU_LUC`, `approved_time = now`, `approver_id = người duyệt`. Nếu `overMaxExtraPricePercent` (`FirmContractService.php:1493-1509`: người duyệt là TP phòng, `total_extra / total_cost * 100 > departments.max_extra_price_percent` của phòng người lập, và người duyệt KHÔNG có quyền **"Duyệt hợp đồng vượt hạn mức"** `sale.hop_dong_vuot_han_muc.approve`) → **"Phụ lục bổ sung hợp đồng hãng vượt quá hạn mức Doanh số vượt trội. Vui lòng chuyển duyệt BGD"** ⇒ đây là lối **"chuyển BGĐ"**: TP phải Chuyển duyệt cho người có quyền. Tính + lưu HTHT (status HTHT = 2). Thông báo người lập: **"{tên} đã duyệt hiệu lực phụ lục bổ sung hợp đồng hãng của bạn."**
- **Không duyệt** (`status=0`) → `TU_CHOI`, `approver_id = null`, `support_accounting.status = 0`. Thông báo người lập: **"{tên} không duyệt hiệu lực phụ lục bổ sung hợp đồng hãng của bạn."** (link màn Sửa).
- Nếu PL đã từng được chuyển duyệt (có `approver_id` cũ) thì khi Duyệt/Không duyệt còn báo cho toàn bộ TP phòng: **"Phụ lục bổ sung {mã} của {người lập} đã được {tên} phê duyệt."** / **"… đã được {tên} không duyệt."**.
- Thành công: **"Duyệt hỗ trợ hạch toán thành công"** (cả khi Không duyệt / Chuyển duyệt) → về danh sách PLBS.
- Không có thao tác **Hủy (status 5)** riêng cho PLBS; không có "Hủy duyệt" ở danh sách PLBS. **Đóng (13)**: chỉ xảy ra khi **Đóng HĐ gốc** — `FirmContractController::close` chuyển MỌI phụ lục (`all_annexes`, kể cả Đang tạo/Chờ duyệt) sang Đóng (`app/Http/Controllers/Sale/Firm/FirmContractController.php:1015-1038`). [DB] 7 PL Đóng, 3 trong đó chưa có HTHT.

### 4.5 HTHT của PL (`app/Services/Sale/Firm/Contract/FirmSupportAccountingService.php`)
- HTHT riêng của PL (`firm_support_accounting.contractable_id = id PL`).
- Kế thừa HĐ gốc: `discount_tndn_percent`, `tndn_percent` (`:88-93`, `:752-755`); **phòng chính + nhân viên + quy chế đã duyệt + phòng hỗ trợ** lấy từ HTHT HĐ gốc (`:586-597`).
- [DB] PL Có hiệu lực 1.120 → HTHT status 2 (đủ 1.120); Không duyệt / Đang tạo → không có HTHT; 1 PL Chờ duyệt có HTHT status 1 (đã chuyển duyệt).

---

## 5. Ảnh hưởng tới HĐ gốc khi PL có hiệu lực

| Nội dung | Hành vi | Kiểm |
|---|---|---|
| Dòng hàng / SL HĐ gốc | **Không cộng**. Dòng hàng nằm ở PL. | [code+DB] |
| `parent.total_after_vat` | **Không đổi**. Ví dụ PL 29828: HĐ gốc vẫn 1,366,306,022. | [DB] |
| `parent.payed_cost` | **Ghi đè = `total_after_adjustment` của PL** = (HĐ gốc + PLBS hiệu lực − PLG hiệu lực, tính lúc mở form) + PL này. Chạy trong `saveFirmContractData` **mỗi lần lưu PL**, kể cả Đang tạo (`FirmContractService.php:533-544`). | [code] [DB] 666/686 HĐ gốc có `payed_cost` = `total_after_adjustment` của PL (2/3) mới nhất |
| Báo giá dùng cho PL | chuyển `DA_LAP_HD` (3) khi lưu; xoá PL → trả về `DA_DUYET` (`FirmContract.php:1712-1716`). 1 BG chỉ dùng cho đúng 1 PL/HĐ. | [code] [DB] 0 trùng |
| YCXH / xuất bán hàng mượn / YC hạch toán dịch vụ, chi phí, chi phí vận chuyển / YC xuất giữ / xuất KM | **Lập trên chính PL** (menu ở danh sách PLBS, điều kiện `canProductExport()` = PL Có hiệu lực + mình lập, `FirmContract.php:1304-1307`). SL được xuất = dòng hàng của PL. | [code] [DB] 1.297 YCXH trên 908 PL; 99 YC hạch toán dịch vụ/chi phí; 97 YC xuất bán hàng mượn |
| Bút toán xuất hàng / hạch toán chi phí | **Ghi về HĐ gốc**: `ProductExportsController.php:899-905`, `ProductImportsController.php:912`, `ServiceAccountingController.php:160-166`, `BorrowSellsController.php:290` — "nếu là PLBS … lưu hạch toán về hợp đồng gốc". | [code] [DB] chỉ 2 dòng `account_details` trỏ vào 1 PL (id 9271, mã cũ) |
| Thu tiền / công nợ | Theo HĐ gốc (bút toán ở HĐ gốc). | [DB] 0 `bill_income_request_details` trỏ vào PL. [CHƯA KIỂM XONG] luồng chọn chứng từ ở màn đề nghị thu tiền |
| Biên bản giao nhận / bàn giao HĐ gốc | gộp hàng PLBS **Có hiệu lực** (chỉ type 2) vào bảng hàng (`app/Services/PrintTemplate/FirmContractPrint.php:1869-1960`, `:2504+`) | [code] |
| Biên bản thanh lý HĐ gốc | phải xuất + hạch toán hết cả HĐ gốc lẫn từng PLBS (`FirmContractService.php:1530-1584`) | [code] |
| Quyết toán HĐ gốc | chặn nếu có PL Đang tạo / Chờ duyệt / Không duyệt: **"Hợp đồng có phụ lục bổ sung đang tạo."** / **"… chưa duyệt."** / **"… không duyệt."** (`FirmContractService.php:1670-1694`) | [code] |
| Huỷ duyệt HĐ gốc | chặn khi HĐ gốc đã có bất kỳ PL nào (`canCancelApprove`, `FirmContract.php:1061-1076`) | [code] |
| Đóng HĐ gốc | chặn nếu PL có bút toán / YCXH; đóng xong kéo mọi PL sang Đóng | [code] |
| Báo cáo doanh số / kế hoạch | cộng doanh số PLBS vào HĐ gốc qua `parent_contract_id` (`ReportController.php:10932-10975`) | [code] — chưa đọc chi tiết công thức |

---

## 6. Danh sách / Xem / Sửa / Xoá / In

### 6.1 Danh sách PLBS — `GET /admin/sale/firm-contracts-addition-annexes?type=all` (menu "Đơn hàng - hợp đồng" → "Hợp đồng Vật tư - Hàng Hoá - Thiết bị" → **"Phụ lục bổ sung"**, `resources/views/layouts/topmenubar.blade.php:510`)
- Tiêu đề **"Danh sách Phụ lục bổ sung"**. Cột: `STT · Ngày lập · Số phụ lục · Số hợp đồng · Khách hàng · Tổng thanh toán · Người tạo · Người duyệt · Ngày duyệt · Trạng thái · Hành động` (`index.blade.php:96-108`).
- Lọc: `Số phụ lục · Số hợp đồng gốc · Số điện thoại · Khách hàng · Trạng thái · Người duyệt · Người tạo · Mã hàng hóa · Tên hàng hóa · Model` + lọc thời gian + lọc công ty/phòng (khi `type=all`). Nút xuất Excel `exportList` (< 3.000 dòng tải file `danh_sach_phu_luc_bo_sung_hop_dong_ban_vat_tu_hang_hoa_thiet_bi.xlsx`, ≥ 3.000 gửi mail: **"Danh sách phụ lục bổ sung hợp đồng bán vật tư, hàng hóa, thiết bị sẽ được gửi về mail sau ít phút!"**).
- Dữ liệu dùng chung `FirmContractDatatable::searchByFilter` (`app/Datatables/Sale/Firm/FirmContractDatatable.php:320-519`), `contract_type=2`, `whereNull('is_zt')`:
  - `type=all`: theo quyền **"Xem hợp đồng"** (`sale.hop_dong.view`) phạm vi Tổng công ty (hoặc có **"Xem hợp đồng ẩn giá"**) → tất cả; Công ty → `company_id` của mình (hoặc mình lập); Phòng → các phòng mình quản lý; Bộ phận → bộ phận mình quản lý; không quyền → chỉ mình lập. Ẩn Đang tạo của người khác (`:375-402`).
  - `type=waiting` (menu duyệt **"Phụ lục bổ sung chờ duyệt"**, hiện khi có **"Duyệt hợp đồng"** `sale.hop_dong.approve` — `topmenubar.blade.php:2052-2061`; thẻ trang chủ **"Phụ lục bổ sung Hợp đồng bán hàng chờ duyệt"** `HomeController.php:655-670`): Chờ duyệt + công ty mình + (được chuyển cho mình hoặc phòng mình quản lý chưa có approver) (`:343-359`).
  - `type=department`: quyền **"Xem báo giá, hợp đồng, phụ lục theo phòng và công ty"** phạm vi ≥ phòng.
  - không truyền `type` (`index`): chỉ mình lập.
- Hành động mỗi dòng (`FirmContractAdditionAnnexDatatable.php:63-137`): `In biên bản giao nhận - bàn giao` · `Xem HTHT` (canView) · `Duyệt` (canTranferApprove) · `Sửa hợp đồng` (canEdit) · `Xóa hợp đồng` (canDelete) · `Quản lý hợp đồng` + `Quản lý vận chuyển` (khi không Đang tạo/Chờ duyệt/Không duyệt) · `Yêu cầu xuất giữ` · `Yêu cầu xuất hàng` · `Yêu cầu xuất bán hàng mượn` · `Yêu cầu hạch toán dịch vụ` · `Yêu cầu hạch toán chi phí` · `Yêu cầu hạch toán chi phí vận chuyển` · `Yêu cầu xuất hàng khuyến mại` · `Lập phụ lục giảm` · `In hợp đồng & phụ lục`.

### 6.2 Xem chi tiết — `GET …/{id}` (`show`, `:180-197`)
`canView()` (`FirmContract.php:854-861`: trong phạm vi giá **hoặc** được cấp truy cập [phòng hỗ trợ / cộng tác viên / đang trong luồng duyệt] **hoặc** có "Xem hợp đồng ẩn giá"); tiêu đề **"Chi tiết Phụ lục hợp đồng hãng bổ sung: {mã}"**; form chỉ đọc, ẩn cột tiền nếu `shouldHidePrice()`. Mở link `firmContract.show` của PL sẽ tự chuyển sang màn này (`FirmContractController.php:305-307`).

### 6.3 Sửa — `GET …/{id}/edit`, `POST …/{id}`
`canEdit()` (`FirmContract.php:957-965`): **người lập + Đang tạo hoặc Không duyệt**. Tiêu đề **"Sửa Phụ lục bổ sung: {mã}"**. Không đổi được báo giá (nút ẩn), không đổi mã. Lưu lại có thể chọn "Lưu" / "Lưu & gửi duyệt".

### 6.4 Xoá — `GET …/{id}/delete`
`canDelete()` = như canEdit. `removeFromDB()` (`FirmContract.php:1710-1732`): trả BG về Đã duyệt, xoá products/tabs/groups/costs/payments/combo… rồi xoá cứng bản ghi. Thành công: **"Xóa phụ lục bổ sung hợp đồng hãng thành công!"**; không được xoá: **"Không thể xóa!"**.

### 6.5 In
- Danh sách PLBS → **"In hợp đồng & phụ lục"** mở popup **"In hợp đồng"**, ô **"Mẫu in"** (`Chọn mẫu in`): `In hợp đồng` · `In phụ lục hàng hóa - mẫu 1` · `In phụ lục hàng hóa - mẫu 2` (mẫu 2 dùng cùng URL `template_type=1` với mẫu 1) + tuỳ chọn in hãng, nút **"IN"** (`index.blade.php:152-180`).
- `In hợp đồng` = `firmContract.print` (`FirmContractController.php:1099-1130`): đổ biến vào `firm_contracts.template` (snapshot mẫu 97). QR chỉ khi status ∈ {3, 6, 9, 10}.
- Biến riêng PLBS (`FirmContractPrint::handlePrint`, `app/Services/PrintTemplate/FirmContractPrint.php:47-176`): `SO_PHU_LUC` = mã PL; `SO_HOP_DONG` = `SO_HOP_DONG_GOC` = mã HĐ gốc; `NGAY`/`THANG`/`NAM`/`NGAY_KY_HOP_DONG` = dòng chấm (chưa có cột ngày ký HĐ gốc); `THANH_TIEN`/`THANH_TIEN_BANG_CHU` = tiền **của riêng PL**; `CHI_TIET_HOP_DONG` = bảng hàng của PL. Biến có trong mẫu 97: `SO_PHU_LUC, SO_HOP_DONG, NGAY, THANG, NAM, NGAY_KY_HOP_DONG, TEN_CONG_TY, KHACH_HANG, DIA_CHI_KHACH_HANG, DIEN_THOAI_KHACH_HANG, FAX_KHACH_HANG, STK_KHACH_HANG, MST_KHACH_HANG, NGUOI_DAI_DIEN, CHUC_VU_NGUOI_DAI_DIEN, NGUOI_THEO_DOI_BEN_A, DIA_CHI_CONG_TY, SDT_CONG_TY, STK_CONG_TY, MST_CONG_TY, NGUOI_DAI_DIEN_CONG_TY, CHUC_VU_NGUOI_DAI_DIEN_CONG_TY, NVKD, CHI_TIET_HOP_DONG`. Mẫu 106 (phụ lục hàng hoá): `SO_PHU_LUC, SO_HOP_DONG, CHI_TIET` (`getPrintProductData`, `FirmContractPrint.php:757-767`). [DB]
- `In biên bản giao nhận - bàn giao` của PL: `printAcceptanceDeliveryReport` (`FirmContractAdditionAnnexesController.php:427-521`) → `getAcceptanceAnnexesDeliveryTemplate` (`FirmContractPrint.php:1800-1867`), mẫu `print_templates` chọn theo `template_id`.
- `PrintContractAdditionAnnexService` **không dùng cho HĐ hãng** — chỉ cho bảng cũ `contracts` (`app/Http/Controllers/Sale/ContractAdditionAnnexController.php:395`).

---

## 7. DB

Bảng `firm_contracts` (cột dùng riêng / đặc trưng PL):
| Cột | Ý nghĩa |
|---|---|
| `type` = 2 | PLBS HĐ hãng |
| `parent_contract_id` | id HĐ gốc (relation `parent_contract`, `addition_annexes` = type 2/5/9, `decrease_annexes` = 3/6/10, `all_annexes` = mọi PL trừ type 8 — `FirmContract.php:751-791`) |
| `firm_quotation_id` | báo giá mới (bắt buộc). [DB] 0 PL thiếu, 0 PL từ BG HRM (`hrm_quotation_id`) |
| `total_before_adjustment` | giá trị HĐ (gốc ± PL hiệu lực) lúc lập PL, FE tính |
| `total_after_adjustment` | `total_before_adjustment + total_after_vat` (BE tính) |
| `payed_cost` (ở **HĐ gốc**) | bị ghi = `total_after_adjustment` của PL |
| `code` | `{mã HĐ gốc}_PLBS{n}` |
| `template`, `template_print_product` | snapshot HTML mẫu in |
| `approver_id`, `approved_time` | người duyệt/chuyển duyệt; Không duyệt → `approver_id = NULL` |

Bảng con dùng chung với HĐ theo `firm_contract_id = id PL`: `firm_contract_tabs`, `firm_contract_tab_products`, groups VAT, `firm_contract_costs`, `firm_contract_process_payments`, combo…; HTHT `firm_support_accounting` (morph `contractable`); lịch sử duyệt `contract_approver_histories`.

**Số liệu [DB]:** 1.141 PLBS · status: 3=1.120, 13=7, 4=6, 1=5, 2=3 · 686 HĐ gốc · `is_zt` toàn NULL · `attachments` 0 · `note` 191 · `total_extra > 0` 39 · `total_discount > 0` 672 · `total_market_costs > 0` 223 · có `approver_id` 1.125 · lịch sử duyệt chỉ có loại 1 (chuyển duyệt): 411 dòng.

**Ví dụ thật [DB]:**
1. PL **id 29828** `HĐ_TPE_HN_KD2_26_1141_TT - TP_PLBS2`, HĐ gốc id 26312, Có hiệu lực, 19/10/2026: `total_before_adjustment` 1,399,158,542 · `total_after_vat` 15,642,000 · `total_after_adjustment` 1,414,800,542. HĐ gốc: `total_after_vat` 1,366,306,022 (không đổi), `payed_cost` 1,414,800,542.
2. PL **id 29991** `HĐ_TPE_HN_KD1_26_1101_SoosanVN_PLBS1`, HĐ gốc id 29735, Có hiệu lực, 21/10/2026: trước điều chỉnh 18,869,760 + PL 3,636,360 = 22,506,120 = `payed_cost` HĐ gốc; `total_after_vat` HĐ gốc 18,869,760.
- Mã kiểu cũ: id 329 `HĐ_TPSG_KV4_25_0002_040820225-PL`, id 598 `…_TYTSLBS1-PLCHDP`.

---

## 8. Lỗi / điểm lạ ERP

1. **Không chặn ở BE việc lập PL**: `create()` và `store()` không gọi `canAdditionAnnex()` (`FirmContractAdditionAnnexesController.php:69-173`) ⇒ gọi thẳng URL/API được với HĐ gốc của người khác / chưa hiệu lực. `store()` cũng không kiểm báo giá cùng KH / cùng bảng giá HĐ gốc (chỉ lọc ở popup FE). Route không có `checkPermission`, cũng không có `checkDueConfigs` như `firmContract.store` (`routes/web.php:3886` vs `:3968`). [code] (Dữ liệu hiện chưa thấy lệch: 1.141/1.141 cùng KH, cùng người lập, cùng bảng giá.)
2. **Ghi đè `payed_cost` HĐ gốc ngay khi lưu PL Đang tạo**, và **không hoàn lại** khi PL bị Không duyệt hoặc bị xoá (`removeFromDB` không đụng HĐ gốc). Lập 2 PL song song thì PL lưu sau đè PL trước, `total_before_adjustment` lấy theo thời điểm mở form. [code] [DB] 20/686 HĐ gốc có `payed_cost` không khớp PL mới nhất. [CHƯA KIỂM XONG] chỗ nào đọc `firm_contracts.payed_cost` (grep thấy rất nhiều nơi, phần lớn là bảng `contracts` cũ).
3. **Không lưu lịch sử Duyệt / Không duyệt**: `approve()` chỉ `saveLogApprove(CHUYEN_DUYET)`; HĐ gốc thì lưu cả `DUYET`/`KHONG_DUYET` (`FirmContractController.php:743-754`). Lý do Không duyệt (bắt buộc nhập) **bị mất**. [code] [DB] lịch sử PLBS chỉ có type 1.
4. Không duyệt xoá luôn `approver_id` ⇒ cột "Người duyệt" ở danh sách rỗng với PL Không duyệt. [DB] 6/6 PL status 4 có `approver_id` NULL.
5. Endpoint `approve` chỉ kiểm `canTranferApprove()`, **không kiểm `canApprove()`/`candisApprove()`** (hạn mức `max_value_contract`, `is_market`, cấu hình "TP không được duyệt") — các điều kiện đó chỉ ẩn nút ở FE. [code]
6. Nội dung thông báo gửi duyệt lặp chữ: "Bạn có một phụ lục bổ sung **Phụ lục bổ sung** cần duyệt từ …" (`FirmContractService.php:558-561`). Thông báo kết quả cho TP phòng dùng link `firmContract.show` (vẫn chạy nhờ redirect). Toast "Duyệt hỗ trợ hạch toán thành công" hiện cả khi Không duyệt.
7. Ô **Diễn giải** chỉ hiện với KH tổ chức (nằm trong khối `customer_type > 1`). [code]
8. Mẫu in mặc định luôn là mẫu **tổ chức** (97), kể cả KH cá nhân. [code]
9. Store request: `template`, `template_print_product`, `contract_process_payments`, `costs.*.firm_quotation_cost_id` là `nullable` nhưng Update lại `required` ⇒ tạo được PL không có tiến độ thanh toán nhưng sửa thì bắt nhập. `code` vẫn `required|unique` dù BE tự sinh lại (FE tính trùng sẽ bị 422 "Đã tồn tại trên hệ thống"). [code]
10. Màn danh sách PLBS: cột **Tổng thanh toán không ẩn giá** (khác danh sách HĐ có `rowHidePrice`); các mục Xem HTHT / Quản lý hợp đồng / In không bị ẩn theo ẩn giá; **"Quản lý hợp đồng" + "Quản lý vận chuyển" bị in 2 lần**, "Quản lý vận chuyển" là `href="#"` (không làm gì); link "Duyệt" có `title="Xóa báo giá"` (`FirmContractAdditionAnnexDatatable.php:44-46, 91, 101-129`). [code]
11. `firmContract.print` và `paymentManage` **không kiểm `canView()`** (`FirmContractController.php:1071-1076, 1099-1101`) — in được PL/HĐ bất kỳ nếu biết id. [code]
12. Xoá thất bại redirect `route($this->view . '.index')` = `sale.firm.addition_annexes.index` — **route không tồn tại** ⇒ lỗi 500 thay vì báo "Không thể xóa!" (`FirmContractAdditionAnnexesController.php:415`). [code — grep routes không có tên này]
13. Popup in: "In phụ lục hàng hóa - mẫu 2" dùng cùng URL `template_type=1` với mẫu 1 (`index.blade.php:160-169`). [code]
14. Nút "Hủy" ở form PL và màn duyệt quay về **danh sách HĐ** (`firmContract.index`), không về danh sách PL. [code]
15. `canClose()` của HĐ gốc kiểm "xuất bán hàng mượn" của PL bằng `$this->id` thay vì `$add->id` (`FirmContract.php:1008`) ⇒ không bắt được YC xuất bán hàng mượn lập trên PL. [code]
16. Quyết toán HĐ gốc bị chặn vĩnh viễn nếu còn PL Không duyệt mà không xoá (`isApprovedAllAnnex`). Biên bản giao nhận HĐ gốc chỉ gộp PL type 2 (`FirmContractPrint.php:1873`). [code]
17. Ô "Hợp đồng" trên form có nút kính lúp gọi `searchContract.open()` nhưng `searchContract` không được khai báo ở formJs/view. [code]

---

## 9. Chưa kiểm xong
- Backend popup chọn người "Chuyển duyệt" (`searchEmployeeType='Duyệt hợp đồng'`, `level=2`) lọc NV thế nào.
- Câu lỗi nguyên văn của `buildProductNatureDstcMessage` (DSTC).
- Các nơi đọc `firm_contracts.payed_cost` / `total_after_adjustment` (công nợ, báo cáo doanh số, tính thưởng) — mới xác nhận bút toán xuất hàng/chi phí đổ về HĐ gốc.
- Luồng màn đề nghị thu tiền / phiếu thu chọn chứng từ là HĐ gốc hay PL (DB: 0 dòng trỏ PL).
- Màn "Quản lý hợp đồng" (`paymentManage`) khi mở cho PL hiển thị gì.
- Màn HTHT chi tiết (`sale.firm.accounting.*` partials) — nhãn từng ô, công thức "mục 14.1".
- Biến thể type 5 (PLBS HĐ dự án) và type 9 (PLBS HĐ nguyên tắc, view `principle/*`) cùng controller — ngoài phạm vi file này.
