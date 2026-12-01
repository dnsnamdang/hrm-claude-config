# Plan — Menu luồng xuất – nhập hàng

Spec: `design.md` cùng thư mục. Chờ user duyệt trước khi sửa.

## Task 1 — Kho › Nhập kho: thêm "Phiếu nhập điều chỉnh kiểm kho"

- Sửa `hrm-client/components/subsystem-menu/warehouse.js` nhóm "Nhập kho": chèn sau "Phiếu nhập lại điều chỉnh sai số liệu"
  (đúng thứ tự ERP :1344):
  `{ label: 'Phiếu nhập điều chỉnh kiểm kho', link: '/finance/inventory-imports' }` + comment nguồn ERP `inventoryImport.forApprover`.
- Kiểm: Playwright mở `http://127.0.0.1:3000/warehouse/dashboard`, mở nhóm Nhập kho, thấy mục mới, bấm vào tới
  `/finance/inventory-imports` không lỗi console.

## Task 2 — e2e chốt menu luồng

- Thêm `e2e/tests/menu-luong-xuat-nhap.spec.ts`: đọc nguồn 3 file menu (khuôn `customer-care-interval-report.spec.ts` bước 4),
  assert mỗi phiếu ở bảng design có link ở đúng phân hệ; mở thử 1 mục mỗi phân hệ trên sidebar.

## Task 3 — STATUS

- Cập nhật `HRM/.plans/STATUS.md`.

### Checkpoint — 2026-12-01 18:00 (wrap up)
Vừa hoàn thành: Task 1 (menu Kho › Nhập kho thêm "Phiếu nhập điều chỉnh kiểm kho"), Task 2 (e2e `menu-luong-xuat-nhap` 5/5), Task 3 (STATUS). Rà phạm vi (`scope.md`), user chốt giữ như ERP, KHÔNG thêm `?context`. Sửa lệch ERP: thủ kho thấy phiếu kho mình ở DS ĐNNK + PXK (khớp ERP type=all), test `StockerListScopeTest` xanh. Đã push develop: hrm-api `aeadd5652`, hrm-client `970e68fbf`; e2e `dd20208` chỉ local. Phủ luôn Redmine #12351.
Đang làm dở: —
Bước tiếp theo: chưa cherry-pick gop_db. Ghi nhận chưa sửa: PXK lọc theo tên quyền tiếng Việt; mã quyền YC xuất bán hàng mượn lệch ERP; bảng `approval_inbox_items` thiếu ở DB local.
Blocked: —
