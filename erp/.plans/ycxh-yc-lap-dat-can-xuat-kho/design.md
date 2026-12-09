> **KẾT LUẬN BÊN DƯỚI SAI (đính chính 08/12/2026).** YC lắp đặt chỉ cần ĐNXK đã gửi, không cần xuất kho. Đây là lỗi HRM: ĐNXK loại 14 lập trên HRM không ghi nhóm HĐ và không cộng `warehouse_exported_qty`. Bản đúng: `HRM/.plans/gop-db/dnxk-loai14-thieu-tab-hd-hang/`.

# Design — YCXH "Đã đề nghị" chưa lập được "YC lắp đặt" (đúng thiết kế: cần đã xuất kho)

> ⚠️ **Đính chính (08/12):** bản trước của tài liệu này kết luận là "regression need_install" — **SAI HƯỚNG**.
> `need_install` / `Tech\InstallRequest` là tính năng **chết** (bảng `install_requests` rỗng, không phiếu type 14 nào từng set). "YC lắp đặt" thật mà user dùng là **AssemblyRequest** (Customercare — yêu cầu lắp đặt bàn giao), lập từ HĐ hãng.
> Kết luận cuối: **KHÔNG phải bug.** Phiếu chưa lập được YC lắp đặt vì **hàng chưa xuất kho** — đúng như câu trả lời đầu tiên.

## Triệu chứng (user báo 08/12)
YCXH **PYCXH-49685** (ERP), trạng thái **"Đã đề nghị"**, HĐ hãng `HĐDA_TPE_HN_DA_26_0136_105.TPE-VTX` — chưa lập được **"Yêu cầu lắp đặt"**.

## Nguyên nhân gốc (đã lần tới nơi lọc + đối chiếu dữ liệu prod `hrm_erp_gop`)

"YC lắp đặt" = **AssemblyRequest** (`resources/views/customercare/assembly_requests/create.blade.php`). Luồng lập:
1. Chọn **HĐ hãng** ở popup (`searchAllContract`, `type='assembly_request'`) → nhánh này **không lọc status/type** HĐ, HĐ 32160 vẫn hiện.
2. Chọn xong → FE gọi `addFirmContractParent` → **GET `firmContract.getDataForFirmContractAssemblyProduct`** để nạp danh sách **thiết bị lắp đặt**. Rỗng → toastr **"Không có sản phẩm để lắp đặt"** → tắc, không lập được.

**Cổng quyết định — `FirmContractController::getDataForFirmContractAssemblyProduct` (≈dòng 1471-1478):**
```php
$firm_contract_tab_products = FirmContractTabProduct::query()
    ->where(fn($q) => $q->where('firm_contract_id', $id)->orWhere('root_firm_contract_id', $id))
    ->where(fn($q) => $q->where('need_repair', 1)->orWhere('created_at', '<', '2025-11-16 23:59:59'))
    ->select(['*', DB::raw('SUM(warehouse_exported_qty) as warehouse_exported_qty')])
    ->groupBy('product_id', 'unit_id')
    ->having('warehouse_exported_qty', '>', 0)   // ← CHỈ hàng ĐÃ XUẤT KHO mới thành thiết bị lắp đặt
    ->get();
// sau đó mỗi product còn phải FirmContract::getInstallableAvailableQty() > 0
```
⇒ Sản phẩm chỉ trở thành "thiết bị lắp đặt" khi **tổng `warehouse_exported_qty` (SL đã xuất kho) > 0**. Chưa xuất kho thì danh sách rỗng → không lập được YC lắp đặt.

## Dữ liệu prod đã đối chiếu (READ-ONLY `hrm_erp_gop`)
- `product_export_requests` id=49685: `type=14` (XUAT_BAN_HD_HANG), `status=1` (Đã đề nghị), `firm_contract_id=32160`.
- `warehouse_exports WHERE firm_contract_id=32160` → **0 phiếu** (HĐ chưa xuất kho lần nào).
- `firm_contract_tab_products` của HĐ 32160: **mọi dòng `warehouse_exported_qty = 0.00`** → qua HAVING = **0 sản phẩm**.
- Phiếu mới có **ĐNXK PDNXK-44027 status 2** (chờ thủ kho) — chưa thành PXK.

⇒ `getDataForFirmContractAssemblyProduct` trả **mảng rỗng** → FE "Không có sản phẩm để lắp đặt".

## Kết luận: ĐÚNG THIẾT KẾ, không phải bug
- YC lắp đặt (AssemblyRequest) **chỉ lập cho hàng ĐÃ XUẤT KHO** (`warehouse_exported_qty > 0`). Đây là ràng buộc cố ý: chưa có hàng thực xuất thì chưa lắp đặt bàn giao được.
- Phiếu 49685 mới ở bước đề nghị (ĐNXK chờ thủ kho), kho **chưa xuất** → chưa đủ điều kiện.
- "Bình thường vẫn đúng": các HĐ khác lập được vì tới lúc lập YC lắp đặt hàng đã được thủ kho xuất (exported_qty > 0). Không có gì "lưu sai".

**Câu trả lời đầu tiên là ĐÚNG:** *"Phiếu mới gửi đề nghị xuất kho (PDNXK-44027), kho chưa xuất hàng. YC lắp đặt chỉ lập cho hàng đã xuất kho. Nhờ thủ kho xuất phiếu xong rồi lập YC lắp đặt."* Lần giữa phiên đi theo `need_install` là nhầm sang tính năng chết — đã rút lại.

## Hướng xử lý
- **Không sửa code.** Hướng dẫn nghiệp vụ: thủ kho xuất phiếu (ĐNXK 44027 → PXK) → `warehouse_exported_qty` tăng → sản phẩm hiện ở màn lập YC lắp đặt.
- Nếu sau này user muốn đổi nghiệp vụ (cho lập YC lắp đặt trước khi xuất kho) thì đó là **yêu cầu thay đổi nghiệp vụ mới**, không phải sửa lỗi — cần chốt riêng vì `having warehouse_exported_qty > 0` + `getInstallableAvailableQty` là logic dùng chung cả BorrowSell.
