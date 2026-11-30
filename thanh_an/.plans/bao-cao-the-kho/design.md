# Báo cáo Thẻ kho (Sổ kho, mẫu S12-DN) — tóm tắt

> Người phụ trách: @khoipv · 30/11/2026 · Nguồn demo: `c:\Users\Admin\Desktop\demo nhập kho\bc_the_kho.html`
> Spec chi tiết: [docs/superpowers/specs/2026-11-30-bao-cao-the-kho-design.md](../../docs/superpowers/specs/2026-11-30-bao-cao-the-kho-design.md)

## Mục tiêu

Theo dõi nhập – xuất – tồn của **1 mã hàng × 1 kho × 1 kỳ** theo trình tự chứng từ. Mỗi dòng là 1 chứng từ, còn cột SL tồn là số dư chạy. Dữ liệu đọc từ sổ `stock_ledgers` (ĐVT cơ bản).

## Phạm vi đợt 1

- Loại chứng từ: **PNK Nhập mua** (`warehouse_receipts.type = 1`) và **PXK Xuất bán** (`warehouse_exports.type = 1`).
- Màn: `/warehouse/reports/stock-card` (menu Kho → Báo cáo → Thẻ kho).
- Chức năng:
  - Bộ lọc 3 ô bắt buộc.
  - 3 dòng tổng ở đầu bảng.
  - 2 chế độ xem: Theo thời gian / Theo lô-date.
  - Popup xem nhanh chứng từ, có nút mở chứng từ gốc.
  - In A4 ngang theo mẫu S12-DN (2 mẫu).
  - Xuất Excel.
  - Cấu hình cột, giữ bộ lọc khi quay lại màn.

## Quyết định lớn

| # | Quyết định |
| --- | --- |
| G1 | Quyền dùng chung "Xem báo cáo tồn kho" (`StockReportService::ensureCanView`), không phân cấp, không thêm quyền mới |
| G2 | Chỉ 2 loại chứng từ trên; tồn đầu kỳ cũng chỉ cộng 2 loại này |
| G3 | Bộ lọc gồm Hàng hóa (tìm từ xa) + Kho (chỉ các kho có thẻ của mã, tự chọn kho đầu) + Kỳ. Không áp luật "bộ lọc đủ mọi cột", vì lọc bớt dòng sẽ làm sai số dư chạy |
| G4 | Chế độ xem đặt ở toolbar bảng; chỉ bật được khi mã có số lô |
| G5 | Không phân trang. Giới hạn 5.000 dòng sổ/kỳ, vượt quá thì trả 422 "thu hẹp kỳ" |
| G6 | Popup dùng nhãn "Người tạo"; khối ký tên bản in giữ chữ "Người lập" theo mẫu kế toán |
| G7 | Cấu hình cột lưu ở cột mới `column_customizations.warehouse_stock_card` (có migration). Mở chứng từ gốc rồi quay lại vẫn giữ bộ lọc |
| G8 | Tồn đầu kỳ = cộng dồn nhập − xuất trước "Từ ngày" (sổ chưa có dòng tồn ban đầu riêng) |

## Cấu trúc code

- **BE** `Modules/Warehouse`:
  - `Services/StockCardService.php`
  - `Http/Controllers/Api/V1/StockCardController.php`
  - Routes `warehouse/stock-card` (`/`, `/products`, `/warehouses`, `/doc`)
- **FE** `pages/warehouse/reports/stock-card/`:
  - `index.vue`
  - `stockCard.js` (mô hình dòng, dùng chung cho màn / in / Excel)
  - `components/StockCardDocModal.vue`
  - `printStockCard.js`
  - `exportStockCard.js`

## Việc sau (ngoài đợt 1)

- Thêm các loại chứng từ khác: tồn đầu, điều chuyển, kiểm kê, nhập trả, xuất mượn… vào `StockCardService::ledger()` và `DOC_TYPES`.
- Cột "Mục đích nhập" đang hiện "Giữ KH" / "Tồn chung". Khi có thêm loại chứng từ, cần xem lại cột này.
