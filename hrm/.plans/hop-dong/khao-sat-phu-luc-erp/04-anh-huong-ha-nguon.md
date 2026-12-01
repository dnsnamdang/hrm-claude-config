# 04 — Phụ lục HĐ hãng ERP ảnh hưởng tới các phân hệ hạ nguồn

> Khảo sát 27/11/2026. Code đọc từ `origin/gop_db` của ERP `TanPhatDev` (commit `64d24fd238`) bằng `git show` / `git grep`.
> Dữ liệu đối chiếu trên DB `hrm_erp_rbac_rehearsal`, chỉ dùng SELECT qua tinker.
> HRM: `hrm-api` trong worktree `wt-thanh-ly-nguoi-lap`, đọc `origin/gop_db` (commit `f93623bde`).
> Mọi đường dẫn `file:dòng` dưới đây tính trong repo ERP, trừ mục 8 (repo HRM).
> Ghi chú: **[code]** là đã đọc code · **[DB]** là đã đối chiếu dữ liệu · **[chưa kiểm xong]** là còn phải lần tiếp.

---

## 0. Mô hình dữ liệu phụ lục (nền cho mọi mục bên dưới)

| Khái niệm | Cách ERP lưu | Nguồn |
|---|---|---|
| Phụ lục là gì | Phụ lục là 1 dòng `firm_contracts` riêng: `type` 2/3/5/6/9/10, trỏ về HĐ cha qua `parent_contract_id`. Mã phụ lục sinh theo dạng `<mã HĐ gốc>_PLBS<n>` / `_PLG<n>` | `app/Model/Sale/Firm/Contract/FirmContract.php:62-72` (const), `:388-433` (sinh mã) |
| Nhóm PLBS / PLG | `addition_annexes()` gồm type `[2,5,9]`, `decrease_annexes()` gồm type `[3,6,10]`, `all_annexes()` gồm mọi phụ lục `parent_contract_id` (trừ ĐHNT 8) | `FirmContract.php:768-793` |
| Dòng hàng của phụ lục | Lưu ở `firm_contract_tab_products` với `firm_contract_id = id phụ lục`, `root_firm_contract_id = id HĐ GỐC` (luôn là HĐ gốc type 1/4, kể cả PLG lập trên PLBS). `final_products()` của HĐ gốc = mọi dòng có `root_firm_contract_id = id HĐ gốc`, gồm cả dòng PLBS **và dòng PLG** | `FirmContract.php:500-503`; [DB] mục 0a |
| Cha của PLG | PLG có thể lập trên HĐ gốc **hoặc trên một PLBS** (nút "Lập phụ lục giảm" ở danh sách PLBS) | `Datatables/Sale/Firm/FirmContractAdditionAnnexDatatable.php:122-124`; [DB] mục 0a |
| PLG duyệt thì làm gì | **Trừ thẳng cột `quantity`** của dòng hàng tương ứng trên HĐ cha (cùng `parent_id` tab + `product_id`), còn `root_quantity` giữ nguyên SL gốc. Chi phí cùng `cost_id` (chưa xuất) bị đánh `is_decrease = 1`. Phí vận chuyển giảm ghi dồn vào `delivery_decrease_annex` / `delivery_after_decrease_annex` của HĐ cha | `Services/Sale/Firm/Contract/FirmContractAnnexService.php:534-584`, `:586-598` |
| PLBS duyệt thì làm gì | Không đụng gì vào dòng hàng của HĐ gốc. PLBS là một "HĐ con" có hàng, chi phí, HTHT, YCXH… **riêng** | `Http/Controllers/Sale/Firm/FirmContractAdditionAnnexesController.php:314-404` |
| Giá trị HĐ sau phụ lục | Khi **lưu** phụ lục (bất kỳ trạng thái nào), code ghi `payed_cost` của HĐ cha = `total_after_adjustment` của phụ lục (= `total_before_adjustment` ± `total_after_vat` của phụ lục). Biên bản thanh lý lấy `payed_cost` | `FirmContractService.php:533-543` (PLBS), `FirmContractAnnexService.php:238-250` (PLG) |

### 0a. Đối chiếu DB [DB]

- Phân bố trạng thái phụ lục:
  - type 2: 1=5 · 2=3 · 3=1.120 · 4=6 · 13=7
  - type 3: 1=10 · 2=1 · 3=1.050 · 4=3 · 13=3
  - type 5: 3=213
  - type 6: 3=44 · 13=1
  - type 9: 1=2 · 3=370 · 4=12 · 12=239 · 13=5
  - type 10: 3=75
- Loại của HĐ cha:
  - type 2 → cha type 1 (1.141).
  - **type 3 → cha type 1 (874) hoặc cha type 2 = PLBS (193)**.
  - type 5 → cha 4 (213).
  - type 6 → cha 4 (39) hoặc cha 5 (6).
  - type 9 → cha 7 (628).
  - type 10 → cha 8 (75).
- Dòng hàng phụ lục: `root_firm_contract_id` = HĐ gốc ở 100% dòng. Với PLG lập trên PLBS (460 dòng type 3, 6 dòng type 6), `root_firm_contract_id` = ông (HĐ gốc), không phải cha (PLBS). Ví dụ: PLG id 597, cha 514, root 497 (type 1).
- Dòng hàng PLG có `exported_qty > 0`: **0** dòng (type 3 và type 6) ⇒ không bao giờ xuất hàng theo PLG. PLBS: 2.716/3.699 dòng type 2 đã có `exported_qty > 0` ⇒ hàng PLBS xuất theo chính PLBS.

---

## 1. Yêu cầu xuất hàng / đề nghị xuất kho / phiếu xuất

### 1.1 Chọn PL hay HĐ gốc [code][DB]

- **PLBS được chọn như một HĐ riêng.** Picker HĐ cho YCXH (`type = can_export`) liệt kê `status = Có hiệu lực` và `type ∈ [HOP_DONG 1, PL_BO_SUNG 2, HOP_DONG_DU_AN 4, HDDA_PLBS 5, DON_HANG_NGUYEN_TAC 8]`, chỉ của người lập:
  - `Services/Contracts/SearchContractService.php:271-285`
  - `Datatables/Sale/Firm/FirmContractDatatable.php:440-449` (danh sách HĐ ở chế độ `can_export`).
- **PLG không bao giờ được chọn để xuất.** Picker không có type 3/6/10.
- Menu dòng PLBS ở danh sách PLBS có đủ bộ hạ nguồn như một HĐ:
  - "Yêu cầu xuất hàng" (`?firm_contract=<id PLBS>`)
  - "Yêu cầu xuất giữ"
  - "Yêu cầu xuất bán hàng mượn"
  - "Yêu cầu hạch toán dịch vụ"
  - "Yêu cầu hạch toán chi phí"
  - "Yêu cầu hạch toán chi phí vận chuyển"
  - "Yêu cầu xuất hàng khuyến mại"
  - "Lập phụ lục giảm"
  - "Quản lý hợp đồng"

  Nguồn: `FirmContractAdditionAnnexDatatable.php:101-131`.
- DB: `product_export_requests` theo loại HĐ của `firm_contract_id`: type1 = 20.533 · **type2 = 1.297** · type4 = 705 · **type5 = 220** · type8 = 5.586, không có type 3/6. `product_exports` cũng tương tự (type2 = 1.250, type5 = 219).
- Khi tạo YCXH, `firm_contract_id` = id PLBS (`Http/Controllers/Warehouse/ProductExportRequestsController.php:731-733`). Điều kiện:
  - `canProductExport()` = `status == Có hiệu lực && người lập` (`FirmContract.php:1304-1307`). Câu báo lỗi: "Chưa thể xuất hàng cho hợp đồng này!" (`ProductExportRequestsController.php:735-739`).
  - Phải có HTHT (`support_accounting`), nếu không báo "Hợp đồng không có hỗ trợ hạch toán" (`:640-642`). PLBS có HTHT riêng (mục 2) nên qua được.

### 1.2 SL còn được xuất của 1 mã [code]

- Bộ đếm tách riêng theo từng HĐ. Không có công thức "HĐ gốc + PLBS − PLG − đã xuất" gộp một chỗ. Mỗi dòng `firm_contract_tab_products` (của HĐ gốc hoặc của PLBS) tự giữ quỹ:
  - **Còn được xuất (dòng không có cha-con)** = `quantity − exported_qty − SL đang chờ xuất (in-flight)` (`Services/Sale/Firm/Contract/FirmContractProductExportService.php:427-467` `calcChildAwareRemaining`; in-flight `:501-583` `getInFlightQtyByKey`).
  - Validate lúc lưu YCXH xét các dòng `firm_contract_id = HĐ đang chọn` + tab đã chọn (`ProductExportRequestsController.php:658-701`). Câu báo lỗi: "Số lượng xuất vượt số lượng còn được xuất của hợp đồng (đã trừ số lượng đang chờ xuất ở các phiếu khác)." Nhãn: "Vượt số lượng còn được xuất (dòng HĐ #<id>)". Nếu là cụm cha-con: "Số lượng xuất vượt quỹ giao của cụm hàng cha-con. Không thể xuất đồng thời cả hàng cha và hàng con vượt quá số lượng hợp đồng." (`:381-403`).
  - Màn nạp dữ liệu YCXH: `qty = quantity − exported_qty − join_exporting_qty` (`FirmContractProductExportService.php:139-165`, `:384`).
- **PLG tác động gián tiếp**: lúc duyệt PLG, code trừ `quantity` của dòng HĐ cha (`FirmContractAnnexService.php:534-559`) ⇒ quỹ còn xuất của HĐ cha (HĐ gốc hoặc PLBS) tự giảm. Lúc lập PLG, SL được giảm tối đa = `GREATEST(quantity − (exported_qty + returned_qty) − (YCXK chưa xong + YCXH chưa xong), 0)` (`FirmContractAnnexService.php:56-112`, cột `contract_quantity`). ⇒ Không giảm được phần đã xuất hoặc đang chờ xuất.
- **PLBS tác động**: PLBS có dòng hàng riêng, xuất bằng YCXH riêng chọn PLBS. YCXH của HĐ gốc **không** kéo hàng của PLBS.
- Công thức tương đương nếu muốn gộp theo HĐ gốc (chỉ suy từ cấu trúc, ERP **không** có hàm này):
  `Σ_{HĐ gốc + các PLBS} (quantity − exported_qty − in-flight)`, trong đó `quantity` đã bị PLG trừ sẵn.

### 1.3 Chỗ khác có gộp PLBS vào HĐ gốc [code]

| Chỗ | Hành vi | Nguồn |
|---|---|---|
| Hạch toán phiếu xuất hàng (công nợ 131, doanh thu…) của YCXH theo PLBS | Ghi `account_details.contractable_id` = **HĐ gốc** ("nếu là PLBS của hd hãng thì lưu hạch toán về hợp đồng gốc"), rồi `updateHandoverDate()` trên HĐ gốc | `Http/Controllers/Warehouse/ProductExportsController.php:899-906`, `:1516-1524` |
| Xuất bán hàng mượn theo PLBS | Hạch toán về HĐ gốc | `Http/Controllers/Warehouse/BorrowSellsController.php:287-293` |
| Nhập hàng bán trả lại theo PLBS | Hạch toán về HĐ gốc | `Http/Controllers/Warehouse/ProductImportsController.php:910-916`, `:1536-1540` |
| Hạch toán dịch vụ/chi phí theo PLBS | Hạch toán về HĐ gốc | `Http/Controllers/Sale/ServiceAccountingController.php:160-166`, `:262-266` |
| Lọc YCXH theo HĐ (popup chọn YCXH) | `firm_contract_id IN (HĐ gốc + PL type [2,5,6] con trực tiếp)` | `Services/Contracts/SearchProductExportRequestService.php:45-60` |
| YC lắp đặt bàn giao: chọn YCXH | Thêm YCXH của PLBS type 2 (`orWhereIn`) | `SearchProductExportRequestService.php:84-95` |
| SL được lắp đặt (`getInstallableAvailableQty`) | Cộng `warehouse_exported_qty` của mọi dòng `firm_contract_id = HĐ OR root_firm_contract_id = HĐ` ⇒ gồm PLBS | `FirmContract.php:527-596` |
| Popup HĐ "có thể xuất giữ" theo mã hàng (`can_prepick_product`) | Dòng PLBS còn quỹ (`exported_qty + returned_qty < quantity`) thì trả về **id HĐ gốc** (`pluck root_firm_contract_id`) | `SearchContractService.php:405-457` (nhánh PLBS `:415-424`) |
| Biên bản bàn giao nghiệm thu (điều kiện) | HĐ + mọi PLBS phải có `quantity ≤ exported_qty + returned_qty` | `FirmContract.php:1391-1411` |
| Biên bản BGNT (bảng hàng) | `SUM(root_quantity)` của HĐ + PL (trừ PLG) − `SUM(quantity)` dòng PLG, ghép theo `product_id` | `FirmContractService.php:1699-1775` (`getProductsSummary`) |

### 1.4 Picker HĐ ở các màn khác có liệt kê phụ lục không [code]

| `request->type` | Màn (suy theo tên) | Phụ lục có hiện? | Nguồn `SearchContractService.php` |
|---|---|---|---|
| `can_export` | YCXH | PLBS 2, 5 có; PLG không | `:271-285` |
| `create_bill` | Đề nghị thanh toán | Không (chỉ 1, 4, 8) | `:259-270` |
| `create_bill_income` | Đề nghị thu tiền | Không (1, 4, 8) | `:286-296` |
| `create_bill_adjust_dept_request` | ĐN điều chỉnh công nợ | Không (1, 4, 8) | `:297-305` |
| `bill_adjust_dept` / `bill_income_report` | Phiếu ĐC công nợ / báo có | Không (1, 4, 7, 8) | `:315-323` |
| `create_bill_not_auth` | — | **Có (không lọc type)**, chỉ loại status 1, 2, 4, 5 | `:306-314` |
| `delivery_request` | Đề nghị giao hàng/vận chuyển | **Có (không lọc type, gồm cả PLG)**, status = Có hiệu lực | `:324-333` |
| `assembly_request` | YC lắp đặt bàn giao | Không (1, 4, 7, 8) | `:334-342` |
| `firm_warranty_request` | YC bảo hành hãng | PLBS có, PLG (3, 6, 10) không | `:343-348` |
| `payment_TTHHD` / `addition_accounting_request_sell_contract` | Chi thưởng thực hiện HĐ / YC hạch toán bổ sung | Không (1, 4, 7, 8) | `:349-404`, `:458-467` |
| `declare_debt_beginning` | Khai báo công nợ đầu kỳ | Không (loại rõ 2, 3, 5, 6, 9, 10) | `:468-488` |

---

## 2. Hỗ trợ hạch toán (HTHT), doanh số, thưởng NVKD

### 2.1 PL có HTHT riêng không [code][DB]

- **PLBS có HTHT riêng** (`firm_support_accounting.contractable_id = id PLBS`).
  - DB: type2 = 1.125, type5 = 213 (status HTHT: 2 = 1.124, 1 = 1).
  - Xem/duyệt ở `firmContractAdditionAnnexes.supportAccounting` (`routes/web.php:3973`). Nhãn màn: "Hỗ trợ hạch toán", riêng type 5 là "Phân tích giá" (`FirmContractAdditionAnnexesController.php:288-306`).
  - Duyệt hiệu lực PLBS = duyệt HTHT. Câu báo thành công: "Duyệt hỗ trợ hạch toán thành công". Câu chặn: "Phụ lục bổ sung hợp đồng hãng vượt quá hạn mức Doanh số vượt trội. Vui lòng chuyển duyệt BGD" (`:367-369`, `:391`).
- **PLBS thừa hưởng quy chế của HĐ gốc**: với type `[2, 5, 9, 8]` có `parent_contract`, code lấy `discount_tndn_percent`, `tndn_percent`, NV/phòng chính/phòng hỗ trợ và quy chế đã duyệt từ HTHT của HĐ gốc.
  - `Services/Sale/Firm/Contract/FirmSupportAccountingService.php:88-93`, `:586-597`, `:750-755`
  - Địa điểm giao lấy theo báo giá của HĐ gốc: `:458-462`.
- **PLG không có HTHT**: DB 0 dòng `firm_support_accounting` cho type 3/6/10.
- **Duyệt PLG không tính lại HTHT của HĐ gốc**: approve chỉ đụng SL, chi phí, phí vận chuyển (`FirmContractAnnexService.php:534-584`; controller `FirmContractAnnexesController.php:303-341`). ⇒ `commission_sale` (doanh số tính thưởng) trong HTHT HĐ gốc **không giảm** khi duyệt PLG.

### 2.2 PLG trừ doanh số ở đâu [code]

- **Quyết toán HĐ** (`Services/Sale/Firm/Settlement/FirmSettlementContractService.php`):
  - Tab "annex" = gộp mọi PLG **đã duyệt** (`decrease_annexes->where('status', 3)`) của HĐ (`getProductsAndCosts` nhánh `annex`).
  - Phí vận chuyển của PLG đã duyệt bị trừ khỏi phần `support` / `export`.
  - Mỗi PLBS có 1 tab quyết toán riêng (HTHT riêng), cộng dồn vào tổng (`getSettlementAdditionAnnex` `:1246-1276`, `mergeSettlementInfo` `:1278+`).
  - ⇒ Thưởng/hoa hồng theo quyết toán có tính PLBS (cộng) và PLG (trừ).
- **Báo cáo thưởng tháng / thưởng HĐ**:
  - Lấy `commission_sale` theo `firm_settlement_contract_detail` (type 2) hoặc HTHT (`Services/Reports/CommissionMonthReportService.php:296-314`, `BonusBusinessContractReportService.php:239-246`, `:534-551`). Gắn theo `contractable_id` của hạch toán, mà PLBS thì hạch toán về HĐ gốc (mục 1.3).
  - **[chưa kiểm xong]** HTHT PLBS (`firm_support_accounting` của PLBS) có được cộng vào báo cáo thưởng tháng hay không. Chưa lần hết các join `sp.contractable_id`.

### 2.3 Báo cáo doanh số dùng `getAnnexDataForFirmContract` [code][DB]

`Services/Reports/GetDataForPlanImplementSaleService.php:137-217`. Hàm này được dùng ở ~35 chỗ: báo cáo kế hoạch/thực hiện doanh số theo NV / tỉnh / nhóm KH / khu vực-thời gian, so sánh HĐ theo tỉnh, `ReportController::searchQuantityContractSales`…

- `addition_annex` = HĐ `type = 2`, `SUM(root_quantity × price)` + chi phí tính doanh thu + giảm vượt ĐM − dự phòng, gom theo `parent_contract_id`. **Không lọc trạng thái PLBS. Không gồm type 5 (HĐDA PLBS).**
- `annex` (PLG) = `type = 3`, cùng công thức nhưng **INNER JOIN `firm_support_accounting`**. Mà PLG không có HTHT ([DB] 0 dòng) ⇒ **`annex` luôn rỗng ⇒ PLG không bao giờ trừ doanh số ở các báo cáo này.**
- Ở chỗ dùng, biểu thức là `… + COALESCE(annex.revenue_contract, 0) + COALESCE(addition_annex.revenue_contract, 0)` (cộng PLG, không phải trừ), ví dụ `Http/Controllers/ReportController.php:10940-10946` và `PlanImplementSaleAreaTimeReportService.php:243-246`. Hiện tại vô hại vì `annex` rỗng.
- Doanh số HĐ gốc ở các báo cáo này = `SUM(root_quantity × price)` (SL **gốc**, chưa trừ PLG) (`ReportController.php:10949-10955`).
- Khi gọi có truyền `$firm_contract_ids`, subquery dòng hàng lọc `firm_contract_id IN (ids)`. Nếu ids chỉ chứa HĐ gốc thì dòng hàng PLBS bị loại ⇒ `addition_annex` cũng rỗng. **[chưa kiểm xong]** chưa lần từng caller xem ids có chứa id PLBS không (nhiều caller lấy ids từ `account_details.contractable_id`, mà hạch toán PLBS ghi về HĐ gốc ⇒ khả năng cao là không có id PLBS).

### 2.4 Báo cáo "Doanh số tiêu chuẩn theo HĐ" (`Services/Reports/RevenueStandardContractService.php`) [code]

- Hiện 3 khối: HĐ, "PL bổ sung" (type 2 theo mã HĐ cha, `:62-90`), PL giảm (type 3, `:102-143`).
- PLG: dự phòng tính theo HTHT **HĐ cha** × `total_before_vat` của PLG (`:115-117`).
- Không lọc trạng thái phụ lục. Không gồm type 5/6.

---

## 3. Công nợ / thu tiền / đề nghị thanh toán / khai báo công nợ

- **Công nợ (TK 131) gắn HĐ gốc.** Mọi bút toán phát sinh từ PLBS (xuất hàng, bán hàng mượn, trả lại, hạch toán DV/chi phí) ghi `contractable_id = HĐ gốc` (mục 1.3) [code].
  - [DB] `account_details` có `contractable_type = FirmContract` theo loại HĐ: type1 = 751.303 · type4 = 14.234 · type7 = 36 · type8 = 162.207 · **type2 chỉ 2 dòng** · không có type 3/5/6.
- **Thu tiền / ĐNTT / ĐC công nợ / chi thưởng THHĐ**: picker chỉ cho chọn HĐ gốc (type 1, 4, 7, 8), không cho chọn phụ lục (bảng mục 1.4).
- **Khai báo công nợ đầu kỳ**: picker loại hẳn PLBS/PLG (`SearchContractService.php:468-488`, chú thích "Chỉ cho chọn HỢP ĐỒNG, loại các phụ lục PLBS/PLG"). Danh sách HĐ ở chế độ `declare-debt-beginning` chỉ type 1, 4 (`FirmContractDatatable.php:432-434`).
  - Phần hiển thị loại chứng từ coi type 1/2/3 là "Hợp đồng hãng", 7/8/9/10 là "Hợp đồng nguyên tắc", còn lại là "Hợp đồng dự án" (`Model/Accounting/DeclareDebtBeginning.php:361-370`, tương tự `DeclareDebtSupplierBeginning.php:281-288`).
- **Sổ chi tiết công nợ lọc theo mã HĐ**: gộp PLBS chỉ áp cho HĐ cũ `App\Contract` (`Model/Accounting/AccountDetail.php:777-791`). Với `FirmContract` thì lọc `contractable_code LIKE`, nhưng vì hạch toán PLBS đã ghi về HĐ gốc nên vẫn ra đủ.
- **"Quản lý hợp đồng" (tiến độ thanh toán)**: `getDataForPaymentManage($id)` nạp `payments` (`firm_contract_process_payments` của chính id) + `final_products` (mọi dòng `root_firm_contract_id = id`, **gồm cả dòng PLBS và PLG**) (`FirmContract.php:1639-1661`). Danh sách PLBS có link "Quản lý hợp đồng" mở cùng route cho id PLBS (`FirmContractAdditionAnnexDatatable.php:101-104`, `:125-128`). **[chưa kiểm xong]** chưa đọc view `paymentManage` xem dòng PLG có bị cộng như dòng hàng thường hay không.
- **Biên bản thanh lý**: trường "giá trị HĐ" (`payed_cost`) = giá trị HĐ sau phụ lục do code ghi lúc lưu phụ lục (mục 0, mục 4).

---

## 4. Thanh lý HĐ & quyết toán

> `LiquidationContractsController` là màn **HĐ thanh lý (bán thanh lý) của bảng `contracts` cũ**, không dùng cho `FirmContract` (không có tham chiếu phụ lục hãng). Thanh lý HĐ hãng = **Biên bản thanh lý** `Http/Controllers/Sale/LiquidationRecordsController.php` + `FirmContractService::canCreateLiquidationRecord`. Quyết toán = `SettlementContractsController` + `FirmSettlementContractService`.

### 4.1 Biên bản thanh lý [code]

- **Bước nạp dữ liệu** (`getDataForLiquidationRecord`, `LiquidationRecordsController.php:410-427`) → `FirmContractService::canCreateLiquidationRecord` (`Services/Sale/Firm/Contract/FirmContractService.php:1530-1585`). Các điều kiện chặn:
  1. "Hợp đồng đã có biên bản thanh lý"
  2. "Bạn không có quyền tạo biên bản thanh lý cho hợp đồng này." (không phải người lập)
  3. `isExportedAndAccounted(HĐ)` (`:1593-1665`):
     - còn phí vận chuyển chưa hạch toán (`delivery_after_decrease_annex > 0`, tức đã trừ phần PLG giảm) ⇒ "Hợp đồng chưa hạch toán hết chi phí vận chuyển."
     - chi phí chưa hạch toán mà không `is_decrease` (PLG giảm thì được bỏ qua) ⇒ "Hợp đồng chưa hạch toán hết dịch vụ sửa chữa, chi phí"
     - còn dòng `quantity > exported_qty + returned_qty` (dùng `quantity` **đã bị PLG trừ**) ⇒ "Hợp đồng chưa hạch toán xuất hàng"
     - **đệ quy mọi PLBS** (`addition_annexes`, không lọc trạng thái) với tiền tố "Phụ lục bổ sung …" (`:1655-1662`)
  4. Lặp lại kiểm từng PLBS một lần nữa (`:1569-1577`, trùng với đệ quy ở trên).
  5. Công nợ 1311 chưa hết ⇒ "Hợp đồng chưa thanh toán hết công nợ".
- **Bước lưu** (`store`, `LiquidationRecordsController.php:137-201`) gọi `FirmSettlementContractService::canCreateSettlementContract` (`:127-230`). Hàm này thêm `isApprovedAllAnnex` (`FirmContractService.php:1670-1697`) ⇒ **HĐ còn phụ lục (PLBS hoặc PLG) đang tạo / chờ duyệt / không duyệt thì không lưu được biên bản**. Câu báo nguyên văn:
  - "Hợp đồng có phụ lục bổ sung đang tạo." hoặc "Hợp đồng có phụ lục giảm đang tạo."
  - "… chưa duyệt."
  - "… không duyệt."
- Giá trị trên biên bản:
  - `payed_cost` = giá trị HĐ sau phụ lục (mục 0).
  - "Tổng đã thực hiện" / "Tổng đã thanh toán" lấy từ `account_details` của HĐ gốc (`LiquidationRecordService.php:131-200`) ⇒ đã gồm phát sinh của PLBS (vì ghi về HĐ gốc).
- PLBS/PLG **không có biên bản thanh lý riêng**: biên bản gắn `contractable_id` = HĐ được chọn. **[chưa kiểm xong]** picker chọn HĐ ở màn tạo biên bản (`handover_record`? hay loại khác) có lọc bỏ phụ lục không. Danh sách HĐ ở chế độ `handover_record` loại PLG nhưng **vẫn hiện PLBS** (`FirmContractDatatable.php:419-422`).

### 4.2 Quyết toán [code]

- `canCreateSettlementContract`: biên bản thanh lý (nếu có) phải đã duyệt, `isExportedAndAccounted` (gồm PLBS), `isApprovedAllAnnex` (mọi PL đã duyệt), YC lắp đặt đã hạch toán, hết công nợ (`FirmSettlementContractService.php:127-230`).
- Ngày bàn giao (`getHandoverDate`): lấy max ngày của PXH loại 14 / bán hàng mượn của HĐ **và của từng PLBS** (`:301-405`, PLBS `:349-366`).
- Nội dung quyết toán: tab HĐ gốc + tab "annex" (PLG đã duyệt) + mỗi PLBS 1 tab (mục 2.2).

### 4.3 `checkPromotion` (quà khuyến mại) [code]

- `SettlementContractsController.php:533-549`: chỉ duyệt `product_promotions` của **chính HĐ** (`firm_contract_combo_group_option_products.firm_contract_id = id`). Câu báo: "<TITLE loại HĐ> chưa xuất hết hàng khuyến mại". FE gọi ở `resources/views/sale/settlement_contract/formJs.blade.php:55`.
- **Không xét KM của PLBS**, dù PLBS có nút "Yêu cầu xuất hàng khuyến mại" riêng (`FirmContractAdditionAnnexDatatable.php:120-122`).
- Bản kiểm KM trong `isExportedAndAccounted` đã bị comment (`FirmContractService.php:1636-1646`).

---

## 5. Báo cáo bán hàng / doanh số / theo dõi HĐ

| Báo cáo / service | Có cộng PLBS? | Có trừ PLG? | Nguồn |
|---|---|---|---|
| Kế hoạch/thực hiện doanh số (mọi biến thể dùng `getAnnexDataForFirmContract`) | Có (type 2, không lọc trạng thái, không gồm type 5). Caller truyền ids thì có thể rơi mất [chưa kiểm xong] | **Không** (annex rỗng vì join HTHT, và nếu có thì lại bị cộng) | mục 2.3 |
| Theo dõi thực hiện HĐ (`Services/Reports/MonitorContractImplementService.php`) | Có: lấy `firm.id IN ids OR firm.parent_contract_id IN ids`, gom dòng về `COALESCE(firm1.id, firm.id)` (PLBS gộp vào HĐ gốc, trừ ĐHNT) | Có, **chỉ ở cột giá trị HĐ**: `total_after_vat − SUM(total_after_vat các PL type [3,6,10,7,9] status 3)`. Cột doanh số tiêu chuẩn / định mức tính trên `root_quantity` ⇒ **không trừ PLG** | `:61-63`, `:111-121`, `:122-140`, `:288-306` |
| Doanh số tiêu chuẩn theo HĐ | Có (khối riêng) | Có (khối riêng) | mục 2.4 |
| `searchEmplementAllContract` (danh sách HĐ thực hiện) | Không: chỉ type 1/4/8, `total_after_vat as payed_cost` (giá trị gốc) | Không | `SearchContractService.php:556-600` |
| Dashboard việc chờ (HomeController) | Có thẻ đếm chờ duyệt riêng cho PLBS (2), PLG (3), HĐNT PLBS (9), ĐHNT PLG (10), HĐDA PLBS (5), HĐDA PLG (6) | — | `Http/Controllers/HomeController.php:655-900` |

**[chưa kiểm xong]** Còn ~40 báo cáo trong `ReportController` / `Services/Reports` chưa lần riêng: báo cáo bán hàng theo mặt hàng, công nợ quá hạn `HandleDebtOverDueService.php:76-81` (có join `firm_parent` qua `parent_contract_id`), nợ xấu `HandleDebtBadReportService.php:73`. Mẫu chung đã thấy:
1. Doanh số dựa `root_quantity` ⇒ không phản ánh PLG.
2. Giá trị HĐ có lúc trừ PLG qua `total_after_vat`.
3. Công nợ đã gộp sẵn vì hạch toán ghi về HĐ gốc.

---

## 6. Phiếu báo hàng về / mua hàng theo phụ lục

- **Redmine #11689 không liên quan phụ lục HĐ bán hãng.** "Phụ lục" ở đó là **phụ lục HĐ MUA trong nước** `InlandBuyContractAnnex` (cột `product_arrived_notifies.inland_buy_contract_annex_id`). ERP:
  - `Http/Controllers/Order/ProductArrivedNotifiesController.php:120-137`, `:203-234`, `:305-314`, `:369-370`
  - `Http/Controllers/Order/Api/ProductArrivedNotifyController.php:44-45`
  - `Model/Order/ProductArrivedNotify.php:38-40`, `:119+` (`getDataForShowAnnex`), `:266+` (`getDataForProductImportAnnex`)
  - HRM đã port: `Modules/Finance/Entities/ProductImportRequest/ProductArrivedNotify.php:62` [code].
- Mua hàng (`app/Model/Order`, `app/Http/Controllers/Order`) **không** tham chiếu `firm_contract_id` / phụ lục HĐ hãng. Grep chỉ thấy `FirmWarrantyRequestController.php:648-649` (bảo hành, lấy dòng hàng theo `firm_contract_id` đang chọn) [code]. ⇒ Phụ lục HĐ bán **không** đẩy sang luồng mua / báo hàng về.

---

## 7. Cảnh báo hết hiệu lực / giao hàng / thu tiền

- **Hết hiệu lực**: lệnh `Console/Commands/UpdateContractExpried.php:48-113` chỉ quét **HĐ nguyên tắc (7)** quá `until_date`, chuyển "Hết hiệu lực":
  - các ĐHNT con (8) chưa có YCXH / bán hàng mượn
  - **mọi HĐNT PLBS (9)** đang có hiệu lực (`:91-101`)
  - chính HĐNT.

  HĐ hãng 1 / HĐ dự án 4 và PL 2/3/5/6 **không có** cơ chế hết hiệu lực. [DB] type 9 có 239 dòng status 12 (Hết hiệu lực), khớp.
- **Nhắc nợ theo đợt giao** (`Jobs/DebtRemindersJob.php:35-51`): dùng `contract_state_deliveries` / `product_exports.contract_id` của **bảng `contracts` cũ**, không dùng cho HĐ hãng.
- **Quá hạn / nợ xấu**: tính trên `account_details` (đã gắn HĐ gốc) ⇒ phát sinh của PLBS được tính vào HĐ gốc. Ngày bàn giao HĐ gốc được cập nhật khi xuất theo PLBS (`ProductExportsController.php:906` `updateHandoverDate()` trên HĐ gốc).
- **Cảnh báo chờ duyệt PL**: thẻ ở dashboard (mục 5). Thông báo khi gửi duyệt: "Bạn có một phụ lục giảm của hợp đồng hãng cần duyệt từ <tên>" (`FirmContractAnnexService.php:261`) và "Bạn có một phụ lục bổ sung <TITLE> cần duyệt từ <tên>" (`FirmContractService.php:559-560`).
- **Đóng HĐ** (`canClose`, `FirmContract.php:980-1058`): HĐ có hạch toán / YCXH / bán hàng mượn (kể cả của PLBS) thì không đóng được.

---

## 8. HRM: chỗ ĐÃ đọc dữ liệu phụ lục ERP (để nối khi HRM có PL riêng)

### 8.1 Đọc phụ lục `firm_contracts` của ERP (`hrm-api`, origin/gop_db) [code]

| File HRM | Đọc gì | Ghi chú khi HRM có PL riêng |
|---|---|---|
| `Modules/Finance/Entities/Contract/FirmContract.php:65-80`, `:132-142` | const type 2..10, `decrease_annexes()`, `parent_contract()` | — |
| `Modules/CustomerCare/Services/HandoverContractSourceService.php:31-34`, `:272-306`, `:412-413`, `:456-457` | Biên bản BGNT: SL = Σ`root_quantity` (HĐ + PL, trừ type 3) − Σ`quantity` PLG; danh sách PLBS `[2,5,9]` | Nguồn HĐ HRM phải cộng PLBS / trừ PLG tương ứng |
| `Modules/CustomerCare/Services/InstallableContractQtyService.php:13`, `:257` | SL lắp được: dòng `firm_contract_id OR root_firm_contract_id` (gồm PLBS) | Nhánh HĐ HRM phải gom dòng PLBS |
| `Modules/CustomerCare/Services/AssignOtherContractSourceService.php:175-189` | Chi phí tính doanh thu của HĐ + mọi PL (`parent_contract_id`) | Như trên |
| `Modules/CustomerCare/Services/Report/InstallDeliveryRepairDetailReportService.php:137`, `:252-278` | Hàng HĐ + PL theo `root_firm_contract_id` | Như trên |
| `Modules/Finance/Services/MonitorContractImplement/Sources/FirmContractSource.php:82-91`, `:120-151`, `:200-206`, `:313-315` | Port "Theo dõi thực hiện HĐ": gom PLBS về HĐ gốc, trừ PLG khỏi giá trị | `Sources/HrmContractSource.php` hiện **chưa** có khái niệm phụ lục ⇒ phải bổ sung |
| `Modules/Finance/Services/RevenueStandardContract/ErpContractSource.php:17-43`, `:88-127`, `:296`, `:462-477` + `RevenueStandardContractService.php:77-111` + `RevenueStandardContractPrintTable.php:52-103` | Port "Doanh số tiêu chuẩn": khối PL bổ sung / PL giảm | `RevenueStandardContract/HrmContractSource.php` (`contract()`, `returns()`) hiện **chưa** có khối PL |
| `Modules/Finance/Services/PrepickTransferRequestService.php:311`, `:422` | Xuất giữ: PLBS tính cho HĐ gốc (`root_firm_contract_id`) | — |
| `Modules/Finance/Services/ServiceAccountingService.php:336` | Hạch toán DV theo PLBS ghi về HĐ gốc (port ERP) | Nhánh HĐ HRM (`ServiceAccounting/HrmContractServiceAccountingSource.php`) phải làm tương tự |
| `Modules/Finance/Services/ServiceAccountingRequestService.php:232-238` | Phí vận chuyển đã giảm qua `decrease_annexes` | Như trên |
| `Modules/Sale/Services/ContractDeliveredQtyService.php:17`, `:57`, `:242` | SL đã giao HĐ hãng gom cả phụ lục (`root_firm_contract_id`) | Nhánh `hrm_contract` phải gom PL HRM |
| `Modules/Assign/Services/SettlementContractService.php:148-150` | Quyết toán: PLBS type 2 theo `parent_contract_id` | Nhánh HĐ HRM phải thêm |
| `Modules/Finance/Services/DeclareDebt/DeclareDebtContractRegistry.php:79` | type 7..10 | — |
| `Modules/Assign/Services/WaitingAssignTaskService.php`, tab `addition_annex` | Là **PL bổ sung HĐ dịch vụ SC-BH** (`wr_service_contracts` type 3), không phải HĐ hãng | Không liên quan |
| `Modules/Transport/...DeliveryContract*` | Phụ lục HĐ **vận chuyển** (`delivery_contracts.parent_contract_id`) | Không liên quan |

### 8.2 Các nơi HRM đang dùng `hrm_contracts` (HĐ bán HRM) — chỗ phải nối khi có PL HRM [code, mức file]

Nhóm theo phân hệ. Chỉ grep tên file, chưa đọc từng hàm.

- **YCXH / xuất kho**:
  - `Modules/Assign/Services/ProductExportRequestService.php`: `contractRemainingByLine` `:1154`, `sharedParentRemaining` `:1239`. SL còn lại = `hrm_contract_product_prices.qty_needed − đã yêu cầu`, theo dòng HĐ.
  - `ProductExportRequestPickerService.php`, `WarehouseExportRequestService.php`, `WarehouseExportService.php`, `ProductExportService.php`, `ProductExportPostingService.php`
  - `ContractExportProgressService.php` (tab "Xuất hàng")
  - `ContractDeliveryPlanService.php`, `ContractParentImportService.php`
- **KM**: `ContractPromotionService.php` (dùng trong `ContractService::liquidate` `:1752-1767`, chặn thanh lý theo quà KM).
- **Thanh toán / công nợ**:
  - `ContractPaymentScheduleService.php`, `DebtLimitService.php`
  - `Modules/Finance/Services/BillIncome*`, `BillPayment*`, `BillAdjustDept*`, `CustomerDebt/*`, `DeliveryRequestService.php`
- **Hạch toán**: `ServiceAccounting/HrmContractServiceAccountingSource.php`, `ServiceAccountingRequestService.php`, `BorrowSell*`, `ProductImport*`.
- **Thưởng / doanh số / báo cáo**:
  - `BonusContractReport/*`, `BonusEmployee/*`, `BonusMonthReport/*`, `BillProductivitySettlementQuarterCalculator.php`, `SaleByProductReportService.php`
  - `MonitorContractImplement/Sources/HrmContractSource.php`, `RevenueStandardContract/HrmContractSource.php`
- **Lắp đặt / BGNT / CSKH**: `Modules/CustomerCare/Services/AssemblyRequestStoreService.php`, `InstallableContractQtyService.php`, `HandoverContractSourceService.php`, `WrAssignTask*`, `AssignOther*`; `Modules/Sale/Services/HandoverProductRecordSourceService.php`, `ContractDeliveredQtyService.php`.
- **Lệnh nền**: `app/Console/Commands/Assign/ActivateSignedContractsCommand.php`.

---

## 9. Lỗi / điểm lạ ERP (ghi nhận, chưa sửa)

1. **PLG không bao giờ trừ doanh số ở các báo cáo kế hoạch/thực hiện doanh số.**
   - Subquery `annex` INNER JOIN `firm_support_accounting` trong khi PLG không có HTHT ([DB] 0 dòng). Ở caller, biểu thức còn **cộng** `annex.revenue_contract`.
   - Doanh số HĐ gốc tính theo `root_quantity` (SL chưa trừ PLG).
   - Nguồn: `GetDataForPlanImplementSaleService.php:179-214`, `ReportController.php:10940-10946`.
2. **`addition_annex` không lọc trạng thái** (PLBS nháp/từ chối có HTHT vẫn có thể được cộng). Không gồm type 5. Khi truyền ids HĐ gốc thì dòng PLBS bị lọc mất (`GetDataForPlanImplementSaleService.php:138-176`). Phần ids chưa kiểm xong.
3. **`payed_cost` (giá trị HĐ sau PL) của HĐ cha bị ghi đè ngay khi LƯU phụ lục, kể cả nháp / từ chối / đóng.** `FirmContractService.php:533-543`, `FirmContractAnnexService.php:238-250`.
   - [DB] 16 HĐ gốc không có phụ lục nào đã duyệt mà vẫn lệch `payed_cost ≠ total_after_vat`. Ví dụ: id 591 (`total_after_vat` 13.026.600, `payed_cost` 11.226.600, chỉ có 1 PLG nháp); id 6685 (PLG từ chối + PLG nháp).
   - HĐ id 44: có PLBS từ chối, `payed_cost` không khớp phép cộng trừ các phụ lục đã duyệt.
   - Biên bản thanh lý lấy giá trị này.
4. `RevenueStandardContractService::getDataAnnex` dùng `$p->root_qty` cho dòng hàng HĐ hãng, nhưng bảng chỉ có cột `root_quantity` và không có accessor ⇒ định mức/giảm giá của PLG luôn = 0 (`RevenueStandardContractService.php:120-126`). Đã kiểm: không có `root_qty` trong `app/Model/Sale/Firm/`, cột DB không có.
5. `getProductsSummary` (biên bản BGNT) trừ `quantity` của **mọi** PLG type 3, **không lọc trạng thái** (PLG nháp/từ chối cũng bị trừ). Không trừ type 6 (`FirmContractService.php:1733-1744`).
6. `isApprovedAllAnnex` dựng câu báo theo `$contract->type == HDDA_PLBS` (HĐ cha) thay vì `$annex->type` ⇒ PLBS của HĐ dự án (type 5) bị báo là "phụ lục giảm" (`FirmContractService.php:1677`, `:1682`, `:1688`).
7. Biên bản thanh lý: bước nạp **không** gọi `isApprovedAllAnnex`, bước lưu mới gọi (qua `canCreateSettlementContract`). Ngoài ra `isExportedAndAccounted` duyệt PLBS không lọc trạng thái ⇒ PLBS nháp còn hàng chưa xuất chặn thanh lý với câu "Phụ lục bổ sung chưa hạch toán xuất hàng". Còn PLBS nháp được kiểm 2 lần (`:1569-1577` và `:1655-1662`).
8. `checkPromotion` bỏ qua quà KM của PLBS (mục 4.3).
9. `canClose`: trong vòng lặp PLBS, kiểm bán hàng mượn bằng `$this->id` thay vì `$add->id` (`FirmContract.php:1007-1011`).
10. `SearchProductExportRequestService.php:46` gom PL type `[2, 5, 6]`: có HDDA_PLG (6) vốn không có YCXH, nhưng thiếu PL_GIAM (3) ⇒ vô hại nhưng lẫn lộn. Nhánh `assembly_request` (`:84`) chỉ gom type 2, thiếu 5.
11. Picker `delivery_request` không lọc type ⇒ PLG (status 3) vẫn hiện để chọn (`SearchContractService.php:324-333`).
12. Danh sách PLBS lặp 2 lần link "Quản lý hợp đồng" / "Quản lý vận chuyển" (`FirmContractAdditionAnnexDatatable.php:101-104` và `:125-128`). Link "Quản lý vận chuyển" là `href="#"`.
13. (Màn duyệt PLG, thuộc phạm vi agent khác) `FirmContractAnnexesController::approve` trả `responseErrors` khi `validateProductsAndCosts` fail mà **không `DB::rollBack()`**, trong khi đã `save()` status trước đó trong transaction (`:311-324`).

---

## 10. Hàm ý cho thiết kế PL HRM (tóm tắt, chưa phải quyết định)

- PLBS ở ERP là một "HĐ con" đầy đủ: hàng, HTHT, YCXH, xuất giữ, bán hàng mượn, KM, hạch toán DV, PLG con. Nhưng công nợ và ngày bàn giao **dồn về HĐ gốc**.
- PLG ở ERP **không có chứng từ hạ nguồn**. Nó chỉ sửa SL còn lại của HĐ cha (`quantity`), cờ `is_decrease` chi phí, phí vận chuyển giảm. Doanh số chỉ bị trừ khi **quyết toán**.
- Nếu HRM làm PL, các chỗ phải nối ít nhất: SL còn xuất (`contractRemainingByLine`), tab Xuất hàng, KM / thanh lý (`ContractService::liquidate`, `ContractPromotionService`), công nợ / thu tiền (gom về HĐ gốc), các báo cáo nguồn HRM đã có bản ERP gộp PL (`MonitorContractImplement`, `RevenueStandardContract`, BGNT, lắp đặt, `ContractDeliveredQtyService`), quyết toán.

## 11. Chưa kiểm xong

- Caller của `getAnnexDataForFirmContract` truyền ids nào (có id PLBS không). Chưa chạy thử báo cáo để so số.
- View `paymentManage` (Quản lý hợp đồng) xử lý dòng PLG trong `final_products` ra sao.
- Picker HĐ ở màn tạo Biên bản thanh lý (FE gọi loại nào) có lọc PLBS không.
- Báo cáo thưởng tháng / thưởng HĐ có cộng HTHT của PLBS không.
- ~40 báo cáo còn lại trong `ReportController` / `Services/Reports` chưa lần riêng (mới lần các báo cáo ở mục 5).
- Nhánh ZT (`ZTFirmContract*`, `ZtecFirmContract*`) chưa đọc. Giả định cùng cơ chế nhưng chưa kiểm.
- 8.2 mới liệt kê ở mức file, chưa đọc từng hàm HRM.
