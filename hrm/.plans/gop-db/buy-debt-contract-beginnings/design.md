# Design — Danh mục hợp đồng mua đầu kỳ (port ERP → HRM)

**Người phụ trách:** @khoipv · Spec chi tiết: [`docs/superpowers/specs/gop-db/2026-12-02-buy-debt-contract-beginnings-design.md`](../../../docs/superpowers/specs/gop-db/2026-12-02-buy-debt-contract-beginnings-design.md)

## Mục tiêu
Port màn ERP `buyDebtBeginning.index?type=all` (Danh mục › Mua hàng) sang HRM: `/purchase/buy-debt-contract-beginnings`.
Bảng ERP `buy_debt_contract_beginnings` (1.431 HĐ) — ERP vẫn đọc/ghi chung.

## Quyết định (user chốt 02/12/2026)
- **Sửa / Xóa:** chặn khi HĐ đã được dùng ở BẤT KỲ đâu (11 bảng morph `App\Model\Contract\BuyDebtContractBeginning`).
  ERP `checkCanEdit()` dò 4/5 bảng bằng nhầm class `BuyDebtBeginningRequest` → chỉ chặn khi đã khai báo công nợ đầu kỳ NCC;
  516 HĐ đã có chứng từ vẫn sửa/xóa được bên ERP. Sửa luôn lỗi bên ERP (memory "sửa lỗi ERP thì sửa cả 2 bên").
- **Phạm vi xem:** phân cấp như ERP — mã `purchase.hop_dong_mua_dau_ky.view` (scope 1–4) lọc theo đơn vị NGƯỜI TẠO
  (`DataScope` mode `owner_members`); không có mã → chỉ HĐ mình tạo.
- **Quyền ghi:** như ERP — không mã riêng, ai vào được màn đều Tạo / Sửa / Xóa / Import (trong phạm vi mình xem được).

## Giao diện
- Trang riêng như ERP: danh sách · tạo · sửa · chi tiết (form dùng chung, chi tiết = form readonly + Lịch sử).
- Cột như ERP: STT · Số hợp đồng (link) · Ngày ký · Nhà cung cấp · Người tạo · Ngày tạo · Người cập nhật · Ngày cập nhật · Hành động.
- Lọc như ERP: ô tìm nhanh Số hợp đồng; nâng cao: Công ty/Phòng ban/Bộ phận (theo phạm vi), Nhà cung cấp, Người tạo, Ngày ký (khoảng).
- Toolbar: Tạo mới · In (mẫu ERP 402) · Xuất Excel · Import Excel (cột như file mẫu ERP) · Cấu hình cột.
- Form: Số hợp đồng* (tự viết HOA như ERP), Ngày ký*, Nhà cung cấp* (popup chọn NCC dùng chung), Địa chỉ / SĐT tự điền theo NCC (khoá).
