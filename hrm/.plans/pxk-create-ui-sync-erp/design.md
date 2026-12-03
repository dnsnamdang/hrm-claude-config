# Đồng bộ giao diện màn Lập/Sửa phiếu xuất kho (HRM) theo ERP "Dự kiến lấy hàng"

Ngày: 03/12/2026. Yêu cầu user: "bước dự kiến lấy hàng erp, hrm đang khác nhau về giao diện quá, đồng bộ lại".

ERP gốc: `TanPhatDev/resources/views/warehouse/warehouse_exports/create.blade.php` (+ class JS `partials/classes/warehouse/WarehouseExportLot*.blade.php`).
HRM: `hrm-client/pages/finance/warehouse-exports/create.vue`, `_id/edit.vue`; BE `Modules/Assign/Http/Controllers/Api/V1/WarehouseExportController.php`.

## Nguyên tắc
ERP là nguồn NỘI DUNG (trường, cột, tính toán), HRM giữ khung giao diện (V2BaseFormCard, V2Base*, V2Footer).

## Khác biệt & quyết định

| ERP | HRM trước | Quyết định |
|---|---|---|
| Thẻ "Thông tin chung": Phiếu ĐNXK, **Người nhận hàng (*)**, Kho xuất, **Người đề nghị**, Ghi chú | Mã ĐNXK, Loại xuất, Kho xuất, KH, Nơi giao hàng, Cồng kềnh, Ghi chú | Thêm Người nhận hàng (bắt buộc), Người đề nghị; tiêu đề thẻ = tên loại xuất (ERP header) |
| Khối khách hàng (Mã KH, KH, SĐT, Địa chỉ, Người/ĐT liên hệ, Địa chỉ giao hàng, Hàng cồng kềnh/nặng trên 50kg) chỉ loại 1/2/8 | luôn hiện KH + nơi giao | Hiện khi ĐNXK có khách hàng (HRM loại 21... có KH, ERP chưa có loại này) |
| Tab Vận chuyển chỉ khi loại có giao hàng (`getHasDeliveryTypes`) | luôn hiện | Ẩn với loại ERP không giao hàng: 5, 9, 10, 16 |
| Tab Bốc xếp | không có | NGOÀI PHẠM VI — PXK HRM chưa có BE bốc xếp |
| Bảng phẳng: STT, Tên, Model, Mã, Thương hiệu, ĐV đề nghị, SL đề nghị, **ĐV xuất (chọn)**, SL đề nghị theo ĐV xuất, Chi tiết (Vị trí, Lô, Tồn, SL xuất), SL xuất theo ĐV xuất, SL xuất theo ĐV đề nghị, Hình ảnh, dòng Tổng cộng | thẻ riêng từng hàng, chỉ Vị trí/Tồn/SL xuất | Port đủ cột ERP (component `components/warehouse-export/PxkProductTable.vue`) |
| Chọn Vị trí/Lô qua popup tìm kiếm | liệt kê sẵn mọi (vị trí, lô) còn tồn | GIỮ cách HRM (liệt kê sẵn), thêm cột Lô hiển thị số lô |
| Người nhận BE `required|exists:employees,id` ở store + update | nullable | Đổi theo ERP |

Tồn (`stock_position_details.qty`) là đơn vị gốc; khi đổi ĐV xuất: Tồn hiển thị = tồn / hệ số ĐV xuất, kiểm SL xuất × hệ số ≤ tồn.
