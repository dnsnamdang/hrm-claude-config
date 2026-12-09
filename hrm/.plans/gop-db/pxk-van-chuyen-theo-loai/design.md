# PXK (Phiếu xuất kho) — hiện khối Vận chuyển theo loại, giống ERP HĐ bán hàng hãng

**Branch:** gop_db (sửa trực tiếp main tree, KHÔNG worktree — user chốt 08/12).

## Bối cảnh / bug
User báo: màn **Lập phiếu xuất kho** (`/finance/warehouse-exports/create?warehouse_export_request_id=...`)
khi xuất cho **hợp đồng mới (HĐ HRM)** — loại 20 (Xuất SX HĐ) / 21 (Xuất bán HĐ) / 22 (Xuất KM HĐ) —
**KHÔNG hiện khối "Vận chuyển"**. Yêu cầu: làm giống ERP loại **HĐ bán hàng hãng (14)** — tức khối Vận chuyển
phải hiện như loại 14 đang chạy đúng.

URL repro: `https://hrm.eteksofts.com/finance/warehouse-exports/create?warehouse_export_request_id=44068`

## Trace tới gốc
- Gate hiện/ẩn khối Vận chuyển ở **cả 3 màn PXK** đều qua 1 hằng dùng chung:
  `utils/warehouse-export/pxkRows.js` → `NO_DELIVERY_TYPES`, điều kiện `hasDelivery = !NO_DELIVERY_TYPES.includes(type)`.
  - `pages/finance/warehouse-exports/create.vue:135` (Lập)
  - `pages/finance/warehouse-exports/_id/edit.vue` (Sửa)
  - `pages/finance/warehouse-exports/_id/index.vue:146` (Chi tiết)
- Giá trị cũ: `NO_DELIVERY_TYPES = [5, 9, 10, 16, 20, 21]` → **20, 21 bị liệt nhầm** vào "không giao hàng".
- Nguồn chuẩn: BE `Modules/Assign/Entities/Warehouse/ProductExportRequest::HAS_DELIVERY_TYPE_IDS`
  `= [3,4,6,7,12,14,15,17,18,19,99,20,21,22]` → 20/21/22 ĐỀU có giao hàng; chỉ **16** là loại creatable không giao hàng.
- Màn ĐNXK (`pages/finance/product-export-requests/field-relevance.js` → `HAS_DELIVERY`) cũng gồm 20/21/22 → 2 màn mâu thuẫn, PXK sai.
- BE `WarehouseExportTransportService` (validate/onCreate/onUpdate) **chỉ** gate theo `transition_type` (1/2/3),
  KHÔNG chặn theo export type → mở khối ở FE cho 20/21 thì BE nhận & lưu vận chuyển bình thường. Không cần sửa BE.

## Quyết định đã chốt
- **Fix thuần FE, 1 chỗ**: bỏ 20, 21 khỏi `NO_DELIVERY_TYPES` → `[5, 9, 10, 16]`.
  Hằng chỉ dùng ở 3 màn PXK (đã grep), nên sửa khớp cả Lập/Sửa/Chi tiết (đúng quy tắc "chi tiết phải khớp lập/danh sách").
- 22 vốn đã KHÔNG nằm trong list cũ nên vẫn hiện đúng từ trước — không đụng.
- Giữ cùng kiểu gate hiện có của màn 14 (chỉ theo type, không thêm `is_export_direct`) để 20/21 hành xử **y hệt 14** như user yêu cầu.

## Ngoài phạm vi
- Việc cũ trên màn `product-exports` (PXH) ở worktree là **nhầm màn** — không nằm trên gop_db main tree, chờ user quyết giữ/bỏ.
