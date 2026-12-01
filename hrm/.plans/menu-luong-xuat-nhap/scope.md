# Phạm vi dữ liệu theo phân hệ mở vào — rà ERP vs HRM

Ngày 01/12/2026 · Trạng thái: ĐÃ CHỐT 01/12/2026 — giữ như ERP, KHÔNG thêm `?context`

Yêu cầu user: cùng 1 màn phiếu, mở từ Bán hàng → phiếu mình tạo + theo quyền xem (bộ phận/phòng/cty/tổng cty);
mở từ Tài chính (kế toán) → chỉ phiếu kế toán cần xử lý để lập chứng từ kế tiếp; Kho tương tự cho thủ kho.

## Sự thật đã kiểm (code tới gốc)

- **ERP menu hiện tại KHÔNG tách theo bộ phận**: Khởi tạo/Kế toán/Kho đều trỏ `?type=all` hoặc `*.all`
  (`topmenubar.blade.php` :274/:276/:1019-1033/:1338-1370). Nhánh lọc riêng (`accounting`, `forAccounting`,
  `forWarehouse`/`warehouse`, `approve`) còn trong Model nhưng menu không link (chỉ `topmenubar_old`). Ngoại lệ:
  YC xuất hàng mượn — Kế toán :1044 trỏ `forAccounting`.
- **HRM**: mỗi phiếu 1 API danh sách, không tham số ngữ cảnh; `type` ở hầu hết API = lọc loại phiếu. Menu Bán hàng /
  Tài chính / Kho trỏ cùng link → cùng dữ liệu. Ngoại lệ: borrow-export-requests (`?type=accounting` ở Tài chính) và
  borrow-sell-requests (BE có nhánh `accounting` nhưng menu Tài chính đang `?type=all`).
- Phạm vi "Bán hàng" (= ERP `type=all`) HRM ĐÃ CÓ ở mọi phiếu (`PresaleViewScope` / `applyViewScope` / `CurrentPermission::scope`,
  công ty = `CurrentCompany::id()`).

## Bảng gap

| Phiếu | HRM hiện (1 phạm vi) | ERP nhánh tham chiếu cho Kế toán / Kho | Thiếu |
|---|---|---|---|
| YC xuất hàng | 4 cấp + mình tạo (`ProductExportRequestController:62`) | `accounting`: KT kho → cùng cty, ≠ hủy/nháp | ngữ cảnh KT |
| Đề nghị xuất kho | 4 cấp ∪ kho mình thủ kho (`WarehouseExportRequestController:40`) | `warehouse`: kho mình thủ kho, ≠ nháp | ngữ cảnh Kho (tách riêng), KT |
| Phiếu xuất kho | 4 cấp theo **tên quyền** (`WarehouseExportController:30`) | `approve`: cùng cty; nhánh thủ kho | ngữ cảnh KT, Kho; HRM thiếu hẳn nhánh thủ kho |
| Phiếu xuất hàng | 4 cấp (`ProductExportController:70`) | `forAccounting`: kho kế toán mình phụ trách (`warehouse_accountants`) | ngữ cảnh KT |
| YC nhập hàng | 4 cấp + người duyệt (`ProductImportRequest:1401`); user chốt 21/08/2026 gộp 1 DS | `accounting`: KT kho → ≠ hủy/nháp | ngữ cảnh KT |
| Đề nghị nhập kho | 4 cấp (`WarehouseImportRequestController:32`) — **thủ kho không quyền cấp chỉ thấy phiếu mình tạo** (lệch ERP) | `warehouse` / nhánh `thu_kho` | ngữ cảnh Kho + lỗi lệch ERP |
| Phiếu nhập kho | hợp mọi vai (mình tạo ∪ cty ∪ phòng ∪ thủ kho ∪ KT kho), user chốt Q13 gộp | `approve`: cùng cty | tách KT / Kho |
| Phiếu nhập hàng | 4 cấp (`ProductImport:594`) | `forAccounting`: `warehouse_accountants` | ngữ cảnh KT |
| YC xuất bán hàng mượn | `type=all`; có sẵn `accounting` | `accounting`: KT kho → cùng cty | chỉ đổi link menu Tài chính |
| Phiếu xuất bán hàng mượn | 4 cấp | chỉ 1 cửa (Kế toán) | — |
| YC xuất hàng mượn | đã tách `all`/`accounting` | — | ĐÃ ĐÚNG |
| Phiếu xuất hàng mượn | gate KT kho, 1 cửa | — | — |

Lệch phụ (chưa sửa, ghi nhận): PXK lọc theo tên quyền tiếng Việt thay vì mã; YCXBHM/PXBHM dùng mã `finance.phieu_hang_muon.view`
thay vì mã ERP `accounting.phieu_(yeu_cau_)xuat_ban_hang_muon.view`; mức phòng ban HRM cộng "mình tạo"/phòng mình khác ERP vài phiếu.

## Quyết định đã chốt

- 01/12/2026 user: **giữ như ERP** — menu Bán hàng/Tài chính/Kho trỏ cùng danh sách, phạm vi theo quyền xem; KHÔNG thêm
  `?context`. Phương án dưới đây BỎ, giữ lại làm tham khảo.
- 01/12/2026 user chốt sửa lệch ERP nhánh thủ kho — ĐÃ SỬA:
  - ĐNNK `WarehouseImportRequestController::scopedQuery`: không mức xem + `warehouse.thu_kho.manage` ⇒ OR phiếu kho mình (ERP :315).
  - PXK `WarehouseExportController::scopedQuery`: mức xem < phòng ban + `warehouse.phieu_xuat_nhap_kho.view` ⇒ OR phiếu kho mình (ERP :921).
  - Nháp người khác vẫn ẩn. Khác ERP cố ý: giữ thêm "phiếu mình tạo"/mức bộ phận (OR, không thu hẹp).
  - Test `tests/Feature/Rbac/StockerListScopeTest.php` RED→GREEN; `WarehouseScopeCodesTest` 10/10.

## Hướng đề xuất (ĐÃ BỎ)

1. Link menu mang `?context=accounting` (Tài chính) / `?context=warehouse` (Kho); Bán hàng không tham số = phạm vi hiện tại.
2. FE trang danh sách đọc `$route.query.context` → gửi API (giữ khi đổi trang/lọc); tiêu đề/breadcrumb không đổi.
3. BE mỗi API thêm nhánh `context`:
   - `accounting` + có quyền Kế toán kho của phiếu → phiếu **cùng công ty đang thao tác**, bỏ Nháp/Hủy (PXH/PNH: theo kho
     kế toán mình phụ trách). Không có quyền KT kho → rơi về phạm vi thường (không mở rộng, fail-closed).
   - `warehouse` → phiếu thuộc **kho mình làm thủ kho**, bỏ Nháp.
4. "Chờ duyệt" giữ ở Trung tâm phê duyệt (đã có).
5. Sửa luôn lệch ĐNNK: thủ kho thấy phiếu kho mình ở danh sách.
