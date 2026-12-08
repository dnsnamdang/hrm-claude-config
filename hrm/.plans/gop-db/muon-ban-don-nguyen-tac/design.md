# Bán hàng mượn cho đơn hàng nguyên tắc (ĐHNT) HRM — @dnsnamdang
Trạng thái: ĐÃ DEPLOY PROD TPE 08/12/2026 13:50 (api `d9c8591e1` · client `34a423629`) (checkpoint cuối `plan.md`). User duyệt phương án A + hàng trả lại mở lại SL như ERP (mục 10). Thuộc phần tài chính còn lại của ĐHNT (hop-dong-nguyen-tac, Đợt 5).

## 1. Mục tiêu
ĐHNT lập trên HRM bán được hàng khách đang mượn, như ERP (2,345/5,077 phiếu bán hàng mượn theo HĐ hãng trong DB thử là của ĐHNT).
Luồng giữ nguyên: YC xuất mượn → YC xuất bán hàng mượn → (TP/BGĐ nếu vượt hạn mức) → Phiếu xuất bán hàng mượn → ghi sổ.
Không làm: quyết toán, báo cáo thưởng, hàng khuyến mại theo mượn bán, hạch toán dịch vụ của ĐHNT, 11 link dẫn sai ở luồng xuất hàng.

## 2. Hiện trạng HRM
| # | Phát hiện | Căn cứ |
|---|---|---|
| H1 | Popup không có ĐHNT | `Contract::whereSelectableContractOrPlbs` (type 1, 2), dùng chung với hạch toán dịch vụ |
| H2 | API lưu không kiểm loại, trạng thái, người lập của HĐ HRM (chỉ cần tồn tại + có HTHT) | `BorrowSellRequestService::store` / `loadContract`, FormRequest chỉ kiểm required + in |
| H3 | Đơn giá lấy giá niêm yết, bỏ giảm giá và phí ngoài; BE nhận giá từ payload | `loadHrm`, `syncProducts`, `computeAmounts`. DB thử HĐ 10502 dòng 5578: sau giảm 59,375,000, mượn bán dùng 62,500,000 |
| H4 | Số còn lại của YC xuất hàng và mượn bán không trừ lẫn nhau | `contractRemainingByLine` chỉ đọc YCXH; mượn bán chỉ đọc `exported_qty` (chỉ phiếu bán mượn ghi). DB thử HĐ 734 dòng 105: SL 2, YCXH còn 0, mượn bán còn 2 |
| H5 | Dòng hàng con cũng vào danh sách mượn bán | `loadHrm` không lọc `parent_id` (HĐ 734 dòng 3088) |
| H6 | Nhập bán mượn trả lại không gắn HĐ HRM ⇒ không đảo doanh thu / công nợ (đọc code, chưa chạy) | `ProductImportRequestService` ~1171, `BorrowSellReturnProductImportAccountingService:32` |
| H7 | Link HĐ ở 2 danh sách + popup trỏ `/assign/contracts/{id}` | `BorrowSell(Request)ListResource::contractUrl`, `ContractPickerModal.linkOf` |
| H8 | Phiếu YC của HĐ HRM lập từ màn hình lưu `type = 3`, phiếu xuất bán chỉ nhận `type = 1` (hàng thường) ⇒ kế toán kho không lập được phiếu. `type` đang bị dùng lẫn 2 nghĩa: loại HĐ (form) và hàng thường / khuyến mại (BE). Đọc code `origin/gop_db`, chưa bấm thử | `BorrowSellRequestForm.vue:793`, `BorrowSellService.php:89` |
| H9 | `unit_price_after_discount` của HĐ bán CHƯA gồm phí ngoài (vượt trội) | `ContractService::syncUnitPriceAfterDiscount`, `RevenueStandardContract/HrmContractSource:319` |
H2–H6, H8 ảnh hưởng cả HĐ bán HRM đang chạy. DB thử không có YC mượn bán nào của HĐ HRM; chưa xem prod.

**Tạm trích thưởng 35241:** PXH loại 21 – Xuất bán hợp đồng của ĐHNT đi cùng nhánh 8 cụm bút toán với HĐ bán (`ProductExportPostingService:340`); YCXH và HTHT cùng dùng `lineUnitPrice` (giá điều chỉnh) ⇒ theo code là đủ, cùng gốc giá. Mượn bán dùng chung các hàm đó (`firmBranch`). Chưa chạy thử với ĐHNT thật, sẽ chốt bằng test.

## 3. Thiết kế
1. **Chọn chứng từ:** thêm điều kiện riêng cho mượn bán, KHÔNG sửa `whereSelectableContractOrPlbs`. ĐHNT: type 6, Có hiệu lực / Đang thực hiện, có ngày hiệu lực, đúng người lập, đúng công ty đang thao tác (`CurrentCompany::id()`), còn hàng. Không có HĐNT, PLBS HĐNT, PLG.
2. **Chặn ở API:** tải dữ liệu và lưu đều kiểm đúng điều kiện của popup; sai ⇒ 422 "Không thể chọn hợp đồng này!".
3. **Đơn giá do BE lấy từ dòng hàng, bỏ giá trong payload:**
   - ĐHNT: niêm yết = sau giảm = `lineUnitPrice`, phí ngoài 0 (như YCXH).
   - HĐ bán / PLBS: niêm yết `quoted_price`, phí ngoài `extra_price`, sau giảm `unit_price_after_discount + extra_price` (H9). Đính chính: bản duyệt ghi "như YCXH", nhưng YCXH đang thiếu phần phí ngoài, xem mục 8.
4. **Một số còn lại chung:** `contractRemainingByLine` trừ thêm YC mượn bán còn sống (trừ Đang tạo, Không duyệt); mượn bán đọc lại hàm này. Khoá dòng HĐ khi lưu ở cả hai luồng để hai người lưu cùng lúc không vượt. Chỉ bán dòng cha, theo từng dòng hợp đồng (2 dòng cùng mã hàng khác giá không gộp). Hàm dùng chung ⇒ phải chạy lại test YCXH, phụ lục giảm, tiến độ xuất.
5. **Giá niêm yết đổi sau khi duyệt đơn: không chặn.** Khác ERP (`checkDiffPrice`), theo chốt 05/12 cho YCXH (câu 2, Đợt 3).
6. **Hàng mượn bán trả lại:** phiếu nhập loại 9 gắn HĐ HRM để đảo doanh thu, công nợ, tạm trích thưởng về đúng đơn.
7. **Hiển thị:** tên loại "Đơn hàng nguyên tắc" ở popup và form; link về `/assign/principle-orders/{id}`. Không thêm màn, không đổi bố cục.
8. **Có sẵn, chỉ thêm test:** đơn đã có YC mượn bán không bị hết hiệu lực theo HĐNT, không hủy duyệt được; ghi sổ mượn bán chuyển đơn sang Đang thực hiện.

## 4. Phương án
- **A (đề xuất):** sửa chung cho ĐHNT + HĐ bán + PLBS. Một quy tắc giá và số lượng; HĐ bán đổi hành vi (giá theo giá sau giảm, số còn lại trừ chung, chỉ người lập chọn được).
- **B:** chỉ ĐHNT theo quy tắc mới, HĐ bán giữ nguyên. Ít đổi hơn nhưng để lại lỗi giá + bán vượt ở HĐ bán.

## 5. Phạm vi kỹ thuật
Không migration, không quyền mới. BE: `BorrowSellRequestService`, `BorrowSellRequestSourceService`, `BorrowSellService`, 2 ListResource, `Contract`, `ProductExportRequestService`, `ProductImportRequestService`. FE: `ContractPickerModal`, `BorrowSellRequestForm`.
Rủi ro: nhánh `gop_db-plg-don-hang-nguyen-tac` (PLG ĐHNT, chưa push) có thể đụng cùng hàm số còn lại.

## 6. Kiểm
PHPUnit: điều kiện chọn (đúng / sai người, loại, trạng thái, công ty), payload sửa giá, bán vượt chéo 2 luồng, bút toán 1311 / 5111 / 35241 của PXH và phiếu bán mượn ĐHNT, trả lại hàng. E2e: lập YC mượn bán từ ĐHNT, mở link đơn ở 2 danh sách.

## 7. Chưa kiểm
Dữ liệu prod đã có phiếu mượn bán của HĐ HRM sai giá / vượt SL chưa; Hàng trả lại: xem mục 10.

## 8. Phát hiện ngoài phạm vi (chờ user quyết)
- **YCXH loại 21 – Xuất bán hợp đồng, HĐ bán có phí ngoài (vượt trội):** `writeContractLines` ghi đơn giá sau giảm thiếu `extra_price`. `ProductExportPostingService::prepareData` tính giảm giá = (niêm yết + phí ngoài) − sau giảm ⇒ phí ngoài bị tính thành giảm giá, doanh thu thuần và công nợ khách thiếu đúng phần phí ngoài. Theo code `origin/gop_db`, chưa chạy thử, chưa xem prod. ĐHNT không bị (phí ngoài = 0).
- **HĐ dịch vụ lập từ màn HRM** lưu `type = 2` (khuyến mại) ⇒ cũng không lập được phiếu xuất bán, cùng gốc với H8.

## 9. Đối chiếu ERP (08/12, yêu cầu "áp dụng đúng logic ERP" cho HĐ bán HRM)
Đọc code `origin/gop_db` của ERP, hrm-api; `origin/develop` của hrm-api. Số liệu từ `hrm_erp_rbac_rehearsal`. Chưa chạy thử trên màn hình.

| Quy tắc ERP (HĐ hãng) | Căn cứ ERP | Thiết kế này |
|---|---|---|
| Chỉ người lập, HĐ Có hiệu lực | `FirmContract::canProductExport` | Khớp (HRM thêm Đang thực hiện vì xuất nhiều đợt) |
| Giá = niêm yết + phí ngoài, giảm giá = phần chênh với `allocated_price` | `FirmContractBorrowSellService::prepareData` | Khớp (mục 3.3) |
| SL còn lại trừ chung YCXH và mượn bán, cả 2 chiều | `getExportingQty` + `getBorrowingQty`; YCXH trừ `borrow_sell_request` | Khớp (mục 3.4) |
| Chỉ phiếu mượn bán Chờ kế toán kho (2) giữ chỗ | `getBorrowingQty` | KHÁC có chủ ý: giữ chỗ cả Chờ TP / BGĐ duyệt (10, 11), nếu không 2 phiếu vượt hạn mức cùng bán 1 số hàng |
| Hàng con cũng chọn được | `getDataForBorrowSell` không lọc `child_parent_id`; DB thử 0 dòng con | KHÁC có chủ ý: chỉ dòng cha, vì Phase 29 user chốt hàng con chỉ ghi giá vốn, không 131 |
| **Hàng trả lại mở lại SL** (cả bán trả lại và bán mượn trả lại) | `ProductImport`: `exported_qty -= qty`; 170/2,595 dòng có trả đã xuất lại vượt SL ban đầu | USER CHỐT 08/12: làm như ERP cho cả YCXH và mượn bán, thay điểm 6 mục 3 Phase 30 (Claude tự chốt). Chi tiết mục 10 |
| Chặn khi giá niêm yết đổi | `checkDiffPrice`, chỉ ĐHNT | HĐ bán: ERP không chặn, khớp. ĐHNT: khác theo chốt 05/12 |
| PLBS ghi sổ về HĐ gốc | `BorrowSellsController::store` | Đã có (`BorrowSellPostingService:88`) |

**Trùng với `develop` (commit 4748f2b8d, 412a22c1f, chưa vào gop_db):** đã sửa H8 và HĐ dịch vụ `type = 2` (luôn lưu `type = 1`), thêm lưu nháp / sửa / xoá YCXBHM. Khi code: lấy đúng cách sửa `type` của develop, không viết bản khác; để quy tắc HĐ HRM ở service riêng để lúc gộp develop thì gọi từ `prepareSave()`.

## 10. Hàng trả lại mở lại số lượng (user chốt 08/12)
- **Công thức:** còn lại = SL HĐ − SL phụ lục giảm − (YCXH + mượn bán còn sống) + đã trả lại.
- **Thời điểm:** khi phiếu nhập hàng trả lại hoàn tất, như ERP. Mới lập yêu cầu nhập trả thì chưa mở.
- **Nguồn số:** `product_export_request_details.returned_qty` (nối dòng HĐ qua `hrm_contract_product_id`, phiếu loại 21 – Xuất bán hợp đồng) và `borrow_sell_request_products.returned_qty`. Không dùng `product_export_request_tab_products.returned_qty`: code ghi vào dòng đầu tiên cùng mã hàng của HĐ, sai khi HĐ có 2 dòng cùng mã.
- **Kéo theo:** popup chọn HĐ của YCXH (lọc SQL riêng), nút Yêu cầu xuất hàng trên HĐ, tab Xuất hàng, giới hạn phụ lục giảm (giảm được cả phần khách đã trả). Dữ liệu cũ có hàng trả cũng được mở lại ngay khi lên bản này, không cần migration.
- **Tab Xuất hàng:** các cột giữ số gộp; Còn lại và trạng thái dòng tính theo số đã trừ hàng trả. Dòng đã hoàn tất mà khách trả 2 sẽ không còn "Hoàn tất" cho tới khi xuất bù.
- **Không đổi:** hàng cha lắp từ con chưa trả lại được (chốt 10/11); quà khuyến mại loại 22 không thuộc phần này.

### Kết quả kiểm 08/12/2026, 12:50 (prod api `cb46ba2c8`, chỉ SELECT)
- **Phí ngoài ở YCXH loại 21 – Xuất bán hợp đồng: XÁC NHẬN lỗi.** DB thử (hoàn tác): niêm yết 1,000,000 + phí ngoài 100,000 − giảm 50,000 ⇒ YCXH ghi sau giảm 950,000, `prepareData` ra giảm giá 150,000 (đúng là 50,000). Đã chạy tới `prepareData`, chưa chạy ghi sổ trọn phiếu.
- Prod: 1 HĐ có phí ngoài (id 22, 4 × 521,000), 1 YCXH dính: `PYCXH-49708`, dòng 345955, `allocated_price` 15,979,000, đúng phải 16,500,000. Đã có `PDNXK-44049`, chưa có PXK, chưa có PXH. Prod chưa có PXH nào gắn HĐ HRM ⇒ CHƯA có bút toán sai. Nếu đi tiếp: công nợ ghi 69,029,280 thay vì 71,280,000 (thiếu 2,250,720 gồm VAT 8%).
- PXH lấy giá từ dòng YCXH lúc lập ⇒ sửa code xong vẫn phải sửa dòng 345955.
- Chỗ sửa: `ProductExportRequestService::writeContractLines`, `ContractParentImportService:325` (PXH cha tự sinh khi lắp từ con, cùng cách lấy giá).
- **Mượn bán HĐ HRM (H8): prod có 4 yêu cầu `type = 3`, đều Chờ kế toán kho, đều lập 08/12:** 05758 (giá đúng, HĐ Có hiệu lực); 05761, 05762 (giá đúng, HĐ mới ở KH đã ký, chưa hiệu lực); 05763 (giá 1,290,000, đúng phải 1,231,481.48). Đính chính plan Task 4: không phải phiếu cũ nào cũng sai giá.

**Đã sửa code 08/12, ĐÃ DEPLOY PROD TPE 08/12 13:40 (api 88b31d6f4 · client f89757c93):** e2e `contracts-export-extra-price.spec.ts`; worktree `wt-fix-phi-ngoai/hrm-api`, nhánh `gop_db-fix-phi-ngoai-xuat-hang` từ 1dfd942a9. Hàm chung `ContractProductPrice::priceAfterDiscountWithExtra()` dùng ở `writeContractLines`, `contractRemainingByLine` (màn lập YCXH), `ContractParentImportService`. ⚠️ `contractRemainingByLine()['unit_price_after_discount']` nay ĐÃ gồm phí ngoài ⇒ phần mượn bán đừng cộng thêm lần nữa; nên dùng chung hàm này cho HĐ bán. Còn: deploy + sửa dòng 345955 của PYCXH-49708 trên prod (hỏi riêng).

**08/12 13:33 đã sửa số liệu prod:** PYCXH-49708 và PYCXBHM-05763 nay đúng giá (giá cũ/mới: `sua-du-lieu-prod-0812.md`). 05763 vẫn `type = 3`, chờ bản sửa mượn bán như 05758/05761/05762.
