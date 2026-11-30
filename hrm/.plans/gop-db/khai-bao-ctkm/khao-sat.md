# Khảo sát: Khai báo Chương trình khuyến mại (ERP → HRM) — 30/11/2026

Nguồn ERP: `TanPhatDev` nhánh gop_db — `Sale\NewComboCategoryController` (878 dòng), view `sale/new_combo_categories/`,
class JS `partials/classes/sale/ComboCategory|ComboCampaign*.blade.php`, model `app/Model/Sale/ComboCategory.php`, `ComboCampaign*.php`.
Menu ERP: Thông báo → "Chương trình khuyến mại" (topmenubar:834); Kế toán → Quản lý giá - CTKM → Giá bán (topmenubar:930).
Màn cũ `comboCategory.*` / `comboCampaign.*` / `promoCampaign.*` chỉ còn ở `topmenubar_old` — KHÔNG port. Cùng bảng, `is_old_campaign` luôn 0.

## 1. Bảng (dùng chung ERP, số bản ghi local)

| Bảng | Bản ghi | Ghi chú |
|---|---|---|
| `combo_categories` | 499 | name, from_date, to_date, status (1 Kích hoạt / 2 Chưa áp dụng-Tạm dừng), approved 0/1, scope/sellers/customers (1 toàn bộ / 2 một phần), note, attachments (URL S3 nối ", "), is_old_campaign, created_by |
| `combo_category_has_companies` / `_departments` / `_customer_groups` | 28 / 2 / 154 | phạm vi áp dụng |
| `combo_campaigns` | 5592 | mã KM: code `CTKM-xxxxx`, name (unique khi tạo), type '0' Đơn lẻ / '1' Combo / '2' Hàng tặng theo CTKM |
| `combo_campaign_products` | 5639 | hàng bán hưởng KM: product/model/unit snapshot, buy_qty (combo), max_qty, used_qty, note |
| `combo_campaign_checkpoints` → `_groups` → `_group_options` → `_group_option_products` | 4819/4819/5610/5633 | Mốc "mua N" → nhóm → phương án "Hoặc" → hàng tặng "Và" (qty, max_qty, base_unit_qty, unit_coefficient) |
| `combo_campaign_groups` | 1110 | nối mã type 2 với các mã type 0/1 |
| `combo_campaign_promotions` | 0 | không dùng |

`used_qty` không ai cập nhật (luôn 0), `max_qty` chỉ lưu, không kiểm.

## 2. Danh sách ERP

- Cột: STT, Tên (link show), Từ ngày, Đến ngày, Trạng thái, Duyệt, Người tạo, Ngày tạo, Hành động.
- Lọc: Tên (text), Trạng thái, Duyệt, Người tạo. Sort mặc định created_at DESC.
- Hành động: Sửa (chưa duyệt + người tạo + quyền) · Gia hạn (người tạo + quyền; modal Hạn mới ≥ from_date + file bắt buộc pdf/png/jpg) ·
  Tạm dừng/Tiếp tục (đã duyệt + người tạo + quyền, đảo status 1↔2) · Sao chép (luôn) · In (luôn, mẫu `CHUONG_TRINH_KHUYEN_MAI_MOI`, khổ ngang).
- Không có Xuất Excel / Import / Xoá (route delete là hàm rỗng).
- Phạm vi xem: không lọc, ai cũng thấy hết.

## 3. Form tạo/sửa ERP

- Tab Thông tin: Tên* (≤255), Từ ngày* (tạo: ≥ hôm nay), Đến ngày* (≥ Từ ngày), Trạng thái*, Ghi chú, File đính kèm (bắt buộc khi bấm Duyệt).
- Tab Phạm vi: scope Toàn hệ thống/Công ty[]; customers Toàn bộ/Nhóm KH[]; sellers Toàn bộ/Phòng ban[] (lọc theo công ty đã chọn).
- Mã KM (≥1): tên*, loại Đơn lẻ/Combo; A. Hàng bán (≥1; ĐVT, buy_qty* khi Combo, SL giới hạn* ≥1, ghi chú, chặn trùng);
  B. Mốc (≥1): qty 1–999999 → nhóm "Hoặc" → hàng tặng "Và" (ĐVT, SL tặng, SL giới hạn*, ghi chú).
- Hàng tặng theo CTKM (tùy chọn, type 2): tên nhóm*, chọn các mã KM (≥1), mốc/hoặc/và như trên.
- Chỉ có KM tặng hàng (không giảm %/tiền).
- Nút Lưu (approved=0) / Duyệt (approved=1, tự duyệt, 1 cấp). Đã duyệt thì khoá sửa vĩnh viễn.
- Sửa = xoá cứng cây con rồi tạo lại. Không có lịch sử.

## 4. Quyền ERP

Một mã `sale.khuyen_mai.manage` (Catalog `sale.php:499`, platforms `['erp']`). Lỗ: `getDataForCopy` không kiểm quyền; index/show/print không kiểm.

## 5. Lỗi có sẵn bên ERP (không sửa ERP, HRM làm đúng)

- Nút Gia hạn POST nhầm route màn cũ; nút Hủy ở edit trỏ màn cũ.
- Sao chép không xoá id combo_campaigns.

## 6. Hiện trạng HRM

- Đã có phần ÁP DỤNG (đọc thẳng `combo_*`, port `checkActive`): báo giá — Manh Cuong 30/10; hợp đồng — dnsnamdang 25/11.
  `QuotationPromotionService::activeCategoryQuery` lọc approved=1, status=1, is_old_campaign=0, trong hạn, phạm vi.
- CHƯA có màn/route/API khai báo. Menu: `subsystem-menu/lookup.js:55` mục xám "Chương trình khuyến mại"; `finance.js:488` nhóm "Quản lý giá - CTKM" chưa có mục CTKM.
- STATUS: chưa ai nhận. Không có nhánh nào.
- ⇒ Port khai báo ghi THẲNG vào các bảng `combo_*`, phần áp dụng dùng được ngay, ERP vẫn đọc được.

## 7. Quyết định đã chốt với user (30/11/2026)

1. Menu: phân hệ **Tài chính** → nhóm "Quản lý giá - CTKM" → "Giá bán" (`subsystem-menu/finance.js:488`) thêm mục
   "Chương trình khuyến mại". Mục xám cùng tên ở `lookup.js:55` trỏ cùng link.
2. Phạm vi xem như ERP (ai cũng xem hết). Tạo/sửa: mã `sale.khuyen_mai.manage`, thêm `hrm` vào `platforms`.
3. Thay tự duyệt bằng **luồng duyệt từ dưới lên**. User nghiêng về **TP → BGĐ** nhưng **CHỜ HỎI KHÁCH** số cấp.
   - Gia hạn phải qua duyệt; Tạm dừng/Tiếp tục làm ngay như ERP.
   - Từ chối (bắt buộc lý do) → trả về người tạo sửa rồi gửi duyệt lại.
   - ERP giữ nguyên code: CTKM tạo bên ERP vẫn tự duyệt như cũ; luồng duyệt chỉ áp cho CTKM tạo/sửa trên HRM.
   - Phần áp dụng (báo giá/HĐ) chỉ thấy CTKM khi `combo_categories.approved = 1` ⇒ HRM chỉ set approved=1 khi duyệt cấp cuối;
     trạng thái chờ duyệt lưu ở bảng HRM riêng (không thêm cột vào bảng ERP).
4. Thêm Xuất Excel + Cấu hình cột + Lịch sử thay đổi (bảng `hrm_*` riêng, ERP không ghi lịch sử).
