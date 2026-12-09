> **KẾT LUẬN BÊN DƯỚI SAI (đính chính 08/12/2026).** YC lắp đặt chỉ cần ĐNXK đã gửi, không cần xuất kho. Đây là lỗi HRM: ĐNXK loại 14 lập trên HRM không ghi nhóm HĐ và không cộng `warehouse_exported_qty`. Bản đúng: `HRM/.plans/gop-db/dnxk-loai14-thieu-tab-hd-hang/`.

# Plan — YCXH "Đã đề nghị" chưa lập được "YC lắp đặt" (đúng thiết kế: cần đã xuất kho)

Bug-fixer. Chẩn đoán xong trên nhánh gop_db + prod `hrm_erp_gop`. Gốc: `design.md`.

## Đính chính so với bản trước
- [x] Bản cũ kết luận "regression need_install" → **SAI HƯỚNG**. `Tech\InstallRequest`/`need_install` là tính năng chết (bảng `install_requests` rỗng). Đã rút lại.
- [x] "YC lắp đặt" thật = **AssemblyRequest** (Customercare), lập từ HĐ hãng.

## Chẩn đoán (XONG)
- [x] D1. Phiếu 49685 prod: type 14, status 1 (Đã đề nghị), firm_contract_id=32160, mới có ĐNXK PDNXK-44027 (status 2, chờ thủ kho).
- [x] D2. Luồng lập YC lắp đặt: `assembly_requests/create.blade.php` → chọn HĐ (`searchAllContract type=assembly_request`, không lọc status → HĐ 32160 vẫn hiện) → `getDataForFirmContractAssemblyProduct` nạp thiết bị.
- [x] D3. Cổng gốc: `FirmContractController::getDataForFirmContractAssemblyProduct` (~1476-1478) `->having('warehouse_exported_qty', '>', 0)` + `getInstallableAvailableQty > 0` → chỉ hàng ĐÃ XUẤT KHO mới thành thiết bị lắp đặt.
- [x] D4. Dữ liệu prod: HĐ 32160 `warehouse_exports`=0 phiếu; mọi `firm_contract_tab_products.warehouse_exported_qty=0` → qua HAVING = 0 sản phẩm → FE "Không có sản phẩm để lắp đặt".
- [x] D5. Chốt: **KHÔNG phải bug** — ràng buộc cố ý (chưa xuất kho thì chưa lắp đặt bàn giao). Câu trả lời đầu tiên "phải xuất kho xong rồi lập" là ĐÚNG.

## Việc code
- Không. Đây là nghiệp vụ đúng, không sửa code.

## Hành động nghiệp vụ (user/khách)
- [ ] Thủ kho xuất phiếu (ĐNXK PDNXK-44027 → PXK). Sau khi xuất, `warehouse_exported_qty` tăng → sản phẩm hiện ở màn lập YC lắp đặt → lập được bình thường.

## STATUS: CHẨN ĐOÁN XONG — không phải bug, không sửa code. Hướng dẫn: xuất kho xong rồi lập YC lắp đặt.

### Checkpoint — 2026-12-08
Vừa xong: lần tới gốc `getDataForFirmContractAssemblyProduct` (having warehouse_exported_qty>0) + đối chiếu prod (HĐ 32160 chưa xuất kho, 0 sản phẩm qua HAVING). Rút lại hướng need_install sai.
Đang làm dở: không.
Bước tiếp theo: báo user, chờ xác nhận. Nếu user muốn đổi cho phép lập trước xuất kho → yêu cầu thay đổi nghiệp vụ mới.
Blocked: không.
