# Rà soát Chương trình khuyến mại (CTKM) trên Báo giá HRM ↔ ERP (24/11/2026)

Nguồn đọc: HRM `wt-hop-dong-ban` (= origin/gop_db-xuat-hang-cha-con api d0f13bb53) ·
ERP `origin/gop_db` (đọc bằng git show). Dữ liệu: DB `hrm_erp_rbac_rehearsal`.
Chỉ đọc, chưa sửa gì.

## 1. CTKM đã khai báo được bên HRM chưa? — CHƯA
- HRM KHÔNG có màn khai báo / duyệt / kích hoạt / gia hạn CTKM. Cả hrm-api lẫn hrm-client chỉ có
  phần ÁP CTKM vào báo giá (`QuotationPromotionService`, `QuotationPromotionSection/PickerModal/GiftTable`,
  route `promotion-categories`).
- HRM đọc thẳng bảng ERP trong DB gộp: `combo_categories`, `combo_campaigns`, `combo_campaign_products`,
  checkpoint → group → option → option_products, `combo_campaign_groups`, `combo_category_has_*`.
- Khai báo vẫn làm trên ERP: menu "Chương trình khuyến mại" = `newComboCategory.*`
  (`NewComboCategoryController`), quyền `sale.khuyen_mai.manage`. Màn cũ `combo_categories`,
  `combo_campaigns`, `promo_campaigns` vẫn còn route nhưng không có trên menu.
- Dữ liệu rehearsal: 496 chương trình (đều `is_old_campaign=0`), 5 chương trình đang áp dụng hôm nay,
  mới nhất tạo 19/10/2026.

## 2. So luồng áp CTKM trên báo giá với ERP

ERP gốc: `resources/views/sale/firm/quotations/formJs.blade.php:57-100` (gọi `new_combo_categories/getListDataForUse`,
`/{id}/getDataForUse`), `ComboCategory::checkActive/getListDataForUse/getDataForUse`,
`FirmQuotation::validateComboCategories/syncComboCategories/syncPromotions`, `ComboCampaign::checkActive`.

| # | Điểm | ERP | HRM | Kết luận |
|---|---|---|---|---|
| K1 | Lọc chương trình | approved, status=1, còn hạn, is_old_campaign=0 (ở getListDataForUse), có hàng khớp ô tìm | Như ERP (`activeCategoryQuery` + whereExists sản phẩm) | ✅ khớp |
| K2 | Phạm vi khách / công ty / phòng | `checkActive`: nhóm KH (customers=một phần), công ty (scope), phòng ban (sellers) của NV | Như ERP | ✅ khớp, trừ K3 |
| K3 | Công ty của NV khi kiểm phạm vi | `$employee->info->company_id`: accessor `EmployeeInfo::getCompanyIdAttribute` ⇒ NV đang đăng nhập + nhiều công ty thì lấy **công ty đang chọn trong session** | `ei.company_id` thô trong DB | ⚠️ LỆCH cho NV nhiều công ty (lập BG ở công ty phụ ⇒ HRM xét theo công ty gốc). Chưa đo số NV bị ảnh hưởng |
| K4 | NV dùng để kiểm | Popup: người đang đăng nhập; Lưu: `created_by` của BG | `created_by` của BG (chưa có BG: người đăng nhập) | ✅ tương đương (chỉ người lập sửa BG) |
| K5 | Chưa chọn KH | Danh sách rỗng / báo "Chưa đủ thông tin khách hàng" | Như ERP | ✅ |
| K6 | Mã KM `status` | List không lọc; Lưu chặn mã status≠1 (`ComboCampaign::checkActive`) | Chỉ nạp mã status=1 (mã đã lưu vẫn nạp) | ✅ cùng kết quả (design ghi lệch c) |
| K7 | Kiểm lúc Lưu (BE) | CHỈ kiểm chương trình còn hiệu lực (mã kiểu 0/1, bỏ qua quà kiểu 2). SL mua / SL quà chỉ kiểm ở JS | Kiểm hiệu lực + SL mua + mốc + SL quà ở BE; kiểm lại lúc Gửi duyệt | ✅ HRM chặt hơn (cố ý) |
| K8 | Công thức SL mua / mốc / SL quà | JS FirmQuotationCombo* | Port đúng 3 kiểu 0/1/2, mốc floor, Σ(SL chọn × mốc) ≤ SL mua | ✅ (đã chốt design quotation-gap-0308) |
| K9 | SL mua vs dòng hàng | ERP tự sinh tab "Hàng mua theo …" | Nhập ở mục KM, Σ ≤ SL trong BG, báo đỏ không tự kéo | ✅ lệch có chủ đích (design a, b, 11/11) |
| K10 | Lưu hàng tặng | `firm_quotation_promotions` (giá theo loại giá, GG 100%, thành tiền 0) | Không lưu, dựng lại khi đọc (`giftSummary`) | ✅ ERP chỉ GHI, không chỗ nào đọc (git grep) ⇒ không mất chức năng |
| K11 | Trừ SL quà đã dùng (`used_qty`) | KHÔNG có code nào ghi `used_qty` (chỉ migration + JS đọc) | Cũng không ghi | ⚠️ Lỗ chung cả 2 bên: "SL còn lại" luôn = max_qty. Rehearsal: 0/5.499 + 0/5.444 dòng used_qty>0 |
| K12 | Đồng bộ KM sang ERP | — | Không đồng bộ (chốt 27/10) | ✅ có chủ đích |
| K13 | Bản in | Không in hàng tặng | Không in | ✅ khớp |
| K14 | KM sang Hợp đồng | HĐ có bảng KM riêng (`FirmContract::syncComboCategories`) + xuất hàng KM | HĐ HRM không có KM | ⏸ A5, user đã chốt để sau |

## 3. Việc cần user chốt
- K3: NV nhiều công ty có xét phạm vi CTKM theo công ty đang làm (như ERP) không.
- K11: có cần trừ SL quà đã dùng không (ERP cũng chưa làm); nếu có thì trừ ở bước nào (duyệt BG / HĐ / xuất kho).
- Khai báo CTKM: tiếp tục khai trên ERP, hay port màn khai báo sang HRM.

## 4. User chốt 24/11/2026
- Khai báo CTKM: TẠM THỜI vẫn khai trên ERP; user sẽ chuyển dần sang HRM (chưa làm màn khai báo).
- K3: phạm vi công ty LUÔN lấy theo công ty đang chọn (như ERP). Cần sửa `QuotationPromotionService::context()`
  (đang lấy `ei.company_id` thô). Chưa có lệnh "làm".
- K11: báo giá KHÔNG trừ SL quà; SL KM chỉ chốt trên HỢP ĐỒNG, xuất hàng khuyến mại sẽ trừ ⇒ gắn với A5
  (KM trên HĐ — để sau). Báo giá giữ nguyên.

## 5. K3 — ĐÃ SỬA 24/11/2026 (user chọn 1 + "làm"), CHƯA commit
- Nhánh `gop_db-ctkm-cong-ty-dang-chon` (worktree wt-hd-giam-gia/hrm-api, tách origin/gop_db-xuat-hang-cha-con d0f13bb53). Chỉ hrm-api.
- `QuotationPromotionService::context()`: công ty = `quotations.company_id` (BG đã lưu; BaseModel gán = CurrentCompany lúc lập)
  ?: `CurrentCompany::id()` (BG chưa lưu) ?: công ty gốc hồ sơ. Phòng ban giữ theo hồ sơ người lập.
- Test mới `Modules/Assign/Tests/Feature/QuotationPromotionCompanyContextTest.php` 4/4 (RED 4/4 trước sửa: trả công ty gốc 1 thay vì 4/5).
  `tests/Unit/QuotationPromotionCalculateTest` 10/10. DB `hrm_erp_rbac_rehearsal` (export env).
- Không migration, không FE. Intelephense báo "Undefined type App\Support\CurrentCompany" là báo nhầm (class có, test chạy qua).

---

# Phần II — CTKM trên Hợp đồng (rà soát 24/11/2026, CHỈ ĐỌC) — mục A5

## ERP (origin/gop_db)
- HĐ hãng có bộ bảng KM riêng `firm_contract_combo_categories / _combos / _combo_products / _combo_groups /
  _combo_group_options / _combo_group_option_products` (`FirmContract::syncComboCategories`, FirmContract.php:1529).
  Dòng quà có `take_qty` (SL tặng chốt), `max_take_qty`, `exported_qty` (đã xuất).
- KM trên HĐ **kế thừa từ báo giá, CHỈ ĐỌC**: form HĐ (contracts/form.blade.php:640-820) mọi ô SL mua / Số lần nhận
  `disabled`, không có nút thêm/bỏ chương trình. Lưu HĐ KHÔNG kiểm lại hiệu lực CTKM (không gọi checkActive).
- Xuất KM: YCXH loại 15 `XUAT_KM_HD_HANG`, chỉ khi `canProductExportPromotion` (HĐ Có hiệu lực + đúng người lập +
  còn dòng `take_qty − exported_qty − exporting_qty > 0`). `exporting_qty` tính động từ YCXH đang chạy
  (`getExportingQty`), chặn vượt ở ProductExportRequest.php:2081. Xuất xong: `exported_qty += qty`
  (ProductExport.php:1777-1789), lấy từ kho KM.
- Bản in HĐ có bảng hàng tặng (`FirmContractPrint.php:256, 1057, 1310` — cột take_qty).
- Thanh lý HĐ xét hàng KM chưa xuất (`SettlementContractsController.php:540`: take_qty > exported_qty).
- HĐ hãng lập TỪ BÁO GIÁ HRM (deep-link `hrm_quotation_id`): API HRM `erp-contract/{id}` chỉ trả quotation/groups/products
  ⇒ **KM của báo giá HRM KHÔNG sang HĐ ERP** (lỗ hiện có).
- Dữ liệu rehearsal: 4.015 HĐ hãng có KM, 7.048 dòng có quà, 5.826 dòng đã xuất; 3.727 YCXH loại 15 ⇒ KM trên HĐ dùng NHIỀU.

## HRM hiện tại
- `hrm_contracts`: không có KM (grep 0). `createFromQuotation` không chép `quotation_promotions`.
- YCXH: loại 15 đã port (nguồn = combo KM của HĐ HÃNG ERP `firm_contract_combo_group_option_products`, kho KM,
  hạch toán chỉ giá vốn — `.plans/gop-db/ycxh-xuat-khuyen-mai-type15`). HĐ HRM chỉ có loại 20/21 (xuất sản xuất / xuất bán).
- Báo giá HRM có KM: rehearsal mới 1 báo giá (36 dòng `quotation_promotions`).

## Khoảng trống cần thiết kế (A5)
1. HĐ HRM kế thừa KM từ báo giá (snapshot chương trình + mã + lựa chọn + SL tặng chốt), hiển thị chỉ đọc ở Lập/Sửa/Xem.
2. Chỗ lưu: bảng mới `hrm_contract_*` hay ghi bộ bảng ERP `firm_contract_combo_*`.
3. Xuất KM theo HĐ HRM: loại YCXH nào (mở rộng 15 nhận nguồn HĐ HRM, hay loại mới như 20/21), trừ `exported_qty`.
4. Bản in HĐ: biến/bảng hàng tặng.
5. Thanh lý HĐ HRM: có chặn khi còn quà chưa xuất không.
6. (Ngoài HĐ HRM) HĐ hãng ERP lập từ báo giá HRM đang rơi mất KM.
