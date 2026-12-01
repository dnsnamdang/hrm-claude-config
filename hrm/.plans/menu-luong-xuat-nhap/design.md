# Menu luồng xuất – nhập hàng theo bộ phận (ERP dropdown → HRM phân hệ)

Ngày: 01/12/2026 · Trạng thái: CHỜ USER DUYỆT KẾ HOẠCH (chưa sửa code)

## Yêu cầu

Mỗi phiếu của luồng xuất/nhập phải có mục menu ở phân hệ của bộ phận phụ trách, như ERP: KD có menu vào YC xuất hàng,
Kế toán có menu xem DS phiếu và lập Đề nghị xuất kho… ERP xếp theo dropdown, HRM xếp theo phân hệ.

## Ánh xạ ERP dropdown → HRM phân hệ

| ERP (`topmenubar.blade.php`) | Bộ phận | HRM phân hệ (file menu) |
|---|---|---|
| Khởi tạo › Hàng hóa (:266–320) | KD / người lập yêu cầu | Bán hàng › Yêu cầu › Hàng hóa (`sale-hub.js` :150) |
| Kế toán › Hàng hoá - Dịch vụ - Vận chuyển (:1010–1060) | Kế toán | Tài chính › Nhập hàng / Xuất hàng / Mượn hàng (`finance.js` :140–240) |
| Kho › Nhập kho / Xuất kho (:1334–1380) | Thủ kho | Kho › Nhập kho / Xuất kho (`warehouse.js` :35–64) |
| Chờ duyệt › Hàng hóa… / Kho (:2224–2300, :2361–2369) | Người duyệt | Trung tâm phê duyệt › Phiếu chờ duyệt (`approval-center.js`) — BE có Definition cho YCNH, ĐNNK, PNK, YCXH, ĐNXK, PXK, YCXBHM, YC xuất/gia hạn hàng mượn, YC chuyển, nhập thẳng |

## Kết quả rà từng phiếu

| Phiếu | ERP có ở | HRM có ở | Thiếu |
|---|---|---|---|
| YC nhập hàng | Khởi tạo · Kế toán · Chờ duyệt | Bán hàng · Tài chính · Phê duyệt | — |
| Đề nghị nhập kho | Kế toán · Kho · Chờ duyệt | Tài chính · Kho · Phê duyệt | — |
| Phiếu nhập kho | Kế toán · Kho · Chờ duyệt | Tài chính · Kho · Phê duyệt | — |
| Phiếu nhập hàng | Kế toán | Tài chính | — |
| YC xuất hàng | Khởi tạo · Kế toán · Chờ duyệt | Bán hàng · Tài chính · Phê duyệt | — |
| Đề nghị xuất kho | Kế toán · Kho · Chờ duyệt | Tài chính · Kho · Phê duyệt | — |
| Phiếu xuất kho | Kế toán · Kho · Chờ duyệt | Tài chính · Kho · Phê duyệt | — |
| Phiếu xuất hàng | Kế toán | Tài chính | — |
| YC xuất bán hàng mượn | Khởi tạo · Kế toán · Chờ duyệt | Bán hàng · Tài chính · Phê duyệt | — |
| Phiếu xuất bán hàng mượn | Kế toán | Tài chính | — |
| YC chuyển hàng, nhập thẳng, YC xuất/gia hạn hàng mượn, phiếu xuất hàng mượn | như trên | đủ | — |
| **Phiếu nhập điều chỉnh kiểm kho** (`inventoryImport.forApprover`) | **Kho › Nhập kho** | chỉ Tài chính (`/finance/inventory-imports`) | **Thiếu ở Kho** |
| Tổng hợp chi phí nhập khẩu (`orderImportRequest`) | Kế toán | mục xám, màn CHƯA port | ngoài phạm vi (là port màn, không phải menu) |

Nút lập phiếu kế tiếp trong luồng đã có ở màn HRM (đã grep): YCXH → ĐNXK / PXH; ĐNXK → PXK / điều chuyển; PXK → PXH /
nhập lại; YCNH → ĐNNK / PNH; ĐNNK → PNK; YCXBHM → PXBHM.

Đã kiểm thêm:
- Mọi link `/finance/*`, `/warehouse/*` trong 3 file menu trỏ tới trang có thật (không link gãy).
- Mục con không khai `isShow`/`codes` thì sidebar luôn hiện (`Sidebar.vue` → `isShowSubItemMenu`); các mục luồng
  không gắn quyền ở menu → không bị ẩn theo quyền. Phân hệ Bán hàng / Tài chính / Kho không `hidden`, không `isShowKey`.
- Chưa kiểm: cấu hình bật/tắt menu do khách lưu (`utils/menuVisibility.js`) — nếu ai đó đã tắt mục thì mục ẩn với mọi người.

## Quyết định

- Chỉ thêm mục thiếu; không đổi nhãn cũ (nhãn là `menuKey`, đổi là mất cấu hình bật/tắt đã lưu).
- Không thêm `?type=...` (các màn HRM không đọc query, trừ borrow-*).
- Không gate quyền ở menu (đúng ERP, BE giới hạn dữ liệu).
